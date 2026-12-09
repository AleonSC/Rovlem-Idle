using System;

namespace Rovlem
{
    /// <summary>
    /// Makes a node a foraging plant: each pick may turn up junk instead of the plant (<see cref="JunkItemId"/>), or go
    /// wrong and destroy what was picked (nothing gained). Both chances start at their base at mastery 1 and shrink
    /// evenly to 0 at <see cref="GameRules.ForageCleanMastery"/>, after which every pick is clean. XP is given either way.
    /// </summary>
    public sealed class ForageDef
    {
        public string JunkItemId;
        /// <summary>Chance of junk at mastery 1.</summary>
        public double JunkChance;
        /// <summary>Chance of destroying the pick at mastery 1.</summary>
        public double FailChance;

        /// <summary>1 at mastery 1, falling evenly to 0 at GameRules.ForageCleanMastery.</summary>
        public static double Left(int mastery)
        {
            double t = (mastery - 1) / (double)(GameRules.ForageCleanMastery - 1);
            return Math.Max(0, Math.Min(1, 1 - t));
        }

        public double Junk(int mastery) { return JunkChance * Left(mastery); }
        public double Fail(int mastery) { return FailChance * Left(mastery); }
        /// <summary>Chance a pick gives the plant's normal outputs.</summary>
        public double Clean(int mastery) { return 1 - Junk(mastery) - Fail(mastery); }

        /// <summary>The junk as a drop (for "where to get it" and loot lists): its chance at mastery 1.</summary>
        public Drop JunkDrop { get { return new Drop(JunkItemId, 1, 1, JunkChance); } }
    }
}
