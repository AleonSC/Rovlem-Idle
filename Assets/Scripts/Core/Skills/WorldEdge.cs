using System.Collections.Generic;
using Lemrov.Util;

namespace Lemrov
{
    /// <summary>A place past the world map's edge (<see cref="WorldEdge"/>).</summary>
    public enum EdgeSite { None, Wall, Sky }

    /// <summary>
    /// The edge of the world (a flat-earth joke; mockups/edge-of-world). An ice wall rings the whole <see cref="WorldMap"/>
    /// on the ring of tiles just outside it, and the firmament (a glass sky) lies beyond. One gap breaks the east wall,
    /// The Crack (<see cref="CrackFrom"/>..<see cref="CrackTo"/>): the sea runs through it into the sky.
    ///
    /// Neither is ever charted. The wall is tried by Cartography's <see cref="WallNodeId"/> once anything on the map's
    /// border is charted; the firmament by Sailing's Captain voyage <see cref="SkyNodeId"/> once the sea at The Crack is
    /// charted. Each try gives XP and coins, and the player says something (<see cref="Remark"/>); the first try of each
    /// gives its item (<see cref="FirstItem"/>), and an achievement. Rim coordinates are map columns and rows past the
    /// grid (-1 is the ring west or north of it, <see cref="WorldMap.Cols"/> the ring east of it).
    /// </summary>
    public static class WorldEdge
    {
        /// <summary>Tiles of rim drawn past each side of the map (Art/Ui/world_rim: the wall, then the firmament).</summary>
        public const int Rim = 4;
        /// <summary>The Crack: the rows of the east wall that are open sea.</summary>
        public const int CrackFrom = 20, CrackTo = 23;
        public const string WallNodeId = "survey_ice_wall", SkyNodeId = "sail_firmament";
        public const string WallItem = "flat_pebble", SkyItem = "firmament_chip";

        /// <summary>What lies at a rim place: the wall on the ring just outside the map, the firmament through The Crack
        /// (the open sea in the gap and the sky past it), else None (inside the map, or open firmament elsewhere).</summary>
        public static EdgeSite SiteAt(int col, int row)
        {
            int cols = WorldMap.Cols, rows = WorldMap.Rows;
            if (col >= 0 && col < cols && row >= 0 && row < rows) return EdgeSite.None;
            if (col >= cols && row >= CrackFrom && row <= CrackTo && col < cols + Rim) return EdgeSite.Sky;
            bool ring = col >= -1 && col <= cols && row >= -1 && row <= rows && (col == -1 || col == cols || row == -1 || row == rows);
            return ring ? EdgeSite.Wall : EdgeSite.None;
        }

        /// <summary>The map tile nearest a rim place (on the map's border): the rim shows once its fog lifts.</summary>
        public static int BorderTile(int col, int row)
        {
            int c = System.Math.Max(0, System.Math.Min(WorldMap.Cols - 1, col));
            int r = System.Math.Max(0, System.Math.Min(WorldMap.Rows - 1, row));
            return WorldMap.Tile(c, r);
        }

        public static bool OnBorder(int tile)
        {
            int c = WorldMap.Col(tile), r = WorldMap.Row(tile);
            return c == 0 || r == 0 || c == WorldMap.Cols - 1 || r == WorldMap.Rows - 1;
        }

        /// <summary>The map tiles that touch The Crack (the east border, its rows).</summary>
        public static bool AtCrack(int tile)
        {
            int r = WorldMap.Row(tile);
            return WorldMap.Col(tile) == WorldMap.Cols - 1 && r >= CrackFrom && r <= CrackTo;
        }

        /// <summary>Something on the map's border is charted (land or sea): the wall is in reach.</summary>
        public static bool WallReached(GameState s)
        {
            foreach (int t in s.MapCharted) if (OnBorder(t)) return true;
            foreach (int t in s.SeaCharted) if (OnBorder(t)) return true;
            return false;
        }

        /// <summary>The sea at The Crack is charted: a ship can sail through it.</summary>
        public static bool CrackReached(GameState s)
        {
            foreach (int t in s.SeaCharted) if (AtCrack(t)) return true;
            return false;
        }

        public static bool Reached(GameState s, EdgeSite site)
        {
            return site == EdgeSite.Wall ? WallReached(s) : site == EdgeSite.Sky && CrackReached(s);
        }

        /// <summary>Why an edge node can't run yet (on top of its level and rank), or null.</summary>
        public static string Lock(GameState s, EdgeSite site)
        {
            if (site == EdgeSite.None || Reached(s, site)) return null;
            return site == EdgeSite.Wall ? "Chart your way to the edge of the world map first"
                : "Chart the sea out to The Crack, the gap in the east wall, first";
        }

        /// <summary>The map drawer's text about a site.</summary>
        public static string About(EdgeSite site)
        {
            return site == EdgeSite.Wall
                ? "A cliff of ice, higher than any spyglass can follow, running all the way around the world. The maps all agree: there is nothing past it. The maps were drawn by people who never got past it."
                : site == EdgeSite.Sky ? "Through the one gap in the wall the sea runs on, flat and calm, until it meets the sky. The sky, it turns out, is a ceiling." : "";
        }

        public static string NodeId(EdgeSite site) { return site == EdgeSite.Wall ? WallNodeId : site == EdgeSite.Sky ? SkyNodeId : null; }
        /// <summary>The first try's gift: the Suspiciously Flat Pebble at the wall, a Chip of Firmament from the sky.</summary>
        public static string FirstItem(EdgeSite site) { return site == EdgeSite.Wall ? WallItem : site == EdgeSite.Sky ? SkyItem : null; }

        static readonly string[] wallRemarks =
        {
            "Tallest wall I've ever seen. The map says: 'ignore this.' I'm going to respect that.",
            "Beyond the wall: more wall. Classic.",
            "I've charted the edge of the world. It's taller than expected.",
            "Knocked. Nobody answered. Rude.",
            "A penguin in a little uniform asked to see my permit. I don't have a permit.",
            "Noted on the map: 'Ice. Lots. Do not lick.'",
            "My spyglass says there's nothing past this. My spyglass is a coward.",
            "Tried to climb it. The wall won.",
            "It's cold, it's tall, and it has a sign: 'NO SURVEYORS.'",
            "Someone carved 'turn back' into the ice. In very neat handwriting.",
        };

        static readonly string[] skyRemarks =
        {
            "Bowsprit hit the sky. Sky didn't move. Writing that down as 'solid, rude.'",
            "My spyglass bonked off the sky. The sky did not apologise.",
            "The sky is solid. Somebody owes the round-earth guild an apology.",
            "Sailed into the sky. Lost a gull. The gull seems fine.",
            "Knocked on the firmament. It sounded hollow. Do not think about that.",
            "There's a smudge on the sky. Someone's been here before me.",
            "Tried to sail under it. There is no under.",
            "The stars are painted on. Nicely painted, to be fair.",
        };

        /// <summary>Every remark for a site, in order.</summary>
        public static IList<string> Remarks(EdgeSite site) { return site == EdgeSite.Wall ? wallRemarks : site == EdgeSite.Sky ? skyRemarks : new string[0]; }

        /// <summary>A remark for this try, never the one before it (<paramref name="last"/>: its index, kept by the caller).</summary>
        public static string Remark(EdgeSite site, IRng rng, ref int last)
        {
            var list = Remarks(site);
            if (list.Count == 0) return null;
            bool skip = last >= 0 && last < list.Count && list.Count > 1;
            int i = rng.Range(0, list.Count - (skip ? 2 : 1));
            if (skip && i >= last) i++; // never the same twice in a row
            last = i;
            return list[i];
        }
    }
}
