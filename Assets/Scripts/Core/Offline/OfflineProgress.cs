using System;
using System.Collections.Generic;

namespace Lemrov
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
        /// <summary>Seconds into the absence when the action stopped (to the minute: the end of its chunk).</summary>
        public double StoppedAfterSeconds;
        /// <summary>Net bank change per item; negative = used up.</summary>
        public readonly Dictionary<string, long> Items = new Dictionary<string, long>();
        public readonly Dictionary<string, double> Xp = new Dictionary<string, double>();
        /// <summary>skillId -> (levelBefore, levelAfter) for skills that levelled.</summary>
        public readonly Dictionary<string, int[]> Levels = new Dictionary<string, int[]>();
        public int Kills;
        /// <summary>Slayer posters finished and the points they paid; dungeon runs cleared (a chest each).</summary>
        public int SlayerTasks, SlayerPoints, DungeonRuns;
        public readonly List<PetDef> Pets = new List<PetDef>();
        /// <summary>petId -> seconds into the absence it was found (to the minute: the end of its chunk).</summary>
        public readonly Dictionary<string, double> PetFoundAfterSeconds = new Dictionary<string, double>();
        public readonly List<AchievementDef> Achievements = new List<AchievementDef>();
        /// <summary>Hidden nodes your surveys turned up while away (NodeDef.HiddenTile).</summary>
        public readonly List<NodeDef> NodesFound = new List<NodeDef>();
        /// <summary>Trips each skill's foreman made while away (their items are in Items).</summary>
        public readonly Dictionary<string, long> ForemanTrips = new Dictionary<string, long>();
        /// <summary>skillId -> (nodeId -> trips there): where each foreman worked.</summary>
        public readonly Dictionary<string, Dictionary<string, long>> ForemanNodes = new Dictionary<string, Dictionary<string, long>>();
        /// <summary>skillId -> (itemId -> count): what each foreman brought back (also counted in Items).</summary>
        public readonly Dictionary<string, Dictionary<string, long>> ForemanItems = new Dictionary<string, Dictionary<string, long>>();
        /// <summary>Divination: omens that came true while away with what each did, and those charged (Omens.cs).</summary>
        public readonly List<KeyValuePair<NodeDef, string>> OmensTrue = new List<KeyValuePair<NodeDef, string>>();
        public readonly List<NodeDef> OmensCharged = new List<NodeDef>();
        /// <summary>Daily tasks finished while away (the live toast is skipped during catch-up).</summary>
        public readonly List<DailyTask> DailyTasks = new List<DailyTask>();
        /// <summary>Coins paid at midnight for finished daily tasks you hadn't claimed (also in Items).</summary>
        public long DailyCoins;
        /// <summary>You died and wore gear: the Reaper is waiting for you to give him a piece of it.</summary>
        public bool ReaperAwaits;
        /// <summary>Deaths with no gear on: each left the Reaper's Mark.</summary>
        public int ReaperMarks;
        /// <summary>You explored the Abandoned Shack: Construction is learned (<see cref="Shack"/>).</summary>
        public bool ShackFound;
        /// <summary>Smaller news, a line each (overtime over, a blessing's tier, new abilities, quest steps, a Soul Ward used).</summary>
        public readonly List<OfflineNote> Notes = new List<OfflineNote>();
        /// <summary>Every node (and combat style) that gained proficiency while away, most gained first.</summary>
        public readonly List<ProficiencyGain> Proficiency = new List<ProficiencyGain>();

        public bool HasAnything { get { return Items.Count > 0 || Xp.Count > 0 || Proficiency.Count > 0 || Kills > 0 || Pets.Count > 0 || Achievements.Count > 0 || NodesFound.Count > 0 || ForemanTrips.Count > 0 || DailyTasks.Count > 0 || OmensTrue.Count > 0 || OmensCharged.Count > 0 || DailyCoins > 0 || StopReason != null || ReaperAwaits || ReaperMarks > 0 || ShackFound || Notes.Count > 0; } }

        internal void Note(OfflineNoteKind kind, string id, string text) { Notes.Add(new OfflineNote { Kind = kind, Id = id, Text = text }); }
    }

    /// <summary>What an <see cref="OfflineNote"/> is about (picks its icon).</summary>
    public enum OfflineNoteKind { Overtime, TempWorker, Blessing, Ability, RotationSlot, Quest, SoulWard }

    /// <summary>One line of small news from the time away.</summary>
    public sealed class OfflineNote
    {
        public OfflineNoteKind Kind;
        /// <summary>The skill, god, ability or quest it is about (null: a Soul Ward).</summary>
        public string Id;
        public string Text;
    }

    /// <summary>Proficiency gained on one node (or one combat style, when <see cref="NodeId"/> is null) while away.</summary>
    public sealed class ProficiencyGain
    {
        public string SkillId, NodeId;
        public int LevelBefore, LevelAfter;
        public double XpGained;
        /// <summary>0-1 toward the next level, after.</summary>
        public double Progress;
    }

    /// <summary>
    /// Runs the saved action for the time the player was away, through the same Tick code as
    /// live play. Time is clamped to [0, cap] so a changed system clock can't grant extra time.
    /// </summary>
    public static class OfflineProgress
    {
        /// <summary>Simulated in chunks so long absences stay responsive to future per-chunk rules.</summary>
        public const double ChunkSeconds = 60;
        /// <summary>Idle with no foreman working, nothing happens per action: bigger chunks (one graph sample each)
        /// keep a long absence quick to catch up. Exchange decay and restock are exact for any chunk size.</summary>
        const double IdleChunkSeconds = History.Interval;

        /// <summary>
        /// Seconds of offline time earned by now: since the last save, but never before the latest clock any
        /// save has seen. Setting the clock back can't add time; going forward then back can't be repeated.
        /// </summary>
        public static double SecondsAway(GameState s, DateTime nowUtc)
        {
            var from = s.LastSavedUtc > s.ClockHighUtc ? s.LastSavedUtc : s.ClockHighUtc;
            return Math.Max(0, (nowUtc - from).TotalSeconds);
        }

        /// <summary>
        /// Offline seconds to simulate on load or resume, settling the clock bookkeeping in <paramref name="s"/>.
        /// If the clock is behind the latest time a save has seen, it went back: the mark moves back to now (so a
        /// clock that was wrongly far ahead, like a phone booting in 2038, can't stop offline time for years) and
        /// what that jump could have earned (at most the offline cap) is owed, paid from the next absences. So going
        /// forward and back still can't be repeated for more time.
        /// </summary>
        public static double Claim(GameState s, DateTime nowUtc, double capSeconds = GameRules.OfflineCapHours * 3600)
        {
            // A restock bought in while the clock was ahead would hold every later one back until that date. What was
            // bought still counts against the restock on now, so setting the clock back can't refill it.
            int window = TradingPost.WindowOf(nowUtc);
            if (s.Trade.Window > window) s.Trade.Window = window;
            if (nowUtc < s.ClockHighUtc)
            {
                double jump = Math.Min(capSeconds, (s.ClockHighUtc - nowUtc).TotalSeconds);
                s.ClockDebtSeconds = Math.Min(capSeconds, s.ClockDebtSeconds + jump);
                s.ClockHighUtc = nowUtc;
                if (s.LastSavedUtc > nowUtc) s.LastSavedUtc = nowUtc;
                // Days only move forward, but not to a day that hasn't come: tomorrow rolls new tasks again.
                int today = Dailies.DayOf(nowUtc);
                if (s.Daily.Day > today) s.Daily.Day = today;
                return 0;
            }
            double away = SecondsAway(s, nowUtc);
            double pay = Math.Min(away, s.ClockDebtSeconds);
            s.ClockDebtSeconds -= pay;
            return away - pay;
        }

        static void Count(Dictionary<string, Dictionary<string, long>> into, string skillId, string key, long n)
        {
            Dictionary<string, long> d;
            if (!into.TryGetValue(skillId, out d)) into[skillId] = d = new Dictionary<string, long>();
            long had;
            d.TryGetValue(key, out had);
            d[key] = had + n;
        }

        public static OfflineReport Apply(Game game, double secondsAway, double capSeconds = GameRules.OfflineCapHours * 3600)
        {
            var report = new OfflineReport { SecondsAway = Math.Max(0, secondsAway) };
            double toSimulate = Math.Min(report.SecondsAway, capSeconds);
            report.Capped = report.SecondsAway > capSeconds;
            // Idle time runs too: the Exchange restocks, foremen gather and history moves on as they would live.
            if (toSimulate <= 0) return report;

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
            var profBefore = ProficiencySnapshot(game.State);
            var tierBefore = new Dictionary<string, int>();
            foreach (var g in game.Content.GodList) tierBefore[g.Id] = Devotion.Tier(game.State, g.Id);

            Action<string> onKill = id => report.Kills++;
            Action<ActionCompletedInfo> onForeman = info =>
            {
                long n;
                report.ForemanTrips.TryGetValue(info.SkillId, out n);
                report.ForemanTrips[info.SkillId] = n + 1;
                Count(report.ForemanNodes, info.SkillId, info.NodeId, 1);
                foreach (var st in info.Gained) Count(report.ForemanItems, info.SkillId, st.ItemId, st.Count);
            };
            game.ForemanCompleted += onForeman;
            double clockAt = 0; // seconds into the absence simulated so far (end of the current chunk)
            Action<PetDef> onPet = p => { report.Pets.Add(p); report.PetFoundAfterSeconds[p.Id] = clockAt; };
            game.PetFound += onPet;
            Action<AchievementDef> onAch = a => report.Achievements.Add(a);
            game.AchievementUnlocked += onAch;
            Action<ActionCompletedInfo> onDone = info =>
            {
                if (info.FoundNode != null) report.NodesFound.Add(info.FoundNode);
                if (info.PoiExplored && info.Poi != null && info.Poi.Id == Shack.PoiId) report.ShackFound = true;
            };
            game.ActionCompleted += onDone;
            Action<NodeDef, string> onOmen = (n, did) => report.OmensTrue.Add(new KeyValuePair<NodeDef, string>(n, did));
            game.OmenCameTrue += onOmen;
            Action<NodeDef> onCharged = n => report.OmensCharged.Add(n);
            game.OmenCharged += onCharged;
            Action<DailyTask> onDaily = t => report.DailyTasks.Add(t);
            game.DailyTaskDone += onDaily;
            Action<SlayerTask, int> onSlayer = (t, points) => { report.SlayerTasks++; report.SlayerPoints += points; };
            game.SlayerTaskDone += onSlayer;
            Action<DungeonRun> onRun = run => report.DungeonRuns++;
            game.DungeonCleared += onRun;
            Action<long> onDailyRolled = paid => report.DailyCoins += paid;
            game.DailyRolled += onDailyRolled;
            Action<ReaperVisit> onReaper = v =>
            {
                if (v == ReaperVisit.Awaits) report.ReaperAwaits = true;
                else if (v == ReaperVisit.Mark) report.ReaperMarks++;
                else report.Note(OfflineNoteKind.SoulWard, null, "Your Soul Ward turned the Reaper away");
            };
            game.ReaperCame += onReaper;
            Action<string> onOvertime = id => report.Note(OfflineNoteKind.Overtime, id, game.Content.Skill(id).Name + " overtime is over");
            game.OvertimeEnded += onOvertime;
            Action<string> onTemp = id => report.Note(OfflineNoteKind.TempWorker, id, game.Content.Skill(id).Name + " temp worker's time is up");
            game.TempWorkerEnded += onTemp;
            // The last step is the quest itself: one line, not two.
            Action<QuestDef, QuestStep> onQuestStep = (q, step) => report.Note(OfflineNoteKind.Quest, q.Id,
                (Quests.IsDone(game.State, q.Id) ? "Quest complete: " : "Quest step done: ") + q.Name);
            game.QuestStepDone += onQuestStep;
            // The first stop only, so the reason matches StoppedAfterSeconds (a queue can stop again later).
            Action<string> onStop = reason => { if (reason != null && report.StopReason == null) report.StopReason = reason; };
            game.MonsterKilled += onKill;
            game.ActionChanged += onStop;
            game.IsSimulating = true;
            var fight = game.CurrentAction as CombatAction;
            if (fight != null) fight.CalmGiant();
            // Dates (daily reset, achievement and pet dates) follow simulated time, starting when the player left.
            var realNow = game.Now;
            DateTime leftAt = realNow() - TimeSpan.FromSeconds(report.SecondsAway);
            game.Now = () => leftAt.AddSeconds(clockAt);
            try
            {
                double done = 0;
                while (done < toSimulate)
                {
                    double chunk = game.IsIdle && !game.AnyForemanWorking ? IdleChunkSeconds : ChunkSeconds;
                    double step = Math.Min(chunk, toSimulate - done);
                    clockAt = done + step;
                    game.Tick(step);
                    done += step;
                    if (report.StopReason != null && report.StoppedAfterSeconds == 0) report.StoppedAfterSeconds = done;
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
                game.ActionCompleted -= onDone;
                game.OmenCameTrue -= onOmen;
                game.OmenCharged -= onCharged;
                game.DailyTaskDone -= onDaily;
                game.SlayerTaskDone -= onSlayer;
                game.DungeonCleared -= onRun;
                game.DailyRolled -= onDailyRolled;
                game.ReaperCame -= onReaper;
                game.OvertimeEnded -= onOvertime;
                game.TempWorkerEnded -= onTemp;
                game.QuestStepDone -= onQuestStep;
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
            DiffProficiency(report, profBefore, ProficiencySnapshot(game.State));
            NoteAbilities(report, game.Content);
            foreach (var g in game.Content.GodList) NoteBlessing(report, g, tierBefore[g.Id], Devotion.Tier(game.State, g.Id));
            game.SyncState();
            return report;
        }

        /// <summary>A line for each ability a combat style's proficiency unlocked, and one if it opened rotation slots.</summary>
        static void NoteAbilities(OfflineReport report, GameContent c)
        {
            foreach (var p in report.Proficiency)
            {
                if (p.NodeId != null) continue;
                foreach (var a in c.AbilitiesFor(p.SkillId))
                    if (a.Proficiency > p.LevelBefore && a.Proficiency <= p.LevelAfter)
                        report.Note(OfflineNoteKind.Ability, a.Id, "New ability: " + a.Name);
                int slots = Abilities.Slots(p.LevelAfter) - Abilities.Slots(p.LevelBefore);
                if (slots > 0) report.Note(OfflineNoteKind.RotationSlot, p.SkillId, c.Skill(p.SkillId).Name + ": " + (slots == 1 ? "a new rotation slot" : slots + " new rotation slots"));
            }
        }

        /// <summary>A line if a god's blessing ended up at another tier than you left it at (what it did between doesn't matter).</summary>
        static void NoteBlessing(OfflineReport report, GodDef g, int before, int after)
        {
            if (after == before) return;
            string how = after == 0 ? " faded away" : (after > before ? " rose to Tier " : " fell to Tier ") + new string('I', after);
            report.Note(OfflineNoteKind.Blessing, g.Id, g.Name + "'s blessing" + how);
        }

        /// <summary>Proficiency xp keyed "skill|node" (nodes) or "skill|" (combat styles).</summary>
        static Dictionary<string, double> ProficiencySnapshot(GameState s)
        {
            var d = new Dictionary<string, double>();
            foreach (var st in s.Skills.Values)
                foreach (var kv in st.ProficiencyXp) d[st.SkillId + "|" + kv.Key] = kv.Value;
            foreach (var kv in s.StyleProficiency) d[kv.Key + "|"] = kv.Value;
            return d;
        }

        static void DiffProficiency(OfflineReport report, Dictionary<string, double> before, Dictionary<string, double> after)
        {
            foreach (var kv in after)
            {
                double was;
                before.TryGetValue(kv.Key, out was);
                if (kv.Value <= was) continue;
                int bar = kv.Key.IndexOf('|');
                string node = kv.Key.Substring(bar + 1);
                bool isNode = node.Length > 0; // a node's proficiency (its own curve) or a combat style's (the skill curve)
                report.Proficiency.Add(new ProficiencyGain
                {
                    SkillId = kv.Key.Substring(0, bar),
                    NodeId = isNode ? node : null,
                    LevelBefore = isNode ? ProficiencyCurve.LevelForXp(was) : XpTable.LevelForXp(was),
                    LevelAfter = isNode ? ProficiencyCurve.LevelForXp(kv.Value) : XpTable.LevelForXp(kv.Value),
                    XpGained = kv.Value - was,
                    Progress = isNode ? ProficiencyCurve.ProgressToNext(kv.Value) : XpTable.ProgressToNext(kv.Value),
                });
            }
            report.Proficiency.Sort((a, b) => b.XpGained.CompareTo(a.XpGained));
        }
    }
}
