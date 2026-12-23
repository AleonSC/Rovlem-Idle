using System;
using System.Collections.Generic;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The Combat panel's Dungeons tab (Dungeons.cs): a card per dungeon at the left (locked until its site is explored
    /// on the Cartography map), who waits in the picked one, and its chest with Enter / Retreat. The tabs over the list
    /// (Areas, Dungeons) show once Cartography is known; the Slayer task sits at their right (click: the Slayer page).
    /// mockups/slayer.
    /// </summary>
    public sealed partial class CombatPanel
    {
        /// <summary>A dungeon's card in the list at the left.</summary>
        sealed class SiteCard
        {
            public DungeonDef Dungeon;
            public VisualElement Root, Lock;
            public Label Sub;
        }

        /// <summary>A dungeon's own part: its fights and its chest. One per dungeon, built when first picked.</summary>
        sealed class DungeonView
        {
            public DungeonDef Dungeon;
            public VisualElement Middle, Chest;
            public Label Time, ChestNote, BossNote;
            public VisualElement Boss, ChestArt, FullLoot, SmallLoot, Enter;
            public Button EnterBtn, Retreat, Queue;
        }

        VisualElement areasView, dungeonsView, dungeonMiddle, dungeonChest, viewTabs, tabRow, taskChip;
        Label areasCount, dungeonsCount, taskText, taskCount;
        readonly List<SiteCard> siteCards = new List<SiteCard>();
        readonly List<DungeonView> dungeonViews = new List<DungeonView>();
        DungeonDef selectedDungeon, followedDungeon;
        bool showDungeons;
        long dungeonStamp = -1, taskStamp = -1;

        // ---------------- The tabs and the task ----------------

        VisualElement BuildViewTabs()
        {
            // The tabs in the middle of the row, the Slayer task at its right end: two sides that share what's left.
            tabRow = Ui.Div("combat-tab-row");
            tabRow.Add(Ui.Div("combat-tab-side"));
            viewTabs = Ui.Div("combat-tabs");
            areasCount = ViewTab("Areas", Art.Skill("combat"), false);
            dungeonsCount = ViewTab("Dungeons", Art.Skill("dungeon"), true);
            Ui.MarkEnds(viewTabs);
            Ui.MarkSelected(viewTabs, false);
            tabRow.Add(viewTabs);

            taskChip = Banner.DimCard("row", "combat-task");
            taskChip.Add(Art.Sprite(Art.Skill(SkillIds.Slayer), 0, "Slayer", "combat-task-icon"));
            taskText = Ui.Text("", "combat-task-text");
            taskChip.Add(taskText);
            taskCount = Ui.Text("", "combat-task-count");
            taskChip.Add(taskCount);
            Ui.OnClick(taskChip, e => openSkill(SkillIds.Slayer));
            HoverCard.Hint(taskChip, "Your Slayer task. Click for the board");
            var side = Ui.Div("combat-tab-side", "end");
            side.Add(taskChip);
            tabRow.Add(side);
            return tabRow;
        }

        /// <summary>One tab in the Shop's look: icon, name, "6 / 11". Returns the count's label.</summary>
        Label ViewTab(string name, UnityEngine.Texture2D icon, bool dungeons)
        {
            var b = Ui.Btn("", () => ShowDungeons(dungeons), "tab", "shop-tab", "combat-tab");
            Banner.Card(b);
            b.Add(Art.Sprite(icon, 0, name, "shop-tab-icon"));
            b.Add(Ui.Text(name, "shop-tab-label"));
            var count = Ui.Text("", "combat-tab-count");
            b.Add(count);
            b.userData = dungeons;
            viewTabs.Add(b);
            return count;
        }

        void ShowDungeons(bool on)
        {
            showDungeons = on;
            Ui.MarkSelected(viewTabs, on);
            Ui.Show(areasView, !on);
            Ui.Show(dungeonsView, on);
        }

        // ---------------- The Dungeons tab ----------------

        void BuildDungeons(Carousel scroll)
        {
            dungeonsView = Ui.Div("dungeon-view");
            // No room for all three columns (4:3 and small windows): the dungeons go in a row on top.
            dungeonsView.RegisterCallback<GeometryChangedEvent>(e => dungeonsView.EnableInClassList("narrow", e.newRect.width < 1000));
            var sites = Ui.Div("dungeon-sites");
            foreach (var def in game.Content.DungeonList)
            {
                var d = def;
                var card = new SiteCard { Dungeon = d, Root = Banner.Card("dungeon-site") };
                card.Root.Add(Banner.Well(Art.Sprite(Art.DungeonIcon, 0, d.Name), "dungeon-site-well"));
                var col = Ui.Div("dungeon-site-col");
                col.Add(Ui.Text(d.Name, "dungeon-site-name"));
                card.Sub = Ui.Text("", "dungeon-site-sub");
                col.Add(card.Sub);
                card.Root.Add(col);
                card.Lock = Art.Sprite(Art.Load("Ui", "lock"), 0, "Locked", "dungeon-site-lock");
                card.Root.Add(card.Lock);
                Ui.OnClick(card.Root, e => selectedDungeon = d);
                sites.Add(card.Root);
                siteCards.Add(card);
            }
            sites.Add(Ui.Text("Dungeons are places on the Cartography map. Explore one there and it opens here.", "dungeon-note"));
            dungeonsView.Add(sites);
            dungeonMiddle = Ui.Div("dungeon-middle");
            dungeonsView.Add(dungeonMiddle);
            dungeonChest = Ui.Div("dungeon-chest-col");
            dungeonsView.Add(dungeonChest);
            Ui.Show(dungeonsView, false);
            scroll.Add(dungeonsView);
        }

        DungeonView BuildDungeon(DungeonDef d)
        {
            var c = game.Content;
            var v = new DungeonView { Dungeon = d, Middle = Ui.Div("dungeon-body"), Chest = Banner.DimCard("dungeon-chest") };
            var title = Ui.Div("dungeon-title");
            title.Add(Ui.Text(d.Name, "dungeon-name"));
            title.Add(Ui.Text(d.Flavour, "dungeon-flavour"));
            v.Middle.Add(title);
            var foes = Ui.Div("dungeon-foes");
            foreach (var id in d.MonsterIds)
            {
                if (id == d.BossId) continue;
                Label _;
                foes.Add(Foe(c.Monster(id), d.Fights.FindAll(f => f == id).Count + " a run", false, out _));
            }
            v.Boss = Foe(c.Monster(d.BossId), "", true, out v.BossNote);
            foes.Add(v.Boss);
            Ui.MarkEnds(foes);
            v.Middle.Add(foes);
            var rules = Ui.Div("dungeon-rules");
            v.Time = Rule(rules, "good");
            Ui.SetText(Rule(rules, "bad"), "Knocked out or gone: the run ends, no chest");
            v.Middle.Add(rules);

            v.Chest.Add(Banner.Section("The chest", out v.ChestNote));
            v.ChestArt = Art.Slot(0, "dungeon-chest-art");
            v.Chest.Add(v.ChestArt);
            v.FullLoot = ChestLoot(d.Chest);
            v.SmallLoot = ChestLoot(d.SmallChest);
            v.Chest.Add(v.FullLoot);
            v.Chest.Add(v.SmallLoot);
            v.EnterBtn = Ui.Btn("ENTER", () => Enter(d), "btn-primary");
            v.Enter = Banner.Ribbon(v.EnterBtn, "dungeon-enter");
            v.Chest.Add(v.Enter);
            v.Retreat = Ui.Btn("Retreat", () => Enter(d), "dungeon-retreat");
            v.Chest.Add(v.Retreat);
            v.Queue = Ui.Btn("+ Queue", () => toasts.Enqueue(game, QueueEntry.DefaultFor(d)), "btn-ghost", "btn-small", "dungeon-queue");
            v.Chest.Add(v.Queue);
            dungeonMiddle.Add(v.Middle);
            dungeonChest.Add(v.Chest);
            dungeonViews.Add(v);
            return v;
        }

        /// <summary>Who waits inside: portrait with its level, name, how many a run, HP and weakness.</summary>
        VisualElement Foe(MonsterDef m, string note, bool boss, out Label noteText)
        {
            var card = Banner.DimCard("dungeon-foe");
            card.EnableInClassList("boss", boss);
            var face = Banner.Portrait(Art.Sprite(Art.Monster(m.Id), 0, m.Name), "LV " + m.CombatLevel, "dungeon-foe-face");
            card.Add(HoverCard.Attach(face, WikiKind.Monster, m.Id));
            var col = Ui.Div("dungeon-foe-col");
            col.Add(HoverCard.Attach(Ui.Text(m.Name, "dungeon-foe-name"), WikiKind.Monster, m.Id));
            noteText = Ui.Text(note, "dungeon-foe-note");
            col.Add(noteText);
            var chips = Ui.Div("dungeon-foe-chips");
            chips.Add(Ui.Text(Format.Whole(m.Hitpoints) + " HP", "dungeon-foe-chip"));
            var weak = game.Content.Skill(m.Weakness);
            if (weak != null) chips.Add(Ui.Text("Weak: " + weak.Name, "dungeon-foe-chip"));
            col.Add(chips);
            card.Add(col);
            return card;
        }

        static Label Rule(VisualElement rules, string tone)
        {
            var r = Ui.Div("dungeon-rule");
            r.Add(Banner.Gem("dungeon-rule-gem", tone));
            var text = Ui.Text("", "dungeon-rule-text");
            r.Add(text);
            rules.Add(r);
            return text;
        }

        /// <summary>A chest's loot, one line each: "600–1,200", a rare one gold with "1 in 60".</summary>
        VisualElement ChestLoot(List<Drop> drops)
        {
            var list = Ui.Div("dungeon-loot");
            foreach (var d in drops)
            {
                var row = Ui.Div("row", "dungeon-loot-row");
                bool sure = d.Chance >= 1;
                row.EnableInClassList("rare", !sure);
                row.Add(ItemIcon.Make(game.Content.Item(d.ItemId), d.ItemId, "icon-small"));
                row.Add(WikiLinks.Item(game.Content, d.ItemId, "dungeon-loot-name"));
                row.Add(Ui.Text(sure ? (d.Min == d.Max ? Format.Whole(d.Min) : Format.Whole(d.Min) + "–" + Format.Whole(d.Max))
                    : "1 in " + Math.Round(1 / d.Chance), "dungeon-loot-count"));
                list.Add(row);
            }
            return list;
        }

        void Enter(DungeonDef d)
        {
            var ca = game.CurrentAction as CombatAction;
            // As StartFight: a double-click on Enter mustn't leave the run its first click started.
            if (ca != null && ca.Dungeon == d) { if (!Ui.TooSoon(fightClicked)) game.StopAction(); return; }
            fightClicked = UnityEngine.Time.unscaledTime;
            string reason;
            if (!game.StartDungeon(d.Id, out reason)) toasts.Show(reason, "toast-danger");
        }

        // ---------------- Per frame ----------------

        void RefreshTabs(CombatAction ca)
        {
            var c = game.Content;
            var st = game.State;
            // The fight you're in picks the tab when it starts; you're free to look at the other one after.
            var here = ca != null ? ca.Dungeon : null;
            if (here != followedDungeon)
            {
                followedDungeon = here;
                if (here != null) { selectedDungeon = here; ShowDungeons(true); }
            }
            bool known = c.DungeonList.Count > 0 && (here != null || Tutorial.Reached(c, st, Cartography.SkillId));
            if (!known && showDungeons) ShowDungeons(false);
            if (ca != null && here == null && ca.Monster.Id != tabbedMonster) ShowDungeons(false);
            tabbedMonster = ca != null && here == null ? ca.Monster.Id : null;
            var t = st.Slayer.Current;
            Ui.Show(viewTabs, known);
            Ui.Show(taskChip, t != null);
            Ui.Show(tabRow, known || t != null);
            if (new Stamp().Add(t).Add(t != null ? t.Done : 0L).Changed(ref taskStamp) && t != null)
            {
                Ui.SetText(taskText, "Slayer task: " + Slayer.Describe(c, t));
                Ui.SetText(taskCount, Format.Whole(t.Done) + " / " + Format.Whole(t.Amount));
            }
        }

        string tabbedMonster;

        void RefreshDungeons(CombatAction ca)
        {
            var c = game.Content;
            var st = game.State;
            int open = 0, areas = 0;
            foreach (var d in c.DungeonList) if (Dungeons.IsOpen(st, d)) { open++; if (selectedDungeon == null) selectedDungeon = d; }
            foreach (var a in c.AreaList) if (Areas.IsOpen(st, a)) areas++;
            Ui.SetText(areasCount, areas + " / " + c.AreaList.Count);
            Ui.SetText(dungeonsCount, open + " / " + c.DungeonList.Count);
            if (!showDungeons || c.DungeonList.Count == 0) return;
            if (selectedDungeon == null) selectedDungeon = c.DungeonList[0];
            var pick = selectedDungeon;
            var v = dungeonViews.Find(x => x.Dungeon == pick) ?? BuildDungeon(pick);
            var inside = ca != null ? ca.Dungeon : null;
            if (!new Stamp().Add(pick).Add((long)open).Add(inside).Add((long)game.StatVersion).Add((long)gearVersion).Add(game.CombatSet)
                .Add(Dungeons.BossOpen(st, pick)).Changed(ref dungeonStamp)) return;
            foreach (var s in siteCards)
            {
                bool shut = !Dungeons.IsOpen(st, s.Dungeon);
                s.Root.EnableInClassList("selected", s.Dungeon == pick);
                s.Root.EnableInClassList("locked", shut);
                s.Root.EnableInClassList("here", s.Dungeon == inside);
                Ui.Show(s.Lock, shut);
                Ui.SetText(s.Sub, shut ? "Explore it on the map (Cartography " + c.Poi(s.Dungeon.PoiId).Level + ")"
                    : "Armour tier " + s.Dungeon.ArmourTier + "  ·  Combat " + Dungeons.CombatLevel(c, s.Dungeon) + "+");
            }
            foreach (var o in dungeonViews) { Ui.Show(o.Middle, o == v); Ui.Show(o.Chest, o == v); }
            bool boss = Dungeons.BossOpen(st, pick), closed = !Dungeons.IsOpen(st, pick);
            Ui.SetText(v.BossNote, boss ? "The boss" : "Boss  ·  needs Slayer " + pick.BossSlayerLevel);
            v.Boss.EnableInClassList("shut", !boss);
            double seconds = 0;
            var threat = Threat.Trivial;
            game.PreviewGearSet(game.CombatSet, () => { seconds = Dungeons.RunSeconds(c, st, pick); threat = Dungeons.ThreatOf(c, st, pick); });
            bool never = double.IsInfinity(seconds) || double.IsNaN(seconds);
            Ui.SetText(v.Time, never ? "You can't win a run yet: better gear, food or levels first"
                : "About " + Format.Minutes(Math.Max(1, (int)Math.Round(seconds / 60))) + " a run (" + threat + "); runs repeat, offline too");
            Ui.SetText(v.ChestNote, boss ? "one a run" : "small until Slayer " + v.Dungeon.BossSlayerLevel);
            Art.Set(v.ChestArt, Art.Load("Ui", boss ? "dungeon_chest" : "dungeon_chest_small"));
            Ui.Show(v.FullLoot, boss);
            Ui.Show(v.SmallLoot, !boss);
            bool on = inside == pick;
            Ui.Show(v.Enter, !on);
            Ui.Show(v.Retreat, on);
            Ui.Show(v.Queue, !closed);
            // As a locked area's Fight: grey, but it still says why when clicked.
            Ui.SetText(v.EnterBtn, closed ? "LOCKED" : "ENTER");
            v.Enter.EnableInClassList("off", closed);
            v.EnterBtn.EnableInClassList("btn-primary", !closed);
            v.EnterBtn.EnableInClassList("btn-secondary", closed);
        }
    }
}
