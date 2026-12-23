using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>
    /// Hunter's bait: each beast likes one item (<see cref="NodeDef.Bait"/>). With it in the trap your catches take
    /// <see cref="GameRules.BaitCut"/> less time, for <see cref="GameRules.BaitCatches"/> catches a piece. Off until the
    /// player ticks it, beast by beast (<see cref="GameState.BaitOn"/>). Hired trappers don't use it. Rules in Game.Bait.cs.
    /// </summary>
    public static class Bait
    {
        public const string SkillId = "hunter";

        /// <summary>The beasts that take an item as bait, in level order (none for most items).</summary>
        public static List<NodeDef> Beasts(GameContent c, string itemId)
        {
            var list = new List<NodeDef>();
            var s = c.Skill(SkillId);
            if (s != null && itemId != null) foreach (var n in s.Nodes) if (n.Bait == itemId) list.Add(n);
            return list;
        }

        /// <summary>Forget the bait of beasts the content no longer has.</summary>
        public static void Normalize(GameContent c, GameState s)
        {
            var hunter = c.Skill(SkillId);
            s.BaitOn.RemoveWhere(id => hunter == null || hunter.Node(id) == null || hunter.Node(id).Bait == null);
            var gone = new List<string>();
            foreach (var kv in s.BaitLeft) if (hunter == null || hunter.Node(kv.Key) == null || hunter.Node(kv.Key).Bait == null || kv.Value <= 0) gone.Add(kv.Key);
            foreach (var id in gone) s.BaitLeft.Remove(id);
            foreach (var id in new List<string>(s.BaitLeft.Keys)) if (s.BaitLeft[id] > GameRules.BaitCatches) s.BaitLeft[id] = GameRules.BaitCatches;
        }
    }
}
