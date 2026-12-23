using System;

namespace Lemrov
{
    /// <summary>What a cape, boots or gloves do in a fight instead of adding stats (<see cref="EquipStats.Effect"/>; one a piece,
    /// for any style), and what a full set of armour does on top of its stats (<see cref="ArmourSet"/>).</summary>
    public enum GearEffect
    {
        None,
        /// <summary>The next monster comes Value seconds sooner.</summary>
        Haste,
        /// <summary>Value more chance of double loot.</summary>
        Loot,
        /// <summary>Your first hit on each monster does Value more damage.</summary>
        Ambush,
        /// <summary>You take Value less damage.</summary>
        Shelter,
        /// <summary>Value more critical chance.</summary>
        Crit,
        /// <summary>Monsters attack Value slower (not in a stance that waits for them to: Cautious).</summary>
        Chill,
        /// <summary>Your hits bleed for Value of their damage more, over <see cref="GameRules.BarbSeconds"/>, as barbed arrows do.</summary>
        Bleed,
        /// <summary>You heal Value of the damage your hits deal.</summary>
        Leech,
        /// <summary>Value more chance a cast uses no glyphs, on top of a horn staff's (<see cref="EquipStats.FreeAmmo"/>). Sorcery only.</summary>
        Thrift,
    }

    /// <summary>Gear effects: what they add up to on you, and their words. Hunter's capes, boots and gloves have them
    /// (ContentDb.HunterGear), and so do its armour sets.</summary>
    public static class GearEffects
    {
        /// <summary>What everything you wear adds up to for one effect, a full set of armour's bonus included.</summary>
        public static double Of(GameContent c, GameState s, GearEffect effect)
        {
            double sum = 0;
            foreach (var kv in s.Equipment)
            {
                var it = c.Item(kv.Value);
                if (it == null || it.Equip == null || it.Equip.Effect != effect) continue;
                if (it.Equip.Covers != null && kv.Key != it.Equip.Slot) continue; // a multi-slot piece counts once
                sum += it.Equip.EffectValue;
            }
            var set = ArmourSet.Full(c, s);
            if (set != null && set.Effect == effect && set.Style(c) == CombatStyle.Of(c, s)) sum += set.EffectValue;
            return sum;
        }

        /// <summary>The most one piece (or set) may give (GameContent.Validate).</summary>
        public static double Cap(GearEffect effect)
        {
            switch (effect)
            {
                case GearEffect.Haste: return 1;
                case GearEffect.Ambush: return 0.5;
                case GearEffect.Thrift: return 0.2;
                default: return 0.1;
            }
        }

        public static string Describe(GearEffect effect, double value)
        {
            string p = Util.Format.Percent(value);
            switch (effect)
            {
                case GearEffect.Haste: return "The next monster comes " + Util.Format.Seconds(value) + " sooner";
                case GearEffect.Loot: return p + " chance of double loot";
                case GearEffect.Ambush: return "Your first hit on each monster does " + p + " more damage";
                case GearEffect.Shelter: return "You take " + p + " less damage";
                case GearEffect.Crit: return "+" + p + " critical chance";
                case GearEffect.Chill: return "Monsters attack " + p + " slower (not while you fight Cautious)";
                case GearEffect.Bleed: return "Hits bleed for " + p + " more damage";
                case GearEffect.Leech: return "Heals " + p + " of the damage you deal";
                case GearEffect.Thrift: return p + " of casts use no glyphs";
                default: return "";
            }
        }
    }
}
