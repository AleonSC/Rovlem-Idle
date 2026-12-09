using System;
using System.Collections.Generic;

namespace Rovlem
{
    /// <summary>"While you were away" summary shown after loading a profile.</summary>
    public sealed class OfflineReport
    {
        public double SecondsAway;
        public double SecondsSimulated;
        public bool Capped;
        /// <summary>Action that was running when the player left (null if idle).</summary>
        public string ActionDescription;
        /// <summary>Why the action ended while away (null if it is still running).</summary>
        public string StopReason;
        /// <summary>Net bank change per item; negative = used up.</summary>
        public readonly Dictionary<string, long> Items = new Dictionary<string, long>();
        public readonly Dictionary<string, double> Xp = new Dictionary<string, double>();
        /// <summary>skillId -> (levelBefore, levelAfter) for skills that levelled.</summary>
        public readonly Dictionary<string, int[]> Levels = new Dictionary<string, int[]>();
        public int Kills;
        public readonly List<PetDef> Pets = new List<PetDef>();
        public readonly List<AchievementDef> Achievements = new List<AchievementDef>();
        /// <summary>Trips each skill's foreman made while away (their items are in Items).</summary>
        public readonly Dictionary<string, long> ForemanTrips = new Dictionary<string, long>();

        public bool HasAnything { get { return Items.Count > 0 || Xp.Count > 0 || Kills > 0 || Pets.Count > 0 || Achievements.Count > 0 || ForemanTrips.Count > 0 || StopReason != null; } }
    }

    /// <summary>
    /// Runs the saved action for the time the player was away, through the same Tick code as
    /// live play. Time is clamped to [0, cap] so a changed system clock can't grant extra time.
    /// </summary>
    public static class OfflineProgress
    {
        /// <summary>Simulated in chunks so long absences stay responsive to future per-chunk rules.</summary>
        const double ChunkSeconds = 60;

        /// <summary>
        /// Seconds of offline time earned by now: since the last save, but never before the latest clock any
        /// save has seen. Setting the clock back can't add time; going forward then back can't be repeated.
        /// </summary>
        public static double SecondsAway(GameState s, DateTime nowUtc)
        {
            var from = s.LastSavedUtc > s.ClockHighUtc ? s.LastSavedUtc : s.ClockHighUtc;
            return Math.Max(0, (nowUtc - from).TotalSeconds);
        }

        public static OfflineReport Apply(Game game, double secondsAway, double capSeconds = GameRules.OfflineCapHours * 3600)
        {
            var report = new OfflineReport { SecondsAway = Math.Max(0, secondsAway) };
            double toSimulate = Math.Min(report.SecondsAway, capSeconds);
            report.Capped = report.SecondsAway > capSeconds;
            // Idle still runs when a foreman is working (they gather while you're away doing nothing).
            if ((game.IsIdle && !game.AnyForemanWorking) || toSimulate <= 0) return report;

            if (!game.IsIdle) report.ActionDescription = game.CurrentAction.Describe;
            var bankBefore = game.State.Bank.Snapshot();
            var xpBefore = new Dictionary<string, double>();
            var levelBefore = new Dictionary<string, int>();
            foreach (var s in game.Content.SkillList)
            {
                var st = game.State.Skill(s.Id);
                xpBefore[s.Id] = st.Xp;
                levelBefore[s.Id] = st.Level;
            }

            Action<string> onKill = id => report.Kills++;
            Action<ActionCompletedInfo> onForeman = info =>
            {
                long n;
                report.ForemanTrips.TryGetValue(info.SkillId, out n);
                report.ForemanTrips[info.SkillId] = n + 1;
            };
            game.ForemanCompleted += onForeman;
            Action<PetDef> onPet = p => report.Pets.Add(p);
            game.PetFound += onPet;
            Action<AchievementDef> onAch = a => report.Achievements.Add(a);
            game.AchievementUnlocked += onAch;
            Action<string> onStop = reason => { if (reason != null) report.StopReason = reason; };
            game.MonsterKilled += onKill;
            game.ActionChanged += onStop;
            game.IsSimulating = true;
            // Dates (daily reset, achievement and pet dates) follow simulated time, starting when the player left.
            var realNow = game.Now;
            DateTime leftAt = realNow() - TimeSpan.FromSeconds(report.SecondsAway);
            double clockAt = 0;
            game.Now = () => leftAt.AddSeconds(clockAt);
            try
            {
                double done = 0;
                while (done < toSimulate && (!game.IsIdle || game.AnyForemanWorking))
                {
                    double step = Math.Min(ChunkSeconds, toSimulate - done);
                    clockAt = done + step;
                    game.Tick(step);
                    done += step;
                }
                // Catch what the last part-second missed, so it lands in this report rather than as a live toast.
                game.CheckAchievements();
                game.CheckDailies();
                report.SecondsSimulated = done;
                game.State.Stats.Add(Stat.OfflineSeconds, done);
                game.State.Stats.Add(Stat.OfflineSessions, 1);
            }
            finally
            {
                game.Now = realNow;
                game.IsSimulating = false;
                game.MonsterKilled -= onKill;
                game.ForemanCompleted -= onForeman;
                game.PetFound -= onPet;
                game.AchievementUnlocked -= onAch;
                game.ActionChanged -= onStop;
            }

            // Diff the bank and skills.
            var after = game.State.Bank.Snapshot();
            foreach (var kv in after)
            {
                long before;
                bankBefore.TryGetValue(kv.Key, out before);
                if (kv.Value != before) report.Items[kv.Key] = kv.Value - before;
            }
            foreach (var kv in bankBefore)
                if (!after.ContainsKey(kv.Key)) report.Items[kv.Key] = -kv.Value;

            foreach (var s in game.Content.SkillList)
            {
                var st = game.State.Skill(s.Id);
                double gained = st.Xp - xpBefore[s.Id];
                if (gained > 0) report.Xp[s.Id] = gained;
                if (st.Level > levelBefore[s.Id]) report.Levels[s.Id] = new[] { levelBefore[s.Id], st.Level };
            }
            game.SyncState();
            return report;
        }
    }
}
