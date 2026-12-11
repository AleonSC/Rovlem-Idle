using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Rovlem.Util;

namespace Rovlem.Unity.UI
{
    /// <summary>
    /// The shop (the only place items are sold): a big tab bar under the header, an Upgrades tab (per skill: a collapsible section per group (tool tiers, workers, know-how, overtime, outfit, gloves), with a detail column on the right for the selected one) and a Sell
    /// tab (every sellable bank item with an amount counter: −100/−50/−10/−1, typed number, +1/+10/+50/+100, Max, then Sell; plus "Sell all unlocked", which asks first
    /// unless turned off in Settings). Sell rows sort by found order, name, stack total, price, count or category. The Sell tab shows what the bank is worth. Upgrade tiles rebuild only when owned
    /// upgrades or the skill's level change (coins only update the Buy buttons in place); sell rows
    /// update when the bank changes. What can be bought now is "new": a count on the Upgrades tab and each skill chip, a NEW tag on the tile.
    /// Sell rows not looked at yet are new too (count on the Sell tab, NEW on the row) until pointed at or the tab is left.
    /// </summary>
    public sealed partial class ShopPanel : Panel, IGainLane
    {
        readonly Game game;
        readonly Toasts toasts;
        readonly Button upgradesTab, sellTab;
        readonly VisualElement upgradesView, sellView;
        readonly VisualElement skillChips;
        /// <summary>Portrait: the skill chips go in this sideways strip (one row) instead of wrapping.</summary>
        readonly Carousel skillScroll;
        bool portrait;
        readonly VisualElement upgradeBody;
        readonly VisualElement sellList;
        readonly Label sellSummary, sellTabValue;
        /// <summary>"New" = can be bought now (the same count as the sidebar's "N new"): on the Upgrades tab, each skill chip and each tile.</summary>
        readonly Label upgradesNew, sellNew;
        readonly Dictionary<string, Label> chipNew = new Dictionary<string, Label>();
        int newFrame = -1;
        readonly Button sellAllBtn;
        float confirmUntil = -1;
        readonly KeyedRows<SellRow> sellRows;
        enum SellSort { Found, Name, Total, Price, Count, Category }
        SellSort sellSort;
        readonly VisualElement sellSortRow;
        readonly Carousel sellSortScroll;
        readonly List<ItemStack> sellStacks = new List<ItemStack>();
        readonly List<VisualElement> sellOrder = new List<VisualElement>();
        readonly List<string> shopSkills = new List<string>();
        string skillId;
        long upgradeStamp, coinsStamp;
        bool sellDirty = true;
        bool selling;
        readonly List<BuyButton> buyButtons = new List<BuyButton>();
        readonly List<MatLabel> matLabels = new List<MatLabel>();
        readonly List<Tile> tiles = new List<Tile>();
        readonly VisualElement detail;
        readonly VisualElement gainLane;
        readonly VisualElement side; // the selected upgrade's column, right of the tabs and the strips (upgrades only)
        readonly VisualElement portraitGainLane; // portrait: in the header, clear of the tiles and the Buy row
        string selectedId;
        readonly System.Action<string, long> onBank;
        // Overtime card (null when the skill has no workers to pay).
        Label overtimeLeft;
        Bar overtimeBar;
        Button overtimeBuy;
        VisualElement overtimeWrap, overtimeCard;
        // The skill's outfit card (Outfits.cs): owned count and Buy.
        VisualElement outfitCard, outfitWrap;
        Label outfitOwned;
        Button outfitBuy;
        ItemDef outfitItem;
        // The skill's gloves card (Gloves.cs): locked until level 99, then owned state and Buy.
        VisualElement glovesCard, glovesWrap;
        Label glovesOwned;
        Button glovesBuy;
        ItemDef glovesItem;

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

        /// <summary>A collapsible shop section: big header (icon, title, "N new", hint, progress, caret) over a body.
        /// Open/closed is kept per skill and section (Settings.IsOpen); until toggled, open when it has something new.</summary>
        sealed class Section
        {
            public VisualElement Root, Body;
            public Label Title, Progress, New;
            public readonly List<Tile> Tiles = new List<Tile>();
        }

        readonly List<Section> sections = new List<Section>();
        Section overtimeSection, outfitSection, glovesSection;

        sealed class Tile
        {
            public VisualElement Root;
            public UpgradeDef Upgrade;
        }

        /// <summary>The rows on show, so the amount fields can be read each frame.</summary>
        readonly List<SellRow> liveRows = new List<SellRow>();

        public ShopPanel(Game game, Toasts toasts) : base("panel", "shop-panel")
        {
            this.game = game;
            this.toasts = toasts;
            onBank = (id, delta) => sellDirty = true;
            game.State.Bank.Changed += onBank;
            foreach (var s in game.Content.SkillList)
                if (game.Content.UpgradesForSkill(s.Id).Count > 0) shopSkills.Add(s.Id);

            var header = Ui.Header(Art.Badge(Art.Skill("shop"), "Shop", "tone-gold"), "Shop", "Sell your goods, then spend the coins on faster skills.");
            portraitGainLane = Ui.Div("shop-gain-lane-top");
            portraitGainLane.pickingMode = PickingMode.Ignore;
            header.Add(portraitGainLane);
            Root.Add(header);
            var tabs = Ui.Div("shop-tabs");
            Label unused;
            upgradesTab = BigTab(Art.Skill("shop"), "Upgrades", null, () => SetTab(false), out unused);
            upgradesNew = NewCount(upgradesTab);
            sellTab = BigTab(Art.Item(ItemIds.Coins), "Sell items", "", () => SetTab(true), out sellTabValue);
            sellNew = NewCount(sellTab);
            tabs.Add(upgradesTab);
            tabs.Add(sellTab);
            // Tabs, chips and strips share the left column, so they're all one width; the detail column sits beside them.
            var body = Ui.Div("shop-body");
            var left = Ui.Div("shop-left");
            left.Add(tabs);
            body.Add(left);
            Root.Add(body);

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
                chipNew[sid] = NewCount(chip);
                chip.RegisterCallback<ClickEvent>(e => SelectSkill(sid));
                skillChips.Add(chip);
            }
            // One sideways-scrolling row in both layouts, so the chips never wrap and push the strips down.
            skillScroll = new Carousel("shop-skill-scroll");
            skillScroll.SetHorizontal(true);
            skillScroll.Add(skillChips);
            upgradesView.Add(skillScroll);
            var scroll = new Carousel("panel-scroll", "shop-main");
            upgradeBody = Ui.Div("upgrade-body");
            scroll.Add(upgradeBody);
            upgradesView.Add(scroll);
            // The selected upgrade (as the bank's item detail), then a lane under it for the item pop-ups so they don't
            // cover the strips.
            side = Ui.Div("shop-side");
            detail = Ui.Div("card", "shop-detail");
            side.Add(detail);
            gainLane = Ui.Div("shop-gain-lane");
            gainLane.pickingMode = PickingMode.Ignore;
            side.Add(gainLane);
            body.Add(side);
            left.Add(upgradesView);

            // ---- Sell ----
            sellView = Ui.Div("shop-view");
            var sellBar = Ui.Div("sell-bar");
            sellSummary = Ui.Text("", "dim", "small", "sell-summary");
            sellBar.Add(sellSummary);
            sellAllBtn = Ui.Btn("Sell all unlocked", SellAllClicked, "btn-danger", "sell-all");
            HoverCard.Hint(sellAllBtn, "Sells every unlocked item. Locked items and your combat food are kept.");
            sellBar.Add(sellAllBtn);
            sellView.Add(sellBar);
            sellSortRow = Ui.Div("chip-row", "bank-sort", "sell-sort");
            sellSortRow.Add(Ui.Text("Sort", "dim", "small", "bank-sort-label"));
            foreach (SellSort ss in Enum.GetValues(typeof(SellSort)))
            {
                var mode = ss;
                var chip = Ui.Btn(ss.ToString(), () => { sellSort = mode; MarkSellSort(); sellDirty = true; }, "chip");
                chip.userData = mode;
                sellSortRow.Add(chip);
            }
            HoverCard.Hint(sellSortRow, "Found: the order you first got them. Total: what the whole stack sells for. Price: what one sells for.");
            // One sideways-scrolling row in both layouts, as the skill chips.
            sellSortScroll = new Carousel("sell-sort-scroll");
            sellSortScroll.SetHorizontal(true);
            sellSortScroll.Add(sellSortRow);
            sellView.Add(sellSortScroll);
            MarkSellSort();
            var sellScroll = new Carousel("panel-scroll");
            sellList = Ui.Div("sell-list");
            sellRows = new KeyedRows<SellRow>(sellList, id => MakeRow(game.Content.Item(id)), r => r.Root);
            sellScroll.Add(sellList);
            sellView.Add(sellScroll);
            left.Add(sellView);

            SetTab(false);
        }

        public override void OnShow()
        {
            // Open on the skill being trained, so its upgrades are one click away.
            var sa = game.CurrentAction as SkillAction;
            if (sa != null && shopSkills.Contains(sa.Skill.Id)) SelectSkill(sa.Skill.Id);
            else if (skillId == null && shopSkills.Count > 0) SelectSkill(shopSkills[0]);
            sellDirty = true;
            confirmUntil = -1;
            upgradeStamp = 0;
        }

        /// <summary>A large tab: icon, a bold label and a dim second line (returned so it can change; null = no line).</summary>
        static Button BigTab(Texture2D icon, string label, string sub, Action onClick, out Label subLabel)
        {
            var b = Ui.Btn("", onClick, "tab", "shop-tab");
            b.Add(Art.Sprite(icon, Art.Px1, label, "shop-tab-icon"));
            var col = Ui.Div("shop-tab-col");
            col.Add(Ui.Text(label, "shop-tab-label"));
            subLabel = Ui.Text(sub ?? "", "shop-tab-sub");
            if (sub != null) col.Add(subLabel);
            b.Add(col);
            return b;
        }

        /// <summary>A small count pip in the corner of a tab or chip, hidden while 0.</summary>
        static Label NewCount(VisualElement parent)
        {
            var l = Ui.Text("", "shop-new-count");
            l.pickingMode = PickingMode.Ignore;
            Ui.Show(l, false);
            parent.Add(l);
            return l;
        }

        /// <summary>Counts what can be bought now, per skill, and marks the shown tiles. A few times a second, not every frame.</summary>
        void RefreshNew()
        {
            if (newFrame >= 0 && Time.frameCount - newFrame < 15) return;
            newFrame = Time.frameCount;
            int total = 0;
            foreach (var sid in shopSkills)
            {
                int n = 0;
                foreach (var u in game.Content.UpgradesForSkill(sid)) if (game.IsNewInShop(u.Id)) n++;
                total += n;
                var l = chipNew[sid];
                Ui.SetText(l, n.ToString());
                Ui.Show(l, n > 0);
            }
            Ui.SetText(upgradesNew, total + " new");
            Ui.Show(upgradesNew, total > 0);
            int items = game.NewToSellCount();
            Ui.SetText(sellNew, items + " new");
            Ui.Show(sellNew, items > 0);
            foreach (var t in tiles)
            {
                t.Root.EnableInClassList("can-buy", game.CanBuy(t.Upgrade.Id) == null);
                t.Root.EnableInClassList("new", game.IsNewInShop(t.Upgrade.Id));
            }
            foreach (var sec in sections)
            {
                int n = 0;
                foreach (var t in sec.Tiles) if (game.IsNewInShop(t.Upgrade.Id)) n++;
                Ui.SetText(sec.New, n + " new");
                Ui.Show(sec.New, n > 0);
            }
        }

        public override void Unbind() { game.State.Bank.Changed -= onBank; }

        public VisualElement GainLane { get { if (selling) return null; return portrait ? portraitGainLane : gainLane; } }

        public override void OnHide() { if (selling) MarkListedSeen(); }

        void SetTab(bool sell)
        {
            if (selling && !sell) MarkListedSeen();
            selling = sell;
            upgradesTab.EnableInClassList("selected", !sell);
            sellTab.EnableInClassList("selected", sell);
            Ui.Show(upgradesView, !sell);
            Ui.Show(sellView, sell);
            Ui.Show(side, !sell);
            sellDirty = true;
            confirmUntil = -1;
            upgradeStamp = 0;
        }

        void SelectSkill(string id)
        {
            if (skillId != id) selectedId = null;
            skillId = id;
            upgradeStamp = 0;
            foreach (var c in skillChips.Children())
            {
                bool on = (string)c.userData == id;
                c.EnableInClassList("selected", on);
                if (on) skillScroll.ScrollIntoView(c);
            }
        }

        public override void SetPortrait(bool p)
        {
            if (p == portrait) return;
            portrait = p;
            foreach (var r in liveRows) PlaceSellButton(r);
        }

        /// <summary>Portrait: Sell sits on the top line by the price and the counter wraps to a full-width line under it.
        /// Landscape: Sell comes after the counter.</summary>
        void PlaceSellButton(SellRow r)
        {
            if (r.PortraitOrder == portrait) return;
            r.PortraitOrder = portrait;
            if (portrait) r.SellBtn.PlaceBehind(r.Counter);
            else r.SellBtn.PlaceInFront(r.Counter);
        }

        public override void Refresh()
        {
            if (confirmUntil > 0 && Time.unscaledTime > confirmUntil) { confirmUntil = -1; sellDirty = true; }
            if (sellDirty) Ui.SetText(sellTabValue, "Bank worth " + Format.Compact(game.BankValue()) + "g");
            if (selling) { RefreshSell(); PollAmounts(); }
            else RefreshUpgrades();
            RefreshNew();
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
            var sig = new Stamp().Add(skillId).Add(st.Level(skillId)).Add(game.Rank(skillId)); // a new rank can open hiring (Ranks.cs)
            foreach (var u in game.Content.UpgradesForSkill(skillId)) sig = sig.Add(st.UpgradeLevel(u.Id));
            sig = sig.Add(st.OvertimeLeft(skillId) > 0); // the speed summary changes when overtime starts or ends
            bool rebuilt = sig.Changed(ref upgradeStamp);
            if (rebuilt) BuildUpgrades();
            // Coins tick up almost every frame: the labels and Buy states below refresh 5x a second, not 60.
            float now = UnityEngine.Time.unscaledTime;
            if (!rebuilt && now < nextCoinRefresh) return;
            nextCoinRefresh = now + 0.2f;
            RefreshOvertime();
            RefreshOutfit();
            RefreshGloves();
            // Coins and materials (capped at what's needed) only change the "12 / 25" labels, tile prices and the Buy button.
            var have = new Stamp().Add(st.Coins).Add(selectedId);
            foreach (var m in matLabels) have = have.Add(Math.Min(st.Bank.Count(m.ItemId), m.Need));
            if (!have.Changed(ref coinsStamp) && !rebuilt) return;
            foreach (var m in matLabels)
            {
                long own = st.Bank.Count(m.ItemId);
                Ui.SetText(m.Label, Format.Compact(Math.Min(own, m.Need)) + " / " + Format.Whole(m.Need) + " " + Format.Plural(game.Content.ItemName(m.ItemId), m.Need));
                m.Label.EnableInClassList("good-text", own >= m.Need);
                m.Label.EnableInClassList("danger-text", own < m.Need);
            }
            foreach (var t in tiles)
            {
                t.Root.EnableInClassList("can-buy", game.CanBuy(t.Upgrade.Id) == null);
                t.Root.EnableInClassList("new", game.IsNewInShop(t.Upgrade.Id));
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
            newFrame = -1; // fresh tiles: mark them this frame
            upgradeBody.Clear();
            tiles.Clear();
            sections.Clear();
            var skill = game.Content.Skill(skillId);
            var b = game.Boosts(skillId);

            var summary = Ui.Div("card", "boost-summary");
            summary.Add(Art.Badge(Art.Skill(skillId), skill.Name, Theme.Skill(skillId)));
            var col = Ui.Div("header-col");
            col.Add(Ui.Text(skill.Name + " speed  ×" + b.SpeedMultiplier.ToString("0.##"), "h2"));
            col.Add(Ui.Text(skill.Kind == SkillKind.Combat
                ? "Training " + b.EfficiencyLevels + " (+" + Format.Percent(b.EfficiencyBonus) + ")  ·  a swing every " + Format.Seconds(CombatFormulas.AttackSeconds(game.Content, game.State, skillId))
                : BoostBreakdown(b), "dim", "small"));
            summary.Add(col);
            upgradeBody.Add(summary);

            if (skill.Kind == SkillKind.Combat)
                Strip("Training", "Repeatable: each level attacks faster", UpgradeKind.Efficiency);
            else
            {
                UpgradeDef firstTool = null;
                foreach (var u in game.Content.UpgradesForSkill(skillId)) if (u.Kind == UpgradeKind.Tool) { firstTool = u; break; }
                Strip("Tools", firstTool == null ? "" : "+" + Format.Percent(firstTool.Value) + " speed each, all stack", UpgradeKind.Tool);
                Strip("Workers", "Each works as fast as you", UpgradeKind.Worker);
                Strip("Know-how", "+speed per level", UpgradeKind.Efficiency);
                Strip("Thrift", "Chance to keep materials", UpgradeKind.Thrift);
                Strip("Surplus", "Chance of double output", UpgradeKind.Surplus);
                Strip(skill.ForemanTitle, "Gathers while you're elsewhere", UpgradeKind.Foreman);
            }
            if (skill.Kind != SkillKind.Combat) BuildOvertime();
            BuildOutfit();
            BuildGloves();

            if (selectedId == null || FindTile(selectedId) == null) selectedId = DefaultSelection();
            ShowDetail();
        }

        void Strip(string title, string hint, UpgradeKind kind)
        {
            var list = new List<UpgradeDef>();
            foreach (var u in game.Content.UpgradesForSkill(skillId)) if (u.Kind == kind) list.Add(u);
            if (list.Count == 0) return;
            bool anyNew = false;
            int owned = 0;
            foreach (var u in list)
            {
                if (game.IsNewInShop(u.Id)) anyNew = true;
                if (game.State.UpgradeLevel(u.Id) >= u.MaxLevel) owned++;
            }
            var sec = MakeSection(kind.ToString(), Art.Upgrade(list[0]), title, hint, anyNew);
            Ui.SetText(sec.Progress, list.Count == 1 && list[0].MaxLevel > 1
                ? "Lv " + game.State.UpgradeLevel(list[0].Id) + " / " + list[0].MaxLevel
                : owned + " / " + list.Count);
            var track = Ui.Div("shop-strip-tiles");
            for (int i = 0; i < list.Count; i++)
            {
                if (i > 0) track.Add(Ui.Text("›", "shop-tile-arrow"));
                track.Add(MakeTile(list[i]));
                sec.Tiles.Add(tiles[tiles.Count - 1]);
            }
            sec.Body.Add(track);
            sections.Add(sec);
        }

        /// <summary>A section card added to the upgrade body; fill <see cref="Section.Body"/>.</summary>
        Section MakeSection(string key, Texture2D icon, string title, string hint, bool defaultOpen)
        {
            var sec = new Section();
            sec.Root = Ui.Div("card", "shop-section");
            var head = Ui.Div("shop-section-head");
            head.Add(Art.Sprite(icon, Art.Px1, title, "shop-section-icon"));
            var col = Ui.Div("shop-section-col");
            var line = Ui.Div("row", "shop-section-line");
            sec.Title = Ui.Text(title, "shop-section-title");
            line.Add(sec.Title);
            sec.New = Ui.Text("", "shop-section-new");
            Ui.Show(sec.New, false);
            line.Add(sec.New);
            col.Add(line);
            if (!string.IsNullOrEmpty(hint)) col.Add(Ui.Text(hint, "dim", "small", "shop-section-hint"));
            head.Add(col);
            sec.Progress = Ui.Text("", "shop-section-progress");
            head.Add(sec.Progress);
            head.Add(Ui.Text("▸", "loot-caret", "shop-section-caret"));
            sec.Root.Add(head);
            sec.Body = Ui.Div("shop-section-body");
            sec.Root.Add(sec.Body);
            Ui.Fold(sec.Root, head, "fold.shop/" + skillId + "/" + key, defaultOpen);
            upgradeBody.Add(sec.Root);
            return sec;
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
            var isNew = Ui.Text("NEW", "shop-tile-new"); // shown by USS while the tile is .new
            isNew.pickingMode = PickingMode.Ignore;
            root.Add(isNew);
            var id = u.Id;
            root.RegisterCallback<ClickEvent>(e => Select(id));
            tiles.Add(new Tile { Root = root, Upgrade = u });
            return root;
        }

        /// <summary>What fits on a tile: "Bronze", "Fourth", "Lv 3 / 20".</summary>
        string ShortName(UpgradeDef u)
        {
            if (u.MaxLevel > 1) return "Lv " + game.State.UpgradeLevel(u.Id) + " / " + u.MaxLevel;
            if (u.Kind == UpgradeKind.Foreman) return game.Content.Skill(u.SkillId).ForemanTitle;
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
            var msg = u.Kind == UpgradeKind.Worker ? u.Name.Replace("Hire a", "Hired a") + "!"
                : u.Name + " bought";
            if (u.Kind == UpgradeKind.Foreman) msg = u.Name + " hired! Pick a node under the " + game.Content.Skill(u.SkillId).Name + " scene";
            else msg += "  " + game.Content.Skill(u.SkillId).Name + " ×" + game.Boosts(u.SkillId).SpeedMultiplier.ToString("0.##");
            toasts.Show(msg, "toast-level", null, Art.Upgrade(u));
        }

        // ---------------- Overtime ----------------
        // Pay the hired workers for an hour of overtime at a time: they work faster until it runs out.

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

    }
}
