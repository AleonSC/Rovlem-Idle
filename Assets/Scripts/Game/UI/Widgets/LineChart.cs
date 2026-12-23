using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Line chart on paper, drawn with UI Toolkit's vector API: grid lines, one line per series ending in a dot (or
    /// stacked, filled areas with a thin gap of paper between them), shaded bands (offline time), a total label at the
    /// end of each series, axis labels and an optional hover crosshair with a card the owner fills (<see cref="Hovered"/>,
    /// <see cref="Tip"/>). Values are plain doubles; the chart scales itself. The grid, bands and paper colours come from
    /// USS (probe elements), the series' from their owner. The crosshair is a child element moved with translate, so
    /// hovering never re-tessellates the lines.
    /// </summary>
    public sealed class LineChart : VisualElement
    {
        public sealed class Series
        {
            public Color Color;
            /// <summary>If set, the line takes this element's resolved background colour (its swatch in the key).</summary>
            public VisualElement Swatch;
            /// <summary>Shown at the series' last point (e.g. "+8.6K"); null for none.</summary>
            public string EndLabel;
            public readonly List<Vector2> Points = new List<Vector2>(); // x = seconds from range start, y = value
            public Color Resolved { get { return Swatch != null ? Swatch.resolvedStyle.backgroundColor : Color; } }
        }

        public readonly List<Series> Lines = new List<Series>();
        public double XSpan = 3600;
        /// <summary>Areas stacked on each other, the first series on top. All series must share their x points.</summary>
        public bool Stacked;
        /// <summary>Lines of whole numbers that move little next to their size (total level): the axis runs from just under
        /// the lowest to just over the highest, not from 0.</summary>
        public bool Zoomed;
        /// <summary>Shaded x ranges (seconds from range start, x = from, y = to), labelled <see cref="BandText"/> when wide
        /// (null: never).</summary>
        public readonly List<Vector2> Bands = new List<Vector2>();
        public string BandText;
        /// <summary>Hover card, positioned by the chart beside the pointer; its content is the owner's (in <see cref="Hovered"/>).</summary>
        public readonly VisualElement Tip;
        /// <summary>Pointer at x (seconds from range start): fill <see cref="Tip"/> and return the x to draw the crosshair at.
        /// Null: no hover.</summary>
        public Func<double, double> Hovered;

        double yMin, yMax = 1, hoverAt = -1;
        readonly Label yTop, yMid, yLow;
        /// <summary>Hidden elements whose USS background colours (.chart-grid, .chart-band, .chart-paper) are the drawing
        /// colours. The crosshair is drawn by its own element (.chart-cross).</summary>
        readonly VisualElement gridProbe, bandProbe, paperProbe, cross;
        readonly List<Label> ticks = new List<Label>(), ends = new List<Label>(), bandLabels = new List<Label>();
        readonly List<KeyValuePair<double, string>> tickAt = new List<KeyValuePair<double, string>>();
        // Where each series' end label belongs (stacked: the middle of its area), and how much of the axis its area
        // takes there (lines: 0), so a sliver's label can be left out.
        readonly List<double> endValues = new List<double>(), endThick = new List<double>();
        // Scratch buffers reused by every redraw and paint (stacked sums, end-label order).
        readonly List<double> sums = new List<double>(), basis = new List<double>(), tops = new List<double>();
        readonly List<KeyValuePair<float, Label>> endOrder = new List<KeyValuePair<float, Label>>();
        static readonly Comparison<KeyValuePair<float, Label>> ByY = (a, b) => a.Key.CompareTo(b.Key);
        static readonly double[] NiceFactors = { 1, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10 };
        float drawW, drawH; // the plot area of the paint in progress (X, Y)

        public LineChart()
        {
            AddToClassList("line-chart");
            generateVisualContent += Draw;
            gridProbe = Probe("chart-grid");
            bandProbe = Probe("chart-band");
            paperProbe = Probe("chart-paper");
            cross = Ui.Div("chart-cross", "chart-crosshair");
            cross.pickingMode = PickingMode.Ignore;
            cross.usageHints |= UsageHints.DynamicTransform;
            Ui.Show(cross, false);
            Add(cross);
            yTop = Label("chart-y", "chart-y-top");
            yMid = Label("chart-y", "chart-y-mid");
            yLow = Label("chart-y", "chart-y-low");
            Label("chart-x", "chart-x-right").text = "now";
            Tip = Ui.Div("chart-tip");
            Tip.pickingMode = PickingMode.Ignore;
            Ui.Show(Tip, false);
            Add(Tip);
            RegisterCallback<GeometryChangedEvent>(e => { PlaceEndLabels(); PlaceCross(); });
            RegisterCallback<PointerMoveEvent>(OnMove);
            RegisterCallback<PointerLeaveEvent>(e => EndHover());
        }

        VisualElement Probe(string cls)
        {
            var e = Ui.Div("chart-probe", cls);
            e.pickingMode = PickingMode.Ignore;
            Add(e);
            return e;
        }

        Label Label(params string[] cls)
        {
            var l = Ui.Text("", cls);
            l.pickingMode = PickingMode.Ignore;
            Add(l);
            return l;
        }

        /// <summary>X axis labels at these times before "now" (seconds ago, text).</summary>
        public void SetTicks(IEnumerable<KeyValuePair<double, string>> agoAndText)
        {
            tickAt.Clear();
            tickAt.AddRange(agoAndText);
        }

        /// <summary>Call after changing <see cref="Lines"/> or <see cref="Bands"/>: rescales, relabels and redraws.</summary>
        public void Redraw(Func<double, string> format)
        {
            yMin = Zoomed && Lines.Count > 0 ? double.MaxValue : 0;
            yMax = 0;
            endValues.Clear();
            endThick.Clear();
            if (Stacked)
            {
                Zero(sums, MaxPoints());
                for (int k = Lines.Count - 1; k >= 0; k--)
                {
                    var pts = Lines[k].Points;
                    for (int i = 0; i < pts.Count && i < sums.Count; i++) sums[i] += pts[i].y;
                    double thick = pts.Count > 0 ? pts[pts.Count - 1].y : 0;
                    endValues.Insert(0, pts.Count > 0 ? sums[pts.Count - 1] - thick / 2 : 0);
                    endThick.Insert(0, thick);
                }
                foreach (var v in sums) yMax = Math.Max(yMax, v);
            }
            else
                foreach (var s in Lines)
                {
                    foreach (var p in s.Points) { yMax = Math.Max(yMax, p.y); if (Zoomed) yMin = Math.Min(yMin, p.y); }
                    endValues.Add(s.Points.Count > 0 ? s.Points[s.Points.Count - 1].y : 0);
                    endThick.Add(0);
                }
            if (Zoomed)
            {
                if (yMin > yMax) yMin = 0; // no points
                yMin = Math.Max(0, Math.Floor(yMin) - 1);
                yMax = Math.Floor(yMax) + 1;
                if ((yMax - yMin) % 2 != 0) yMax++; // a whole number in the middle
            }
            else yMax = NiceMax(yMax * 1.04);
            yTop.text = format(yMax);
            yMid.text = format((yMin + yMax) / 2);
            yLow.text = format(yMin);

            int n = 0;
            foreach (var t in tickAt)
            {
                if (t.Key > XSpan * 1.001 || t.Key <= 0) continue;
                var l = Pooled(ticks, n++, "chart-x", "chart-tick");
                l.text = t.Value;
                l.style.left = Length.Percent((float)((XSpan - t.Key) / XSpan * 100));
            }
            Trim(ticks, n);

            n = 0;
            foreach (var b in Bands)
            {
                if (BandText == null || (b.y - b.x) / XSpan < 0.15) continue; // too narrow to label
                var l = Pooled(bandLabels, n++, "chart-band-label");
                l.text = BandText;
                l.style.left = Length.Percent((float)((b.x + b.y) / 2 / XSpan * 100));
            }
            Trim(bandLabels, n);

            n = 0;
            for (int k = 0; k < Lines.Count; k++)
            {
                if (Lines[k].EndLabel == null || Lines[k].Points.Count == 0) continue;
                var l = Pooled(ends, n++, "chart-end");
                l.text = Lines[k].EndLabel;
                l.userData = k;
            }
            Trim(ends, n);
            PlaceEndLabels();
            PlaceCross();
            MarkDirtyRepaint();
        }

        int MaxPoints() { int m = 0; foreach (var s in Lines) m = Math.Max(m, s.Points.Count); return m; }

        static void Zero(List<double> list, int n)
        {
            list.Clear();
            for (int i = 0; i < n; i++) list.Add(0);
        }

        Label Pooled(List<Label> pool, int i, params string[] cls)
        {
            if (i < pool.Count) { Ui.Show(pool[i], true); return pool[i]; }
            var l = Label(cls);
            pool.Add(l);
            return l;
        }

        static void Trim(List<Label> pool, int used) { for (int i = used; i < pool.Count; i++) Ui.Show(pool[i], false); }

        /// <summary>End labels sit beside their series' last point (stacked: the middle of its area, if it is thick enough
        /// to tell which one is meant), pushed apart so they never overlap and kept above the axis.</summary>
        void PlaceEndLabels()
        {
            float h = contentRect.height - Top;
            if (h <= 0) return;
            var shown = endOrder;
            shown.Clear();
            foreach (var l in ends)
            {
                if (l.ClassListContains("hidden")) continue;
                int k = (int)l.userData;
                if (k >= endValues.Count) continue;
                bool sliver = Stacked && endThick[k] / (yMax - yMin) * h < EndMinArea;
                l.EnableInClassList("chart-end-off", sliver);
                if (!sliver) shown.Add(new KeyValuePair<float, Label>(Top + h - (float)((endValues[k] - yMin) / (yMax - yMin)) * h, l));
            }
            shown.Sort(ByY);
            float last = -1000;
            for (int i = 0; i < shown.Count; i++)
            {
                last = Math.Max(shown[i].Key, last + EndGap);
                shown[i] = new KeyValuePair<float, Label>(last, shown[i].Value);
            }
            last = Top + h + EndGap / 2; // pushed past the axis: back up, the lowest first
            for (int i = shown.Count - 1; i >= 0; i--)
            {
                last = Math.Min(shown[i].Key, last - EndGap);
                shown[i].Value.style.top = last - EndGap / 2;
            }
        }

        const float Top = 6, EndGap = 14, EndMinArea = 9;
        /// <summary>The paper left between two stacked areas, and round a line's end dot.</summary>
        const float Gap = 2, Dot = 4;

        static double NiceMax(double v)
        {
            if (v <= 0) return 1;
            double mag = Math.Pow(10, Math.Floor(Math.Log10(v)));
            foreach (var f in NiceFactors) if (f * mag >= v) return f * mag;
            return 10 * mag;
        }

        void OnMove(PointerMoveEvent e)
        {
            if (Hovered == null || Lines.Count == 0) return;
            float w = contentRect.width;
            if (w <= 0) return;
            float x = Mathf.Clamp(e.localPosition.x, 0, w);
            hoverAt = Hovered(x / w * XSpan);
            float px = (float)(hoverAt / XSpan) * w;
            // The card sits right of the crosshair, or left of it past the middle.
            if (px < w / 2) { Tip.style.left = px + 12; Tip.style.right = StyleKeyword.Auto; }
            else { Tip.style.left = StyleKeyword.Auto; Tip.style.right = w - px + 12; }
            Ui.Show(Tip, true);
            PlaceCross();
        }

        /// <summary>The crosshair at <see cref="hoverAt"/>: a 1px line over the plot (below the top margin).</summary>
        void PlaceCross()
        {
            float w = contentRect.width;
            bool show = hoverAt >= 0 && w >= 10 && contentRect.height >= 10;
            Ui.Show(cross, show);
            if (show) cross.style.translate = new Translate((float)(hoverAt / XSpan) * w - 0.5f, 0);
        }

        void EndHover()
        {
            if (hoverAt < 0) return;
            hoverAt = -1;
            Ui.Show(Tip, false);
            Ui.Show(cross, false);
        }

        void Draw(MeshGenerationContext ctx)
        {
            var r = contentRect;
            if (r.width < 10 || r.height < 10) return;
            var p = ctx.painter2D;
            float w = r.width, h = r.height - Top;
            drawW = w;
            drawH = h;

            var band = bandProbe.resolvedStyle.backgroundColor;
            foreach (var b in Bands)
            {
                float x0 = X(b.x), x1 = X(b.y);
                p.fillColor = band;
                p.BeginPath();
                p.MoveTo(new Vector2(x0, Top));
                p.LineTo(new Vector2(x1, Top));
                p.LineTo(new Vector2(x1, Top + h));
                p.LineTo(new Vector2(x0, Top + h));
                p.ClosePath();
                p.Fill();
                p.lineWidth = 1;
                p.strokeColor = new Color(band.r, band.g, band.b, Mathf.Min(1, band.a * 2.5f));
                Edge(p, x0, h);
                Edge(p, x1, h);
            }

            p.lineWidth = 1;
            p.strokeColor = gridProbe.resolvedStyle.backgroundColor;
            for (int i = 0; i <= 2; i++) // one per label
            {
                float y = Top + h * i / 2f;
                p.BeginPath();
                p.MoveTo(new Vector2(0, y));
                p.LineTo(new Vector2(w, y));
                p.Stroke();
            }

            p.lineJoin = LineJoin.Round;
            var paper = paperProbe.resolvedStyle.backgroundColor;
            if (Stacked)
            {
                Zero(basis, MaxPoints());
                var top = tops;
                for (int k = Lines.Count - 1; k >= 0; k--)
                {
                    var s = Lines[k];
                    int n = s.Points.Count;
                    if (n < 2) continue;
                    Zero(top, n);
                    for (int i = 0; i < n; i++) top[i] = basis[i] + s.Points[i].y;
                    var c = s.Resolved;
                    p.fillColor = new Color(c.r, c.g, c.b, 0.88f);
                    p.BeginPath();
                    for (int i = 0; i < n; i++)
                    {
                        var v = new Vector2(X(s.Points[i].x), Y(top[i]));
                        if (i == 0) p.MoveTo(v); else p.LineTo(v);
                    }
                    for (int i = n - 1; i >= 0; i--) p.LineTo(new Vector2(X(s.Points[i].x), Y(basis[i])));
                    p.ClosePath();
                    p.Fill();
                    p.lineWidth = Gap;
                    p.strokeColor = paper;
                    p.BeginPath();
                    for (int i = 0; i < n; i++)
                    {
                        var v = new Vector2(X(s.Points[i].x), Y(top[i]));
                        if (i == 0) p.MoveTo(v); else p.LineTo(v);
                    }
                    p.Stroke();
                    for (int i = 0; i < n; i++) basis[i] = top[i];
                }
            }
            else
            {
                foreach (var s in Lines)
                {
                    if (s.Points.Count < 2) continue;
                    p.lineWidth = 2;
                    p.strokeColor = s.Resolved;
                    p.BeginPath();
                    for (int i = 0; i < s.Points.Count; i++)
                    {
                        var v = new Vector2(X(s.Points[i].x), Y(s.Points[i].y));
                        if (i == 0) p.MoveTo(v); else p.LineTo(v);
                    }
                    p.Stroke();
                }
                foreach (var s in Lines)
                {
                    if (s.Points.Count < 2) continue;
                    var end = s.Points[s.Points.Count - 1];
                    var at = new Vector2(X(end.x), Y(end.y));
                    Disc(p, at, Dot + Gap, paper);
                    Disc(p, at, Dot, s.Resolved);
                }
            }
        }

        static void Disc(Painter2D p, Vector2 at, float radius, Color color)
        {
            p.fillColor = color;
            p.BeginPath();
            p.Arc(at, radius, Angle.Degrees(0), Angle.Degrees(360));
            p.ClosePath();
            p.Fill();
        }

        float X(double x) { return (float)(x / XSpan) * drawW; }
        float Y(double v) { return Top + drawH - (float)((v - yMin) / (yMax - yMin)) * drawH; }

        static void Edge(Painter2D p, float x, float h)
        {
            p.BeginPath();
            p.MoveTo(new Vector2(x, Top));
            p.LineTo(new Vector2(x, Top + h));
            p.Stroke();
        }
    }
}
