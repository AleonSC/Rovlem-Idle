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
        string builtSig;

        public AchievementsPanel(Game game) : base("panel", "achievements-panel")
        {
            this.game = game;
            var header = Ui.Div("panel-header");
            header.Add(Art.Badge(Art.Skill("achievements"), "Achievements", Theme.Gold));
            var col = Ui.Div("header-col");
            col.Add(Ui.Text("Achievements", "h1"));
            summary = Ui.Text("", "dim", "small");
            col.Add(summary);
            summaryBar = new Bar("bar-xp");
            summaryBar.SetColor(Theme.Gold);
            col.Add(summaryBar);
            header.Add(col);
            Root.Add(header);

            chips = Ui.Div("chip-row");
            foreach (var c in Categories)
            {
                var cat = c;
                var chip = Ui.Div("chip");
                chip.Add(Ui.Text(c, "chip-label"));
                chip.userData = c;
                chip.RegisterCallback<ClickEvent>(e => { category = cat; builtSig = null; MarkChips(); });
                chips.Add(chip);
            }
            Root.Add(chips);
            MarkChips();

            var scroll = new ScrollView();
            scroll.AddToClassList("panel-scroll");
            list = Ui.Div("achievement-list");
            scroll.Add(list);
            Root.Add(scroll);
        }

        void MarkChips()
        {
            foreach (var c in chips.Children()) c.EnableInClassList("selected", (string)c.userData == category);
        }

        public override void OnShow() { builtSig = null; }

        public override void Refresh()
        {
            if (Time.unscaledTime < nextBuild && builtSig != null) return;
            nextBuild = Time.unscaledTime + 0.5f;
            var st = game.State;
            var all = game.Content.AchievementList;
            int done = 0;
            foreach (var a in all) if (st.Achievements.ContainsKey(a.Id)) done++;
            Ui.SetText(summary, done + " / " + all.Count + " unlocked  ·  " + Format.Compact(st.Stats.Get(Stat.CoinsFromAchievements)) + " coins earned from them");
            summaryBar.Set(all.Count == 0 ? 0 : (double)done / all.Count);

            var shown = Pick(all, st);
            // Rebuild only when the rows' text would change.
            var sb = new System.Text.StringBuilder(category);
            foreach (var a in shown) sb.Append('|').Append(a.Id).Append(':').Append(Mathf.Round((float)(a.Progress(st) * 1000)));
            var sig = sb.ToString();
            if (sig == builtSig) return;
            builtSig = sig;
            list.Clear();
            foreach (var a in shown) list.Add(Row(a, st));
            if (shown.Count == 0) list.Add(Ui.Text("Nothing here yet.", "dim", "empty-text"));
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
                r.Sort((x, y) => y.Progress(st).CompareTo(x.Progress(st)));
                if (r.Count > 12) r.RemoveRange(12, r.Count - 12);
            }
            if (category == "Unlocked") r.Sort((x, y) => st.Achievements[y.Id].CompareTo(st.Achievements[x.Id]));
            return r;
        }

        VisualElement Row(AchievementDef a, GameState st)
        {
            DateTime when;
            bool has = st.Achievements.TryGetValue(a.Id, out when);
            var row = Ui.Div("achievement-row");
            row.EnableInClassList("unlocked", has);
            var icon = Art.Sprite(Art.Skill(a.IconId), Art.Px1, a.Name, "achievement-icon");
            if (!has) icon.AddToClassList("locked-sprite");
            row.Add(icon);
            var col = Ui.Div("header-col");
            col.Add(Ui.Text(a.Name, "card-title"));
            col.Add(Ui.Text(a.Description, "dim", "small"));
            if (!has)
            {
                var bar = new Bar("bar-thin");
                bar.SetColor(a.SkillId != null ? Theme.Skill(a.SkillId) : Theme.Gold);
                bar.Set(a.Progress(st));
                col.Add(bar);
            }
            row.Add(col);
            var right = Ui.Div("achievement-right");
            right.Add(Ui.Text(has ? "✔ " + when.ToLocalTime().ToString("d MMM yyyy") : Format.Compact(System.Math.Min(a.Value(st), a.Target)) + " / " + Format.Compact(a.Target),
                has ? "good-text" : "dim", "small"));
            if (a.RewardCoins > 0) right.Add(Ui.Text(Format.Compact(a.RewardCoins) + "g", "gold-text", "small"));
            row.Add(right);
            return row;
        }
    }
}
