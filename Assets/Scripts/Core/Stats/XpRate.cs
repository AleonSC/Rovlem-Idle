using System;
using System.Collections.Generic;

namespace Rovlem
{
    /// <summary>
    /// Recent XP per hour for each skill, measured from what <see cref="Game.AddXp"/> actually gave over the last
    /// <see cref="Window"/> seconds of game time (so boosts, totems, failed pickpockets and kills all count). Not saved:
    /// it starts empty on load. Feeds the skill page's "next level in" line (<see cref="SecondsToLevel"/>).
    /// </summary>
    public sealed class XpRate
    {
        public const double Window = 600;
        /// <summary>Below this much data there is no rate yet (a couple of actions is too noisy).</summary>
        public const double MinSpan = 20;

        struct Gain { public double T, Xp; }

        double clock;
        readonly Dictionary<string, List<Gain>> gains = new Dictionary<string, List<Gain>>();

        public void Tick(double dt) { if (dt > 0) clock += dt; }

        public void Add(string skillId, double xp)
        {
            if (xp <= 0) return;
            List<Gain> list;
            if (!gains.TryGetValue(skillId, out list)) gains[skillId] = list = new List<Gain>();
            list.Add(new Gain { T = clock, Xp = xp });
            Prune(list);
        }

        void Prune(List<Gain> list)
        {
            int old = 0;
            while (old < list.Count && list[old].T < clock - Window) old++;
            if (old > 0) list.RemoveRange(0, old);
        }

        /// <summary>XP per hour lately; 0 with too little data. The first gain only marks the start: the XP after it
        /// was earned in the time since, so a steady action reads exactly its rate.</summary>
        public double PerHour(string skillId)
        {
            List<Gain> list;
            if (!gains.TryGetValue(skillId, out list)) return 0;
            Prune(list);
            if (list.Count < 2) return 0;
            double span = clock - list[0].T;
            if (span < MinSpan) return 0;
            double xp = 0;
            for (int i = 1; i < list.Count; i++) xp += list[i].Xp;
            return xp * 3600 / span;
        }

        /// <summary>Seconds to the next level at the recent rate, or -1 (no rate, or max level).</summary>
        public double SecondsToLevel(SkillState s)
        {
            if (s.Level >= XpTable.MaxLevel) return -1;
            double rate = PerHour(s.SkillId);
            if (rate <= 0) return -1;
            return Math.Max(0, XpTable.XpForLevel(s.Level + 1) - s.Xp) * 3600 / rate;
        }
    }
}
