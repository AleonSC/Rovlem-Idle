using System;

namespace Lemrov
{
    /// <summary>Skill careers (Ranks.cs): the Shop sells a skill's next rank once you reach its level.</summary>
    public sealed partial class Game
    {
        /// <summary>A rank was bought: (skill id, the new rank).</summary>
        public event Action<string, RankDef> RankGained;

        public int Rank(string skillId) { return Ranks.Of(State, skillId); }

        /// <summary>Null if a node's level and rank are reached, else why not.</summary>
        public string NodeLockReason(NodeDef node) { return Ranks.NodeLock(Content, State, node); }

        /// <summary>True if the node's level or rank isn't reached (<see cref="NodeLockReason"/> isn't null), without building a reason.</summary>
        public bool NodeLocked(NodeDef node) { return !Ranks.NodeOpen(Content, State, node); }

        /// <summary>Null if the skill's next rank can be bought now, else why not.</summary>
        public string CanBuyRank(string skillId)
        {
            var skill = Content.Skill(skillId);
            if (skill == null || !skill.HasRanks) return "No ranks in this skill";
            var next = Ranks.Next(Content, State, skillId);
            if (next == null) return "Already " + Ranks.Current(Content, State, skillId).Name;
            if (State.Level(skillId) < next.Level) return "Requires " + skill.Name + " level " + next.Level;
            long price = Ranks.Price(State, next);
            if (price > 0 && !State.Bank.Has(ItemIds.Coins, price)) return "Need " + Util.Format.Compact(price - State.Coins) + " more coins";
            return null;
        }

        /// <summary>Buy the skill's next rank: you hold it at once.</summary>
        public bool BuyRank(string skillId, out string reason)
        {
            reason = CanBuyRank(skillId);
            if (reason != null) return false;
            var next = Ranks.Next(Content, State, skillId);
            long price = Ranks.Price(State, next);
            if (price > 0)
            {
                State.Bank.TryRemove(ItemIds.Coins, price);
                State.Stats.Add(Stat.CoinsSpent, price);
            }
            if (next.ThingId != null) State.RankThings.Remove(next.ThingId);
            State.Ranks[skillId] = next.Index;
            InvalidateStats();
            if (RankGained != null) RankGained(skillId, next);
            return true;
        }
    }
}
