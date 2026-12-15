using System;
using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>
    /// Makes a node a foraging plant: each pick may turn up junk (<see cref="JunkItemId"/>) instead of the plant. A pick
    /// always gives something. The junk chance starts at <see cref="JunkChance"/> at proficiency 1 and shrinks evenly to 0 at
    /// <see cref="GameRules.ForageCleanProficiency"/>, after which every pick gives the plant. XP is given either way.
    /// </summary>
    public sealed class ForageDef
    {
        public string JunkItemId;
        /// <summary>Chance of junk at proficiency 1.</summary>
        public double JunkChance;

        /// <summary>1 at proficiency 1, falling evenly to 0 at GameRules.ForageCleanProficiency.</summary>
        public static double Left(int proficiency)
        {
            double t = (proficiency - 1) / (double)(GameRules.ForageCleanProficiency - 1);
            return Math.Max(0, Math.Min(1, 1 - t));
        }

        /// <summary>Chance a pick is junk at this proficiency.</summary>
        public double Junk(int proficiency) { return JunkChance * Left(proficiency); }
        /// <summary>Chance a pick gives the plant's outputs (the foraging success chance).</summary>
        public double Clean(int proficiency) { return 1 - Junk(proficiency); }

        /// <summary>
        /// What one pick of the node gives at this proficiency, as drops with their real chances: each output's chance
        /// times the success chance, then the junk (still listed at 0% once mastered). Normal nodes: their outputs.
        /// </summary>
        public static List<Drop> Loot(NodeDef node, int proficiency)
        {
            var f = node.Forage;
            if (f == null) return Drop.Listed(node.Outputs);
            double clean = f.Clean(proficiency);
            var list = new List<Drop>();
            foreach (var d in node.Outputs) list.Add(new Drop(d.ItemId, d.Min, d.Max, d.Chance * clean));
            list.Add(new Drop(f.JunkItemId, 1, 1, 1 - clean));
            return list;
        }
    }
}
