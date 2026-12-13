using System;
using System.Collections.Generic;

namespace Lemrov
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

        /// <summary>One skill's gains in time order. Gains older than the window are dropped from the front by moving
        /// <see cref="Head"/>, not by shifting the list; the list is compacted once half of it is dropped.</summary>
        sealed class Series
        {
            public readonly List<Gain> Items = new List<Gain>();
            public int Head;
            public int Count { get { return Items.Count - Head; } }
            public Gain this[int i] { get { return Items[Head + i]; } }
        }

        double clock;
        readonly Dictionary<string, Series> gains = new Dictionary<string, Series>();

        public void Tick(double dt) { if (dt > 0) clock += dt; }

        public void Add(string skillId, double xp)
        {
            if (xp <= 0) return;
            Series list;
            if (!gains.TryGetValue(skillId, out list)) gains[skillId] = list = new Series();
            list.Items.Add(new Gain { T = clock, Xp = xp });
            Prune(list);
        }

        void Prune(Series list)
        {
            while (list.Head < list.Items.Count && list.Items[list.Head].T < clock - Window) list.Head++;
            if (list.Head > 32 && list.Head * 2 > list.Items.Count)
            {
                list.Items.RemoveRange(0, list.Head);
                list.Head = 0;
            }
        }

        /// <summary>XP per hour lately; 0 with too little data. The first gain only marks the start: the XP after it
        /// was earned in the time since, so a steady action reads exactly its rate.</summary>
        public double PerHour(string skillId)
        {
            Series list;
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
