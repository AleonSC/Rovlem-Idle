using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>A skilling outfit's rules: the skill it helps, its XP bonus and its shop price.</summary>
    public sealed class OutfitDef
    {
        public string SkillId;
        /// <summary>Extra XP in <see cref="SkillId"/> while worn: 0.05 = +5%.</summary>
        public double XpBonus;
        /// <summary>Coins in the shop (<see cref="Game.BuyOutfit"/>).</summary>
        public long Cost;
    }

    /// <summary>
    /// Skilling outfits: one per gathering and processing skill, bought in that skill's shop page. One item that fills
    /// the head, body and legs slots (<see cref="EquipStats.Covers"/>); taking it out of any of them sends the whole
    /// outfit back to the bank. While worn it adds <see cref="OutfitDef.XpBonus"/> to its skill's XP. It only goes in
    /// that skill's gear set (<see cref="GearSets"/>); buying one only puts it in the bank.
    /// </summary>
    public static class Outfits
    {
        public static readonly EquipSlot[] Slots = { EquipSlot.Head, EquipSlot.Body, EquipSlot.Legs };

        /// <summary>The outfit sold for a skill, or null.</summary>
        public static ItemDef For(GameContent c, string skillId)
        {
            foreach (var it in c.ItemList) if (it.Outfit != null && it.Outfit.SkillId == skillId) return it;
            return null;
        }

        /// <summary>XP bonus from a worn outfit for this skill (0 if none).</summary>
        public static double Bonus(GameContent c, GameState s, string skillId)
        {
            var it = c.Item(InUse(c, s, skillId, EquipSlot.Body));
            return it != null && it.Outfit != null && it.Outfit.SkillId == skillId ? it.Outfit.XpBonus : 0;
        }

        /// <summary>
        /// The item a skill's work uses in a slot: what you wear. Farming's plots grow while you wear another skill's
        /// gear, so for it, what its own gear set's active loadout holds (put there with the bank's Equip). The same for
        /// Husbandry's pens and Construction (its gloves help the ribbons at home while you fight).
        /// </summary>
        public static string InUse(GameContent c, GameState s, string skillId, EquipSlot slot)
        {
            var sk = c.Skill(skillId);
            if (sk == null || (!sk.HasPlots && !sk.HasPens && skillId != Home.SkillId) || s.GearSetWorn == skillId) return Gear.Worn(s, slot);
            GearSet set;
            string id;
            return s.GearSets.TryGetValue(skillId, out set) && set.Presets[set.Active].TryGetValue(slot, out id) ? id : null;
        }

        /// <summary>Null if the item may go in that gear set, else why not: a skilling outfit, skill gloves or stealth gear only go in
        /// their own skill's set, and a combat style's set only takes that style's weapons (a bow goes in Archery's).</summary>
        public static string WrongSet(GameContent c, string itemId, string setKey)
        {
            var it = c.Item(itemId);
            string skill = SkillOf(it);
            if (skill != null && skill != setKey) return "Only for your " + GearSets.Name(c, skill) + " gear set";
            if (GearSets.IsCombat(setKey) && it != null && it.Equip != null && Gear.Fits(it.Equip, EquipSlot.Weapon)
                && CombatStyle.IsStyle(it.Equip.SkillId) && it.Equip.SkillId != setKey)
                return "Goes in your " + GearSets.Name(c, it.Equip.SkillId) + " loadouts";
            return null;
        }

        /// <summary>The skill whose gear set a skilling outfit, skill gloves, a held tool or stealth gear (<see cref="Stealth"/>)
        /// belong to, or null for any other item. A stealth pocket item is null too: pockets are shared by every set.</summary>
        public static string SkillOf(ItemDef it)
        {
            if (it == null) return null;
            if (it.Outfit != null) return it.Outfit.SkillId;
            if (it.Glove != null) return it.Glove.SkillId;
            if (it.HeldTool != null) return it.HeldTool.SkillId;
            return it.Stealth > 0 && it.Equip != null && GearSets.InSet(it.Equip.Slot) ? Stealth.SkillId : null;
        }

        /// <summary>"+5% Woodcutting XP · fills head, body and legs".</summary>
        public static string Describe(GameContent c, OutfitDef o)
        {
            var sk = c.Skill(o.SkillId);
            return "+" + Util.Format.Percent(o.XpBonus) + " " + (sk != null ? sk.Name : o.SkillId) + " XP  ·  fills head, body and legs";
        }
    }
}
