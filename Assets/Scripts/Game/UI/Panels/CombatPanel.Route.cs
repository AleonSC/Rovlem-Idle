using System.Collections.Generic;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The Combat panel's Areas tab: the route from town (Areas.cs), which is how you pick an area, and the picked area's
    /// monsters, in a box of their own that slides out from under it. Clicking an area takes its monsters out, clicking it
    /// again puts them away, and clicking another swaps them.
    /// </summary>
    public sealed partial class CombatPanel
    {
        /// <summary>How fast one area's monsters go in when another's are about to come out.</summary>
        const float SwapSeconds = 0.13f;

        // The route: one stop per area, town outward.
        readonly List<AreaStop> stops = new List<AreaStop>();
        readonly List<KeyValuePair<MonsterDef, VisualElement>> monsterCards = new List<KeyValuePair<MonsterDef, VisualElement>>();
        VisualElement foesDrawer, foesBody;
        Label areaTitle, areaFlavour, areaLock;
        Carousel routeScroll;
        AreaDef selectedArea;
        AreaDef foesShown; // whose monsters are in the box: the picked area's, but for the moment the old ones take to go in
        bool foesOpen = true, foesTutored;
        float areaPicked = -1f; // when another area was picked: a double-click must not put its monsters straight back
        string followedMonster;
        long areaStamp;

        sealed class AreaStop
        {
            public AreaDef Area;
            public VisualElement Root;
            public Label Sub;
            /// <summary>Kills toward opening it, under "14 / 20 kills"; shown once there are some.</summary>
            public Bar Kills;
        }

        /// <summary>Route: areas from town outward in one sideways row (scroll it, or its chevrons). Each stop is a square
        /// well (its first monster, or a lock while shut); the picked one has a gold glow edge and a small tab that says
        /// whether its monsters are out. On a solid card, as the names don't read on the area's scene.</summary>
        void BuildRoute(VisualElement parent)
        {
            routeScroll = new Carousel("route-scroll");
            routeScroll.SetHorizontal(true);
            var card = Banner.DimCard("route-card");
            var title = Ui.FancyHeader("ROUTE FROM TOWN");
            title.AddToClassList("route-title");
            card.Add(title);
            var route = Ui.Div("route");
            for (int i = 0; i < game.Content.AreaList.Count; i++)
            {
                var a = game.Content.AreaList[i];
                if (i > 0) route.Add(Ui.Div("route-link"));
                var stop = new AreaStop { Area = a, Root = Ui.Div("route-stop") };
                var icon = Ui.Div("banner-well", "route-well");
                var glow = Ui.Div("route-glow");
                glow.pickingMode = PickingMode.Ignore;
                icon.Add(glow);
                icon.Add(Art.Sprite(a.MonsterIds.Count > 0 ? Art.Monster(a.MonsterIds[0]) : null, 40, a.Name, "route-sprite"));
                icon.Add(Art.Sprite(Art.Load("Ui", "lock"), 0, "Locked", "route-lock"));
                var tab = Ui.Div("route-tab");
                tab.Add(Art.Sprite(Art.Load("Ui", "chevron_down"), 0, "v", "route-tab-icon"));
                icon.Add(tab);
                stop.Root.Add(icon);
                stop.Root.Add(Ui.Text(a.Name, "route-name"));
                stop.Sub = Ui.Text("", "route-sub");
                stop.Root.Add(stop.Sub);
                stop.Kills = new Bar("route-kills");
                stop.Root.Add(stop.Kills);
                Ui.OnClick(stop.Root, e => PickArea(a));
                HoverCard.Hint(stop.Root, a.Flavour);
                route.Add(stop.Root);
                stops.Add(stop);
            }
            routeScroll.Add(route);
            card.Add(routeScroll);
            parent.Add(card);
        }

        /// <summary>An area's icon was clicked: its monsters come out, or go in if they were out.</summary>
        void PickArea(AreaDef area)
        {
            if (area != selectedArea)
            {
                selectedArea = area;
                foesOpen = true;
                areaPicked = UnityEngine.Time.unscaledTime;
            }
            else if (Ui.TooSoon(areaPicked)) return;
            else foesOpen = !foesOpen;
            UiSound.Fold(foesOpen);
        }

        /// <summary>The monsters' box: the area's name, its flavour and why it's locked, then a card per monster. As wide as
        /// its cards, so the area's scene shows beside it.</summary>
        void BuildFoes(VisualElement parent)
        {
            var foes = Ui.Div("combat-foes");
            var head = Ui.Div("foes-head");
            areaTitle = Ui.Text("", "foes-name");
            areaFlavour = Ui.Text("", "foes-flavour");
            areaLock = Ui.Text("", "foes-lock");
            head.Add(areaTitle);
            head.Add(areaFlavour);
            foes.Add(head);
            foes.Add(areaLock);
            var list = Ui.Div("card-grid", "monster-grid");
            foreach (var m in game.Content.MonsterList) if (game.Content.DungeonOf(m.Id) == null) list.Add(MonsterCard(m));
            foes.Add(list);
            foesDrawer = Drawer(foes, "foes-drawer", out foesBody);
            parent.Add(foesDrawer);
        }

        /// <summary>Slides the monsters to where <see cref="foesOpen"/> says. Another area's: the old ones go in first, then
        /// the box comes out with the new.</summary>
        void MoveFoes()
        {
            if (foesShown == null) foesShown = selectedArea; // the page's first look: nothing to put away
            if (foesShown != selectedArea)
            {
                FoldMotion.Set(foesDrawer, foesBody, false, SwapSeconds);
                if (foesDrawer.ClassListContains("folding")) return;
                foesShown = selectedArea;
            }
            FoldMotion.Set(foesDrawer, foesBody, foesOpen);
        }

        /// <summary>Route stops (open, locked with progress, where you fight) and the box of monsters. The selection follows
        /// the fight when it changes; otherwise it starts on the furthest open area.</summary>
        void RefreshRoute(CombatAction ca)
        {
            var c = game.Content;
            var st = game.State;
            string fighting = ca != null ? ca.Monster.Id : null;
            if (fighting != followedMonster)
            {
                followedMonster = fighting;
                var here = c.AreaOf(fighting);
                if (here != null) selectedArea = here;
            }
            if (selectedArea == null)
                foreach (var a in c.AreaList) if (Areas.IsOpen(st, a)) selectedArea = a;
            MoveFoes();
            var fightArea = c.AreaOf(fighting);
            long progress = 0;
            foreach (var s in stops) progress = progress * 31 + Areas.Progress(st, s.Area) + (Areas.IsOpen(st, s.Area) ? 1000 : 0);
            if (!new Stamp().Add(selectedArea).Add(foesShown).Add(foesOpen).Add(fightArea).Add(progress).Add(Tutorial.Current(c, st)).Changed(ref areaStamp)) return;

            foreach (var s in stops)
            {
                var a = s.Area;
                bool open = Areas.IsOpen(st, a);
                s.Root.EnableInClassList("locked", !open);
                s.Root.EnableInClassList("selected", a == selectedArea);
                s.Root.EnableInClassList("open", a == selectedArea && foesOpen);
                s.Root.EnableInClassList("here", a == fightArea);
                Ui.SetText(s.Sub, open ? (a.Leagues == 0 ? "In town" : a.Leagues + " league" + (a.Leagues == 1 ? "" : "s"))
                    : Areas.Progress(st, a) + " / " + a.UnlockKills + " kills");
                bool started = !open && a.UnlockKills > 0 && Areas.Progress(st, a) > 0;
                if (started) s.Kills.Set((double)Areas.Progress(st, a) / a.UnlockKills);
                Ui.Show(s.Kills, started);
            }
            if (foesShown == null) return;
            Ui.SetText(areaTitle, foesShown.Name);
            Ui.SetText(areaFlavour, foesShown.Flavour);
            bool lockedArea = !Areas.IsOpen(st, foesShown);
            Ui.SetText(areaLock, lockedArea && foesShown.UnlockArea != null
                ? "Locked: " + Areas.Requirement(foesShown) + " to travel here (" + Areas.Progress(st, foesShown) + "/" + foesShown.UnlockKills + ")" : "");
            Ui.Show(areaLock, lockedArea);
            foreach (var kv in monsterCards)
            {
                Ui.Show(kv.Value, c.AreaOf(kv.Key.Id) == foesShown && Tutorial.ShowsMonster(c, st, kv.Key.Id));
                kv.Value.EnableInClassList("locked", lockedArea);
            }
        }
    }
}
