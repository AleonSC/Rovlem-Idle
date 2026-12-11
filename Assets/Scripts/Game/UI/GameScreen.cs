using System.Collections.Generic;
using UnityEngine.UIElements;
using Rovlem.Util;
using UnityEngine;

namespace Rovlem.Unity.UI
{
    /// <summary>
    /// In-game shell: top bar (current action, click-to-speed-up, save/profiles), sidebar
    /// (bank, combat, skills by kind) and the content area showing one panel. Owns toasts and
    /// the "welcome back" modal.
    ///
    /// Portrait (phones) keeps one row on top: the action, totems (icons only), coins and a ☰ button whose menu holds
    /// the wiki search, the Food/Gear/Daily/Graphs icons and the profile buttons (the same elements, moved by
    /// <see cref="SetPortrait"/>). The sidebar becomes five bottom tabs: Skills and More open a sheet of tiles, Combat,
    /// Bank and Shop go straight to their panel.
    /// </summary>
    public sealed class GameScreen : Panel
    {
        Game game;

        // Top bar
        readonly VisualElement actionBox;
        readonly VisualElement actionIcon;
        readonly Label actionText;
        readonly Label actionHint;
        readonly Bar actionBar;
        readonly Button stopButton;
        readonly Label profileName;
        readonly Label totalLevel;
        readonly VisualElement coinBox;
        readonly Label coinText;
        long shownCoins = -1;
        int shownFormat = -1;
        int seenCatchUps = -1;
        /// <summary>His popup opened by itself for this wait (once; after that, Combat's "Face the Reaper").</summary>
        bool reaperOpened;
        string shownSaveError;
        long totalStamp, totemStamp;
        int lastClaim = -1;
        // Pocketed XP totems (Crafting): one chip per pocket, hidden while it's empty.
        readonly VisualElement[] totemChips = new VisualElement[Totems.PocketSlots.Length];
        readonly Label[] totemTexts = new Label[Totems.PocketSlots.Length];
        readonly VisualElement[] totemIcons = new VisualElement[Totems.PocketSlots.Length];

        // Sidebar + content
        readonly VisualElement sidebar;
        readonly Carousel carousel;
        readonly Dictionary<string, NavItem> navByKey = new Dictionary<string, NavItem>();
        readonly VisualElement content;
        readonly List<NavItem> navItems = new List<NavItem>();
        readonly Dictionary<string, Panel> panels = new Dictionary<string, Panel>();
        Panel shown;

        readonly Toasts toasts;
        readonly GainFeed gainFeed;
        readonly GainTray gainTray;
        readonly OfflineModal modal;
        readonly VisualElement windowHost;
        readonly Label dailyBadge;
        readonly VisualElement dailyButton;
        DailyWindow dailyWindow;
        GraphsWindow graphsWindow;
        FoodWindow foodWindow;
        GearWindow gearWindow;
        readonly DevPanel dev;

        // Portrait: the ☰ menu, the bottom tabs and their sheets.
        readonly VisualElement topbar, searchBox, topIcons, whoBox;
        readonly Label menuBadge;
        readonly MenuWindow menuWindow;
        readonly NavSheet skillsSheet, moreSheet;
        readonly Dictionary<string, VisualElement> tabs = new Dictionary<string, VisualElement>();
        readonly VisualElement skillsTabIcon;
        readonly Label shopBadge;
        bool portrait;
        const string SkillsTab = "@skills", MoreTab = "@more";

        const string BankKey = "#bank";
        const string CombatKey = "#combat";
        const string ShopKey = "#shop";
        const string ExchangeKey = "#exchange";
        const string PetsKey = "#pets";
        const string CompletionKey = "#completion";
        const string StatsKey = "#statistics";
        const string WikiKey = "#wiki";
        const string QueueKey = "#queue";
        const string AchievementsKey = "#achievements";
        const string SettingsKey = "#settings";
        const string AppearanceKey = "#appearance";
        readonly GameRunner runner;
        readonly AchievementFx achievementFx;
        GameAction shownAction;
        TextField topSearch;
        string lastTopSearch = "";

        /// <summary>One sidebar entry and its elements.</summary>
        sealed class NavItem
        {
            public string Key;
            public string SkillId;
            public VisualElement Root;
            public Label Level;
            /// <summary>Skills only.</summary>
            public Bar Xp;
            long last = long.MinValue;

            /// <summary>True when the value behind the level text changed since last frame.</summary>
            public bool Changed(long v)
            {
                if (v == last) return false;
                last = v;
                return true;
            }

            public void SetLevel(string text) { Ui.SetText(Level, text); }
            public void SetXp(double p) { if (Xp != null) Xp.Set(p); }
            public void SetClass(string cls, bool on) { Root.EnableInClassList(cls, on); }
        }

        public GameScreen(GameRunner runner) : base("screen", "game-screen")
        {
            this.runner = runner;
            // ---- Top bar ----
            var top = topbar = Ui.Div("topbar");
            var brand = Ui.Div("topbar-brand"); // the "LEMROV." wordmark at 2x
            brand.Add(Ui.Div("topbar-wordmark"));
            top.Add(brand);

            actionBox = Ui.Div("action-box");
            actionBox.RegisterCallback<ClickEvent>(e => ClickAction());
            actionIcon = Art.Slot(Art.Px1, "action-icon");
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
            stopButton = Ui.Btn("Stop", () => { if (game != null) game.StopAction(); }, "btn-ghost", "btn-small");
            actionBox.Add(actionIcon);
            actionBox.Add(actionCol);
            actionBox.Add(stopButton);
            top.Add(actionBox);

            // Money counter: always visible; "+N" floats up when coins come in. Click opens the shop.
            coinBox = Ui.Div("coin-box");
            coinBox.Add(Art.Sprite(Art.Item(ItemIds.Coins), Art.Px1, "Coins", "coin-icon"));
            coinText = Ui.Text("0", "coin-text");
            coinBox.Add(coinText);
            HoverCard.Hint(coinBox, "Coins: click to open the shop");
            coinBox.RegisterCallback<ClickEvent>(e => { if (game != null) Select(ShopKey); });
            top.Add(coinBox);

            for (int pocket = 0; pocket < Totems.PocketSlots.Length; pocket++)
            {
                var chip = Ui.Div("totem-chip");
                var icon = Art.Slot(Art.Px1, "totem-icon");
                chip.Add(icon);
                var text = Ui.Text("", "totem-text");
                chip.Add(text);
                var slot = Totems.PocketSlots[pocket];
                chip.RegisterCallback<ClickEvent>(e => { if (gearWindow == null) return; OpenOnly(gearWindow); gearWindow.Pick(slot); });
                totemChips[pocket] = chip;
                totemTexts[pocket] = text;
                totemIcons[pocket] = icon;
                Ui.Show(chip, false);
                top.Add(chip);
            }

            // Portrait only (USS): opens the menu that holds the search, icons and profile buttons below.
            var menuButton = Ui.Div("top-icon", "menu-btn");
            for (int i = 0; i < 3; i++) menuButton.Add(Ui.Div("menu-btn-line"));
            menuBadge = Ui.Text("", "top-icon-badge");
            menuBadge.pickingMode = PickingMode.Ignore;
            Ui.Show(menuBadge, false);
            menuButton.Add(menuBadge);
            menuButton.RegisterCallback<ClickEvent>(e => OpenOnly(menuWindow));
            top.Add(menuButton);

            // Wiki search: typing here opens the wiki with the same query.
            searchBox = Ui.Div("top-search");
            searchBox.Add(Art.Sprite(Art.Skill("wiki"), Art.Px1, "Wiki", "top-search-icon"));
            topSearch = new TextField { value = "" };
            topSearch.AddToClassList("top-search-field");
            // Portrait: Enter closes the menu to show the wiki results behind it.
            topSearch.RegisterCallback<KeyDownEvent>(e =>
            {
                if (e.keyCode == KeyCode.Return || e.keyCode == KeyCode.KeypadEnter) menuWindow.Close();
            });
            // Portrait: phone keyboards often send no Enter, so the menu would stay over the results. Tapping the
            // box instead closes the menu and types in the wiki's own search box.
            searchBox.RegisterCallback<PointerDownEvent>(e =>
            {
                if (!portrait) return;
                e.StopPropagation();
                menuWindow.Close();
                Select(WikiKey);
                ((WikiPanel)panels[WikiKey]).FocusSearch(topSearch.value);
                topSearch.value = "";
                lastTopSearch = "";
            }, TrickleDown.TrickleDown);
            HoverCard.Hint(searchBox, "Search the wiki");
            searchBox.Add(topSearch);
            top.Add(searchBox);

            // Food and gear pickers, daily tasks (badge = ready to claim) and stats graphs: each opens a window.
            var icons = topIcons = Ui.Div("row", "top-icons");
            TopIcon(icons, Art.Skill("food"), "Food", () => OpenOnly(foodWindow));
            TopIcon(icons, Art.Skill("gear"), "Gear", () => OpenOnly(gearWindow));
            dailyButton = TopIcon(icons, Art.Skill("daily"), "Daily tasks", () => OpenOnly(dailyWindow));
            dailyBadge = Ui.Text("", "top-icon-badge");
            dailyBadge.pickingMode = PickingMode.Ignore;
            dailyButton.Add(dailyBadge);
            TopIcon(icons, Art.Skill("graphs"), "Stats graphs", () => OpenOnly(graphsWindow));
            top.Add(icons);

            var who = whoBox = Ui.Div("topbar-right");
            var whoCol = Ui.Div("who");
            profileName = Ui.Text("", "who-name");
            totalLevel = Ui.Text("", "dim", "small");
            whoCol.Add(profileName);
            whoCol.Add(totalLevel);
            who.Add(whoCol);
            who.Add(Ui.Btn("Save", () => { if (runner.Save()) toasts.Show("Game saved", "toast-info"); }, "btn-ghost", "btn-small"));
            who.Add(Ui.Btn("Profiles", () =>
            {
                runner.UnloadProfile();
                // Still here: the save failed. The runner lets a second press leave without saving.
                if (runner.Game != null) toasts.Show("Not saved, so the profile stayed open. Press Profiles again to leave without saving.", "toast-danger", null, null, 10f);
            }, "btn-ghost", "btn-small"));
            top.Add(who);
            Root.Add(top);

            // ---- Body ----
            var body = Ui.Div("body");
            sidebar = Ui.Div("sidebar");
            carousel = new Carousel("nav-carousel");
            sidebar.Add(carousel);
            content = Ui.Div("content");
            body.Add(sidebar);
            // Portrait only (USS). The body is column-reversed there, so this sits under the content.
            var tabbar = Ui.Div("tabbar");
            skillsTabIcon = Tab(tabbar, SkillsTab, Art.Skill("bank"), "Skills", () => OpenOnly(skillsSheet));
            Tab(tabbar, CombatKey, Art.Skill("combat"), "Combat", () => Select(CombatKey));
            Tab(tabbar, BankKey, Art.Skill("bank"), "Bank", () => Select(BankKey));
            Tab(tabbar, ShopKey, Art.Skill("shop"), "Shop", () => Select(ShopKey));
            shopBadge = Ui.Text("", "top-icon-badge");
            shopBadge.pickingMode = PickingMode.Ignore;
            Ui.Show(shopBadge, false);
            tabs[ShopKey].Add(shopBadge);
            var more = Tab(tabbar, MoreTab, null, "More", () => OpenOnly(moreSheet));
            for (int i = 0; i < 3; i++) more.Add(Ui.Div("more-dot"));
            body.Add(tabbar);
            body.Add(content);
            Root.Add(body);

            achievementFx = new AchievementFx(AchievementsNavItem);
            Root.Add(achievementFx.Root);
            toasts = new Toasts();
            Root.Add(toasts.Root);
            gainFeed = new GainFeed();
            Root.Add(gainFeed.Root);
            modal = new OfflineModal(runner);
            Root.Add(modal.Root);
            gainTray = new GainTray(sidebar, Root, modal.Root); // floats over the toasts, under the modal and windows
            windowHost = Ui.Div("window-host");
            windowHost.pickingMode = PickingMode.Ignore;
            Root.Add(windowHost);
            menuWindow = new MenuWindow();
            skillsSheet = new NavSheet("Skills", "nav-sheet");
            moreSheet = new NavSheet("More", "nav-sheet");
            windowHost.Add(menuWindow.Root);
            windowHost.Add(skillsSheet.Root);
            windowHost.Add(moreSheet.Root);
            dev = new DevPanel(toasts, () => carousel.DebugInfo);
            Root.Add(dev.Root);
        }

        static VisualElement TopIcon(VisualElement row, Texture2D icon, string title, System.Action onClick)
        {
            var b = Ui.Div("top-icon");
            b.Add(Art.Sprite(icon, Art.Px1, title, "top-icon-sprite"));
            b.Add(Ui.Text(title, "top-icon-label")); // only in the portrait menu, where there's no hover
            HoverCard.Hint(b, title);
            b.RegisterCallback<ClickEvent>(e => onClick());
            row.Add(b);
            return b;
        }

        /// <summary>A bottom tab (portrait): icon over label. Returns the icon element (the More tab has none: its dots go in it).</summary>
        VisualElement Tab(VisualElement bar, string key, Texture2D icon, string label, System.Action onClick)
        {
            var t = Ui.Div("tab-item");
            var art = icon != null ? Art.Sprite(icon, Art.Px1, label, "tab-icon") : Ui.Div("tab-icon", "more-icon");
            t.Add(art);
            t.Add(Ui.Text(label, "tab-label"));
            t.RegisterCallback<ClickEvent>(e => { if (game != null) onClick(); });
            tabs[key] = t;
            bar.Add(t);
            return art;
        }

        /// <summary>The ☰ menu (portrait): <see cref="SetPortrait"/> moves the search, icons and profile box into it.</summary>
        sealed class MenuWindow : Window
        {
            public MenuWindow() : base("settings", "Menu", "menu-window") { }
            public VisualElement Content { get { return Body; } }
            public override void Refresh() { }
        }

        /// <summary>The Skills or More sheet (portrait): a grid of tiles, filled by <see cref="BuildSidebar"/>.</summary>
        sealed class NavSheet : Window
        {
            public NavSheet(string title, string cls) : base("settings", title, cls) { }
            public VisualElement Content { get { return Body; } }
            public override void Refresh() { }
        }

        /// <summary>Android back: close an open top-bar window, menu or sheet. False if none was open.</summary>
        public bool CloseWindow()
        {
            foreach (var w in new Window[] { foodWindow, gearWindow, dailyWindow, graphsWindow, menuWindow, skillsSheet, moreSheet })
                if (w != null && w.IsOpen) { w.Close(); return true; }
            return false;
        }

        /// <summary>Toggle one top-bar window and close the others.</summary>
        void OpenOnly(Window w)
        {
            if (w == null) return;
            foreach (var other in new Window[] { foodWindow, gearWindow, dailyWindow, graphsWindow, menuWindow, skillsSheet, moreSheet })
                if (other != null && other != w) other.Close();
            w.Toggle();
        }

        // ---------------- Binding ----------------

        public void Bind(Game g)
        {
            if (game == g) return;
            if (game != null)
            {
                game.LevelUp -= OnLevelUp;
                game.MasteryLevelUp -= OnMasteryLevelUp;
                game.ActionChanged -= OnActionChanged;
                game.PetFound -= OnPetFound;
                game.WishOrbFound -= OnWishOrbFound;
                game.AreaOpened -= OnAreaOpened;
                game.RankClaimed -= OnRankClaimed;
                game.OvertimeEnded -= OnOvertimeEnded;
                game.QueueMessage -= OnQueueMessage;
                game.AchievementUnlocked -= OnAchievement;
                game.DailyRolled -= OnDailyRolled;
                game.DailyTaskDone -= OnDailyTaskDone;
                game.QuestStepDone -= OnQuestStepDone;
                game.QuestCompleted -= OnQuestCompleted;
                game.GearSetWorn -= OnGearSetWorn;
                game.ReaperCame -= OnReaperCame;
            }
            achievementFx.Clear();
            windowHost.Clear();
            windowHost.Add(menuWindow.Root);
            windowHost.Add(skillsSheet.Root);
            windowHost.Add(moreSheet.Root);
            dailyWindow = null;
            graphsWindow = null;
            foodWindow = null;
            gearWindow = null;
            game = g;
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
            shown = null;
            content.Clear();
            BuildSidebar();
            if (game == null) return;
            game.LevelUp += OnLevelUp;
            game.MasteryLevelUp += OnMasteryLevelUp;
            game.ActionChanged += OnActionChanged;
            game.PetFound += OnPetFound;
            game.WishOrbFound += OnWishOrbFound;
            game.AreaOpened += OnAreaOpened;
            game.RankClaimed += OnRankClaimed;
            game.OvertimeEnded += OnOvertimeEnded;
            game.QueueMessage += OnQueueMessage;
            game.AchievementUnlocked += OnAchievement;
            game.DailyRolled += OnDailyRolled;
            game.DailyTaskDone += OnDailyTaskDone;
            game.QuestStepDone += OnQuestStepDone;
            game.QuestCompleted += OnQuestCompleted;
            game.GearSetWorn += OnGearSetWorn;
            game.ReaperCame += OnReaperCame;
            dailyWindow = new DailyWindow(game, toasts);
            graphsWindow = new GraphsWindow(game);
            windowHost.Add(dailyWindow.Root);
            windowHost.Add(graphsWindow.Root);
            foodWindow = new FoodWindow(game);
            gearWindow = new GearWindow(game, toasts);
            windowHost.Add(foodWindow.Root);
            windowHost.Add(gearWindow.Root);
            Select(DefaultSelection());
            var warning = runner.Profiles.LoadWarning;
            if (warning != null) { runner.Profiles.LoadWarning = null; toasts.Show(warning, "toast-danger", null, null, 10f); }
        }

        string DefaultSelection()
        {
            var a = game.State.CurrentAction;
            if (a != null && a.Kind == ActionSave.KindCombat) return CombatKey;
            if (a != null && a.Kind == ActionSave.KindSkill) return a.SkillId;
            return game.Content.SkillList.Count > 0 ? game.Content.SkillList[0].Id : BankKey;
        }

        void BuildSidebar()
        {
            navItems.Clear();
            navByKey.Clear();
            var list = carousel.Content;
            list.Clear();
            skillsSheet.Content.Clear();
            moreSheet.Content.Clear();
            skillsSheet.Close();
            moreSheet.Close();
            menuWindow.Close();
            if (game == null) return;
            if (game.Content.SkillList.Count > 0) Art.Set(skillsTabIcon, Art.Skill(game.Content.SkillList[0].Id));
            AddNav(list, BankKey, null, "Bank");
            AddNav(list, ShopKey, null, "Shop");
            AddNav(list, ExchangeKey, null, "Exchange");
            AddNav(list, QueueKey, null, "Queue");
            AddNav(list, CombatKey, null, "Combat");
            Section(list, "Gathering", SkillKind.Gathering);
            Section(list, "Processing", SkillKind.Processing);
            Section(list, "Combat skills", SkillKind.Combat);
            Section(list, "Quests", SkillKind.Quest);
            var coll = NavGroup(list, "Collection", "nav.collection");
            AddNav(coll, PetsKey, null, "Pets");
            AddNav(coll, CompletionKey, null, "Completion log");
            AddNav(coll, AchievementsKey, null, "Achievements");
            AddNav(coll, StatsKey, null, "Statistics");
            AddNav(coll, WikiKey, null, "Wiki");
            AddNav(coll, AppearanceKey, null, "Appearance");
            AddNav(coll, SettingsKey, null, "Settings");

            // Portrait sheets: the same entries as tiles (Combat, Bank and Shop are tabs of their own).
            foreach (var kind in new[] { SkillKind.Gathering, SkillKind.Processing, SkillKind.Combat, SkillKind.Quest })
            {
                VisualElement grid = null;
                foreach (var sk in game.Content.SkillList)
                {
                    if (sk.Kind != kind) continue;
                    if (grid == null)
                    {
                        grid = Ui.Div("nav-grid");
                        NavGroup(skillsSheet.Content, KindTitle(kind), "nav." + kind).Add(grid);
                    }
                    AddTile(grid, skillsSheet, sk.Id, sk.Id, sk.Name);
                }
            }
            var moreGrid = Ui.Div("nav-grid");
            moreSheet.Content.Add(moreGrid);
            AddTile(moreGrid, moreSheet, ExchangeKey, null, "Exchange");
            AddTile(moreGrid, moreSheet, QueueKey, null, "Queue");
            AddTile(moreGrid, moreSheet, PetsKey, null, "Pets");
            AddTile(moreGrid, moreSheet, CompletionKey, null, "Completion");
            AddTile(moreGrid, moreSheet, AchievementsKey, null, "Achievements");
            AddTile(moreGrid, moreSheet, StatsKey, null, "Statistics");
            AddTile(moreGrid, moreSheet, WikiKey, null, "Wiki");
            AddTile(moreGrid, moreSheet, AppearanceKey, null, "Appearance");
            AddTile(moreGrid, moreSheet, SettingsKey, null, "Settings");
        }

        static string KindTitle(SkillKind kind)
        {
            return kind == SkillKind.Gathering ? "Gathering" : kind == SkillKind.Processing ? "Processing"
                : kind == SkillKind.Combat ? "Combat skills" : "Quests";
        }

        /// <summary>A sheet tile (portrait): icon, name, level and XP bar. Shares <see cref="NavItem"/> with the sidebar,
        /// so Refresh keeps both up to date.</summary>
        void AddTile(VisualElement grid, Window sheet, string key, string skillId, string label)
        {
            var item = new NavItem { Key = key, SkillId = skillId, Root = Ui.Div("nav-tile"), Level = Ui.Text("", "nav-level") };
            navItems.Add(item);
            item.Root.Add(Art.Sprite(Art.Skill(skillId ?? key.Substring(1)), Art.Px1, label, "nav-icon"));
            item.Root.Add(Ui.Text(label, "nav-label"));
            item.Root.Add(item.Level);
            if (skillId != null)
            {
                item.Xp = new Bar("bar-thin");
                item.Xp.SetColor(Theme.Skill(skillId));
                item.Root.Add(item.Xp);
            }
            item.Root.RegisterCallback<ClickEvent>(e => { sheet.Close(); Select(key); });
            grid.Add(item.Root);
        }

        void Section(VisualElement list, string title, SkillKind kind)
        {
            VisualElement body = null;
            foreach (var s in game.Content.SkillList)
            {
                if (s.Kind != kind) continue;
                if (body == null) body = NavGroup(list, title, "nav." + kind);
                AddNav(body, s.Id, s.Id, s.Name);
            }
        }

        /// <summary>A sidebar/sheet section whose title folds it (open until toggled; saved per key, shared by the
        /// sidebar and the portrait sheet). Returns the body to add entries to.</summary>
        static VisualElement NavGroup(VisualElement parent, string title, string key)
        {
            var group = Ui.Div("nav-group");
            var head = Ui.Div("nav-group-head");
            head.Add(Ui.Text("▸", "nav-group-caret"));
            head.Add(Ui.Text(title, "nav-section"));
            HoverCard.Hint(head, "Show or hide " + title);
            var body = Ui.Div("nav-group-body");
            group.Add(head);
            group.Add(body);
            parent.Add(group);
            Ui.Fold(group, head, key, true);
            return body;
        }

        void AddNav(VisualElement list, string key, string skillId, string label)
        {
            var item = new NavItem { Key = key, SkillId = skillId, Root = Ui.Div("nav-item"), Level = Ui.Text("", "nav-level") };
            navByKey[key] = item;
            navItems.Add(item);
            var col = Ui.Div("nav-col");
            var row = Ui.Div("row");
            row.Add(Ui.Text(label, "nav-label"));
            row.Add(item.Level);
            col.Add(row);
            if (skillId != null)
            {
                item.Xp = new Bar("bar-thin");
                item.Xp.SetColor(Theme.Skill(skillId));
                col.Add(item.Xp);
            }
            item.Root.Add(Art.Sprite(Art.Skill(skillId ?? key.Substring(1)), Art.Px1, label, "nav-icon"));
            item.Root.Add(col);
            if (skillId != null) HoverCard.Attach(item.Root, WikiKind.Skill, skillId);
            item.Root.RegisterCallback<ClickEvent>(e => Select(key)); // the carousel swallows the click that ends a drag
            list.Add(item.Root);
        }

        void Select(string key)
        {
            Panel p;
            if (!panels.TryGetValue(key, out p))
            {
                if (key == BankKey) p = new BankPanel(game, toasts, id => OpenWiki(WikiKind.Item, id));
                else if (key == CombatKey) p = new CombatPanel(game, toasts, sl => { if (gearWindow == null) return; OpenOnly(gearWindow); gearWindow.Show(GearSets.Combat, sl); });
                else if (key == ShopKey) p = new ShopPanel(game, toasts);
                else if (key == ExchangeKey) p = new ExchangePanel(game, toasts);
                else if (key == PetsKey) p = new PetsPanel(game);
                else if (key == CompletionKey) p = new CompletionPanel(game);
                else if (key == StatsKey) p = new StatisticsPanel(game);
                else if (key == WikiKey) p = new WikiPanel(game);
                else if (key == QueueKey) p = new QueuePanel(game);
                else if (key == AchievementsKey) p = new AchievementsPanel(game);
                else if (key == SettingsKey) p = new SettingsPanel(runner, toasts);
                else if (key == AppearanceKey) p = new AppearancePanel(game, toasts);
                else if (key == SkillIds.Questing) p = new QuestsPanel(game, toasts, Select, () => Select(CombatKey));
                else p = new SkillPanel(game, game.Content.Skill(key), toasts);
                panels[key] = p;
                p.SetPortrait(portrait);
            }
            if (shown != null && shown != p) shown.OnHide();
            if (shown != null) shown.Root.RemoveFromHierarchy();
            shown = p;
            content.Add(p.Root);
            p.OnShow();
            foreach (var n in navItems) n.SetClass("selected", n.Key == key);
            // The Skills tab shows the last skill opened.
            if (game.Content.Skill(key) != null) Art.Set(skillsTabIcon, Art.Skill(key));
            foreach (var t in tabs) t.Value.EnableInClassList("selected", t.Key == TabOf(key));
        }

        /// <summary>The bottom tab (portrait) a panel belongs to.</summary>
        string TabOf(string key)
        {
            if (key == CombatKey || key == BankKey || key == ShopKey) return key;
            return game != null && game.Content.Skill(key) != null ? SkillsTab : MoreTab;
        }

        /// <summary>Portrait moves the search, top icons and profile box into the ☰ menu; landscape puts them back
        /// at the end of the top bar (where they were built).</summary>
        public override void SetPortrait(bool on)
        {
            portrait = on;
            if (shownCoins >= 0) { long c = shownCoins; shownCoins = -1; RefreshCoins(c); } // re-format, no pop
            foreach (var p in panels.Values) p.SetPortrait(on);
            var host = on ? menuWindow.Content : topbar;
            host.Add(searchBox);
            host.Add(topIcons);
            host.Add(whoBox);
            if (!on) { menuWindow.Close(); skillsSheet.Close(); moreSheet.Close(); }
        }

        // ---------------- Events -> toasts ----------------

        void OnLevelUp(string skillId, int level)
        {
            if (game.IsSimulating || !Settings.LevelToasts) return;
            var skill = game.Content.Skill(skillId);
            toasts.ShowLevelUp(skill.Name, Art.Skill(skillId), Theme.Skill(skillId), level,
                (float)XpTable.ProgressToNext(game.State.Skill(skillId).Xp));
            if (CombatStyle.IsStyle(skillId) && Talents.PointsEarned(level) > Talents.PointsEarned(level - 1))
                toasts.Show("New " + skill.Name + " skill point: open " + skill.Name + " in the sidebar", "toast-info", null, Art.Skill(skillId));
        }

        /// <summary>A skill's gear set went on (starting an action): only worth a toast when pieces were missing.</summary>
        void OnGearSetWorn(string key, List<string> missing)
        {
            if (game.IsSimulating || missing.Count == 0) return;
            toasts.Show(GearSets.Name(game.Content, key) + " gear: " + GearWindow.MissingText(game, missing), "toast-danger", null, Art.Skill("gear"));
        }

        void OnMasteryLevelUp(string skillId, string nodeId, int level)
        {
            if (game.IsSimulating) return;
            var node = game.Content.Node(skillId, nodeId);
            if (Mastery.WorthAnnouncing(level))
                toasts.Show((node != null ? node.Name : nodeId) + " mastery " + level, "toast-mastery", Theme.Skill(skillId));
        }

        void OnActionChanged(string stopReason)
        {
            if (game.IsSimulating || stopReason == null) return;
            toasts.Show(stopReason, "toast-danger");
        }

        void OnReaperCame(ReaperVisit visit)
        {
            if (game.IsSimulating || visit != ReaperVisit.Mark) return; // he waits: Refresh opens his popup
            toasts.Show(ReaperUi.EmptyPocketsLine + " " + ReaperUi.MarkText(), "toast-danger", null, Art.Character("reaper"), 8f);
        }

        /// <summary>Once he waits, open his popup by itself: after the welcome-back report and the keep doors.</summary>
        void RefreshReaper()
        {
            if (!Reaper.Awaits(game.State)) { reaperOpened = false; return; }
            if (reaperOpened || runner.PendingOfflineReport != null || Transitions.Busy) return;
            reaperOpened = true;
            ReaperUi.Open(Root, game, toasts);
        }

        void OnOvertimeEnded(string skillId)
        {
            if (game.IsSimulating) return;
            toasts.Show(game.Content.Skill(skillId).Name + " overtime is over. Book more in the Shop", "toast-info", null, Art.Skill(skillId));
        }

        void OnPetFound(PetDef pet)
        {
            if (game.IsSimulating) return; // the welcome-back window announces offline pets
            toasts.Show("New pet! " + pet.Name + " joined you", "toast-pet", null, Art.Load("Pets", pet.Id), 8f);
        }

        void OnWishOrbFound(ItemDef orb)
        {
            if (game.IsSimulating) return; // the welcome-back window lists it with the other loot
            int held = 0;
            foreach (var o in game.Content.WishOrbList) if (game.State.Bank.Count(o.Id) > 0) held++;
            toasts.Show("Wish orb! " + orb.Name + " (" + held + "/7)", "toast-pet", null, Art.Item(orb.Id), 8f);
        }

        void OnAreaOpened(AreaDef area)
        {
            if (game.IsSimulating) return; // the route map shows it when you look
            var first = area.MonsterIds.Count > 0 ? Art.Monster(area.MonsterIds[0]) : null;
            toasts.Show("New area: " + area.Name + ", " + area.Leagues + " league" + (area.Leagues == 1 ? "" : "s") + " from town", "toast-info", null, first, 6f);
        }

        void OnRankClaimed(string skillId, RankDef rank)
        {
            if (game.IsSimulating) return;
            var skill = game.Content.Skill(skillId);
            var tex = rank.WorkplaceId != null ? Art.Item(rank.WorkplaceId) : Art.Skill(skillId);
            toasts.Show("You are now a " + rank.Name + " (" + skill.Name + ")", "toast-level", null, tex, 6f);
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

        void RefreshCoins(long coins)
        {
            if (coins == shownCoins && shownFormat == Format.Version) return;
            if (shownFormat != Format.Version) { shownFormat = Format.Version; shownCoins = -1; } // "Full numbers" flipped: no pop
            long delta = shownCoins < 0 ? 0 : coins - shownCoins;
            shownCoins = coins;
            // Portrait: compact (12.3K) so a big purse never squeezes the action name out of the one-row top bar.
            Ui.SetText(coinText, portrait ? Format.Compact(coins) : Format.Whole(coins));
            if (delta == 0) return;
            var pop = Ui.Text((delta > 0 ? "+" : "-") + Format.Compact(System.Math.Abs(delta)), "coin-pop", delta > 0 ? "coin-gain" : "coin-spend");
            Ui.FloatUp(coinBox, pop, "coin-pop-rise", 1.1f);
            Ui.Pulse(coinBox, "pulse", 0.2f);
        }

        int affordable, affordableFrame = -1;

        /// <summary>Upgrades the player can buy right now (sidebar hint), counted twice a second.</summary>
        int AffordableCount()
        {
            if (affordableFrame >= 0 && Time.frameCount - affordableFrame < 30) return affordable;
            affordableFrame = Time.frameCount;
            affordable = 0;
            foreach (var u in game.Content.UpgradeList) if (game.IsNewInShop(u.Id)) affordable++;
            return affordable;
        }

        void OnAchievement(AchievementDef a)
        {
            if (game.IsSimulating) return; // the welcome-back window lists offline ones
            achievementFx.Play(a);
        }

        /// <summary>The sidebar's Achievements item, for the unlock animation (null on the profile picker).</summary>
        VisualElement AchievementsNavItem()
        {
            NavItem item;
            if (portrait) return tabs[MoreTab]; // the sidebar is hidden: fly to the More tab
            return navByKey.TryGetValue(AchievementsKey, out item) && item.Root.panel != null ? item.Root : null;
        }

        void OnDailyRolled()
        {
            if (game.IsSimulating) return; // the badge shows it
            var d = game.State.Daily;
            toasts.Show("New daily tasks!" + (d.Streak > 1 ? "  Day " + d.Streak + " streak" : ""), "toast-level", null, Art.Skill("daily"), 5f);
        }

        void OnDailyTaskDone(DailyTask t)
        {
            if (game.IsSimulating) return; // the badge shows it
            toasts.Show("Daily task done: " + t.Describe(game.Content) + ". Claim it!", "toast-level", null, Art.Skill("daily"), 5f);
            Ui.Pulse(dailyButton, "pulse", 0.3f);
        }

        void OnQuestStepDone(QuestDef q, QuestStep step)
        {
            // Offline: the welcome-back window says why the action stopped. Talk, hand-in and choice steps are the
            // player's own clicks, so only idle steps (node, boss) toast; the last step's toast is the completion one.
            if (game.IsSimulating || Quests.IsDone(game.State, q.Id)) return;
            if (step.Kind != QuestStepKind.Node && step.Kind != QuestStepKind.Boss) return;
            toasts.Show(q.Name + ": " + step.Objective + " done. Open Quests to go on", "toast-level", null, Art.Skill(SkillIds.Questing), 6f);
        }

        void OnQuestCompleted(QuestDef q)
        {
            if (game.IsSimulating) return;
            toasts.Show("Quest complete: " + q.Name + "!", "toast-pet", null, Art.Load("Quests", q.Id), 8f);
        }

        void OnQueueMessage(string msg)
        {
            if (game.IsSimulating || !Settings.QueueToasts) return;
            toasts.Show(msg, "toast-info", null, Art.Skill("queue"), 2.5f);
        }

        void ClickAction()
        {
            if (game == null || game.IsIdle) return;
            game.ActiveClick();
            Ui.Pulse(actionBox, "pulse");
        }

        // ---------------- Per frame ----------------

        public override void Refresh()
        {
            achievementFx.Tick();
            var lane = shown as IGainLane;
            // Landscape: the Gains tray (in the sidebar, or wherever it was dragged). Portrait has no sidebar, so the
            // corner from Settings; a panel's lane is the right side there, and every corner lands on the panel, so use it.
            gainFeed.Dock(!portrait ? gainTray.Body : lane != null ? lane.GainLane : null);
            gainFeed.MaxShown = portrait ? GainFeed.CornerRows : GainTray.RowsNow;
            gainTray.Refresh(portrait, gainFeed.Shown);
            gainFeed.Avoid(toasts.Root, Time.unscaledDeltaTime); // sits on top of the toasts, rising and falling with them
            if (game == null) return;
            var st = game.State;
            Ui.SetText(profileName, st.ProfileName);
            int total = st.TotalLevel(game.Content);
            if (new Stamp().Add(total).Changed(ref totalStamp)) Ui.SetText(totalLevel, "Total level " + total);
            // Offline catch-up runs between frames: its coins aren't a live gain, so no "+N" pop for them.
            if (runner.CatchUps != seenCatchUps) { seenCatchUps = runner.CatchUps; shownCoins = -1; }
            RefreshCoins(st.Coins);
            RefreshTotems(st);
            RefreshReaper();
            if (runner.SaveError != shownSaveError)
            {
                shownSaveError = runner.SaveError;
                if (shownSaveError != null) toasts.Show("Couldn't save: " + shownSaveError + ". Trying again shortly.", "toast-danger", null, null, 10f);
            }
            int claim = Dailies.Claimable(st);
            if (claim != lastClaim)
            {
                lastClaim = claim;
                Ui.SetText(dailyBadge, claim > 0 ? claim.ToString() : "");
                Ui.Show(dailyBadge, claim > 0);
                dailyButton.EnableInClassList("has-claim", claim > 0);
                Ui.SetText(menuBadge, claim > 0 ? claim.ToString() : "");
                Ui.Show(menuBadge, claim > 0);
            }
            if (dailyWindow != null) dailyWindow.Refresh();
            if (graphsWindow != null) graphsWindow.Refresh();
            if (foodWindow != null) foodWindow.Refresh();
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
                Ui.SetText(actionText, "Idle: pick something to do");
                actionBar.Set(0);
                Art.Set(actionIcon, null);
            }
            else
            {
                if (action != shownAction) Ui.SetText(actionText, action.Describe);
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
            foreach (var n in navItems)
            {
                bool active = false;
                if (n.SkillId != null)
                {
                    var ss = st.Skill(n.SkillId);
                    int lvl = ss.Level;
                    if (n.Changed(lvl)) n.SetLevel(lvl.ToString());
                    n.SetXp(XpTable.ProgressToNext(ss.Xp));
                    active = skillAction != null && (skillAction.Skill.Id == n.SkillId
                        || n.SkillId == SkillIds.Questing && skillAction.Node.QuestId != null);
                }
                else if (n.Key == BankKey) { int d = st.Bank.DistinctItems; if (n.Changed(d)) n.SetLevel(d.ToString()); }
                else if (n.Key == ShopKey)
                {
                    int a = AffordableCount();
                    if (n.Changed(a))
                    {
                        n.SetLevel(a > 0 ? a + " new" : "");
                        Ui.SetText(shopBadge, a > 0 ? a.ToString() : "");
                        Ui.Show(shopBadge, a > 0);
                    }
                }
                else if (n.Key == AchievementsKey) { int a = st.Achievements.Count; if (n.Changed(a)) n.SetLevel(a + "/" + game.Content.AchievementList.Count); }
                else if (n.Key == QueueKey)
                {
                    int waiting = st.QueueActive != null ? -1 : st.Queue.Count;
                    if (n.Changed(waiting)) n.SetLevel(waiting < 0 ? "running" : waiting > 0 ? waiting + " waiting" : "");
                }
                else if (n.Key == PetsKey) { int p = st.Pets.Count; if (n.Changed(p)) n.SetLevel(p + "/" + game.Content.PetList.Count); }
                else if (n.Key == CompletionKey && Time.frameCount % 30 == 0)
                {
                    var f = Completion.Of(game.Content, st).Overall.Fraction;
                    if (n.Changed((long)(f * 100))) n.SetLevel(LogUi.Pct(f));
                }
                else if (n.Key == CombatKey)
                {
                    active = action is CombatAction;
                    if (n.Changed(active ? 1 : 0)) n.SetLevel(active ? "fighting" : "");
                }
                n.SetClass("active", active);
            }
            tabs[SkillsTab].EnableInClassList("active", skillAction != null);
            tabs[CombatKey].EnableInClassList("active", action is CombatAction);

            if (shown != null) shown.Refresh();
            toasts.Refresh();
            gainFeed.Refresh();
            modal.Refresh();
            dev.Refresh();
        }
    }
}
