using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Every achievement with live progress, grouped by category (chips), unlocked ones in gold with the
    /// date. "Next up" sorts the closest unfinished ones first. Rows rebuild twice a second.
    /// </summary>
    public sealed class AchievementsPanel : Panel
    {
        static readonly string[] Categories = { "Next up", "All", "Skills", "Combat", "Collection", "Wealth", "Unlocked" };
        readonly Game game;
        readonly Label summary;
        readonly Bar summaryBar;
        readonly VisualElement chips;
        readonly VisualElement list;
        readonly Label unlockedCount;
        string category = "Next up";
        Throttle buildCheck;
        long builtStamp;
        /// <summary>Each achievement's value this refresh (AchievementDef.Value, read once) and its progress from it.</summary>
        readonly Dictionary<AchievementDef, double> values = new Dictionary<AchievementDef, double>();
        readonly Dictionary<AchievementDef, double> progress = new Dictionary<AchievementDef, double>();
        readonly List<RowRefs> rows = new List<RowRefs>();

        sealed class RowRefs
        {
            public AchievementDef Def;
            public Bar Bar;
            public Label Value;
            public long Stamp;
        }

        public AchievementsPanel(Game game) : base("panel", "achievements-panel")
        {
            this.game = game;
            VisualElement titleRow, col;
            Root.Add(Banner.Head(Art.Sprite(Art.Skill("achievements"), 0, "Achievements"), "Achievements", out titleRow, out col));
            summaryBar = new Bar("bar-xp", "tone-gold");
            col.Add(summaryBar);
            summary = Ui.Text("", "dim", "small");
            col.Add(summary);
            chips = Ui.Div("achievement-chips");
            foreach (var c in Categories)
            {
                var cat = c;
                var chip = Ui.Div("banner-chip");
                chip.Add(Ui.Text(c.ToUpperInvariant(), "banner-chip-label"));
                if (c == "Unlocked")
                {
                    unlockedCount = Banner.Tag("", "small", "off", "achievement-chip-count");
                    chip.Add(unlockedCount);
                }
                chip.userData = c;
                Ui.OnClick(chip, e => { category = cat; builtStamp = 0; buildCheck.Reset(); MarkChips(); });
                chips.Add(chip);
            }
            Root.Add(chips);
            MarkChips();

            var scroll = new Carousel("panel-scroll");
            list = Ui.Div("achievement-list");
            scroll.Add(list);
            Root.Add(scroll);
        }

        void MarkChips() { Ui.MarkSelected(chips, category); }

        // The rows are rebuilt only when which show (or what's unlocked) changed, so opening keeps them.
        public override void OnShow() { buildCheck.Reset(); }

        public override void Refresh()
        {
            if (!buildCheck.Due(0.5f)) return;
            var st = game.State;
            var all = game.Content.AchievementList;
            int done = 0;
            progress.Clear();
            foreach (var a in all)
            {
                if (st.Achievements.ContainsKey(a.Id)) done++;
                double v = a.Value(st);
                values[a] = v;
                progress[a] = Math.Min(1, Math.Max(0, v) / a.Target); // as AchievementDef.Progress, without reading Value again
            }
            Ui.SetText(unlockedCount, done.ToString());
            Ui.SetText(summary, done + " / " + all.Count + " unlocked  ·  " + Format.Compact(st.Stats.Get(Stat.CoinsFromAchievements)) + " coins earned from them");
            summaryBar.Set(all.Count == 0 ? 0 : (double)done / all.Count);

            var shown = Pick(all, st);
            // Rebuild only when which rows show (or their order, or what's unlocked) changed; else update in place.
            var sig = new Stamp().Add(category).Add(done);
            foreach (var a in shown) sig = sig.Add(a);
            if (sig.Changed(ref builtStamp))
            {
                list.Clear();
                rows.Clear();
                // Unfinished ones, then unlocked ones, each under a section title.
                bool lockedHead = false, unlockedHead = false;
                foreach (var a in shown)
                {
                    bool has = st.Achievements.ContainsKey(a.Id);
                    if (!has && !lockedHead)
                    {
                        lockedHead = true;
                        list.Add(category == "Next up" ? Banner.Section("Next up", "closest first", "achievement-section")
                                                       : Banner.Section("In progress", null, "achievement-section"));
                    }
                    if (has && !unlockedHead)
                    {
                        unlockedHead = true;
                        list.Add(Banner.Section("Unlocked", category == "Unlocked" ? "newest first" : null, "achievement-section"));
                    }
                    list.Add(Row(a, st));
                }
                if (shown.Count == 0) list.Add(Ui.Text("Nothing here yet.", "dim", "empty-text"));
                return;
            }
            foreach (var r in rows)
            {
                r.Bar.Set(progress[r.Def]);
                if (new Stamp().Add(values[r.Def]).Changed(ref r.Stamp)) Ui.SetText(r.Value, ValueText(r.Def));
            }
        }

        string ValueText(AchievementDef a)
        {
            return Format.Compact(Math.Min(values[a], a.Target)) + " / " + Format.Compact(a.Target);
        }

        List<AchievementDef> Pick(List<AchievementDef> all, GameState st)
        {
            var r = new List<AchievementDef>();
            foreach (var a in all)
            {
                bool has = st.Achievements.ContainsKey(a.Id);
                if (category == "Unlocked" ? has : category == "Next up" ? !has : category == "All" || a.Category == category) r.Add(a);
            }
            if (category == "Next up")
            {
                r.Sort((x, y) => progress[y].CompareTo(progress[x]));
                if (r.Count > 12) r.RemoveRange(12, r.Count - 12);
            }
            // Elsewhere unfinished ones come first (each under its own section title), keeping content order.
            if (category != "Next up" && category != "Unlocked")
                Ui.StableSort(r, (x, y) => st.Achievements.ContainsKey(x.Id).CompareTo(st.Achievements.ContainsKey(y.Id)));
            if (category == "Unlocked") r.Sort((x, y) => st.Achievements[y.Id].CompareTo(st.Achievements[x.Id]));
            return r;
        }

        VisualElement Row(AchievementDef a, GameState st)
        {
            DateTime when;
            bool has = st.Achievements.TryGetValue(a.Id, out when);
            // Banner row: a gold card once unlocked, a dim one (dimmed icon) while not; the icon in a well.
            var row = HoverCard.Attach(has ? Banner.Card("achievement-row") : Banner.Card("dim", "achievement-row"), HoverExtra.Achievement, a.Id);
            row.EnableInClassList("unlocked", has);
            var icon = Art.Sprite(Art.Skill(a.IconId), Art.Px1, a.Name, "achievement-icon");
            row.Add(Banner.Well(icon, "achievement-well"));
            var col = Ui.Div("header-col");
            col.Add(Ui.Text(a.Name, "h2"));
            col.Add(Ui.Text(a.Description, "dim", "small"));
            Bar bar = null;
            if (!has)
            {
                bar = new Bar("achievement-bar", "tone-gold");
                if (a.SkillId != null) bar.SetColor(Theme.Skill(a.SkillId));
                bar.Set(progress[a]);
                col.Add(bar);
            }
            row.Add(col);
            var right = Ui.Div("achievement-right");
            if (has)
            {
                // The tick is art: the font has no such glyph.
                var date = Ui.Div("row", "achievement-when");
                date.Add(Art.Sprite(Art.Load("Ui", "icon_success"), 0, "Unlocked", "achievement-check"));
                date.Add(Ui.Text(when.ToLocalTime().ToString("d MMM yyyy"), "good-text", "small"));
                right.Add(date);
            }
            else
            {
                var value = Ui.Text(ValueText(a), "dim", "small");
                right.Add(value);
                var refs = new RowRefs { Def = a, Bar = bar, Value = value };
                new Stamp().Add(values[a]).Changed(ref refs.Stamp);
                rows.Add(refs);
            }
            if (a.RewardCoins > 0)
            {
                var reward = Banner.Tag(Format.Compact(a.RewardCoins) + " COINS", "small");
                reward.EnableInClassList("soft", !has);
                right.Add(reward);
            }
            row.Add(right);
            return row;
        }
    }
}
