using System;
using System.Collections.Generic;
using Lemrov.Util;

namespace Lemrov
{
    /// <summary>The action queue: steps, their limits, and moving on to the next one.</summary>
    public sealed partial class Game
    {
        // ---------------- Action queue ----------------

        bool fromQueue;

        public bool QueueRunning { get { return State.QueueActive != null; } }

        /// <summary>Seconds the queue has planned: what's left of the running step plus every waiting one.</summary>
        public double QueueSecondsPlanned
        {
            get
            {
                double t = State.QueueActive != null ? State.QueueActive.SecondsLeft : 0;
                foreach (var e in State.Queue) t += e.Minutes * 60.0;
                return t;
            }
        }

        /// <summary>While the queue runs: the step on now (1-based) and the steps in this run (finished + now + waiting).</summary>
        public int QueueStep { get { return State.QueueRunDone + 1; } }
        public int QueueSteps { get { return State.QueueRunDone + 1 + State.Queue.Count; } }

        /// <summary>While the queue runs: the share of this run's time used, finished steps' time plus the running
        /// step's, against that plus what's still planned (0..1).</summary>
        public double QueueRunProgress
        {
            get
            {
                if (State.QueueActive == null) return 0;
                double used = State.QueueRunSeconds + State.QueueActive.Elapsed;
                double all = used + QueueSecondsPlanned;
                return all > 0 ? Math.Min(1, used / all) : 0;
            }
        }

        /// <summary>Hours the queue holds: <see cref="GameRules.QueueBaseHours"/> plus the hours bought.</summary>
        public int QueueHours { get { return Math.Min(GameRules.QueueMaxHours, GameRules.QueueBaseHours + Math.Max(0, State.QueueHoursBought)); } }

        public int QueueCapMinutes { get { return QueueHours * 60; } }

        /// <summary>Coins for the next queue hour; 0 when the queue is already at <see cref="GameRules.QueueMaxHours"/>.</summary>
        public long NextQueueHourCost
        {
            get { return QueueHours >= GameRules.QueueMaxHours ? 0 : GameRules.QueueHourCost(State.QueueHoursBought + 1); }
        }

        /// <summary>Null if you can buy another queue hour now, else why not.</summary>
        public string CanBuyQueueHour()
        {
            if (QueueHours >= GameRules.QueueMaxHours) return "The queue already holds " + GameRules.QueueMaxHours + " hours";
            long cost = NextQueueHourCost;
            if (!State.Bank.Has(ItemIds.Coins, cost)) return "Needs " + Format.Whole(cost) + " coins";
            return null;
        }

        /// <summary>Pay for one more hour of queue.</summary>
        public bool BuyQueueHour(out string why)
        {
            why = CanBuyQueueHour();
            if (why != null) return false;
            long cost = NextQueueHourCost;
            State.Bank.TryRemove(ItemIds.Coins, cost);
            State.Stats.Add(Stat.CoinsSpent, cost);
            State.Stats.Add(Stat.QueueHourCoins, cost);
            State.QueueHoursBought++;
            if (QueueChanged != null) QueueChanged();
            return true;
        }

        /// <summary>Whole minutes still free in the queue (<see cref="QueueCapMinutes"/>). Steps planned before the cap
        /// shrank keep their time; nothing new fits until they run down.</summary>
        public int QueueMinutesFree
        {
            get { return Math.Max(0, (int)Math.Floor((QueueCapMinutes * 60.0 - QueueSecondsPlanned) / 60.0 + 1e-9)); }
        }

        /// <summary>Add a step, shortened to fit the queue's hours if needed. False (with why) when the queue is full.</summary>
        public bool Enqueue(QueueEntry e, out string why)
        {
            int free = QueueMinutesFree;
            if (free < 1) { why = "The queue is full (" + QueueHours + " hours planned)"; return false; }
            e.Minutes = Math.Max(1, Math.Min(e.Minutes, free));
            State.Queue.Add(e);
            why = null;
            if (QueueChanged != null) QueueChanged();
            return true;
        }

        public bool Enqueue(QueueEntry e) { string why; return Enqueue(e, out why); }

        /// <summary>"Level 80 needs about 2d 4h; this step ends after 3h" (a find: "Iron Sword: 34% chance in this step's
        /// 1h"), or null when its time is enough (a find: at least an even chance).</summary>
        public string QueueStopWarning(QueueEntry e)
        {
            if (e.Limit == QueueLimit.Found)
            {
                double odds = QueueFindOdds(e, e.SecondsLeft);
                if (odds < 0 || odds >= 0.5) return null;
                return Util.Format.Percent(odds) + " chance of " + e.GoalText(Content).Replace(" found", "") + " in this step's " + Util.Format.Minutes(e.Minutes);
            }
            double need = QueueStopSeconds(e);
            if (need < 0 || need <= e.SecondsLeft) return null;
            string goal = e.Limit == QueueLimit.Level ? "Level " + e.Amount : e.Limit == QueueLimit.Actions ? e.Amount + " " + Util.Format.Plural(e.Unit, e.Amount) : e.GoalText(Content);
            return goal + " needs about " + Util.Format.Duration(need) + "; this step ends after " + Util.Format.Minutes(e.Minutes);
        }

        /// <summary>Why a waiting step would be skipped if it started now (unknown, level too low, no materials), or null.
        /// A level that an earlier step's "until level" goal will reach is no problem: the level is only checked when
        /// the step starts.</summary>
        public string QueueProblem(QueueEntry e)
        {
            if (e.DungeonId != null) { var d = Content.Dungeon(e.DungeonId); return d == null ? "Unknown dungeon" : Dungeons.Locked(State, d); }
            if (e.IsCombat) { var m = Content.Monster(e.MonsterId); return m == null ? "Unknown monster" : Areas.Locked(Content, State, m); }
            if (e.IsPenRound) return PenAnimalCount == 0 ? "No animals in your pens" : null; // happy now, they won't be by its turn
            string why = CanStartSkill(e.SkillId, e.NodeId);
            if (why == null) return null;
            var skill = Content.Skill(e.SkillId);
            var node = skill == null ? null : skill.Node(e.NodeId);
            if (node != null && State.Level(e.SkillId) < node.LevelRequired && Ranks.NodeLock(Content, State, node) == why
                && QueuePlannedLevel(e) >= node.LevelRequired) return null;
            return why;
        }

        /// <summary>The highest "until level" goal for <paramref name="e"/>'s skill among the running step and the
        /// steps queued before it (0 if none).</summary>
        int QueuePlannedLevel(QueueEntry e)
        {
            int best = 0;
            var a = State.QueueActive;
            if (a != null && !a.IsCombat && a.Limit == QueueLimit.Level && a.SkillId == e.SkillId) best = a.Amount;
            foreach (var q in State.Queue)
            {
                if (q == e) break;
                if (!q.IsCombat && q.Limit == QueueLimit.Level && q.SkillId == e.SkillId) best = Math.Max(best, q.Amount);
            }
            return best;
        }

        public void RemoveQueued(int index)
        {
            if (index < 0 || index >= State.Queue.Count) return;
            State.Queue.RemoveAt(index);
            if (QueueChanged != null) QueueChanged();
        }

        public void MoveQueued(int index, int delta)
        {
            int to = index + delta;
            if (index < 0 || index >= State.Queue.Count || to < 0 || to >= State.Queue.Count) return;
            var e = State.Queue[index];
            State.Queue.RemoveAt(index);
            State.Queue.Insert(to, e);
            if (QueueChanged != null) QueueChanged();
        }

        /// <summary>Queued step: switch to the next kind of early stop (none → actions → level). The panel uses
        /// <see cref="SetQueuedGoal"/>; kept for "+ Queue" shortcuts and tests.</summary>
        public void CycleQueuedLimit(int index)
        {
            if (index < 0 || index >= State.Queue.Count) return;
            State.Queue[index].CycleLimit(State);
            if (QueueChanged != null) QueueChanged();
        }

        /// <summary>Queued step: raise (dir &gt; 0) or lower its time by one step (15 min under an hour, then 1 h),
        /// never past the queue's hours. Fill (dir = 0) gives it all the free time.</summary>
        public void StepQueuedMinutes(int index, int dir)
        {
            if (index < 0 || index >= State.Queue.Count) return;
            var e = State.Queue[index];
            int free = QueueMinutesFree;
            int m = dir == 0 ? e.Minutes + free : e.Minutes + Math.Sign(dir) * QueueEntry.MinuteStep(e.Minutes, dir);
            if (dir < 0 && e.Minutes > 60 && m < 60) m = 60;
            m = Math.Max(Math.Min(15, e.Minutes), Math.Min(e.Minutes + free, m));
            if (m == e.Minutes) return;
            e.Minutes = m;
            if (QueueChanged != null) QueueChanged();
        }

        /// <summary>Queued step: raise (dir &gt; 0) or lower its early-stop amount by one step.</summary>
        public void StepQueuedAmount(int index, int dir)
        {
            if (index < 0 || index >= State.Queue.Count) return;
            State.Queue[index].StepAmount(dir);
            if (QueueChanged != null) QueueChanged();
        }

        public void ClearQueue()
        {
            State.Queue.Clear();
            if (QueueChanged != null) QueueChanged();
        }

        /// <summary>Start the next queued step now (replaces whatever is running).</summary>
        public void StartQueue()
        {
            if (State.Queue.Count == 0) return;
            NextInQueue();
        }

        /// <summary>Stop following the queue; the current action keeps running.</summary>
        public void PauseQueue()
        {
            State.QueueActive = null;
            if (QueueChanged != null) QueueChanged();
        }

        public event Action QueueChanged;

        /// <summary>After a tick or click: move on when the running step hit its limit or stopped.</summary>
        void ProcessQueue()
        {
            var q = State.QueueActive;
            if (q == null) return;
            if (current == null || q.Reached(State)) NextInQueue();
        }

        void NextInQueue()
        {
            var finished = State.QueueActive;
            State.QueueActive = null;
            // A new run starts from a stop; otherwise the finished step counts towards this one.
            if (finished == null) { State.QueueRunDone = 0; State.QueueRunSeconds = 0; }
            else { State.QueueRunDone++; State.QueueRunSeconds += finished.Elapsed; }
            while (State.Queue.Count > 0)
            {
                var e = State.Queue[0];
                State.Queue.RemoveAt(0);
                e.Done = 0;
                e.Elapsed = 0;
                if (e.Reached(State)) { Say("Skipped " + e.What(Content) + ": already done"); continue; }
                if (QueueAlreadyOwned(e)) { Say("Skipped " + e.What(Content) + ": you already have " + e.ItemName(Content)); continue; }
                string why;
                fromQueue = true;
                bool ok = e.DungeonId != null ? StartDungeon(e.DungeonId, out why) : e.IsCombat ? StartCombat(e.MonsterId, out why) : StartSkill(e.SkillId, e.NodeId, out why);
                fromQueue = false;
                if (!ok) { Say("Skipped " + e.What(Content) + ": " + why); continue; }
                State.QueueActive = e;
                Say("Queue: " + e.What(Content) + " (" + e.LimitText(Content) + ")");
                if (QueueChanged != null) QueueChanged();
                return;
            }
            if (finished != null)
            {
                if (current != null && finished.Reached(State)) StopAction(null);
                else if (current == null && ActionChanged != null) ActionChanged(null);
                Say("Queue finished");
            }
            if (QueueChanged != null) QueueChanged();
        }

        void Say(string msg) { if (QueueMessage != null) QueueMessage(msg); }

        /// <summary>Count an action towards the running step; stop the action once the limit is hit.</summary>
        void CountForQueue(bool matches)
        {
            var q = State.QueueActive;
            if (q == null || !matches) return;
            if (q.Limit == QueueLimit.Actions) q.Done++;
            if (q.Reached(State) && current != null)
            {
                current = null; // ends the action's loop; ProcessQueue starts the next step
                State.CurrentAction = null;
            }
        }
    }
}
