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

        /// <summary>Whole minutes still free in the 24-hour queue.</summary>
        public int QueueMinutesFree
        {
            get { return Math.Max(0, (int)Math.Floor((QueueEntry.MaxTotalMinutes * 60.0 - QueueSecondsPlanned) / 60.0 + 1e-9)); }
        }

        /// <summary>Add a step, shortened to fit the 24 hours if needed. False (with why) when the queue is full.</summary>
        public bool Enqueue(QueueEntry e, out string why)
        {
            int free = QueueMinutesFree;
            if (free < 1) { why = "The queue is full (24 hours planned)"; return false; }
            e.Minutes = Math.Max(1, Math.Min(e.Minutes, free));
            State.Queue.Add(e);
            why = null;
            if (QueueChanged != null) QueueChanged();
            return true;
        }

        public bool Enqueue(QueueEntry e) { string why; return Enqueue(e, out why); }

        /// <summary>
        /// About how many seconds a skill step needs to reach its early stop (N actions or level N) at
        /// today's speed: shop boosts, mastery, pet, and for theft the success chance and stuns. -1 when
        /// there is no early stop or no estimate (combat, unknown node). Ignores speed-ups along the way.
        /// </summary>
        public double QueueStopSeconds(QueueEntry e)
        {
            if (e.IsCombat || e.Limit == QueueLimit.UntilStops) return -1;
            var s = Content.Skill(e.SkillId);
            var n = s != null ? s.Node(e.NodeId) : null;
            if (n == null) return -1;
            double perAttempt = ActionSeconds(n), win = 1;
            if (n.Theft != null)
            {
                win = TheftDef.Chance(n, State.Level(n.SkillId), State.Skill(n.SkillId).MasteryLevel(n.Id));
                perAttempt += (1 - win) * n.Theft.StunSeconds;
            }
            if (e.Limit == QueueLimit.Actions) return Math.Max(0, e.Amount - e.Done) * perAttempt;
            double need = XpTable.XpForLevel(e.Amount) - State.Skill(e.SkillId).Xp;
            if (need <= 0) return 0;
            double xp = XpPerAction(n) * (win + (1 - win) * GameRules.TheftFailXp) * PetXpMultiplier(e.SkillId) * (1 + Outfits.Bonus(Content, State, e.SkillId)) * (1 + Jewellery.Bonus(Content, State, e.SkillId, JewelKind.Xp));
            return xp > 0 ? need / xp * perAttempt : -1;
        }

        /// <summary>"Level 80 needs about 2d 4h; this step ends after 3h", or null when its time is enough.</summary>
        public string QueueStopWarning(QueueEntry e)
        {
            double need = QueueStopSeconds(e);
            if (need < 0 || need <= e.SecondsLeft) return null;
            string goal = e.Limit == QueueLimit.Level ? "Level " + e.Amount : e.Amount + " actions";
            return goal + " needs about " + Format.Duration(need) + "; this step ends after " + Format.Minutes(e.Minutes);
        }

        /// <summary>Why a waiting step would be skipped if it started now (unknown, level too low, no materials), or null.</summary>
        public string QueueProblem(QueueEntry e)
        {
            if (e.IsCombat) { var m = Content.Monster(e.MonsterId); return m == null ? "Unknown monster" : Areas.Locked(Content, State, m); }
            return CanStartSkill(e.SkillId, e.NodeId);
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

        /// <summary>Queued step: switch to the next kind of early stop (none → actions → level).</summary>
        public void CycleQueuedLimit(int index)
        {
            if (index < 0 || index >= State.Queue.Count) return;
            State.Queue[index].CycleLimit(State);
            if (QueueChanged != null) QueueChanged();
        }

        /// <summary>Queued step: raise (dir &gt; 0) or lower its time by one step (15 min under an hour, then 1 h),
        /// never past the 24 hours. Fill (dir = 0) gives it all the free time.</summary>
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
            while (State.Queue.Count > 0)
            {
                var e = State.Queue[0];
                State.Queue.RemoveAt(0);
                e.Done = 0;
                e.Elapsed = 0;
                if (e.Reached(State)) { Say("Skipped " + e.What(Content) + ": already done"); continue; }
                string why;
                fromQueue = true;
                bool ok = e.IsCombat ? StartCombat(e.MonsterId, out why) : StartSkill(e.SkillId, e.NodeId, out why);
                fromQueue = false;
                if (!ok) { Say("Skipped " + e.What(Content) + ": " + why); continue; }
                State.QueueActive = e;
                Say("Queue: " + e.What(Content) + " (" + e.LimitText() + ")");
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
