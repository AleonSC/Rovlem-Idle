using System;
using Rovlem.Util;

namespace Rovlem
{
    public enum QueueLimit
    {
        /// <summary>Until the action stops on its own (out of materials, knocked out, defeated).</summary>
        UntilStops,
        /// <summary>For N actions (kills in combat).</summary>
        Actions,
        /// <summary>For N minutes.</summary>
        Minutes,
        /// <summary>Until the skill reaches level N (skills only).</summary>
        Level,
    }

    /// <summary>One step of the action queue: what to do and when to move on.</summary>
    public sealed class QueueEntry
    {
        public string Kind = ActionSave.KindSkill;
        public string SkillId;
        public string NodeId;
        public string MonsterId;
        public QueueLimit Limit;
        public int Amount;
        /// <summary>Progress while running: actions done or seconds spent.</summary>
        public double Done;

        public bool IsCombat { get { return Kind == ActionSave.KindCombat; } }

        public static QueueEntry Skill(string skillId, string nodeId, QueueLimit limit, int amount)
        {
            return new QueueEntry { SkillId = skillId, NodeId = nodeId, Limit = limit, Amount = amount };
        }

        public static QueueEntry Combat(string monsterId, QueueLimit limit, int amount)
        {
            return new QueueEntry { Kind = ActionSave.KindCombat, MonsterId = monsterId, Limit = limit, Amount = amount };
        }

        public QueueEntry Copy()
        {
            return new QueueEntry { Kind = Kind, SkillId = SkillId, NodeId = NodeId, MonsterId = MonsterId, Limit = Limit, Amount = Amount, Done = Done };
        }

        public string What(GameContent c)
        {
            if (IsCombat) { var m = c.Monster(MonsterId); return "Fight " + (m != null ? m.Name : MonsterId); }
            var s = c.Skill(SkillId);
            var n = s != null ? s.Node(NodeId) : null;
            return (s != null ? s.Name : SkillId) + ": " + (n != null ? n.Name : NodeId);
        }

        public string LimitText()
        {
            switch (Limit)
            {
                case QueueLimit.Actions: return (IsCombat ? Amount + " kills" : Amount + " actions");
                case QueueLimit.Minutes: return Format.Duration(Amount * 60.0);
                case QueueLimit.Level: return "until level " + Amount;
                default: return "until it stops";
            }
        }

        /// <summary>0..1 towards the limit (UntilStops: 0).</summary>
        public double Progress(GameState s)
        {
            switch (Limit)
            {
                case QueueLimit.Actions: return Amount <= 0 ? 1 : Math.Min(1, Done / Amount);
                case QueueLimit.Minutes: return Amount <= 0 ? 1 : Math.Min(1, Done / (Amount * 60.0));
                case QueueLimit.Level: return Math.Min(1, XpOrZero(s) / Math.Max(1, XpTable.XpForLevel(Amount)));
                default: return 0;
            }
        }

        double XpOrZero(GameState s) { return SkillId != null ? s.Skill(SkillId).Xp : 0; }

        public bool Reached(GameState s)
        {
            switch (Limit)
            {
                case QueueLimit.Actions: return Done >= Amount;
                case QueueLimit.Minutes: return Done >= Amount * 60.0;
                case QueueLimit.Level: return !IsCombat && s.Level(SkillId) >= Amount;
                default: return false;
            }
        }
    }
}
