using System;
using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>What a kind of spending came to (<see cref="RecordBook.PaidFor"/>).</summary>
    public struct Spending
    {
        /// <summary>The counter it reads (Stat.OvertimeCoins...), or null for everything without a counter of its own.</summary>
        public readonly string StatKey;
        public readonly double Coins;
        public Spending(string statKey, double coins) { StatKey = statKey; Coins = coins; }
    }

    /// <summary>
    /// The Statistics book's numbers that are worked out from the counters rather than read from one (nothing extra is
    /// saved): the monster fought most, where the coins went, and the skills by time spent.
    /// </summary>
    public static class RecordBook
    {
        /// <summary>The spending with a counter of its own; each is also counted in Stat.CoinsSpent.</summary>
        static readonly string[] Counted = { Stat.OvertimeCoins, Stat.TempWorkerCoins, Stat.PetTrainingCoins, Stat.QueueHourCoins, Stat.DecorCoins };

        /// <summary>The monster killed most often (the first in content order on a tie); null before the first kill.</summary>
        public static MonsterDef MostFought(GameContent c, GameState s)
        {
            MonsterDef best = null;
            double most = 0;
            foreach (var m in c.MonsterList)
            {
                double n = s.Stats.Get(Stat.Kills(m.Id));
                if (n > most) { most = n; best = m; }
            }
            return best;
        }

        /// <summary>
        /// Every coin paid out, most first: the kinds with a counter of their own (also when nothing went there yet),
        /// then the rest together (the shop, the Trading Post, fees, the Reaper's tolls), always last.
        /// </summary>
        public static List<Spending> PaidFor(GameState s)
        {
            var list = new List<Spending>();
            double counted = 0;
            foreach (var key in Counted)
            {
                double v = Math.Max(0, s.Stats.Get(key));
                counted += v;
                int at = list.Count;
                while (at > 0 && list[at - 1].Coins < v) at--; // equal ones keep the order above
                list.Insert(at, new Spending(key, v));
            }
            double all = s.Stats.Get(Stat.CoinsSpent) + s.Stats.Get(Stat.TradeCoinsSpent) + s.Stats.Get(Stat.ReaperCoins);
            list.Add(new Spending(null, Math.Max(0, all - counted)));
            return list;
        }

        /// <summary>The skills, most time spent first; then by XP, then in content order.</summary>
        public static List<SkillDef> SkillsByTime(GameContent c, GameState s)
        {
            var order = new Dictionary<string, int>();
            foreach (var sk in c.SkillList) order[sk.Id] = order.Count;
            var list = new List<SkillDef>(c.SkillList);
            list.Sort((a, b) =>
            {
                int t = s.Stats.Get(Stat.SkillSeconds(b.Id)).CompareTo(s.Stats.Get(Stat.SkillSeconds(a.Id)));
                if (t == 0) t = s.Skill(b.Id).Xp.CompareTo(s.Skill(a.Id).Xp);
                return t != 0 ? t : order[a.Id].CompareTo(order[b.Id]);
            });
            return list;
        }

        /// <summary>
        /// Seconds spent in a skill, counted once: every swing trains Hitpoints and the style you fight in at the same
        /// time, so Hitpoints has none of its own (nor has Slayer, trained by the same fights). For shares of your time; the skill's own time is Stat.SkillSeconds.
        /// </summary>
        public static double OwnSeconds(GameState s, string skillId)
        {
            return skillId == SkillIds.Hitpoints || skillId == SkillIds.Slayer ? 0 : s.Stats.Get(Stat.SkillSeconds(skillId));
        }
    }
}
