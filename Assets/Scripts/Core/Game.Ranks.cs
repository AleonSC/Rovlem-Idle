using System;

namespace Lemrov
{
    /// <summary>Skill careers (Ranks.cs): claim the next rank with its workplace once you reach its level.</summary>
    public sealed partial class Game
    {
        /// <summary>A rank was claimed: (skill id, the new rank).</summary>
        public event Action<string, RankDef> RankClaimed;

        public int Rank(string skillId) { return Ranks.Of(State, skillId); }

        /// <summary>Null if a node's level and rank are reached, else why not.</summary>
        public string NodeLockReason(NodeDef node) { return Ranks.NodeLock(Content, State, node); }

        /// <summary>True if the node's level or rank isn't reached (<see cref="NodeLockReason"/> isn't null), without building a reason.</summary>
        public bool NodeLocked(NodeDef node) { return !Ranks.NodeOpen(Content, State, node); }

        /// <summary>Null if the skill's next rank can be claimed now, else why not.</summary>
        public string CanClaimRank(string skillId)
        {
            var skill = Content.Skill(skillId);
            if (skill == null || !skill.HasRanks) return "No ranks in this skill";
            var next = Ranks.Next(Content, State, skillId);
            if (next == null) return "Already " + Ranks.Current(Content, State, skillId).Name;
            if (State.Level(skillId) < next.Level) return "Requires " + skill.Name + " level " + next.Level;
            if (next.WorkplaceId != null && !State.Bank.Has(next.WorkplaceId, 1)) return "Needs a " + Content.ItemName(next.WorkplaceId);
            if (next.Fee > 0 && !State.Bank.Has(ItemIds.Coins, next.Fee)) return "Need " + Util.Format.Compact(next.Fee - State.Coins) + " more coins";
            return null;
        }

        /// <summary>Use up the workplace and step up to the next rank.</summary>
        public bool ClaimRank(string skillId, out string reason)
        {
            reason = CanClaimRank(skillId);
            if (reason != null) return false;
            var next = Ranks.Next(Content, State, skillId);
            if (next.WorkplaceId != null) State.Bank.TryRemove(next.WorkplaceId, 1);
            if (next.Fee > 0)
            {
                State.Bank.TryRemove(ItemIds.Coins, next.Fee);
                State.Stats.Add(Stat.CoinsSpent, next.Fee);
            }
            State.Ranks[skillId] = next.Index;
            InvalidateStats();
            if (RankClaimed != null) RankClaimed(skillId, next);
            return true;
        }
    }
}
