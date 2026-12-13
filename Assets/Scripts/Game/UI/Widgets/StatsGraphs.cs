using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Stats graphs (a card in the Statistics panel): XP gained per skill (stacked areas), coins (bank and earned) and
    /// total level over the last hour, 6 hours, day or week. Header: metric and range as two segmented controls;
    /// tiles with totals, rates and the change against the range before; offline time shaded on the chart; hover
    /// for the values at a time. XP lists the skills below the chart (share, total, rate): click one to hide it.
    /// Data: <see cref="History"/> (a point every 10 min, offline time included and marked) plus a live point.
    /// </summary>
    public sealed class StatsGraphs
    {
        public readonly VisualElement Root;
        enum Tab { Xp, Coins, Level }
        static readonly double[] Ranges = { 3600, 6 * 3600, 24 * 3600, 7 * 24 * 3600 };
        static readonly string[] RangeNames = { "1h", "6h", "24h", "7d" };
        static readonly string[] RangeLong = { "hour", "6 hours", "24 hours", "7 days" };
        /// <summary>Gap between x axis ticks, per range.</summary>
        static readonly double[] TickStep = { 1200, 2 * 3600, 8 * 3600, 2 * 24 * 3600 };

        readonly Game game;
        readonly VisualElement tabs, rangeRow, kpis, legend, rows, offKey;
        readonly LineChart chart;
        readonly Label empty, caption, offText;
        readonly HashSet<string> hidden = new HashSet<string>();
        Tab tab;
        int range = 1;
        float nextDraw;

        // What the hover card shows: the window drawn and one value per visible series.
        List<HistorySample> win;
        readonly List<TipRow> tipRows = new List<TipRow>();
        int tipAt = -1;

        sealed class TipRow
        {
            public string Name;
            public LineChart.Series Series;
            public Func<HistorySample, string> Value;
        }

        public StatsGraphs(Game game)
        {
            this.game = game;
            Root = Ui.Div("card", "stats-graphs");

            var top = Ui.Div("row", "graphs-controls");
            tabs = Ui.Div("seg", "graphs-tabs");
            foreach (Tab t in Enum.GetValues(typeof(Tab)))
            {
                var tt = t;
                tabs.Add(Seg(t == Tab.Xp ? "Experience" : t == Tab.Coins ? "Coins" : "Total level", t, () => { tab = tt; Mark(); }));
            }
            top.Add(tabs);
            rangeRow = Ui.Div("seg", "graphs-ranges");
            for (int i = 0; i < Ranges.Length; i++)
            {
                int ii = i;
                var b = Seg(RangeNames[i], i, () => { range = ii; Mark(); });
                HoverCard.Hint(b, "Last " + RangeLong[i]);
                rangeRow.Add(b);
            }
            top.Add(rangeRow);
            Root.Add(top);

            kpis = Ui.Div("row", "graphs-kpis");
            Root.Add(kpis);

            var frame = Ui.Div("graphs-frame");
            chart = new LineChart { Hovered = Hover };
            frame.Add(chart);
            empty = Ui.Text("Graphs fill in as you play: a point every 10 minutes, offline time included.", "dim", "graphs-empty");
            empty.pickingMode = PickingMode.Ignore;
            frame.Add(empty);
            Root.Add(frame);

            var foot = Ui.Div("row", "graphs-foot");
            caption = Ui.Text("", "dim", "small");
            foot.Add(caption);
            offKey = Ui.Div("row", "graphs-offkey");
            offKey.Add(Ui.Div("graphs-offkey-swatch"));
            offText = Ui.Text("", "dim", "small");
            offKey.Add(offText);
            HoverCard.Hint(offKey, "Shaded on the chart: time you were away, caught up when you came back.");
            foot.Add(offKey);
            Root.Add(foot);

            rows = Ui.Div("graphs-rows");
            Root.Add(rows);
            legend = Ui.Div("graphs-legend");
            Root.Add(legend);
            Mark();
        }

        static Button Seg(string text, object data, Action onClick)
        {
            var b = new Button(onClick) { text = text };
            b.AddToClassList("seg-btn");
            b.userData = data;
            return b;
        }

        void Mark()
        {
            foreach (var c in tabs.Children()) c.EnableInClassList("selected", (Tab)c.userData == tab);
            foreach (var c in rangeRow.Children()) c.EnableInClassList("selected", (int)c.userData == range);
            nextDraw = 0;
        }

        /// <summary>Redraw on the next <see cref="Refresh"/> (e.g. when the panel is shown).</summary>
        public void Invalidate() { nextDraw = 0; }

        // The card's elements are built only when its layout changes (tab, range, which skills are listed and in what
        // order, hidden skills, which change badges show); otherwise every 2 s the live values are written into them.
        long layoutStamp;
        bool rebuild;
        int kpiAt;
        readonly List<KpiBox> kpiBoxes = new List<KpiBox>();
        readonly List<SkillRowView> skillRows = new List<SkillRowView>();
        readonly List<VisualElement> swatches = new List<VisualElement>();
        readonly List<KeyValuePair<double, SkillDef>> gainedBy = new List<KeyValuePair<double, SkillDef>>();
        readonly List<KeyValuePair<double, string>> ticks = new List<KeyValuePair<double, string>>();
        static readonly Comparison<KeyValuePair<double, SkillDef>> MostFirst = (a, b) => b.Key.CompareTo(a.Key);
        static readonly Func<double, string> CompactText = v => Format.Compact(v);
        static readonly Func<double, string> WholeText = v => Math.Round(v).ToString();
        static readonly Func<HistorySample, double> EarnedOf = s => s.Earned;
        static readonly Func<HistorySample, double> LevelOf = s => s.TotalLevel;

        sealed class KpiBox
        {
            public Label Value, Label, Change;
        }

        sealed class SkillRowView
        {
            public Label Share, Total, Rate;
            public VisualElement Fill;
        }

        public void Refresh()
        {
            if (Time.unscaledTime < nextDraw) return;
            nextDraw = Time.unscaledTime + 2f;
            var h = game.State.History;
            var w = h.Window(game.State, game.Content, Ranges[range]);
            var prev = h.Previous(Ranges[range]);
            win = w;
            tipAt = -1;
            tipRows.Clear();
            double t0 = w[0].T, tEnd = w[w.Count - 1].T;
            chart.XSpan = Math.Max(60, Math.Min(Ranges[range], tEnd - t0));
            chart.Lines.Clear();
            chart.Bands.Clear();
            bool none = w.Count < 2;

            gainedBy.Clear();
            double total = 0;
            if (tab == Tab.Xp)
            {
                foreach (var sk in game.Content.SkillList)
                {
                    int i = h.SkillIndex(sk.Id);
                    if (i < 0) continue;
                    double gained = w[w.Count - 1].Xp[i] - w[0].Xp[i];
                    total += gained;
                    if (gained > 0) gainedBy.Add(new KeyValuePair<double, SkillDef>(gained, sk));
                }
                gainedBy.Sort(MostFirst);
            }
            // The layout: what's listed and which change badges exist (their values come later).
            var layout = new Stamp().Add((long)tab).Add(range);
            if (tab == Tab.Xp)
            {
                layout = layout.Add(prev != null && Sum(prev[prev.Count - 1]) - Sum(prev[0]) > 0).Add(gainedBy.Count);
                foreach (var kv in gainedBy) layout = layout.Add(kv.Value).Add(hidden.Contains(kv.Value.Id));
            }
            else if (tab == Tab.Coins) layout = layout.Add(prev != null && prev[prev.Count - 1].Earned - prev[0].Earned > 0);
            else layout = layout.Add(prev != null && prev[prev.Count - 1].TotalLevel - prev[0].TotalLevel > 0);
            rebuild = layout.Changed(ref layoutStamp);
            if (rebuild)
            {
                kpis.Clear();
                rows.Clear();
                legend.Clear();
                kpiBoxes.Clear();
                skillRows.Clear();
                swatches.Clear();
            }
            kpiAt = 0;
            Ui.Show(empty, none);

            foreach (var sp in h.Offline)
                if (sp.End > t0 && sp.Start < tEnd)
                    chart.Bands.Add(new Vector2((float)(Math.Max(sp.Start, t0) - t0), (float)(Math.Min(sp.End, tEnd) - t0)));
            double away = h.OfflineSeconds(t0, tEnd);
            Ui.Show(offKey, away >= 60);
            Ui.SetText(offText, "Offline " + Format.Duration(away));
            if (rebuild || ticks.Count == 0)
            {
                ticks.Clear();
                for (double a = TickStep[range]; a <= Ranges[range] + 1; a += TickStep[range]) ticks.Add(new KeyValuePair<double, string>(a, "-" + Ago(a)));
            }
            chart.SetTicks(ticks);
            string span = none ? "" : " · last " + Format.Duration(tEnd - t0);

            if (tab == Tab.Xp)
            {
                chart.Stacked = true;
                Kpi(Format.Compact(total), "XP gained", prev == null ? 0 : total, prev == null ? 0 : Sum(prev[prev.Count - 1]) - Sum(prev[0]));
                Kpi(Format.Compact(History.PerHour(w, Sum)), "XP per hour");
                if (gainedBy.Count > 0)
                    Kpi(gainedBy[0].Value.Name, "Top skill · " + Format.PercentDone(gainedBy[0].Key / total), 0, 0, "graphs-kpi-name");
                else Kpi("-", "Top skill", 0, 0, "graphs-kpi-name");

                double most = gainedBy.Count > 0 ? gainedBy[0].Key : 1;
                for (int r = 0; r < gainedBy.Count; r++)
                {
                    var kv = gainedBy[r];
                    var sk = kv.Value;
                    int i = h.SkillIndex(sk.Id);
                    bool off = hidden.Contains(sk.Id);
                    if (!off)
                    {
                        var line = new LineChart.Series { Color = Theme.Skill(sk.Id), EndLabel = "+" + Format.Compact(kv.Key) };
                        foreach (var s in w) line.Points.Add(new Vector2((float)(s.T - t0), (float)(s.Xp[i] - w[0].Xp[i])));
                        chart.Lines.Add(line);
                        double from = w[0].Xp[i];
                        tipRows.Add(new TipRow { Name = sk.Name, Series = line, Value = s => "+" + Format.Compact(s.Xp[i] - from) });
                    }
                    double perHour = History.PerHour(w, s => s.Xp[i]);
                    if (rebuild) rows.Add(SkillRow(sk, off));
                    FillSkillRow(skillRows[r], kv.Key, kv.Key / total, kv.Key / most, perHour);
                }
                if (rebuild)
                {
                    Ui.MarkEnds(rows);
                    if (gainedBy.Count == 0) rows.Add(Ui.Text("No XP in this range yet.", "dim", "small"));
                }
                Ui.SetText(caption, "XP gained" + span);
                chart.Redraw(CompactText, null);
            }
            else if (tab == Tab.Coins)
            {
                chart.Stacked = false;
                var bank = new LineChart.Series { Swatch = Legend(0, "tone-gold", "Coins in the bank") };
                var earned = new LineChart.Series { Swatch = Legend(1, "tone-good", "Coins earned in this range (selling, thieving, drops, rewards)") };
                foreach (var s in w)
                {
                    bank.Points.Add(new Vector2((float)(s.T - t0), s.Coins));
                    earned.Points.Add(new Vector2((float)(s.T - t0), s.Earned - w[0].Earned));
                }
                long got = w[w.Count - 1].Earned - w[0].Earned;
                bank.EndLabel = Format.Compact(w[w.Count - 1].Coins);
                earned.EndLabel = "+" + Format.Compact(got);
                chart.Lines.Add(earned);
                chart.Lines.Add(bank);
                long from = w[0].Earned;
                tipRows.Add(new TipRow { Name = "In the bank", Series = bank, Value = s => Format.Compact(s.Coins) });
                tipRows.Add(new TipRow { Name = "Earned", Series = earned, Value = s => "+" + Format.Compact(s.Earned - from) });
                Kpi(Format.Compact(got), "Coins earned", prev == null ? 0 : got, prev == null ? 0 : prev[prev.Count - 1].Earned - prev[0].Earned);
                Kpi(Format.Compact(History.PerHour(w, EarnedOf)), "Coins per hour");
                Kpi(Format.Compact(w[w.Count - 1].Coins), "In the bank");
                Ui.SetText(caption, "Coins" + span);
                chart.Redraw(CompactText, null);
            }
            else
            {
                chart.Stacked = false;
                var lvl = new LineChart.Series { Swatch = Legend(0, "tone-gold", "Total level (all skills)") };
                foreach (var s in w) lvl.Points.Add(new Vector2((float)(s.T - t0), s.TotalLevel));
                lvl.EndLabel = w[w.Count - 1].TotalLevel.ToString();
                chart.Lines.Add(lvl);
                tipRows.Add(new TipRow { Name = "Total level", Series = lvl, Value = s => s.TotalLevel.ToString() });
                int gained = w[w.Count - 1].TotalLevel - w[0].TotalLevel;
                Kpi(w[w.Count - 1].TotalLevel.ToString(), "Total level");
                Kpi("+" + gained, "Levels gained", prev == null ? 0 : gained, prev == null ? 0 : prev[prev.Count - 1].TotalLevel - prev[0].TotalLevel);
                Kpi(Format.Compact(History.PerHour(w, LevelOf) * 24), "Levels per day");
                Ui.SetText(caption, "Total level" + span);
                chart.Redraw(WholeText, null);
            }
            if (rebuild) Ui.MarkEnds(kpis);
        }

        static double Sum(HistorySample s) { double t = 0; foreach (var x in s.Xp) t += x; return t; }

        /// <summary>"20m", "2h", "2d": an x axis tick (whole units, as the steps are).</summary>
        static string Ago(double s)
        {
            if (s >= 86400) return Math.Round(s / 86400) + "d";
            if (s >= 3600) return Math.Round(s / 3600) + "h";
            return Math.Round(s / 60) + "m";
        }

        /// <summary>A tile: big value, label, and the change against the range before when <paramref name="before"/>
        /// is above 0 (else no badge). Built on a rebuild, its texts updated otherwise.</summary>
        void Kpi(string value, string label, double now = 0, double before = 0, string valueClass = null)
        {
            KpiBox k;
            if (rebuild)
            {
                k = new KpiBox();
                var b = Ui.Div("graphs-kpi");
                k.Value = Ui.Text("", "graphs-kpi-value");
                if (valueClass != null) k.Value.AddToClassList(valueClass);
                b.Add(k.Value);
                var sub = Ui.Div("row", "graphs-kpi-sub");
                k.Label = Ui.Text("", "dim", "small");
                sub.Add(k.Label);
                if (before > 0)
                {
                    k.Change = Ui.Text("", "graphs-change");
                    sub.Add(k.Change);
                    HoverCard.Hint(k.Change, "Compared with the " + RangeLong[range] + " before");
                }
                b.Add(sub);
                kpis.Add(b);
                kpiBoxes.Add(k);
            }
            else k = kpiBoxes[kpiAt];
            kpiAt++;
            Ui.SetText(k.Value, value);
            Ui.SetText(k.Label, label); // can move with the values ("Top skill · 42%")
            if (k.Change == null || before <= 0) return;
            double f = now / before - 1;
            Ui.SetText(k.Change, (f >= 0 ? "+" : "-") + Format.PercentDone(Math.Abs(f)));
            k.Change.EnableInClassList("up", f >= 0);
            k.Change.EnableInClassList("down", f < 0);
        }

        /// <summary>A skill's row under the XP chart (icon, name, share, bar, total, rate); click to hide it.</summary>
        VisualElement SkillRow(SkillDef sk, bool off)
        {
            var v = new SkillRowView();
            var r = Ui.Div("row", "graphs-row");
            r.EnableInClassList("off", off);
            r.Add(Art.Sprite(Art.Skill(sk.Id), 0, sk.Name, "graphs-row-icon"));
            var mid = Ui.Div("graphs-row-mid");
            var name = Ui.Div("row", "graphs-row-head");
            name.Add(Ui.Text(sk.Name, "graphs-row-name"));
            v.Share = Ui.Text("", "dim", "small");
            name.Add(v.Share);
            mid.Add(name);
            var bar = Ui.Div("graphs-bar");
            v.Fill = Ui.Div("graphs-bar-fill");
            v.Fill.style.backgroundColor = Theme.Skill(sk.Id);
            bar.Add(v.Fill);
            mid.Add(bar);
            r.Add(mid);
            v.Total = Ui.Text("", "graphs-row-total");
            r.Add(v.Total);
            v.Rate = Ui.Text("", "dim", "small", "graphs-row-rate");
            r.Add(v.Rate);
            HoverCard.Hint(r, off ? "Click to show " + sk.Name + " on the chart" : "Click to hide " + sk.Name + " from the chart");
            var id = sk.Id;
            Ui.OnClick(r, e => { if (!hidden.Remove(id)) hidden.Add(id); nextDraw = 0; });
            skillRows.Add(v);
            return r;
        }

        static void FillSkillRow(SkillRowView v, double gained, double share, double ofMost, double perHour)
        {
            Ui.SetText(v.Share, Format.PercentDone(share));
            v.Fill.style.width = Length.Percent((float)Math.Max(2, ofMost * 100));
            Ui.SetText(v.Total, "+" + Format.Compact(gained));
            Ui.SetText(v.Rate, Format.Compact(perHour) + "/h");
        }

        /// <summary>Pointer over the chart: the nearest sample's values in the hover card; returns its x.</summary>
        double Hover(double x)
        {
            if (win == null || win.Count == 0) return x;
            double t0 = win[0].T;
            int best = 0;
            for (int i = 1; i < win.Count; i++)
                if (Math.Abs(win[i].T - t0 - x) < Math.Abs(win[best].T - t0 - x)) best = i;
            if (best != tipAt)
            {
                tipAt = best;
                var smp = win[best];
                var tip = chart.Tip;
                tip.Clear();
                double ago = win[win.Count - 1].T - smp.T;
                bool away = game.State.History.OfflineSeconds(smp.T - 1, smp.T) > 0;
                tip.Add(Ui.Text((ago < 30 ? "Now" : Format.Duration(ago) + " ago") + (away ? " · offline" : ""), "dim", "small", "chart-tip-time"));
                foreach (var tr in tipRows)
                {
                    var row = Ui.Div("row", "chart-tip-row");
                    var dot = Ui.Div("chart-tip-dot");
                    dot.style.backgroundColor = tr.Series.Resolved;
                    row.Add(dot);
                    row.Add(Ui.Text(tr.Name, "chart-tip-name"));
                    row.Add(Ui.Text(tr.Value(smp), "chart-tip-value"));
                    tip.Add(row);
                }
                Ui.NoPicking(tip);
            }
            return win[best].T - t0;
        }

        /// <summary>Legend row <paramref name="i"/> with a swatch coloured by a USS tone class (built on a rebuild);
        /// returns the swatch for the line's colour.</summary>
        VisualElement Legend(int i, string tone, string text)
        {
            if (!rebuild && i < swatches.Count) return swatches[i];
            var chip = Ui.Div("row", "legend-chip", "legend-static");
            var sw = Ui.Div("legend-swatch", tone);
            chip.Add(sw);
            chip.Add(Ui.Text(text, "legend-name"));
            legend.Add(chip);
            swatches.Add(sw);
            return sw;
        }
    }
}
