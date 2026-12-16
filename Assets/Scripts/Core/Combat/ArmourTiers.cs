using System;

namespace Lemrov
{
    /// <summary>
    /// Armour tiers: every style's armour comes in the same tiers, worn at <see cref="GameRules.ArmourTierLevels"/>
    /// (0 = bronze / leather / apprentice ... 6 = astralite / rifthide / astral). A monster needs a tier
    /// (<see cref="MonsterDef.ArmourTier"/>); each tier your armour is behind it makes its swings land more often and hit
    /// harder (<see cref="GameRules.TierBehindAccuracy"/>, <see cref="GameRules.TierBehindDamage"/>). One tier behind is
    /// rough (more food); two is more than food can make up.
    /// </summary>
    public static class ArmourTiers
    {
        /// <summary>No armour (or no tier needed, on a monster).</summary>
        public const int None = -1;

        /// <summary>The slots that make up your armour tier.</summary>
        public static readonly EquipSlot[] Slots = { EquipSlot.Head, EquipSlot.Body, EquipSlot.Legs };

        /// <summary>The tier of a piece worn at this level: the highest tier whose wear level it reaches.</summary>
        public static int OfLevel(int level)
        {
            int t = None;
            var levels = GameRules.ArmourTierLevels;
            for (int i = 0; i < levels.Length; i++) if (level >= levels[i]) t = i;
            return t;
        }

        /// <summary>Your armour tier: the average of your helmet, body and legs tiers (an empty slot counts as
        /// <see cref="None"/>), rounded down. A missing piece pulls the set down.</summary>
        public static int Of(GameContent c, GameState s)
        {
            int sum = 0;
            foreach (var slot in Slots)
            {
                var it = c.Item(Gear.Worn(s, slot));
                sum += it != null && it.Equip != null ? OfLevel(it.Equip.Level) : None;
            }
            return (int)Math.Floor(sum / (double)Slots.Length);
        }

        /// <summary>How many tiers your armour is behind what the monster needs (0 if it is enough).</summary>
        public static int Behind(MonsterDef m, int yourTier) { return m.ArmourTier <= None ? 0 : Math.Max(0, m.ArmourTier - yourTier); }

        /// <summary>The monster's accuracy, times this, at <paramref name="behind"/> tiers behind.</summary>
        public static double AccuracyMultiplier(int behind) { return 1 + GameRules.TierBehindAccuracy * behind; }

        /// <summary>The monster's max hit, times this, at <paramref name="behind"/> tiers behind.</summary>
        public static double DamageMultiplier(int behind) { return 1 + GameRules.TierBehindDamage * behind; }

        /// <summary>A tier's armour across the styles ("Iron / Studded / Initiate"), or "None".</summary>
        public static string Name(int tier)
        {
            var n = GameRules.ArmourTierNames;
            return tier < 0 || tier >= n.Length ? "None" : n[tier];
        }

        /// <summary>What a monster needs and how your armour stands, for the wiki and the monster card's hover:
        /// "Iron / Studded / Initiate (worn at 10): yours is enough", or "...: you're 2 tiers behind
        /// (+100% accuracy, +120% max hit)". Null if it needs none.</summary>
        public static string Describe(MonsterDef m, int yourTier)
        {
            if (m.ArmourTier <= None) return null;
            string need = Name(m.ArmourTier) + " (worn at " + GameRules.ArmourTierLevels[m.ArmourTier] + ")";
            int behind = Behind(m, yourTier);
            if (behind == 0) return need + ": yours is enough";
            return need + ": you're " + behind + (behind == 1 ? " tier" : " tiers") + " behind (+"
                + Math.Round(GameRules.TierBehindAccuracy * behind * 100) + "% accuracy, +" + Math.Round(GameRules.TierBehindDamage * behind * 100) + "% max hit)";
        }
    }
}
