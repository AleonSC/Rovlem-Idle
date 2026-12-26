using System.Collections.Generic;
using UnityEngine.UIElements;
using Lemrov.Util;
using UnityEngine;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// In-game shell: top bar (current action, click-to-speed-up, save/profiles), sidebar
    /// (bank, combat, skills by kind) and the content area showing one panel. Owns toasts and
    /// the "welcome back" modal.
    ///
    /// Portrait (phones) keeps one row on top: the action, totems (icons only) and a ☰ button whose menu holds
    /// the wiki search, the Gear icons and the profile buttons (the same elements, moved by
    /// <see cref="SetPortrait"/>). The sidebar becomes five bottom tabs: Skills and More open a sheet of tiles, Combat,
    /// Bank and Shop go straight to their panel.
    /// </summary>
    public sealed partial class GameScreen : Panel
    {
        Game game;

        // Top bar
        VisualElement actionBox;
        VisualElement actionIcon;
        Label actionText;
        Label actionHint;
        Bar actionBar;
        Button stopButton;
        Label profileName;
        Label totalLevel;
        Bar totalBar;
        VisualElement coinBox;
        Label coinText;
        long shownCoins = -1;
        int shownFormat = -1;
        int seenCatchUps = -1;
        /// <summary>His popup opened by itself for this wait (once; after that, Combat's "Face the Reaper").</summary>
        bool reaperOpened;
        /// <summary>A level went up (or a profile opened): look for new mastery outfits once nothing is in the way.</summary>
        bool masteryDue;
        string shownSaveError;
        long totalStamp, totemStamp;
        int lastClaim = -1;
        // Pocketed XP totems (Crafting): one chip per pocket, hidden while it's empty.
        readonly VisualElement[] totemChips = new VisualElement[Totems.PocketSlots.Length];
        readonly Label[] totemTexts = new Label[Totems.PocketSlots.Length];
        readonly VisualElement[] totemIcons = new VisualElement[Totems.PocketSlots.Length];

        // Sidebar + content
        VisualElement sidebar;
        Carousel carousel;
        readonly Dictionary<string, NavItem> navByKey = new Dictionary<string, NavItem>();
        VisualElement content;
        BackgroundScene background;
        readonly List<NavItem> navItems = new List<NavItem>();
        readonly Dictionary<string, Panel> panels = new Dictionary<string, Panel>();
        Panel shown;

        Toasts toasts;
        /// <summary>Quest notices (Hale's hand-ins, quest steps): portrait drops them from under the top bar (<see cref="QuestToasts"/>).</summary>
        Toasts topToasts;
        Toasts QuestToasts { get { return portrait ? topToasts : toasts; } }
        GainFeed gainFeed;
        GainTray gainTray;
        OfflineModal modal;
        VisualElement windowHost;
        PotionWindow potionWindow;
        GearWindow gearWindow;
        DevPanel dev;

        // Portrait: the ☰ menu, the bottom tabs and their sheets.
        VisualElement topbar, searchBox, topIconsLeft, topIconsRight, menuIcons, menuCollection, menuButton, rightSpacer, profileBox;
        /// <summary>The magnifier's top-bar icon (phones in landscape) and More tile (portrait, phone or desktop).</summary>
        VisualElement magnifierButton, magnifierTile;
        /// <summary>The Feedback icon right of Settings (☰ menu in portrait): builds with a webhook, while Settings shows it.</summary>
        VisualElement feedbackButton;
        VisualElement sidebarHead, sidebarExpand, queueButton;
        Label queueStatus;
        VisualElement queueFill;
        float queueFillPct = -1;
        readonly Dictionary<string, VisualElement> panelIcons = new Dictionary<string, VisualElement>();
        Label moreBadge;
        MenuWindow menuWindow;
        NavSheet skillsSheet, moreSheet;
        readonly Dictionary<string, VisualElement> tabs = new Dictionary<string, VisualElement>();
        VisualElement skillsTabIcon;
        Label shopBadge;
        bool portrait;
        const string SkillsTab = "@skills", MoreTab = "@more";

        const string BankKey = "#bank";
        const string CombatKey = "#combat";
        const string ShopKey = "#shop";
        const string PetsKey = "#pets";
        const string HallKey = "#hall";
        const string TradingKey = "#trading";
        const string CompletionKey = "#completion";
        const string StatsKey = "#statistics";
        const string WikiKey = "#wiki";
        const string QueueKey = "#queue";
        const string AchievementsKey = "#achievements";
        const string SettingsKey = "#settings";
        const string AppearanceKey = "#appearance";
        const string HomeKey = "#home";
        const string DailyKey = "#daily";
        readonly GameRunner runner;
        AchievementFx achievementFx;
        LootFlight lootFlight;
        RareFindFx rareFindFx;
        GameAction shownAction;
        int shownCare = -1;
        TextField topSearch;
        string lastTopSearch = "";

        public GameScreen(GameRunner runner) : base("screen", "game-screen")
        {
            this.runner = runner;
            BuildTopBar();
            BuildBody();
            BuildOverlays(runner);
            BuildTutorial();
            RefreshBar();
        }

        /// <summary>The top bar: wordmark, icons, coins, the action box, totem chips, the portrait menu and the wiki search.</summary>
        void BuildTopBar()
        {
            // ---- Top bar ----
            var top = topbar = Ui.Div("topbar");
            top.Add(InnerRule("rule-bottom")); // the gold bottom edge's inner line
            var brand = Ui.Div("topbar-brand"); // the "LEMROV." wordmark at 2x
            brand.Add(Ui.Div("topbar-wordmark"));
            top.Add(brand);
            top.Add(Ui.Div("topbar-spacer"));

            // Gear and potion pickers left of the action box (which fills the rest); daily tasks
            // (badge = ready to claim), Appearance and Settings right of it. Appearance and Settings open panels,
            // the others windows. Food is picked in the Combat panel. Portrait (SetPortrait): Gear and Potions are More tiles; the rest go in the ☰ menu.
            topIconsLeft = Ui.Div("row", "top-icons", "top-icons-left");
            // Each waits until the tutorial reaches it (GameScreen.Tutorial.cs).
            reachExtras.Add(new KeyValuePair<string, VisualElement>(Tutorial.Gear, TopIcon(topIconsLeft, Art.Skill("gear"), "Gear", OpenGear)));
            reachExtras.Add(new KeyValuePair<string, VisualElement>(Tutorial.Potions, TopIcon(topIconsLeft, Art.Skill("herblore"), "Potion belt", () => OpenOnly(potionWindow))));
            top.Add(topIconsLeft);

            // Money counter, right of the potion belt (portrait: right of the wordmark); "+N" floats up when coins come
            // in. Clicking it opens the shop.
            coinBox = CoinBox(out coinText);
            HoverCard.Hint(coinBox, "Coins. Click to open the shop.");
            Ui.OnClick(coinBox, e =>
            {
                if (game == null) return;
                menuWindow.Close();
                moreSheet.Close();
                Select(ShopKey);
            });
            PenField.OpenShop = sid =>
            {
                menuWindow.Close();
                moreSheet.Close();
                Select(ShopKey);
                var shop = panels[ShopKey] as ShopPanel;
                if (shop != null) shop.OpenSupplies(sid);
            };
            SkillPanel.OpenRankShop = sid =>
            {
                if (!Reached(ShopKey)) { toasts.Show("The Shop opens later in First Day", "toast-danger"); return; } // the tutorial
                Select(ShopKey);
                Panel p;
                var shop = panels.TryGetValue(ShopKey, out p) ? p as ShopPanel : null;
                if (shop != null) shop.OpenRank(sid);
            };
            AppearancePanel.OpenShop = c =>
            {
                Select(ShopKey);
                Panel p; // missing if the shop couldn't open
                var shop = panels.TryGetValue(ShopKey, out p) ? p as ShopPanel : null;
                if (shop != null) shop.OpenCosmetics(c);
            };
            top.Add(coinBox);

            BuildActionBox(top);

            BuildTotemChips(top);

            topIconsRight = Ui.Div("row", "top-icons", "top-icons-right");
            PanelIcon(topIconsRight, AppearanceKey, "Appearance");
            PanelIcon(topIconsRight, SettingsKey, "Settings");
            if (Feedback.Available) feedbackButton = TopIcon(topIconsRight, Art.Skill("feedback"), "Feedback", OpenFeedback);
            // Phones in landscape (USS hides it in portrait, where the More sheet has it).
            if (Magnifier.InLandscape) magnifierButton = TopIcon(top, Art.Skill("magnifier"), "Magnifier", Magnifier.Toggle);
            if (magnifierButton != null) magnifierButton.AddToClassList("top-magnifier");
            top.Add(topIconsRight);
            rightSpacer = Ui.Div("topbar-spacer");
            top.Add(rightSpacer);
            menuIcons = Ui.Div("row", "menu-icons"); // portrait: the right-hand icons, in the ☰ menu
            // Portrait only: the collection panels, in the ☰ menu (landscape has them in the sidebar).
            menuCollection = Ui.Div("row", "top-icons", "menu-collection");
            PanelIcon(menuCollection, AchievementsKey, "Achievements");
            PanelIcon(menuCollection, PetsKey, "Pets");
            PanelIcon(menuCollection, CompletionKey, "Completion");

            // Portrait only (USS): Statistics, then the wiki search (a button that opens the wiki's own search box).
            PanelIcon(top, StatsKey, "Statistics");
            panelIcons[StatsKey].AddToClassList("stats-btn");
            var searchButton = Ui.Div("top-icon", "search-btn");
            searchButton.Add(Art.Sprite(Art.Skill("wiki"), 0, "Search the wiki", "top-icon-sprite"));
            Ui.OnClick(searchButton, e =>
            {
                if (game == null) return;
                menuWindow.Close();
                moreSheet.Close();
                Select(WikiKey);
                ((WikiPanel)panels[WikiKey]).FocusSearch("");
            });
            top.Add(searchButton);

            // Portrait only (USS): opens the dropdown that holds the icons and profile buttons below.
            menuButton = Ui.Div("top-icon", "menu-btn");
            for (int i = 0; i < 3; i++) menuButton.Add(Ui.Div("menu-btn-line"));
            Ui.OnClick(menuButton, e => OpenOnly(menuWindow));
            top.Add(menuButton);

            // Wiki search (landscape; portrait hides it for the search button): typing here opens the wiki with the same query.
            searchBox = Ui.Div("top-search");
            searchBox.Add(Art.Sprite(Art.Skill("wiki"), 0, "Wiki", "top-search-icon"));
            topSearch = new TextField { value = "" };
            topSearch.AddToClassList("top-search-field");
            HoverCard.Hint(searchBox, "Search the wiki");
            searchBox.Add(topSearch);
            top.Add(searchBox);

            Root.Add(top);
        }

        /// <summary>The action box: a banner card with the node or monster in a well, name and hint over a thin bar, a small square Stop.</summary>
        void BuildActionBox(VisualElement top)
        {
            actionBox = Banner.Card("action-box");
            Ui.OnClick(actionBox, e => ClickAction());
            var actionWell = Ui.Div("action-well");
            // The well is a shortcut to the skill (or combat) being done; the rest of the box stays the fast-work click.
            Ui.OnClick(actionWell, e => { e.StopPropagation(); GoToAction(); });
            actionIcon = Art.Slot(0, "action-icon");
            actionWell.Add(actionIcon);
            HoverCard.Attach(actionIcon, () =>
            {
                if (game == null) return new HoverRef();
                var sa = game.CurrentAction as SkillAction;
                if (sa != null) return new HoverRef(WikiKind.Node, sa.Node.Id);
                var ca = game.CurrentAction as CombatAction;
                return ca != null ? new HoverRef(WikiKind.Monster, ca.Monster.Id) : new HoverRef();
            });
            var actionCol = Ui.Div("action-col");
            var actionRow = Ui.Div("row");
            actionText = Ui.Text("Idle", "action-text");
            actionHint = Ui.Text("click to work faster", "action-hint");
            actionRow.Add(actionText);
            actionRow.Add(actionHint);
            actionBar = new Bar("bar-action");
            actionCol.Add(actionRow);
            actionCol.Add(actionBar);
            stopButton = Ui.Btn("Stop", () => { if (game != null) game.StopAction(); }, "btn-ghost", "btn-small", "action-stop");
            // Keep Stop's click off the box: idle, the box's click resumes the action Stop just ended.
            stopButton.RegisterCallback<ClickEvent>(e => e.StopPropagation());
            actionBox.Add(actionWell);
            actionBox.Add(actionCol);
            actionBox.Add(stopButton);
            top.Add(actionBox);
        }

        /// <summary>One chip per totem pocket (hidden until something is worn there); clicking one opens the gear window at that slot.</summary>
        void BuildTotemChips(VisualElement top)
        {
            for (int pocket = 0; pocket < Totems.PocketSlots.Length; pocket++)
            {
                var chip = Ui.Div("totem-chip");
                var icon = Art.Slot(Art.Px1, "totem-icon");
                chip.Add(icon);
                var text = Ui.Text("", "totem-text");
                chip.Add(text);
                var slot = Totems.PocketSlots[pocket];
                Ui.OnClick(chip, e => { if (gearWindow == null) return; OpenOnly(gearWindow); gearWindow.Pick(slot); });
                totemChips[pocket] = chip;
                totemTexts[pocket] = text;
                totemIcons[pocket] = icon;
                Ui.Show(chip, false);
                top.Add(chip);
            }
        }

        /// <summary>The body: the sidebar (profile, collapse, nav; GameScreen.Bar puts it on the side picked in Settings), the
        /// portrait tab bar and the content area.</summary>
        void BuildBody()
        {
            var body = Ui.Div("body");
            sidebar = Ui.Div("sidebar");
            sidebar.Add(InnerRule("rule-right")); // the gold right edge's inner line
            navLead = Ui.Div("nav-lead");
            sidebarHead = Ui.Div("sidebar-head");
            profileBox = BuildProfileBox();
            sidebarHead.Add(profileBox);
            collapseButton = Ui.Btn("", () => SetSidebarOpen(false), "btn-ghost", "sidebar-toggle", "sidebar-collapse");
            collapseIcon = Ui.Div("sidebar-toggle-icon"); // PlaceBar points both toggles' icons and places them
            collapseButton.Add(collapseIcon);
            HoverCard.Hint(collapseButton, "Hide the skill bar");
            navLead.Add(sidebarHead);
            // Shown only while collapsed (USS): atop the thin rail of nav icons.
            sidebarExpand = Ui.Btn("", () => SetSidebarOpen(true), "btn-ghost", "sidebar-toggle", "sidebar-expand");
            expandIcon = Ui.Div("sidebar-toggle-icon");
            sidebarExpand.Add(expandIcon);
            HoverCard.Hint(sidebarExpand, "Show the skill bar");
            navLead.Add(BuildQueueButton());
            sidebar.Add(navLead);
            navMain = Ui.Div("nav-main");
            navTabs = Ui.Div("nav-tabs"); // at the bottom only (USS): a tab per section
            navMain.Add(navTabs);
            carousel = new Carousel("nav-carousel");
            navMain.Add(carousel);
            sidebar.Add(navMain);
            navDock = Ui.Div("nav-dock"); // the Gains tray's place
            sidebar.Add(navDock);
            sidebar.EnableInClassList("collapsed", !Settings.IsOpen(SidebarKey, true));
            content = Ui.Div("content");
            background = new BackgroundScene(content);
            body.Add(sidebar);
            // Portrait only (USS). The body is column-reversed there, so this sits under the content.
            var tabbar = Ui.Div("tabbar");
            tabbar.Add(InnerRule("rule-top")); // the gold top edge's inner line (a selected tab covers it)
            skillsTabIcon = Tab(tabbar, SkillsTab, Art.Skill("bank"), "Skills", () => OpenOnly(skillsSheet));
            Tab(tabbar, CombatKey, Art.Skill("combat"), "Combat", () => Select(CombatKey));
            Tab(tabbar, BankKey, Art.Skill("bank"), "Bank", () => Select(BankKey));
            Tab(tabbar, ShopKey, Art.Skill("shop"), "Shop", () => Select(ShopKey));
            shopBadge = Ui.Text("", "top-icon-badge");
            shopBadge.pickingMode = PickingMode.Ignore;
            Ui.Show(shopBadge, false);
            tabs[ShopKey].Add(shopBadge);
            var more = Tab(tabbar, MoreTab, null, "More", () => OpenOnly(moreSheet));
            for (int i = 0; i < 3; i++) more.Add(Ui.Div("more-dot")); // three gold diamonds
            moreBadge = Ui.Text("", "top-icon-badge"); // daily tasks ready to claim (the Daily tile is in the More sheet)
            moreBadge.pickingMode = PickingMode.Ignore;
            Ui.Show(moreBadge, false);
            tabs[MoreTab].Add(moreBadge);
            body.Add(tabbar);
            body.Add(content);
            Root.Add(body);
        }

        /// <summary>Layers over the body: achievement and rare-find effects, toasts, gain feed and tray, the offline modal, windows, sheets and the dev panel.</summary>
        void BuildOverlays(GameRunner runner)
        {
            achievementFx = new AchievementFx(AchievementsNavItem);
            Root.Add(achievementFx.Root);
            toasts = new Toasts();
            UiRoot.ErrorShown += msg => toasts.Show(msg, "toast-danger", null, null, 20f);
            Root.Add(toasts.Root);
            topToasts = new Toasts("toasts-top");
            Root.Add(topToasts.Root);
            gainFeed = new GainFeed();
            Root.Add(gainFeed.Root);
            modal = new OfflineModal(runner);
            Root.Add(modal.Root);
            gainTray = new GainTray(navDock, Root, modal.Root); // floats over the toasts, under the modal and windows
            windowHost = Ui.Div("window-host");
            windowHost.pickingMode = PickingMode.Ignore;
            Root.Add(windowHost);
            // A rare find covers everything, windows too; its icon then flies home over it (LootFlight on top).
            rareFindFx = new RareFindFx();
            Root.Add(rareFindFx.Root);
            lootFlight = new LootFlight(LootNavItem);
            Root.Add(lootFlight.Root);
            menuWindow = new MenuWindow();
            skillsSheet = new NavSheet("Skills", "skills-sheet", true);
            moreSheet = new NavSheet("More", "more-sheet", true);
            windowHost.Add(menuWindow.Root);
            windowHost.Add(skillsSheet.Root);
            windowHost.Add(moreSheet.Root);
            dev = new DevPanel(toasts, () => carousel.DebugInfo);
            Root.Add(dev.Root);
        }

        static VisualElement CoinBox(out Label text)
        {
            var box = Ui.Div("coin-box");
            box.Add(Art.Sprite(Art.Item(ItemIds.Coins), Art.Px1, "Coins", "coin-icon"));
            text = Ui.Text("0", "coin-text");
            box.Add(text);
            return box;
        }

        const string SidebarKey = "sidebar";

        /// <summary>The thin --border-light line inside a gold chrome edge (top bar, sidebar, tab bar); click-through.</summary>
        static VisualElement InnerRule(string side)
        {
            var r = Ui.Div("chrome-rule", side);
            r.pickingMode = PickingMode.Ignore;
            return r;
        }

        void SetSidebarOpen(bool open)
        {
            Settings.SetOpen(SidebarKey, open);
            sidebar.EnableInClassList("collapsed", !open);
            UiSound.Fold(open);
            carousel.ScrollToStart();
            RefreshBarLook();
            UpdateNavHints();
        }

        /// <summary>Top of the sidebar: a banner card with the framed portrait, profile name and total level; clicking
        /// it folds open Save and Profiles. Portrait moves it into the ☰ menu, where the menu always shows.</summary>
        VisualElement BuildProfileBox()
        {
            var box = Ui.Div("profile-box");
            var head = Banner.Card("profile-head");
            // The player in the open profile's look (Art.Load dresses player art and repaints it when the look changes).
            var frame = Ui.Div("framed-portrait", "profile-portrait");
            var face = Art.Slot(0, "framed-portrait-sprite", "profile-portrait-sprite");
            Art.Set(face, Art.Load("Characters", "player"));
            frame.Add(face);
            head.Add(frame);
            var col = Ui.Div("who");
            profileName = Ui.Text("", "who-name");
            totalLevel = Ui.Text("", "dim", "who-level");
            col.Add(profileName);
            col.Add(totalLevel);
            totalBar = new Bar("bar-thin", "total-level-bar").Ease();
            col.Add(totalBar);
            head.Add(col);
            var caret = Ui.Div("profile-caret");
            Art.Set(caret, Art.Load("Ui", "chevron_down"));
            head.Add(caret);
            HoverCard.Hint(head, "Profile menu");
            Ui.OnClick(head, e =>
            {
                bool open = !box.ClassListContains("open");
                box.EnableInClassList("open", open);
                UiSound.Fold(open);
            });
            box.Add(head);

            var menu = Banner.DimCard("profile-menu");
            var row = Ui.Div("row", "profile-menu-btns");
            row.Add(Ui.Btn("Save", () => { if (runner.Save()) toasts.Show("Game saved", "toast-info"); }, "btn-small", "profile-menu-btn"));
            row.Add(Ui.Btn("Profiles", () =>
            {
                runner.UnloadProfile();
                // Still here: the save failed. The runner lets a second press leave without saving.
                if (runner.Game != null) toasts.Show("Not saved, so the profile stayed open. Press Profiles again to leave without saving.", "toast-danger", null, null, 10f);
            }, "btn-small", "profile-menu-btn"));
            Ui.MarkEnds(row);
            menu.Add(row);
            box.Add(menu);
            return box;
        }

        /// <summary>The Feedback icon: closes the menus (so the screenshot shows the page), then opens the popup.</summary>
        void OpenFeedback()
        {
            if (game == null) return;
            menuWindow.Close();
            moreSheet.Close();
            skillsSheet.Close();
            var st = game.State;
            string context = "Profile: " + st.ProfileName + " · total level " + st.TotalLevel(game.Content) + " · page: " + shownKey;
            FeedbackWindow.Open(Root, toasts, context);
        }

        /// <summary>A top-bar icon that opens a panel (Appearance, Settings, Statistics) instead of a window; lit while shown.</summary>
        void PanelIcon(VisualElement row, string key, string title)
        {
            panelIcons[key] = TopIcon(row, Art.Skill(key.Substring(1)), title, () =>
            {
                if (game == null) return;
                menuWindow.Close();
                moreSheet.Close();
                Select(key);
            });
        }

        static VisualElement TopIcon(VisualElement row, Texture2D icon, string title, System.Action onClick)
        {
            var b = Ui.Div("top-icon");
            b.Add(Art.Sprite(icon, 0, title, "top-icon-sprite")); // sized in USS (28 px; 22 in portrait)
            b.Add(Ui.Text(title, "top-icon-label")); // only in the portrait menu, where there's no hover
            HoverCard.Hint(b, title);
            Ui.OnClick(b, e => onClick());
            row.Add(b);
            return b;
        }

        /// <summary>Android back: close an open top-bar window, menu or sheet. False if none was open.</summary>
        public bool CloseWindow()
        {
            foreach (var w in new Window[] { potionWindow, gearWindow, menuWindow, skillsSheet, moreSheet })
                if (w != null && w.IsOpen) { w.Close(); return true; }
            return shown != null && shown.Back();
        }

        /// <summary>The app goes to the background: the dropdowns (Skills, More, ☰) close, so coming back shows the page.
        /// A window you were working in (gear, potions) stays.</summary>
        public void CloseMenusNow()
        {
            foreach (var w in new Window[] { menuWindow, skillsSheet, moreSheet }) w.CloseNow();
        }

        /// <summary>The Gear button: opens on the shown skill's (or Combat's) loadouts, else on the last set visited or
        /// equipped into (<see cref="Game.LastGearSet"/>, saved). Any combat set opens as the current style's.</summary>
        void OpenGear()
        {
            if (gearWindow == null) return;
            OpenOnly(gearWindow);
            if (!gearWindow.IsOpen || game == null) return;
            string key = GearSetOf(shownKey) != null ? shownKey : game.LastGearSet;
            if (key == CombatKey || GearSets.IsCombat(key)) key = game.CombatSet;
            if (key != null && GearSets.Keys(game.Content).Contains(key)) gearWindow.ShowSet(key);
        }

        /// <summary>Opens the gear window on one gear set (the bank's Set picker button).</summary>
        void OpenGearSet(string key)
        {
            if (gearWindow == null || game == null) return;
            if (!gearWindow.IsOpen) OpenOnly(gearWindow);
            if (gearWindow.IsOpen && key != null && GearSets.Keys(game.Content).Contains(key)) gearWindow.ShowSet(key);
        }

        /// <summary>The panel's gear set key (a skill with loadouts, or CombatKey), or null.</summary>
        string GearSetOf(string panelKey)
        {
            if (panelKey == null || game == null) return null;
            if (panelKey == CombatKey) return CombatKey;
            return GearSets.Keys(game.Content).Contains(panelKey) ? panelKey : null;
        }

        /// <summary>Toggle one top-bar window and close the others.</summary>
        void OpenOnly(Window w)
        {
            if (w == null) return;
            foreach (var other in new Window[] { potionWindow, gearWindow, menuWindow, skillsSheet, moreSheet })
                if (other != null && other != w) other.Close();
            w.Toggle();
        }

        // ---------------- Binding ----------------

        public void Bind(Game g)
        {
            if (game == g) return;
            // A bind that fails halfway must not count as done: the next Bind of the same game would return early
            // and leave a half-built screen.
            try { BindNow(g); }
            catch { game = null; throw; }
        }

        void BindNow(Game g)
        {
            if (game != null)
            {
                game.LevelUp -= OnLevelUp;
                game.ProficiencyLevelUp -= OnProficiencyLevelUp;
                game.StyleProficiencyLevelUp -= OnStyleProficiencyLevelUp;
                game.ActionChanged -= OnActionChanged;
                game.PetFound -= OnPetFound;
                game.ActionCompleted -= OnAnimalBorn;
                game.ActionCompleted -= OnShack;
                game.ActionCompleted -= OnDungeonFound;
                game.WishOrbFound -= OnWishOrbFound;
                game.AreaOpened -= OnAreaOpened;
                game.RankGained -= OnRankGained;
                game.OvertimeEnded -= OnOvertimeEnded;
                game.TempWorkerEnded -= OnTempWorkerEnded;
                game.AnimalsUnhappy -= OnAnimalsUnhappy;
                game.QueueMessage -= OnQueueMessage;
                game.AchievementUnlocked -= OnAchievement;
                game.SlayerTaskDone -= OnSlayerTaskDone;
                game.DailyRolled -= OnDailyRolled;
                game.DailyTaskDone -= OnDailyTaskDone;
                game.QuestStepDone -= OnQuestStepDone;
                game.QuestCompleted -= OnQuestCompleted;
                game.TutorialStepReady -= OnTutorialStepReady;
                game.GearSetWorn -= OnGearSetWorn;
                game.ReaperCame -= OnReaperCame;
                game.ActiveClicked -= OnActiveClicked;
            }
            achievementFx.Clear();
            lootFlight.Clear();
            rareFindFx.Clear();
            windowHost.Clear();
            windowHost.Add(menuWindow.Root);
            windowHost.Add(skillsSheet.Root);
            windowHost.Add(moreSheet.Root);
            potionWindow = null;
            gearWindow = null;
            game = g;
            shopNews = new ShopNews(g);
            freshUnlocks.Clear();
            tutorialLayer = null;
            tipLayer = null;
            if (offerLayer != null) offerLayer.RemoveFromHierarchy(); // another profile's offer
            offerLayer = null;
            shownCoins = -1;
            shownSaveError = null;
            totalStamp = 0;
            lastClaim = -1;
            reaperOpened = false;
            WikiLinks.Opener = (kind, id) => OpenWiki(kind, id);
            HoverCard.Bind(g);
            dev.Bind(g);
            gainFeed.Bind(g);
            gainFeed.Dock(null); // before the panels holding its lane are thrown away
            foreach (var p in panels.Values) p.Unbind();
            panels.Clear();
            shown = leaving = null;
            content.Clear();
            BuildSidebar();
            if (game == null) return;
            game.LevelUp += OnLevelUp;
            game.ProficiencyLevelUp += OnProficiencyLevelUp;
            game.StyleProficiencyLevelUp += OnStyleProficiencyLevelUp;
            game.ActionChanged += OnActionChanged;
            game.PetFound += OnPetFound;
            game.ActionCompleted += OnAnimalBorn;
            game.ActionCompleted += OnShack;
            game.ActionCompleted += OnDungeonFound;
            game.WishOrbFound += OnWishOrbFound;
            game.AreaOpened += OnAreaOpened;
            game.RankGained += OnRankGained;
            game.OvertimeEnded += OnOvertimeEnded;
            game.TempWorkerEnded += OnTempWorkerEnded;
            game.AnimalsUnhappy += OnAnimalsUnhappy;
            game.QueueMessage += OnQueueMessage;
            game.AchievementUnlocked += OnAchievement;
            game.SlayerTaskDone += OnSlayerTaskDone;
            game.DailyRolled += OnDailyRolled;
            game.DailyTaskDone += OnDailyTaskDone;
            game.QuestStepDone += OnQuestStepDone;
            game.QuestCompleted += OnQuestCompleted;
            game.TutorialStepReady += OnTutorialStepReady;
            game.GearSetWorn += OnGearSetWorn;
            game.ReaperCame += OnReaperCame;
            game.ActiveClicked += OnActiveClicked;
            gearWindow = new GearWindow(game, toasts);
            potionWindow = new PotionWindow(game);
            windowHost.Add(potionWindow.Root);
            windowHost.Add(gearWindow.Root);
            RefreshReach(true);
            Select(DefaultSelection());
            notifyAskedFor = null; // each visit to a profile may ask once
            OpenOfferIfDue();
            var warning = runner.Profiles.LoadWarning;
            if (warning != null) { runner.Profiles.LoadWarning = null; toasts.Show(warning, "toast-danger", null, null, 10f); }
            // Saves live on one device: nudge now and then to keep a copy somewhere else.
            else if (Lemrov.Save.Backups.ShouldRemind(game.State, System.DateTime.UtcNow))
                toasts.Show("Keep a copy of your progress: Settings, Saves.", "toast-info", null, null, 8f);
        }

        /// <summary>Portrait moves the right-hand top icons (Appearance, Settings) and the profile box into the ☰ menu (Gear
        /// and Potions are More tiles; USS hides the left icons and the search box); landscape puts them back where they were
        /// built (icons beside the action box, profile atop the sidebar).</summary>
        public override void SetPortrait(bool on)
        {
            portrait = on;
            RefreshBar();
            if (tracker != null) PlaceTracker();
            if (shownCoins >= 0) { long c = shownCoins; shownCoins = -1; rolledText = -1; RefreshCoins(c); } // re-format, no pop
            FinishSwap(); // it was being laid out for the other orientation
            foreach (var p in panels.Values) p.SetPortrait(on);
            if (on)
            {
                var menu = menuWindow.Content;
                menuIcons.Add(topIconsRight);
                menuIcons.Add(menuCollection);
                menu.Add(menuIcons);
                menu.Add(profileBox);
            }
            else
            {
                // Detach first: an index taken while they're still in the top bar is off by one.
                topIconsRight.RemoveFromHierarchy();
                topbar.Insert(topbar.IndexOf(rightSpacer), topIconsRight);
                sidebarHead.Insert(0, profileBox);
                menuIcons.RemoveFromHierarchy();
            }
            if (!on) { menuWindow.Close(); skillsSheet.Close(); moreSheet.Close(); }
        }

        /// <summary>F1: show or hide the dev tools (only while a profile is loaded).</summary>
        public void ToggleDev() { dev.Toggle(); }

        /// <summary>Open a wiki page from anywhere (e.g. the bank's "Open in wiki").</summary>
        public void OpenWiki(WikiKind kind, string id)
        {
            Select(WikiKey);
            ((WikiPanel)panels[WikiKey]).Open(kind, id);
        }

        void RefreshTotems(GameState st)
        {
            var c = game.Content;
            var stamp = new Stamp();
            foreach (var slot in Totems.PocketSlots)
            {
                var t = Totems.Stack(st, slot);
                stamp.Add(t != null ? (long)t.Charges : -1L).Add(t != null ? t.Count : -1L).Add(Gear.Worn(st, slot));
            }
            if (!stamp.Changed(ref totemStamp)) return;
            for (int i = 0; i < Totems.PocketSlots.Length; i++)
            {
                var slot = Totems.PocketSlots[i];
                var def = Totems.Def(c, st, slot);
                Ui.Show(totemChips[i], def != null);
                if (def == null) continue;
                var t = Totems.Stack(st, slot);
                var id = Gear.Worn(st, slot);
                bool active = Totems.ActiveSlot(c, st, def.Kind) == slot;
                totemChips[i].EnableInClassList("tone-good", def.Kind == TotemKind.Skilling);
                totemChips[i].EnableInClassList("tone-danger", def.Kind == TotemKind.Combat);
                totemChips[i].EnableInClassList("waiting", !active);
                Art.Set(totemIcons[i], Art.Item(id));
                Ui.SetText(totemTexts[i], "+" + Format.Percent(def.XpBonus) + "  ·  " + Format.Whole(t.Charges) + (t.Count > 1 ? "  ×" + Format.Compact(t.Count) : ""));
                HoverCard.Hint(totemChips[i], Totems.PocketName(slot) + ": " + Format.Whole(t.Count) + " × " + c.Item(id).Name + ", +" + Format.Percent(def.XpBonus) + " "
                    + (def.Kind == TotemKind.Combat ? "combat" : "skilling") + " XP. " + Format.Whole(t.Charges) + " " + Totems.Unit(def.Kind) + " left on the current one"
                    + (active ? "." : " (waiting: pocket 1's totem goes first).") + " Click to open your gear.");
            }
        }

        /// <summary>The number the coin counter shows while it rolls toward the purse (-1: snap on next refresh).</summary>
        double rollCoins = -1;
        long rolledText = -1;
        /// <summary>The counter closes this share of the gap per second (it rolls fast, then settles).</summary>
        const float CoinRollRate = 9f;

        void RefreshCoins(long coins)
        {
            if (coins != shownCoins || shownFormat != Format.Version)
            {
                bool snap = shownCoins < 0 || shownFormat != Format.Version;
                if (shownFormat != Format.Version) { shownFormat = Format.Version; rolledText = -1; } // "Full numbers" flipped: no pop
                long delta = snap ? 0 : coins - shownCoins;
                shownCoins = coins;
                if (snap || coinBox.panel == null) rollCoins = coins; // no roll (or pop) while it isn't on screen
                else
                {
                    var pop = Ui.Text((delta > 0 ? "+" : "-") + Format.Compact(System.Math.Abs(delta)), "coin-pop", delta > 0 ? "coin-gain" : "coin-spend");
                    Ui.FloatUp(coinBox, pop, "coin-pop-rise", 1.1f);
                    Ui.Pulse(coinBox, "pulse", 0.2f);
                }
            }
            // Roll the shown number toward the purse: a fast ease that always moves at least 1 coin a frame.
            if (rollCoins < 0) rollCoins = coins;
            double gap = coins - rollCoins;
            if (gap != 0)
            {
                double step = gap * Mathf.Min(1f, Time.unscaledDeltaTime * CoinRollRate);
                if (System.Math.Abs(step) < 1) step = System.Math.Sign(gap);
                rollCoins = System.Math.Abs(step) >= System.Math.Abs(gap) ? coins : rollCoins + step;
            }
            long show = (long)System.Math.Round(rollCoins);
            if (show == rolledText) return;
            rolledText = show;
            coinBox.EnableInClassList("coin-rolling", show != coins);
            // Portrait: compact (12.3K) so a big purse never squeezes the action name out of the one-row top bar.
            Ui.SetText(coinText, portrait ? Format.Compact(show) : Format.Whole(show));
        }

        /// <summary>Upgrades flagged NEW in the shop (the sidebar's "N new"), counted twice a second and shared with the shop.</summary>
        ShopNews shopNews;
        Throttle completionCheck;

        void ClickAction()
        {
            if (game == null) return;
            if (game.IsIdle)
            {
                // Idle: the bar resumes the last activity.
                string why;
                if (game.CanResume && !game.ResumeLast(out why)) toasts.Show("Can't resume: " + why, "toast-danger");
                return;
            }
            game.ActiveClick(); // pulses in OnActiveClicked
        }

        /// <summary>Opens the panel of what is being done: its skill, or Combat for a fight.</summary>
        void GoToAction()
        {
            if (game == null) return;
            var sa = game.CurrentAction as SkillAction;
            if (sa != null) { Select(sa.Skill.Id); return; }
            if (game.CurrentAction is CombatAction) Select(CombatKey);
        }

        /// <summary>The action bar pulses on every active click: its own, the node card's, the scene's.</summary>
        void OnActiveClicked()
        {
            if (!game.IsSimulating) Ui.Pulse(actionBox, "pulse");
        }

        // ---------------- Per frame ----------------

        public override void Refresh()
        {
            achievementFx.Tick();
            rareFindFx.Tick();
            lootFlight.Refresh();
            // Landscape: the Gains tray (in the skill bar, or wherever it was dragged). Portrait: the corner from Settings,
            // the same on every panel.
            try { background.Tick(game); } catch (System.Exception e) { UiRoot.Report(e); }
            RefreshBar();
            gainFeed.Dock(!portrait ? gainTray.Body : null);
            gainFeed.MaxShown = portrait ? GainFeed.CornerRows : gainTray.RowsNow;
            gainTray.Refresh(portrait, gainFeed.Shown);
            toasts.Avoid(achievementFx.Covers, Time.unscaledDeltaTime); // above the achievement plaque, not under it
            gainFeed.Avoid(toasts.Root, Time.unscaledDeltaTime); // sits on top of the toasts, rising and falling with them
            if (magnifierButton != null) magnifierButton.EnableInClassList("selected", Magnifier.IsOn);
            if (magnifierTile != null) magnifierTile.EnableInClassList("selected", Magnifier.IsOn);
            if (feedbackButton != null) Ui.Show(feedbackButton, Settings.ShowFeedback);
            if (game == null) return;
            var st = game.State;
            Ui.SetText(profileName, st.ProfileName);
            int total = st.TotalLevel(game.Content);
            if (new Stamp().Add(total).Changed(ref totalStamp))
            {
                Ui.SetText(totalLevel, "Total level " + total);
                masteryDue = true;
                int max = game.Content.SkillList.Count * XpTable.MaxLevel;
                totalBar.Set(max > 0 ? (double)total / max : 0);
            }
            // Offline catch-up runs between frames: its coins aren't a live gain, so no "+N" pop for them.
            if (runner.CatchUps != seenCatchUps) { seenCatchUps = runner.CatchUps; shownCoins = -1; }
            RefreshCoins(st.Coins);
            RefreshTotems(st);
            RefreshReaper();
            RefreshMastery();
            RefreshTutorial();
            if (runner.SaveError != shownSaveError)
            {
                shownSaveError = runner.SaveError;
                if (shownSaveError != null) toasts.Show("Couldn't save: " + shownSaveError + ". Trying again shortly.", "toast-danger", null, null, 10f);
            }
            int claim = Dailies.Claimable(st);
            if (claim != lastClaim)
            {
                lastClaim = claim;
                Ui.SetText(moreBadge, claim > 0 ? claim.ToString() : "");
                Ui.Show(moreBadge, claim > 0);
            }
            if (potionWindow != null) potionWindow.Refresh();
            if (gearWindow != null) gearWindow.Refresh();
            string q = topSearch.value ?? "";
            if (q != lastTopSearch)
            {
                lastTopSearch = q;
                if (q.Length > 0) { Select(WikiKey); ((WikiPanel)panels[WikiKey]).SetQuery(q); }
            }

            var action = game.CurrentAction;
            actionBox.EnableInClassList("idle", action == null);
            Ui.Show(stopButton, action != null);
            Ui.Show(actionHint, action != null);
            if (action == null)
            {
                Ui.SetText(actionText, game.CanResume ? "Idle: Click to resume last activity" : "Idle: pick something to do");
                actionBar.Set(0);
                Art.Set(actionIcon, null);
            }
            else
            {
                int care = game.TendingSlot >= 0 ? (int)game.TendingCare : -1; // tending moves on to the next need by itself
                if (action != shownAction || care != shownCare) Ui.SetText(actionText, action.Describe);
                shownCare = care;
                actionBar.Set(action.Progress01);
                var sa = action as SkillAction;
                var ca = action as CombatAction;
                Art.Set(actionIcon, sa != null ? Art.Node(sa.Node) : ca != null ? Art.Monster(ca.Monster.Id) : null);
                if (sa != null) actionBar.SetColor(Theme.Skill(sa.Skill.Id));
                else actionBar.ClearColor();
                actionBar.EnableInClassList("tone-danger", sa == null);
            }

            shownAction = action;

            // Each label is rebuilt only when the number behind it changes.
            var skillAction = action as SkillAction;
            bool anyRankReady = false;
            foreach (var n in navItems)
            {
                bool active = false;
                if (n.SkillId != null)
                {
                    var ss = st.Skill(n.SkillId);
                    int lvl = ss.Level;
                    if (n.Changed(lvl))
                    {
                        n.SetLevel(lvl.ToString());
                        n.SetMaxed(lvl >= XpTable.MaxLevel);
                    }
                    n.SetXp(XpTable.ProgressToNext(ss.Xp));
                    bool locked = n.SkillId == Home.SkillId && !Shack.Learned(st); // Construction: learned at the Abandoned Shack
                    n.SetClass("locked", locked);
                    n.SetClass("untrained", ss.Xp <= 0 && !locked);
                    active = skillAction != null && (skillAction.Skill.Id == n.SkillId
                        || n.SkillId == SkillIds.Questing && skillAction.Node.QuestId != null);
                    if (n.SkillId == SkillIds.Slayer) active = game.OnSlayerTask;
                }
                else if (n.Key == BankKey) { int d = st.Bank.DistinctItems; if (n.Changed(d)) n.SetLevel(d.ToString()); }
                else if (n.Key == ShopKey)
                {
                    int a = shopNews.Total;
                    if (n.Changed(a))
                    {
                        n.SetLevel(a > 0 ? a + " new" : "");
                        n.SetClass("has-new", a > 0);
                        Ui.SetText(shopBadge, a > 0 ? a.ToString() : "");
                        Ui.Show(shopBadge, a > 0);
                    }
                }
                else if (n.Key == DailyKey)
                {
                    int c = Dailies.Claimable(st);
                    if (n.Changed(c)) { n.SetLevel(c > 0 ? c + " ready" : ""); n.SetClass("has-new", c > 0); }
                }
                else if (n.Key == AchievementsKey) { int a = st.Achievements.Count; if (n.Changed(a)) n.SetLevel(a + "/" + game.Content.AchievementList.Count); }
                else if (n.Key == QueueKey) // the More sheet's tile (portrait)
                {
                    int waiting = st.QueueActive != null ? -1 : st.Queue.Count;
                    if (n.Changed(waiting)) n.SetLevel(waiting < 0 ? "running" : waiting > 0 ? waiting + " waiting" : "");
                }
                else if (n.Key == PetsKey) { int p = st.Pets.Count; if (n.Changed(p)) n.SetLevel(p + "/" + game.Content.PetList.Count); }
                else if (n.Key == HallKey) { long h = st.Hall.Souls; if (n.Changed(h)) n.SetLevel(Format.Compact(h)); }
                else if (n.Key == CompletionKey && completionCheck.Due(0.5f))
                {
                    var f = Completion.Of(game.Content, st).Overall.Fraction;
                    if (n.Changed((long)(f * 100))) n.SetLevel(Format.PercentDone(f));
                }
                else if (n.Key == CombatKey)
                {
                    active = action is CombatAction;
                    if (n.Changed(active ? 1 : 0)) n.SetLevel(active ? "fighting" : "");
                }
                n.SetClass("active", active);
                if (n.SkillId != null)
                {
                    n.SetClass("fresh", freshUnlocks.Contains(n.SkillId));
                    // A rank that can be bought keeps the gold ◆ until it is.
                    bool rankReady = Ranks.Buyable(game.Content, st, n.SkillId);
                    n.SetClass("rank-ready", rankReady);
                    anyRankReady |= rankReady;
                }
            }
            RefreshQueueButton(st);
            tabs[SkillsTab].EnableInClassList("fresh", freshUnlocks.Count > 0 || anyRankReady);
            tabs[SkillsTab].EnableInClassList("active", skillAction != null);
            tabs[CombatKey].EnableInClassList("active", action is CombatAction);

            if (shown != null) { try { shown.Refresh(); } finally { StepSwap(); } } // a page that throws must not stay unseen
            toasts.Refresh();
            topToasts.Refresh();
            gainFeed.Refresh();
            modal.Refresh();
            dev.Refresh();
        }
    }
}
