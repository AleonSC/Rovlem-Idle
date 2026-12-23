using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The Graphs chapter of the Statistics book, two pages that live as long as the panel: <see cref="XpPage"/> (XP gained
    /// per skill as stacked areas, then the skills: click one to hide it) and <see cref="CoinsPage"/> (coins in the bank and
    /// earned, then total level). One range for all of it: the last hour, 6 hours, day or week. Facts give totals, rates and
    /// the change against the range before; time away is shaded; hover a chart for the values at a time.
    /// Data: <see cref="History"/> (a point every 10 min, time away included and marked) plus a live point.
    /// </summary>
    public sealed class StatsGraphs
    {
        public readonly VisualElement XpPage, CoinsPage;
        static readonly double[] Ranges = { 3600, 6 * 3600, 24 * 3600, 7 * 24 * 3600 };
        static readonly string[] RangeNames = { "1h", "6h", "24h", "7d" };
        static readonly string[] RangeLong = { "hour", "6 hours", "24 hours", "7 days" };
        /// <summary>Gap between x axis ticks, per range.</summary>
        static readonly double[] TickStep = { 1200, 2 * 3600, 8 * 3600, 2 * 24 * 3600 };

        readonly Game game;
        readonly Label xpNote, coinsNote, levelNote, levelChange, awayText;
        /// <summary>The range control on each page (the second shows on upright phones only, where one page is open).</summary>
        readonly VisualElement[] segs = new VisualElement[2];
        readonly VisualElement gains, away, bankSwatch, earnedSwatch, levelSwatch;
        readonly Label xpGained, xpChange, xpHour, topSkill, topShare, earned, earnedChange, earnedHour, bank;
        readonly Plot xp, coins, level;
        readonly HashSet<string> hidden = new HashSet<string>();
        int range = 2;
        float nextDraw;

        /// <summary>The window drawn, shared by the three charts.</summary>
        List<HistorySample> win;

        /// <summary>A chart, its "nothing yet" line, and what its hover card lists.</summary>
        sealed class Plot
        {
            public VisualElement Frame;
            public LineChart Chart;
            public Label Empty;
            public readonly List<TipRow> Tip = new List<TipRow>();
            public int TipAt = -1;
        }

        sealed class TipRow
        {
            public string Name;
            public LineChart.Series Series;
            public Func<HistorySample, string> Value;
        }

        sealed class GainRow
        {
            public VisualElement Root;
            public Label Total, Share;
            public bool Off;
        }

        // The skill rows are built only when what they list changes (which skills, their order, the hidden ones);
        // otherwise every 2 s the live values are written into them.
        long layoutStamp;
        readonly List<GainRow> gainRows = new List<GainRow>();
        readonly List<KeyValuePair<double, SkillDef>> gainedBy = new List<KeyValuePair<double, SkillDef>>();
        readonly List<KeyValuePair<double, string>> ticks = new List<KeyValuePair<double, string>>();
        static readonly Comparison<KeyValuePair<double, SkillDef>> MostFirst = (a, b) => b.Key.CompareTo(a.Key);
        static readonly Func<double, string> CompactText = v => Format.Compact(v);
        static readonly Func<double, string> WholeText = v => Format.Whole(v);
        static readonly Func<HistorySample, double> EarnedOf = s => s.Earned;
        static readonly Func<HistorySample, double> LevelOf = s => s.TotalLevel;

        public StatsGraphs(Game game)
        {
            this.game = game;

            XpPage = Ui.Div("stats-graph-page");
            XpPage.Add(Head("Experience", out xpNote, 0));
            var facts = Ui.Div("book-facts");
            Label none;
            Book.Fact(facts, "XP gained", null, out xpGained, out xpChange);
            Book.Fact(facts, "XP per hour", null, out xpHour, out none);
            Book.Fact(facts, "Top skill", null, out topSkill, out topShare);
            XpPage.Add(facts);
            xp = MakePlot(XpPage, "xp");
            xp.Chart.Stacked = true;
            xp.Chart.BandText = "away";
            XpPage.Add(Book.Heading("By skill", "click one to hide it"));
            gains = Ui.Div("stats-gains");
            XpPage.Add(gains);
            Ui.MarkEnds(XpPage);

            CoinsPage = Ui.Div("stats-graph-page");
            CoinsPage.Add(Head("Coins", out coinsNote, 1));
            facts = Ui.Div("book-facts");
            Book.Fact(facts, "Earned", null, out earned, out earnedChange);
            Book.Fact(facts, "Per hour", null, out earnedHour, out none);
            Book.Fact(facts, "In the bank", null, out bank, out none);
            CoinsPage.Add(facts);
            coins = MakePlot(CoinsPage, "coins");
            var key = Ui.Div("stats-key");
            bankSwatch = Key(key, "stats-key-bank", "In the bank");
            earnedSwatch = Key(key, "stats-key-earned", "Earned in this range");
            away = Ui.Div("stats-key-item");
            away.Add(Ui.Div("stats-key-away"));
            awayText = Ui.Text("", "stats-key-text");
            away.Add(awayText);
            HoverCard.Hint(away, "Shaded on the charts: time you were away, caught up when you came back.");
            key.Add(away);
            CoinsPage.Add(key);
            Label title;
            var head = Book.Heading("Total level", "", out title, out levelNote);
            levelChange = Ui.Text("", "stats-change", "hidden");
            head.Insert(2, levelChange);
            CoinsPage.Add(head);
            level = MakePlot(CoinsPage, "level");
            level.Chart.Zoomed = true;
            levelSwatch = Ui.Div("stats-key-level", "chart-probe"); // no key for one line: only its colour
            CoinsPage.Add(levelSwatch);
            Ui.MarkEnds(CoinsPage);
            Pick(range);
        }

        VisualElement Head(string text, out Label note, int page)
        {
            Label title;
            var h = Book.Heading(text, "", out title, out note);
            h.AddToClassList("stats-ranged");
            if (page == 0) note.AddToClassList("stats-range-note"); // the control beside it says the same
            var hints = Array.ConvertAll(RangeLong, l => "Last " + l);
            segs[page] = Book.Seg(RangeNames, hints, Pick, "stats-range-" + page);
            h.Add(segs[page]);
            return h;
        }

        void Pick(int i)
        {
            range = i;
            foreach (var s in segs) Book.MarkSeg(s, i);
            nextDraw = 0;
        }

        Plot MakePlot(VisualElement page, string cls)
        {
            var p = new Plot { Chart = new LineChart(), Frame = Ui.Div("stats-plot", "stats-plot-" + cls) };
            p.Chart.Hovered = x => Hover(p, x);
            p.Frame.Add(p.Chart);
            p.Empty = Ui.Text("Fills in as you play: a point every 10 minutes, time away included.", "stats-plot-empty");
            p.Empty.pickingMode = PickingMode.Ignore;
            p.Frame.Add(p.Empty);
            page.Add(p.Frame);
            return p;
        }

        /// <summary>A line of the key; returns its swatch, whose colour (USS) is the line's.</summary>
        static VisualElement Key(VisualElement key, string swatch, string text)
        {
            var item = Ui.Div("stats-key-item");
            var sw = Ui.Div("stats-key-swatch", swatch);
            item.Add(sw);
            item.Add(Ui.Text(text, "stats-key-text"));
            key.Add(item);
            return sw;
        }

        /// <summary>Redraw on the next <see cref="Refresh"/> (e.g. when a page is opened).</summary>
        public void Invalidate() { nextDraw = 0; }

        /// <summary>Every 2 s, whichever of the pages is in the book.</summary>
        public void Refresh()
        {
            if (Time.unscaledTime < nextDraw) return;
            nextDraw = Time.unscaledTime + 2f;
            var h = game.State.History;
            win = h.Window(game.State, game.Content, Ranges[range]);
            var prev = h.Previous(Ranges[range]);
            double t0 = win[0].T, tEnd = win[win.Count - 1].T, span = tEnd - t0;
            double gone = h.OfflineSeconds(t0, tEnd);

            ticks.Clear();
            for (double a = TickStep[range]; a <= Ranges[range] + 1; a += TickStep[range]) ticks.Add(new KeyValuePair<double, string>(a, Ago(a) + " ago"));
            // How far back it really goes, while there isn't a whole range of it yet.
            string note = win.Count < 2 ? "" : span < Ranges[range] * 0.95 ? "last " + Format.Duration(span) + ", so far" : "last " + RangeLong[range];
            Ui.SetText(xpNote, note);
            Ui.SetText(coinsNote, note);

            if (XpPage.parent != null)
            {
                Start(xp, span, t0, tEnd);
                Xp(prev, t0);
            }
            if (CoinsPage.parent == null) return;
            Start(coins, span, t0, tEnd);
            Coins(prev, t0);
            Ui.Show(away, gone >= 60);
            Ui.SetText(awayText, "Away " + Format.Duration(gone));
            Start(level, span, t0, tEnd);
            Level(prev, t0);
        }

        /// <summary>Clears a chart for its new lines and shades the time away.</summary>
        void Start(Plot p, double span, double t0, double tEnd)
        {
            p.TipAt = -1;
            p.Tip.Clear();
            p.Chart.XSpan = Math.Max(60, Math.Min(Ranges[range], span));
            p.Chart.Lines.Clear();
            p.Chart.Bands.Clear();
            p.Chart.SetTicks(ticks);
            foreach (var sp in game.State.History.Offline)
                if (sp.End > t0 && sp.Start < tEnd)
                    p.Chart.Bands.Add(new Vector2((float)(Math.Max(sp.Start, t0) - t0), (float)(Math.Min(sp.End, tEnd) - t0)));
            Ui.Show(p.Empty, win.Count < 2);
            p.Frame.EnableInClassList("blank", win.Count < 2);
        }

        void Xp(List<HistorySample> prev, double t0)
        {
            var h = game.State.History;
            var last = win[win.Count - 1];
            gainedBy.Clear();
            double total = 0;
            foreach (var sk in game.Content.SkillList)
            {
                int i = h.SkillIndex(sk.Id);
                if (i < 0) continue;
                double gained = last.Xp[i] - win[0].Xp[i];
                total += gained;
                if (gained > 0) gainedBy.Add(new KeyValuePair<double, SkillDef>(gained, sk));
            }
            gainedBy.Sort(MostFirst);

            Ui.SetText(xpGained, Format.Compact(total));
            Change(xpChange, total, prev == null ? 0 : Sum(prev[prev.Count - 1]) - Sum(prev[0]));
            Ui.SetText(xpHour, Format.Compact(History.PerHour(win, Sum)));
            Ui.SetText(topSkill, gainedBy.Count > 0 ? gainedBy[0].Value.Name : "-");
            Book.SetNote(topShare, gainedBy.Count > 0 ? Share(gainedBy[0].Key / total) + " of it" : "");

            var layout = new Stamp().Add(gainedBy.Count);
            foreach (var kv in gainedBy) layout = layout.Add(kv.Value).Add(hidden.Contains(kv.Value.Id));
            bool rebuild = layout.Changed(ref layoutStamp);
            if (rebuild)
            {
                gains.Clear();
                gainRows.Clear();
                if (gainedBy.Count == 0) gains.Add(Ui.Text("No XP in this range yet.", "stats-gains-none"));
            }
            // The areas stack in the list's order, the biggest on top.
            for (int r = 0; r < gainedBy.Count; r++)
            {
                double gained = gainedBy[r].Key;
                var sk = gainedBy[r].Value;
                int i = h.SkillIndex(sk.Id);
                if (rebuild) gainRows.Add(Gain(sk));
                var row = gainRows[r];
                Ui.SetText(row.Total, Format.Compact(gained));
                Ui.SetText(row.Share, Share(gained / total));
                HoverCard.Hint(row.Root, sk.Name + ": " + Format.Compact(History.PerHour(win, s => s.Xp[i])) + " XP an hour. Click to "
                    + (row.Off ? "show it on the chart" : "hide it from the chart"));
                if (row.Off) continue;
                double from = win[0].Xp[i];
                var line = new LineChart.Series { Color = Theme.Ink(sk), EndLabel = "+" + Format.Compact(gained) };
                foreach (var s in win) line.Points.Add(new Vector2((float)(s.T - t0), (float)(s.Xp[i] - from)));
                xp.Chart.Lines.Add(line);
                xp.Tip.Add(new TipRow { Name = sk.Name, Series = line, Value = s => "+" + Format.Compact(s.Xp[i] - from) });
            }
            xp.Chart.Redraw(CompactText);
        }

        void Coins(List<HistorySample> prev, double t0)
        {
            var last = win[win.Count - 1];
            long from = win[0].Earned, got = last.Earned - from;
            var held = new LineChart.Series { Swatch = bankSwatch, EndLabel = Format.Compact(last.Coins) };
            var made = new LineChart.Series { Swatch = earnedSwatch, EndLabel = "+" + Format.Compact(got) };
            foreach (var s in win)
            {
                held.Points.Add(new Vector2((float)(s.T - t0), s.Coins));
                made.Points.Add(new Vector2((float)(s.T - t0), s.Earned - from));
            }
            coins.Chart.Lines.Add(held);
            coins.Chart.Lines.Add(made);
            coins.Tip.Add(new TipRow { Name = "In the bank", Series = held, Value = s => Format.Compact(s.Coins) });
            coins.Tip.Add(new TipRow { Name = "Earned", Series = made, Value = s => "+" + Format.Compact(s.Earned - from) });
            Ui.SetText(earned, Format.Compact(got));
            Change(earnedChange, got, prev == null ? 0 : prev[prev.Count - 1].Earned - prev[0].Earned);
            Ui.SetText(earnedHour, Format.Compact(History.PerHour(win, EarnedOf)));
            Ui.SetText(bank, Format.Compact(last.Coins));
            coins.Chart.Redraw(CompactText);
        }

        void Level(List<HistorySample> prev, double t0)
        {
            var last = win[win.Count - 1];
            int got = last.TotalLevel - win[0].TotalLevel;
            var line = new LineChart.Series { Swatch = levelSwatch, EndLabel = Format.Whole(last.TotalLevel) };
            foreach (var s in win) line.Points.Add(new Vector2((float)(s.T - t0), s.TotalLevel));
            level.Chart.Lines.Add(line);
            level.Tip.Add(new TipRow { Name = "Total level", Series = line, Value = s => Format.Whole(s.TotalLevel) });
            Ui.SetText(levelNote, "+" + got + "  ·  " + Format.Compact(History.PerHour(win, LevelOf) * 24) + " a day");
            Change(levelChange, got, prev == null ? 0 : prev[prev.Count - 1].TotalLevel - prev[0].TotalLevel);
            level.Chart.Redraw(WholeText);
        }

        static double Sum(HistorySample s) { double t = 0; foreach (var x in s.Xp) t += x; return t; }

        /// <summary>A share as a whole percent; a sliver reads "&lt;1%", not "0%".</summary>
        public static string Share(double f)
        {
            return f > 0 && f < 0.005 ? "<1%" : Format.PercentDone(f + 0.005);
        }

        /// <summary>"20m", "2h", "2d": an x axis tick (whole units, as the steps are).</summary>
        static string Ago(double s)
        {
            if (s >= 86400 * 2) return Math.Round(s / 86400) + "d";
            if (s >= 3600) return Math.Round(s / 3600) + "h";
            return Math.Round(s / 60) + "m";
        }

        /// <summary>"+12% vs 24h before", green or red; nothing when there is no range before to compare with.</summary>
        void Change(Label l, double now, double before)
        {
            double f = before > 0 ? now / before - 1 : 0;
            Book.SetNote(l, before > 0 ? (f >= 0 ? "+" : "-") + Format.PercentDone(Math.Abs(f)) + " vs " + RangeNames[range] + " before" : "");
            l.EnableInClassList("good-text", f >= 0);
            l.EnableInClassList("danger-text", f < 0);
        }

        /// <summary>A skill under the XP chart (its colour, icon, name, XP gained and share); click to hide it.</summary>
        GainRow Gain(SkillDef sk)
        {
            var id = sk.Id;
            var v = new GainRow { Root = Ui.Div("stats-gain"), Off = hidden.Contains(id) };
            v.Root.EnableInClassList("off", v.Off);
            var sw = Ui.Div("stats-gain-swatch");
            sw.style.backgroundColor = Theme.Ink(sk);
            v.Root.Add(sw);
            v.Root.Add(Art.Sprite(Art.Skill(id), 0, sk.Name, "stats-gain-icon"));
            v.Root.Add(Ui.Text(sk.Name, "stats-gain-name"));
            v.Total = Ui.Text("", "stats-gain-total");
            v.Root.Add(v.Total);
            v.Share = Ui.Text("", "stats-gain-share");
            v.Root.Add(v.Share);
            Ui.OnClick(v.Root, e => { if (!hidden.Remove(id)) hidden.Add(id); nextDraw = 0; });
            gains.Add(v.Root);
            return v;
        }

        /// <summary>Pointer over a chart: the nearest sample's values in its card; returns that sample's x.</summary>
        double Hover(Plot p, double x)
        {
            if (win == null || win.Count == 0) return x;
            double t0 = win[0].T;
            int best = 0;
            for (int i = 1; i < win.Count; i++)
                if (Math.Abs(win[i].T - t0 - x) < Math.Abs(win[best].T - t0 - x)) best = i;
            if (best != p.TipAt)
            {
                p.TipAt = best;
                var smp = win[best];
                var tip = p.Chart.Tip;
                tip.Clear();
                double ago = win[win.Count - 1].T - smp.T;
                bool away = game.State.History.OfflineSeconds(smp.T - 1, smp.T) > 0;
                tip.Add(Ui.Text((ago < 30 ? "Now" : Format.Duration(ago) + " ago") + (away ? "  ·  away" : ""), "chart-tip-time"));
                foreach (var tr in p.Tip)
                {
                    var row = Ui.Div("chart-tip-row");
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
    }
}
