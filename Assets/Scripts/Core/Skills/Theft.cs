using System;

namespace Rovlem
{
    /// <summary>What kind of job a Thieving node is: its panel header (<see cref="TheftDef.Group"/>) and wording.</summary>
    public enum TheftKind
    {
        /// <summary>Lift a purse from someone (npc_*).</summary>
        Pickpocket,
        /// <summary>Pick a chest's lock (chest_*): each attempt uses up a lockpick (the node's input), caught or not.</summary>
        Chest,
        /// <summary>Break into a building (breakin_*): slower, harder hits, mostly materials and gems.</summary>
        BreakIn,
        /// <summary>A long, risky job (heist_*) for a Gang Boss: the biggest hits and the biggest payout.</summary>
        Heist,
    }

    /// <summary>
    /// Makes a node a Thieving target (a pickpocket, chest, break-in or heist: <see cref="Kind"/>). Each attempt rolls
    /// <see cref="Chance"/>: success gives the loot and XP; failure gives 25% XP and no loot, hits the player for
    /// MinHit..MaxHit (see <see cref="RollHit"/>) and stuns them. A chest's lockpick is used up either way.
    /// </summary>
    public sealed class TheftDef
    {
        public TheftKind Kind = TheftKind.Pickpocket;
        public int MinHit = 1;
        public int MaxHit;
        public double StunSeconds = 3;

        /// <summary>The skill panel header a kind's nodes are filed under (NodeDef.Group).</summary>
        public static string Group(TheftKind k)
        {
            switch (k)
            {
                case TheftKind.Chest: return "Chests";
                case TheftKind.BreakIn: return "Break-ins";
                case TheftKind.Heist: return "Heists";
                default: return "Pickpockets";
            }
        }

        /// <summary>One attempt, as a noun: "pickpocket", "chest", "break-in", "heist".</summary>
        public static string Noun(TheftKind k)
        {
            switch (k)
            {
                case TheftKind.Chest: return "chest";
                case TheftKind.BreakIn: return "break-in";
                case TheftKind.Heist: return "heist";
                default: return "pickpocket";
            }
        }

        /// <summary>The work scene's caption before the node's name: "Click to " + this + "Farmhouse Chest".</summary>
        public static string Phrase(TheftKind k)
        {
            switch (k)
            {
                case TheftKind.Chest: return "pick the lock of the ";
                case TheftKind.BreakIn: return "break into the ";
                case TheftKind.Heist: return "rob the ";
                default: return "pickpocket the ";
            }
        }

        /// <summary>The wiki's loot heading: what one success is.</summary>
        public static string LootHeading(TheftKind k)
        {
            switch (k)
            {
                case TheftKind.Chest: return "Loot (per chest opened)";
                case TheftKind.BreakIn: return "Loot (per successful break-in)";
                case TheftKind.Heist: return "Loot (per successful heist)";
                default: return "Loot (per successful pickpocket)";
            }
        }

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
