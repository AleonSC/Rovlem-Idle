using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Line chart drawn with UI Toolkit's vector API: a few grid lines, one polyline per series, and axis
    /// labels (y: max, half, 0; x: range start and "now"). Values are plain doubles; the chart scales itself.
    /// </summary>
    public sealed class LineChart : VisualElement
    {
        public sealed class Series
        {
            public Color Color;
            /// <summary>If set, the line takes this element's resolved background colour (a themed legend swatch).</summary>
            public VisualElement Swatch;
            public readonly List<Vector2> Points = new List<Vector2>(); // x = seconds from range start, y = value
        }

        public readonly List<Series> Lines = new List<Series>();
        public double XSpan = 3600;
        double yMax = 1;
        readonly Label yTop, yMid, xLeft, xRight;
        /// <summary>Hidden element whose USS background colour (.chart-grid) is the grid line colour, so themes can set it.</summary>
        readonly VisualElement gridProbe;

        public LineChart()
        {
            AddToClassList("line-chart");
            generateVisualContent += Draw;
            gridProbe = Ui.Div("chart-grid");
            gridProbe.pickingMode = PickingMode.Ignore;
            Add(gridProbe);
            yTop = Label("chart-y", "chart-y-top");
            yMid = Label("chart-y", "chart-y-mid");
            Label("chart-y", "chart-y-zero").text = "0";
            xLeft = Label("chart-x", "chart-x-left");
            xRight = Label("chart-x", "chart-x-right");
            xRight.text = "now";
        }

        Label Label(params string[] cls)
        {
            var l = Ui.Text("", cls);
            l.pickingMode = PickingMode.Ignore;
            Add(l);
            return l;
        }

        /// <summary>Call after changing <see cref="Lines"/>: rescales, relabels and redraws.</summary>
        public void Redraw(Func<double, string> format, string spanText)
        {
            yMax = 0;
            foreach (var s in Lines) foreach (var p in s.Points) yMax = Math.Max(yMax, p.y);
            yMax = NiceMax(yMax);
            yTop.text = format(yMax);
            yMid.text = format(yMax / 2);
            xLeft.text = spanText;
            MarkDirtyRepaint();
        }

        static double NiceMax(double v)
        {
            if (v <= 0) return 1;
            double mag = Math.Pow(10, Math.Floor(Math.Log10(v)));
            foreach (var f in new[] { 1, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10 }) if (f * mag >= v) return f * mag;
            return 10 * mag;
        }

        void Draw(MeshGenerationContext ctx)
        {
            var r = contentRect;
            if (r.width < 10 || r.height < 10) return;
            var p = ctx.painter2D;
            float left = 0, top = 6, w = r.width, h = r.height - 6;
            p.lineWidth = 1;
            p.strokeColor = gridProbe.resolvedStyle.backgroundColor;
            for (int i = 0; i <= 4; i++)
            {
                float y = top + h * i / 4f;
                p.BeginPath();
                p.MoveTo(new Vector2(left, y));
                p.LineTo(new Vector2(left + w, y));
                p.Stroke();
            }
            p.lineWidth = 2.5f;
            p.lineJoin = LineJoin.Round;
            foreach (var s in Lines)
            {
                if (s.Points.Count < 2) continue;
                p.strokeColor = s.Swatch != null ? s.Swatch.resolvedStyle.backgroundColor : s.Color;
                p.BeginPath();
                for (int i = 0; i < s.Points.Count; i++)
                {
                    var pt = s.Points[i];
                    var v = new Vector2(left + (float)(pt.x / XSpan) * w, top + h - (float)(pt.y / yMax) * h);
                    if (i == 0) p.MoveTo(v); else p.LineTo(v);
                }
                p.Stroke();
            }
        }
    }

    /// <summary>
    /// Stats graphs (a card in the Statistics panel): XP gained per skill, coins (bank and earned) and total level
    /// over the last hour, 6 hours, day or week, with per-hour rates. Data: <see cref="History"/> (a point every
    /// 10 min, offline time included) plus a live point. Click a skill in the legend to hide or show its line.
    /// </summary>
    public sealed class StatsGraphs
    {
        public readonly VisualElement Root;
        enum Tab { Xp, Coins, Level }
        static readonly double[] Ranges = { 3600, 6 * 3600, 24 * 3600, 7 * 24 * 3600 };
        static readonly string[] RangeNames = { "1 hour", "6 hours", "24 hours", "7 days" };

        readonly Game game;
        readonly VisualElement tabs, rangeRow, headline, legend;
        readonly LineChart chart;
        readonly Label empty, subtitle;
        readonly HashSet<string> hidden = new HashSet<string>();
        Tab tab;
        int range = 1;
        float nextDraw;

        public StatsGraphs(Game game)
        {
            this.game = game;
            Root = Ui.Div("card", "stats-graphs");
            var Body = Root;
            subtitle = Ui.Text("", "dim", "small", "graphs-subtitle");
            var top = Ui.Div("row", "graphs-controls");
            tabs = Ui.Div("row", "graphs-tabs");
            foreach (Tab t in Enum.GetValues(typeof(Tab)))
            {
                var tt = t;
                var b = Ui.Btn(t == Tab.Xp ? "Experience" : t == Tab.Coins ? "Coins" : "Total level", () => { tab = tt; Mark(); }, "tab");
                b.userData = t;
                tabs.Add(b);
            }
            top.Add(tabs);
            rangeRow = Ui.Div("chip-row", "graphs-ranges");
            for (int i = 0; i < Ranges.Length; i++)
            {
                int ii = i;
                var b = Ui.Btn(RangeNames[i], () => { range = ii; Mark(); }, "chip");
                b.userData = i;
                rangeRow.Add(b);
            }
            top.Add(rangeRow);
            Body.Add(top);
            Body.Add(subtitle);

            headline = Ui.Div("row", "graphs-headline");
            Body.Add(headline);
            var frame = Ui.Div("graphs-frame");
            chart = new LineChart();
            frame.Add(chart);
            empty = Ui.Text("Graphs fill in as you play: a point every 10 minutes, offline time included.", "dim", "graphs-empty");
            empty.pickingMode = PickingMode.Ignore;
            frame.Add(empty);
            Body.Add(frame);
            legend = Ui.Div("graphs-legend");
            Body.Add(legend);
            Mark();
        }

        void Mark()
        {
            foreach (var c in tabs.Children()) c.EnableInClassList("selected", (Tab)c.userData == tab);
            foreach (var c in rangeRow.Children()) c.EnableInClassList("selected", (int)c.userData == range);
            nextDraw = 0;
        }

        /// <summary>Redraw on the next <see cref="Refresh"/> (e.g. when the panel is shown).</summary>
        public void Invalidate() { nextDraw = 0; }

        public void Refresh()
        {
            if (Time.unscaledTime < nextDraw) return;
            nextDraw = Time.unscaledTime + 2f;
            var h = game.State.History;
            var w = h.Window(game.State, game.Content, Ranges[range]);
            double t0 = w[0].T;
            chart.XSpan = Math.Max(60, Math.Min(Ranges[range], w[w.Count - 1].T - t0));
            chart.Lines.Clear();
            headline.Clear();
            legend.Clear();
            Ui.Show(empty, w.Count < 2);
            Ui.SetText(subtitle, w.Count < 2 ? "No history yet" : "Last " + Format.Duration(w[w.Count - 1].T - t0) + " of play (offline included)");

            if (tab == Tab.Xp)
            {
                double total = 0;
                var rows = new List<KeyValuePair<double, SkillDef>>();
                foreach (var sk in game.Content.SkillList)
                {
                    int i = h.SkillIndex(sk.Id);
                    if (i < 0) continue;
                    double gained = w[w.Count - 1].Xp[i] - w[0].Xp[i];
                    total += gained;
                    if (gained > 0) rows.Add(new KeyValuePair<double, SkillDef>(gained, sk));
                }
                rows.Sort((a, b) => b.Key.CompareTo(a.Key));
                Stat2("XP gained", Format.Compact(total));
                Stat2("XP per hour", Format.Compact(History.PerHour(w, s => Sum(s))));
                foreach (var kv in rows)
                {
                    var sk = kv.Value;
                    int i = h.SkillIndex(sk.Id);
                    bool off = hidden.Contains(sk.Id);
                    if (!off)
                    {
                        var line = new LineChart.Series { Color = Theme.Skill(sk.Id) };
                        foreach (var s in w) line.Points.Add(new Vector2((float)(s.T - t0), (float)(s.Xp[i] - w[0].Xp[i])));
                        chart.Lines.Add(line);
                    }
                    var chip = Ui.Div("row", "legend-chip");
                    chip.EnableInClassList("off", off);
                    var sw = Ui.Div("legend-swatch");
                    sw.style.backgroundColor = Theme.Skill(sk.Id);
                    chip.Add(sw);
                    chip.Add(Ui.Text(sk.Name, "legend-name"));
                    chip.Add(Ui.Text("+" + Format.Compact(kv.Key) + "  ·  " + Format.Compact(History.PerHour(w, s => s.Xp[i])) + "/h", "dim", "small"));
                    var id = sk.Id;
                    chip.RegisterCallback<ClickEvent>(e => { if (!hidden.Remove(id)) hidden.Add(id); nextDraw = 0; });
                    legend.Add(chip);
                }
                if (rows.Count == 0) legend.Add(Ui.Text("No XP in this range yet.", "dim", "small"));
                chart.Redraw(v => Format.Compact(v), "-" + RangeNames[range]);
            }
            else if (tab == Tab.Coins)
            {
                var bank = new LineChart.Series { Swatch = Legend("tone-gold", "Coins in the bank") };
                var earned = new LineChart.Series { Swatch = Legend("tone-good", "Coins earned in this range (selling, thieving, drops, rewards)") };
                foreach (var s in w)
                {
                    bank.Points.Add(new Vector2((float)(s.T - t0), s.Coins));
                    earned.Points.Add(new Vector2((float)(s.T - t0), s.Earned - w[0].Earned));
                }
                chart.Lines.Add(earned);
                chart.Lines.Add(bank);
                Stat2("Earned", Format.Compact(w[w.Count - 1].Earned - w[0].Earned));
                Stat2("Coins per hour", Format.Compact(History.PerHour(w, s => s.Earned)));
                Stat2("In the bank", Format.Compact(w[w.Count - 1].Coins));
                chart.Redraw(v => Format.Compact(v), "-" + RangeNames[range]);
            }
            else
            {
                var lvl = new LineChart.Series { Swatch = Legend("tone-gold", "Total level (all skills)") };
                foreach (var s in w) lvl.Points.Add(new Vector2((float)(s.T - t0), s.TotalLevel));
                chart.Lines.Add(lvl);
                int gained = w[w.Count - 1].TotalLevel - w[0].TotalLevel;
                Stat2("Total level", w[w.Count - 1].TotalLevel.ToString());
                Stat2("Levels gained", "+" + gained);
                chart.Redraw(v => Math.Round(v).ToString(), "-" + RangeNames[range]);
            }
        }

        static double Sum(HistorySample s) { double t = 0; foreach (var x in s.Xp) t += x; return t; }

        void Stat2(string label, string value)
        {
            var b = Ui.Div("graphs-stat");
            b.Add(Ui.Text(value, "graphs-stat-value"));
            b.Add(Ui.Text(label, "dim", "small"));
            headline.Add(b);
        }

        /// <summary>Legend row with a swatch coloured by a USS tone class; returns the swatch for the line's colour.</summary>
        VisualElement Legend(string tone, string text)
        {
            var chip = Ui.Div("row", "legend-chip", "legend-static");
            var sw = Ui.Div("legend-swatch", tone);
            chip.Add(sw);
            chip.Add(Ui.Text(text, "legend-name"));
            legend.Add(chip);
            return sw;
        }
    }
}
