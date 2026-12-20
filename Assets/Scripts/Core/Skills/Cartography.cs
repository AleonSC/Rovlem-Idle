using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>
    /// Cartography survey node (<see cref="NodeDef.Survey"/>): it works the map tiles of one terrain. Each action
    /// surveys the node's target tile; <see cref="Surveys"/> surveys chart it. With nothing left in
    /// reach to chart, the node still trains (patrolling charted land). Rules in <see cref="Cartography"/>.
    /// </summary>
    public sealed class SurveyDef
    {
        /// <summary>The terrain code on <see cref="WorldMap"/> this node charts.</summary>
        public char Terrain;
        /// <summary>Surveys to chart one tile of this terrain (and to explore a point of interest on it): more for
        /// higher land (<see cref="Cartography.SurveysAt"/>), so charting keeps pace with the level curve.</summary>
        public int Surveys = Cartography.BaseSurveys;
        /// <summary>Land you can't walk to (an island at sea): reached only with this skill at <see cref="NeedsRank"/>. Null for none.</summary>
        public string NeedsSkill;
        public int NeedsRank;
        /// <summary>What reaching it takes, for the lock text ("a ship").</summary>
        public string NeedsWhat;
    }

    /// <summary>
    /// The overhead map of the land: a grid of terrain codes, town in the south. Plain data, the same for every
    /// player. Codes: T town (charted from the start), W open sea and I near isles (no land to chart); every other
    /// letter is land charted by the survey node of that terrain.
    /// </summary>
    public static class WorldMap
    {
        public const int Cols = 20, Rows = 15, Tiles = Cols * Rows;
        public const char Town = 'T', Sea = 'W', Isles = 'I';

        static readonly string[] grid =
        {
            "WWWWWWWWWWWWWWWWWWWW",
            "WWWWWGGGGGSSWWWWWWWW",
            "WWWPPPPXXGSSSSSSWZZZ",
            "WWPPPPPGGHSSSSSRSWWW",
            "WWPPPPGGHHHHHGGRGGWW",
            "WGPPMMGHHHHHGGGRRRGW",
            "GGGMMMGHHLKLGGGRGGGW",
            "MMMMMMCCLKKLLFRRFGGG",
            "MMMMMMCCLLLFFFFRFFGG",
            "GGMMMMMGGGCFFFFRRGGW",
            "GGGGGGGGGGGFFFFFFRWW",
            "UGGGGAAGGTTFFFFGGGWW",
            "UUGGGGGGTTTGFWFGGWWW",
            "WWWWWWWWWWWWWWIIWWWW",
            "WWWWWWWWWWWWWWIWWWWW",
        };

        /// <summary>Each tile's neighbours (up, down, left, right) on the map, worked out once.</summary>
        static readonly int[][] neighbours = BuildNeighbours();

        /// <summary>Every tile of each terrain, in map order, worked out once (read-only afterwards, so no lock).</summary>
        static readonly Dictionary<char, List<int>> byTerrain = BuildTerrains();
        static readonly List<int> noTiles = new List<int>();

        /// <summary>Steps from town over land (4-neighbours), or <see cref="Unreachable"/> (sea, or an island).</summary>
        public static readonly int[] Distance = Walk();
        public const int Unreachable = 999;

        public static char At(int tile) { return grid[tile / Cols][tile % Cols]; }
        public static int Tile(int col, int row) { return row * Cols + col; }
        public static int Col(int tile) { return tile % Cols; }
        public static int Row(int tile) { return tile / Cols; }
        public static bool InRange(int tile) { return tile >= 0 && tile < Tiles; }

        /// <summary>Land a survey node can chart (not town, not sea).</summary>
        public static bool Chartable(int tile) { char t = At(tile); return t != Town && t != Sea && t != Isles; }

        /// <summary>The tiles next to <paramref name="tile"/> (up, down, left, right) that are on the map. Shared: don't change it.</summary>
        public static int[] Neighbours(int tile) { return neighbours[tile]; }

        static int[][] BuildNeighbours()
        {
            var all = new int[Tiles][];
            var list = new List<int>(4);
            for (int tile = 0; tile < Tiles; tile++)
            {
                int c = Col(tile), r = Row(tile);
                list.Clear();
                if (r > 0) list.Add(tile - Cols);
                if (r < Rows - 1) list.Add(tile + Cols);
                if (c > 0) list.Add(tile - 1);
                if (c < Cols - 1) list.Add(tile + 1);
                all[tile] = list.ToArray();
            }
            return all;
        }

        /// <summary>Every tile of one terrain, in map order (empty for none). Shared (the map scene asks every frame): don't change it.</summary>
        public static List<int> TilesOf(char terrain)
        {
            List<int> list;
            return byTerrain.TryGetValue(terrain, out list) ? list : noTiles;
        }

        static Dictionary<char, List<int>> BuildTerrains()
        {
            var d = new Dictionary<char, List<int>>();
            for (int i = 0; i < Tiles; i++)
            {
                List<int> list;
                if (!d.TryGetValue(At(i), out list)) d[At(i)] = list = new List<int>();
                list.Add(i);
            }
            return d;
        }

        static int[] Walk()
        {
            var d = new int[Tiles];
            var open = new Queue<int>();
            for (int i = 0; i < Tiles; i++)
            {
                d[i] = Unreachable;
                if (At(i) == Town) { d[i] = 0; open.Enqueue(i); }
            }
            while (open.Count > 0)
            {
                int t = open.Dequeue();
                var next = neighbours[t];
                for (int k = 0; k < next.Length; k++)
                {
                    int n = next[k];
                    if (d[n] == Unreachable && At(n) != Sea && At(n) != Isles) { d[n] = d[t] + 1; open.Enqueue(n); }
                }
            }
            return d;
        }
    }

    /// <summary>
    /// Cartography's rules. A tile is charted once it has had its terrain's <see cref="SurveyDef.Surveys"/> surveys. A survey node can
    /// only survey a tile of its terrain that is in reach: next to a charted tile (town counts), or, for land you
    /// can't walk to, any tile once you can get there (<see cref="SurveyDef.NeedsSkill"/>). Each node keeps a target:
    /// the player's pick, or else the nearest tile in reach. A node with no tile in reach and nothing charted is locked.
    /// Charting a tile (or exploring a point of interest) stops the survey unless <see cref="GameState.MapAutoExplore"/>
    /// is on: then the node goes on to its next target.
    /// </summary>
    public static class Cartography
    {
        public const string SkillId = "cartography";
        /// <summary>Surveys per tile at level 1 (Grassland); each level of the terrain adds 6% (<see cref="SurveysAt"/>).</summary>
        public const int BaseSurveys = 20;
        public const double SurveyGrowth = 1.06;
        /// <summary>Surveys to chart a tile of a terrain whose node needs this level: 20 at 1, ~80 at 25, ~190 at 40,
        /// ~610 at 60, ~2600 at 85. XP per survey is unchanged; only the map (and the land it opens) takes longer.</summary>
        public static int SurveysAt(int level) { return (int)System.Math.Round(BaseSurveys * System.Math.Pow(SurveyGrowth, level - 1)); }
        /// <summary>Surveys to chart this tile (or explore the point of interest on it): its terrain node's count.</summary>
        public static int SurveysToChart(GameContent c, int tile)
        {
            var node = WorldMap.InRange(tile) ? NodeFor(c, WorldMap.At(tile)) : null;
            return node != null ? node.Survey.Surveys : BaseSurveys;
        }
        /// <summary>Surveys to chart this tile now: <see cref="SurveysToChart"/> less what the worn spyglass takes off
        /// (<see cref="HeldToolDef.SurveyCut"/>). At least one.</summary>
        public static int SurveysNeeded(GameContent c, GameState s, int tile)
        {
            var t = HeldTools.Worn(c, s, SkillId);
            return Cut(SurveysToChart(c, tile), t != null ? t.SurveyCut : 0);
        }

        static int Cut(int n, double cut) { return System.Math.Max(1, (int)System.Math.Round(n * (1 - System.Math.Min(0.9, cut)))); }

        /// <summary>No tile (a node with nothing left in reach to chart).</summary>
        public const int NoTile = -1;

        public static bool Charted(GameState s, int tile)
        {
            return WorldMap.InRange(tile) && (WorldMap.At(tile) == WorldMap.Town || s.MapCharted.Contains(tile));
        }

        public static int Surveys(GameState s, int tile)
        {
            int n;
            return s.MapSurveys.TryGetValue(tile, out n) ? n : 0;
        }

        /// <summary>The survey node that charts this terrain, or null (town, sea).</summary>
        public static NodeDef NodeFor(GameContent c, char terrain)
        {
            var sk = c.Skill(SkillId);
            if (sk == null) return null;
            foreach (var n in sk.Nodes) if (n.Survey != null && n.Survey.Terrain == terrain) return n;
            return null;
        }

        /// <summary>Can the player get to this kind of land at all (a ship for the tower isle)?</summary>
        public static bool CanReach(GameState s, SurveyDef survey)
        {
            return survey.NeedsSkill == null || Ranks.Of(s, survey.NeedsSkill) >= survey.NeedsRank;
        }

        /// <summary>Not charted yet, and a survey could start on it now.</summary>
        public static bool InReach(GameContent c, GameState s, int tile)
        {
            if (!WorldMap.InRange(tile) || !WorldMap.Chartable(tile) || Charted(s, tile)) return false;
            var node = NodeFor(c, WorldMap.At(tile));
            if (node == null || !CanReach(s, node.Survey)) return false;
            if (WorldMap.Distance[tile] == WorldMap.Unreachable) return node.Survey.NeedsSkill != null; // by sea
            var next = WorldMap.Neighbours(tile);
            for (int i = 0; i < next.Length; i++) if (Charted(s, next[i])) return true;
            return false;
        }

        /// <summary>Why a survey node can't run (on top of level and rank), or null. Normal nodes: always null.</summary>
        public static string Lock(GameContent c, GameState s, NodeDef node)
        {
            string why;
            CheckLock(c, s, node, true, out why);
            return why;
        }

        /// <summary>The rules behind <see cref="Lock"/>: true when open. explain false leaves reason null (nothing is built).</summary>
        internal static bool CheckLock(GameContent c, GameState s, NodeDef node, bool explain, out string reason)
        {
            reason = null;
            if (node.RequiresCharted != '\0')
            {
                int have = ChartedCount(s, node.RequiresCharted);
                if (have < node.RequiresChartedTiles)
                {
                    if (explain)
                    {
                        var land = NodeFor(c, node.RequiresCharted);
                        reason = "Chart " + node.RequiresChartedTiles + " tiles of " + (land != null ? land.Name : "its land") + " first ("
                            + have + "/" + node.RequiresChartedTiles + ")";
                    }
                    return false;
                }
            }
            var sv = node.Survey;
            if (sv == null) return true;
            if (!CanReach(s, sv))
            {
                if (explain)
                {
                    var sk = c.Skill(sv.NeedsSkill);
                    string rank = sk != null && sv.NeedsRank < sk.Ranks.Count ? sk.Ranks[sv.NeedsRank].Name : "rank " + sv.NeedsRank;
                    reason = "Needs " + sv.NeedsWhat + ": requires " + (sk != null ? sk.Name : sv.NeedsSkill) + "'s " + rank + " rank";
                }
                return false;
            }
            var tiles = WorldMap.TilesOf(sv.Terrain);
            for (int i = 0; i < tiles.Count; i++)
                if (Charted(s, tiles[i]) || InReach(c, s, tiles[i])) return true;
            if (explain) reason = "None in reach yet: chart the land next to it first";
            return false;
        }

        /// <summary>The tile the node surveys next: the player's pick if still in reach (or an open point of interest),
        /// else the nearest in reach to town (ties: map order), else an open point of interest on its land.
        /// <see cref="NoTile"/> when there's none of those (patrolling).</summary>
        public static int Target(GameContent c, GameState s, NodeDef node)
        {
            if (node.Survey == null) return NoTile;
            int picked;
            if (s.SurveyTargets.TryGetValue(node.Id, out picked) && WorldMap.InRange(picked)
                && WorldMap.At(picked) == node.Survey.Terrain && (InReach(c, s, picked) || PoiOpen(c, s, c.PoiAt(picked)))) return picked;
            int best = NoTile;
            foreach (int t in WorldMap.TilesOf(node.Survey.Terrain))
                if (InReach(c, s, t) && (best == NoTile || WorldMap.Distance[t] < WorldMap.Distance[best])) best = t;
            if (best != NoTile) return best;
            // Nothing left to chart: explore a point of interest found on this land (the first in the list).
            foreach (var p in c.PoiList) if (WorldMap.At(p.Tile) == node.Survey.Terrain && PoiOpen(c, s, p)) return p.Tile;
            return NoTile;
        }

        // ---------------- Points of interest (PoiDef) ----------------

        /// <summary>Surveys to explore a point of interest: as many as charting a tile of its land.</summary>
        public static int PoiSurveys(GameContent c, PoiDef p) { return SurveysToChart(c, p.Tile); }

        /// <summary>Surveys to explore a point of interest now: <see cref="SurveysNeeded"/> for its tile, less Signal
        /// Flags' cut (<see cref="SkillBoosts.ExploreCut"/>). At least one.</summary>
        public static int PoiSurveysNeeded(GameContent c, GameState s, PoiDef p)
        {
            return Cut(SurveysNeeded(c, s, p.Tile), SkillBoosts.Of(c, s, SkillId).ExploreCut);
        }

        /// <summary>Its tile is charted, so the player knows it's there.</summary>
        public static bool PoiFound(GameState s, PoiDef p) { return p != null && Charted(s, p.Tile); }

        public static bool PoiExplored(GameState s, PoiDef p) { return p != null && s.PoisExplored.Contains(p.Id); }

        /// <summary>Surveys done on a point of interest not yet explored.</summary>
        public static int PoiProgress(GameState s, PoiDef p)
        {
            int n;
            return p != null && s.PoiProgress.TryGetValue(p.Id, out n) ? n : 0;
        }

        /// <summary>Why a found point of interest can't be explored now (level, a ship), or null. Null once explored too.</summary>
        public static string PoiLock(GameContent c, GameState s, PoiDef p)
        {
            if (p == null || !PoiFound(s, p) || PoiExplored(s, p)) return null;
            if (s.Level(SkillId) < p.Level) return "Needs Cartography level " + p.Level;
            var node = NodeFor(c, WorldMap.At(p.Tile));
            return node == null ? "No way there" : Lock(c, s, node) ?? (s.Level(SkillId) < node.LevelRequired ? "Needs Cartography level " + node.LevelRequired : null);
        }

        /// <summary>Found, not explored, and the player can explore it now.</summary>
        public static bool PoiOpen(GameContent c, GameState s, PoiDef p)
        {
            return p != null && PoiFound(s, p) && !PoiExplored(s, p) && PoiLock(c, s, p) == null;
        }

        /// <summary>Charted tiles of a terrain, and how many it has.</summary>
        public static int ChartedCount(GameState s, char terrain)
        {
            int n = 0;
            foreach (int t in WorldMap.TilesOf(terrain)) if (Charted(s, t)) n++;
            return n;
        }

        /// <summary>Land charted, of all there is to chart (for the skill page).</summary>
        public static int ChartedTotal(GameState s) { return s.MapCharted.Count; }

        public static int ChartableTotal()
        {
            int n = 0;
            for (int i = 0; i < WorldMap.Tiles; i++) if (WorldMap.Chartable(i)) n++;
            return n;
        }

        /// <summary>
        /// The small find on charting a tile, fixed per tile so every player finds the same things in the same
        /// places: coins (more further out), a bird nest, or nothing. False for nothing.
        /// </summary>
        public static bool Find(int tile, out Drop find)
        {
            int h = (tile * 7919 + 13) % 5;
            int d = WorldMap.Distance[tile] == WorldMap.Unreachable ? 20 : WorldMap.Distance[tile];
            int coins = 20 + 5 * d;
            find = h == 0 ? new Drop(ItemIds.Coins, coins, coins) : new Drop("bird_nest");
            return h <= 1;
        }
    }
}
