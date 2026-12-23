using System;
using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>Where a piece of gear is worn. One item per slot. Pocket items go in either pocket: content always uses
    /// <see cref="Pocket"/>, <see cref="Pocket2"/> is only the second place to wear one (<see cref="Gear.Fits"/>).</summary>
    public enum EquipSlot { Weapon, Shield, Head, Body, Legs, Amulet, Ring, Cape, Ammo, Gloves, Boots, Pocket, Pocket2 }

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
        /// <summary>Weapons: the combat style it fights with (Melee, Archery or Sorcery), whose level it needs.
        /// Armour: the style it is made for (plate Melee, leather Archery, robes Sorcery) or null; its accuracy and max hit
        /// only count while you fight with that style (<see cref="Gear.Counts"/>), its defence always. Style armour needs
        /// <see cref="Level"/> in its own style; pieces for no one style (jewellery) in any one (<see cref="CombatStyle.BestLevel"/>).</summary>
        public string SkillId;
        public int Level = 1;
        /// <summary>Armour tier (<see cref="ArmourTiers"/>, 1 to <see cref="ArmourTiers.Max"/>) of a helmet, body or legs
        /// piece with defence; 0 for anything else. Set on the item, so any source can give a tier.</summary>
        public int ArmourTier;
        /// <summary>Every slot the piece fills at once (a skilling outfit: head, body and legs), or null for just
        /// <see cref="Slot"/>. Taking it out of any of them takes the whole piece off (<see cref="Gear.SlotsOf"/>).</summary>
        public EquipSlot[] Covers;
        /// <summary>Weapons: a tier 0 starter weapon (slingshot, simple wand, wooden sword) that never uses arrows or glyphs.
        /// It gets no ammo bonus either, so it hits weaker (<see cref="Ammo.Free"/>).</summary>
        public bool NoAmmo;
        /// <summary>Bows and staves: the chance an attack uses no arrow or glyphs (0.1 = 10%). It keeps the ammo's bonus: horn weapons.</summary>
        public double FreeAmmo;
        /// <summary>Extra damage (0.1 = +10%) to what your Slayer poster wants (<see cref="Slayer.CharmBonus"/>): the charm, a pocket item.</summary>
        public double SlayerDamage;
        /// <summary>What a cape, boots or gloves do in a fight instead of adding stats (<see cref="GearEffects"/>), and how much.</summary>
        public GearEffect Effect;
        public double EffectValue;
        /// <summary>The set of armour it belongs to (a helmet, body and legs that do something together), or null.</summary>
        public ArmourSet Set;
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

        /// <summary>Totals for the style you fight with now (<see cref="CombatStyle.Of"/>).</summary>
        public static GearTotals Totals(GameContent c, GameState s) { return Totals(c, s, CombatStyle.Of(c, s)); }

        /// <summary>Everything worn, added up for one style: armour made for another style only adds its defence.</summary>
        public static GearTotals Totals(GameContent c, GameState s, string style)
        {
            var t = new GearTotals();
            foreach (var kv in s.Equipment)
            {
                var it = c.Item(kv.Value);
                if (it == null || it.Equip == null) continue;
                if (it.Equip.Covers != null && kv.Key != it.Equip.Slot) continue; // a multi-slot piece counts once
                if (Counts(it.Equip, style))
                {
                    t.Accuracy += it.Equip.Accuracy;
                    t.Strength += it.Equip.Strength;
                }
                t.Defence += it.Equip.Defence;
            }
            return t;
        }

        /// <summary>True if the piece's accuracy and max hit count for this style: weapons and any-style pieces always,
        /// style armour only for its own style.</summary>
        public static bool Counts(EquipStats e, string style)
        {
            return e.Slot == EquipSlot.Weapon || e.SkillId == null || e.SkillId == style;
        }

        /// <summary>The style an armour piece is made for, or null (weapons and any-style pieces).</summary>
        public static string ArmourStyle(EquipStats e) { return e == null || e.Slot == EquipSlot.Weapon ? null : e.SkillId; }

        /// <summary>Null if the item can be worn at your levels, else why not. Doesn't look at the bank.</summary>
        public static string CanWear(GameContent c, GameState s, string itemId)
        {
            var it = c.Item(itemId);
            if (it == null || it.Equip == null) return "Can't be worn";
            var e = it.Equip;
            int have = e.SkillId != null ? s.Level(e.SkillId) : CombatStyle.BestLevel(s);
            return have < e.Level ? "Requires " + Requirement(c, e) : null;
        }

        /// <summary>"Archery level 20" (weapons and style armour), or for any-style pieces "Melee, Archery or Sorcery level 20".</summary>
        public static string Requirement(GameContent c, EquipStats e)
        {
            var sk = c.Skill(e.SkillId);
            return (e.SkillId == null ? CombatStyle.AnyName(c) : sk != null ? sk.Name : e.SkillId) + " level " + e.Level;
        }

        /// <summary>How good a piece is, to pick the best one per slot (max hit counts double: it's worth more per point).</summary>
        public static int Score(EquipStats e) { return e == null ? 0 : e.Accuracy + e.Strength * 2 + e.Defence; }

        /// <summary><see cref="Score(EquipStats)"/> for one style: armour made for another style scores only its defence.</summary>
        public static int Score(EquipStats e, string style)
        {
            if (e == null) return 0;
            return Counts(e, style) ? Score(e) : e.Defence;
        }

        /// <summary>Whether "Equip best" takes <paramref name="a"/> over <paramref name="b"/>: the better score for the style; between two
        /// pieces with an effect (<see cref="GearEffects"/>), more of the same one, or else the higher level; of two pieces of armour just as
        /// good, the one from a set.</summary>
        public static bool Beats(EquipStats a, EquipStats b, string style)
        {
            int x = Score(a, style), y = Score(b, style);
            if (x != y) return x > y;
            if (a.Effect == GearEffect.None) return a.Set != null && b.Set == null && Counts(a, style);
            return a.Effect == b.Effect ? a.EffectValue > b.EffectValue : a.Level > b.Level;
        }

        /// <summary>Short stat line: "+22 accuracy · +11 max hit · +14 defence".</summary>
        public static string Describe(EquipStats e)
        {
            var parts = new List<string>();
            if (e.Accuracy != 0) parts.Add("+" + e.Accuracy + " accuracy");
            if (e.Strength != 0) parts.Add("+" + e.Strength + " max hit");
            if (e.Defence != 0) parts.Add("+" + e.Defence + " defence");
            string perk = Perk(e);
            if (perk != null) parts.Add(perk);
            return string.Join("  ·  ", parts.ToArray());
        }

        /// <summary>What a piece does besides its stats (free ammo, a Slayer charm's damage, a gear effect), or null.</summary>
        public static string Perk(EquipStats e)
        {
            if (e.FreeAmmo > 0) return Util.Format.Percent(e.FreeAmmo) + (e.SkillId == SkillIds.Magic ? " of casts use no glyphs" : " of shots use no arrow");
            if (e.SlayerDamage > 0) return "+" + Util.Format.Percent(e.SlayerDamage) + " damage to what your Slayer poster wants";
            return e.Effect != GearEffect.None ? GearEffects.Describe(e.Effect, e.EffectValue) : null;
        }

        /// <summary><see cref="Describe(EquipStats)"/> plus, for style armour, which style its accuracy and max hit need, and a set's bonus
        /// (with how many pieces you wear, given the state).</summary>
        public static string Describe(GameContent c, EquipStats e, GameState s = null)
        {
            if (e.NoAmmo && e.SkillId != SkillIds.Melee) return Describe(e) + "\nNeeds no " + (e.SkillId == SkillIds.Magic ? "glyphs" : "arrows") + " (no ammo bonus)";
            string style = ArmourStyle(e);
            if (style == null || (e.Accuracy == 0 && e.Strength == 0)) return Describe(e);
            var sk = c.Skill(style);
            string only = " only with " + (sk != null ? sk.Name : style);
            if (e.Set != null) return Describe(e) + "\n" + (s != null ? e.Set.Describe(s) : e.Set.Describe()) + "\nAccuracy, max hit and the set's bonus" + only;
            return Describe(e) + "\nAccuracy and max hit" + only;
        }

        /// <summary>One line for a gear list: bonuses and requirement, or for a skilling outfit what it does.</summary>
        public static string ItemLine(GameContent c, ItemDef it, GameState s = null)
        {
            if (it.Outfit != null) return Outfits.Describe(c, it.Outfit);
            if (it.Glove != null) return Gloves.Describe(it.Glove);
            if (it.HeldTool != null) return HeldTools.Describe(c, it.HeldTool) + "  ·  " + Requirement(c, it.Equip);
            if (it.Jewel != null) return Jewellery.Describe(c, it.Jewel);
            if (it.Stealth > 0) return Stealth.Describe(it) + "  ·  " + Requirement(c, it.Equip);
            return Describe(c, it.Equip, s).Replace("\n", "  ·  ") + "  ·  " + Requirement(c, it.Equip);
        }

        public static string SlotName(EquipSlot slot) { return slot == EquipSlot.Pocket2 ? "Pocket" : slot.ToString(); }

        /// <summary>True if a piece can be worn in this slot: its own, or either pocket for a pocket item.</summary>
        public static bool Fits(EquipStats e, EquipSlot slot)
        {
            if (e != null && e.Covers != null) return Array.IndexOf(e.Covers, slot) >= 0;
            return e != null && (e.Slot == slot || (e.Slot == EquipSlot.Pocket && slot == EquipSlot.Pocket2));
        }

        /// <summary>The slots a worn piece fills: its <see cref="EquipStats.Covers"/>, else just the one slot.</summary>
        public static EquipSlot[] SlotsOf(GameContent c, string itemId, EquipSlot slot)
        {
            var it = c.Item(itemId);
            return it != null && it.Equip != null && it.Equip.Covers != null ? it.Equip.Covers : new[] { slot };
        }

        /// <summary>Where an item goes when no slot is picked: its own, or for a pocket item the first empty pocket.</summary>
        public static EquipSlot SlotFor(GameState s, EquipStats e)
        {
            if (e.Slot == EquipSlot.Pocket && Worn(s, EquipSlot.Pocket) != null && Worn(s, EquipSlot.Pocket2) == null) return EquipSlot.Pocket2;
            return e.Slot;
        }
    }
}
