using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The shop (the only place items are sold): a "◆ SHOP ◆" plank header (Banner.Head; icon at its left), a big tab bar under it, a Supplies tab (first: every skill's shop consumables, one section per skill, folded until opened), a Skills tab (per skill, icon-only skill chips with the picked one named; in landscape three side-by-side columns, Upgrades, Crew and Gear, of full boxes, one per upgrade line, tools and workers as one tier box each that checks tiers off (ShopPanel.Boxes.cs), in portrait foldable groups, open until folded: Skill upgrades (tools, encyclopedia, yield: thrift + surplus), Crew (workers, foreman; overtime is booked from the skill panel, OvertimeWindow) and Gear (outfit, gloves, shop gear such as the combat training sets); a collapsible section for each, each tile a card with its own materials and Buy button), a Cosmetics tab (ShopPanel.Cosmetics.cs) and a Sell
    /// tab (ShopPanel.Sell.cs: sort chips and a grid of item tiles; the picked tile's sell card at the right, or under the grid in
    /// portrait, with an amount field, slider, quick picks and one Sell button; a footer with the bank's worth and "Sell all unlocked", which asks
    /// first unless turned off in Settings). Upgrade tiles rebuild only when owned upgrades or the skill's level change (coins only update the Buy
    /// buttons in place); sell tiles update when the bank changes. What can be bought now is "new": an "N NEW" tag on the Upgrades tab, a red ◆ on
    /// its skill chip, a NEW tag on the tile. Sell tiles not looked at yet are new too ("N NEW" on the Sell tab, NEW on the tile) until pointed at
    /// or the tab is left. A search box at the header's right filters every tab (ShopPanel.Search.cs).
    /// With living light backdrops on, the page stands in a general store (<see cref="RoomBackdrop"/>).
    /// </summary>
    public sealed partial class ShopPanel : Panel
    {
        readonly Game game;
        readonly Toasts toasts;
        readonly Button suppliesTab, upgradesTab, cosmeticsTab, sellTab;
        readonly List<KeyValuePair<ShopView, Button>> tabButtons = new List<KeyValuePair<ShopView, Button>>();
        readonly VisualElement suppliesView, upgradesView, cosmeticsView, sellView;
        /// <summary>The Supplies tab's sections, one per skill (built once: the list never changes).</summary>
        readonly VisualElement supplyBody;
        readonly Carousel supplyScroll, cosmeticScroll;
        readonly VisualElement skillChips;
        /// <summary>Portrait: the skill chips go in this sideways strip (one row) instead of wrapping.</summary>
        readonly Carousel skillScroll;
        bool portrait;
        /// <summary>The general store behind the page (living light).</summary>
        readonly RoomBackdrop room;
        readonly VisualElement upgradeBody;
        /// <summary>"New" = can be bought now (the same count as the sidebar's "N new"): on the Upgrades tab, each skill chip and each tile.</summary>
        readonly Label upgradesNew, sellNew;
        /// <summary>A small red ◆ on each skill chip while that skill has something new.</summary>
        readonly Dictionary<string, VisualElement> chipNew = new Dictionary<string, VisualElement>();
        readonly ShopNews news;
        /// <summary>Recounts the NEW pips and re-marks the tiles a few times a second; reset to do it next frame.</summary>
        Throttle newCheck;
        float confirmUntil = -1;
        readonly List<string> shopSkills = new List<string>();
        string skillId;
        long upgradeStamp, coinsStamp;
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
        /// Open/closed is kept per skill and section (Settings.IsOpen); open until toggled, but closed on the Supplies tab.</summary>
        sealed class Section
        {
            public VisualElement Root, Head, Body;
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

        public ShopPanel(Game game, Toasts toasts, ShopNews news) : base("panel", "shop-panel")
        {
            this.game = game;
            this.toasts = toasts;
            this.news = news;
            onBank = (id, delta) => sellDirty = true;
            game.State.Bank.Changed += onBank;
            foreach (var s in game.Content.SkillList)
                if (game.Content.UpgradesForSkill(s.Id).Count > 0 || HasShopGear(game.Content, s.Id)) shopSkills.Add(s.Id);

            // Banner head (Banner.Head): the shop's icon, then "◆ SHOP ◆" on a plank.
            VisualElement headRight, headCol;
            Root.Add(Banner.Head(Art.Sprite(Art.Skill("shop"), 0, "Shop"), "Shop", out headRight, out headCol));
            BuildSearch(headRight, headCol);
            var tabs = Ui.Div("shop-tabs");
            suppliesTab = BigTab(SupplyIcon(), "Supplies", () => SetTab(ShopView.Supplies));
            upgradesTab = BigTab(Art.Skill("shop"), "Skills", () => SetTab(ShopView.Upgrades));
            upgradesNew = TabTag(upgradesTab);
            cosmeticsTab = BigTab(Art.Skill("appearance"), "Cosmetics", () => SetTab(ShopView.Cosmetics));
            sellTab = BigTab(Art.Item(ItemIds.Coins), "Sell items", () => SetTab(ShopView.Sell));
            sellNew = TabTag(sellTab);
            AddTab(tabs, ShopView.Supplies, suppliesTab);
            AddTab(tabs, ShopView.Upgrades, upgradesTab);
            AddTab(tabs, ShopView.Cosmetics, cosmeticsTab);
            AddTab(tabs, ShopView.Sell, sellTab);
            Ui.MarkEnds(tabs);
            // Tabs, chips and sections share one full-width column.
            var left = Ui.Div("shop-body");
            left.Add(tabs);
            left.Add(searchNote);
            Root.Add(left);

            // ---- Supplies ----
            suppliesView = Ui.Div("shop-view");
            supplyScroll = new Carousel("panel-scroll", "shop-main");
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

            // ---- Cosmetics ----
            cosmeticsView = Ui.Div("shop-view");
            cosmeticScroll = new Carousel("panel-scroll", "shop-main");
            var cosmeticBody = Ui.Div("upgrade-body");
            cosmeticScroll.Add(cosmeticBody);
            cosmeticsView.Add(cosmeticScroll);
            left.Add(cosmeticsView);
            BuildCosmetics(cosmeticBody);

            // ---- Sell ----
            sellView = Ui.Div("shop-view", "sell-view");
            BuildSell(sellView);
            left.Add(sellView);

            SetTab(ShopView.Supplies);
            room = new RoomBackdrop(Root, "shop", 48f, 44f);
        }

        void AddTab(VisualElement tabs, ShopView v, Button b)
        {
            tabs.Add(b);
            tabButtons.Add(new KeyValuePair<ShopView, Button>(v, b));
        }

        public override void OnShow()
        {
            ClearSearch();
            // Open on the skill being trained: its supplies scrolled to the top, its upgrades picked.
            var sa = game.CurrentAction as SkillAction;
            supplyJump = sa != null ? sa.Skill.Id : null;
            if (sa != null && shopSkills.Contains(sa.Skill.Id)) SelectSkill(sa.Skill.Id);
            else if (skillId == null && shopSkills.Count > 0) SelectSkill(shopSkills[0]);
            sellDirty = true;
            confirmUntil = -1;
            upgradeStamp = 0;
        }

        /// <summary>Show the Supplies tab scrolled to a skill's section, opened (the pens' Buy in shop).</summary>
        public void OpenSupplies(string skillId)
        {
            SetTab(ShopView.Supplies);
            Section sec;
            if (supplySections.TryGetValue(skillId, out sec)) sec.Root.AddToClassList("open"); // at once, not saved: the player didn't unfold it
            supplyJump = skillId;
        }

        /// <summary>Show the Cosmetics tab scrolled to a cosmetic's section (Appearance's Buy in shop).</summary>
        public void OpenCosmetics(CosmeticDef c)
        {
            SetTab(ShopView.Cosmetics);
            cosmeticJump = c;
        }

        /// <summary>A large tab, a wide square box: icon, a bold label and a dim second line (returned so it can change;
        /// null = no line), then a NEW tag at the right (<see cref="TabTag"/>). The selected one is a banner card.</summary>
        static Button BigTab(Texture2D icon, string label, Action onClick)
        {
            var b = Ui.Btn("", onClick, "tab", "shop-tab");
            Banner.Card(b); // the inner line shows only while selected (USS)
            b.Add(Art.Sprite(icon, 0, label, "shop-tab-icon"));
            var col = Ui.Div("shop-tab-col");
            col.Add(Ui.Text(label, "shop-tab-label"));
            b.Add(col);
            foreach (var side in new[] { "left", "right" }) // the chains it hangs from in the store (rooms.uss)
            {
                var chain = Ui.Div("shop-tab-chain", side);
                chain.pickingMode = PickingMode.Ignore;
                b.Add(chain);
            }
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
            RefreshSearchNote();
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

        enum ShopView { Supplies, Upgrades, Cosmetics, Sell }
        ShopView view;

        void SetTab(ShopView v)
        {
            bool sell = v == ShopView.Sell;
            if (selling && !sell) MarkListedSeen();
            selling = sell;
            view = v;
            foreach (var t in tabButtons) t.Value.EnableInClassList("selected", t.Key == v);
            Ui.Show(suppliesView, v == ShopView.Supplies);
            Ui.Show(upgradesView, v == ShopView.Upgrades);
            Ui.Show(cosmeticsView, v == ShopView.Cosmetics);
            Ui.Show(sellView, sell);
            newCheck.Reset(); // the search note is about the tab on show
            coinCheck.Reset(); // the tab's prices and buttons this frame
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
            PlaceSearch();
            upgradeStamp = 0; // landscape lays the groups out as columns, portrait as folds: rebuild
        }

        public override void Refresh()
        {
            if (confirmUntil > 0 && Time.unscaledTime > confirmUntil) { confirmUntil = -1; sellDirty = true; }
            room.Tick(portrait);
            PollSearch();
            if (selling) { RefreshSell(); PollSell(); }
            else if (view == ShopView.Supplies) { if (coinCheck.Due(0.2f)) RefreshSupplies(); ApplySupplyJump(); }
            else if (view == ShopView.Cosmetics) { if (coinCheck.Due(0.2f)) RefreshCosmetics(); ApplyCosmeticJump(); }
            else RefreshUpgrades();
            RefreshNew();
            // The tutorial's sale: GameScreen's guide glows the Sell tab until you're on it.
            sellTab.EnableInClassList("tutorial-guide", !selling && Tutorial.GuidesSale(game.Content, game.State));
            // The tutorial's hen: the Supplies tab, then its section's header while folded, then its Buy button.
            string buy = Tutorial.GuidedBuy(game.Content, game.State);
            TutorialGuide.Mark(suppliesTab, buy != null && view != ShopView.Supplies, "OPEN SUPPLIES");
            string guided = null; // the skill whose section holds it
            foreach (var sup in supplies)
            {
                bool on = sup.Item.Id == buy && view == ShopView.Supplies;
                TutorialGuide.Mark(sup.Card.Buy, on, on ? "BUY A " + sup.Item.Name.ToUpperInvariant() : null);
                if (on) guided = sup.Item.ShopSkill;
            }
            foreach (var kv in supplySections)
            {
                bool on = kv.Key == guided && query.Length == 0 && !kv.Value.Root.ClassListContains("open");
                TutorialGuide.Mark(kv.Value.Head, on, on ? "OPEN " + game.Content.Skill(kv.Key).Name.ToUpperInvariant() : null);
            }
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
            var sig = new Stamp().Add(skillId).Add(query).Add(st.Level(skillId)).Add(game.Rank(skillId)); // a new rank can open hiring (Ranks.cs)
            foreach (var u in game.Content.UpgradesForSkill(skillId)) sig = sig.Add(st.UpgradeLevel(u.Id));
            sig = sig.Add(st.OvertimeLeft(skillId) > 0).Add(st.TempWorkerLeft(skillId) > 0); // the Know-how speed line changes when overtime starts or ends
            sig = HeldToolSig(sig); // a spyglass bought, sold or put on
            bool rebuilt = sig.Changed(ref upgradeStamp);
            if (rebuilt) BuildUpgrades();
            // Coins tick up almost every frame: the labels and Buy states below refresh 5x a second, not 60.
            bool due = coinCheck.Due(0.2f);
            if (!rebuilt && !due) return;
            RefreshHeldTool();
            RefreshOutfit();
            RefreshGloves();
            RefreshSupplyOffers(gearSupplies, ref gearStamp);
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
                b.Wrap.EnableInClassList("off", !can); // brown rolls while it can't be bought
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
                Strip("Signal flags", "Points of interest need fewer surveys", UpgradeKind.Explore);
                Strip("Yield", "Chance to keep materials or make extra", UpgradeKind.Thrift, UpgradeKind.Surplus);
                Group("Crew", "People who work " + skill.Name + " for you");
                Strip("Workers", "Each works as fast as you", UpgradeKind.Worker);
                Strip(skill.ForemanTitle, "Gathers while you're elsewhere", UpgradeKind.Foreman);
                Strip("Crew drills", "Each hired worker makes more", UpgradeKind.Drill);
            }
            if (!columns)
            {
                Group("Gear", "Clothing worn for " + skill.Name);
                BuildHeldTool();
                BuildOutfit();
                BuildGloves();
                BuildShopGear();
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
        /// built after it until the next group. Click the head to fold it; open until first folded, saved per group.</summary>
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
            FoldMotion.Bind(g, head, groupBody, "fold.shopgroup/" + title, true);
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
            col.Add(Shelf());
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
            if (!list.Exists(u => HitFor(skillId, u.Name))) return null; // none, or none the search matches
            bool allRepeatable = true, endless = false;
            int owned = 0, levels = 0, maxLevels = 0;
            foreach (var u in list)
            {
                if (game.State.UpgradeLevel(u.Id) >= u.MaxLevel) owned++;
                if (u.MaxLevel <= 1) allRepeatable = false;
                levels += game.State.UpgradeLevel(u.Id);
                if (u.Endless) endless = true;
                else maxLevels += u.MaxLevel;
            }
            var sec = MakeSection(kinds.Length == 1 ? kinds[0].ToString() : title, Art.Upgrade(list[0]), title, hint, true);
            // Repeatable upgrades (know-how; thrift + surplus) count levels; one-off tiers (tools, workers) count owned.
            // An endless line has no top: just the level.
            Ui.SetText(sec.Progress, allRepeatable
                ? (endless ? "Lv " + levels : "Lv " + levels + " / " + maxLevels)
                : owned + " / " + list.Count);
            var track = Ui.Div("shop-strip-tiles");
            for (int i = 0; i < list.Count; i++)
            {
                if (!HitFor(skillId, list[i].Name)) continue;
                track.Add(MakeTile(list[i]));
                sec.Tiles.Add(tiles[tiles.Count - 1]);
            }
            Ui.MarkEnds(track); // landscape rows: no rule above the first
            sec.Body.Add(track);
            sections.Add(sec);
            return sec;
        }

        /// <summary>The wooden shelf a box stands on in the store (living light only, rooms.uss).</summary>
        static VisualElement Shelf()
        {
            var s = Ui.Div("shop-shelf");
            s.pickingMode = PickingMode.Ignore;
            return s;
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
            sec.Head = head;
            sec.Root.Add(head);
            sec.Body = Ui.Div("shop-section-body");
            sec.Root.Add(sec.Body);
            if (columns) sec.Root.AddToClassList("open");
            else
            {
                sec.Root.Add(Shelf());
                FoldMotion.Bind(sec.Root, head, sec.Body, "fold.shop/" + foldSkill + "/" + key, defaultOpen);
            }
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
            if (u.MaxLevel > 1 && !columns) text.Add(Ui.Text(u.Endless ? "Level " + lvl + "  ·  no cap" : "Level " + lvl + " / " + u.MaxLevel, "shop-tile-level"));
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

        static string BoostBreakdown(SkillBoosts b)
        {
            var parts = new List<string>();
            parts.Add(b.Temp ? "You + a temp worker" : b.Workers == 1 ? "1 worker (you)" : b.Workers + " workers" + (b.Overtime ? " on overtime (×" + b.WorkerPower.ToString("0.##") + ")" : b.DrillBonus > 0 ? " drilled (×" + b.WorkerPower.ToString("0.##") + ")" : ""));
            parts.Add(b.HeldTool != null ? b.HeldTool.Name + " (+" + Format.Percent(b.ToolBonus) + ")"
                : b.Tools == 0 ? "Starter tool" : b.Tools + (b.Tools == 1 ? " tool" : " tools") + " (+" + Format.Percent(b.ToolBonus) + ")");
            parts.Add("Encyclopedia " + b.EfficiencyLevels + " (+" + Format.Percent(b.EfficiencyBonus) + ")");
            if (b.KeepChance > 0) parts.Add(Format.Percent(b.KeepChance) + " keep");
            if (b.ExtraChance > 0) parts.Add(Format.Percent(b.ExtraChance) + " extra");
            return string.Join("  ·  ", parts.ToArray());
        }
    }
}
