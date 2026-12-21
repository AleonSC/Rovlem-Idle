using System;
using System.Collections.Generic;
using Lemrov.Util;

namespace Lemrov
{
    public enum DailyKind { Gather, Make, Train, Sell, Kill }

    /// <summary>
    /// One daily task. Progress is a statistic's growth since the task was made (<see cref="Baseline"/>),
    /// so everything counts: active play, offline time, the queue and workers.
    /// </summary>
    public sealed class DailyTask
    {
        public DailyKind Kind;
        /// <summary>Skill the task is about (icon and colour), or null for Sell/Kill.</summary>
        public string SkillId;
        /// <summary>Item (Gather/Make), monster (Kill), or null.</summary>
        public string TargetId;
        /// <summary>Items, kills, coins, or seconds (Train).</summary>
        public long Amount;
        public double Baseline;
        public long RewardCoins;
        public bool Claimed;
        /// <summary>Set once the "task done" event has fired (so it doesn't fire again after a load).</summary>
        public bool Announced;

        public string StatKey
        {
            get
            {
                switch (Kind)
                {
                    case DailyKind.Gather: case DailyKind.Make: return Stat.ItemGained(TargetId);
                    case DailyKind.Train: return Stat.SkillSeconds(SkillId);
                    case DailyKind.Sell: return Stat.CoinsFromSales;
                    default: return Stat.Kills(TargetId);
                }
            }
        }

        public double Done(GameState s) { return Math.Min(Amount, Math.Max(0, s.Stats.Get(StatKey) - Baseline)); }
        public bool Complete(GameState s) { return Done(s) >= Amount; }
        public double Progress(GameState s) { return Amount <= 0 ? 1 : Done(s) / Amount; }

        /// <summary>"Gather 240 Oak Logs", "Train Mining for 20 min", "Earn 1,500 coins from selling".</summary>
        public string Describe(GameContent c)
        {
            switch (Kind)
            {
                case DailyKind.Gather: return "Gather " + Format.Whole(Amount) + " " + c.ItemName(TargetId);
                case DailyKind.Make: return "Make " + Format.Whole(Amount) + " " + c.ItemName(TargetId);
                case DailyKind.Train: return "Train " + SkillName(c) + " for " + Amount / 60 + " min";
                case DailyKind.Sell: return "Earn " + Format.Whole(Amount) + " coins from selling";
                default: return "Defeat " + Format.Whole(Amount) + " " + MonsterName(c) + (Amount == 1 ? "" : "s");
            }
        }

        // Fall back to the id, so tasks saved before content was removed still display.
        string SkillName(GameContent c) { var sk = c.Skill(SkillId); return sk != null ? sk.Name : SkillId; }
        string MonsterName(GameContent c) { var m = c.Monster(TargetId); return m != null ? m.Name : TargetId; }

        public string ProgressText(GameState s)
        {
            if (Kind == DailyKind.Train) return Format.Duration(Done(s)) + " / " + Amount / 60 + " min";
            return Format.Whole(Done(s)) + " / " + Format.Whole(Amount);
        }
    }

    /// <summary>Today's tasks and the login streak (saved as "daily").</summary>
    public sealed class DailyState
    {
        /// <summary>Day number the tasks belong to; -1 = none yet.</summary>
        public int Day = -1;
        public readonly List<DailyTask> Tasks = new List<DailyTask>();
        /// <summary>Days in a row the game was played (today included).</summary>
        public int Streak;
        public int BestStreak;
        public int LastLoginDay = -1;
        /// <summary>The bonus for finishing all of today's tasks has been paid.</summary>
        public bool BonusClaimed;
        /// <summary>Base coins for finishing all of today's tasks (set when the day's tasks are rolled).</summary>
        public long BonusCoins;
    }

    /// <summary>
    /// Daily tasks and login streaks. Each new local day: the streak goes up if you also played yesterday (else
    /// back to 1) and three tasks are rolled for your levels, each about 15-30 minutes of work. Claiming a task
    /// pays coins (+10% per streak day, up to double); claiming all three pays a bonus. Rules live here; the
    /// game calls <see cref="Roll"/> once a second and the UI calls <see cref="Claim"/> / <see cref="ClaimBonus"/>.
    /// </summary>
    public static class Dailies
    {
        public const int TaskCount = 3;
        public const double StreakBonusPerDay = 0.10;
        public const int StreakBonusMaxDays = 10;

        static readonly DateTime Epoch = new DateTime(2020, 1, 1);

        /// <summary>Local day number of a UTC time (day boundaries at local midnight).</summary>
        public static int DayOf(DateTime utc)
        {
            var local = DateTime.SpecifyKind(utc, DateTimeKind.Utc) + TimeZoneInfo.Local.GetUtcOffset(utc);
            return (int)(local.Date - Epoch).TotalDays;
        }

        /// <summary>Time until the next local midnight.</summary>
        public static TimeSpan UntilReset(DateTime utc)
        {
            var offset = TimeZoneInfo.Local.GetUtcOffset(utc);
            var local = DateTime.SpecifyKind(utc, DateTimeKind.Utc) + offset;
            return local.Date.AddDays(1) - local;
        }

        /// <summary>Reward multiplier from the streak: 1.0 on day 1, +10% per extra day, up to 2.0.</summary>
        public static double StreakMultiplier(int streak)
        {
            return 1 + StreakBonusPerDay * Math.Min(StreakBonusMaxDays, Math.Max(0, streak - 1));
        }

        /// <summary>
        /// New day? Update the streak and roll tasks. True when something changed. Days only move forward: a
        /// clock set back keeps today's tasks and streak, so going forward and back can't be repeated for
        /// fresh tasks (the same rule as <see cref="GameState.ClockHighUtc"/> for offline time).
        /// </summary>
        public static bool Roll(Game g, DateTime utc)
        {
            var d = g.State.Daily;
            int day = DayOf(utc);
            // The streak counts days the player actually played: offline catch-up can roll a day's
            // tasks (in simulated time) but isn't a login.
            if (!g.IsSimulating && day > d.LastLoginDay)
            {
                d.Streak = d.LastLoginDay == day - 1 ? d.Streak + 1 : 1;
                d.LastLoginDay = day;
                d.BestStreak = Math.Max(d.BestStreak, d.Streak);
            }
            if (day <= d.Day) return false;
            d.Day = day;
            d.BonusClaimed = false;
            d.Tasks.Clear();
            d.Tasks.AddRange(Generate(g, day));
            d.BonusCoins = BaseReward(g) * 2;
            return true;
        }

        /// <summary>Base coins for one task: grows with total level.</summary>
        public static long BaseReward(Game g) { return 150 + 20L * g.State.TotalLevel(g.Content); }

        public static long RewardFor(Game g, DailyTask t) { return (long)Math.Round(t.RewardCoins * StreakMultiplier(g.State.Daily.Streak)); }

        public static long BonusFor(Game g)
        {
            var d = g.State.Daily;
            return (long)Math.Round((d.BonusCoins > 0 ? d.BonusCoins : BaseReward(g) * 2) * StreakMultiplier(d.Streak));
        }

        /// <summary>Pays a finished task. Returns the coins (0 if not done or already claimed).</summary>
        public static long Claim(Game g, int index)
        {
            var d = g.State.Daily;
            if (index < 0 || index >= d.Tasks.Count) return 0;
            var t = d.Tasks[index];
            if (t.Claimed || !t.Complete(g.State)) return 0;
            t.Claimed = true;
            long coins = RewardFor(g, t);
            Pay(g, coins);
            return coins;
        }

        public static bool CanClaimBonus(GameState s)
        {
            var d = s.Daily;
            if (d.BonusClaimed || d.Tasks.Count == 0) return false;
            foreach (var t in d.Tasks) if (!t.Claimed) return false;
            return true;
        }

        public static long ClaimBonus(Game g)
        {
            if (!CanClaimBonus(g.State)) return 0;
            g.State.Daily.BonusClaimed = true;
            long coins = BonusFor(g);
            Pay(g, coins);
            return coins;
        }

        /// <summary>Finished tasks waiting to be claimed (+1 for the bonus): the top-bar badge.</summary>
        public static int Claimable(GameState s)
        {
            int n = 0;
            foreach (var t in s.Daily.Tasks) if (!t.Claimed && t.Complete(s)) n++;
            if (CanClaimBonus(s)) n++;
            return n;
        }

        /// <summary>
        /// For a Make task: the inputs you have none of (enough for one action), e.g. "Raw Shrimp, Logs". Null when
        /// nothing is missing or the task isn't a Make task. The daily window shows it as a hint.
        /// </summary>
        public static string MissingMaterials(Game g, DailyTask t)
        {
            if (t.Kind != DailyKind.Make || t.Complete(g.State)) return null;
            var skill = g.Content.Skill(t.SkillId);
            if (skill == null) return null;
            foreach (var n in skill.Nodes)
            {
                if (n.Inputs.Count == 0 || n.Outputs.Count == 0 || n.Outputs[0].ItemId != t.TargetId) continue;
                var missing = new List<string>();
                foreach (var i in g.Inputs(n)) if (g.State.Bank.Count(i.ItemId) < i.Count) missing.Add(g.Content.ItemName(i.ItemId));
                return missing.Count == 0 ? null : string.Join(", ", missing.ToArray());
            }
            return null;
        }

        static void Pay(Game g, long coins)
        {
            g.State.Bank.Add(ItemIds.Coins, coins);
            g.RaiseItemGained(ItemIds.Coins, coins);
            g.State.Stats.Add(Stat.CoinsFromDailies, coins);
        }

        // ---------------- Generation ----------------

        /// <summary>Three tasks about different things, seeded by profile and day (same tasks after a reload).</summary>
        public static List<DailyTask> Generate(Game g, int day)
        {
            var c = g.Content;
            var s = g.State;
            var rnd = new Random(unchecked(Hash(s.ProfileId) * 31 + day));
            var pool = new List<DailyTask>();
            long reward = BaseReward(g);

            foreach (var skill in c.SkillList)
            {
                if (skill.Kind == SkillKind.Combat || skill.HasPlots) continue; // plots grow at their own pace: no daily goal fits
                // The best node you can do now; its first output is what you gather or make.
                NodeDef best = null;
                foreach (var n in skill.Nodes) if (!n.Animal && n.Repair == 0 && Ranks.NodeOpen(c, s, n) && (best == null || n.LevelRequired > best.LevelRequired)) best = n;
                if (best == null) continue;
                bool coinsOut = best.Outputs.Count == 0 || best.Outputs[0].ItemId == ItemIds.Coins;
                if (!coinsOut)
                {
                    double perMinute = 60.0 / g.ActionSeconds(best, false); // not overtime: it runs out before the day does
                    if (best.Forage != null) perMinute *= best.Forage.Clean(s.Skill(skill.Id).ProficiencyLevel(best.Id));
                    var kind = best.Inputs.Count > 0 ? DailyKind.Make : DailyKind.Gather;
                    pool.Add(new DailyTask { Kind = kind, SkillId = skill.Id, TargetId = best.Outputs[0].ItemId, Amount = Nice(perMinute * Minutes(rnd)), RewardCoins = reward });
                }
                if (skill.HasPens) continue; // pens count as training on their own: a Train goal would fill itself
                pool.Add(new DailyTask { Kind = DailyKind.Train, SkillId = skill.Id, Amount = 60L * (rnd.Next(3) == 0 ? 30 : rnd.Next(2) == 0 ? 20 : 15), RewardCoins = reward });
            }
            pool.Add(new DailyTask { Kind = DailyKind.Sell, Amount = Nice(300 + 40.0 * s.TotalLevel(c)), RewardCoins = reward });
            // Fight something you can beat: the toughest monster in an open area at or below your combat level.
            MonsterDef foe = null;
            int combat = CombatStyle.Level(s);
            foreach (var m in c.MonsterList) if (m.CombatLevel <= combat && Areas.Locked(c, s, m) == null && (foe == null || m.Hitpoints > foe.Hitpoints)) foe = m;
            // Roughly 10-15 minutes of fighting: a kill takes about HP/4 seconds plus the respawn.
            if (foe != null) pool.Add(new DailyTask { Kind = DailyKind.Kill, TargetId = foe.Id, Amount = Nice(Math.Max(5, 600 / (foe.Hitpoints / 4.0 + GameRules.MonsterRespawnSeconds))), RewardCoins = reward });

            // Pick three, at most one per skill, preferring different kinds.
            var picked = new List<DailyTask>();
            var usedSkills = new HashSet<string>();
            var usedKinds = new HashSet<DailyKind>();
            for (int pass = 0; pass < 2 && picked.Count < TaskCount; pass++)
            {
                var order = new List<DailyTask>(pool);
                Shuffle(order, rnd);
                foreach (var t in order)
                {
                    if (picked.Count >= TaskCount) break;
                    if (picked.Contains(t) || (t.SkillId != null && usedSkills.Contains(t.SkillId))) continue;
                    if (pass == 0 && usedKinds.Contains(t.Kind)) continue;
                    picked.Add(t);
                    if (t.SkillId != null) usedSkills.Add(t.SkillId);
                    usedKinds.Add(t.Kind);
                }
            }
            foreach (var t in picked) t.Baseline = s.Stats.Get(t.StatKey);
            return picked;
        }

        static double Minutes(Random rnd) { return 15 + rnd.Next(4) * 5; }

        /// <summary>Round to a friendly number: 137 → 140, 412 → 400, 2,380 → 2,400.</summary>
        public static long Nice(double v)
        {
            if (v <= 10) return Math.Max(1, (long)Math.Round(v));
            double step = v < 100 ? 5 : v < 1000 ? 10 : Math.Pow(10, Math.Floor(Math.Log10(v)) - 1);
            return (long)(Math.Round(v / step) * step);
        }

        static int Hash(string s)
        {
            int h = 17;
            foreach (char ch in s ?? "") h = unchecked(h * 31 + ch);
            return h;
        }

        static void Shuffle<T>(List<T> list, Random rnd)
        {
            for (int i = list.Count - 1; i > 0; i--)
            {
                int j = rnd.Next(i + 1);
                var tmp = list[i]; list[i] = list[j]; list[j] = tmp;
            }
        }
    }
}
