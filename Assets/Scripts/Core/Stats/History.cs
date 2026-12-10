using System;
using System.Collections.Generic;

namespace Rovlem
{
    /// <summary>One point of the stats graphs.</summary>
    public sealed class HistorySample
    {
        /// <summary>Game time in seconds (<see cref="History.Clock"/>): active play plus simulated offline time.</summary>
        public double T;
        /// <summary>Coins in the bank.</summary>
        public long Coins;
        /// <summary>All coins ever earned (sales, thieving, drops, achievements, dailies).</summary>
        public long Earned;
        public int TotalLevel;
        /// <summary>XP per non-combat and combat skill, in <see cref="History.SkillIds"/> order.</summary>
        public double[] Xp;
    }

    /// <summary>
    /// Samples for the stats graphs: one every <see cref="Interval"/> seconds of game time (offline time too),
    /// the last <see cref="MaxSamples"/> kept (7 days). Saved as "history". <see cref="Now"/> builds a live sample
    /// so graphs always end at the current values.
    /// </summary>
    public sealed class History
    {
        public const double Interval = 600;
        public const int MaxSamples = 7 * 24 * 6;

        /// <summary>Game time: grows with every tick, including offline simulation.</summary>
        public double Clock;
        public readonly List<string> SkillIds = new List<string>();
        public readonly List<HistorySample> Samples = new List<HistorySample>();

        public static long CoinsEarned(GameState s)
        {
            // Sales go through GainItem, so ItemGained(coins) already counts them.
            return (long)(s.Stats.Get(Stat.ItemGained(ItemIds.Coins))
                + s.Stats.Get(Stat.CoinsFromAchievements) + s.Stats.Get(Stat.CoinsFromDailies) + s.Stats.Get(Stat.CoinsFromQuests));
        }

        /// <summary>A sample of the state as it is now (not stored).</summary>
        public HistorySample Now(GameState s, GameContent c)
        {
            SyncSkills(c);
            var xp = new double[SkillIds.Count];
            for (int i = 0; i < xp.Length; i++) xp[i] = s.Skill(SkillIds[i]).Xp;
            return new HistorySample { T = Clock, Coins = s.Bank.Count(ItemIds.Coins), Earned = CoinsEarned(s), TotalLevel = s.TotalLevel(c), Xp = xp };
        }

        /// <summary>Advance the clock; store a sample when one is due. Called by Game.Tick.</summary>
        public void Tick(double dt, GameState s, GameContent c)
        {
            Clock += dt;
            if (Samples.Count > 0 && Clock - Samples[Samples.Count - 1].T < Interval) return;
            Samples.Add(Now(s, c));
            if (Samples.Count > MaxSamples) Samples.RemoveRange(0, Samples.Count - MaxSamples);
        }

        /// <summary>New skills (content added since the save) get a column; old samples read 0 for them.</summary>
        void SyncSkills(GameContent c)
        {
            if (SkillIds.Count == c.SkillList.Count) return;
            foreach (var sk in c.SkillList)
                if (!SkillIds.Contains(sk.Id))
                {
                    SkillIds.Add(sk.Id);
                    foreach (var smp in Samples) { var a = smp.Xp; Array.Resize(ref a, SkillIds.Count); smp.Xp = a; }
                }
        }

        public int SkillIndex(string skillId) { return SkillIds.IndexOf(skillId); }

        /// <summary>Stored samples within the last <paramref name="seconds"/>, plus the live one at the end.</summary>
        public List<HistorySample> Window(GameState s, GameContent c, double seconds)
        {
            var live = Now(s, c);
            var list = new List<HistorySample>();
            foreach (var smp in Samples) if (smp.T >= live.T - seconds && smp.T < live.T) list.Add(smp);
            list.Add(live);
            return list;
        }

        /// <summary>Average per hour of a value over a window (first to last sample); 0 with under a minute of data.</summary>
        public static double PerHour(List<HistorySample> w, Func<HistorySample, double> value)
        {
            if (w.Count < 2) return 0;
            double dt = w[w.Count - 1].T - w[0].T;
            if (dt < 60) return 0;
            return (value(w[w.Count - 1]) - value(w[0])) * 3600 / dt;
        }
    }
}
