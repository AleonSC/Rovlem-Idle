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
        /// <summary>Weapons: the combat style it fights with (Melee, Ranged or Magic), whose level it needs.
        /// Armour and jewellery: null, they need <see cref="Level"/> in any one style (<see cref="CombatStyle.Level"/>).</summary>
        public string SkillId;
        public int Level = 1;
    }

    /// <summary>The bonuses of everything worn, added up.</summary>
    public struct GearTotals
    {
        public int Accuracy, Strength, Defence;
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
            }
            return t;
        }

        /// <summary>Null if the item can be worn at your levels, else why not. Doesn't look at the bank.</summary>
        public static string CanWear(GameContent c, GameState s, string itemId)
        {
            var it = c.Item(itemId);
            if (it == null || it.Equip == null) return "Can't be worn";
            var e = it.Equip;
            int have = e.SkillId != null ? s.Level(e.SkillId) : CombatStyle.Level(s);
            return have < e.Level ? "Requires " + Requirement(c, e) : null;
        }

        /// <summary>"Ranged level 20", or for armour "Melee, Ranged or Magic level 20".</summary>
        public static string Requirement(GameContent c, EquipStats e)
        {
            var sk = c.Skill(e.SkillId);
            return (e.SkillId == null ? CombatStyle.AnyName(c) : sk != null ? sk.Name : e.SkillId) + " level " + e.Level;
        }

        /// <summary>How good a piece is, to pick the best one per slot (max hit counts double: it's worth more per point).</summary>
        public static int Score(EquipStats e) { return e == null ? 0 : e.Accuracy + e.Strength * 2 + e.Defence; }

        /// <summary>Short stat line: "+22 accuracy · +11 max hit · +14 defence".</summary>
        public static string Describe(EquipStats e)
        {
            var parts = new List<string>();
            if (e.Accuracy != 0) parts.Add("+" + e.Accuracy + " accuracy");
            if (e.Strength != 0) parts.Add("+" + e.Strength + " max hit");
            if (e.Defence != 0) parts.Add("+" + e.Defence + " defence");
            return string.Join("  ·  ", parts.ToArray());
        }

        public static string SlotName(EquipSlot slot) { return slot.ToString(); }
    }
}
