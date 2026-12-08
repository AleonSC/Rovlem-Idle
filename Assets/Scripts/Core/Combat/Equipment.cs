using System;
using System.Collections.Generic;

namespace Rovlem
{
    /// <summary>Where a piece of gear is worn. One item per slot.</summary>
    public enum EquipSlot { Weapon, Shield, Head, Body, Legs, Amulet, Ring }

    /// <summary>
    /// Combat bonuses of a wearable item (<see cref="ItemDef.Equip"/>). Accuracy and Defence scale the hit and
    /// evasion ratings (+64 doubles them); Strength adds straight to your max hit (HP is on the x10 scale).
    /// </summary>
    public sealed class EquipStats
    {
        public EquipSlot Slot;
        public int Accuracy;
        public int Strength;
        public int Defence;
        /// <summary>Magic style only (staffs): added to the spell's accuracy.</summary>
        public int MagicAccuracy;
        /// <summary>Magic style only (staffs): +% spell max hit.</summary>
        public int MagicDamage;
        /// <summary>Skill whose level is needed to wear it: Attack for weapons (Magic for staffs), Defence for armour.</summary>
        public string SkillId;
        public int Level = 1;
    }

    /// <summary>The bonuses of everything worn, added up.</summary>
    public struct GearTotals
    {
        public int Accuracy, Strength, Defence, MagicAccuracy, MagicDamage;
    }

    /// <summary>Gear rules: what is worn, what can be worn, and the totals combat uses.</summary>
    public static class Gear
    {
        public static readonly EquipSlot[] Slots = (EquipSlot[])Enum.GetValues(typeof(EquipSlot));

        /// <summary>Item id worn in a slot, or null.</summary>
        public static string Worn(GameState s, EquipSlot slot)
        {
            string id;
            return s.Equipment.TryGetValue(slot, out id) ? id : null;
        }

        public static GearTotals Totals(GameContent c, GameState s)
        {
            var t = new GearTotals();
            foreach (var kv in s.Equipment)
            {
                var it = c.Item(kv.Value);
                if (it == null || it.Equip == null) continue;
                t.Accuracy += it.Equip.Accuracy;
                t.Strength += it.Equip.Strength;
                t.Defence += it.Equip.Defence;
                t.MagicAccuracy += it.Equip.MagicAccuracy;
                t.MagicDamage += it.Equip.MagicDamage;
            }
            return t;
        }

        /// <summary>Null if the item can be worn at your levels, else why not. Doesn't look at the bank.</summary>
        public static string CanWear(GameContent c, GameState s, string itemId)
        {
            var it = c.Item(itemId);
            if (it == null || it.Equip == null) return "Can't be worn";
            var e = it.Equip;
            if (e.SkillId != null && s.Level(e.SkillId) < e.Level)
            {
                var sk = c.Skill(e.SkillId);
                return "Requires " + (sk != null ? sk.Name : e.SkillId) + " level " + e.Level;
            }
            return null;
        }

        /// <summary>How good a piece is, to pick the best one per slot (max hit counts double: it's worth more per point).
        /// Only the bonuses your style uses count: melee ones, or magic ones in the Magic style. Defence always counts.</summary>
        public static int Score(EquipStats e, bool magic)
        {
            if (e == null) return 0;
            return (magic ? e.MagicAccuracy + e.MagicDamage * 2 : e.Accuracy + e.Strength * 2) + e.Defence;
        }

        /// <summary>Every bonus, whatever the style (content checks, tier comparisons).</summary>
        public static int Score(EquipStats e) { return Score(e, false) + Score(e, true) - (e == null ? 0 : e.Defence); }

        /// <summary>Short stat line: "+22 accuracy · +11 max hit · +14 defence".</summary>
        public static string Describe(EquipStats e)
        {
            var parts = new List<string>();
            if (e.Accuracy != 0) parts.Add("+" + e.Accuracy + " accuracy");
            if (e.Strength != 0) parts.Add("+" + e.Strength + " max hit");
            if (e.Defence != 0) parts.Add("+" + e.Defence + " defence");
            if (e.MagicAccuracy != 0) parts.Add("+" + e.MagicAccuracy + " magic accuracy");
            if (e.MagicDamage != 0) parts.Add("+" + e.MagicDamage + "% spell damage");
            return string.Join("  ·  ", parts.ToArray());
        }

        public static string SlotName(EquipSlot slot) { return slot.ToString(); }
    }
}
