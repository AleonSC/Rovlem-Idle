using System.Collections.Generic;

namespace Rovlem
{
    /// <summary>
    /// One step of a skill's career (SkillDef.Ranks), paced like a real trade: you start working for someone else
    /// (apprentice), claim your own workplace (journeyman), then a bigger one that lets you hire a crew (master).
    /// Sailing: Deckhand (crew on other people's ships, paid a wage), Skipper (your own skiff), Captain (a ship).
    /// </summary>
    public sealed class RankDef
    {
        /// <summary>Position in SkillDef.Ranks (set by SkillDef.AddRank). 0 is where everyone starts.</summary>
        public int Index { get; internal set; }
        public string Name { get; set; }
        /// <summary>Skill level needed to claim it (1 for the first rank).</summary>
        public int Level { get; set; }
        /// <summary>Item used up to claim it (a skiff, a ship), made by another skill. Null for the first rank.</summary>
        public string WorkplaceId { get; set; }
        /// <summary>What changes at this rank, in a sentence: the skill page and wiki show it.</summary>
        public string About { get; set; }

        public RankDef() { Level = 1; }
    }

    /// <summary>Rank rules that only need content and state (the UI, wiki and Game share them).</summary>
    public static class Ranks
    {
        /// <summary>The rank a skill is at: 0 when it has none or nothing was claimed.</summary>
        public static int Of(GameState s, string skillId)
        {
            int r;
            return skillId != null && s.Ranks.TryGetValue(skillId, out r) && r > 0 ? r : 0;
        }

        public static RankDef Current(GameContent c, GameState s, string skillId)
        {
            var sk = c.Skill(skillId);
            if (sk == null || !sk.HasRanks) return null;
            return sk.Ranks[System.Math.Min(Of(s, skillId), sk.Ranks.Count - 1)];
        }

        /// <summary>The next rank to claim, or null at the top (or for a skill without ranks).</summary>
        public static RankDef Next(GameContent c, GameState s, string skillId)
        {
            var sk = c.Skill(skillId);
            if (sk == null || !sk.HasRanks) return null;
            int r = Of(s, skillId) + 1;
            return r < sk.Ranks.Count ? sk.Ranks[r] : null;
        }

        /// <summary>The rank that hires workers and a foreman (the last), or null for skills without ranks.</summary>
        public static RankDef Master(SkillDef skill)
        {
            return skill == null || !skill.HasRanks ? null : skill.Ranks[skill.Ranks.Count - 1];
        }

        /// <summary>Rank a node needs, or null when it needs none (rank 0, or a skill without ranks).</summary>
        public static RankDef Needed(GameContent c, NodeDef node)
        {
            var sk = c.Skill(node.SkillId);
            if (sk == null || !sk.HasRanks || node.Rank <= 0) return null;
            return sk.Ranks[System.Math.Min(node.Rank, sk.Ranks.Count - 1)];
        }

        /// <summary>Null if the node's level and rank are reached, else why not.</summary>
        public static string NodeLock(GameContent c, GameState s, NodeDef node)
        {
            var sk = c.Skill(node.SkillId);
            if (sk == null) return "Unknown skill";
            if (s.Level(sk.Id) < node.LevelRequired) return "Requires " + sk.Name + " level " + node.LevelRequired;
            var need = Needed(c, node);
            if (need != null && Of(s, sk.Id) < need.Index) return "Requires " + need.Name + " rank";
            return null;
        }

        /// <summary>Workers and foremen of a ranked skill wait for its last rank. Null when not locked by rank.</summary>
        public static string HireLock(GameContent c, GameState s, UpgradeDef u)
        {
            if (u.Kind != UpgradeKind.Worker && u.Kind != UpgradeKind.Foreman) return null;
            var master = Master(c.Skill(u.SkillId));
            return master == null || Of(s, u.SkillId) >= master.Index ? null : "Requires " + master.Name + " rank: only a " + master.Name.ToLowerInvariant() + " hires a crew";
        }

        /// <summary>Nodes that open at a rank (for the skill page and wiki).</summary>
        public static List<NodeDef> NodesAt(SkillDef skill, int rank)
        {
            var list = new List<NodeDef>();
            foreach (var n in skill.Nodes) if (n.Rank == rank) list.Add(n);
            return list;
        }
    }
}
