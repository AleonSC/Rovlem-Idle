using System;

namespace Rovlem
{
    /// <summary>
    /// Makes a node a pickpocket target (Thieving). Each attempt rolls <see cref="Chance"/>: success gives
    /// the loot and XP; failure gives 25% XP and no loot, hits the player for MinHit..MaxHit (see <see cref="RollHit"/>) and stuns them.
    /// </summary>
    public sealed class TheftDef
    {
        public int MinHit = 1;
        public int MaxHit;
        public double StunSeconds = 3;

        /// <summary>50% at the NPC's level, +1% per level above it, +0.5% per mastery level, up to 100% (then it never fails).</summary>
        public static double Chance(NodeDef node, int level, int mastery)
        {
            double c = GameRules.TheftBaseChance + GameRules.TheftChancePerLevel * Math.Max(0, level - node.LevelRequired)
                       + GameRules.TheftChancePerMastery * mastery;
            return Math.Min(GameRules.TheftMaxChance, c);
        }

        /// <summary>
        /// Skew of the hit roll: the roll u in [0,1) is raised to this power. Below 1 at low mastery (hits lean
        /// high), 1 at mid mastery (even), above 1 at high mastery (hits lean low).
        /// </summary>
        public static double HitSkew(int mastery)
        {
            double t = Math.Max(0, Math.Min(1, (mastery - 1) / (double)(XpTable.MaxLevel - 1)));
            return Math.Pow(GameRules.TheftHitSkew, 2 * t - 1);
        }

        /// <summary>Stature lost when caught: MinHit..MaxHit, leaning high on a new NPC and low once mastered.</summary>
        public int RollHit(double u, int mastery)
        {
            int lo = Math.Max(1, MinHit), hi = Math.Max(lo, MaxHit);
            int hit = lo + (int)Math.Floor(Math.Pow(u, HitSkew(mastery)) * (hi - lo + 1));
            return Math.Min(hi, hit);
        }

        /// <summary>Average Stature lost when caught (exact over the integer range).</summary>
        public double AverageHit(int mastery)
        {
            int lo = Math.Max(1, MinHit), hi = Math.Max(lo, MaxHit);
            double e = HitSkew(mastery), n = hi - lo + 1, sum = 0;
            for (int k = 0; k < n; k++) sum += (lo + k) * (Math.Pow((k + 1) / n, 1 / e) - Math.Pow(k / n, 1 / e));
            return sum;
        }
    }
}
