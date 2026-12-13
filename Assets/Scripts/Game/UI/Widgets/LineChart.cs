using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Line chart drawn with UI Toolkit's vector API: grid lines, one polyline per series (or stacked, filled areas),
    /// shaded bands (offline time), a total label at the end of each series, axis labels and an optional hover
    /// crosshair with a card the owner fills (<see cref="Hovered"/>, <see cref="Tip"/>). Values are plain doubles;
    /// the chart scales itself. Colours come from USS (probe elements and the series' swatches). The crosshair is a
    /// child element moved with translate, so hovering never re-tessellates the lines.
    /// </summary>
    public sealed class LineChart : VisualElement
    {
        public sealed class Series
        {
            public Color Color;
            /// <summary>If set, the line takes this element's resolved background colour (a themed legend swatch).</summary>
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
        /// <summary>Shaded x ranges (seconds from range start, x = from, y = to), labelled <see cref="BandText"/> when wide.</summary>
        public readonly List<Vector2> Bands = new List<Vector2>();
        public string BandText = "offline";
        /// <summary>Hover card, positioned by the chart beside the pointer; its content is the owner's (in <see cref="Hovered"/>).</summary>
        public readonly VisualElement Tip;
        /// <summary>Pointer at x (seconds from range start): fill <see cref="Tip"/> and return the x to draw the crosshair at.
        /// Null: no hover.</summary>
        public Func<double, double> Hovered;

        double yMax = 1, hoverAt = -1;
        readonly Label yTop, yMid, xLeft, xRight;
        /// <summary>Hidden elements whose USS background colours (.chart-grid, .chart-band) are the drawing colours, so
        /// themes can set them. The crosshair is drawn by its own element (.chart-cross).</summary>
        readonly VisualElement gridProbe, bandProbe, cross;
        readonly List<Label> ticks = new List<Label>(), ends = new List<Label>(), bandLabels = new List<Label>();
        readonly List<KeyValuePair<double, string>> tickAt = new List<KeyValuePair<double, string>>();
        // Value at each series' end (stacked: the top of its area), for the end labels.
        readonly List<double> endValues = new List<double>();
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
            cross = Ui.Div("chart-cross", "chart-crosshair");
            cross.pickingMode = PickingMode.Ignore;
            cross.usageHints |= UsageHints.DynamicTransform;
            Ui.Show(cross, false);
            Add(cross);
            yTop = Label("chart-y", "chart-y-top");
            yMid = Label("chart-y", "chart-y-mid");
            Label("chart-y", "chart-y-zero").text = "0";
            xLeft = Label("chart-x", "chart-x-left");
            xRight = Label("chart-x", "chart-x-right");
            xRight.text = "now";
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

        /// <summary>X axis labels at these times before "now" (seconds ago, text); replaces the range-start label.</summary>
        public void SetTicks(IEnumerable<KeyValuePair<double, string>> agoAndText)
        {
            tickAt.Clear();
            tickAt.AddRange(agoAndText);
        }

        /// <summary>Call after changing <see cref="Lines"/> or <see cref="Bands"/>: rescales, relabels and redraws.
        /// <paramref name="spanText"/> labels the range start when no ticks are set.</summary>
        public void Redraw(Func<double, string> format, string spanText)
        {
            yMax = 0;
            endValues.Clear();
            if (Stacked)
            {
                Zero(sums, MaxPoints());
                for (int k = Lines.Count - 1; k >= 0; k--)
                {
                    var pts = Lines[k].Points;
                    for (int i = 0; i < pts.Count && i < sums.Count; i++) sums[i] += pts[i].y;
                    endValues.Insert(0, pts.Count > 0 ? sums[pts.Count - 1] : 0);
                }
                foreach (var v in sums) yMax = Math.Max(yMax, v);
            }
            else
                foreach (var s in Lines)
                {
                    foreach (var p in s.Points) yMax = Math.Max(yMax, p.y);
                    endValues.Add(s.Points.Count > 0 ? s.Points[s.Points.Count - 1].y : 0);
                }
            yMax = NiceMax(yMax * 1.04);
            yTop.text = format(yMax);
            yMid.text = format(yMax / 2);

            xLeft.text = tickAt.Count == 0 ? spanText : "";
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
                if ((b.y - b.x) / XSpan < 0.12) continue; // too narrow to label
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
                l.style.color = Lines[k].Resolved;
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

        /// <summary>End labels sit beside their series' last point, pushed apart so they never overlap.</summary>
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
                shown.Add(new KeyValuePair<float, Label>(Top + h - (float)(endValues[k] / yMax) * h, l));
            }
            shown.Sort(ByY);
            float last = -1000;
            foreach (var kv in shown)
            {
                float y = Math.Max(kv.Key, last + EndGap);
                last = y;
                kv.Value.style.top = y - EndGap / 2;
            }
        }

        const float Top = 6, EndGap = 14;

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
            for (int i = 0; i <= 4; i++)
            {
                float y = Top + h * i / 4f;
                p.BeginPath();
                p.MoveTo(new Vector2(0, y));
                p.LineTo(new Vector2(w, y));
                p.Stroke();
            }

            p.lineJoin = LineJoin.Round;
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
                    p.fillColor = new Color(c.r, c.g, c.b, 0.3f);
                    p.BeginPath();
                    for (int i = 0; i < n; i++)
                    {
                        var v = new Vector2(X(s.Points[i].x), Y(top[i]));
                        if (i == 0) p.MoveTo(v); else p.LineTo(v);
                    }
                    for (int i = n - 1; i >= 0; i--) p.LineTo(new Vector2(X(s.Points[i].x), Y(basis[i])));
                    p.ClosePath();
                    p.Fill();
                    p.lineWidth = 2;
                    p.strokeColor = c;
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
                p.lineWidth = 2.5f;
                foreach (var s in Lines)
                {
                    if (s.Points.Count < 2) continue;
                    p.strokeColor = s.Resolved;
                    p.BeginPath();
                    for (int i = 0; i < s.Points.Count; i++)
                    {
                        var v = new Vector2(X(s.Points[i].x), Y(s.Points[i].y));
                        if (i == 0) p.MoveTo(v); else p.LineTo(v);
                    }
                    p.Stroke();
                }
            }
        }

        float X(double x) { return (float)(x / XSpan) * drawW; }
        float Y(double v) { return Top + drawH - (float)(v / yMax) * drawH; }

        static void Edge(Painter2D p, float x, float h)
        {
            p.BeginPath();
            p.MoveTo(new Vector2(x, Top));
            p.LineTo(new Vector2(x, Top + h));
            p.Stroke();
        }
    }
}
