using System;
using System.Collections.Generic;
using UnityEngine.UIElements;
using Rovlem.Util;

namespace Rovlem.Unity.UI
{
    /// <summary>
    /// The shop: an Upgrades tab (per skill: a strip of tiles per group, tool tiers, workers, know-how, with a detail column on the right for the selected one) and a Sell
    /// tab (every sellable bank item with sell 1 / 10 / all). Upgrade tiles rebuild only when owned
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
        readonly List<Tile> tiles = new List<Tile>();
        readonly VisualElement detail;
        string selectedId;
        readonly System.Action<string, long> onBank;
        // Overtime card (null when the skill has no workers to pay).
        Label overtimeLeft;
        Bar overtimeBar;
        Button overtimeBuy;
        VisualElement overtimeWrap, overtimeCard;
        // Foreman card (null when the skill sells no foreman): status and a node picker once hired.
        VisualElement foremanCard;
        Label foremanStatus;
        Button foremanHome;
        readonly List<VisualElement> foremanChips = new List<VisualElement>();
        long foremanStamp;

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

        sealed class Tile
        {
            public VisualElement Root;
            public UpgradeDef Upgrade;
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
            // Tiles on the left, the selected upgrade in a column on the right (as the bank's item detail).
            var split = Ui.Div("shop-split");
            var scroll = new Carousel("panel-scroll", "shop-main");
            upgradeBody = Ui.Div("upgrade-body");
            scroll.Add(upgradeBody);
            split.Add(scroll);
            detail = Ui.Div("card", "shop-detail");
            split.Add(detail);
            upgradesView.Add(split);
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
            if (skillId != id) selectedId = null;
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
        // One strip of small tiles per group (name + price/state only, so text always fits), and a detail
        // column right of the strips showing the selected upgrade's description, materials and Buy button.

        void RefreshUpgrades()
        {
            if (skillId == null) return;
            var st = game.State;
            // Rebuild only when something that changes a tile's state changed (not on every item gained,
            // which would eat clicks mid-press).
            var sig = new Stamp().Add(skillId).Add(st.Level(skillId));
            foreach (var u in game.Content.UpgradesForSkill(skillId)) sig = sig.Add(st.UpgradeLevel(u.Id));
            sig = sig.Add(st.OvertimeLeft(skillId) > 0); // the speed summary changes when overtime starts or ends
            sig = sig.Add(game.HasForeman(skillId));
            bool rebuilt = sig.Changed(ref upgradeStamp);
            if (rebuilt) BuildUpgrades();
            RefreshOvertime();
            RefreshForeman(rebuilt);
            // Coins and materials (capped at what's needed) only change the "12 / 25" labels, tile prices and the Buy button.
            var have = new Stamp().Add(st.Coins).Add(selectedId);
            foreach (var m in matLabels) have = have.Add(Math.Min(st.Bank.Count(m.ItemId), m.Need));
            if (!have.Changed(ref coinsStamp) && !rebuilt) return;
            foreach (var m in matLabels)
            {
                long own = st.Bank.Count(m.ItemId);
                Ui.SetText(m.Label, Format.Compact(Math.Min(own, m.Need)) + " / " + Format.Whole(m.Need) + " " + game.Content.ItemName(m.ItemId));
                m.Label.EnableInClassList("good-text", own >= m.Need);
                m.Label.EnableInClassList("danger-text", own < m.Need);
            }
            foreach (var t in tiles) t.Root.EnableInClassList("can-buy", game.CanBuy(t.Upgrade.Id) == null);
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
            tiles.Clear();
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

            var strips = Ui.Div("card", "shop-strips");
            if (skill.Kind == SkillKind.Combat)
                Strip(strips, "Training", "Repeatable: each level attacks faster", UpgradeKind.Efficiency);
            else
            {
                Strip(strips, "Tools", "+10% speed each, all stack", UpgradeKind.Tool);
                Strip(strips, "Workers", "Each works as fast as you", UpgradeKind.Worker);
                Strip(strips, "Know-how", "+speed per level", UpgradeKind.Efficiency);
                Strip(strips, "Thrift", "Chance to keep materials", UpgradeKind.Thrift);
                Strip(strips, "Surplus", "Chance of double output", UpgradeKind.Surplus);
                Strip(strips, "Foreman", "Gathers while you're elsewhere", UpgradeKind.Foreman);
            }
            upgradeBody.Add(strips);
            if (skill.Kind != SkillKind.Combat) BuildOvertime();
            BuildForeman();

            if (selectedId == null || FindTile(selectedId) == null) selectedId = DefaultSelection();
            ShowDetail();
        }

        void Strip(VisualElement parent, string title, string hint, UpgradeKind kind)
        {
            var list = new List<UpgradeDef>();
            foreach (var u in game.Content.UpgradesForSkill(skillId)) if (u.Kind == kind) list.Add(u);
            if (list.Count == 0) return;
            var row = Ui.Div("shop-strip");
            var head = Ui.Div("shop-strip-head");
            head.Add(Ui.Text(title, "card-title"));
            head.Add(Ui.Text(hint, "dim", "small"));
            row.Add(head);
            var track = Ui.Div("shop-strip-tiles");
            for (int i = 0; i < list.Count; i++)
            {
                if (i > 0) track.Add(Ui.Text("›", "shop-tile-arrow"));
                track.Add(MakeTile(list[i]));
            }
            row.Add(track);
            parent.Add(row);
        }

        VisualElement MakeTile(UpgradeDef u)
        {
            var st = game.State;
            int lvl = st.UpgradeLevel(u.Id);
            bool maxed = lvl >= u.MaxLevel;
            bool locked = !maxed && game.UpgradeLockReason(u.Id) != null;

            var root = Ui.Div("shop-tile");
            root.EnableInClassList("owned", maxed);
            root.EnableInClassList("locked", locked);
            root.EnableInClassList("selected", u.Id == selectedId);
            var icon = Art.Sprite(Art.Upgrade(u), Art.Px2, u.Name, "shop-tile-icon");
            if (locked) icon.AddToClassList("locked-sprite");
            root.Add(icon);
            root.Add(Ui.Text(ShortName(u), "shop-tile-name"));
            string state = maxed ? (u.MaxLevel == 1 ? "Owned" : "Maxed")
                : locked ? "Locked"
                : Format.Compact(u.CostAt(lvl)) + "g";
            root.Add(Ui.Text(state, "shop-tile-state"));
            var id = u.Id;
            root.RegisterCallback<ClickEvent>(e => Select(id));
            tiles.Add(new Tile { Root = root, Upgrade = u });
            return root;
        }

        /// <summary>What fits on a tile: "Bronze", "Fourth", "Lv 3 / 20".</summary>
        string ShortName(UpgradeDef u)
        {
            if (u.MaxLevel > 1) return "Lv " + game.State.UpgradeLevel(u.Id) + " / " + u.MaxLevel;
            if (u.Kind == UpgradeKind.Foreman) return "Foreman";
            if (u.Kind == UpgradeKind.Tool && !string.IsNullOrEmpty(u.Material))
                return char.ToUpperInvariant(u.Material[0]) + u.Material.Substring(1);
            const string hire = "Hire a ";
            if (u.Name.StartsWith(hire))
            {
                var word = u.Name.Substring(hire.Length).Split(' ')[0];
                return char.ToUpperInvariant(word[0]) + word.Substring(1);
            }
            return u.Name;
        }

        Tile FindTile(string id)
        {
            foreach (var t in tiles) if (t.Upgrade.Id == id) return t;
            return null;
        }

        /// <summary>The first upgrade you could buy now, else the first not yet owned, else the first.</summary>
        string DefaultSelection()
        {
            if (tiles.Count == 0) return null;
            foreach (var t in tiles) if (game.CanBuy(t.Upgrade.Id) == null) return t.Upgrade.Id;
            foreach (var t in tiles)
                if (game.State.UpgradeLevel(t.Upgrade.Id) < t.Upgrade.MaxLevel && game.UpgradeLockReason(t.Upgrade.Id) == null)
                    return t.Upgrade.Id;
            foreach (var t in tiles) if (game.State.UpgradeLevel(t.Upgrade.Id) < t.Upgrade.MaxLevel) return t.Upgrade.Id;
            return tiles[0].Upgrade.Id;
        }

        void Select(string id)
        {
            selectedId = id;
            foreach (var t in tiles) t.Root.EnableInClassList("selected", t.Upgrade.Id == id);
            ShowDetail();
            coinsStamp = 0;
        }

        void ShowDetail()
        {
            detail.Clear();
            buyButtons.Clear();
            matLabels.Clear();
            var t = selectedId == null ? null : FindTile(selectedId);
            if (t == null) { detail.Add(Ui.Text("Select an upgrade", "dim")); return; }
            var u = t.Upgrade;
            var st = game.State;
            int lvl = st.UpgradeLevel(u.Id);
            bool maxed = lvl >= u.MaxLevel;
            string lockedWhy = maxed ? null : game.UpgradeLockReason(u.Id);

            var icon = Art.Sprite(Art.Upgrade(u), Art.Px3, u.Name, "shop-detail-icon");
            if (lockedWhy != null) icon.AddToClassList("locked-sprite");
            detail.Add(HoverCard.Attach(icon, WikiKind.Upgrade, u.Id));
            var col = Ui.Div("shop-detail-col");
            col.Add(HoverCard.Attach(Ui.Text(u.Name, "h2"), WikiKind.Upgrade, u.Id));
            col.Add(Ui.Text(u.Description, "dim", "small"));
            if (u.MaxLevel > 1) col.Add(Ui.Text("Level " + lvl + " / " + u.MaxLevel, "gold-text", "small"));
            if (lockedWhy != null) col.Add(Ui.Text(lockedWhy, "shop-detail-lock"));
            else if (!maxed && u.Materials.Count > 0)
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
                col.Add(mats);
            }
            detail.Add(col);

            if (maxed) detail.Add(Ui.Text(u.MaxLevel == 1 ? "OWNED" : "MAXED", "shop-detail-status", "good-text"));
            else if (lockedWhy == null)
            {
                long cost = u.CostAt(lvl);
                var buy = Ui.Btn("Buy  " + Format.Compact(cost) + "g", () => Buy(u), "shop-detail-buy");
                var wrap = Ui.Div("buy-wrap");
                wrap.Add(buy);
                buyButtons.Add(new BuyButton { Button = buy, Wrap = wrap, Upgrade = u });
                detail.Add(wrap);
            }
        }

        void Buy(UpgradeDef u)
        {
            string why;
            if (!game.Buy(u.Id, out why)) { toasts.Show(why, "toast-danger"); return; }
            if (game.State.UpgradeLevel(u.Id) >= u.MaxLevel) selectedId = NextInGroup(u);
            var msg = u.Kind == UpgradeKind.Worker ? u.Name.Replace("Hire a", "Hired a") + "!" : u.Name + " bought";
            toasts.Show(msg + "  " + game.Content.Skill(u.SkillId).Name + " ×" + game.Boosts(u.SkillId).SpeedMultiplier.ToString("0.##"),
                "toast-level", null, Art.Upgrade(u));
        }

        // ---------------- Overtime ----------------
        // Pay the hired workers for an hour of overtime at a time: they work faster until it runs out.

        void BuildOvertime()
        {
            overtimeCard = null;
            UpgradeDef firstWorker = null;
            foreach (var u in game.Content.UpgradesForSkill(skillId))
                if (u.Kind == UpgradeKind.Worker) { firstWorker = u; break; }
            if (firstWorker == null) return;

            var skill = game.Content.Skill(skillId);
            overtimeCard = Ui.Div("card", "overtime-card");
            overtimeCard.Add(Art.Sprite(Art.Upgrade(firstWorker), Art.Px2, "Overtime", "overtime-icon"));
            var col = Ui.Div("overtime-col");
            col.Add(Ui.Text("Overtime", "h2"));
            col.Add(Ui.Text("Hired workers work +" + Format.Percent(GameRules.OvertimeWorkerBonus) + " faster. Only runs down while you train "
                + skill.Name + (game.ForemanUpgrade(skillId) != null ? " (at " + Format.Percent(GameRules.ForemanRate) + " while only your foreman works)" : "")
                + ", offline too. Book up to " + (int)(GameRules.OvertimeMaxSeconds / 3600) + "h.", "dim", "small"));
            overtimeLeft = Ui.Text("", "small", "overtime-left");
            col.Add(overtimeLeft);
            overtimeBar = new Bar("overtime-bar");
            col.Add(overtimeBar);
            overtimeCard.Add(col);
            overtimeBuy = Ui.Btn("", BuyOvertime, "shop-detail-buy");
            overtimeWrap = Ui.Div("buy-wrap");
            overtimeWrap.Add(overtimeBuy);
            overtimeCard.Add(overtimeWrap);
            upgradeBody.Add(overtimeCard);
        }

        void RefreshOvertime()
        {
            if (overtimeCard == null) return;
            double left = game.State.OvertimeLeft(skillId);
            var b = game.Boosts(skillId);
            overtimeCard.EnableInClassList("active", b.Overtime);
            Ui.SetText(overtimeLeft, b.Hired == 0 ? "Hire a worker to offer overtime"
                : left <= 0 ? "Not booked"
                : Format.Duration(left) + " left  ·  " + b.Hired + (b.Hired == 1 ? " worker" : " workers") + " on overtime");
            overtimeBar.Set(left / GameRules.OvertimeMaxSeconds);
            long cost = game.OvertimeCost(skillId);
            Ui.SetText(overtimeBuy, cost <= 0 ? "+1h" : "+1h  " + Format.Compact(cost) + "g");
            string why = game.CanBuyOvertime(skillId);
            bool can = why == null;
            overtimeBuy.SetEnabled(can);
            overtimeBuy.EnableInClassList("btn-primary", can);
            overtimeBuy.EnableInClassList("btn-secondary", !can);
            HoverCard.Hint(overtimeWrap, why);
        }

        // ---------------- Foreman ----------------
        // Once hired: pick the node the crew keeps gathering while you train something else.

        void BuildForeman()
        {
            foremanCard = null;
            foremanChips.Clear();
            foremanStamp = 0;
            var u = game.ForemanUpgrade(skillId);
            if (u == null || !game.HasForeman(skillId)) return;

            var skill = game.Content.Skill(skillId);
            foremanCard = Ui.Div("card", "foreman-card");
            var head = Ui.Div("row", "foreman-head");
            head.Add(HoverCard.Attach(Art.Sprite(Art.Upgrade(u), Art.Px2, u.Name, "foreman-icon"), WikiKind.Upgrade, u.Id));
            var col = Ui.Div("foreman-col");
            col.Add(Ui.Text("Foreman", "h2"));
            col.Add(Ui.Text("Gathers at " + Format.Percent(GameRules.ForemanRate) + " of your speed on the node you pick, whenever you're not training "
                + skill.Name + ", offline too. No XP.", "dim", "small"));
            foremanStatus = Ui.Text("", "small", "foreman-status");
            col.Add(foremanStatus);
            head.Add(col);
            foremanHome = Ui.Btn("Send home", () => AssignForeman(null), "btn-secondary", "btn-small");
            head.Add(foremanHome);
            foremanCard.Add(head);

            var picks = Ui.Div("foreman-nodes");
            foreach (var n in skill.Nodes)
            {
                if (!Game.ForemanCanWork(n)) continue;
                var chip = Ui.Div("foreman-node");
                chip.userData = n;
                chip.Add(Art.Sprite(Art.Node(n), Art.Px1, n.Name, "foreman-node-icon"));
                chip.Add(Ui.LevelBadge(n.LevelRequired));
                var id = n.Id;
                chip.RegisterCallback<ClickEvent>(e => AssignForeman(id));
                foremanChips.Add(chip);
                picks.Add(chip);
            }
            foremanCard.Add(picks);
            upgradeBody.Add(foremanCard);
        }

        void RefreshForeman(bool rebuilt)
        {
            if (foremanCard == null) return;
            var node = game.ForemanNode(skillId);
            bool working = game.ForemanWorking(skillId);
            string status = game.ForemanStatus(skillId);
            var sig = new Stamp().Add((long)status.GetHashCode()).Add(game.State.Level(skillId));
            if (node != null && working) sig = sig.Add(game.ForemanSeconds(node));
            if (!sig.Changed(ref foremanStamp) && !rebuilt) return;

            foremanCard.EnableInClassList("active", working);
            Ui.SetText(foremanStatus, working ? status + "  ·  a trip every " + Format.Seconds(game.ForemanSeconds(node)) : status);
            Ui.Show(foremanHome, node != null);
            foreach (var chip in foremanChips)
            {
                var n = (NodeDef)chip.userData;
                string why = game.CanAssignForeman(skillId, n.Id);
                chip.EnableInClassList("selected", node == n);
                chip.EnableInClassList("locked", why != null);
                HoverCard.Hint(chip, why != null ? n.Name + ": " + why
                    : n.Name + "  ·  a trip every " + Format.Seconds(game.ForemanSeconds(n)));
            }
        }

        void AssignForeman(string nodeId)
        {
            string why;
            if (!game.AssignForeman(skillId, nodeId, out why)) { toasts.Show(why, "toast-danger"); return; }
            foremanStamp = 0;
            var skill = game.Content.Skill(skillId);
            if (nodeId == null) toasts.Show(skill.Name + " foreman sent home", "toast-info", null, Art.Skill(skillId));
            else toasts.Show(skill.Name + " foreman: " + skill.Node(nodeId).Name, "toast-level", null, Art.Node(skill.Node(nodeId)));
        }

        void BuyOvertime()
        {
            string why;
            if (!game.BuyOvertime(skillId, out why)) { toasts.Show(why, "toast-danger"); return; }
            toasts.Show("Overtime booked: " + Format.Duration(game.State.OvertimeLeft(skillId)) + "  " + game.Content.Skill(skillId).Name
                + " ×" + game.Boosts(skillId).SpeedMultiplier.ToString("0.##"), "toast-level", null, Art.Skill(skillId));
        }

        /// <summary>After buying the last level of u: the next upgrade of its kind not yet maxed, else none (rebuild picks).</summary>
        string NextInGroup(UpgradeDef u)
        {
            bool after = false;
            foreach (var o in game.Content.UpgradesForSkill(u.SkillId))
            {
                if (o.Id == u.Id) { after = true; continue; }
                if (after && o.Kind == u.Kind && game.State.UpgradeLevel(o.Id) < o.MaxLevel) return o.Id;
            }
            return null;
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
            parts.Add(b.Workers == 1 ? "1 worker (you)" : b.Workers + " workers" + (b.Overtime ? " on overtime (×" + b.WorkerPower.ToString("0.##") + ")" : ""));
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
