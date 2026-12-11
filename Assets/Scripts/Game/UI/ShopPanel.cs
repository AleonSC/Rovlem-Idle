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
    public sealed class ShopPanel : Panel, IGainLane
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

        sealed class SellRow
        {
            public VisualElement Root;
            public ItemDef Item;
            public Label Count;
            public Label Total;
            public TextField Amount;
            /// <summary>The field's text when last read, so typing is parsed only when it changes.</summary>
            public string LastText = "";
            public long Value = 1;
            public Button SellBtn;
            public VisualElement Counter;
            /// <summary>Which layout the Sell button is placed for (portrait: on the top line, before the counter).</summary>
            public bool PortraitOrder;
            public readonly List<Button> Buttons = new List<Button>();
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

        /// <summary>Leaving the Sell tab: everything it listed has been seen, so it stops showing as new.</summary>
        void MarkListedSeen()
        {
            foreach (var r in liveRows) game.MarkSellSeen(r.Item.Id);
            newFrame = -1;
        }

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

        void BuildOvertime()
        {
            overtimeCard = null;
            overtimeSection = null;
            UpgradeDef firstWorker = null;
            foreach (var u in game.Content.UpgradesForSkill(skillId))
                if (u.Kind == UpgradeKind.Worker) { firstWorker = u; break; }
            if (firstWorker == null) return;

            var skill = game.Content.Skill(skillId);
            overtimeSection = MakeSection("Overtime", Art.Upgrade(firstWorker), "Overtime", "Pay your workers to go faster", false);
            overtimeSection.Root.AddToClassList("overtime-card");
            overtimeCard = Ui.Div("overtime-row");
            var col = Ui.Div("overtime-col");
            col.Add(Ui.Text("Hired workers work +" + Format.Percent(GameRules.OvertimeWorkerBonus) + " faster. Only runs down while you train "
                + skill.Name + (game.ForemanUpgrade(skillId) != null ? " (at " + Format.Percent(GameRules.ForemanRate) + " while only your " + skill.ForemanWord + " works)" : "")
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
            overtimeSection.Body.Add(overtimeCard);
        }

        // ---------------- Skilling outfit ----------------
        // One item that fills head, body and legs and adds XP in this skill (Outfits.cs). Bought into the bank only:
        // the player equips it (into this skill's gear set) from the bank or the Gear window.

        void BuildOutfit()
        {
            outfitCard = null;
            outfitSection = null;
            outfitItem = Outfits.For(game.Content, skillId);
            if (outfitItem == null) return;
            var it = outfitItem;
            var skill = game.Content.Skill(skillId);
            outfitSection = MakeSection("Outfit", Art.Item(it.Id), it.Name, "+" + Format.Percent(it.Outfit.XpBonus) + " " + skill.Name + " XP while worn", false);
            outfitSection.Root.AddToClassList("overtime-card");
            HoverCard.Attach(outfitSection.Title, WikiKind.Item, it.Id);
            outfitCard = Ui.Div("overtime-row");
            var col = Ui.Div("overtime-col");
            col.Add(Ui.Text("+" + Format.Percent(it.Outfit.XpBonus) + " " + skill.Name + " XP while worn. One item that fills your head, body and legs; "
                + "taking any of them off sends the whole outfit back to the bank. Wear it in your " + skill.Name + " gear set and it goes on whenever you train it.", "dim", "small"));
            outfitOwned = Ui.Text("", "small", "overtime-left");
            col.Add(outfitOwned);
            outfitCard.Add(col);
            outfitBuy = Ui.Btn("", BuyOutfit, "shop-detail-buy");
            outfitWrap = Ui.Div("buy-wrap");
            outfitWrap.Add(outfitBuy);
            outfitCard.Add(outfitWrap);
            outfitSection.Body.Add(outfitCard);
        }

        void RefreshOutfit()
        {
            if (outfitCard == null) return;
            var it = outfitItem;
            bool worn = Gear.Worn(game.State, EquipSlot.Body) == it.Id;
            long owned = game.OutfitsOwned(it.Id);
            outfitSection.Root.EnableInClassList("active", worn);
            Ui.SetText(outfitSection.Progress, worn ? "Wearing" : owned > 0 ? "Owned" : Format.Compact(it.Outfit.Cost) + "g");
            Ui.SetText(outfitOwned, worn ? "Wearing it" : owned > 0 ? "In your bank: equip it from the bank or the Gear window" : "Not owned");
            Ui.SetText(outfitBuy, "Buy  " + Format.Compact(it.Outfit.Cost) + "g");
            string why = game.CanBuyOutfit(it.Id);
            bool can = why == null && owned == 0;
            outfitBuy.SetEnabled(why == null);
            outfitBuy.EnableInClassList("btn-primary", can);
            outfitBuy.EnableInClassList("btn-secondary", !can);
            HoverCard.Hint(outfitWrap, why);
        }

        void BuyOutfit()
        {
            string why;
            if (!game.BuyOutfit(outfitItem.Id, out why)) { toasts.Show(why, "toast-danger"); return; }
            toasts.Show(outfitItem.Name + " bought: it's in your bank. Equip it in your " + game.Content.Skill(outfitItem.Outfit.SkillId).Name + " gear set", "toast-level", null, Art.Item(outfitItem.Id));
            coinsStamp = 0;
        }

        // ---------------- Skill gloves ----------------
        // Sold at level 99 in the skill: a pair for the gloves slot of this skill's gear set with a perk of its own.

        void BuildGloves()
        {
            glovesCard = null;
            glovesSection = null;
            glovesItem = Gloves.For(game.Content, skillId);
            if (glovesItem == null) return;
            var it = glovesItem;
            var skill = game.Content.Skill(skillId);
            bool locked = game.State.Level(skillId) < Gloves.Level;
            glovesSection = MakeSection("Gloves", Art.Item(it.Id), it.Name, Gloves.Describe(it.Glove) + " while worn", false);
            glovesSection.Root.AddToClassList("overtime-card");
            glovesSection.Root.AddToClassList("gloves-card");
            glovesSection.Root.EnableInClassList("locked", locked);
            HoverCard.Attach(glovesSection.Title, WikiKind.Item, it.Id);
            glovesCard = Ui.Div("overtime-row");
            var art = Ui.Div("gloves-art");
            var icon = ItemIcon.Make(it, it.Id, "icon-large");
            icon.AddToClassList("outfit-icon");
            art.Add(icon);
            art.Add(Ui.LevelBadge(Gloves.Level));
            glovesCard.Add(art);
            var col = Ui.Div("overtime-col");
            col.Add(Ui.Text(Gloves.Describe(it.Glove) + " while worn. Wear them in your " + skill.Name + " gear set and they go on whenever you train it.", "dim", "small"));
            glovesOwned = Ui.Text("", "small", "overtime-left");
            col.Add(glovesOwned);
            glovesCard.Add(col);
            glovesBuy = Ui.Btn("", BuyGloves, "shop-detail-buy");
            glovesWrap = Ui.Div("buy-wrap");
            glovesWrap.Add(glovesBuy);
            glovesCard.Add(glovesWrap);
            glovesSection.Body.Add(glovesCard);
        }

        void RefreshGloves()
        {
            if (glovesCard == null) return;
            var it = glovesItem;
            bool worn = Gear.Worn(game.State, EquipSlot.Gloves) == it.Id;
            long owned = game.GlovesOwned(it.Id);
            bool locked = game.State.Level(skillId) < Gloves.Level;
            glovesSection.Root.EnableInClassList("active", worn);
            Ui.SetText(glovesSection.Progress, worn ? "Wearing" : owned > 0 ? "Owned" : locked ? "Lv " + Gloves.Level : Format.Compact(it.Glove.Cost) + "g");
            Ui.SetText(glovesOwned, worn ? "Wearing them" : owned > 0 ? "In your bank: equip them from the bank or the Gear window"
                : locked ? "Unlocks at level " + Gloves.Level + " " + game.Content.Skill(skillId).Name : "Not owned");
            Ui.SetText(glovesBuy, "Buy  " + Format.Compact(it.Glove.Cost) + "g");
            string why = game.CanBuyGloves(it.Id);
            bool can = why == null && owned == 0;
            glovesBuy.SetEnabled(why == null);
            glovesBuy.EnableInClassList("btn-primary", can);
            glovesBuy.EnableInClassList("btn-secondary", !can);
            HoverCard.Hint(glovesWrap, why);
        }

        void BuyGloves()
        {
            string why;
            if (!game.BuyGloves(glovesItem.Id, out why)) { toasts.Show(why, "toast-danger"); return; }
            toasts.Show(glovesItem.Name + " bought: they're in your bank. Equip them in your " + game.Content.Skill(glovesItem.Glove.SkillId).Name + " gear set", "toast-level", null, Art.Item(glovesItem.Id));
            coinsStamp = 0;
        }

        float nextCoinRefresh;

        void RefreshOvertime()
        {
            if (overtimeCard == null) return;
            double left = game.State.OvertimeLeft(skillId);
            var b = game.Boosts(skillId);
            overtimeSection.Root.EnableInClassList("active", b.Overtime);
            Ui.SetText(overtimeSection.Progress, left > 0 ? Format.Duration(left) + " left" : "Not booked");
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

        void MarkSellSort()
        {
            foreach (var c in sellSortRow.Children())
                if (c is Button) c.EnableInClassList("selected", (SellSort)c.userData == sellSort);
        }

        /// <summary>Sellable stacks in the chosen order; ties keep first-found order so rows don't jump.</summary>
        void SortedSellStacks()
        {
            var c = game.Content;
            sellStacks.Clear();
            foreach (var stack in game.State.Bank.Items)
            {
                var item = c.Item(stack.ItemId);
                if (item == null || item.Category == ItemCategory.Currency || item.SellValue <= 0) continue;
                sellStacks.Add(stack);
            }
            if (sellSort == SellSort.Found) return;
            var index = new Dictionary<string, int>();
            for (int i = 0; i < sellStacks.Count; i++) index[sellStacks[i].ItemId] = i;
            sellStacks.Sort((a, b) =>
            {
                var ia = c.Item(a.ItemId);
                var ib = c.Item(b.ItemId);
                int x = 0;
                switch (sellSort)
                {
                    case SellSort.Name: x = string.Compare(ia.Name, ib.Name, StringComparison.CurrentCulture); break;
                    case SellSort.Total: x = (ib.SellValue * b.Count).CompareTo(ia.SellValue * a.Count); break;
                    case SellSort.Price: x = ib.SellValue.CompareTo(ia.SellValue); break;
                    case SellSort.Count: x = b.Count.CompareTo(a.Count); break;
                    case SellSort.Category: x = ((int)ia.Category).CompareTo((int)ib.Category); break;
                }
                return x != 0 ? x : index[a.ItemId].CompareTo(index[b.ItemId]);
            });
        }

        void RefreshSell()
        {
            if (!sellDirty) return;
            sellDirty = false;
            long total = game.BankValue();
            SortedSellStacks();
            sellRows.Begin();
            liveRows.Clear();
            sellOrder.Clear();
            foreach (var stack in sellStacks)
            {
                var item = game.Content.Item(stack.ItemId);
                var row = sellRows.Get(item.Id);
                sellOrder.Add(row.Root);
                Ui.SetText(row.Count, "×" + Format.Compact(stack.Count));
                Ui.SetText(row.Total, Format.Compact(item.SellValue * stack.Count) + "g");
                bool locked = game.State.LockedItems.Contains(item.Id);
                row.Root.EnableInClassList("locked", locked);
                row.Root.EnableInClassList("new", game.IsNewToSell(item.Id));
                foreach (var b in row.Buttons) b.SetEnabled(!locked);
                row.Amount.SetEnabled(!locked);
                liveRows.Add(row);
                PlaceSellButton(row);
                // Re-clamp to the new count, but leave the field alone unless it asks for more than you now have
                // (the bank changes while you type, and rewriting the field would fight the typing).
                if (ParseAmount(row.Amount.value ?? "") > Math.Max(1, stack.Count)) SetAmount(row, stack.Count);
                else row.LastText = null; // PollAmounts re-reads it against the new count
            }
            sellRows.End();
            // Reorder only if needed (moving elements resets hover).
            bool inOrder = sellList.childCount == sellOrder.Count;
            for (int i = 0; inOrder && i < sellOrder.Count; i++) inOrder = sellList[i] == sellOrder[i];
            if (!inOrder) foreach (var e in sellOrder) e.BringToFront();
            Ui.SetText(sellSummary, sellRows.Count == 0
                ? "Nothing to sell yet. Gather something first."
                : sellRows.Count + " items  ·  everything is worth " + Format.Compact(total) + " coins");
            UpdateSellAll();
        }

        SellRow MakeRow(ItemDef item)
        {
            var r = new SellRow { Root = Ui.Div("sell-row-item"), Item = item };
            r.Root.Add(ItemIcon.Make(item, item.Id, "icon-small"));
            var isNew = Ui.Text("NEW", "sell-new"); // shown by USS while the row is .new
            isNew.pickingMode = PickingMode.Ignore;
            r.Root.Add(isNew);
            // Pointing at a row counts as seeing it.
            r.Root.RegisterCallback<PointerEnterEvent>(e =>
            {
                if (!r.Root.ClassListContains("new")) return;
                game.MarkSellSeen(item.Id);
                r.Root.EnableInClassList("new", false);
                newFrame = -1;
            });
            var col = Ui.Div("header-col");
            col.Add(WikiLinks.Item(game.Content, item.Id, "card-title"));
            col.Add(Ui.Text(item.SellValue + "g each", "dim", "small"));
            r.Root.Add(col);
            r.Count = Ui.Text("", "sell-count");
            r.Root.Add(r.Count);
            r.Total = Ui.Text("", "gold-text", "sell-total");
            r.Root.Add(r.Total);

            var counter = Ui.Div("sell-counter");
            foreach (var step in new long[] { 100, 50, 10, 1 })
            {
                long d = step;
                var b = Ui.Btn("−" + d, () => SetAmount(r, r.Value - d), "btn-secondary", "btn-small", "sell-step");
                if (d == 50) b.AddToClassList("step-50"); // hidden in portrait to fit
                counter.Add(b);
                r.Buttons.Add(b);
            }
            r.Amount = new TextField { maxLength = 12, value = "1" };
            r.Amount.AddToClassList("sell-amount");
            r.LastText = "1";
            // Typing is read in PollAmounts; leaving the field tidies it (empty or junk becomes the clamped number).
            r.Amount.RegisterCallback<FocusOutEvent>(e => SetAmount(r, r.Value));
            counter.Add(r.Amount);
            foreach (var step in new long[] { 1, 10, 50, 100 })
            {
                long d = step;
                var b = Ui.Btn("+" + d, () => SetAmount(r, r.Value + d), "btn-secondary", "btn-small", "sell-step");
                if (d == 50) b.AddToClassList("step-50");
                counter.Add(b);
                r.Buttons.Add(b);
            }
            var max = Ui.Btn("Max", () => SetAmount(r, game.State.Bank.Count(item.Id)), "btn-ghost", "btn-small", "sell-max");
            counter.Add(max);
            r.Root.Add(counter);
            r.Counter = counter;
            r.SellBtn = Ui.Btn("Sell", () => SellRowAmount(r), "btn-primary", "btn-small", "sell-go");
            r.Root.Add(r.SellBtn);
            r.Buttons.Add(max);
            r.Buttons.Add(r.SellBtn);
            return r;
        }

        /// <summary>Clamp to 1..bank count, write it into the field, and update the Sell button's price.</summary>
        void SetAmount(SellRow r, long v)
        {
            long have = game.State.Bank.Count(r.Item.Id);
            r.Value = Math.Max(1, Math.Min(v, Math.Max(1, have)));
            string text = r.Value.ToString();
            if (r.Amount.value != text) r.Amount.value = text;
            r.LastText = text;
            UpdateSellBtn(r);
        }

        void UpdateSellBtn(SellRow r)
        {
            Ui.SetText(r.SellBtn, "Sell  ·  " + Format.Compact(r.Value * r.Item.SellValue) + "g");
        }

        /// <summary>Read typed amounts (digits only). Clamping waits for focus-out or Sell, so typing isn't fought.</summary>
        void PollAmounts()
        {
            foreach (var r in liveRows)
            {
                string t = r.Amount.value ?? "";
                if (t == r.LastText) continue;
                r.LastText = t;
                long v = ParseAmount(t);
                long have = game.State.Bank.Count(r.Item.Id);
                r.Value = Math.Max(1, Math.Min(v, Math.Max(1, have)));
                UpdateSellBtn(r);
            }
        }

        static long ParseAmount(string t)
        {
            long v = 0;
            foreach (char ch in t)
            {
                if (ch < '0' || ch > '9') continue;
                if (v > long.MaxValue / 10 - 9) return long.MaxValue;
                v = v * 10 + (ch - '0');
            }
            return v;
        }

        void SellRowAmount(SellRow r)
        {
            PollAmounts();
            toasts.Sell(game, r.Item.Id, r.Value);
            sellDirty = true;
        }

        void UpdateSellAll()
        {
            long v = game.ValueOfSellAll();
            sellAllBtn.SetEnabled(v > 0);
            Ui.SetText(sellAllBtn, confirmUntil > 0 ? "Sure? Sell for " + Format.Compact(v) + "g" : v > 0 ? "Sell all unlocked  ·  " + Format.Compact(v) + "g" : "Sell all unlocked");
            sellAllBtn.EnableInClassList("confirming", confirmUntil > 0);
        }

        void SellAllClicked()
        {
            // A double-click mustn't answer its own "Sure?": the confirming click has to come a moment later.
            if (Settings.ConfirmSellAll && confirmUntil > 0 && Ui.TooSoon(confirmUntil - 4f)) return;
            if (Settings.ConfirmSellAll && confirmUntil < 0)
            {
                confirmUntil = Time.unscaledTime + 4f;
                UpdateSellAll();
                return;
            }
            confirmUntil = -1;
            long coins = game.SellAllUnlocked();
            if (coins > 0) toasts.Show("Sold everything unlocked for " + Format.Compact(coins) + " coins", "toast-info", null, Art.Item(ItemIds.Coins));
            sellDirty = true;
        }
    }
}
