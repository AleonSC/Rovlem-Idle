using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>
    /// A place to fight, further from town the later it is: the Training Yard's dummies, then the Lemrov Outskirts, and on
    /// out. Each monster lives in exactly one area. An area opens after <see cref="UnlockKills"/> kills of
    /// any monster in <see cref="UnlockArea"/> (the area before it). <see cref="Leagues"/> is flavour only.
    /// </summary>
    public sealed class AreaDef
    {
        public string Id { get; set; }
        public string Name { get; set; }
        /// <summary>Distance from town, shown on the route map. No rules depend on it.</summary>
        public int Leagues { get; set; }
        /// <summary>Its tile on Cartography's <see cref="WorldMap"/>, where the map shows its landmark. Looks only: no rules
        /// depend on it.</summary>
        public int MapTile { get; set; }
        public string Flavour { get; set; }
        /// <summary>Area whose monsters (any of them) must be killed to open this one (null for the first area).</summary>
        public AreaDef UnlockArea { get; set; }
        public int UnlockKills { get; set; }
        public readonly List<string> MonsterIds = new List<string>();
    }

    /// <summary>Which areas are open. Opened areas are saved (<see cref="GameState.Areas"/>) and never close.</summary>
    public static class Areas
    {
        public static bool IsOpen(GameState s, AreaDef a) { return a != null && s.Areas.Contains(a.Id); }

        /// <summary>Kills toward opening <paramref name="a"/>, capped at the target.</summary>
        public static long Progress(GameState s, AreaDef a)
        {
            if (a == null || a.UnlockArea == null) return 0;
            long k = KillsIn(s, a.UnlockArea);
            return k < a.UnlockKills ? k : a.UnlockKills;
        }

        /// <summary>Null when the monster's area is open, else why it can't be fought (yet, or on its own: a dungeon's monster).</summary>
        public static string Locked(GameContent c, GameState s, MonsterDef m)
        {
            var a = c.AreaOf(m.Id);
            var d = a == null ? c.DungeonOf(m.Id) : null;
            if (d != null) return Dungeons.Locked(s, d) ?? d.Name + " only: enter the dungeon to fight it"; // never on its own
            if (a == null || IsOpen(s, a)) return null;
            return a.Name + " is locked: " + Requirement(a) + " (" + Progress(s, a) + "/" + a.UnlockKills + ")";
        }

        /// <summary>"defeat 25 enemies in the Forest Road" (empty for the first area).</summary>
        public static string Requirement(AreaDef a)
        {
            return a == null || a.UnlockArea == null ? "" : "defeat " + a.UnlockKills + " enemies in the " + a.UnlockArea.Name;
        }

        /// <summary>Kills of every monster in <paramref name="a"/>, added up.</summary>
        public static long KillsIn(GameState s, AreaDef a)
        {
            long k = 0;
            for (int i = 0; i < a.MonsterIds.Count; i++) k += (long)s.Stats.Get(Stat.Kills(a.MonsterIds[i]));
            return k;
        }

        /// <summary>
        /// Opens every area whose requirement is met, in order. An area you have already killed something in (or beyond)
        /// counts as open too, so saves from before areas keep everything they reached. Returns the newly opened areas.
        /// </summary>
        public static List<AreaDef> Refresh(GameContent c, GameState s)
        {
            return RefreshOpened(c, s) ?? new List<AreaDef>();
        }

        /// <summary><see cref="Refresh"/> without a list when nothing opens (null then): it runs after every kill.</summary>
        internal static List<AreaDef> RefreshOpened(GameContent c, GameState s)
        {
            var list = c.AreaList;
            if (AllOpen(c, s)) return null; // late game: nothing left to open
            List<AreaDef> opened = null;
            // Furthest area with any kill: it and everything before it are open.
            int reached = 0;
            for (int i = 0; i < list.Count; i++)
            {
                var ids = list[i].MonsterIds;
                for (int j = 0; j < ids.Count; j++) if (s.Stats.Get(Stat.Kills(ids[j])) > 0) reached = i;
            }
            for (int i = 0; i < list.Count; i++)
            {
                var a = list[i];
                if (s.Areas.Contains(a.Id)) continue;
                bool prevOpen = i == 0 || s.Areas.Contains(list[i - 1].Id);
                bool met = a.UnlockArea == null || KillsIn(s, a.UnlockArea) >= a.UnlockKills;
                if (i <= reached || (prevOpen && met))
                {
                    s.Areas.Add(a.Id);
                    if (opened == null) opened = new List<AreaDef>();
                    opened.Add(a);
                }
            }
            return opened;
        }

        static bool AllOpen(GameContent c, GameState s)
        {
            var list = c.AreaList;
            if (s.Areas.Count < list.Count) return false;
            for (int i = 0; i < list.Count; i++) if (!s.Areas.Contains(list[i].Id)) return false;
            return true;
        }
    }
}
