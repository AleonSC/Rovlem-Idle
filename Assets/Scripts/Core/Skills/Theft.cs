using System;

namespace Rovlem
{
    /// <summary>
    /// Makes a node a pickpocket target (Thieving). Each attempt rolls <see cref="Chance"/>: success gives
    /// the loot and XP; failure gives nothing, hits the player for 1..MaxHit and stuns them.
    /// </summary>
    public sealed class TheftDef
    {
        public int MaxHit;
        public double StunSeconds = 3;

        /// <summary>55% at the NPC's level, +1.5% per level above it, +0.3% per mastery level, max 95%.</summary>
        public static double Chance(NodeDef node, int level, int mastery)
        {
            double c = GameRules.TheftBaseChance + GameRules.TheftChancePerLevel * Math.Max(0, level - node.LevelRequired)
                       + GameRules.TheftChancePerMastery * mastery;
            return Math.Min(GameRules.TheftMaxChance, c);
        }
    }
}
