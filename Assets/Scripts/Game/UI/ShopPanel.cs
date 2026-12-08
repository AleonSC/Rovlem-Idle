using System;
using System.Collections.Generic;
using UnityEngine.UIElements;
using Rovlem.Util;

namespace Rovlem.Unity.UI
{
    /// <summary>
    /// The shop: an Upgrades tab (per skill: tool tiers, repeatable know-how, extra workers) and a Sell
    /// tab (every sellable bank item with sell 1 / 10 / all). Upgrade cards rebuild only when owned
    /// upgrades or the skill's level change (coins only update the Buy buttons in place); sell rows
    /// update when the bank changes.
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
        readonly KeyedRows<SellRow> sellRows;
        readonly List<string> shopSkills = new List<string>();
        string skillId;
        long upgradeStamp, coinsStamp;
        bool sellDirty = true;
        bool selling;
        readonly List<BuyButton> buyButtons = new List<BuyButton>();
        readonly List<MatLabel> matLabels = new List<MatLabel>();
        readonly System.Action<string, long> onBank;

        sealed class BuyButton
        {
            public Button Button;
            public VisualElement Wrap;
            public UpgradeDef Upgrade;
        }

        /// <summary>"12 / 25 Iron Bars" on an upgrade card, updated in place as the bank fills.</summary>
        sealed class MatLabel
        {
            public Label Label;
            public string ItemId;
            public long Need;
        }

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
            onBank = (id, delta) => sellDirty = true;
            game.State.Bank.Changed += onBank;
            foreach (var s in game.Content.SkillList)
                if (game.Content.UpgradesForSkill(s.Id).Count > 0) shopSkills.Add(s.Id);

            var header = Ui.Header(Art.Badge(Art.Skill("shop"), "Shop", "tone-gold"), "Shop", "Sell your goods, then spend the coins on faster skills.");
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
            var scroll = new Carousel("panel-scroll");
            upgradeBody = Ui.Div("upgrade-body");
            scroll.Add(upgradeBody);
            upgradesView.Add(scroll);
            Root.Add(upgradesView);

            // ---- Sell ----
            sellView = Ui.Div("shop-view");
            sellSummary = Ui.Text("", "dim", "small", "sell-summary");
            sellView.Add(sellSummary);
            var sellScroll = new Carousel("panel-scroll");
            sellList = Ui.Div("sell-list");
            sellRows = new KeyedRows<SellRow>(sellList, id => MakeRow(game.Content.Item(id)), r => r.Root);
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
            upgradeStamp = 0;
        }

        public override void Unbind() { game.State.Bank.Changed -= onBank; }

        void SetTab(bool sell)
        {
            selling = sell;
            upgradesTab.EnableInClassList("selected", !sell);
            sellTab.EnableInClassList("selected", sell);
            Ui.Show(upgradesView, !sell);
            Ui.Show(sellView, sell);
            sellDirty = true;
            upgradeStamp = 0;
        }

        void SelectSkill(string id)
        {
            skillId = id;
            upgradeStamp = 0;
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
            // Rebuild only when something that changes a card's layout changed (not on every item gained,
            // which would eat clicks mid-press).
            var sig = new Stamp().Add(skillId).Add(st.Level(skillId));
            foreach (var u in game.Content.UpgradesForSkill(skillId)) sig = sig.Add(st.UpgradeLevel(u.Id));
            bool rebuilt = sig.Changed(ref upgradeStamp);
            if (rebuilt) BuildUpgrades();
            // Coins and materials (capped at what's needed) only change the "12 / 25" labels and which Buy buttons are enabled.
            var have = new Stamp().Add(st.Coins);
            foreach (var m in matLabels) have = have.Add(Math.Min(st.Bank.Count(m.ItemId), m.Need));
            if (!have.Changed(ref coinsStamp) && !rebuilt) return;
            foreach (var m in matLabels)
            {
                long own = st.Bank.Count(m.ItemId);
                Ui.SetText(m.Label, Format.Compact(Math.Min(own, m.Need)) + " / " + Format.Whole(m.Need) + " " + game.Content.ItemName(m.ItemId));
                m.Label.EnableInClassList("good-text", own >= m.Need);
                m.Label.EnableInClassList("danger-text", own < m.Need);
            }
            foreach (var b in buyButtons)
            {
                string why = game.CanBuy(b.Upgrade.Id);
                bool can = why == null;
                b.Button.SetEnabled(can);
                b.Button.EnableInClassList("btn-primary", can);
                b.Button.EnableInClassList("btn-secondary", !can);
                HoverCard.Hint(b.Wrap, why); // on the wrapper: a disabled button gets no pointer events
            }
        }

        void BuildUpgrades()
        {
            upgradeBody.Clear();
            buyButtons.Clear();
            matLabels.Clear();
            var skill = game.Content.Skill(skillId);
            var b = game.Boosts(skillId);

            var summary = Ui.Div("card", "boost-summary");
            summary.Add(Art.Badge(Art.Skill(skillId), skill.Name, Theme.Skill(skillId)));
            var col = Ui.Div("header-col");
            col.Add(Ui.Text(skill.Name + " speed  ×" + b.SpeedMultiplier.ToString("0.##"), "h2"));
            col.Add(Ui.Text(skill.Kind == SkillKind.Combat
                ? "Training " + b.EfficiencyLevels + " (+" + Format.Percent(b.EfficiencyBonus) + ")  ·  a swing every " + Format.Seconds(CombatFormulas.AttackSeconds(game.Content, game.State))
                : BoostBreakdown(b), "dim", "small"));
            summary.Add(col);
            upgradeBody.Add(summary);

            if (skill.Kind == SkillKind.Combat)
            {
                Group("Training", "Repeatable. Each level makes you attack faster and costs more.", UpgradeKind.Efficiency);
                return;
            }
            Group("Workers", "Each worker joins you in the scene and works as fast as you.", UpgradeKind.Worker);
            Group("Tools", "Every tool you own stacks: each tier adds speed.", UpgradeKind.Tool);
            Group("Know-how", "Repeatable. Each level adds speed and costs more.", UpgradeKind.Efficiency);
            Group("Thrift", "Repeatable. A chance to keep a recipe's materials.", UpgradeKind.Thrift);
            Group("Surplus", "Repeatable. A chance to make double output.", UpgradeKind.Surplus);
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
            string lockedWhy = maxed ? null : game.UpgradeLockReason(u.Id);
            bool locked = lockedWhy != null;

            var card = Ui.Div("card", "upgrade-card");
            card.EnableInClassList("owned", maxed);
            card.EnableInClassList("locked", locked);
            card.style.borderLeftColor = Theme.Skill(u.SkillId);

            var top = Ui.Div("row");
            var icon = Art.Sprite(Art.Upgrade(u), Art.Px2, u.Name, "upgrade-icon");
            if (locked) icon.AddToClassList("locked-sprite");
            top.Add(HoverCard.Attach(icon, WikiKind.Upgrade, u.Id));
            var col = Ui.Div("header-col");
            col.Add(HoverCard.Attach(Ui.Text(u.Name, "card-title"), WikiKind.Upgrade, u.Id));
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
                card.Add(Ui.Text(lockedWhy, "upgrade-status", "lock-text"));
                return card;
            }
            long cost = u.CostAt(lvl);
            if (u.Materials.Count > 0)
            {
                // Bars it's forged from: icon, "12 / 25 Iron Bars" (red while short).
                var mats = Ui.Div("row", "upgrade-mats");
                foreach (var m in u.Materials)
                {
                    var chip = Ui.Div("row", "upgrade-mat");
                    chip.Add(ItemIcon.Make(game.Content.Item(m.ItemId), m.ItemId, "upgrade-mat-icon"));
                    var label = Ui.Text("", "small"); // text and colour set by RefreshUpgrades
                    matLabels.Add(new MatLabel { Label = label, ItemId = m.ItemId, Need = m.Count });
                    chip.Add(label);
                    mats.Add(chip);
                }
                card.Add(mats);
            }
            var buy = Ui.Btn("Buy  " + Format.Compact(cost) + "g", () => Buy(u), "buy-btn");
            var wrap = Ui.Div("buy-wrap");
            wrap.Add(buy);
            buyButtons.Add(new BuyButton { Button = buy, Wrap = wrap, Upgrade = u });
            card.Add(wrap);
            return card;
        }

        void Buy(UpgradeDef u)
        {
            string why;
            if (!game.Buy(u.Id, out why)) { toasts.Show(why, "toast-danger"); return; }
            var msg = u.Kind == UpgradeKind.Worker ? u.Name.Replace("Hire a", "Hired a") + "!" : u.Name + " bought";
            toasts.Show(msg + "  " + game.Content.Skill(u.SkillId).Name + " ×" + game.Boosts(u.SkillId).SpeedMultiplier.ToString("0.##"),
                "toast-level", null, Art.Upgrade(u));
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
            parts.Add(b.Tools == 0 ? "Starter tool" : b.Tools + (b.Tools == 1 ? " tool" : " tools") + " (+" + Format.Percent(b.ToolBonus) + ")");
            parts.Add("Know-how " + b.EfficiencyLevels + " (+" + Format.Percent(b.EfficiencyBonus) + ")");
            if (b.KeepChance > 0) parts.Add(Format.Percent(b.KeepChance) + " keep");
            if (b.DoubleChance > 0) parts.Add(Format.Percent(b.DoubleChance) + " double");
            return string.Join("  ·  ", parts.ToArray());
        }

        // ---------------- Sell ----------------

        void RefreshSell()
        {
            if (!sellDirty) return;
            sellDirty = false;
            var bank = game.State.Bank;
            long total = game.BankValue();
            sellRows.Begin();
            foreach (var stack in bank.Items)
            {
                var item = game.Content.Item(stack.ItemId);
                if (item == null || item.Category == ItemCategory.Currency || item.SellValue <= 0) continue;
                var row = sellRows.Get(item.Id);
                Ui.SetText(row.Count, "×" + Format.Compact(stack.Count));
                Ui.SetText(row.Total, Format.Compact(item.SellValue * stack.Count) + "g");
                bool locked = game.State.LockedItems.Contains(item.Id);
                row.Root.EnableInClassList("locked", locked);
                foreach (var b in row.Buttons) b.SetEnabled(!locked);
            }
            sellRows.End();
            Ui.SetText(sellSummary, sellRows.Count == 0
                ? "Nothing to sell yet. Gather something first."
                : sellRows.Count + " items  ·  everything is worth " + Format.Compact(total) + " coins");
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

        void Sell(ItemDef item, long count) { toasts.Sell(game, item.Id, count); }
    }
}
