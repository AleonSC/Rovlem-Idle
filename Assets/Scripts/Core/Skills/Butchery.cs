using System;

namespace Lemrov
{
    /// <summary>
    /// Cooking's Butchery (<see cref="NodeDef.Butchers"/>): each action uses one Husbandry animal from the bank and gives
    /// raw meat (Outputs[0]), bones and, from the big animals, a hide or the Golden Fleece. The meat can come double: <see cref="StartChance"/> at the
    /// recipe's level, <see cref="PerLevel"/> more per Cooking level past it, up to <see cref="MaxChance"/>. A rare
    /// variant is the recipe's second material and gives double everything (its Yield).
    /// </summary>
    public static class Butchery
    {
        public const double StartChance = 0.10, PerLevel = 0.005, MaxChance = 0.30;

        /// <summary>Chance one butchering gives double meat at this Cooking level (0 for other nodes).</summary>
        public static double DoubleChance(NodeDef node, int level)
        {
            if (node == null || node.Butchers == null) return 0;
            return Math.Min(MaxChance, StartChance + PerLevel * Math.Max(0, level - node.LevelRequired));
        }

        /// <summary>Chance one butchering gives double meat for this profile, at its Cooking level.</summary>
        public static double DoubleChance(GameState s, NodeDef node)
        {
            if (node == null || node.Butchers == null) return 0;
            return DoubleChance(node, s.Level(node.SkillId));
        }

        /// <summary>The Cooking level at which a recipe's double-meat chance tops out.</summary>
        public static int MaxLevel(NodeDef node)
        {
            return Math.Min(XpTable.MaxLevel, node.LevelRequired + (int)Math.Ceiling((MaxChance - StartChance) / PerLevel - 1e-9));
        }
    }
}
