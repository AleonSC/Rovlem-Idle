using System.Collections.Generic;
using UnityEngine.UIElements;
using Lemrov.Util;
using UnityEngine;

namespace Lemrov.Unity.UI
{
    // Navigation: sidebar, portrait tabs, sheets and the ☰ menu.
    public sealed partial class GameScreen : Panel
    {
        /// <summary>One sidebar entry and its elements.</summary>
        sealed class NavItem
        {
            public string Key;
            public string SkillId;
            public string Label;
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

            /// <summary>Skills only: the content colour on the icon tile's edge and the XP bar.</summary>
            public Color? SkillColor;
            /// <summary>Skills only: the tile behind the icon.</summary>
            public VisualElement Tile;
            /// <summary>Skills in the sidebar: the name's row, the rule at its right and the level's column past that.</summary>
            public VisualElement Row, LvRule, Lv;

            /// <summary>The level goes past its rule, or (cards of a bottom skill bar) in the name's row.</summary>
            public void PlaceLevel(bool inRow)
            {
                if (Lv == null) return;
                if (inRow) Row.Add(Lv);
                else Root.Insert(Root.IndexOf(LvRule) + 1, Lv);
            }

            bool maxed;

            /// <summary>Paints the skill colour on the tile's edge and the XP bar. A maxed skill drops it for the gold
            /// of ".maxed" in USS. The level number stays gold (USS), selected or not.</summary>
            public void Paint()
            {
                if (!SkillColor.HasValue) return;
                var c = SkillColor.Value;
                Root.EnableInClassList("maxed", maxed);
                if (maxed) { Xp.ClearColor(); Border(Tile, StyleKeyword.Null); }
                else { Xp.SetColor(c); Border(Tile, c); }
            }

            public void SetMaxed(bool on) { if (on == maxed) return; maxed = on; Paint(); }
            public void SetSelected(bool on) { SetClass("selected", on); }

            static void Border(VisualElement e, StyleColor c)
            {
                e.style.borderTopColor = c; e.style.borderBottomColor = c; e.style.borderLeftColor = c; e.style.borderRightColor = c;
            }
        }

        /// <summary>A bottom tab (portrait): icon over label. Returns the icon element (the More tab has none: its dots go in it).</summary>
        VisualElement Tab(VisualElement bar, string key, Texture2D icon, string label, System.Action onClick)
        {
            var t = Ui.Div("tab-item");
            var art = icon != null ? Art.Sprite(icon, 0, label, "tab-icon") : Ui.Div("tab-icon", "more-icon");
            t.Add(art);
            t.Add(Ui.Text(label.ToUpperInvariant(), "tab-label")); // letter-spaced caps
            t.Add(NewDot()); // only the Skills tab is ever ".fresh"
            Ui.OnClick(t, e =>
            {
                if (game == null) return;
                // The ☰ menu and More dropdowns leave the tab bar uncovered: another tab closes them.
                menuWindow.Close();
                if (key != MoreTab) moreSheet.Close();
                onClick();
            });
            tabs[key] = t;
            bar.Add(t);
            return art;
        }

        /// <summary>The ☰ menu (portrait): a dropdown hanging from the ☰ button. <see cref="SetPortrait"/> moves the
        /// right-hand top icons, Appearance and the profile box into it.</summary>
        sealed class MenuWindow : Window
        {
            public MenuWindow() : base("settings", "Menu", "menu-window") { Dropdown(this, "drop-down"); }
            public VisualElement Content { get { return Body; } }
            public override void Refresh() { }
        }

        /// <summary>The Skills or More sheet (portrait): a dropdown of tiles rising from its tab, filled by
        /// <see cref="BuildSidebar"/>.</summary>
        sealed class NavSheet : Window
        {
            public NavSheet(string title, string cls, bool dropUp = false) : base("settings", title, cls)
            {
                if (dropUp) Dropdown(this, "drop-up");
            }
            public VisualElement Content { get { return Body; } }
            public override void Refresh() { }
        }

        /// <summary>Turns a window into a dropdown anchored to its button (USS: no head, a pointer toward the button,
        /// the top bar or tab bar left uncovered). <paramref name="dir"/> is "drop-down" (from the top bar) or "drop-up".</summary>
        static void Dropdown(Window w, string dir)
        {
            w.Root.AddToClassList("dropdown-layer");
            w.Root.AddToClassList(dir);
            w.Card.AddToClassList("dropdown");
            var pointer = Ui.Div("dropdown-pointer");
            pointer.pickingMode = PickingMode.Ignore;
            w.Card.Add(pointer);
        }

        string DefaultSelection()
        {
            var a = game.State.CurrentAction;
            if (a != null && a.Kind == ActionSave.KindCombat && Reached(CombatKey)) return CombatKey;
            if (a != null && a.Kind == ActionSave.KindSkill && Reached(a.SkillId)) return a.SkillId;
            foreach (var sk in game.Content.SkillList) if (Reached(sk.Id)) return sk.Id; // the first the tutorial has opened
            return BankKey;
        }

        void BuildSidebar()
        {
            navItems.Clear();
            navByKey.Clear();
            var list = carousel.Content;
            list.Clear();
            sections.Clear();
            navTabs.Clear();
            picked = null;
            reveal = null;
            skillsSheet.Content.Clear();
            moreSheet.Content.Clear();
            skillsSheet.Close();
            moreSheet.Close();
            menuWindow.Close();
            if (game == null) return;
            if (game.Content.SkillList.Count > 0) Art.Set(skillsTabIcon, Art.Skill(game.Content.SkillList[0].Id));
            // "Activity" was "Town": the fold key stays so saved folds carry over. The queue is a button over the list.
            var activity = AddSection("Activity", "nav.town");
            AddNav(activity, BankKey, null, "Bank");
            AddNav(activity, ShopKey, null, "Shop");
            AddNav(activity, DailyKey, null, "Daily tasks"); // once the tutorial is over (Tutorial.Reached)
            AddNav(activity, TradingKey, null, "Trading Post"); // once its site on the Cartography map is explored (Tutorial.Reached)
            AddNav(activity, HomeKey, null, "Home"); // once the Abandoned Shack is found (Tutorial.Reached)
            AddNav(activity, HallKey, null, "Reaper's Hall"); // once Beyond the Tear is done (Tutorial.Reached)
            // Combat: the fight panel, then the combat skills.
            var combat = AddSection("Combat", "nav." + NavKey("Combat"));
            AddNav(combat, CombatKey, null, "Combat");
            foreach (var g in NavSections) Section(g, g == "Combat" ? combat : null);
            var coll = AddSection("Collection", "nav.collection");
            AddNav(coll, AchievementsKey, null, "Achievements");
            AddNav(coll, PetsKey, null, "Pets");
            AddNav(coll, CompletionKey, null, "Completion log");
            AddNav(coll, StatsKey, null, "Statistics");
            AddNav(coll, WikiKey, null, "Wiki");
            // While the tutorial runs: what's hidden comes later (RefreshReach).
            moreSoon = Ui.Text("More opens as you play", "nav-more-soon");
            list.Add(moreSoon);
            // Appearance and Settings live in the profile menu atop the sidebar (BuildProfileBox).

            // Portrait sheets: the same entries as tiles (Combat, Bank and Shop are tabs of their own).
            foreach (var g in NavSections)
            {
                VisualElement grid = null;
                foreach (var sk in game.Content.SkillList)
                {
                    if (NavSectionOf(sk) != g) continue;
                    if (grid == null)
                    {
                        grid = Ui.Div("nav-grid");
                        NavGroup(skillsSheet.Content, g, "nav." + NavKey(g)).Add(grid);
                    }
                    AddTile(grid, skillsSheet, sk.Id, sk.Id, sk.Name);
                }
            }
            var moreGrid = Ui.Div("nav-grid");
            moreSheet.Content.Add(moreGrid);
            // Appearance, Settings, Achievements, Pets and Completion are in the ☰ menu; Statistics and the wiki are
            // top-bar buttons.
            AddTile(moreGrid, moreSheet, QueueKey, null, "Queue");
            AddTile(moreGrid, moreSheet, DailyKey, null, "Daily tasks");
            AddTile(moreGrid, moreSheet, HomeKey, null, "Home"); // once the Abandoned Shack is found
            reachTiles.Clear();
            reachTiles.Add(new KeyValuePair<string, VisualElement>(Tutorial.Potions, WindowTile(moreGrid, "herblore", "Potions", () => potionWindow)));
            reachTiles.Add(new KeyValuePair<string, VisualElement>(Tutorial.Gear, ActionTile(moreGrid, "gear", "Gear", OpenGear)));
            reachTiles.Add(new KeyValuePair<string, VisualElement>(Tutorial.Trading, ActionTile(moreGrid, "trading", "Trading Post", () => { moreSheet.Close(); Select(TradingKey); })));
            reachTiles.Add(new KeyValuePair<string, VisualElement>(Tutorial.Hall, ActionTile(moreGrid, "hall", "Reaper's Hall", () => { moreSheet.Close(); Select(HallKey); })));
            // A box that enlarges part of the screen (Fx/Magnifier). The More sheet is portrait only, phone or desktop.
            magnifierTile = ActionTile(moreGrid, "magnifier", "Magnifier", () => { moreSheet.Close(); Magnifier.Toggle(); });
            UpdateNavHints();
            RefreshBarLook();
        }

        /// <summary>Collapsed, the sidebar shows only icons: entries without a wiki card (Bank, Shop...) get their
        /// name as a hint. Open, the label is visible, so no hint.</summary>
        void UpdateNavHints()
        {
            bool collapsed = sidebar.ClassListContains("collapsed");
            foreach (var n in navByKey.Values)
                if (n.SkillId == null) HoverCard.Hint(n.Root, collapsed ? n.Label : null);
        }

        /// <summary>A More tile that opens a window (Food, Gear) instead of a panel.</summary>
        VisualElement WindowTile(VisualElement grid, string iconId, string label, System.Func<Window> window)
        {
            return ActionTile(grid, iconId, label, () => OpenOnly(window()));
        }

        /// <summary>A More tile that runs an action instead of opening a panel.</summary>
        static VisualElement ActionTile(VisualElement grid, string iconId, string label, System.Action onClick)
        {
            var tile = Ui.Div("nav-tile");
            tile.Add(Art.Sprite(Art.Skill(iconId), Art.Px1, label, "nav-icon"));
            tile.Add(Ui.Text(label, "nav-label"));
            tile.Add(Ui.Text("", "nav-level"));
            Ui.OnClick(tile, e => onClick());
            grid.Add(tile);
            return tile;
        }

        /// <summary>Skill sections of the sidebar and the portrait sheet, in order. Display only: Cartography and Sailing
        /// are gathering skills in the rules but sit under Exploration with Questing.</summary>
        static readonly string[] NavSections = { "Combat", "Exploration", "Gathering", "Processing" };

        static string NavSectionOf(SkillDef sk)
        {
            if (sk.Kind == SkillKind.Quest || sk.Id == Cartography.SkillId || sk.Id == Cartography.SeaSkillId) return "Exploration";
            return sk.Kind == SkillKind.Gathering ? "Gathering" : sk.Kind == SkillKind.Processing ? "Processing" : "Combat";
        }

        /// <summary>Fold key per section; the old kind keys stay so saved folds carry over.</summary>
        static string NavKey(string section)
        {
            return section == "Gathering" ? SkillKind.Gathering.ToString() : section == "Processing" ? SkillKind.Processing.ToString()
                : section == "Combat" ? SkillKind.Combat.ToString() : section;
        }

        /// <summary>A sheet tile (portrait): icon, name, level and XP bar. Shares <see cref="NavItem"/> with the sidebar,
        /// so Refresh keeps both up to date.</summary>
        void AddTile(VisualElement grid, Window sheet, string key, string skillId, string label)
        {
            var item = new NavItem { Key = key, SkillId = skillId, Label = label, Root = Ui.Div("nav-tile"), Level = Ui.Text("", "nav-level") };
            navItems.Add(item);
            item.Root.Add(Art.Sprite(Art.Skill(skillId ?? key.Substring(1)), Art.Px1, label, "nav-icon"));
            item.Root.Add(Ui.Text(label, "nav-label"));
            item.Root.Add(item.Level);
            if (skillId != null)
            {
                item.Xp = new Bar("bar-thin").Ease();
                item.Xp.SetColor(Theme.Skill(skillId));
                item.Root.Add(item.Xp);
            }
            if (skillId != null) item.Root.Add(NewDot());
            Ui.OnClick(item.Root, e => { sheet.Close(); Select(key); });
            grid.Add(item.Root);
        }

        /// <summary>The gold ◆ on a skill's nav entry, shown while a level-up's new node is unseen (".fresh").</summary>
        static VisualElement NewDot()
        {
            var d = Ui.Div("nav-new-dot");
            d.pickingMode = PickingMode.Ignore;
            return d;
        }

        /// <summary>A skill section; <paramref name="section"/> is one already made (Combat, under its fight panel) or null.</summary>
        void Section(string title, BarSection section)
        {
            foreach (var s in game.Content.SkillList)
            {
                if (NavSectionOf(s) != title) continue;
                if (section == null) section = AddSection(title, "nav." + NavKey(title));
                AddNav(section, s.Id, s.Id, s.Name);
            }
        }

        /// <summary>A sidebar/sheet section whose title folds it (open until toggled; saved per key, shared by the
        /// sidebar and the portrait sheet): a chevron, then a banner section title (gold caps, fading rule). Returns
        /// the body to add entries to.</summary>
        static VisualElement NavGroup(VisualElement parent, string title, string key)
        {
            var group = Ui.Div("nav-group");
            var head = Banner.Section(title, null, "nav-group-head");
            head[0].AddToClassList("nav-section");
            var caret = Ui.Div("nav-group-caret"); // turns down while open (USS)
            Art.Set(caret, Art.Load("Ui", "chevron_right"));
            head.Insert(0, caret);
            HoverCard.Hint(head, "Show or hide " + title);
            var body = Ui.Div("nav-group-body");
            group.Add(head);
            group.Add(body);
            parent.Add(group);
            Ui.Fold(group, head, key, true);
            return body;
        }

        void AddNav(BarSection section, string key, string skillId, string label)
        {
            var item = new NavItem { Key = key, SkillId = skillId, Label = label, Root = Ui.Div("nav-item"), Level = Ui.Text("", "nav-level") };
            navByKey[key] = item;
            navItems.Add(item);
            var col = Ui.Div("nav-col");
            var row = Ui.Div("row");
            row.Add(Ui.Text(label, "nav-label"));
            // Skills put the level in its own fixed column (below); the rest a plain dim chip ("214", "3 new", "running").
            if (skillId == null) row.Add(item.Level);
            col.Add(row);
            // The icon sits on a tile: edged in the skill's colour (Paint), plain for the rest.
            item.Tile = Ui.Div("nav-icon-tile");
            item.Tile.Add(Art.Sprite(Art.Skill(skillId ?? key.Substring(1)), 0, label, "nav-icon"));
            // A skill not learned yet (Construction before the Abandoned Shack): a padlock on the tile, "Found on the map" under the name.
            var lockIcon = Art.Sprite(Art.Load("Ui", "lock"), 0, "Locked", "nav-lock");
            lockIcon.pickingMode = PickingMode.Ignore;
            item.Tile.Add(lockIcon);
            if (skillId != null)
            {
                item.Xp = new Bar("bar-thin").Ease();
                col.Add(item.Xp);
                col.Add(Ui.Text("Found on the map", "nav-lock-hint"));
                item.Level.AddToClassList("nav-lv-num");
                item.Root.AddToClassList("nav-skill");
                item.SkillColor = Theme.Skill(skillId);
                item.Paint();
            }
            item.Root.Add(item.Tile);
            item.Root.Add(col);
            if (skillId != null)
            {
                // Past a thin gold rule, a fixed-width column: a small dim "LV" over the bold gold number, so every
                // row's name and bar keep the same width whatever the level.
                item.Row = row;
                item.LvRule = Ui.Div("nav-lv-rule");
                item.Root.Add(item.LvRule);
                var lv = item.Lv = Ui.Div("nav-lv");
                lv.Add(Ui.Text("LV", "nav-lv-caps"));
                lv.Add(item.Level);
                item.Root.Add(lv);
                item.Root.Add(NewDot());
                item.PlaceLevel(BarAtBottom);
            }
            if (skillId != null) HoverCard.Attach(item.Root, WikiKind.Skill, skillId);
            Ui.OnClick(item.Root, e => Select(key)); // the carousel swallows the click that ends a drag
            section.Body.Add(item.Root);
            section.Items.Add(item);
        }

        /// <summary>Goes to a page. The wiki and Settings aren't pages: they open over the one you're on, or close if open
        /// (GameScreen.PageWindow).</summary>
        void Select(string key)
        {
            if (IsPageWindow(key)) { TogglePageWindow(key); return; }
            if (PageWindowUp)
            {
                ClosePageWindow();
                if (key == shownKey) return; // the page under it, just as it was
            }
            // Construction before the Abandoned Shack opens on a page that says where to learn it: a dull pat, not a page.
            UiSound.OnPress(key == Home.SkillId && !Shack.Learned(game.State) ? UiSounds.Locked : UiSounds.Nav);
            var p = PanelFor(key);
            freshUnlocks.Remove(key); // its new nodes are seen now
            var old = shown;
            if (old != null && old != p) old.OnHide();
            shown = p;
            shownKey = key;
            if (GearSetOf(key) != null) game.NoteGearSet(key == CombatKey ? game.CombatSet : key); // any combat set opens as the current style's
            SwapPage(old, p);
            var section = SectionOf(key);
            if (section != null) PickSection(section, navByKey[key]); // a bottom skill bar shows the open page's section
            // The Skills tab shows the last skill opened.
            if (game.Content.Skill(key) != null) Art.Set(skillsTabIcon, Art.Skill(key));
            MarkSelected();
        }

        /// <summary>Lights the entries, icons and tab of the page on show, and of the wiki or Settings while open over it.</summary>
        void MarkSelected()
        {
            foreach (var n in navItems) n.SetSelected(n.Key == shownKey || n.Key == overKey);
            queueButton.EnableInClassList("selected", shownKey == QueueKey);
            foreach (var kv in panelIcons) kv.Value.EnableInClassList("selected", kv.Key == shownKey || kv.Key == overKey);
            foreach (var t in tabs) t.Value.EnableInClassList("selected", t.Key == TabOf(shownKey));
        }

        /// <summary>The panel behind a sidebar key, made the first time it's asked for.</summary>
        Panel PanelFor(string key)
        {
            Panel p;
            if (panels.TryGetValue(key, out p)) return p;
            if (key == BankKey) p = new BankPanel(game, toasts, id => OpenWiki(WikiKind.Item, id), OpenGearSet);
            else if (key == CombatKey) p = new CombatPanel(game, toasts, sl => { if (gearWindow == null) return; OpenOnly(gearWindow); gearWindow.Show(game.CombatSet, sl); }, Select);
            else if (key == ShopKey) p = new ShopPanel(game, toasts, shopNews);
            else if (key == PetsKey) p = new PetsPanel(game);
            else if (key == HallKey) p = new ReaperHallPanel(game, toasts);
            else if (key == TradingKey) p = new TradingPostPanel(game, toasts);
            else if (key == CompletionKey) p = new CompletionPanel(game);
            else if (key == StatsKey) p = new StatisticsPanel(game);
            else if (key == WikiKey) p = new WikiPanel(game, GoToNode);
            else if (key == QueueKey) p = new QueuePanel(game);
            else if (key == AchievementsKey) p = new AchievementsPanel(game);
            else if (key == SettingsKey) p = new SettingsPanel(runner, toasts) { TakeTour = StartTour, Close = ClosePageWindow };
            else if (key == AppearanceKey) p = new AppearancePanel(game, toasts);
            else if (key == DailyKey) p = new DailyPanel(game, toasts);
            else if (key == HomeKey) p = new HomePanel(game, toasts, Select);
            else if (key == SkillIds.Questing) p = new QuestsPanel(game, toasts, Select, () => Select(CombatKey));
            else if (key == SkillIds.Slayer) p = new SlayerPanel(game, toasts, () => Select(CombatKey));
            else p = new SkillPanel(game, game.Content.Skill(key), toasts) { Open = Select };
            panels[key] = p;
            p.SetPortrait(portrait);
            return p;
        }

        // A page switch: the page still on screen while the new one gets ready unseen over it (null: none under way).
        Panel leaving;
        int swapFrame, swapTries;
        const int SwapMaxTries = 5;

        /// <summary>Puts <paramref name="p"/> on screen in place of <paramref name="old"/> without showing it half built: art
        /// placed from its page's size (backdrop loops, card blurs, lanes) is only right one layout pass after the page is
        /// added, and loading that art can hold a frame for a while. So the old page stays up while the new one loads and
        /// is laid out over it, unseen; <see cref="FinishSwap"/> shows it on the next frame's Refresh.</summary>
        void SwapPage(Panel old, Panel p)
        {
            if (old == p) // picked again (perhaps still getting ready): it stays where it is
            {
                p.OnShow();
                return;
            }
            if (leaving != null) { ClearSwap(old.Root); old.Root.RemoveFromHierarchy(); old = leaving; } // switched twice in a frame
            if (old == p) // and back to the page still on screen
            {
                leaving = null;
                p.OnShow();
                return;
            }
            var at = old != null ? old.Root.layout : new Rect();
            if (old == null || !(at.width > 0) || !(at.height > 0)) // nothing on screen to hold
            {
                leaving = null;
                if (old != null) old.Root.RemoveFromHierarchy();
                content.Add(p.Root);
                p.OnShow();
                return;
            }
            leaving = old;
            swapFrame = Time.frameCount;
            swapTries = 0;
            var s = p.Root.style; // exactly over the old page, so taking its place moves nothing
            s.position = Position.Absolute;
            s.left = at.x;
            s.top = at.y;
            s.width = at.width;
            s.height = at.height;
            s.opacity = 0f;
            content.Add(p.Root);
            p.OnShow();
            try { p.Refresh(); } catch (System.Exception e) { UiRoot.Report(e); } // builds and loads what it shows, before the layout pass
        }

        /// <summary>After the shown page's Refresh: once that ran on a finished layout, it takes the old page's place.</summary>
        void StepSwap()
        {
            if (leaving == null || Time.frameCount == swapFrame) return;
            if (shown.Root.layout.width > 0 || ++swapTries >= SwapMaxTries) FinishSwap();
        }

        void FinishSwap()
        {
            if (leaving == null) return;
            leaving.Root.RemoveFromHierarchy();
            leaving = null;
            ClearSwap(shown.Root);
        }

        static void ClearSwap(VisualElement root)
        {
            var s = root.style;
            s.position = StyleKeyword.Null;
            s.left = StyleKeyword.Null;
            s.top = StyleKeyword.Null;
            s.width = StyleKeyword.Null;
            s.height = StyleKeyword.Null;
            s.opacity = new StyleFloat(StyleKeyword.Null);
        }

        /// <summary>Atop the sidebar, under the profile: the action queue as a button (icon, "QUEUE", then the time left
        /// and step ("2h 14m · 3/5") while it runs, else the steps waiting), filled from the left as the run goes.
        /// Collapsed, only the icon shows. Portrait keeps the More sheet's Queue tile.</summary>
        VisualElement BuildQueueButton()
        {
            queueButton = Ui.Div("queue-btn");
            queueFill = Ui.Div("queue-btn-fill");
            queueFill.pickingMode = PickingMode.Ignore;
            queueButton.Add(queueFill);
            queueButton.Add(Art.Sprite(Art.Skill("queue"), 0, "Queue", "queue-btn-icon"));
            queueButton.Add(Ui.Text("QUEUE", "queue-btn-label"));
            queueStatus = Ui.Text("", "queue-btn-status");
            queueButton.Add(queueStatus);
            HoverCard.Hint(queueButton, "Action queue");
            Ui.OnClick(queueButton, e => { if (game != null) Select(QueueKey); });
            reachExtras.Add(new KeyValuePair<string, VisualElement>(Tutorial.Queue, queueButton));
            return queueButton;
        }

        /// <summary>Each frame: time left and step while the queue runs (and the fill), else the steps waiting.</summary>
        void RefreshQueueButton(GameState st)
        {
            bool running = st.QueueActive != null;
            Ui.SetText(queueStatus, running ? Format.Duration(game.QueueSecondsPlanned) + " · " + game.QueueStep + "/" + game.QueueSteps
                : st.Queue.Count > 0 ? st.Queue.Count + " waiting" : "");
            queueButton.EnableInClassList("active", running);
            float pct = running ? (float)(100 * game.QueueRunProgress) : 0f;
            if (Mathf.Abs(pct - queueFillPct) >= 0.1f) { queueFillPct = pct; queueFill.style.width = Length.Percent(pct); }
        }

        /// <summary>The bottom tab (portrait) a panel belongs to.</summary>
        string TabOf(string key)
        {
            if (key == CombatKey || key == BankKey || key == ShopKey) return key;
            if (key == StatsKey) return null; // its own top-bar button (portrait), lit instead of a tab
            return game != null && game.Content.Skill(key) != null ? SkillsTab : MoreTab;
        }
    }
}
