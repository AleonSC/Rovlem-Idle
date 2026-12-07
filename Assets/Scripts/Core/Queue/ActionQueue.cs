using System;
using Rovlem.Util;

namespace Rovlem
{
    /// <summary>
    /// An optional early stop for a queue step. Every step also has a time (<see cref="QueueEntry.Minutes"/>),
    /// and ends at whichever comes first. A step also ends if its action stops on its own (out of
    /// materials, knocked out, defeated).
    /// </summary>
    public enum QueueLimit
    {
        /// <summary>No early stop: runs its full time.</summary>
        UntilStops,
        /// <summary>Or after N actions (kills in combat).</summary>
        Actions,
        /// <summary>Or once the skill reaches level N (skills only).</summary>
        Level,
    }

    /// <summary>One step of the action queue: what to do, for how long, and an optional early stop.</summary>
    public sealed class QueueEntry
    {
        /// <summary>All steps together (what's left of the running one plus every waiting one) fit in 24 hours.</summary>
        public const int MaxTotalMinutes = 24 * 60;

        public string Kind = ActionSave.KindSkill;
        public string SkillId;
        public string NodeId;
        public string MonsterId;
        /// <summary>How long the step runs, at most.</summary>
        public int Minutes;
        /// <summary>Seconds spent on it while running.</summary>
        public double Elapsed;
        public QueueLimit Limit;
        public int Amount;
        /// <summary>Actions done while running (for the Actions limit).</summary>
        public double Done;

        public bool IsCombat { get { return Kind == ActionSave.KindCombat; } }

        /// <summary>Seconds still planned for this step.</summary>
        public double SecondsLeft { get { return Math.Max(0, Minutes * 60.0 - Elapsed); } }

        public static QueueEntry Skill(string skillId, string nodeId, int minutes, QueueLimit limit = QueueLimit.UntilStops, int amount = 0)
        {
            return new QueueEntry { SkillId = skillId, NodeId = nodeId, Minutes = minutes, Limit = limit, Amount = amount };
        }

        public static QueueEntry Combat(string monsterId, int minutes, QueueLimit limit = QueueLimit.UntilStops, int amount = 0)
        {
            return new QueueEntry { Kind = ActionSave.KindCombat, MonsterId = monsterId, Minutes = minutes, Limit = limit, Amount = amount };
        }

        /// <summary>"+ Queue" from a node card: 1 hour (processing also stops when out of materials).</summary>
        public static QueueEntry DefaultFor(NodeDef node) { return Skill(node.SkillId, node.Id, 60); }

        /// <summary>"+ Queue" from a monster card: 1 hour or 50 kills.</summary>
        public static QueueEntry DefaultFor(MonsterDef monster) { return Combat(monster.Id, 60, QueueLimit.Actions, 50); }

        /// <summary>Next kind of early stop, with a sensible starting amount. Combat has no level stop.</summary>
        public void CycleLimit(GameState s)
        {
            switch (Limit)
            {
                case QueueLimit.UntilStops: Limit = QueueLimit.Actions; Amount = IsCombat ? 50 : 100; break;
                case QueueLimit.Actions:
                    if (IsCombat) { Limit = QueueLimit.UntilStops; Amount = 0; }
                    else { Limit = QueueLimit.Level; Amount = Math.Min(XpTable.MaxLevel, s.Level(SkillId) + 5); }
                    break;
                default: Limit = QueueLimit.UntilStops; Amount = 0; break;
            }
        }

        public const int MaxAmount = 100000;

        /// <summary>Change the early-stop amount by one step (actions: 10, or 50 from 100 up; levels: 1), clamped.</summary>
        public void StepAmount(int dir)
        {
            if (Limit == QueueLimit.UntilStops || dir == 0) return;
            int step = Limit == QueueLimit.Actions ? (Amount >= 100 ? 50 : 10) : 1;
            int min = Limit == QueueLimit.Level ? 2 : step;
            int max = Limit == QueueLimit.Level ? XpTable.MaxLevel : MaxAmount;
            Amount = Math.Max(min, Math.Min(max, Amount + Math.Sign(dir) * step));
        }

        /// <summary>Time steps: 15 minutes under an hour, then whole hours.</summary>
        public static int MinuteStep(int minutes, int dir) { return dir > 0 ? (minutes < 60 ? 15 : 60) : (minutes <= 60 ? 15 : 60); }

        public QueueEntry Copy()
        {
            return new QueueEntry { Kind = Kind, SkillId = SkillId, NodeId = NodeId, MonsterId = MonsterId, Minutes = Minutes, Elapsed = Elapsed, Limit = Limit, Amount = Amount, Done = Done };
        }

        public string What(GameContent c)
        {
            if (IsCombat) { var m = c.Monster(MonsterId); return "Fight " + (m != null ? m.Name : MonsterId); }
            var s = c.Skill(SkillId);
            var n = s != null ? s.Node(NodeId) : null;
            return (s != null ? s.Name : SkillId) + ": " + (n != null ? n.Name : NodeId);
        }

        /// <summary>"1h", "1h or 50 kills", "30m or level 20".</summary>
        public string LimitText() { return Format.Minutes(Minutes) + StopText(); }

        /// <summary>The early stop: "", " or 50 kills", " or level 20".</summary>
        public string StopText()
        {
            switch (Limit)
            {
                case QueueLimit.Actions: return " or " + Amount + (IsCombat ? " kills" : " actions");
                case QueueLimit.Level: return " or level " + Amount;
                default: return "";
            }
        }

        /// <summary>0..1: time spent, or nearer the early stop if that is further along.</summary>
        public double Progress(GameState s)
        {
            double p = Minutes <= 0 ? 1 : Math.Min(1, Elapsed / (Minutes * 60.0));
            switch (Limit)
            {
                case QueueLimit.Actions: return Math.Max(p, Amount <= 0 ? 1 : Math.Min(1, Done / Amount));
                case QueueLimit.Level: return Math.Max(p, Math.Min(1, XpOrZero(s) / Math.Max(1, XpTable.XpForLevel(Amount))));
                default: return p;
            }
        }

        double XpOrZero(GameState s) { return SkillId != null ? s.Skill(SkillId).Xp : 0; }

        public bool Reached(GameState s)
        {
            if (Elapsed >= Minutes * 60.0) return true;
            switch (Limit)
            {
                case QueueLimit.Actions: return Done >= Amount;
                case QueueLimit.Level: return !IsCombat && s.Level(SkillId) >= Amount;
                default: return false;
            }
        }
    }
}
