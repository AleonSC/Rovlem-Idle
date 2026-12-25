using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The shop (the only place items are sold): what is for sale stands on the shelves of one wooden cabinet, each thing with
    /// a price tag pinned to the board under it; the picked one lies on the counter, and the card in front of the counter
    /// says what it does and buys or sells it (mockups/shop-rework).
    /// Four tabs over the cabinet: Supplies (ShopPanel.Supplies.cs), Skills (each skill's next rank, tools, crew and gear, ShopPanel.Skills.cs, on pages of
    /// its own, ShopPanel.Pages.cs), Cosmetics (ShopPanel.Cosmetics.cs) and Sell items (ShopPanel.Sell.cs). Each has a strip
    /// under the cabinet's crown (which goods to show: chips, the Skills tab's pages) and a line on its base. The cabinet, the card and where they stand are
    /// ShopPanel.Cabinet.cs; the search box at the header's right filters every tab (ShopPanel.Search.cs).
    /// What can be bought now is "new": an "N NEW" tag on the Skills tab, whose first page is all of it, and a number on its skill's
    /// drawer. Items not looked at yet are new on the Sell tab, until pointed at or the tab is left.
    /// With living light backdrops on, the page stands in the general store (<see cref="RoomBackdrop"/>); without, it is the
    /// cabinet and the card on the plain page. The shopkeeper is only in landscape.
    /// </summary>
    public sealed partial class ShopPanel : Panel
    {
        enum ShopView { Supplies, Upgrades, Cosmetics, Sell }

        readonly Game game;
        readonly Toasts toasts;
        readonly ShopNews news;
        readonly Button suppliesTab, sellTab;
        readonly List<KeyValuePair<ShopView, Button>> tabButtons = new List<KeyValuePair<ShopView, Button>>();
        /// <summary>"New" = can be bought now (the same count as the sidebar's "N new").</summary>
        readonly Label upgradesNew, sellNew;
        /// <summary>Each tab's strip and its line on the cabinet's base, by <see cref="ShopView"/>.</summary>
        readonly VisualElement[] strips = new VisualElement[4], bases = new VisualElement[4];
        readonly Carousel[] stripScrolls = new Carousel[4]; // null: a strip without chips
        /// <summary>The general store behind the page (living light).</summary>
        readonly RoomBackdrop room;
        readonly Action<string, long> onBank;
        ShopView view;
        bool portrait;
        /// <summary>What the shelves were last stocked from, and the bars and coins the card's counts show.</summary>
        long stockStamp, coinsStamp;
        /// <summary>Prices and buttons a few times a second: coins tick up almost every frame.</summary>
        Throttle coinCheck;
        /// <summary>Recounts the NEW tags a few times a second; reset to do it next frame.</summary>
        Throttle newCheck;

        public ShopPanel(Game game, Toasts toasts, ShopNews news) : base("panel", "shop-panel")
        {
            this.game = game;
            this.toasts = toasts;
            this.news = news;
            onBank = (id, delta) => sellDirty = true;
            game.State.Bank.Changed += onBank;

            // Banner head (Banner.Head): the shop's icon, then "◆ SHOP ◆" on a plank.
            VisualElement headRight, headCol;
            Root.Add(Banner.Head(Art.Sprite(Art.Skill("shop"), 0, "Shop"), "Shop", out headRight, out headCol));
            BuildSearch(headRight, headCol);

            var tabs = Ui.Div("shop-tabs");
            suppliesTab = AddTab(tabs, ShopView.Supplies, SupplyIcon());
            upgradesNew = TabTag(AddTab(tabs, ShopView.Upgrades, Art.Skill("shop")));
            AddTab(tabs, ShopView.Cosmetics, Art.Skill("appearance"));
            sellTab = AddTab(tabs, ShopView.Sell, Art.Item(ItemIds.Coins));
            sellNew = TabTag(sellTab);
            Ui.MarkEnds(tabs);

            BuildCabinet(tabs);
            BuildSupplies();
            BuildSkills();
            BuildCosmetics();
            BuildSell();
            for (int i = 0; i < strips.Length; i++)
            {
                cabinetInside.Insert(cabinetInside.IndexOf(searchNote), strips[i]);
                cabinetBase.Add(bases[i]);
            }
            SetTab(ShopView.Supplies);
            room = RoomBackdrop.Store(Root);
        }

        /// <summary>A big tab, a wide square box on two chains: icon, a bold label, room for a NEW tag at the right
        /// (<see cref="TabTag"/>). The selected one is a banner card.</summary>
        Button AddTab(VisualElement tabs, ShopView v, Texture2D icon)
        {
            string label = TabName(v);
            var b = Ui.Btn("", () => SetTab(v), "tab", "shop-tab");
            Banner.Card(b); // the inner line shows only while selected (USS)
            b.Add(Art.Sprite(icon, 0, label, "shop-tab-icon"));
            b.Add(Ui.Text(label, "shop-tab-label"));
            foreach (var side in new[] { "left", "right" }) b.Add(Deco("shop-tab-chain", side)); // it hangs from the store's awning
            tabs.Add(b);
            tabButtons.Add(new KeyValuePair<ShopView, Button>(v, b));
            return b;
        }

        static string TabName(ShopView v)
        {
            return v == ShopView.Upgrades ? "Skills" : v == ShopView.Sell ? "Sell items" : v.ToString();
        }

        /// <summary>"3 NEW" gold tag at a big tab's right end: hidden while 0 (<see cref="Ui.SetPip"/>).</summary>
        static Label TabTag(Button tab)
        {
            var l = Ui.Pip(tab, "shop-tab-new");
            l.AddToClassList("gold-tag");
            l.AddToClassList("small");
            return l;
        }

        /// <summary>An element that is only a picture: clicks and hovers go through it.</summary>
        static VisualElement Deco(params string[] classes)
        {
            var e = Ui.Div(classes);
            e.pickingMode = PickingMode.Ignore;
            return e;
        }

        /// <summary>A chip in a tab's strip: icon (or none) and its name.</summary>
        static VisualElement Chip(Texture2D icon, string name, object value, Action onClick)
        {
            var chip = Ui.Div("shop-chip");
            chip.userData = value;
            if (icon != null) chip.Add(Art.Sprite(icon, 0, name, "shop-chip-icon"));
            chip.Add(Ui.Text(name, "shop-chip-label"));
            Ui.OnClick(chip, e => onClick());
            return chip;
        }

        /// <summary>A tab's strip: its chips in one sideways row, so they never wrap and push the shelves down.</summary>
        void Strip(ShopView v, VisualElement chips)
        {
            chips.AddToClassList("shop-chips");
            var scroll = new Carousel("shop-strip-scroll");
            scroll.SetHorizontal(true);
            scroll.Add(chips);
            var strip = Ui.Div("shop-strip");
            strip.Add(scroll);
            strips[(int)v] = strip;
            stripScrolls[(int)v] = scroll;
        }

        // ---------------- Opening it ----------------

        public override void OnShow()
        {
            ClearSearch();
            searchOpen = false;
            PlaceSearch();
            picks.Clear(); // each visit starts on the first thing you can buy
            supplyFilter = null;
            confirmUntil = -1;
            // What the skill being trained can use comes first: its new upgrades, and its own supplies picked.
            var sa = game.CurrentAction as SkillAction;
            string training = sa != null ? sa.Skill.Id : null;
            if (training != null) foreach (var it in supplyItems) if (it.ShopSkill == training) { picks[SuppliesKey] = it.Id; break; }
            trained = training != null && shopSkills.Contains(training) ? training : null;
            skillId = trained ?? skillId ?? shopSkills[0];
            OpenPage(news.Total > 0 ? SkillPage.Ready : SkillPage.All);
            Restock(true);
        }

        /// <summary>Show the Supplies tab with a skill's supplies on the shelves (the pens' Buy in shop).</summary>
        public void OpenSupplies(string skill)
        {
            SetTab(ShopView.Supplies);
            FilterSupplies(skill);
        }

        /// <summary>Show a skill's drawer with its next rank picked (a rank-locked card, the ranks popup).</summary>
        public void OpenRank(string skill)
        {
            SetTab(ShopView.Upgrades);
            if (!shopSkills.Contains(skill)) return;
            OpenPage(SkillPage.One, skill);
            picks[PickKey()] = askedFor = skill + "." + RankKey;
            var next = Ranks.Next(game.Content, game.State, skill);
            lockedOpen = next != null && game.State.Level(skill) < next.Level; // upright the locked lines are folded away
        }

        /// <summary>The thing whose card opens as soon as it is stocked (upright, where a card is a popup).</summary>
        string askedFor;

        /// <summary>Show the Cosmetics tab with a cosmetic picked (Appearance's Buy in shop).</summary>
        public void OpenCosmetics(CosmeticDef c)
        {
            SetTab(ShopView.Cosmetics);
            picks["cosmetics." + c.Slot] = c.Id;
            SelectSlot(c.Slot);
        }

        void SetTab(ShopView v)
        {
            if (view == ShopView.Sell && v != ShopView.Sell) MarkListedSeen();
            view = v;
            foreach (var t in tabButtons) t.Value.EnableInClassList("selected", t.Key == v);
            for (int i = 0; i < strips.Length; i++)
            {
                Ui.Show(strips[i], i == (int)v);
                Ui.Show(bases[i], i == (int)v);
            }
            bool sell = v == ShopView.Sell;
            Ui.Show(sellShelves, sell);
            Ui.Show(pickBody, !sell);
            Ui.Show(sellBody, sell);
            cabinet.EnableInClassList("selling", sell);
            pickCard.EnableInClassList("selling", sell);
            // The tutorial's hen: its card is up as soon as the tab opens.
            string buy = v == ShopView.Supplies ? Tutorial.GuidedBuy(game.Content, game.State) : null;
            if (buy != null) { picks[SuppliesKey] = buy; FilterSupplies(null); }
            confirmUntil = -1;
            LayPage();
            if (sell) ShowSellPick();
            Restock(true);
        }

        /// <summary>Stock the shelves again next frame; <paramref name="toPick"/>: and scroll to what is picked, its chip too.</summary>
        void Restock(bool toPick = false)
        {
            stockStamp = 0;
            sellDirty = true;
            coinCheck.Reset();
            if (!toPick) return;
            shelfScroll.ScrollToStart();
            scrollToPick = true;
        }

        public override void SetPortrait(bool p)
        {
            if (p == portrait) return;
            portrait = p;
            PlaceSearch();
            LayPage();
            Restock(true);
        }

        public override void OnHide()
        {
            CloseDetail();
            if (view == ShopView.Sell) MarkListedSeen();
        }

        public override void Unbind() { game.State.Bank.Changed -= onBank; }

        // ---------------- Every frame ----------------

        public override void Refresh()
        {
            if (confirmUntil > 0 && Time.unscaledTime > confirmUntil) { confirmUntil = -1; sellDirty = true; }
            room.Tick(portrait);
            PlaceByCounter();
            PollSearch();
            if (view == ShopView.Sell) { RefreshSell(); PollSell(); }
            else RefreshShelves();
            ScrollToPick();
            RefreshNew();
            RefreshGuide();
        }

        /// <summary>The NEW counts (<see cref="ShopNews"/>, and items not seen on the Sell tab) and the shelves' marks. A few times a
        /// second, not every frame.</summary>
        void RefreshNew()
        {
            if (!newCheck.Due(0.25f)) return;
            RefreshDrawers();
            Ui.SetPip(upgradesNew, news.Total, " NEW");
            Ui.SetPip(sellNew, game.NewToSellCount(), " NEW");
            RefreshSearchNote();
            if (view != ShopView.Sell) MarkGoods();
        }

        /// <summary>What the tutorial points at here: the Sell tab for its sale; for its hen the Supplies tab, the hen on the
        /// shelf (if another thing was picked), then the card's Buy.</summary>
        void RefreshGuide()
        {
            sellTab.EnableInClassList("tutorial-guide", view != ShopView.Sell && Tutorial.GuidesSale(game.Content, game.State));
            string buy = Tutorial.GuidedBuy(game.Content, game.State);
            bool here = buy != null && view == ShopView.Supplies;
            TutorialGuide.Mark(suppliesTab, buy != null && !here, "OPEN SUPPLIES");
            if (view != ShopView.Supplies) return;
            string name = buy != null ? game.Content.ItemName(buy).ToUpperInvariant() : "";
            bool onShelf = false;
            foreach (var g in goods)
            {
                bool it = here && g.Key == buy;
                if (it) onShelf = true;
                TutorialGuide.Mark(g.Root, it && g != picked, "PICK THE " + name);
            }
            TutorialGuide.Mark(supplyAll, here && !onShelf, "SHOW ALL");
            if (lots != null) TutorialGuide.Mark(lots.Buy, here && picked.Key == buy, "BUY A " + name);
        }
    }
}
