using System;
using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>
    /// One step of a skill's career (SkillDef.Ranks), three in every gathering and processing skill:
    /// Apprentice (learn: the early nodes), Practitioner (do: your own workplace, made by another skill, opens the
    /// rest) and Master (direct: hire workers and a foreman). A skill can name them its own way (Thieving: Cutpurse,
    /// Thief, Gang Boss). Claimed on the skill page (Game.ClaimRank).
    /// </summary>
    public sealed class RankDef
    {
        /// <summary>Position in SkillDef.Ranks (set by SkillDef.AddRank). 0 is where everyone starts.</summary>
        public int Index { get; internal set; }
        public string Name { get; set; }
        /// <summary>Skill level needed to claim it (1 for the first rank).</summary>
        public int Level { get; set; }
        /// <summary>Item used up to claim it (a logging camp, a skiff), made by another skill. Null for none.</summary>
        public string WorkplaceId { get; set; }
        /// <summary>Coins paid to claim it (a master's guild fee). 0 for none.</summary>
        public long Fee { get; set; }
        /// <summary>What changes at this rank, in a sentence: the skill page and wiki show it.</summary>
        public string About { get; set; }

        public RankDef() { Level = 1; }
    }

    /// <summary>Rank rules that only need content and state (the UI, wiki and Game share them).</summary>
    public static class Ranks
    {
        /// <summary>A career's three ranks, in order, unless the skill names its own (ContentDb.Career).</summary>
        public static readonly string[] Names = { "Apprentice", "Practitioner", "Master" };
        public const int Apprentice = 0, Practitioner = 1, Master = 2;
        /// <summary>Levels the later ranks are claimed at (ContentDb.Career).</summary>
        public const int PractitionerLevel = 40, MasterLevel = 60;
        /// <summary>The practitioner level before careers moved to 40/60: what pre-career saves had open.</summary>
        public const int LegacyPractitionerLevel = 20;
        /// <summary>A master's guild fee in coins, where the master rank takes no workplace.</summary>
        public const long MasterFee = 25000;

        /// <summary>
        /// Saves from before careers (v8 and older): every skill gets the rank its level and hires already show, so
        /// nobody loses nodes or workers. Level 20+ (LegacyPractitionerLevel) = Practitioner; a worker or foreman bought = Master.
        /// </summary>
        public static void SeedOldSave(GameContent c, GameState s)
        {
            foreach (var sk in c.SkillList)
            {
                if (!sk.HasRanks) continue;
                int r = Of(s, sk.Id);
                if (s.Level(sk.Id) >= LegacyPractitionerLevel) r = Math.Max(r, Practitioner);
                foreach (var u in c.UpgradesForSkill(sk.Id))
                    if ((u.Kind == UpgradeKind.Worker || u.Kind == UpgradeKind.Foreman) && s.UpgradeLevel(u.Id) > 0) r = Math.Max(r, sk.Ranks.Count - 1);
                if (r > 0) s.Ranks[sk.Id] = r;
            }
        }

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
            return sk.Ranks[Math.Min(Of(s, skillId), sk.Ranks.Count - 1)];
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
        public static RankDef Top(SkillDef skill)
        {
            return skill == null || !skill.HasRanks ? null : skill.Ranks[skill.Ranks.Count - 1];
        }

        /// <summary>Rank a node needs, or null when it needs none (rank 0, or a skill without ranks).</summary>
        public static RankDef Needed(GameContent c, NodeDef node)
        {
            var sk = c.Skill(node.SkillId);
            if (sk == null || !sk.HasRanks || node.Rank <= 0) return null;
            return sk.Ranks[Math.Min(node.Rank, sk.Ranks.Count - 1)];
        }

        /// <summary>Null if the node's level and rank are reached, else why not.</summary>
        public static string NodeLock(GameContent c, GameState s, NodeDef node)
        {
            var sk = c.Skill(node.SkillId);
            if (sk == null) return "Unknown skill";
            if (!Quests.NodeOpen(s, node))
            {
                var q = c.Quest(node.RequiresQuest);
                return "Finish the quest " + (q != null ? q.Name : node.RequiresQuest) + " first";
            }
            if (s.Level(sk.Id) < node.LevelRequired) return "Requires " + sk.Name + " level " + node.LevelRequired;
            var need = Needed(c, node);
            if (need != null && Of(s, sk.Id) < need.Index) return "Requires " + need.Name + " rank";
            return Cartography.Lock(c, s, node);
        }

        /// <summary>Workers and foremen of a ranked skill wait for its last rank. Null when not locked by rank.</summary>
        public static string HireLock(GameContent c, GameState s, UpgradeDef u)
        {
            if (u.Kind != UpgradeKind.Worker && u.Kind != UpgradeKind.Foreman) return null;
            var master = Top(c.Skill(u.SkillId));
            return master == null || Of(s, u.SkillId) >= master.Index ? null : "Requires " + master.Name + " rank: only a master hires workers";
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
