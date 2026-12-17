using System;

namespace Lemrov
{
    /// <summary>
    /// Armour tiers: every helmet, body and legs piece with defence has a tier (<see cref="EquipStats.ArmourTier"/>,
    /// 1 to <see cref="Max"/>, one every 10 levels of wear: copper, leather and apprentice robes are tier 1 ... astralite,
    /// rifthide and astral tier 10; leather and robes have no set at tiers 4, 6 and 8 yet).
    /// The tier is set on the item, not worked out from its level, so any source (a drop, a quest reward, a new armour
    /// line) can give one. A monster needs a tier (<see cref="MonsterDef.ArmourTier"/>); each tier your armour is behind
    /// makes its swings land more often and hit harder (<see cref="GameRules.TierBehindAccuracy"/>,
    /// <see cref="GameRules.TierBehindDamage"/>). One tier behind is rough (more food); two is more than food can make up.
    /// </summary>
    public static class ArmourTiers
    {
        /// <summary>No tier: no armour worn, a piece that isn't armour, or a monster that needs none.</summary>
        public const int None = 0;
        /// <summary>The highest tier.</summary>
        public const int Max = 10;

        /// <summary>The slots that make up your armour tier.</summary>
        public static readonly EquipSlot[] Slots = { EquipSlot.Head, EquipSlot.Body, EquipSlot.Legs };

        /// <summary>True for a slot that counts towards your armour tier.</summary>
        public static bool Counts(EquipSlot slot) { return Array.IndexOf(Slots, slot) >= 0; }

        /// <summary>Your armour tier: the average of your helmet, body and legs tiers (an empty slot, or a piece with
        /// no tier, counts as <see cref="None"/>), rounded down. A missing piece pulls the set down.</summary>
        public static int Of(GameContent c, GameState s)
        {
            int sum = 0;
            foreach (var slot in Slots)
            {
                var it = c.Item(Gear.Worn(s, slot));
                if (it != null && it.Equip != null) sum += it.Equip.ArmourTier;
            }
            return sum / Slots.Length;
        }

        /// <summary>How many tiers your armour is behind what the monster needs (0 if it is enough).</summary>
        public static int Behind(MonsterDef m, int yourTier) { return m.ArmourTier <= None ? 0 : Math.Max(0, m.ArmourTier - yourTier); }

        /// <summary>The monster's accuracy, times this, at <paramref name="behind"/> tiers behind.</summary>
        public static double AccuracyMultiplier(int behind) { return 1 + GameRules.TierBehindAccuracy * behind; }

        /// <summary>The monster's max hit, times this, at <paramref name="behind"/> tiers behind.</summary>
        public static double DamageMultiplier(int behind) { return 1 + GameRules.TierBehindDamage * behind; }

        /// <summary>"Tier 2", or "None".</summary>
        public static string Name(int tier) { return tier <= None ? "None" : "Tier " + tier; }

        /// <summary>The monster card's armour tag hover: what the tier means and how yours stands, or null if it needs none.</summary>
        public static string Hint(MonsterDef m, int yourTier)
        {
            if (m.ArmourTier <= None) return null;
            int behind = Behind(m, yourTier);
            string head = "Needs armour tier " + m.ArmourTier + ": your helmet, body and legs tiers, averaged, must reach it.\n";
            if (behind == 0) return head + "Yours is tier " + yourTier + ": enough.";
            return head + "Yours is tier " + yourTier + " (" + behind + " behind): it gets +" + Math.Round(GameRules.TierBehindAccuracy * behind * 100)
                + "% accuracy and +" + Math.Round(GameRules.TierBehindDamage * behind * 100) + "% max hit."
                + (behind >= 2 ? " One hit can kill you." : " Bring plenty of food.");
        }

        /// <summary>What a monster needs and how your armour stands, for the wiki and the monster card's hover:
        /// "Tier 2 (yours: tier 2)", or "Tier 2 (yours: tier 1): you're 1 tier behind, +50% accuracy and +60% max hit
        /// for it". Null if it needs none.</summary>
        public static string Describe(MonsterDef m, int yourTier)
        {
            if (m.ArmourTier <= None) return null;
            string need = Name(m.ArmourTier) + " (yours: " + Name(yourTier).ToLowerInvariant() + ")";
            int behind = Behind(m, yourTier);
            if (behind == 0) return need;
            return need + ": you're " + behind + (behind == 1 ? " tier" : " tiers") + " behind, +"
                + Math.Round(GameRules.TierBehindAccuracy * behind * 100) + "% accuracy and +" + Math.Round(GameRules.TierBehindDamage * behind * 100) + "% max hit for it";
        }
    }
}
