using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// F1 dev tool, a banner card over the game (look: the dev tools section of Styles/portrait.uss). Under the plank head, always shown: fast
    /// forward (through the offline catch-up path, GameRunner.DevFastForward) and the infinite-resources toggle.
    /// Three tabs:
    /// Items: spawn any item into your bank. Pick an amount and Add or Remove, filter by category or search, then click
    /// tiles (the amount stays selected). Spawns don't count towards the completion log or statistics (Game.DevGive).
    /// Skills: a −/+ stepper, Max and Reset per skill, and for all of them (Game.DevSetLevel).
    /// Quests (DevPanel.Quests.cs): each quest's status and step, Next step, Finish and Reset.
    /// Shortcuts: one-click cheats in cards (economy, progress, tutorial, danger) and the sidebar carousel's live numbers.
    /// </summary>
    public sealed partial class DevPanel : Panel
    {
        static readonly int[] FastForwardMinutes = { 1, 10, 60, 8 * 60, 24 * 60 };
        static readonly long[] Amounts = { 1, 10, 100, 1000, 10000, 100000, 1000000 };
        static readonly string[] TabNames = { "Items", "Skills", "Quests", "Shortcuts" };

        Game game;
        readonly Toasts toasts;
        readonly Func<string> debugLine;
        TextField search;
        VisualElement amountRow, catRow, grid, skillList;
        Label debugText, itemsNote;
        Button addSeg, removeSeg, infOff, infOn;
        readonly Button[] tabs = new Button[4];
        readonly VisualElement[] views = new VisualElement[4];
        /// <summary>Each skill's level tag and rank line, rebuilt when its level or rank changes.</summary>
        sealed class LevelRow { public string SkillId; public Label Level, Rank; public long Stamp; }
        readonly List<LevelRow> levelRows = new List<LevelRow>();
        /// <summary>The item tiles' count tags, updated in place when the bank changes.</summary>
        sealed class TileCount { public string Id; public bool Pet; public Label Count; public VisualElement Tile; }
        readonly List<TileCount> tileCounts = new List<TileCount>();
        Throttle debugCheck;
        int tab;
        long amount = 100;
        bool removing;
        /// <summary>The filter chips, as in the mockup. Pets lists the pets (not items): a click gives or takes one.</summary>
        static readonly string[] Filters = { "All", "Logs", "Bark", "Ores", "Bars", "Orbs", "Food", "Gear", "Pets" };
        string filter = "All";
        /// <summary>What Mining's nodes give: the Ores chip.</summary>
        HashSet<string> mined;
        string lastSearch = "", lastTyped;
        /// <summary>The tiles need building again (search, amount, filter or tab changed); the bank only moves their counts.</summary>
        bool tilesDirty = true, countsDirty;

        public bool Visible { get; private set; }

        public DevPanel(Toasts toasts, Func<string> debugLine) : base("dev-layer")
        {
            this.toasts = toasts;
            this.debugLine = debugLine;
            var win = Banner.Card("card", "dev-window");

            VisualElement left, right, col;
            var head = Banner.Head(Art.Sprite(Art.Skill("settings"), 0, "Dev tools"), "Dev tools", out left, out right, out col, "window-plank-head", "dev-head");
            left.Add(Banner.Tag("DEV BUILD", "dev-build-tag"));
            right.Add(Banner.Tag("F1", "dim"));
            right.Add(Ui.CloseBtn(() => SetVisible(false), "Close (F1)", "window-close"));
            col.Add(Ui.Text("Testing only. Spawned items don't count toward the completion log or statistics.", "dim", "small", "dev-sub"));
            win.Add(head);
            win.Add(BuildBar());

            var tabRow = Ui.Div("row", "dev-tabs");
            for (int i = 0; i < TabNames.Length; i++)
            {
                int n = i;
                tabs[i] = Ui.Btn(TabNames[i], () => SetTab(n), "tab");
                tabRow.Add(tabs[i]);
            }
            win.Add(tabRow);

            views[0] = BuildItems();
            views[1] = BuildSkillsView();
            views[2] = BuildQuestsView();
            views[3] = BuildShortcuts();
            foreach (var v in views) win.Add(v);

            Root.Add(win);
            MarkAmounts();
            MarkCategory();
            SetTab(0);
            Ui.Show(Root, false);
        }

        /// <summary>Fast forward buttons and the infinite-resources Off/On toggle.</summary>
        VisualElement BuildBar()
        {
            var bar = Ui.Div("row", "dev-bar");
            bar.Add(Art.Sprite(Art.Load("Ui", "icon_time"), 0, "Fast forward", "dev-bar-icon"));
            bar.Add(Ui.Text("FAST FORWARD", "dev-label", "dev-label-gold"));
            foreach (var m in FastForwardMinutes)
            {
                double secs = m * 60.0;
                var b = Ui.Btn("+" + Short(m), () => FastForward(secs), "btn-small", "dev-ff");
                HoverCard.Hint(b, "Simulate " + Format.Duration(secs) + " away, like offline progress (24h cap).");
                bar.Add(b);
            }
            bar.Add(Ui.Text("like offline time · 24h cap", "dim", "small", "dev-bar-note"));
            var inf = Ui.Text("Infinite resources", "dev-inf-label");
            HoverCard.Hint(inf, "Skills, upgrades, food and totems need nothing and spend nothing. Not saved.");
            bar.Add(inf);
            var seg = Banner.Seg("dev-inf-seg");
            infOff = Ui.Btn("Off", () => SetInfinite(false), "seg-btn");
            infOn = Ui.Btn("On", () => SetInfinite(true), "seg-btn");
            seg.Add(infOff);
            seg.Add(infOn);
            bar.Add(seg);
            return bar;
        }

        /// <summary>"1m", "8h", "1d".</summary>
        static string Short(int minutes)
        {
            if (minutes < 60) return minutes + "m";
            if (minutes < 24 * 60) return (minutes / 60) + "h";
            return (minutes / (24 * 60)) + "d";
        }

        VisualElement BuildItems()
        {
            var view = Ui.Div("dev-view");
            var tools = Ui.Div("row", "dev-tools");
            search = new TextField { value = "" };
            search.AddToClassList("search-field");
            search.AddToClassList("dev-search");
            search.textEdition.placeholder = "Search items…";
            search.textEdition.hidePlaceholderOnFocus = true;
            tools.Add(search);
            var mode = Banner.Seg("dev-mode-seg");
            addSeg = Ui.Btn("Add", () => { removing = false; MarkAmounts(); }, "seg-btn");
            removeSeg = Ui.Btn("Remove", () => { removing = true; MarkAmounts(); }, "seg-btn");
            mode.Add(addSeg);
            mode.Add(removeSeg);
            tools.Add(mode);
            tools.Add(Ui.Text("AMOUNT", "dev-label"));
            amountRow = Ui.Div("row", "dev-amounts");
            foreach (var a in Amounts)
            {
                long n = a;
                var b = new Button(() => { amount = n; MarkAmounts(); }) { text = Format.Compact(n) };
                b.AddToClassList("banner-chip");
                b.userData = n;
                amountRow.Add(b);
            }
            tools.Add(amountRow);
            view.Add(tools);

            catRow = Ui.Div("row", "dev-cats");
            foreach (var f in Filters) catRow.Add(FilterChip(f));
            itemsNote = Ui.Text("", "dim", "small", "dev-items-note");
            catRow.Add(itemsNote);
            view.Add(catRow);

            var scroll = new Carousel("dev-scroll");
            scroll.AddToClassList("dev-grid-box");
            grid = Ui.Div("dev-grid");
            scroll.Add(grid);
            view.Add(scroll);
            return view;
        }

        Button FilterChip(string name)
        {
            var b = new Button(() => { filter = name; MarkCategory(); }) { text = name.ToUpperInvariant() };
            b.AddToClassList("banner-chip");
            b.AddToClassList("dev-cat");
            b.userData = name;
            return b;
        }

        /// <summary>Whether <paramref name="it"/> shows under the current filter chip.</summary>
        bool InFilter(ItemDef it)
        {
            switch (filter)
            {
                case "Logs": return it.Id.StartsWith("log_", StringComparison.Ordinal);
                case "Bark": return it.Id.StartsWith("bark_", StringComparison.Ordinal);
                case "Ores": return mined.Contains(it.Id);
                case "Bars": return it.Category == ItemCategory.Bar;
                case "Orbs": return it.Id.StartsWith("wish_orb_", StringComparison.Ordinal);
                case "Food": return it.Category == ItemCategory.Food;
                case "Gear": return it.Category == ItemCategory.Equipment;
                default: return true;
            }
        }

        VisualElement BuildSkillsView()
        {
            var view = Ui.Div("dev-view");
            var top = Ui.Div("row", "dev-skills-top");
            top.Add(Banner.Section("Every skill", null, "dev-grow"));
            top.Add(Banner.Ribbon(Ui.Btn("MAX ALL", () => SetAll(XpTable.MaxLevel), "btn-primary"), "small"));
            top.Add(Ui.Btn("Reset all", () => SetAll(1), "btn-small", "dev-reset-all"));
            view.Add(top);
            var scroll = new Carousel("dev-scroll");
            skillList = Ui.Div("dev-skills");
            scroll.Add(skillList);
            view.Add(scroll);
            return view;
        }

        VisualElement BuildShortcuts()
        {
            var view = Ui.Div("dev-view");
            var scroll = new Carousel("dev-scroll");
            var cards = Ui.Div("dev-cards");

            var eco = Group("Economy", "resources", false);
            eco.Add(Shortcut(Art.Item(ItemIds.Coins), "+1,000,000 coins", "Straight into the bank.", "Give", () => Give(ItemIds.Coins, 1000000)));
            eco.Add(Shortcut(Art.Skill("bank"), "+100 of everything", "Every item in the game.", "Give", GiveEverything));
            eco.Add(Shortcut(Art.Skill(SkillIds.Slayer), "+500 " + Slayer.PointsName, "For the Slayer page.", "Give", () => game.DevGiveSlayerPoints(500)));
            eco.Add(Shortcut(Art.Load("Hall", "soul"), "+10,000 souls", "For the Reaper's Hall.", "Give", () => game.DevGiveSouls(10000)));
            cards.Add(eco);

            var prog = Group("Progress", "unlocks", false);
            prog.Add(Shortcut(Art.Skill("cartography"), "Open all areas", "Every map region and node.", "Open", () => game.DevOpenAllAreas()));
            prog.Add(Shortcut(Art.Skill("statistics"), "Master every skill", "Top level and rank in all.", "Master", () => game.DevMasterAll()));
            prog.Add(Shortcut(Art.Skill("hall"), "Open the Reaper's Hall", "Skips Beyond the Tear.", "Open", () => game.DevOpenHall()));
            prog.Add(Shortcut(Art.Skill("trading"), "Open the Trading Post", "Charts and explores its site on the map (no reward).", "Open", () => game.DevOpenTradingPost()));
            prog.Add(Shortcut(Art.Skill("home"), "Claim the shack", "Explores the Abandoned Shack and does its repairs (no reward).", "Claim", () => { game.State.MapCharted.Add(game.Content.Poi(Shack.PoiId).Tile); game.DevClaimShack(); }));
            prog.Add(Shortcut(Art.Skill("dungeon"), "Open the dungeons", "Explores their places on the map (no reward).", "Open", () => game.DevOpenDungeons()));
            prog.Add(Shortcut(Art.Skill(SkillIds.Slayer), "Almost finish the Slayer task", "One kill (or run) to go.", "Do it", () => game.DevAlmostTask()));
            cards.Add(prog);

            var tut = Group("Tutorial", "guide steps", false);
            tut.Add(Shortcut(Art.Skill("questing"), "Restart tutorial", "Back to the first step.", "Restart", () => game.DevRestartTutorial()));
            tut.Add(Shortcut(Art.Skill("questing"), "Next step", "Completes the current step.", "Skip", () => game.DevTutorialStep()));
            cards.Add(tut);

            var danger = Group("Danger", "closes this window", true);
            danger.Add(Shortcut(Art.Skill("hitpoints"), "Instant death", "The Reaper takes his piece.", "Die", () => { game.DevDie(); SetVisible(false); }, true));
            danger.Add(Shortcut(Art.Skill("melee"), "Instant Stature death", "Needs Stature mode on.", "Die", () =>
            {
                var why = game.DevStatureKnockOut();
                if (why != null) toasts.Show(why, "toast-danger");
                else SetVisible(false);
            }, true));
            cards.Add(danger);

            var debug = Banner.DimCard("dev-group", "dev-debug-card");
            debug.Add(Banner.Section("Debug", "sidebar carousel"));
            debugText = Ui.Text("", "dim", "small", "dev-debug");
            debug.Add(debugText);
            cards.Add(debug);

            scroll.Add(cards);
            view.Add(scroll);
            return view;
        }

        static VisualElement Group(string title, string note, bool danger)
        {
            var g = danger ? Banner.Card("dev-group", "dev-danger") : Banner.DimCard("dev-group");
            g.Add(Banner.Section(title, note));
            return g;
        }

        static VisualElement Shortcut(Texture2D icon, string title, string desc, string action, Action onClick, bool danger = false)
        {
            var row = Ui.Div("row", "dev-row");
            row.Add(Banner.Well(Art.Sprite(icon, Art.Px1, title), "dev-row-well"));
            var text = Ui.Div("dev-row-text");
            text.Add(Ui.Text(title, "dev-row-title"));
            text.Add(Ui.Text(desc, "dim", "small"));
            row.Add(text);
            row.Add(Ui.Btn(action, onClick, "btn-small", danger ? "btn-danger" : "dev-row-btn"));
            return row;
        }

        public void Bind(Game g)
        {
            if (game != null) game.State.Bank.Changed -= OnBank;
            game = g;
            tilesDirty = true;
            mined = new HashSet<string>();
            var mining = game != null ? game.Content.Skill("mining") : null;
            if (mining != null) foreach (var n in mining.Nodes) foreach (var d in n.Outputs) mined.Add(d.ItemId);
            if (game != null) game.State.Bank.Changed += OnBank;
            if (game == null) SetVisible(false);
            BuildSkills();
            BuildQuests();
            MarkInfinite();
        }

        void SetTab(int n)
        {
            tab = n;
            for (int i = 0; i < tabs.Length; i++)
            {
                tabs[i].EnableInClassList("selected", i == n);
                Ui.Show(views[i], i == n);
            }
            tilesDirty = true;
        }

        void SetInfinite(bool on)
        {
            if (game == null || game.DevInfiniteResources == on) return;
            game.DevInfiniteResources = on;
            MarkInfinite();
            toasts.Show("Infinite resources " + (on ? "on" : "off"), "toast-dev", null, null, 1.5f);
        }

        void MarkInfinite()
        {
            bool on = game != null && game.DevInfiniteResources;
            infOn.EnableInClassList("selected", on);
            infOff.EnableInClassList("selected", !on);
        }

        void BuildSkills()
        {
            skillList.Clear();
            levelRows.Clear();
            if (game == null) return;
            foreach (var sk in game.Content.SkillList)
            {
                string id = sk.Id;
                var row = Ui.Div("row", "dev-row", "dev-skill");
                row.Add(Banner.Well(Art.Sprite(Art.Skill(id), Art.Px1, sk.Name), "dev-row-well"));
                var text = Ui.Div("dev-row-text");
                text.Add(Ui.Text(sk.Name, "dev-row-title"));
                var rank = Ui.Text("", "dim", "small");
                text.Add(rank);
                row.Add(text);
                var lr = new LevelRow { SkillId = id, Rank = rank };
                var step = Ui.Div("row", "dev-stepper");
                step.Add(Ui.IconBtn("icon_minus", () => Step(id, -1), "One level down"));
                lr.Level = Banner.Tag("", "dev-level");
                step.Add(lr.Level);
                step.Add(Ui.IconBtn("icon_plus", () => Step(id, 1), "One level up"));
                row.Add(step);
                row.Add(Ui.Btn("Max", () => SetLevel(id, XpTable.MaxLevel), "btn-ghost", "btn-small"));
                row.Add(Ui.Btn("Reset", () => SetLevel(id, 1), "btn-ghost", "btn-small"));
                levelRows.Add(lr);
                skillList.Add(row);
            }
        }

        void Step(string skillId, int by)
        {
            int to = Math.Max(1, Math.Min(XpTable.MaxLevel, game.State.Level(skillId) + by));
            if (to != game.State.Level(skillId)) game.DevSetLevel(skillId, to);
        }

        void SetLevel(string skillId, int level)
        {
            game.DevSetLevel(skillId, level);
            toasts.Show(game.Content.Skill(skillId).Name + " → level " + game.State.Level(skillId) + RankSuffix(skillId), "toast-dev", null, Art.Skill(skillId), 1.5f);
        }

        /// <summary>The skill's career rank ("Master"), or null for a skill without one.</summary>
        string RankName(string skillId)
        {
            var sk = game.Content.Skill(skillId);
            return sk != null && sk.HasRanks ? Ranks.Current(game.Content, game.State, skillId).Name : null;
        }

        string RankSuffix(string skillId)
        {
            var r = RankName(skillId);
            return r != null ? " · " + r : "";
        }

        void SetAll(int level)
        {
            game.DevSetAllLevels(level);
            toasts.Show("All skills → level " + level, "toast-dev", null, null, 1.5f);
        }

        void FastForward(double seconds)
        {
            var runner = GameRunner.Instance;
            if (runner == null || game == null) return;
            if (runner.DevFastForward(seconds) != null) SetVisible(false); // the report window sits under this panel
            else toasts.Show("Skipped " + Format.Duration(seconds) + " (nothing happened)", "toast-dev", null, null, 1.5f);
        }

        void OnBank(string id, long delta) { countsDirty = true; }

        public void Toggle() { SetVisible(!Visible); }

        public void SetVisible(bool on)
        {
            Visible = on && game != null;
            Ui.Show(Root, Visible);
            tilesDirty = true;
        }

        void MarkAmounts()
        {
            foreach (var c in amountRow.Children())
            {
                var b = c as Button;
                if (b == null) continue;
                b.EnableInClassList("selected", (long)b.userData == amount);
            }
            addSeg.EnableInClassList("selected", !removing);
            removeSeg.EnableInClassList("selected", removing);
            tilesDirty = true;
        }

        void MarkCategory()
        {
            foreach (var c in catRow.Children())
            {
                var b = c as Button;
                if (b == null) continue;
                b.EnableInClassList("selected", (string)b.userData == filter);
            }
            tilesDirty = true;
        }

        public override void Refresh()
        {
            if (!Visible || game == null) return;
            if (tab == 1)
            {
                foreach (var r in levelRows)
                    if (new Stamp().Add((long)game.State.Level(r.SkillId)).Add((long)Ranks.Of(game.State, r.SkillId)).Changed(ref r.Stamp))
                    {
                        Ui.SetText(r.Level, "LV " + game.State.Level(r.SkillId));
                        Ui.SetText(r.Rank, RankName(r.SkillId) ?? "No career");
                    }
                return;
            }
            if (tab == 2) { RefreshQuests(); return; }
            if (tab == 3)
            {
                if (debugCheck.Due(0.2f)) Ui.SetText(debugText, debugLine());
                return;
            }
            string typed = search.value ?? "";
            if (typed != lastTyped) { lastTyped = typed; lastSearch = typed.Trim().ToLowerInvariant(); tilesDirty = true; }
            if (tilesDirty) Build(lastSearch);
            else if (countsDirty)
            {
                countsDirty = false;
                foreach (var t in tileCounts) SetCount(t);
            }
        }

        void SetCount(TileCount t)
        {
            long n = t.Pet ? (game.State.Pets.ContainsKey(t.Id) ? 1 : 0) : game.State.Bank.Count(t.Id);
            Ui.SetText(t.Count, Format.Compact(n));
            t.Tile.EnableInClassList("none", n == 0);
        }

        void Build(string q)
        {
            tilesDirty = countsDirty = false;
            grid.Clear();
            tileCounts.Clear();
            int shown = 0;
            if (filter == "Pets") { BuildPets(q); return; }
            foreach (var it in game.Content.ItemList)
            {
                if (!InFilter(it)) continue;
                if (q.Length > 0 && !it.Name.ToLowerInvariant().Contains(q) && !it.Id.Contains(q)) continue;
                var item = it;
                var tile = Ui.Div("dev-tile");
                HoverCard.Hint(tile, it.Name + (removing ? ": click to remove " : ": click to add ") + Format.Whole(amount));
                var well = Banner.Well(ItemIcon.Plain(it, it.Id, "icon-large"), "dev-tile-well");
                var count = Banner.Tag("", "dim", "dev-tile-count");
                count.pickingMode = PickingMode.Ignore;
                well.Add(count);
                tile.Add(well);
                tile.Add(Ui.Text(it.Name, "dev-tile-name"));
                var tc = new TileCount { Id = it.Id, Count = count, Tile = tile };
                SetCount(tc);
                tileCounts.Add(tc);
                Ui.OnClick(tile, e => Give(item.Id, removing ? -amount : amount));
                grid.Add(tile);
                shown++;
            }
            Ui.SetText(itemsNote, Format.Whole(shown) + " items · click a tile to " + (removing ? "remove " : "add ") + Format.Whole(amount));
        }

        /// <summary>The Pets chip: one tile per pet, its count 1 or 0. A click gives it (Add) or takes it (Remove).</summary>
        void BuildPets(string q)
        {
            int shown = 0;
            foreach (var p in game.Content.PetList)
            {
                if (q.Length > 0 && !p.Name.ToLowerInvariant().Contains(q) && !p.Id.Contains(q)) continue;
                var pet = p;
                var tile = Ui.Div("dev-tile");
                HoverCard.Hint(tile, p.Name + (removing ? ": click to take away" : ": click to give"));
                var well = Banner.Well(Art.Sprite(Art.Load("Pets", p.Id), Art.Px2, p.Name), "dev-tile-well");
                var count = Banner.Tag("", "dim", "dev-tile-count");
                count.pickingMode = PickingMode.Ignore;
                well.Add(count);
                tile.Add(well);
                tile.Add(Ui.Text(p.Name, "dev-tile-name"));
                var tc = new TileCount { Id = p.Id, Pet = true, Count = count, Tile = tile };
                SetCount(tc);
                tileCounts.Add(tc);
                Ui.OnClick(tile, e =>
                {
                    if (!game.DevSetPet(pet.Id, !removing)) return;
                    SetCount(tc);
                    toasts.Show((removing ? "Took away " : "Gave ") + pet.Name, "toast-dev", null, Art.Load("Pets", pet.Id), 1.5f);
                });
                grid.Add(tile);
                shown++;
            }
            Ui.SetText(itemsNote, Format.Whole(shown) + " pets · click a tile to " + (removing ? "take it away" : "give it"));
        }

        void Give(string itemId, long n)
        {
            long done = game.DevGive(itemId, n);
            if (done == 0) return;
            toasts.Show((done > 0 ? "+" : "−") + Format.Compact(Math.Abs(done)) + " " + game.Content.ItemName(itemId), "toast-dev", null, Art.Item(itemId), 1.5f);
        }

        void GiveEverything()
        {
            foreach (var it in game.Content.ItemList) if (it.Id != ItemIds.Coins) game.DevGive(it.Id, 100);
            toasts.Show("+100 of every item", "toast-dev", null, null, 1.5f);
        }
    }
}
