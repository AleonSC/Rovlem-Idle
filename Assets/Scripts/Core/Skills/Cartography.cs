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
        public const int Cols = 60, Rows = 45, Tiles = Cols * Rows;
        /// <summary>Homeland: the first map (20x15, town in its south), in the middle of the world. Past its edges the
        /// land climbs in level (<see cref="Cartography.TileLevel"/>).</summary>
        public const int HomeCol = 20, HomeRow = 15, HomeCols = 20, HomeRows = 15;
        public const char Town = 'T', Sea = 'W', Isles = 'I';

        static readonly string[] grid =
        {
            "WWWWWWWWWWWWWWWWWWWWWWWHHSHWWWWSXXWWWWWWWWWWWWWWWWWWWWWWWWWW",
            "WWWWWWWWWWWWWWWWHPPHHHHHSSPPPHSSXXXXWWSWWWWWWWWWWWWWWWWWWWWW",
            "WWWWWWWWWWWWWWHHPPPHHHHHSSPPPHSSSSSSSSSSSSSWWWWWWWWWWWWWWWWW",
            "WWWWWWWWWWWWHHHHPPPHHPHHHHPPPHSSSSSSSSSSSSSSSSSSSSWWWWWWWWWW",
            "WWWWWWWWWWHHSHHHPPPPPHHHHHHPPHSSHHSSSSSSSSSSHSSSHHWWWWWWWWWW",
            "WWWWWWWWWWHHHHHHPPPPPHHHHHPPPHHHHPHSSSSSSSSHHHHHHPPWWWWWWWWW",
            "WWWWWWWWWWWHHHHHPPPPPHHHHHPPPHHHHPHSSSSSSSSHHHHHHPWWWWWWWWWW",
            "WWWWWWWWWWWWSSHHHPPPHHSHHHHHHHSHHHHSSSSSSSSSHHHSHWWWWWWWWWWW",
            "WWWWWWWWWWWWWWWSSHHHHSSSSSHHHHHSSSSSSXXSSSSSSSHHWWWWWWWWWWWW",
            "WWWWWWWWWWWWWWWWSWWWWWWSSSHHHHHSSSSSSXXXSSSWWWWWWWWWWWWWWWWW",
            "WGGPWWWWWWWWWWWWWWWWWWWWWWSHHSHSSSSWWWWWWWWWWWWWWWWWWWWWWWWW",
            "WGGGWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWW",
            "WGGGWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWW",
            "WPPPWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWW",
            "WPPPWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWW",
            "WWPWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWW",
            "WWWWWMMFMMFMFMWWWWWWWWWWWGGGGGSSWWWWWWWWWWWWWWWWWWWWWWWWWWWW",
            "WWWMMMMFMMFMMMHWWWWWWWWPPPPXXGSSSSSSWZZZWWWWWWWWGGGWWWWWWWWW",
            "WWWMMFFFMMMMMMMMHWWWWWPPPPPGGHSSSSSRSWWWWWWWFFFFFGGFFWWWWWWW",
            "WWMMMFFMMMMMMMMMMMWWWWPPPPGGHHHHHGGRGGWWWWFAAFFGFFFFAFGWWWWW",
            "WWMMMMMMHMMMMMFMMFFGWGPPMMGHHHHHGGGRRRGWWFFFFFGFFFFFGAGGWWWW",
            "WWMMHHHHGHMMFFFFFFFMGGGMMMGHHLKLGGGRGGGWGGGGGGFFFFFFAFGGWWWW",
            "WMMMGGGGGGMFFFFFFFMMMMMMMMCCLKKLLFRRFGGGFGFFFGFAAFFFAFGGGWWW",
            "WMMHHGGGGHMFMMFFFFFMMMMMMMCCLLLFFFFRFFGGGGGFFGFAAAAAAFFFWWWW",
            "FFMHHHHGGHMMMHMFPPFMGGMMMMMGGGCFFFFRRGGWFGGGFGGFAGGAGAFGWWWW",
            "WFMMHHHHGHMMMHMFPPPFGGGGGGGGGGGFFFFFFRWWFFFGGGGFGGGGGAFGWWWW",
            "WFMMMMMHHHMFMFFFPPPFUGGGGAAGGTTFFFFGGGWWWGGGFFGFGGGGAAFWWWWW",
            "WFFFFMMMHHMMMFPPPPPMUUGGGGGGTTTGFWFGGWWWWWWFFFGFGGGGAFWWWWWW",
            "WWFPFFFMHHMMMFPPPPPMWWWWWWWWWWWWWWIIWWWWWWWWWWWWAWWWWWWWWWWW",
            "WWFFFFFMMMMMFFFPPPPWWWWWWWWWWWWWWWIWWWWWWWWWWWWWWWWWWWWWWWWW",
            "WWWWFPPMMMMFFFFPPPWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWW",
            "WWWWWPPFMMMFFFFFWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWW",
            "WWWWWWHFMMMMMFWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWW",
            "WWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWW",
            "WWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWGGGWWWWWWWWWWWWWW",
            "WWWWWWWWWWWWWWAAAAAWWWWWWWWWWWWWWWWWWWWWWGGGGFFWWWWWWWWWWWWW",
            "WWWWWWWWWWWWWAAFFFFAWWWWWWWWWWWWWWWWWWWWWGFFFFAAWWWWWWWWWWWW",
            "WWWWWWWWWWWWWAAFFFFFWWWWWWWWWWWWWWWWWWWWWFFAFAAWWWWWWWWWWWWW",
            "WWWWWWWWWWWWWAAFFFFFWWWWWFFFFWWWWWWWWWWWWWAAAAWWWWWWWWWWWWWW",
            "WWWWGGGGGWWWWWAFFFFWWWWWWFFFFFWWWWWWWWWWWWWWWWWWWWWWWWWWWWWW",
            "WWWWGGGGFWWWWWWWWWWWWWWWWFFAAFWWWWWWWWWWWWWWWWWWWWWFFFWWWWWW",
            "WWWWGFFGFWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWFFFFFWWWWW",
            "WWWWWWFWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWAAAWWWWWW",
            "WWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWW",
            "WWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWWW",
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
        /// <summary>A tile by its place on Homeland (the first 20x15 map: content and tests name tiles this way).</summary>
        public static int Home(int col, int row) { return Tile(HomeCol + col, HomeRow + row); }
        /// <summary>Steps (rows or columns, whichever is more) from Homeland's edge; 0 inside it.</summary>
        public static int HomeDistance(int tile)
        {
            int c = Col(tile), r = Row(tile);
            int dc = c < HomeCol ? HomeCol - c : c >= HomeCol + HomeCols ? c - (HomeCol + HomeCols - 1) : 0;
            int dr = r < HomeRow ? HomeRow - r : r >= HomeRow + HomeRows ? r - (HomeRow + HomeRows - 1) : 0;
            return System.Math.Max(dc, dr);
        }
        public static bool InHome(int tile) { return HomeDistance(tile) == 0; }
        /// <summary>Water Sailing charts (open sea and the near isles): see <see cref="Cartography.SeaTerrain"/>.</summary>
        public static bool IsSea(int tile) { char t = At(tile); return t == Sea || t == Isles; }
        /// <summary>Every sea tile, in map order. Shared: don't change it.</summary>
        public static List<int> SeaTiles { get { return seaTiles; } }
        static readonly List<int> seaTiles = BuildSea();
        /// <summary>For sea tiles, steps over water to the nearest land; deep sea is more than <see cref="NearWaters"/>.</summary>
        public static readonly int[] ShoreDistance = Shore();
        public const int NearWaters = 2;
        public static bool DeepSea(int tile) { return IsSea(tile) && ShoreDistance[tile] > NearWaters; }
        /// <summary>Each land tile's landmass (4-neighbour land, town included), -1 for sea; and each landmass's tiles.</summary>
        public static readonly int[] Landmass = Masses();
        public static List<int> LandmassTiles(int mass) { return masses[mass]; }
        static List<List<int>> masses;

        /// <summary>Steps from town over land and sea alike: orders tiles that can't be walked to (sea, islands).</summary>
        public static readonly int[] Steps = WalkAll();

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

        static int[] Masses()
        {
            var id = new int[Tiles];
            masses = new List<List<int>>();
            for (int i = 0; i < Tiles; i++) id[i] = -1;
            for (int i = 0; i < Tiles; i++)
            {
                if (IsSea(i) || id[i] >= 0) continue;
                var list = new List<int>();
                var open = new Queue<int>();
                id[i] = masses.Count;
                open.Enqueue(i);
                while (open.Count > 0)
                {
                    int t = open.Dequeue();
                    list.Add(t);
                    foreach (int n in neighbours[t]) if (!IsSea(n) && id[n] < 0) { id[n] = masses.Count; open.Enqueue(n); }
                }
                masses.Add(list);
            }
            return id;
        }

        static List<int> BuildSea()
        {
            var list = new List<int>();
            for (int i = 0; i < Tiles; i++) if (IsSea(i)) list.Add(i);
            return list;
        }

        static int[] Shore()
        {
            var d = new int[Tiles];
            var open = new Queue<int>();
            for (int i = 0; i < Tiles; i++)
            {
                d[i] = IsSea(i) ? Unreachable : 0;
                if (!IsSea(i)) open.Enqueue(i);
            }
            while (open.Count > 0)
            {
                int t = open.Dequeue();
                foreach (int n in neighbours[t]) if (d[n] == Unreachable) { d[n] = d[t] + 1; open.Enqueue(n); }
            }
            return d;
        }

        static int[] WalkAll()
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
                foreach (int n in neighbours[t]) if (d[n] == Unreachable) { d[n] = d[t] + 1; open.Enqueue(n); }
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
        /// <summary>The sea: charted by Sailing's survey node (its <see cref="SurveyDef.Terrain"/>), from its Skipper rank.
        /// Near waters (<see cref="WorldMap.NearWaters"/> of land) take a skiff; the deep sea a Captain's ship.</summary>
        public const char SeaTerrain = WorldMap.Sea;
        public const string SeaSkillId = "sailing", SeaNodeId = "sail_chart_waters";
        /// <summary>Past Homeland, land needs this level plus <see cref="LevelPerStep"/> per step from its edge (and at
        /// least its terrain node's); the deep sea needs <see cref="DeepSeaLevel"/>.</summary>
        public const int OuterLevel = 40, LevelPerStep = 2, DeepSeaLevel = 60;
        /// <summary>Charted land and sea lift the fog this far around them (the map shows Homeland whole).</summary>
        public const int SightRange = 3;
        /// <summary>Surveys per tile at level 1 (Grassland); each level of the terrain adds 6% (<see cref="SurveysAt"/>).</summary>
        public const int BaseSurveys = 20;
        public const double SurveyGrowth = 1.06;
        /// <summary>Surveys to chart a tile of a terrain whose node needs this level: 20 at 1, ~80 at 25, ~190 at 40,
        /// ~610 at 60, ~2600 at 85. XP per survey is unchanged; only the map (and the land it opens) takes longer.</summary>
        public static int SurveysAt(int level) { return (int)System.Math.Round(BaseSurveys * System.Math.Pow(SurveyGrowth, level - 1)); }
        /// <summary>A tile with a hidden node on it (<see cref="NodeDef.HiddenTile"/>) takes this many times the surveys: the
        /// only sign, before it's charted, that something is there.</summary>
        public const double HiddenSurveys = 1.25;
        /// <summary>Surveys to chart this tile (or explore the point of interest on it): its terrain node's count, more on
        /// a tile with a hidden node (<see cref="HiddenSurveys"/>).</summary>
        public static int SurveysToChart(GameContent c, int tile)
        {
            int n = PlainSurveys(c, tile);
            return c.HiddenAt(tile) != null ? (int)System.Math.Ceiling(n * HiddenSurveys) : n;
        }

        /// <summary>Surveys to chart a tile with nothing hidden on it.</summary>
        static int PlainSurveys(GameContent c, int tile)
        {
            var node = WorldMap.InRange(tile) ? NodeFor(c, WorldMap.At(tile)) : null;
            if (node == null) return BaseSurveys;
            int lvl = TileLevel(c, tile);
            return lvl > node.LevelRequired ? System.Math.Max(node.Survey.Surveys, SurveysAt(lvl)) : node.Survey.Surveys;
        }

        /// <summary>The level (of the node's skill) a tile needs: its node's, more past Homeland, more on the deep sea.</summary>
        public static int TileLevel(GameContent c, int tile)
        {
            var node = WorldMap.InRange(tile) ? NodeFor(c, WorldMap.At(tile)) : null;
            int lvl = node != null ? node.LevelRequired : 1;
            if (WorldMap.IsSea(tile)) return WorldMap.DeepSea(tile) ? System.Math.Max(lvl, DeepSeaLevel) : lvl;
            int d = WorldMap.HomeDistance(tile);
            return d > 0 ? System.Math.Min(XpTable.MaxLevel, System.Math.Max(lvl, OuterLevel + LevelPerStep * d)) : lvl;
        }

        /// <summary>A survey node works this tile: its terrain's, or any sea tile for the sea node.</summary>
        public static bool Works(SurveyDef sv, int tile)
        {
            if (sv == null || !WorldMap.InRange(tile)) return false;
            return sv.Terrain == SeaTerrain ? WorldMap.IsSea(tile) : WorldMap.At(tile) == sv.Terrain;
        }

        /// <summary>The tiles a survey node works.</summary>
        public static List<int> TilesFor(SurveyDef sv) { return sv.Terrain == SeaTerrain ? WorldMap.SeaTiles : WorldMap.TilesOf(sv.Terrain); }

        /// <summary>A survey node by id: Cartography's, or Sailing's sea node.</summary>
        public static NodeDef SurveyNode(GameContent c, string nodeId)
        {
            var n = c.Node(SkillId, nodeId) ?? c.Node(SeaSkillId, nodeId);
            return n != null && n.Survey != null ? n : null;
        }
        /// <summary>Surveys to chart this tile now: <see cref="SurveysToChart"/> less what the worn spyglass takes off
        /// (<see cref="HeldToolDef.SurveyCut"/>). At least one.</summary>
        public static int SurveysNeeded(GameContent c, GameState s, int tile)
        {
            if (WorldMap.InRange(tile) && WorldMap.IsSea(tile)) return SurveysToChart(c, tile); // Sailing's: no spyglass
            var t = HeldTools.Worn(c, s, SkillId);
            var hidden = c.HiddenAt(tile);
            int n = hidden != null && s.HiddenKept.Contains(hidden.Id) ? PlainSurveys(c, tile) : SurveysToChart(c, tile); // had it already: nothing left to find
            return Cut(n, t != null ? t.SurveyCut : 0);
        }

        static int Cut(int n, double cut) { return System.Math.Max(1, (int)System.Math.Round(n * (1 - System.Math.Min(0.9, cut)))); }

        /// <summary>No tile (a node with nothing left in reach to chart).</summary>
        public const int NoTile = -1;

        public static bool Charted(GameState s, int tile)
        {
            return WorldMap.InRange(tile) && (WorldMap.At(tile) == WorldMap.Town || s.MapCharted.Contains(tile) || s.SeaCharted.Contains(tile));
        }

        public static int Surveys(GameState s, int tile)
        {
            int n;
            return s.MapSurveys.TryGetValue(tile, out n) ? n : 0;
        }

        /// <summary>False for a hidden node (<see cref="NodeDef.HiddenTile"/>) not found yet: nothing may show or name it (skill
        /// page, wiki, completion log, proficiency, foreman). True for every other node.</summary>
        public static bool Known(GameState s, NodeDef node)
        {
            return !node.Hidden || s.MapCharted.Contains(node.HiddenTile) || s.HiddenKept.Contains(node.Id);
        }

        /// <summary>How many hidden nodes the player knows (<see cref="Known"/>): lists of nodes rebuild when it moves.</summary>
        public static int KnownHidden(GameContent c, GameState s)
        {
            int n = 0;
            foreach (var h in c.HiddenNodes) if (Known(s, h)) n++;
            return n;
        }

        /// <summary>The survey node that charts this terrain (Sailing's for the sea), or null (town).</summary>
        public static NodeDef NodeFor(GameContent c, char terrain)
        {
            if (terrain == WorldMap.Isles) terrain = SeaTerrain;
            var sk = c.Skill(terrain == SeaTerrain ? SeaSkillId : SkillId);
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
            if (!WorldMap.InRange(tile) || WorldMap.At(tile) == WorldMap.Town || Charted(s, tile)) return false;
            // Next to charted land (town counts) or charted sea: sea charting brings you to islands (a landfall). Checked
            // first because it's cheap and rules out most tiles (Target asks for many, on every survey).
            bool near = NextToCharted(s, tile);
            if (!near && WorldMap.Distance[tile] != WorldMap.Unreachable) return false;
            var node = NodeFor(c, WorldMap.At(tile));
            if (node == null || !CanReach(s, node.Survey)) return false;
            // Past Homeland and out on the deep sea a tile needs more than its node: a higher level, and a ship.
            int lvl = TileLevel(c, tile);
            if (lvl > node.LevelRequired && s.Level(node.SkillId) < lvl) return false;
            if (WorldMap.DeepSea(tile) && Ranks.Of(s, SeaSkillId) < Ranks.Master) return false;
            return near || node.Survey.NeedsSkill != null; // not next to charted land: only by sea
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
            if (!Known(s, node)) { if (explain) reason = "Not found yet"; return false; } // says nothing about where or how
            if (node.Edge != EdgeSite.None && !WorldEdge.Reached(s, node.Edge))
            {
                if (explain) reason = WorldEdge.Lock(s, node.Edge);
                return false;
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
            var tiles = TilesFor(sv);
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
            if (s.SurveyTargets.TryGetValue(node.Id, out picked) && Works(node.Survey, picked)
                && (InReach(c, s, picked) || PoiOpen(c, s, c.PoiAt(picked)))) return picked;
            List<int> tiles;
            if (nearestFirst.TryGetValue(node.Survey.Terrain, out tiles))
                for (int i = 0; i < tiles.Count; i++) if (InReach(c, s, tiles[i])) return tiles[i];
            // Nothing left to chart: explore a point of interest found on this land (the first in the list).
            foreach (var p in c.PoiList) if (WorldMap.At(p.Tile) == node.Survey.Terrain && PoiOpen(c, s, p)) return p.Tile;
            return NoTile;
        }

        /// <summary>Next to charted land (town counts) or charted sea: the edge of what's known.</summary>
        public static bool NextToCharted(GameState s, int tile)
        {
            var next = WorldMap.Neighbours(tile);
            for (int i = 0; i < next.Length; i++) if (Charted(s, next[i])) return true;
            return false;
        }

        /// <summary>Why this tile can't be worked though its node may be open: past Homeland's level, or the deep sea
        /// without a ship. Null when the tile itself asks nothing more.</summary>
        public static string TileLock(GameContent c, GameState s, int tile)
        {
            var node = WorldMap.InRange(tile) ? NodeFor(c, WorldMap.At(tile)) : null;
            if (node == null) return null;
            if (WorldMap.DeepSea(tile) && Ranks.Of(s, SeaSkillId) < Ranks.Master) return "The deep sea needs a ship: Sailing's Captain rank";
            int lvl = TileLevel(c, tile);
            var sk = c.Skill(node.SkillId);
            if (lvl > node.LevelRequired && s.Level(node.SkillId) < lvl) return "Needs " + (sk != null ? sk.Name : node.SkillId) + " level " + lvl;
            return null;
        }

        /// <summary>Each survey terrain's tiles, nearest town first (ties: map order), worked out once: the first in reach
        /// is the target.</summary>
        static readonly Dictionary<char, List<int>> nearestFirst = BuildNearest();

        static Dictionary<char, List<int>> BuildNearest()
        {
            var d = new Dictionary<char, List<int>>();
            for (int t = 0; t < WorldMap.Tiles; t++)
            {
                char terrain = WorldMap.IsSea(t) ? SeaTerrain : WorldMap.At(t);
                List<int> list;
                if (!d.TryGetValue(terrain, out list)) d[terrain] = list = new List<int>();
                list.Add(t);
            }
            foreach (var list in d.Values)
                list.Sort((a, b) => Nearness(a) != Nearness(b) ? Nearness(a).CompareTo(Nearness(b)) : a.CompareTo(b));
            return d;
        }

        /// <summary>How near town a tile is, for picking targets: on foot, else over land and sea.</summary>
        static int Nearness(int tile)
        {
            return WorldMap.Distance[tile] != WorldMap.Unreachable ? WorldMap.Distance[tile] : WorldMap.Unreachable + WorldMap.Steps[tile];
        }

        /// <summary>What the map shows (the rest is fog): Homeland, and everything within <see cref="SightRange"/> of
        /// charted land or sea. One entry per tile.</summary>
        public static bool[] Revealed(GameState s)
        {
            var v = new bool[WorldMap.Tiles];
            for (int i = 0; i < WorldMap.Tiles; i++) v[i] = WorldMap.InHome(i);
            foreach (int t in s.MapCharted) Reveal(v, t);
            foreach (int t in s.SeaCharted) Reveal(v, t);
            return v;
        }

        static void Reveal(bool[] v, int tile)
        {
            int c0 = WorldMap.Col(tile), r0 = WorldMap.Row(tile);
            for (int r = System.Math.Max(0, r0 - SightRange); r <= System.Math.Min(WorldMap.Rows - 1, r0 + SightRange); r++)
                for (int c = System.Math.Max(0, c0 - SightRange); c <= System.Math.Min(WorldMap.Cols - 1, c0 + SightRange); c++)
                    v[WorldMap.Tile(c, r)] = true;
        }

        /// <summary>Land across the water this sea tile reaches, on a landmass nothing charted touched before (a
        /// landfall), or <see cref="NoTile"/>. Ask before charting the sea tile.</summary>
        public static int Landfall(GameState s, int seaTile)
        {
            foreach (int n in WorldMap.Neighbours(seaTile))
            {
                if (WorldMap.IsSea(n) || WorldMap.Distance[n] != WorldMap.Unreachable) continue;
                bool known = false;
                foreach (int m in WorldMap.LandmassTiles(WorldMap.Landmass[n]))
                {
                    if (Charted(s, m)) { known = true; break; }
                    foreach (int k in WorldMap.Neighbours(m)) if (k != seaTile && Charted(s, k)) known = true;
                    if (known) break;
                }
                if (!known) return n;
            }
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
        /// <summary>Sea charted (Sailing).</summary>
        public static int SeaChartedTotal(GameState s) { return s.SeaCharted.Count; }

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
