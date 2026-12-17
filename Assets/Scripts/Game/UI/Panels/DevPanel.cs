using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// F1 dev tool. Items tab: spawn any item into your bank. Pick an amount, then click items (shift-free: the
    /// amount stays selected). "Remove" mode takes items away instead. Spawns don't count towards the
    /// completion log or statistics (see Game.DevGive). Also shows the sidebar carousel's live numbers.
    /// Skills tab: max or reset skill levels and ranks (Game.DevSetLevel). The header toggles infinite resources.
    /// The time row fast-forwards through the offline catch-up path (GameRunner.DevFastForward).
    /// </summary>
    public sealed class DevPanel : Panel
    {
        static readonly int[] FastForwardMinutes = { 1, 10, 60, 8 * 60, 24 * 60 };
        static readonly long[] Amounts = { 1, 10, 100, 1000, 10000, 100000, 1000000 };

        Game game;
        readonly Toasts toasts;
        readonly Func<string> debugLine;
        readonly TextField search;
        readonly VisualElement amountRow;
        readonly VisualElement grid;
        readonly Label debugText;
        readonly Button removeToggle, infiniteToggle, itemsTab, skillsTab;
        readonly VisualElement itemsView, skillsView, skillList;
        /// <summary>Each skill's "Lv 12 · Master" label, rebuilt when its level or rank changes.</summary>
        sealed class LevelRow { public string SkillId; public Label Label; public long Stamp; }
        readonly List<LevelRow> levelRows = new List<LevelRow>();
        /// <summary>The item tiles' count labels, updated in place when the bank changes.</summary>
        readonly List<KeyValuePair<string, Label>> tileCounts = new List<KeyValuePair<string, Label>>();
        Throttle debugCheck;
        bool showSkills;
        long amount = 100;
        bool removing;
        string lastSearch = "", lastTyped;
        /// <summary>The tiles need building again (search, amount or tab changed); the bank only moves their counts.</summary>
        bool tilesDirty = true, countsDirty;

        public bool Visible { get; private set; }

        public DevPanel(Toasts toasts, Func<string> debugLine) : base("dev-layer")
        {
            this.toasts = toasts;
            this.debugLine = debugLine;
            var win = Ui.Div("card", "dev-window");

            var head = Ui.Div("row", "dev-head");
            head.Add(Ui.Text("DEV TOOLS", "dev-title"));
            head.Add(Ui.Text("F1 to close", "dim", "small"));
            var tabs = Ui.Div("tabs", "dev-tabs");
            itemsTab = Ui.Btn("Items", () => SetTab(false), "tab");
            skillsTab = Ui.Btn("Skills", () => SetTab(true), "tab");
            tabs.Add(itemsTab);
            tabs.Add(skillsTab);
            head.Add(tabs);
            infiniteToggle = Ui.Btn("Infinite resources", ToggleInfinite, "btn-ghost", "btn-small", "dev-infinite");
            HoverCard.Hint(infiniteToggle, "Skills, upgrades, food and totems need nothing and spend nothing. Not saved.");
            head.Add(infiniteToggle);
            head.Add(Ui.CloseBtn(() => SetVisible(false), "Close", "dev-close"));
            win.Add(head);

            var time = Ui.Div("row", "dev-time");
            time.Add(Ui.Text("Fast forward", "dim", "small", "dev-time-label"));
            foreach (var m in FastForwardMinutes)
            {
                double secs = m * 60.0;
                var b = Ui.Btn(Format.Duration(secs), () => FastForward(secs), "btn-secondary", "btn-small");
                HoverCard.Hint(b, "Simulate " + Format.Duration(secs) + " away, like offline progress (24h cap).");
                time.Add(b);
            }
            win.Add(time);

            itemsView = Ui.Div("dev-view");
            win.Add(itemsView);
            itemsView.Add(Ui.Text("Spawn items", "modal-section"));
            var tools = Ui.Div("row", "dev-tools");
            search = new TextField { value = "" };
            search.AddToClassList("search-field");
            tools.Add(search);
            amountRow = Ui.Div("row", "dev-amounts");
            foreach (var a in Amounts)
            {
                long n = a;
                var b = Ui.Btn("+" + Format.Compact(n), () => { amount = n; MarkAmounts(); }, "btn-secondary", "btn-small", "dev-amount");
                b.userData = n;
                amountRow.Add(b);
            }
            tools.Add(amountRow);
            removeToggle = Ui.Btn("Remove mode", () => { removing = !removing; MarkAmounts(); }, "btn-ghost", "btn-small");
            tools.Add(removeToggle);
            itemsView.Add(tools);

            var scroll = new Carousel("dev-scroll");
            grid = Ui.Div("item-grid", "dev-grid");
            scroll.Add(grid);
            itemsView.Add(scroll);

            var quick = Ui.Div("row", "dev-quick");
            quick.Add(Ui.Btn("+1M coins", () => Give(ItemIds.Coins, 1000000), "btn-primary", "btn-small"));
            quick.Add(Ui.Btn("+100 of everything", GiveEverything, "btn-secondary", "btn-small"));
            quick.Add(Ui.Btn("Open all areas", () => game.DevOpenAllAreas(), "btn-secondary", "btn-small"));
            quick.Add(Ui.Btn("Master every skill", () => game.DevMasterAll(), "btn-secondary", "btn-small"));
            quick.Add(Ui.Btn("Restart tutorial", () => game.DevRestartTutorial(), "btn-secondary", "btn-small"));
            quick.Add(Ui.Btn("Tutorial: next step", () => game.DevTutorialStep(), "btn-secondary", "btn-small"));
            quick.Add(Ui.Btn("Open the Reaper's Hall", () => game.DevOpenHall(), "btn-secondary", "btn-small"));
            quick.Add(Ui.Btn("+10,000 souls", () => game.DevGiveSouls(10000), "btn-secondary", "btn-small"));
            quick.Add(Ui.Btn("Instant death", () => { game.DevDie(); SetVisible(false); }, "btn-danger", "btn-small"));
            quick.Add(Ui.Btn("Instant Stature death", () =>
            {
                var why = game.DevStatureKnockOut();
                if (why != null) toasts.Show(why, "toast-danger");
                else SetVisible(false);
            }, "btn-danger", "btn-small"));
            itemsView.Add(quick);

            itemsView.Add(Ui.Text("Sidebar carousel", "modal-section"));
            debugText = Ui.Text("", "dim", "small", "dev-debug");
            itemsView.Add(debugText);

            skillsView = Ui.Div("dev-view");
            var allRow = Ui.Div("row", "dev-quick");
            allRow.Add(Ui.Btn("Max all skills", () => SetAll(XpTable.MaxLevel), "btn-primary", "btn-small"));
            allRow.Add(Ui.Btn("Reset all skills", () => SetAll(1), "btn-secondary", "btn-small"));
            skillsView.Add(allRow);
            var skillScroll = new Carousel("dev-scroll");
            skillList = Ui.Div("dev-skills");
            skillScroll.Add(skillList);
            skillsView.Add(skillScroll);
            win.Add(skillsView);

            Root.Add(win);
            MarkAmounts();
            SetTab(false);
            Ui.Show(Root, false);
        }

        public void Bind(Game g)
        {
            if (game != null) game.State.Bank.Changed -= OnBank;
            game = g;
            tilesDirty = true;
            if (game != null) game.State.Bank.Changed += OnBank;
            if (game == null) SetVisible(false);
            BuildSkills();
            MarkInfinite();
        }

        void SetTab(bool skills)
        {
            showSkills = skills;
            itemsTab.EnableInClassList("selected", !skills);
            skillsTab.EnableInClassList("selected", skills);
            Ui.Show(itemsView, !skills);
            Ui.Show(skillsView, skills);
            tilesDirty = true;
        }

        void ToggleInfinite()
        {
            if (game == null) return;
            game.DevInfiniteResources = !game.DevInfiniteResources;
            MarkInfinite();
            toasts.Show("Infinite resources " + (game.DevInfiniteResources ? "on" : "off"), "toast-dev", null, null, 1.5f);
        }

        void MarkInfinite()
        {
            bool on = game != null && game.DevInfiniteResources;
            infiniteToggle.EnableInClassList("selected", on);
            Ui.SetText(infiniteToggle, "Infinite resources: " + (on ? "ON" : "OFF"));
        }

        void BuildSkills()
        {
            skillList.Clear();
            levelRows.Clear();
            if (game == null) return;
            foreach (var sk in game.Content.SkillList)
            {
                string id = sk.Id;
                var row = Ui.Div("row", "dev-skill");
                row.Add(Art.Sprite(Art.Skill(id), Art.Px1, sk.Name, "chip-icon"));
                row.Add(Ui.Text(sk.Name, "dev-skill-name"));
                var lvl = Ui.Text("", "dev-skill-level");
                row.Add(lvl);
                levelRows.Add(new LevelRow { SkillId = id, Label = lvl });
                row.Add(Ui.Btn("Max", () => SetLevel(id, XpTable.MaxLevel), "btn-ghost", "btn-small"));
                row.Add(Ui.Btn("Reset", () => SetLevel(id, 1), "btn-ghost", "btn-small"));
                skillList.Add(row);
            }
        }

        void SetLevel(string skillId, int level)
        {
            game.DevSetLevel(skillId, level);
            toasts.Show(game.Content.Skill(skillId).Name + " → level " + game.State.Level(skillId) + RankSuffix(skillId), "toast-dev", null, Art.Skill(skillId), 1.5f);
        }

        /// <summary>" · Master" for a skill with a career, else empty.</summary>
        string RankSuffix(string skillId)
        {
            var sk = game.Content.Skill(skillId);
            return sk != null && sk.HasRanks ? " · " + Ranks.Current(game.Content, game.State, skillId).Name : "";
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
                long n = (long)b.userData;
                b.EnableInClassList("selected", n == amount);
                Ui.SetText(b, (removing ? "−" : "+") + Format.Compact(n));
            }
            removeToggle.EnableInClassList("selected", removing);
            tilesDirty = true;
        }

        public override void Refresh()
        {
            if (!Visible || game == null) return;
            if (showSkills)
            {
                foreach (var r in levelRows)
                    if (new Stamp().Add((long)game.State.Level(r.SkillId)).Add((long)Ranks.Of(game.State, r.SkillId)).Changed(ref r.Stamp))
                        Ui.SetText(r.Label, "Lv " + game.State.Level(r.SkillId) + RankSuffix(r.SkillId));
                return;
            }
            string typed = search.value ?? "";
            if (typed != lastTyped) { lastTyped = typed; lastSearch = typed.Trim().ToLowerInvariant(); tilesDirty = true; }
            if (tilesDirty) Build(lastSearch);
            else if (countsDirty)
            {
                countsDirty = false;
                foreach (var kv in tileCounts) Ui.SetText(kv.Value, Format.Compact(game.State.Bank.Count(kv.Key)));
            }
            if (debugCheck.Due(0.2f)) Ui.SetText(debugText, debugLine());
        }

        void Build(string q)
        {
            tilesDirty = countsDirty = false;
            grid.Clear();
            tileCounts.Clear();
            foreach (var it in game.Content.ItemList)
            {
                if (q.Length > 0 && !it.Name.ToLowerInvariant().Contains(q) && !it.Id.Contains(q)) continue;
                var item = it;
                var tile = Ui.Div("item-tile", "dev-tile");
                HoverCard.Hint(tile, it.Name + (removing ? ": click to remove " : ": click to add ") + Format.Whole(amount));
                tile.Add(ItemIcon.Make(it, it.Id, "icon-large"));
                var count = Ui.Text(Format.Compact(game.State.Bank.Count(it.Id)), "item-count");
                tile.Add(count);
                tileCounts.Add(new KeyValuePair<string, Label>(it.Id, count));
                tile.Add(Ui.Text(it.Name, "dev-tile-name"));
                Ui.OnClick(tile, e => Give(item.Id, removing ? -amount : amount));
                grid.Add(tile);
            }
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
