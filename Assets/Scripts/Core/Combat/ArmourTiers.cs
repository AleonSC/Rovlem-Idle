using System;

namespace Lemrov
{
    /// <summary>
    /// Armour tiers: every helmet, body, legs, gloves and boots piece with defence has a tier (<see cref="EquipStats.ArmourTier"/>,
    /// 1 to <see cref="Max"/>, one every 10 levels of wear: copper, leather and linen robes are tier 1 ... astralite,
    /// rifthide and astral tier 10; plate, leather and robes have a set at every tier).
    /// The tier is set on the item, not worked out from its level, so any source (a drop, a quest reward, a new armour
    /// line) can give one. A monster suggests a tier (<see cref="MonsterDef.ArmourTier"/>): a label only. What decides a
    /// fight is your gear's defence (<see cref="CombatFormulas.DamageReduction"/>) against how fast food can heal
    /// (<see cref="GameRules.EatSeconds"/>); the suggested tier's set is what keeps it comfortable.
    /// </summary>
    public static class ArmourTiers
    {
        /// <summary>No tier: no armour worn, a piece that isn't armour, or a monster that needs none.</summary>
        public const int None = 0;
        /// <summary>The highest tier.</summary>
        public const int Max = 10;

        /// <summary>The slots that make up your armour tier. Gloves and boots have a tier too but don't count: that is where gear with an
        /// effect goes, and swapping one in shouldn't drop yours.</summary>
        public static readonly EquipSlot[] Slots = { EquipSlot.Head, EquipSlot.Body, EquipSlot.Legs };

        /// <summary>True for a slot that counts towards your armour tier.</summary>
        public static bool Counts(EquipSlot slot) { return Array.IndexOf(Slots, slot) >= 0; }

        /// <summary>True for a slot whose armour has a tier: the ones that count, gloves and boots.</summary>
        public static bool HasTier(EquipSlot slot) { return Counts(slot) || slot == EquipSlot.Gloves || slot == EquipSlot.Boots; }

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

        /// <summary>How many tiers your armour is behind what the monster suggests (0 if it is enough).</summary>
        public static int Behind(MonsterDef m, int yourTier) { return m.ArmourTier <= None ? 0 : Math.Max(0, m.ArmourTier - yourTier); }

        /// <summary>"Tier 2", or "None".</summary>
        public static string Name(int tier) { return tier <= None ? "None" : "Tier " + tier; }

        /// <summary>The monster card's armour tag hover: the tier it suggests and how yours stands, or null if it suggests none.</summary>
        public static string Hint(MonsterDef m, int yourTier)
        {
            if (m.ArmourTier <= None) return null;
            int behind = Behind(m, yourTier);
            string head = "Suggested armour: tier " + m.ArmourTier + " (your helmet, body and legs tiers, averaged).\n";
            if (behind == 0) return head + "Yours is tier " + yourTier + ": enough.";
            return head + "Yours is tier " + yourTier + " (" + behind + " behind): your armour blocks less of its hits."
                + (behind >= 2 ? " It may hurt you faster than you can eat." : " Bring plenty of food.");
        }

        /// <summary>What a monster suggests and how your armour stands, for the wiki: "Tier 2 (yours: tier 2)", or
        /// "Tier 2 (yours: tier 1): 1 tier behind". Null if it suggests none.</summary>
        public static string Describe(MonsterDef m, int yourTier)
        {
            if (m.ArmourTier <= None) return null;
            string need = Name(m.ArmourTier) + " (yours: " + Name(yourTier).ToLowerInvariant() + ")";
            int behind = Behind(m, yourTier);
            if (behind == 0) return need;
            return need + ": " + behind + (behind == 1 ? " tier" : " tiers") + " behind";
        }
    }
}
