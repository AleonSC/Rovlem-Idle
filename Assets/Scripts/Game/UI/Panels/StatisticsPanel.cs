using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Rovlem.Util;

namespace Rovlem.Unity.UI
{
    /// <summary>Lifetime statistics: general, per skill, combat and per item. Values refresh twice a second.</summary>
    public sealed class StatisticsPanel : Panel
    {
        readonly Game game;
        readonly VisualElement body;
        readonly List<KeyValuePair<Label, Func<string>>> rows = new List<KeyValuePair<Label, Func<string>>>();
        float nextRefresh;
        int builtItems = -1;

        public StatisticsPanel(Game game) : base("panel", "stats-panel")
        {
            this.game = game;
            Label sub;
            Bar bar;
            Root.Add(LogUi.Header("statistics", "Statistics", "tone-steel", out sub, out bar));
            Ui.Show(bar, false);
            Ui.SetText(sub, "Lifetime totals for " + game.State.ProfileName);
            var scroll = new Carousel("panel-scroll");
            body = Ui.Div("log-body");
            scroll.Add(body);
            Root.Add(scroll);
        }

        public override void OnShow() { builtItems = -1; nextRefresh = 0; }

        public override void Refresh()
        {
            if (UnityEngine.Time.unscaledTime < nextRefresh) return;
            nextRefresh = UnityEngine.Time.unscaledTime + 0.5f;
            int items = Completion.Of(game.Content, game.State).Items.Found;
            if (items != builtItems) { builtItems = items; Build(); }
            foreach (var r in rows) Ui.SetText(r.Key, r.Value());
        }

        void Build()
        {
            body.Clear();
            rows.Clear();
            var st = game.State;
            var s = st.Stats;
            var c = game.Content;

            // ---- General ----
            var gen = Card("General");
            Row(gen, "Time played", () => Format.Duration(st.PlayTimeSeconds));
            Row(gen, "Time away", () => Format.Duration(s.Get(Stat.OfflineSeconds)));
            Row(gen, "Profile created", () => st.CreatedUtc.ToLocalTime().ToString("d MMM yyyy"));
            Row(gen, "Total level", () => st.TotalLevel(c).ToString());
            Row(gen, "Total XP", () => Format.Whole(TotalXp()));
            Row(gen, "Items obtained", () => Format.Whole(Sum("item.gained.")));
            Row(gen, "Coins from selling", () => Format.Whole(s.Get(Stat.CoinsFromSales)));
            Row(gen, "Overtime booked", () => Format.Whole(s.Get(Stat.OvertimeShifts)) + "h");
            Row(gen, "Coins paid for overtime", () => Format.Whole(s.Get(Stat.OvertimeCoins)));
            Row(gen, "Foreman trips", () => Format.Whole(s.Get(Stat.ForemanTripsTotal)));
            Row(gen, "Clicks", () => Format.Whole(Sum("skill.clicks.") + s.Get(Stat.CombatClicks)));
            Row(gen, "Foraging junk", () => Format.Whole(Sum("skill.junk.")));
            Row(gen, "Pets found", () => st.Pets.Count + " / " + c.PetList.Count);
            Row(gen, "Wish orbs found", () => Format.Whole(s.Get(Stat.WishOrbsFound)));
            Row(gen, "Completion", () => Format.PercentDone(Completion.Of(c, st).Overall.Fraction));

            // ---- Skills table ----
            var sk = Card("Skills");
            var head = Ui.Div("stat-table-row", "stat-table-head");
            foreach (var h in new[] { "Skill", "Level", "Actions", "Time" })
                head.Add(Ui.Text(h, "stat-cell", h == "Skill" ? "stat-cell-name" : "stat-cell-num"));
            sk.Add(head);
            foreach (var skill in c.SkillList)
            {
                var id = skill.Id;
                var row = Ui.Div("stat-table-row");
                var name = Ui.Div("stat-cell", "stat-cell-name", "row");
                name.Add(Art.Sprite(Art.Skill(id), Art.Px1, skill.Name, "inline-icon"));
                name.Add(Ui.Text(skill.Name));
                row.Add(name);
                Cell(row, () => st.Level(id).ToString());
                Cell(row, () => Format.Compact(s.Get(Stat.SkillActions(id))));
                Cell(row, () => Format.Duration(s.Get(Stat.SkillSeconds(id))));
                sk.Add(row);
            }

            // ---- Combat ----
            var cb = Card("Combat");
            Row(cb, "Time fighting", () => Format.Duration(s.Get(Stat.CombatSeconds)));
            Row(cb, "Monsters killed", () => Format.Whole(Sum("combat.kills.")));
            foreach (var m in c.MonsterList)
            {
                var id = m.Id;
                Row(cb, m.Name, () => Format.Whole(s.Get(Stat.Kills(id))));
            }
            Row(cb, "Hit rate", () =>
            {
                double h = s.Get(Stat.Hits), total = h + s.Get(Stat.Misses);
                return total == 0 ? "-" : Format.PercentDone(h / total);
            });
            Row(cb, "Damage dealt", () => Format.Whole(s.Get(Stat.DamageDealt)));
            Row(cb, "Spells cast", () => Format.Whole(s.Get(Stat.SpellsCast)));
            Row(cb, "Arrows fired", () => Format.Whole(s.Get(Stat.ArrowsFired)));
            Row(cb, "Critical hits", () => Format.Whole(s.Get(Stat.Crits)));
            Row(cb, "Counter-attacks", () => Format.Whole(s.Get(Stat.Counters)));
            Row(cb, "Damage taken", () => Format.Whole(s.Get(Stat.DamageTaken)));
            Row(cb, "HP healed by lifesteal", () => Format.Whole(s.Get(Stat.HpLeeched)));
            Row(cb, "Double loot kills", () => Format.Whole(s.Get(Stat.DoubleLoot)));
            Row(cb, "Skill points spent", () => Format.Whole(s.Get(Stat.TalentRanks)));
            Row(cb, "Food eaten", () => Format.Whole(s.Get(Stat.FoodEaten)));
            Row(cb, "Deaths", () => Format.Whole(s.Get(Stat.Deaths)));
            Row(cb, "Totems used", () => Format.Whole(s.Get(Stat.TotemsUsed)));
            Row(cb, "XP from outfits", () => Format.Whole(s.Get(Stat.OutfitXp)));
            Row(cb, "XP from jewellery", () => Format.Whole(s.Get(Stat.JewelleryXp)));

            // ---- Thieving: Stature ----
            var tb = Card("Thieving");
            Row(tb, "Times caught", () => Format.Whole(s.Get(Stat.SkillFails("thieving"))));
            Row(tb, "Stature lost", () => Format.Whole(s.Get(Stat.TheftDamage)));
            Row(tb, "Knocked out", () => Format.Whole(s.Get(Stat.KnockedOut)));
            Row(tb, "Tea drunk", () => Format.Whole(s.Get(Stat.TeaDrunk)));
            Row(tb, "Stature restored by tea", () => Format.Whole(s.Get(Stat.StatureRestored)));

            // ---- Items ----
            var it = Card("Items obtained");
            bool any = false;
            foreach (var item in c.ItemList)
            {
                var id = item.Id;
                if (!Completion.HasItem(st, id)) continue;
                any = true;
                var row = Ui.Div("stat-row");
                var name = Ui.Div("row", "stat-name");
                name.Add(Art.Sprite(Art.Item(id), Art.Px1, item.Name, "inline-icon"));
                name.Add(WikiLinks.Item(c, id));
                row.Add(name);
                var v = Ui.Text("", "stat-value");
                row.Add(v);
                rows.Add(new KeyValuePair<Label, Func<string>>(v, () => Format.Whole(s.Get(Stat.ItemGained(id)))));
                it.Add(row);
            }
            if (!any) it.Add(Ui.Text("Nothing obtained yet.", "dim"));

            foreach (var r in rows) Ui.SetText(r.Key, r.Value());
        }

        double TotalXp()
        {
            double t = 0;
            foreach (var kv in game.State.Skills) t += kv.Value.Xp;
            return t;
        }

        double Sum(string prefix) { return game.State.Stats.SumPrefix(prefix); }

        VisualElement Card(string title)
        {
            var card = Ui.Div("card", "log-section");
            card.Add(Ui.Text(title.ToUpperInvariant(), "tooltip-section", "log-section-title")); // same headings as the cards
            body.Add(card);
            return card;
        }

        void Row(VisualElement card, string label, Func<string> value)
        {
            var row = Ui.Div("stat-row");
            row.Add(Ui.Text(label, "stat-name"));
            var v = Ui.Text("", "stat-value");
            row.Add(v);
            rows.Add(new KeyValuePair<Label, Func<string>>(v, value));
            card.Add(row);
        }

        void Cell(VisualElement row, Func<string> value)
        {
            var l = Ui.Text("", "stat-cell", "stat-cell-num");
            row.Add(l);
            rows.Add(new KeyValuePair<Label, Func<string>>(l, value));
        }
    }
}
