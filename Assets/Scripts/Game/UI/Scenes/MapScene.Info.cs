using System.Collections.Generic;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The drawer about the picked tile, in the banner look (open only while a tile is picked; its close box unpicks):
    /// a status tag and the tile, the node's framed portrait with its LV tag, the place's name and land, its text and why
    /// it's locked, an ActionTimer and the surveys count, a point of interest's reward tags, what charting this land opens
    /// in other skills, and the main action as a big gold ribbon at the bottom (Survey here / Survey faster / Explore /
    /// Patrol). Also the map's legend and the two progress chips (all land, points of interest) for the skill header.
    /// </summary>
    public sealed partial class MapScene
    {
        VisualElement info, infoHero, infoNodeArt, infoRewards, infoRewardSlots, infoRibbon, infoGives;
        Label infoRewardNote;
        Label infoStatus, infoCoord, infoTitle, infoLand, infoText, infoWhy, infoCount, infoLevel, infoHint, infoGivesText;
        Button infoAct;
        ActionTimer infoTimer;
        Bar countBar;
        PoiDef rewardsFor;
        bool rewardsBuilt;
        long timerStamp, progressStamp;

        /// <summary>"All land" and "Points of interest" chips with a thin bar each: the skill panel puts them in its header.</summary>
        public VisualElement Progress { get; private set; }
        Bar totalBar, poiBar, seaBar;
        Label totalValue, poiValue, seaValue;

        VisualElement BuildInfo()
        {
            var box = Banner.Card("map-drawer");
            // While the shown tile is the one being surveyed, a click anywhere on the drawer works faster, like the
            // ribbon (its buttons keep their own clicks).
            Ui.OnClick(box, e =>
            {
                for (var el = e.target as VisualElement; el != null && el != box; el = el.parent) if (el is Button) return;
                int target = Target();
                if (picked != Cartography.NoTile && picked == target) Act();
                else if (edgePick != EdgeSite.None && ActiveEdge() != null && ActiveEdge() == EdgeNode(edgePick)) EdgeAct();
            });
            box.Add(Ui.CloseBtn(Unpick, "Close", "map-drawer-close"));
            var head = Ui.Div("row", "map-info-head");
            infoStatus = Banner.Tag("", "map-info-status");
            infoCoord = Ui.Text("", "map-info-coord");
            head.Add(infoStatus);
            head.Add(infoCoord);
            box.Add(head);

            infoHero = Ui.Div("map-info-hero");
            infoNodeArt = Art.Slot(0, "map-info-sprite");
            infoHero.Add(Banner.Portrait(infoNodeArt, "LV 1", out infoLevel, "map-info-portrait"));
            box.Add(infoHero);
            infoTitle = Ui.Text("", "h1", "map-info-title");
            box.Add(infoTitle);
            infoLand = Ui.Text("", "map-info-land");
            box.Add(infoLand);
            infoText = Ui.Text("", "map-info-text");
            box.Add(infoText);
            infoWhy = Ui.Text("", "map-info-why");
            box.Add(infoWhy);

            infoTimer = new ActionTimer("action-timer-inline", "map-info-timer");
            box.Add(infoTimer);
            countBar = new Bar("map-info-count");
            infoCount = Ui.Text("", "map-info-count-text");
            countBar.Add(infoCount);
            box.Add(countBar);

            // A point of interest's reward: a "REWARD · one-time" section title, then a slot per item and one for the XP.
            infoRewards = Ui.Div("map-info-rewards");
            infoRewards.Add(Banner.Section("Reward", out infoRewardNote, "map-info-rewards-title"));
            infoRewardSlots = Ui.Div("row", "map-info-reward-slots");
            infoRewards.Add(infoRewardSlots);
            box.Add(infoRewards);
            infoGives = Ui.Div("map-info-gives");
            infoGivesText = Ui.Text("", "map-info-gives-text");
            infoGives.Add(infoGivesText);
            box.Add(infoGives);

            box.Add(Ui.Div("map-info-gap"));
            infoAct = Ui.Btn("", Act, "btn-primary", "map-info-act");
            infoRibbon = Banner.Ribbon(infoAct, "map-info-ribbon");
            box.Add(infoRibbon);
            infoHint = Ui.Text("", "map-info-hint");
            box.Add(infoHint);
            box.Add(BuildDrawerQueue());
            return box;
        }

        static VisualElement BuildLegend()
        {
            var legend = Ui.Div("row", "map-legend");
            Ui.NoPicking(legend);
            foreach (var l in new[] { new[] { "charted", "Charted" }, new[] { "reach", "In reach" }, new[] { "locked", "Locked" }, new[] { "sea", "Sea (Sailing)" }, new[] { "poi", "Point of interest" } })
            {
                var item = Ui.Div("row", "map-legend-item");
                item.Add(Ui.Div("map-legend-swatch", "map-legend-" + l[0]));
                item.Add(Ui.Text(l[1], "map-legend-text"));
                legend.Add(item);
            }
            Ui.MarkEnds(legend);
            return legend;
        }

        VisualElement BuildProgress()
        {
            var row = Ui.Div("row", "map-progress");
            row.Add(Chip("Land", out totalBar, out totalValue));
            row.Add(Chip("Sea", out seaBar, out seaValue));
            var poi = Chip("Points of interest", out poiBar, out poiValue);
            row.Add(poi);
            poiChip = poi;
            return row;
        }

        static VisualElement Chip(string name, out Bar bar, out Label value)
        {
            var chip = Ui.Div("row", "map-progress-chip");
            chip.Add(Ui.Text(name, "map-progress-name"));
            bar = new Bar("map-progress-bar");
            chip.Add(bar);
            value = Ui.Text("", "map-progress-value");
            chip.Add(value);
            return chip;
        }

        VisualElement poiChip;
        string poiHint;

        void RefreshProgress()
        {
            var st = game.State;
            if (!new Stamp().Add(st.MapCharted.Count).Add(st.SeaCharted.Count).Add(st.PoisExplored.Count).Changed(ref progressStamp)) return;
            // How much world there is stays a mystery ("?"); the bars still fill toward it.
            int total = Cartography.ChartableTotal(), charted = Cartography.ChartedTotal(st);
            Ui.SetText(totalValue, charted + " / ?");
            totalBar.Set((double)charted / total);
            int sea = Cartography.SeaChartedTotal(st);
            Ui.SetText(seaValue, sea.ToString());
            seaBar.Set((double)sea / WorldMap.SeaTiles.Count);
            int found = 0;
            foreach (var p in game.Content.PoiList) if (Cartography.PoiFound(st, p)) found++;
            int pois = game.Content.PoiList.Count;
            Ui.SetText(poiValue, found + " / " + pois);
            poiBar.Set(pois > 0 ? (double)found / pois : 0);
            string ph = found + " found, " + st.PoisExplored.Count + " explored";
            if (ph != poiHint) { poiHint = ph; HoverCard.Hint(poiChip, ph); }
        }

        /// <summary>The timer fills with the survey while the shown tile is the one being worked on.</summary>
        void RefreshTimer(int t, int target)
        {
            var sa = game.CurrentAction as SkillAction;
            bool working = t == target && sa != null && sa.Node.Survey != null;
            infoTimer.Set(working ? sa.Progress01 : 0);
            if (!new Stamp().Add(t).Add(game.StatVersion).Changed(ref timerStamp)) return;
            var n = Mappable(t) ? NodeAt(t) : null;
            if (n == null) return;
            var poi = StateOf(t) == TileState.Charted ? FoundPoi(t) : null;
            infoTimer.SetStats(game.ActionSeconds(n), poi != null ? poi.Xp : game.XpPerAction(n));
        }

        void RefreshInfo(int t, int target)
        {
            var st = game.State;
            var active = Active();
            var s = StateOf(t);
            var poi = s == TileState.Charted ? FoundPoi(t) : null;
            bool explored = Cartography.PoiExplored(st, poi);
            string poiLock = Cartography.PoiLock(game.Content, st, poi);
            int done = poi != null ? Cartography.PoiProgress(st, poi) : Mappable(t) ? Cartography.Surveys(st, t) : 0;
            if (!new Stamp().Add(t).Add((long)s).Add(done).Add(target).Add(active).Add(st.MapCharted.Count).Add(st.SeaCharted.Count).Add(st.PoisExplored.Count)
                .Add(st.Areas.Count).Add(st.Level(skill.Id)).Add(st.Level(Cartography.SeaSkillId)).Add(game.StatVersion).Changed(ref infoStamp)) return;
            var n = Mappable(t) ? NodeAt(t) : null;
            bool sea = WorldMap.IsSea(t);
            string tileLock = n != null && s != TileState.Charted ? Cartography.TileLock(game.Content, st, t) : null;
            int tileLevel = n != null ? Cartography.TileLevel(game.Content, t) : 0;
            bool town = WorldMap.At(t) == WorldMap.Town;
            string status = town ? "TOWN" : n == null ? "NO LAND TO CHART"
                : poi != null ? (explored ? "EXPLORED" : t == target ? "EXPLORING" : "POINT OF INTEREST")
                : s == TileState.Charted ? "CHARTED" : s == TileState.Fog ? "UNCHARTED"
                : s == TileState.ReachLocked ? "LOCKED" : s == TileState.Plain ? "OPEN SEA" : t == target ? (sea ? "CHARTING" : "SURVEYING") : "IN REACH";
            Ui.SetText(infoStatus, status);
            infoStatus.EnableInClassList("good", (s == TileState.Charted && (poi == null || explored)) || town);
            infoStatus.EnableInClassList("off", !town && (n == null || s == TileState.Fog || s == TileState.ReachLocked || s == TileState.Plain));
            infoStatus.EnableInClassList("sea", sea);
            infoStatus.EnableInClassList("ice", false);
            Ui.SetText(infoCoord, "TILE " + Coord(t));
            Ui.SetText(infoTitle, poi != null ? poi.Name : PlaceName(t));
            // Under the name: the land (a point of interest's terrain, else the terrain's group: Home Lands ...).
            string land = n == null ? "" : poi != null ? n.Name : sea ? "Sailing · " + (WorldMap.DeepSea(t) ? "deep sea" : "near waters")
                : !WorldMap.InHome(t) ? "Beyond Homeland" : n.Group ?? "";
            string area = AreaName(t); // combat's area here, once open: "Beyond Homeland · Deep Quarry"
            if (area != null) land = land.Length > 0 ? land + " · " + area : area;
            Ui.SetText(infoLand, land.ToUpperInvariant());
            Ui.Show(infoLand, land.Length > 0);
            Ui.SetText(infoText, poi != null ? poi.Description : n != null ? n.Description ?? ""
                : town ? "Home. Already on every map you'll ever draw."
                : WorldMap.At(t) == WorldMap.Isles ? "Little isles off the south coast. Only a boat goes there." : "Open water.");
            string why = null;
            if (poi != null) why = poiLock;
            else if (n != null && s != TileState.Charted)
                why = s == TileState.Fog ? "Out of reach: chart the land next to it first."
                    : s == TileState.Plain ? (game.NodeLockReason(n) ?? "Out of reach: chart the water next to it first.")
                    : game.NodeLockReason(n) ?? tileLock;
            Ui.SetText(infoWhy, why ?? "");
            Ui.Show(infoWhy, why != null);
            RefreshRewards(poi, explored);
            Ui.Show(infoHero, n != null);
            Ui.Show(infoTimer, n != null);
            Ui.Show(countBar, n != null);
            if (n != null)
            {
                Art.Set(infoNodeArt, Art.Node(n));
                Ui.SetText(infoLevel, "LV " + (poi != null ? poi.Level : tileLevel));
                int of = poi != null ? Cartography.PoiSurveysNeeded(game.Content, game.State, poi) : Cartography.SurveysNeeded(game.Content, game.State, t);
                bool full = explored || (poi == null && s == TileState.Charted);
                Ui.SetText(infoCount, poi != null ? (explored ? "EXPLORED" : "EXPLORE " + done + " / " + of)
                    : s == TileState.Charted ? "CHARTED" : (sea ? "SOUNDINGS " : "SURVEYS ") + done + " / " + of);
                countBar.Set(full ? 1 : (double)done / of);
            }
            string gives = n != null && poi == null ? Gives(n) : null;
            Ui.SetText(infoGivesText, gives ?? "");
            Ui.Show(infoGives, gives != null);

            bool canAct;
            string act, hint = null;
            if (poi != null && !explored)
            {
                canAct = poiLock == null && !game.NodeLocked(n);
                act = t == target ? "Explore faster" : "Explore";
                hint = canAct ? (t == target ? "Click anywhere here to work faster" : "Or click the sign again") : "Once explored, the sign fades";
            }
            else
            {
                bool patrolling = s == TileState.Charted && active == n && target == Cartography.NoTile;
                bool locked = n != null && (game.NodeLocked(n) || (s != TileState.Charted && tileLock != null));
                canAct = n != null && !locked && (s == TileState.Reach || s == TileState.Charted) && !patrolling;
                int need = n != null && game.NodeLocked(n) ? n.LevelRequired : tileLevel;
                int left = n != null ? need - st.Level(n.SkillId) : 0;
                act = locked && s != TileState.Charted ? (left > 0 ? "Level " + need : "Locked")
                    : s == TileState.Charted ? (patrolling ? "Patrolling" : sea ? "Charted" : "Patrol " + (n != null ? n.Name : ""))
                    : t == target ? (sea ? "Sail faster" : "Survey faster") : sea ? "Set sail" : "Survey here";
                if (sea && s == TileState.Charted) canAct = false; // charted water has nothing to patrol
                if (canAct && s == TileState.Reach) hint = t == target ? "Click anywhere here to work faster" : sea ? "Sailing: chart this stretch of sea" : "Or click the tile again";
                else if (locked && s != TileState.Charted && left > 0) hint = left == 1 ? "1 level to go" : left + " levels to go";
            }
            info.EnableInClassList("working", t == target && target != Cartography.NoTile);
            Ui.SetText(infoAct, act.ToUpperInvariant());
            infoAct.SetEnabled(canAct);
            infoAct.EnableInClassList("btn-primary", canAct);
            infoAct.EnableInClassList("btn-secondary", !canAct);
            infoRibbon.EnableInClassList("off", !canAct);
            infoRibbon.EnableInClassList("long", act.Length > 14);
            Ui.Show(infoRibbon, n != null);
            Ui.SetText(infoHint, hint ?? "");
            Ui.Show(infoHint, hint != null);
        }

        /// <summary>This land's tiles charted, and what charting them opens in other skills (NodeDef.RequiresCharted):
        /// "Grassland: 12 / 71 tiles charted. Chart 5 to open the Copper Hills Seam in Mining."</summary>
        string Gives(NodeDef n)
        {
            char terrain = n.Survey.Terrain;
            if (terrain == Cartography.SeaTerrain)
                return "Sea charted: " + Cartography.SeaChartedTotal(game.State) + ". Reach land across the water and it's a landfall: Cartography can survey it.";
            int c = Cartography.ChartedCount(game.State, terrain), all = WorldMap.TilesOf(terrain).Count;
            var text = n.Name + ": " + c + " / " + all + " tiles charted.";
            foreach (var sk in game.Content.SkillList)
                foreach (var o in sk.Nodes)
                {
                    if (o.RequiresCharted != terrain) continue;
                    text += c >= o.RequiresChartedTiles
                        ? " Opened the " + o.Name + " in " + sk.Name + "."
                        : " Chart " + o.RequiresChartedTiles + " to open the " + o.Name + " in " + sk.Name + ".";
                }
            return text;
        }

        /// <summary>A point of interest's reward as slots (the item in a well, its amount on a gold badge, the name under
        /// it; the XP last); rebuilt only when the point changes. Once explored the slots dim and the note says "found".</summary>
        void RefreshRewards(PoiDef poi, bool explored)
        {
            Ui.Show(infoRewards, poi != null);
            if (rewardsBuilt && poi == rewardsFor && infoRewards.ClassListContains("found") == explored) return;
            rewardsBuilt = true;
            rewardsFor = poi;
            infoRewards.EnableInClassList("found", explored);
            infoRewardSlots.Clear();
            if (poi == null) return;
            Ui.SetText(infoRewardNote, explored ? "found" : "one-time");
            if (poi.Id == Shack.PoiId) // the shack teaches Construction and becomes your home (Shack.cs)
            {
                var learn = RewardSlot(Art.Skill(Home.SkillId), "", "Learn Construction");
                learn.AddToClassList("map-info-reward-skill");
                HoverCard.Attach(learn, WikiKind.Skill, Home.SkillId);
                infoRewardSlots.Add(learn);
                infoRewardSlots.Add(RewardSlot(Art.Skill("home"), "", "A home"));
            }
            var dungeon = game.Content.DungeonAt(poi.Id);
            if (dungeon != null)
            {
                var open = RewardSlot(Art.Skill("dungeon"), "", "Its dungeon");
                open.AddToClassList("map-info-reward-skill");
                HoverCard.Hint(open, "Opens the " + dungeon.Name + " under Combat, Dungeons");
                infoRewardSlots.Add(open);
            }
            foreach (var d in poi.Reward)
            {
                var item = game.Content.Item(d.ItemId);
                string name = item != null ? item.Name : d.ItemId;
                var slot = RewardSlot(Art.Item(d.ItemId), Format.Whole(d.Min), d.ItemId == ItemIds.Coins ? "Coins" : name);
                HoverCard.Attach(slot, WikiKind.Item, d.ItemId);
                infoRewardSlots.Add(slot);
            }
            infoRewardSlots.Add(RewardSlot(Art.Load("Ui", "icon_xp"), Format.Whole(poi.Xp), "XP"));
        }

        static VisualElement RewardSlot(UnityEngine.Texture2D art, string amount, string name)
        {
            var slot = Ui.Div("map-info-reward");
            var well = Banner.Well(Art.Sprite(art, 0, name), "map-info-reward-well");
            well.Add(Ui.Text(amount, "map-info-reward-amount"));
            slot.Add(well);
            slot.Add(Ui.Text(name, "map-info-reward-name"));
            return slot;
        }
    }
}
