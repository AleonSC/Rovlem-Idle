using System;
using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>
    /// Cooking: a food recipe (<see cref="NodeDef.Burns"/>) may burn, giving <see cref="ItemId"/> instead of the dish and
    /// <see cref="GameRules.BurnXpShare"/> of the XP (full proficiency XP). The chance is
    /// <see cref="GameRules.BurnStartChance"/> at the recipe's level with proficiency 1, and falls evenly with Cooking levels
    /// past it (gone after <see cref="GameRules.BurnCleanLevels"/>) and with the recipe's proficiency (gone at
    /// <see cref="GameRules.BurnCleanProficiency"/>); the two add up. Teas don't burn.
    /// </summary>
    public static class Burning
    {
        /// <summary>The one item every burn gives, whatever the recipe was.</summary>
        public const string ItemId = "burnt_food";

        /// <summary>The Smoke Ring: skilling jewellery (<see cref="JewelKind.Burn"/>) for Cooking's gear set, burns
        /// <see cref="GameRules.SmokeRingCut"/> less often. Found growing in a <see cref="PatchId"/>.</summary>
        public const string RingId = "smoke_ring";

        /// <summary>The Charcoal Patch: a vegetable plot planted with burnt food, giving burnt food back and, rarely
        /// (<see cref="GameRules.SmokeRingChance"/>), the Smoke Ring. Compost doesn't help it.</summary>
        public const string PatchId = "charcoal_patch";

        /// <summary>Share of the burn chance left: 1 at the recipe's level and proficiency 1, 0 once mastered.</summary>
        public static double Left(NodeDef node, int level, int proficiency)
        {
            double progress = Math.Max(0, level - node.LevelRequired) / (double)GameRules.BurnCleanLevels
                + Math.Max(0, proficiency - 1) / (double)(GameRules.BurnCleanProficiency - 1);
            return Math.Max(0, Math.Min(1, 1 - progress));
        }

        /// <summary>Chance one cook of <paramref name="node"/> burns.</summary>
        public static double Chance(NodeDef node, int level, int proficiency)
        {
            if (node == null || !node.Burns) return 0;
            return GameRules.BurnStartChance * Left(node, level, proficiency);
        }

        /// <summary>Chance one cook of <paramref name="node"/> burns for this profile, at its Cooking level and the
        /// recipe's proficiency, before the Smoke Ring (<see cref="Chance(GameContent, GameState, NodeDef)"/>).</summary>
        public static double Chance(GameState s, NodeDef node)
        {
            if (node == null || !node.Burns) return 0;
            var st = s.Skill(node.SkillId);
            return Chance(node, st.Level, st.ProficiencyLevel(node.Id));
        }

        /// <summary>The burn chance after worn jewellery (the Smoke Ring in the skill's gear set).</summary>
        public static double Chance(GameContent c, GameState s, NodeDef node)
        {
            return Chance(s, node) * Kept(c, s, node);
        }

        /// <summary>Share of the burn chance worn jewellery leaves for this node's skill: 1, or 0.75 with the Smoke Ring.</summary>
        public static double Kept(GameContent c, GameState s, NodeDef node)
        {
            return node == null ? 1 : 1 - Jewellery.Bonus(c, s, node.SkillId, JewelKind.Burn);
        }

        /// <summary>The Cooking level at which <paramref name="node"/> stops burning at this proficiency (99 at most).</summary>
        public static int CleanLevel(NodeDef node, int proficiency)
        {
            for (int lv = node.LevelRequired; lv < XpTable.MaxLevel; lv++)
                if (Left(node, lv, proficiency) <= 0) return lv;
            return XpTable.MaxLevel;
        }

        /// <summary>What one cook gives at this chance: each output scaled by the chance it doesn't burn, then the burnt
        /// food. Nodes that don't burn: their outputs.</summary>
        public static List<Drop> Loot(NodeDef node, IList<Drop> outputs, double chance)
        {
            if (node == null || !node.Burns) return Drop.Listed(outputs);
            var list = new List<Drop>();
            foreach (var d in outputs) list.Add(new Drop(d.ItemId, d.Min, d.Max, d.Chance * (1 - chance)));
            list.Add(new Drop(ItemId, 1, 1, chance));
            return list;
        }

        /// <summary>
        /// True once no recipe can burn for this profile any more (every food recipe open and past its burn chance).
        /// Such a save, made before burning existed, is given one burnt food on load so the completion log can be finished.
        /// </summary>
        public static bool AllMastered(GameContent c, GameState s)
        {
            bool any = false;
            foreach (var sk in c.SkillList)
                foreach (var n in sk.Nodes)
                {
                    if (!n.Burns) continue;
                    any = true;
                    if (s.Skill(sk.Id).Level < n.LevelRequired || Chance(s, n) > 0) return false;
                }
            return any;
        }
    }
}
