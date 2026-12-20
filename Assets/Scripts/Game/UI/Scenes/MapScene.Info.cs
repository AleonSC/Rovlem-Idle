using System.Collections.Generic;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The expanded map's side panel about the picked tile, in the banner look: a status tag and the tile, the place's
    /// name and text, its node in a framed portrait (LV tag, ActionTimer, surveys count), a point of interest's reward
    /// tags, the main action as a big gold ribbon (Survey here / Survey faster / Explore / Patrol), a PROGRESS section
    /// (this land, all land, points of interest) and the legend.
    /// </summary>
    public sealed partial class MapScene
    {
        VisualElement info, infoNode, infoNodeArt, infoRewards, infoRibbon, terrainRow;
        Label infoStatus, infoCoord, infoTitle, infoText, infoWhy, infoNodeName, infoCount, infoLevel, infoHint;
        Label terrainName, terrainValue, totalValue, poiValue;
        Button infoAct;
        ActionTimer infoTimer;
        Bar countBar, terrainBar, totalBar, poiBar;
        PoiDef rewardsFor;
        bool rewardsBuilt;
        long timerStamp;

        VisualElement BuildInfo()
        {
            var box = Ui.Div("map-info");
            var head = Ui.Div("row", "map-info-head");
            infoStatus = Banner.Tag("", "map-info-status");
            infoCoord = Ui.Text("", "map-info-coord");
            head.Add(infoStatus);
            head.Add(infoCoord);
            box.Add(head);
            infoTitle = Ui.Text("", "h1", "map-info-title");
            box.Add(infoTitle);
            infoText = Ui.Text("", "map-info-text");
            box.Add(infoText);
            infoWhy = Ui.Text("", "map-info-why");
            box.Add(infoWhy);

            infoNode = Banner.DimCard("row", "map-info-node");
            infoNodeArt = Art.Slot(0, "map-info-sprite");
            infoNode.Add(Banner.Portrait(infoNodeArt, "LV 1", out infoLevel, "map-info-portrait"));
            var col = Ui.Div("map-info-col");
            infoNodeName = Ui.Text("", "h2", "map-info-node-name");
            col.Add(infoNodeName);
            infoTimer = new ActionTimer("action-timer-inline", "map-info-timer");
            col.Add(infoTimer);
            countBar = new Bar("map-info-count");
            infoCount = Ui.Text("", "map-info-count-text");
            countBar.Add(infoCount);
            col.Add(countBar);
            infoNode.Add(col);
            box.Add(infoNode);

            infoRewards = Ui.Div("row", "map-info-rewards");
            box.Add(infoRewards);

            infoAct = Ui.Btn("", Act, "btn-primary", "map-info-act");
            infoRibbon = Banner.Ribbon(infoAct, "map-info-ribbon");
            box.Add(infoRibbon);
            infoHint = Ui.Text("", "map-info-hint");
            box.Add(infoHint);

            box.Add(Banner.Section("Progress", null, "map-info-section"));
            terrainRow = ProgressRow("", out terrainName, out terrainBar, out terrainValue);
            box.Add(terrainRow);
            Label n;
            box.Add(ProgressRow("All land charted", out n, out totalBar, out totalValue));
            var poiRow = ProgressRow("Points of interest", out n, out poiBar, out poiValue);
            box.Add(poiRow);
            poiRowHint = poiRow;

            var legend = Ui.Div("row", "map-legend");
            foreach (var l in new[] { new[] { "charted", "Charted" }, new[] { "reach", "In reach" }, new[] { "locked", "Locked" }, new[] { "fog", "Uncharted" }, new[] { "poi", "Point of interest" } })
            {
                var item = Ui.Div("row", "map-legend-item");
                item.Add(Ui.Div("map-legend-swatch", "map-legend-" + l[0]));
                item.Add(Ui.Text(l[1], "map-legend-text"));
                legend.Add(item);
            }
            box.Add(legend);
            return box;
        }

        VisualElement poiRowHint;
        string poiHint;

        static VisualElement ProgressRow(string name, out Label nameLabel, out Bar bar, out Label value)
        {
            var row = Ui.Div("row", "map-progress-row");
            nameLabel = Ui.Text(name, "map-progress-name");
            row.Add(nameLabel);
            bar = new Bar("map-progress-bar");
            row.Add(bar);
            value = Ui.Text("", "map-progress-value");
            row.Add(value);
            return row;
        }

        /// <summary>The timer fills with the survey while the shown tile is the one being worked on.</summary>
        void RefreshTimer(int t, int target)
        {
            var sa = game.CurrentAction as SkillAction;
            bool working = t == target && sa != null && sa.Skill == skill;
            infoTimer.Set(working ? sa.Progress01 : 0);
            if (!new Stamp().Add(t).Add(game.StatVersion).Changed(ref timerStamp)) return;
            var n = WorldMap.Chartable(t) ? NodeAt(t) : null;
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
            int done = poi != null ? Cartography.PoiProgress(st, poi) : WorldMap.Chartable(t) ? Cartography.Surveys(st, t) : 0;
            if (!new Stamp().Add(t).Add((long)s).Add(done).Add(target).Add(active).Add(st.MapCharted.Count).Add(st.PoisExplored.Count)
                .Add(st.Level(skill.Id)).Add(game.StatVersion).Changed(ref infoStamp)) return;
            var n = WorldMap.Chartable(t) ? NodeAt(t) : null;
            bool town = WorldMap.At(t) == WorldMap.Town;
            string status = town ? "TOWN" : n == null ? "NO LAND TO CHART"
                : poi != null ? (explored ? "EXPLORED" : t == target ? "EXPLORING" : "POINT OF INTEREST")
                : s == TileState.Charted ? "CHARTED" : s == TileState.Fog ? "UNCHARTED" : t == target ? "SURVEYING" : "IN REACH";
            Ui.SetText(infoStatus, status);
            infoStatus.EnableInClassList("good", (s == TileState.Charted && (poi == null || explored)) || town);
            infoStatus.EnableInClassList("off", !town && (n == null || s == TileState.Fog));
            Ui.SetText(infoCoord, "TILE " + Coord(t));
            Ui.SetText(infoTitle, poi != null ? poi.Name : PlaceName(t));
            Ui.SetText(infoText, poi != null ? poi.Description : n != null ? n.Description ?? ""
                : town ? "Home. Already on every map you'll ever draw."
                : WorldMap.At(t) == WorldMap.Isles ? "Little isles off the south coast. Only a boat goes there." : "Open water.");
            string why = null;
            if (poi != null) why = poiLock;
            else if (n != null && s != TileState.Charted)
                why = s == TileState.Fog ? "Out of reach: chart the land next to it first." : game.NodeLockReason(n);
            Ui.SetText(infoWhy, why ?? "");
            Ui.Show(infoWhy, why != null);
            RefreshRewards(poi, explored);
            Ui.Show(infoNode, n != null);
            if (n != null)
            {
                Art.Set(infoNodeArt, Art.Node(n));
                Ui.SetText(infoLevel, "LV " + (poi != null ? poi.Level : n.LevelRequired));
                Ui.SetText(infoNodeName, poi != null ? poi.Verb : n.Name);
                int of = poi != null ? Cartography.PoiSurveys(game.Content, poi) : Cartography.SurveysToChart(game.Content, t);
                bool full = explored || (poi == null && s == TileState.Charted);
                Ui.SetText(infoCount, poi != null ? (explored ? "EXPLORED" : "EXPLORE " + done + " / " + of)
                    : s == TileState.Charted ? "CHARTED" : "SURVEYS " + done + " / " + of);
                countBar.Set(full ? 1 : (double)done / of);
            }

            bool canAct;
            string act, hint = null;
            if (poi != null && !explored)
            {
                canAct = poiLock == null && !game.NodeLocked(n);
                act = t == target ? "Explore faster" : "Explore";
                if (canAct) hint = t == target ? "Each click adds a little progress" : "Or click the sign again";
            }
            else
            {
                bool patrolling = s == TileState.Charted && active == n && target == Cartography.NoTile;
                canAct = n != null && !game.NodeLocked(n) && (s == TileState.Reach || s == TileState.Charted) && !patrolling;
                act = s == TileState.Charted ? (patrolling ? "Patrolling" : "Patrol " + (n != null ? n.Name : ""))
                    : t == target ? "Survey faster" : "Survey here";
                if (canAct && s == TileState.Reach) hint = t == target ? "Each click adds a little progress" : "Or click the tile again";
            }
            Ui.SetText(infoAct, act.ToUpperInvariant());
            infoAct.SetEnabled(canAct);
            infoAct.EnableInClassList("btn-primary", canAct);
            infoAct.EnableInClassList("btn-secondary", !canAct);
            infoRibbon.EnableInClassList("off", !canAct);
            infoRibbon.EnableInClassList("long", act.Length > 14);
            Ui.Show(infoRibbon, n != null);
            Ui.SetText(infoHint, hint ?? "");
            Ui.Show(infoHint, hint != null);

            Ui.Show(terrainRow, n != null);
            if (n != null)
            {
                int c = Cartography.ChartedCount(st, n.Survey.Terrain), all = WorldMap.TilesOf(n.Survey.Terrain).Count;
                Ui.SetText(terrainName, n.Name + " tiles");
                Ui.SetText(terrainValue, c + " / " + all);
                terrainBar.Set(all > 0 ? (double)c / all : 0);
            }
            int total = Cartography.ChartableTotal(), charted = Cartography.ChartedTotal(st);
            Ui.SetText(totalValue, charted + " / " + total);
            totalBar.Set((double)charted / total);
            int found = 0;
            foreach (var p in game.Content.PoiList) if (Cartography.PoiFound(st, p)) found++;
            int pois = game.Content.PoiList.Count;
            Ui.SetText(poiValue, found + " / " + pois);
            poiBar.Set(pois > 0 ? (double)found / pois : 0);
            string ph = found + " found, " + st.PoisExplored.Count + " explored";
            if (ph != poiHint) { poiHint = ph; HoverCard.Hint(poiRowHint, ph); }
        }

        /// <summary>A point of interest's reward as dim tags (item icon and amount, then the XP); rebuilt only when the
        /// point changes.</summary>
        void RefreshRewards(PoiDef poi, bool explored)
        {
            Ui.Show(infoRewards, poi != null);
            if (rewardsBuilt && poi == rewardsFor && infoRewards.ClassListContains("found") == explored) return;
            rewardsBuilt = true;
            rewardsFor = poi;
            infoRewards.EnableInClassList("found", explored);
            infoRewards.Clear();
            if (poi == null) return;
            infoRewards.Add(Ui.Text(explored ? "FOUND" : "REWARD", "map-info-rewards-label"));
            if (poi.Id == Shack.PoiId) // the shack teaches Construction and becomes your home (Shack.cs)
            {
                Label learn, home;
                infoRewards.Add(Banner.IconTag(Art.Skill(Home.SkillId), "Construction", out learn, "map-info-reward", "map-info-reward-skill"));
                learn.text = "Learn Construction";
                infoRewards.Add(Banner.IconTag(Art.Skill("home"), "Home", out home, "dim", "map-info-reward"));
                home.text = "A home";
            }
            foreach (var d in poi.Reward)
            {
                var item = game.Content.Item(d.ItemId);
                string name = item != null ? item.Name : d.ItemId;
                Label text;
                infoRewards.Add(Banner.IconTag(Art.Item(d.ItemId), name, out text, "dim", "map-info-reward"));
                text.text = d.ItemId == ItemIds.Coins ? Format.Whole(d.Min) : Format.Whole(d.Min) + " " + name;
            }
            Label xp;
            infoRewards.Add(Banner.IconTag(Art.Load("Ui", "icon_xp"), "XP", out xp, "dim", "map-info-reward"));
            xp.text = Format.Whole(poi.Xp) + " xp";
        }
    }
}
