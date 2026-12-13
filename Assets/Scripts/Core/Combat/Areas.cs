using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>
    /// A place to fight, further from town the later it is: the Training Yard's dummies, then the Town Outskirts, and on
    /// out. Each monster lives in exactly one area. An area opens after <see cref="UnlockKills"/> kills of
    /// <see cref="UnlockMonsterId"/> (the toughest foe of the area before it). <see cref="Leagues"/> is flavour only.
    /// </summary>
    public sealed class AreaDef
    {
        public string Id { get; set; }
        public string Name { get; set; }
        /// <summary>Distance from town, shown on the route map. No rules depend on it.</summary>
        public int Leagues { get; set; }
        public string Flavour { get; set; }
        /// <summary>Monster to defeat to open this area (null for the first area).</summary>
        public string UnlockMonsterId { get; set; }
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
            if (a == null || a.UnlockMonsterId == null) return 0;
            long k = (long)s.Stats.Get(Stat.Kills(a.UnlockMonsterId));
            return k < a.UnlockKills ? k : a.UnlockKills;
        }

        /// <summary>Null when the monster's area is open, else why it can't be fought yet.</summary>
        public static string Locked(GameContent c, GameState s, MonsterDef m)
        {
            var a = c.AreaOf(m.Id);
            if (a == null || IsOpen(s, a)) return null;
            var gate = c.Monster(a.UnlockMonsterId);
            return a.Name + " is locked: defeat " + a.UnlockKills + " " + (gate != null ? gate.Name : a.UnlockMonsterId)
                + " (" + Progress(s, a) + "/" + a.UnlockKills + ")";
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
                bool met = a.UnlockMonsterId == null || s.Stats.Get(Stat.Kills(a.UnlockMonsterId)) >= a.UnlockKills;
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
