namespace Lemrov
{
    public sealed partial class Game
    {
        // ---------------- Cartography (Cartography.cs: the world map, what's in reach, targets) ----------------

        /// <summary>The tile a survey node works next (<see cref="Cartography.Target"/>); NoTile when patrolling.</summary>
        public int SurveyTarget(NodeDef node) { return Cartography.Target(Content, State, node); }

        /// <summary>
        /// Point a survey node at a tile of its terrain that's in reach, from its next survey on. Surveys already
        /// done on the old target stay on that tile. False if the tile isn't the node's terrain, or is neither in reach
        /// nor an open point of interest.
        /// </summary>
        public bool SetSurveyTarget(string nodeId, int tile)
        {
            var node = Cartography.SurveyNode(Content, nodeId);
            if (node == null || !Cartography.Works(node.Survey, tile)) return false;
            if (!Cartography.InReach(Content, State, tile) && !Cartography.PoiOpen(Content, State, Content.PoiAt(tile))) return false;
            State.SurveyTargets[nodeId] = tile;
            return true;
        }

        /// <summary>The tile the map asks a new player to click: the first open land's next tile. NoTile once they have
        /// clicked one (<see cref="MapTileClicked"/>; kept in the save), or with nothing left to chart.</summary>
        public int MapHintTile()
        {
            if (State.Tutorial.TipsSeen.Contains(Tips.MapTile)) return Cartography.NoTile;
            foreach (var n in Content.Skill(Cartography.SkillId).Nodes)
            {
                if (n.Survey == null || NodeLocked(n)) continue;
                int t = SurveyTarget(n);
                if (Cartography.InReach(Content, State, t)) return t;
            }
            return Cartography.NoTile;
        }

        /// <summary>The player clicked a tile they can work: the map never asks again.</summary>
        public void MapTileClicked() { Tips.MarkSeen(State, Tips.MapTile); }

        /// <summary>One survey done by the player (SkillAction): count it on the target tile and chart it when it's due.</summary>
        internal void Survey(NodeDef node, ActionCompletedInfo info)
        {
            int tile = SurveyTarget(node);
            info.SurveyedTile = tile;
            if (tile == Cartography.NoTile) return; // patrolling charted land: XP and loot only
            double twice = Gloves.Value(Content, State, node.SkillId, GlovePerk.Pathfinder);
            int step = twice > 0 && Rng.NextDouble() < twice ? 2 : 1; // the Pathfinder gloves
            if (Cartography.Charted(State, tile)) { Explore(node, Content.PoiAt(tile), step, info); return; }
            int done = Cartography.Surveys(State, tile) + step;
            if (done < Cartography.SurveysNeeded(Content, State, tile)) { State.MapSurveys[tile] = done; return; }
            State.MapSurveys.Remove(tile);
            if (WorldMap.IsSea(tile))
            {
                info.Landfall = Cartography.Landfall(State, tile);
                State.SeaCharted.Add(tile);
            }
            else
            {
                var hidden = Content.HiddenAt(tile);
                if (hidden != null && !Cartography.Known(State, hidden)) info.FoundNode = hidden; // the surprise on this tile
                State.MapCharted.Add(tile);
                State.Stats.Add(Stat.TilesCharted, 1);
            }
            State.SurveyTargets.Remove(node.Id); // the next survey picks the nearest again
            InvalidateStats(); // what's in reach (and so which survey nodes are open) moved
            info.Charted = true;
            Drop find;
            if (Cartography.Find(tile, out find)) RollDrop(find, 1, info.Gained, Rng);
        }

        /// <summary>A survey on a point of interest (Target only gives a charted tile for an open one): explored on the
        /// last, with its reward and bonus XP.</summary>
        void Explore(NodeDef node, PoiDef poi, int step, ActionCompletedInfo info)
        {
            if (poi == null) return;
            info.Poi = poi;
            int done = Cartography.PoiProgress(State, poi) + step;
            if (done < Cartography.PoiSurveysNeeded(Content, State, poi)) { State.PoiProgress[poi.Id] = done; return; }
            State.PoiProgress.Remove(poi.Id);
            State.PoisExplored.Add(poi.Id);
            State.SurveyTargets.Remove(node.Id);
            State.Stats.Add(Stat.PoisExplored, 1);
            InvalidateStats();
            info.PoiExplored = true;
            RollDrops(poi.Reward, 1, info.Gained);
            AddXp(Cartography.SkillId, poi.Xp, XpCharges.None);
        }

        /// <summary>The last remark said at each edge site (an index into WorldEdge.Remarks; not saved).</summary>
        readonly int[] lastRemark = { -1, -1, -1 };

        /// <summary>One try at the ice wall or the firmament (WorldEdge): it never charts, but the player says something
        /// (on their own tries; hired crew stay quiet), and the first try there gives its item. Call before the action is counted.</summary>
        internal void EdgeTry(NodeDef node, ActionCompletedInfo info)
        {
            int k = (int)node.Edge;
            if (info.Member == 0) info.Remark = WorldEdge.Remark(node.Edge, Rng, ref lastRemark[k]); // you say it, not your crew
            if (State.Stats.Get(Stat.NodeActions(node.Id)) > 0) return;
            info.EdgeFirst = true;
            GainDrop(WorldEdge.FirstItem(node.Edge), 1, info.Gained, Rng);
        }

        /// <summary>Cartography: go on to the next tile after charting one (else the survey stops there).</summary>
        public void SetAutoExplore(bool on) { State.MapAutoExplore = on; }
        /// <summary>Kills use scouting reports (on, the default) or keep them in the bank.</summary>
        public void SetScoutingReports(bool on) { State.ScoutingReportsOff = !on; }

        /// <summary>Dev tool: chart the whole map.</summary>
        public void DevChartMap()
        {
            for (int i = 0; i < WorldMap.Tiles; i++)
            {
                if (WorldMap.Chartable(i)) State.MapCharted.Add(i);
                else if (WorldMap.IsSea(i)) State.SeaCharted.Add(i);
            }
            State.MapSurveys.Clear();
            State.SurveyTargets.Clear();
            InvalidateStats();
        }
    }
}
