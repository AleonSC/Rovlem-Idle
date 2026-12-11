using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Rovlem.Util;

namespace Rovlem.Unity.UI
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
        string category = "Next up";
        float nextBuild;
        long builtStamp;
        readonly Dictionary<AchievementDef, double> progress = new Dictionary<AchievementDef, double>();
        readonly List<RowRefs> rows = new List<RowRefs>();

        sealed class RowRefs
        {
            public AchievementDef Def;
            public Bar Bar;
            public Label Value;
        }

        public AchievementsPanel(Game game) : base("panel", "achievements-panel")
        {
            this.game = game;
            VisualElement col;
            Root.Add(Ui.Header(Art.Badge(Art.Skill("achievements"), "Achievements", "tone-gold"), "Achievements", out col));
            summary = Ui.Text("", "dim", "small");
            col.Add(summary);
            summaryBar = new Bar("bar-xp", "tone-gold");
            col.Add(summaryBar);

            chips = Ui.Div("chip-row");
            foreach (var c in Categories)
            {
                var cat = c;
                var chip = Ui.Div("chip");
                chip.Add(Ui.Text(c, "chip-label"));
                chip.userData = c;
                chip.RegisterCallback<ClickEvent>(e => { category = cat; builtStamp = 0; nextBuild = 0; MarkChips(); });
                chips.Add(chip);
            }
            Root.Add(chips);
            MarkChips();

            var scroll = new Carousel("panel-scroll");
            list = Ui.Div("achievement-list");
            scroll.Add(list);
            Root.Add(scroll);
        }

        void MarkChips()
        {
            foreach (var c in chips.Children()) c.EnableInClassList("selected", (string)c.userData == category);
        }

        public override void OnShow() { builtStamp = 0; nextBuild = 0; }

        public override void Refresh()
        {
            if (Time.unscaledTime < nextBuild) return;
            nextBuild = Time.unscaledTime + 0.5f;
            var st = game.State;
            var all = game.Content.AchievementList;
            int done = 0;
            progress.Clear();
            foreach (var a in all)
            {
                if (st.Achievements.ContainsKey(a.Id)) done++;
                progress[a] = a.Progress(st);
            }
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
                foreach (var a in shown) list.Add(Row(a, st));
                if (shown.Count == 0) list.Add(Ui.Text("Nothing here yet.", "dim", "empty-text"));
                return;
            }
            foreach (var r in rows)
            {
                r.Bar.Set(progress[r.Def]);
                Ui.SetText(r.Value, ValueText(r.Def, st));
            }
        }

        static string ValueText(AchievementDef a, GameState st)
        {
            return Format.Compact(Math.Min(a.Value(st), a.Target)) + " / " + Format.Compact(a.Target);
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
            if (category == "Unlocked") r.Sort((x, y) => st.Achievements[y.Id].CompareTo(st.Achievements[x.Id]));
            return r;
        }

        VisualElement Row(AchievementDef a, GameState st)
        {
            DateTime when;
            bool has = st.Achievements.TryGetValue(a.Id, out when);
            var row = HoverCard.Attach(Ui.Div("achievement-row"), HoverExtra.Achievement, a.Id);
            row.EnableInClassList("unlocked", has);
            var icon = Art.Sprite(Art.Skill(a.IconId), Art.Px1, a.Name, "achievement-icon");
            if (!has) icon.AddToClassList("locked-sprite");
            row.Add(icon);
            var col = Ui.Div("header-col");
            col.Add(Ui.Text(a.Name, "card-title"));
            col.Add(Ui.Text(a.Description, "dim", "small"));
            Bar bar = null;
            if (!has)
            {
                bar = new Bar("bar-thin", "tone-gold");
                if (a.SkillId != null) bar.SetColor(Theme.Skill(a.SkillId));
                bar.Set(progress[a]);
                col.Add(bar);
            }
            row.Add(col);
            var right = Ui.Div("achievement-right");
            var value = Ui.Text(has ? "✔ " + when.ToLocalTime().ToString("d MMM yyyy") : ValueText(a, st), has ? "good-text" : "dim", "small");
            right.Add(value);
            if (!has) rows.Add(new RowRefs { Def = a, Bar = bar, Value = value });
            if (a.RewardCoins > 0) right.Add(Ui.Text(Format.Compact(a.RewardCoins) + "g", "gold-text", "small"));
            row.Add(right);
            return row;
        }
    }
}
