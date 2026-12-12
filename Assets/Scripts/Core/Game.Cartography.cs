namespace Rovlem
{
    public sealed partial class Game
    {
        // ---------------- Cartography (Cartography.cs: the world map, what's in reach, targets) ----------------

        /// <summary>The tile a survey node works next (<see cref="Cartography.Target"/>); NoTile when patrolling.</summary>
        public int SurveyTarget(NodeDef node) { return Cartography.Target(Content, State, node); }

        /// <summary>
        /// Point a survey node at a tile of its terrain that's in reach, from its next survey on. Surveys already
        /// done on the old target stay on that tile. False if the tile isn't the node's terrain or isn't in reach.
        /// </summary>
        public bool SetSurveyTarget(string nodeId, int tile)
        {
            var node = Content.Node(Cartography.SkillId, nodeId);
            if (node == null || node.Survey == null || !WorldMap.InRange(tile)) return false;
            if (WorldMap.At(tile) != node.Survey.Terrain || !Cartography.InReach(Content, State, tile)) return false;
            State.SurveyTargets[nodeId] = tile;
            return true;
        }

        /// <summary>One survey done by the player (SkillAction): count it on the target tile and chart it when it's due.</summary>
        internal void Survey(NodeDef node, ActionCompletedInfo info)
        {
            int tile = SurveyTarget(node);
            info.SurveyedTile = tile;
            if (tile == Cartography.NoTile) return; // patrolling charted land: XP and loot only
            int done = Cartography.Surveys(State, tile) + 1;
            double twice = Gloves.Value(Content, State, node.SkillId, GlovePerk.Pathfinder);
            if (twice > 0 && Rng.NextDouble() < twice) done++; // the Pathfinder gloves
            if (done < Cartography.SurveysPerTile) { State.MapSurveys[tile] = done; return; }
            State.MapSurveys.Remove(tile);
            State.MapCharted.Add(tile);
            State.SurveyTargets.Remove(node.Id); // the next survey picks the nearest again
            State.Stats.Add(Stat.TilesCharted, 1);
            info.Charted = true;
            Drop find;
            if (Cartography.Find(tile, out find)) RollDrops(new[] { find }, 1, info.Gained);
        }

        /// <summary>Dev tool: chart the whole map.</summary>
        public void DevChartMap()
        {
            for (int i = 0; i < WorldMap.Tiles; i++) if (WorldMap.Chartable(i)) State.MapCharted.Add(i);
            State.MapSurveys.Clear();
            State.SurveyTargets.Clear();
        }
    }
}
