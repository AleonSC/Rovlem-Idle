using System.Collections.Generic;
using UnityEngine.UIElements;
using Rovlem.Util;

namespace Rovlem.Unity.UI
{
    /// <summary>
    /// The shop: an Upgrades tab (per skill: tool tiers, repeatable know-how, extra workers) and a Sell
    /// tab (every sellable bank item with sell 1 / 10 / all). Upgrade cards rebuild only when coins,
    /// owned upgrades or the skill's level change; sell rows only when the set of items changes.
    /// </summary>
    public sealed class ShopPanel : Panel
    {
        readonly Game game;
        readonly Toasts toasts;
        readonly Button upgradesTab, sellTab;
        readonly VisualElement upgradesView, sellView;
        readonly VisualElement skillChips;
        readonly VisualElement upgradeBody;
        readonly VisualElement sellList;
        readonly Label sellSummary;
        readonly Dictionary<string, SellRow> sellRows = new Dictionary<string, SellRow>();
        readonly List<string> shopSkills = new List<string>();
        string skillId;
        string upgradeSig;
        bool sellDirty = true;
        bool selling;

        sealed class SellRow
        {
            public VisualElement Root;
            public Label Count;
            public Label Total;
            public readonly List<Button> Buttons = new List<Button>();
        }

        public ShopPanel(Game game, Toasts toasts) : base("panel", "shop-panel")
        {
            this.game = game;
            this.toasts = toasts;
            game.State.Bank.Changed += (id, delta) => sellDirty = true;
            foreach (var s in game.Content.SkillList)
                if (game.Content.UpgradesForSkill(s.Id).Count > 0) shopSkills.Add(s.Id);

            var header = Ui.Div("panel-header");
            header.Add(Art.Badge(Art.Skill("shop"), "Shop", Theme.Gold));
            var col = Ui.Div("header-col");
            col.Add(Ui.Text("Shop", "h1"));
            col.Add(Ui.Text("Sell your goods, then spend the coins on faster skills.", "dim", "small"));
            header.Add(col);
            var tabs = Ui.Div("tabs");
            upgradesTab = Ui.Btn("Upgrades", () => SetTab(false), "tab");
            sellTab = Ui.Btn("Sell", () => SetTab(true), "tab");
            tabs.Add(upgradesTab);
            tabs.Add(sellTab);
            header.Add(tabs);
            Root.Add(header);

            // ---- Upgrades ----
            upgradesView = Ui.Div("shop-view");
            skillChips = Ui.Div("chip-row");
            foreach (var id in shopSkills)
            {
                var sid = id;
                var chip = Ui.Div("chip");
                chip.Add(Art.Sprite(Art.Skill(sid), Art.Px1, game.Content.Skill(sid).Name, "chip-icon"));
                chip.Add(Ui.Text(game.Content.Skill(sid).Name, "chip-label"));
                chip.userData = sid;
                chip.RegisterCallback<ClickEvent>(e => SelectSkill(sid));
                skillChips.Add(chip);
            }
            upgradesView.Add(skillChips);
            var scroll = new ScrollView();
            scroll.AddToClassList("panel-scroll");
            upgradeBody = Ui.Div("upgrade-body");
            scroll.Add(upgradeBody);
            upgradesView.Add(scroll);
            Root.Add(upgradesView);

            // ---- Sell ----
            sellView = Ui.Div("shop-view");
            sellSummary = Ui.Text("", "dim", "small", "sell-summary");
            sellView.Add(sellSummary);
            var sellScroll = new ScrollView();
            sellScroll.AddToClassList("panel-scroll");
            sellList = Ui.Div("sell-list");
            sellScroll.Add(sellList);
            sellView.Add(sellScroll);
            Root.Add(sellView);

            SetTab(false);
        }

        public override void OnShow()
        {
            // Open on the skill being trained, so its upgrades are one click away.
            var sa = game.CurrentAction as SkillAction;
            if (sa != null && shopSkills.Contains(sa.Skill.Id)) SelectSkill(sa.Skill.Id);
            else if (skillId == null && shopSkills.Count > 0) SelectSkill(shopSkills[0]);
            sellDirty = true;
            upgradeSig = null;
        }

        void SetTab(bool sell)
        {
            selling = sell;
            upgradesTab.EnableInClassList("selected", !sell);
            sellTab.EnableInClassList("selected", sell);
            Ui.Show(upgradesView, !sell);
            Ui.Show(sellView, sell);
            sellDirty = true;
            upgradeSig = null;
        }

        void SelectSkill(string id)
        {
            skillId = id;
            upgradeSig = null;
            foreach (var c in skillChips.Children()) c.EnableInClassList("selected", (string)c.userData == id);
        }

        public override void Refresh()
        {
            if (selling) RefreshSell();
            else RefreshUpgrades();
        }

        // ---------------- Upgrades ----------------

        void RefreshUpgrades()
        {
            if (skillId == null) return;
            var st = game.State;
            // Rebuild only when something that changes a card changed.
            var sig = st.Coins + "|" + st.Level(skillId);
            foreach (var u in game.Content.UpgradesForSkill(skillId)) sig += "|" + st.UpgradeLevel(u.Id);
            if (sig == upgradeSig) return;
            upgradeSig = sig;
            BuildUpgrades();
        }

        void BuildUpgrades()
        {
            upgradeBody.Clear();
            var skill = game.Content.Skill(skillId);
            var b = game.Boosts(skillId);

            var summary = Ui.Div("card", "boost-summary");
            summary.Add(Art.Badge(Art.Skill(skillId), skill.Name, Theme.Skill(skillId)));
            var col = Ui.Div("header-col");
            col.Add(Ui.Text(skill.Name + " speed  ×" + b.SpeedMultiplier.ToString("0.##"), "h2"));
            col.Add(Ui.Text(BoostBreakdown(b), "dim", "small"));
            summary.Add(col);
            upgradeBody.Add(summary);

            Group("Workers", "Each worker joins you in the scene and works as fast as you.", UpgradeKind.Worker);
            Group("Tools", "Better tools cut action time. Only your best tool counts.", UpgradeKind.Tool);
            Group("Know-how", "Repeatable. Each level is +5% speed and costs more.", UpgradeKind.Efficiency);
        }

        void Group(string title, string hint, UpgradeKind kind)
        {
            var list = new List<UpgradeDef>();
            foreach (var u in game.Content.UpgradesForSkill(skillId)) if (u.Kind == kind) list.Add(u);
            if (list.Count == 0) return;
            var head = Ui.Div("row", "shop-group-head");
            head.Add(Ui.Text(title, "h2"));
            head.Add(Ui.Text(hint, "dim", "small"));
            upgradeBody.Add(head);
            var grid = Ui.Div("card-grid");
            foreach (var u in list) grid.Add(UpgradeCard(u));
            upgradeBody.Add(grid);
        }

        VisualElement UpgradeCard(UpgradeDef u)
        {
            var st = game.State;
            int lvl = st.UpgradeLevel(u.Id);
            bool maxed = lvl >= u.MaxLevel;
            string why = game.CanBuy(u.Id);
            bool locked = !maxed && why != null && !why.StartsWith("Need");

            var card = Ui.Div("card", "upgrade-card");
            card.EnableInClassList("owned", maxed);
            card.EnableInClassList("locked", locked);
            card.style.borderLeftColor = Theme.Skill(u.SkillId);

            var top = Ui.Div("row");
            var icon = Art.Sprite(Art.Upgrade(u), Art.Px2, u.Name, "upgrade-icon");
            if (locked) icon.AddToClassList("locked-sprite");
            top.Add(icon);
            var col = Ui.Div("header-col");
            col.Add(Ui.Text(u.Name, "card-title"));
            col.Add(Ui.Text(u.Description, "dim", "small"));
            if (u.MaxLevel > 1) col.Add(Ui.Text("Level " + lvl + " / " + u.MaxLevel, "gold-text", "small"));
            top.Add(col);
            card.Add(top);

            if (maxed)
            {
                card.Add(Ui.Text(u.MaxLevel == 1 ? "OWNED" : "MAXED", "upgrade-status", "good-text"));
                return card;
            }
            if (locked)
            {
                card.Add(Ui.Text(why, "upgrade-status", "lock-text"));
                return card;
            }
            long cost = u.CostAt(lvl);
            var buy = Ui.Btn("Buy  " + Format.Compact(cost) + "g", () => Buy(u), why == null ? "btn-primary" : "btn-secondary", "buy-btn");
            buy.SetEnabled(why == null);
            if (why != null) buy.tooltip = why;
            card.Add(buy);
            return card;
        }

        void Buy(UpgradeDef u)
        {
            string why;
            if (!game.Buy(u.Id, out why)) { toasts.Show(why, "toast-danger"); return; }
            var msg = u.Kind == UpgradeKind.Worker ? u.Name.Replace("Hire a", "Hired a") + "!" : u.Name + " bought";
            toasts.Show(msg + "  " + game.Content.Skill(u.SkillId).Name + " ×" + game.Boosts(u.SkillId).SpeedMultiplier.ToString("0.##"),
                "toast-level", Theme.Gold, Art.Upgrade(u));
            upgradeSig = null;
        }

        /// <summary>"×2.31 speed" pill for skill headers ("" when nothing is bought yet).</summary>
        public static string BoostSummary(SkillBoosts b)
        {
            double m = b.SpeedMultiplier;
            return m <= 1.0001 ? "" : "×" + m.ToString("0.##") + " speed";
        }

        static string BoostBreakdown(SkillBoosts b)
        {
            var parts = new List<string>();
            parts.Add(b.Workers == 1 ? "1 worker (you)" : b.Workers + " workers");
            parts.Add(b.Tool != null ? b.Tool.Name + " (-" + System.Math.Round(b.ToolCut * 100) + "% time)" : "Starter tool");
            parts.Add("Know-how " + b.EfficiencyLevels + " (+" + System.Math.Round(b.EfficiencyBonus * 100) + "%)");
            return string.Join("  ·  ", parts.ToArray());
        }

        // ---------------- Sell ----------------

        void RefreshSell()
        {
            if (!sellDirty) return;
            sellDirty = false;
            var bank = game.State.Bank;
            long total = 0;
            var seen = new HashSet<string>();
            foreach (var stack in bank.Items)
            {
                var item = game.Content.Item(stack.ItemId);
                if (item == null || item.Category == ItemCategory.Currency || item.SellValue <= 0) continue;
                seen.Add(item.Id);
                total += item.SellValue * stack.Count;
                SellRow row;
                if (!sellRows.TryGetValue(item.Id, out row)) { row = MakeRow(item); sellRows[item.Id] = row; sellList.Add(row.Root); }
                Ui.SetText(row.Count, "×" + Format.Compact(stack.Count));
                Ui.SetText(row.Total, Format.Compact(item.SellValue * stack.Count) + "g");
                bool locked = game.State.LockedItems.Contains(item.Id);
                row.Root.EnableInClassList("locked", locked);
                foreach (var b in row.Buttons) b.SetEnabled(!locked);
            }
            var gone = new List<string>();
            foreach (var kv in sellRows) if (!seen.Contains(kv.Key)) gone.Add(kv.Key);
            foreach (var id in gone) { sellRows[id].Root.RemoveFromHierarchy(); sellRows.Remove(id); }
            Ui.SetText(sellSummary, seen.Count == 0
                ? "Nothing to sell yet. Gather something first."
                : seen.Count + " items  ·  everything is worth " + Format.Compact(total) + " coins");
        }

        SellRow MakeRow(ItemDef item)
        {
            var r = new SellRow { Root = Ui.Div("sell-row-item") };
            r.Root.Add(ItemIcon.Make(item, item.Id, "icon-small"));
            var col = Ui.Div("header-col");
            col.Add(WikiLinks.Item(game.Content, item.Id, "card-title"));
            col.Add(Ui.Text(item.SellValue + "g each", "dim", "small"));
            r.Root.Add(col);
            r.Count = Ui.Text("", "sell-count");
            r.Root.Add(r.Count);
            r.Total = Ui.Text("", "gold-text", "sell-total");
            r.Root.Add(r.Total);
            r.Buttons.Add(Ui.Btn("1", () => Sell(item, 1), "btn-secondary", "btn-small"));
            r.Buttons.Add(Ui.Btn("10", () => Sell(item, 10), "btn-secondary", "btn-small"));
            r.Buttons.Add(Ui.Btn("All", () => Sell(item, game.State.Bank.Count(item.Id)), "btn-danger", "btn-small"));
            foreach (var b in r.Buttons) r.Root.Add(b);
            return r;
        }

        void Sell(ItemDef item, long count)
        {
            count = System.Math.Min(count, game.State.Bank.Count(item.Id));
            long coins = game.SellItem(item.Id, count);
            if (coins > 0) toasts.Show("Sold " + Format.Compact(count) + " " + item.Name + " for " + Format.Compact(coins) + "g", "toast-info", Theme.Gold, Art.Item(ItemIds.Coins));
        }
    }
}
