using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The shop (the only place items are sold): a "◆ SHOP ◆" plank header (icon and coins at its left), a big tab bar under it, a Supplies tab (first: every skill's shop supplies, one section per skill), a Buy items tab (per skill, icon-only skill chips with the picked one named; in landscape three side-by-side columns, Upgrades, Crew and Gear, of full boxes, one per upgrade line, tools and workers as one tier box each that checks tiers off (ShopPanel.Boxes.cs), in portrait foldable groups, closed until opened: Skill upgrades (tools, encyclopedia, yield: thrift + surplus), Crew (workers, foreman; overtime is booked from the skill panel, OvertimeWindow) and Gear (outfit, gloves); a collapsible section for each, each tile a card with its own materials and Buy button) and a Sell
    /// tab (every sellable bank item with an amount counter: −100/−50/−10/−1, typed number, +1/+10/+50/+100, Max, then Sell; plus "Sell all unlocked", which asks first
    /// unless turned off in Settings). Sell rows sort by found order, name, stack total, price, count or category. The Sell tab shows what the bank is worth. Upgrade tiles rebuild only when owned
    /// upgrades or the skill's level change (coins only update the Buy buttons in place); sell rows
    /// update when the bank changes. What can be bought now is "new": an "N NEW" tag on the Upgrades tab, a red ◆ on its skill chip, a NEW tag on the tile.
    /// Sell rows not looked at yet are new too ("N NEW" on the Sell tab, NEW on the row) until pointed at or the tab is left.
    /// </summary>
    public sealed partial class ShopPanel : Panel
    {
        readonly Game game;
        readonly Toasts toasts;
        readonly Button suppliesTab, upgradesTab, sellTab;
        readonly VisualElement suppliesView, upgradesView, sellView;
        /// <summary>The Supplies tab's sections, one per skill (built once: the list never changes).</summary>
        readonly VisualElement supplyBody;
        readonly VisualElement skillChips;
        /// <summary>Portrait: the skill chips go in this sideways strip (one row) instead of wrapping.</summary>
        readonly Carousel skillScroll;
        bool portrait;
        readonly VisualElement upgradeBody;
        readonly VisualElement sellList;
        readonly Label sellSummary, sellTabValue;
        /// <summary>"New" = can be bought now (the same count as the sidebar's "N new"): on the Upgrades tab, each skill chip and each tile.</summary>
        readonly Label upgradesNew, sellNew;
        /// <summary>A small red ◆ on each skill chip while that skill has something new.</summary>
        readonly Dictionary<string, VisualElement> chipNew = new Dictionary<string, VisualElement>();
        readonly ShopNews news;
        /// <summary>Recounts the NEW pips and re-marks the tiles a few times a second; reset to do it next frame.</summary>
        Throttle newCheck;
        readonly Button sellAllBtn;
        readonly Label sellAllLabel;
        float confirmUntil = -1;
        readonly KeyedRows<SellRow> sellRows;
        enum SellSort { Found, Name, Total, Price, Count, Category }
        SellSort sellSort;
        readonly VisualElement sellSortRow;
        readonly Carousel sellSortScroll;
        readonly List<ItemStack> sellStacks = new List<ItemStack>();
        readonly List<string> shopSkills = new List<string>();
        string skillId;
        long upgradeStamp, coinsStamp, worthStamp;
        /// <summary>Top right of the header: holds GameScreen's second coin counter (the first is in the top bar).</summary>
        public readonly VisualElement CoinSlot;
        bool sellDirty = true;
        bool selling;
        readonly List<BuyButton> buyButtons = new List<BuyButton>();
        readonly List<MatLabel> matLabels = new List<MatLabel>();
        readonly List<Tile> tiles = new List<Tile>();
        readonly System.Action<string, long> onBank;
        // The skill's outfit (Outfits.cs) and gloves (Gloves.cs) items; their cards are Offer fields below.
        ItemDef outfitItem, glovesItem;

        sealed class BuyButton
        {
            public Button Button;
            /// <summary>The small ribbon around the button: takes the hint (a disabled button gets no pointer events).</summary>
            public VisualElement Wrap;
            public UpgradeDef Upgrade;
        }

        /// <summary>"12 / 25 Iron Bars" on an upgrade card: the count (green or red) updated in place as the bank fills.</summary>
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
        /// <summary>The group (Skill upgrades / Crew / Gear) new sections go into while building; see <see cref="Group"/>.</summary>
        VisualElement groupBody;
        /// <summary>Each group's root and body, so empty groups can be hidden.</summary>
        readonly List<KeyValuePair<VisualElement, VisualElement>> groups = new List<KeyValuePair<VisualElement, VisualElement>>();
        Section outfitSection, glovesSection;
        /// <summary>Landscape: the groups are side-by-side open columns (<see cref="Group"/>); built from <c>!portrait</c>.</summary>
        bool columns;
        /// <summary>Landscape column heads: each group's "N NEW" tag and the sections under it.</summary>
        sealed class GroupNew { public Label New; public readonly List<Section> Sections = new List<Section>(); }
        readonly List<GroupNew> groupNews = new List<GroupNew>();
        GroupNew currentGroup;

        sealed class Tile
        {
            public VisualElement Root;
            public UpgradeDef Upgrade;
        }

        /// <summary>The rows on show, so the amount fields can be read each frame.</summary>
        readonly List<SellRow> liveRows = new List<SellRow>();

        public ShopPanel(Game game, Toasts toasts, ShopNews news) : base("panel", "shop-panel")
        {
            this.game = game;
            this.toasts = toasts;
            this.news = news;
            onBank = (id, delta) => sellDirty = true;
            game.State.Bank.Changed += onBank;
            foreach (var s in game.Content.SkillList)
                if (game.Content.UpgradesForSkill(s.Id).Count > 0) shopSkills.Add(s.Id);

            // Banner header: at the left the shop's icon in a square gold frame and the coins in a banner card, then a
            // fading gold rule to "◆ SHOP ◆" on a wooden plank in the middle, and the rule again to the right.
            var header = Ui.Div("shop-header");
            var headLeft = Ui.Div("shop-head-side", "left");
            var frame = Ui.Div("shop-head-frame");
            frame.Add(Art.Sprite(Art.Skill("shop"), 0, "Shop", "shop-head-icon"));
            headLeft.Add(frame);
            CoinSlot = Banner.Card("shop-coin-slot"); // GameScreen puts a coin counter here
            headLeft.Add(CoinSlot);
            headLeft.Add(HeadRule(false));
            header.Add(headLeft);
            var plank = Banner.Plank("SHOP", false, "shop-head-plank");
            plank.Insert(0, Ui.Div("shop-plank-diamond"));
            plank.Add(Ui.Div("shop-plank-diamond"));
            header.Add(plank);
            var headRight = Ui.Div("shop-head-side", "right");
            headRight.Add(HeadRule(true));
            header.Add(headRight);
            Root.Add(header);
            var tabs = Ui.Div("shop-tabs");
            Label unused;
            suppliesTab = BigTab(SupplyIcon(), "Supplies", null, () => SetTab(ShopView.Supplies), out unused);
            upgradesTab = BigTab(Art.Skill("shop"), "Buy items", null, () => SetTab(ShopView.Upgrades), out unused);
            upgradesNew = TabTag(upgradesTab);
            sellTab = BigTab(Art.Item(ItemIds.Coins), "Sell items", "", () => SetTab(ShopView.Sell), out sellTabValue);
            sellNew = TabTag(sellTab);
            tabs.Add(suppliesTab);
            tabs.Add(upgradesTab);
            tabs.Add(sellTab);
            Ui.MarkEnds(tabs);
            // Tabs, chips and sections share one full-width column.
            var left = Ui.Div("shop-body");
            left.Add(tabs);
            Root.Add(left);

            // ---- Supplies ----
            suppliesView = Ui.Div("shop-view");
            var supplyScroll = new Carousel("panel-scroll", "shop-main");
            supplyBody = Ui.Div("upgrade-body", "supply-body");
            supplyScroll.Add(supplyBody);
            suppliesView.Add(supplyScroll);
            left.Add(suppliesView);
            BuildSupplies();

            // ---- Upgrades ----
            upgradesView = Ui.Div("shop-view");
            skillChips = Ui.Div("chip-row");
            foreach (var id in shopSkills)
            {
                var sid = id;
                var chip = Ui.Div("chip", "shop-skill-chip");
                chip.Add(Art.Sprite(Art.Skill(sid), 0, game.Content.Skill(sid).Name, "shop-chip-icon"));
                chip.Add(Ui.Text(game.Content.Skill(sid).Name, "chip-label"));
                chip.userData = sid;
                var dot = Ui.Div("shop-chip-new"); // red ◆: something new for this skill
                dot.pickingMode = PickingMode.Ignore;
                Ui.Show(dot, false);
                chip.Add(dot);
                chipNew[sid] = dot;
                Ui.OnClick(chip, e => SelectSkill(sid));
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
            left.Add(upgradesView);

            // ---- Sell ----
            sellView = Ui.Div("shop-view");
            var sellBar = Banner.Card("sell-bar", "dim");
            sellSummary = Ui.Text("", "sell-summary");
            sellBar.Add(sellSummary);
            // Red (it sells), with a small red ◆ before the label.
            sellAllBtn = Ui.Btn("", SellAllClicked, "btn-danger", "sell-all");
            sellAllBtn.Add(Ui.Div("sell-all-diamond"));
            sellAllLabel = Ui.Text("Sell all unlocked", "sell-all-label");
            sellAllBtn.Add(sellAllLabel);
            HoverCard.Hint(sellAllBtn, "Sells every unlocked item. Locked items and your combat food are kept.");
            sellBar.Add(sellAllBtn);
            sellView.Add(sellBar);
            sellSortRow = Ui.Div("chip-row", "bank-sort", "sell-sort");
            sellSortRow.Add(Ui.Text("Sort", "dim", "bank-sort-label", "sell-sort-label"));
            foreach (SellSort ss in Enum.GetValues(typeof(SellSort)))
            {
                var mode = ss;
                var chip = Ui.Btn(ss.ToString(), () => { sellSort = mode; MarkSellSort(); sellDirty = true; }, "chip", "sell-sort-chip");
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

            SetTab(ShopView.Supplies);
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

        /// <summary>The header's gold line fading toward the plank, a ◆ at the plank's end (<paramref name="right"/>:
        /// the mirror, on the right of the plank).</summary>
        static VisualElement HeadRule(bool right)
        {
            var r = Ui.Div("shop-head-rule");
            r.EnableInClassList("right", right);
            var line = Ui.Div("shop-head-rule-line");
            var dia = Ui.Div("shop-head-rule-diamond");
            if (right) { r.Add(dia); r.Add(line); }
            else { r.Add(line); r.Add(dia); }
            return r;
        }

        /// <summary>A large tab, a wide square box: icon, a bold label and a dim second line (returned so it can change;
        /// null = no line), then a NEW tag at the right (<see cref="TabTag"/>). The selected one is a banner card.</summary>
        static Button BigTab(Texture2D icon, string label, string sub, Action onClick, out Label subLabel)
        {
            var b = Ui.Btn("", onClick, "tab", "shop-tab");
            Banner.Card(b); // the inner line shows only while selected (USS)
            b.Add(Art.Sprite(icon, 0, label, "shop-tab-icon"));
            var col = Ui.Div("shop-tab-col");
            col.Add(Ui.Text(label, "shop-tab-label"));
            subLabel = Ui.Text(sub ?? "", "shop-tab-sub");
            if (sub != null) col.Add(subLabel);
            b.Add(col);
            return b;
        }

        /// <summary>"3 NEW" gold tag at a big tab's right end: hidden while 0 (<see cref="Ui.SetPip"/>).</summary>
        static Label TabTag(Button tab)
        {
            var l = Ui.Pip(tab, "shop-tab-new");
            l.AddToClassList("gold-tag");
            l.AddToClassList("small");
            return l;
        }

        /// <summary>The NEW counts (per skill from <see cref="ShopNews"/>, and items not seen on the Sell tab) and
        /// the shown tiles' marks. A few times a second, not every frame.</summary>
        void RefreshNew()
        {
            if (!newCheck.Due(0.25f)) return;
            foreach (var sid in shopSkills) Ui.Show(chipNew[sid], news.For(sid) > 0);
            Ui.SetPip(upgradesNew, news.Total, " NEW");
            Ui.SetPip(sellNew, game.NewToSellCount(), " NEW");
            MarkTiles();
            foreach (var sec in sections)
            {
                int n = 0;
                foreach (var t in sec.Tiles) if (t.Root.ClassListContains("new")) n++;
                Ui.SetPip(sec.New, n, " NEW");
            }
            foreach (var g in groupNews)
            {
                int n = 0;
                foreach (var sec in g.Sections)
                    foreach (var t in sec.Tiles) if (t.Root.ClassListContains("new")) n++;
                Ui.SetPip(g.New, n, " NEW");
            }
        }

        /// <summary>Tiles that can be bought now glow; the NEW ones get the tag.</summary>
        void MarkTiles()
        {
            foreach (var t in tiles)
            {
                bool can = game.CanBuyNow(t.Upgrade.Id);
                t.Root.EnableInClassList("can-buy", can);
                t.Root.EnableInClassList("new", can && game.IsNewInShop(t.Upgrade.Id));
            }
        }

        public override void Unbind() { game.State.Bank.Changed -= onBank; }

        public override void OnHide() { if (selling) MarkListedSeen(); }

        enum ShopView { Supplies, Upgrades, Sell }
        ShopView view;

        void SetTab(ShopView v)
        {
            bool sell = v == ShopView.Sell;
            if (selling && !sell) MarkListedSeen();
            selling = sell;
            view = v;
            suppliesTab.EnableInClassList("selected", v == ShopView.Supplies);
            upgradesTab.EnableInClassList("selected", v == ShopView.Upgrades);
            sellTab.EnableInClassList("selected", sell);
            Ui.Show(suppliesView, v == ShopView.Supplies);
            Ui.Show(upgradesView, v == ShopView.Upgrades);
            Ui.Show(sellView, sell);
            suppliesStamp = 0;
            sellDirty = true;
            confirmUntil = -1;
            upgradeStamp = 0;
        }

        void SelectSkill(string id)
        {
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
            upgradeStamp = 0; // landscape lays the groups out as columns, portrait as folds: rebuild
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
            if (new Stamp().Add((long)game.State.Bank.Version).Changed(ref worthStamp))
                Ui.SetText(sellTabValue, "Bank worth " + Format.Compact(game.BankValue()) + "g");
            if (selling) { RefreshSell(); PollAmounts(); }
            else if (view == ShopView.Supplies) { if (coinCheck.Due(0.2f)) RefreshSupplies(); }
            else RefreshUpgrades();
            RefreshNew();
        }

        // ---------------- Upgrades ----------------
        // One strip of cards per group: each card shows its upgrade's art, effect, materials and its own Buy button.

        Throttle coinCheck;

        void RefreshUpgrades()
        {
            if (skillId == null) return;
            var st = game.State;
            // Rebuild only when something that changes a tile's state changed (not on every item gained,
            // which would eat clicks mid-press).
            var sig = new Stamp().Add(skillId).Add(st.Level(skillId)).Add(game.Rank(skillId)); // a new rank can open hiring (Ranks.cs)
            foreach (var u in game.Content.UpgradesForSkill(skillId)) sig = sig.Add(st.UpgradeLevel(u.Id));
            sig = sig.Add(st.OvertimeLeft(skillId) > 0); // the Know-how speed line changes when overtime starts or ends
            bool rebuilt = sig.Changed(ref upgradeStamp);
            if (rebuilt) BuildUpgrades();
            // Coins tick up almost every frame: the labels and Buy states below refresh 5x a second, not 60.
            bool due = coinCheck.Due(0.2f);
            if (!rebuilt && !due) return;
            RefreshOutfit();
            RefreshGloves();
            // Coins and materials (capped at what's needed) only change the "12 / 25" labels, tile prices and the Buy button.
            var have = new Stamp().Add(st.Coins);
            foreach (var m in matLabels) have = have.Add(Math.Min(st.Bank.Count(m.ItemId), m.Need));
            if (!have.Changed(ref coinsStamp) && !rebuilt) return;
            foreach (var m in matLabels)
            {
                long own = st.Bank.Count(m.ItemId);
                Ui.SetText(m.Label, Format.Compact(Math.Min(own, m.Need)) + " / " + Format.Whole(m.Need));
                m.Label.EnableInClassList("good-text", own >= m.Need);
                m.Label.EnableInClassList("danger-text", own < m.Need);
            }
            MarkTiles();
            foreach (var b in buyButtons)
            {
                bool can = game.CanBuyNow(b.Upgrade.Id);
                b.Button.SetEnabled(can);
                b.Button.EnableInClassList("btn-primary", can);
                b.Button.EnableInClassList("btn-secondary", !can);
                b.Wrap.EnableInClassList("off", !can); // grey tails while it can't be bought
                HoverCard.Hint(b.Wrap, can ? null : game.CanBuy(b.Upgrade.Id)); // on the wrapper: a disabled button gets no pointer events
            }
        }

        void BuildUpgrades()
        {
            newCheck.Reset(); // fresh tiles: mark them this frame
            upgradeBody.Clear();
            tiles.Clear();
            buyButtons.Clear();
            matLabels.Clear();
            sections.Clear();
            groupNews.Clear();
            currentGroup = null;
            columns = !portrait;
            upgradeBody.EnableInClassList("shop-columns", columns);
            var skill = game.Content.Skill(skillId);
            var b = game.Boosts(skillId);

            // Three groups (supplies have their own tab): what makes you better at the skill, the crew that works it for you, and what you wear.
            groups.Clear();
            if (columns) BuildBoxes(skill);
            else if (skill.Kind == SkillKind.Combat)
            {
                Group("Skill upgrades", "Make you better at " + skill.Name);
                SpeedLine(Strip("Training", skill.Name + " speed ×" + b.SpeedMultiplier.ToString("0.##"), UpgradeKind.Efficiency), skill, b,
                    "Training " + b.EfficiencyLevels + " (+" + Format.Percent(b.EfficiencyBonus) + ")  ·  a swing every "
                    + Format.Seconds(CombatFormulas.AttackSeconds(game.Content, game.State, skillId)));
            }
            else
            {
                Group("Skill upgrades", "Make you better at " + skill.Name);
                UpgradeDef firstTool = null;
                foreach (var u in game.Content.UpgradesForSkill(skillId)) if (u.Kind == UpgradeKind.Tool) { firstTool = u; break; }
                Strip("Tools", firstTool == null ? "" : "+" + Format.Percent(firstTool.Value) + " speed each, all stack", UpgradeKind.Tool);
                SpeedLine(Strip("Encyclopedia", skill.Name + " speed ×" + b.SpeedMultiplier.ToString("0.##"), UpgradeKind.Efficiency), skill, b, BoostBreakdown(b));
                Strip("Yield", "Chance to keep materials or make extra", UpgradeKind.Thrift, UpgradeKind.Surplus);
                Group("Crew", "People who work " + skill.Name + " for you");
                Strip("Workers", "Each works as fast as you", UpgradeKind.Worker);
                Strip(skill.ForemanTitle, "Gathers while you're elsewhere", UpgradeKind.Foreman);
            }
            if (!columns)
            {
                Group("Gear", "Clothing worn for " + skill.Name);
                BuildOutfit();
                BuildGloves();
            }
            groupBody = null;
            currentGroup = null;
            // A group with nothing in it (combat has no crew; skills without an outfit) isn't shown.
            VisualElement lastShown = null;
            foreach (var g in groups)
            {
                bool show = g.Value.childCount > 0;
                Ui.Show(g.Key, show);
                g.Key.RemoveFromClassList("last");
                if (show) lastShown = g.Key;
            }
            if (lastShown != null) lastShown.AddToClassList("last"); // the last column has no gap on its right
        }

        /// <summary>Starts a group: a chevron and a section title (gold caps, dim note, fading rule), then the sections
        /// built after it until the next group. Click the head to fold it; closed until first opened, saved per group.</summary>
        void Group(string title, string hint)
        {
            if (columns) { GroupColumn(title, hint); return; }
            var g = Ui.Div("shop-group");
            var head = Banner.Section(title, hint, "shop-group-head");
            var caret = Ui.Div("shop-group-caret"); // turns down while open (USS)
            Art.Set(caret, Art.Load("Ui", "chevron_right"));
            head.Insert(0, caret);
            HoverCard.Hint(head, "Show or hide " + title);
            g.Add(head);
            groupBody = Ui.Div("shop-group-body");
            g.Add(groupBody);
            FoldMotion.Bind(g, head, groupBody, "fold.shopgroup/" + title, false);
            upgradeBody.Add(g);
            groups.Add(new KeyValuePair<VisualElement, VisualElement>(g, groupBody));
        }

        /// <summary>Landscape: a group as an open column, a dim banner card the full height of the row: a head (gold
        /// diamond, GOLD CAPS title, "N NEW" tag at the right), a dim one-line note, then its sections as ruled
        /// sub-heads over rows (see <see cref="MakeSection"/>, <see cref="MakeTile"/>). No fold.</summary>
        void GroupColumn(string title, string hint)
        {
            var col = Banner.Card("shop-col", "dim");
            var head = Ui.Div("shop-col-head");
            head.Add(Ui.Div("shop-col-diamond"));
            head.Add(Ui.Text(title.ToUpperInvariant(), "shop-col-title"));
            currentGroup = new GroupNew { New = Banner.Tag("", "small", "shop-col-new") };
            Ui.Show(currentGroup.New, false);
            head.Add(currentGroup.New);
            col.Add(head);
            groupBody = Ui.Div("shop-col-body");
            col.Add(groupBody);
            upgradeBody.Add(col);
            groups.Add(new KeyValuePair<VisualElement, VisualElement>(col, groupBody));
            groupNews.Add(currentGroup);
        }

        /// <summary>The skill's speed, "Mining speed ×2.31" (number in gold) over its breakdown, at the top of the
        /// Know-how (Training) section.</summary>
        static void SpeedLine(Section sec, SkillDef skill, SkillBoosts b, string breakdown)
        {
            if (sec == null) return;
            var col = Ui.Div("shop-speed-col");
            var line = Ui.Div("row", "shop-speed-line");
            line.Add(Ui.Text(skill.Name + " speed", "shop-speed-title"));
            line.Add(Ui.Text("×" + b.SpeedMultiplier.ToString("0.##"), "shop-speed-value"));
            col.Add(line);
            col.Add(Ui.Text(breakdown, "shop-speed-sub"));
            sec.Body.Insert(0, col);
        }

        /// <summary>A section of every upgrade of the given kinds (in kind order). The first kind names its fold state.
        /// Null when there are none.</summary>
        Section Strip(string title, string hint, params UpgradeKind[] kinds)
        {
            var list = new List<UpgradeDef>();
            foreach (var kind in kinds)
                foreach (var u in game.Content.UpgradesForSkill(skillId)) if (u.Kind == kind) list.Add(u);
            if (list.Count == 0) return null;
            bool anyNew = false, allRepeatable = true;
            int owned = 0, levels = 0, maxLevels = 0;
            foreach (var u in list)
            {
                if (game.IsNewInShop(u.Id)) anyNew = true;
                if (game.State.UpgradeLevel(u.Id) >= u.MaxLevel) owned++;
                if (u.MaxLevel <= 1) allRepeatable = false;
                levels += game.State.UpgradeLevel(u.Id);
                maxLevels += u.MaxLevel;
            }
            var sec = MakeSection(kinds.Length == 1 ? kinds[0].ToString() : title, Art.Upgrade(list[0]), title, hint, anyNew);
            // Repeatable upgrades (know-how; thrift + surplus) count levels; one-off tiers (tools, workers) count owned.
            Ui.SetText(sec.Progress, allRepeatable
                ? "Lv " + levels + " / " + maxLevels
                : owned + " / " + list.Count);
            var track = Ui.Div("shop-strip-tiles");
            for (int i = 0; i < list.Count; i++)
            {
                track.Add(MakeTile(list[i]));
                sec.Tiles.Add(tiles[tiles.Count - 1]);
            }
            Ui.MarkEnds(track); // landscape rows: no rule above the first
            sec.Body.Add(track);
            sections.Add(sec);
            return sec;
        }

        /// <summary>A section card added to the upgrade body; fill <see cref="Section.Body"/>.</summary>
        Section MakeSection(string key, Texture2D icon, string title, string hint, bool defaultOpen)
        {
            return MakeSection(skillId, key, icon, title, hint, defaultOpen);
        }

        /// <summary>As above, folded per <paramref name="foldSkill"/> (the Supplies tab has one section per skill).</summary>
        Section MakeSection(string foldSkill, string key, Texture2D icon, string title, string hint, bool defaultOpen)
        {
            var sec = new Section();
            // A dim banner card: well icon, title, NEW tag, dim hint, gold progress at the right, chevron.
            // Landscape columns: a plain ruled sub-head instead, always open (USS: .shop-columns).
            sec.Root = columns ? Ui.Div("shop-section") : Banner.Card("shop-section", "dim");
            var head = Ui.Div("shop-section-head");
            var well = Ui.Div("shop-well", "shop-section-well");
            well.Add(Art.Sprite(icon, 0, title, "shop-section-icon"));
            head.Add(well);
            sec.Title = Ui.Text(title, "shop-section-title");
            head.Add(sec.Title);
            sec.New = Banner.Tag("", "small", "shop-section-new");
            Ui.Show(sec.New, false);
            head.Add(sec.New);
            if (!string.IsNullOrEmpty(hint)) head.Add(Ui.Text(hint, "shop-section-hint"));
            sec.Progress = Ui.Text("", "shop-section-progress");
            head.Add(sec.Progress);
            head.Add(Art.Sprite(Art.Load("Ui", "chevron_right"), 0, "", "shop-section-caret"));
            sec.Root.Add(head);
            sec.Body = Ui.Div("shop-section-body");
            sec.Root.Add(sec.Body);
            if (columns) sec.Root.AddToClassList("open");
            else FoldMotion.Bind(sec.Root, head, sec.Body, "fold.shop/" + foldSkill + "/" + key, defaultOpen);
            (groupBody ?? upgradeBody).Add(sec.Root);
            if (currentGroup != null) currentGroup.Sections.Add(sec);
            return sec;
        }

        /// <summary>An upgrade card: art (wiki hover, level badge while too low), name, effect, materials, then Buy
        /// (or Owned / Maxed, or why it's locked). Buy and the material labels update in <see cref="RefreshUpgrades"/>.</summary>
        VisualElement MakeTile(UpgradeDef u)
        {
            var st = game.State;
            int lvl = st.UpgradeLevel(u.Id);
            bool maxed = lvl >= u.MaxLevel;
            string lockedWhy = maxed ? null : game.UpgradeLockReason(u.Id);
            bool locked = lockedWhy != null;

            // A square box: well art (red LV tag while too low), name, dim effect, materials, then a small Buy ribbon
            // (or an OWNED / MAXED tag, or the dim lock reason). NEW tag on the top-right corner.
            var root = Ui.Div("shop-tile");
            root.EnableInClassList("owned", maxed);
            root.EnableInClassList("locked", locked);
            var art = Ui.Div("shop-well", "shop-tile-art");
            var icon = Art.Sprite(Art.Upgrade(u), 0, u.Name, "shop-tile-icon");
            art.Add(HoverCard.Attach(icon, WikiKind.Upgrade, u.Id));
            if (!maxed && u.LevelRequired > 1 && st.Level(u.SkillId) < u.LevelRequired) art.Add(Ui.LevelBadge(u.LevelRequired));
            root.Add(art);
            // Landscape rows: name, level, effect and materials stack in a column beside the art.
            var text = columns ? Ui.Div("shop-tile-text") : root;
            if (columns) root.Add(text);
            text.Add(HoverCard.Attach(Ui.Text(u.Name, "shop-tile-name"), WikiKind.Upgrade, u.Id));
            if (u.MaxLevel > 1 && !columns) text.Add(Ui.Text("Level " + lvl + " / " + u.MaxLevel, "shop-tile-level"));
            text.Add(Ui.Text(u.Description, "shop-tile-desc"));
            lastText = columns ? text : null;
            lastTrack = u.MaxLevel > 1 && columns ? LevelTrack(lvl, u.MaxLevel) : null; // boxes: a gold bar and "4 / 20"
            if (lastTrack != null) text.Add(lastTrack);
            VisualElement mats = null;
            if (!maxed && u.Materials.Count > 0)
            {
                // Bars it's forged from: icon, "12 / 25" (green when there's enough, red while short), "Iron Bars".
                mats = Ui.Div("upgrade-mats", "shop-tile-mats");
                foreach (var m in u.Materials)
                {
                    var chip = Ui.Div("row", "upgrade-mat", "shop-tile-mat-row");
                    chip.Add(HoverCard.Attach(Art.Sprite(Art.Item(m.ItemId), 0, game.Content.ItemName(m.ItemId), "shop-mat-icon"), WikiKind.Item, m.ItemId));
                    var label = Ui.Text("", "shop-tile-mat"); // count and colour set by RefreshUpgrades
                    matLabels.Add(new MatLabel { Label = label, ItemId = m.ItemId, Need = m.Count });
                    chip.Add(label);
                    chip.Add(Ui.Text(Format.Plural(game.Content.ItemName(m.ItemId), m.Count), "shop-tile-mat-name"));
                    mats.Add(chip);
                }
                if (!columns) text.Add(mats);
            }
            root.Add(Ui.Div("shop-tile-spacer"));
            // Boxes: the bars it needs sit at the left of the bottom line, under the divider, with Buy at the right.
            if (columns && mats != null) root.Add(mats);
            if (maxed) root.Add(Banner.Tag(u.MaxLevel == 1 ? "OWNED" : "MAXED", "small", "shop-tile-status"));
            else if (locked) root.Add(Ui.Text(lockedWhy, "shop-tile-lock"));
            else
            {
                var buy = Ui.Btn("BUY " + Format.Compact(u.CostAt(lvl)) + "g", () => Buy(u));
                var ribbon = Banner.Ribbon(buy, "small", "shop-tile-buy-wrap");
                buyButtons.Add(new BuyButton { Button = buy, Wrap = ribbon, Upgrade = u });
                root.Add(ribbon);
            }
            var isNew = Banner.Tag("NEW", "small", "shop-tile-new"); // shown by USS while the tile is .new
            isNew.pickingMode = PickingMode.Ignore;
            root.Add(isNew);
            tiles.Add(new Tile { Root = root, Upgrade = u });
            return root;
        }

        void Buy(UpgradeDef u)
        {
            string why;
            if (!game.Buy(u.Id, out why)) { toasts.Show(why, "toast-danger"); return; }
            news.Recount();
            var msg = u.Kind == UpgradeKind.Worker ? u.Name.Replace("Hire a", "Hired a") + "!"
                : u.Name + " bought";
            if (u.Kind == UpgradeKind.Foreman) msg = u.Name + " hired! Pick a node under the " + game.Content.Skill(u.SkillId).Name + " scene";
            else msg += "  " + game.Content.Skill(u.SkillId).Name + " ×" + game.Boosts(u.SkillId).SpeedMultiplier.ToString("0.##");
            toasts.Show(msg, "toast-level", null, Art.Upgrade(u));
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
            parts.Add("Encyclopedia " + b.EfficiencyLevels + " (+" + Format.Percent(b.EfficiencyBonus) + ")");
            if (b.KeepChance > 0) parts.Add(Format.Percent(b.KeepChance) + " keep");
            if (b.ExtraChance > 0) parts.Add(Format.Percent(b.ExtraChance) + " extra");
            return string.Join("  ·  ", parts.ToArray());
        }
    }
}
