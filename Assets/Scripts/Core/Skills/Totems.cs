using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>Skilling totems boost every non-combat skill; combat totems boost Melee, Archery, Sorcery and Hitpoints.</summary>
    public enum TotemKind { Skilling, Combat }

    /// <summary>
    /// A crafted, used-up XP boost (<see cref="ItemDef.Totem"/>). Its whole stack is worn in one of the gear pockets
    /// (<see cref="EquipSlot.Pocket"/>, <see cref="EquipSlot.Pocket2"/>); each one lasts <see cref="Charges"/> successful
    /// actions (skilling) or kills (combat).
    /// </summary>
    public sealed class TotemDef
    {
        public TotemKind Kind;
        /// <summary>1-5 (<see cref="Totems.MaxTier"/>): a tier is carved from the tier below.</summary>
        public int Tier = 1;
        /// <summary>Extra XP while active: 0.2 = +20%.</summary>
        public double XpBonus;
        public int Charges;
    }

    /// <summary>
    /// The stack behind a totem worn in a pocket (saved; <see cref="GameState.Equipment"/> holds its id).
    /// <see cref="Count"/> includes the one in use; <see cref="Charges"/> is what that one has left (full until it first
    /// boosts something).
    /// </summary>
    public sealed class TotemStack
    {
        public long Count;
        public int Charges;
    }

    public static class Totems
    {
        public static readonly TotemKind[] Kinds = { TotemKind.Skilling, TotemKind.Combat };

        /// <summary>Totems go up to tier V; each tier multiplies the wood's base bonus.</summary>
        public const int MaxTier = 5;

        /// <summary>Item id of a totem: tier I is <c>totem_oak</c>, higher tiers <c>totem_oak_3</c> (bone: <c>bone_totem_oak_3</c>).</summary>
        public static string ItemId(TotemKind kind, string wood, int tier)
        {
            return (kind == TotemKind.Combat ? "bone_totem_" : "totem_") + wood + (tier > 1 ? "_" + tier : "");
        }

        /// <summary>Crafting level a tier needs at least (the wood's own level may be higher).</summary>
        public static int TierLevel(int tier) { return tier <= 1 ? 1 : 20 * (tier - 1); }

        /// <summary>Charges for a tier: +25% of tier I's per tier above it.</summary>
        public static int TierCharges(int baseCharges, int tier) { return baseCharges + baseCharges * (tier - 1) / 4; }

        /// <summary>Sapphires the upgrade to a tier takes (IV: 1, V: 2).</summary>
        public static int Sapphires(int tier) { return tier >= 4 ? tier - 3 : 0; }

        public static string Roman(int tier)
        {
            switch (tier) { case 1: return "I"; case 2: return "II"; case 3: return "III"; case 4: return "IV"; default: return "V"; }
        }

        /// <summary>The gear slots a totem stack can go in, in the order they're used.</summary>
        public static readonly EquipSlot[] PocketSlots = { EquipSlot.Pocket, EquipSlot.Pocket2 };

        public static bool IsPocket(EquipSlot slot) { return slot == EquipSlot.Pocket || slot == EquipSlot.Pocket2; }

        /// <summary>Which totem boosts a skill: combat skills use the combat totem, every other skill the skilling one.</summary>
        public static TotemKind KindFor(GameContent c, string skillId)
        {
            var s = c.Skill(skillId);
            return s != null && s.Kind == SkillKind.Combat ? TotemKind.Combat : TotemKind.Skilling;
        }

        /// <summary>The totem worn in a slot, or null (empty, gear, or no stack behind it).</summary>
        public static TotemDef Def(GameContent c, GameState s, EquipSlot slot)
        {
            var it = c.Item(Gear.Worn(s, slot));
            return it != null && it.Totem != null && Stack(s, slot) != null ? it.Totem : null;
        }

        public static TotemStack Stack(GameState s, EquipSlot slot)
        {
            TotemStack t;
            return s.TotemStacks.TryGetValue(slot, out t) && t.Count > 0 ? t : null;
        }

        /// <summary>The pocket whose totem boosts this kind right now: the first one holding that kind (the other
        /// waits its turn), or null.</summary>
        public static EquipSlot? ActiveSlot(GameContent c, GameState s, TotemKind kind)
        {
            foreach (var slot in PocketSlots)
            {
                var d = Def(c, s, slot);
                if (d != null && d.Kind == kind) return slot;
            }
            return null;
        }

        /// <summary>The pocket holding this totem, or null.</summary>
        public static EquipSlot? PocketOf(GameState s, string itemId)
        {
            foreach (var slot in PocketSlots) if (itemId != null && Gear.Worn(s, slot) == itemId) return slot;
            return null;
        }

        /// <summary>Where a totem goes when no pocket is picked: the pocket holding it, else the first empty one, else
        /// the first.</summary>
        public static EquipSlot SlotFor(GameState s, string itemId)
        {
            var held = PocketOf(s, itemId);
            if (held != null) return held.Value;
            foreach (var slot in PocketSlots) if (Gear.Worn(s, slot) == null) return slot;
            return PocketSlots[0];
        }

        /// <summary>XP bonus for a skill right now (0 without an active totem).</summary>
        public static double Bonus(GameContent c, GameState s, string skillId)
        {
            var sk = c.Skill(skillId);
            if (sk != null && sk.Kind == SkillKind.Quest) return 0; // quest XP comes in lumps: no totem
            var slot = ActiveSlot(c, s, KindFor(c, skillId));
            return slot != null ? Def(c, s, slot.Value).XpBonus : 0;
        }

        /// <summary>Totems a pocket gives back when taken off: a started one is used up.</summary>
        public static long Refund(GameContent c, GameState s, EquipSlot slot)
        {
            var d = Def(c, s, slot);
            if (d == null) return 0;
            var t = Stack(s, slot);
            return t.Charges >= d.Charges ? t.Count : t.Count - 1;
        }

        /// <summary>Load fix-up: a totem worn without a stack becomes a stack of one; a stack under anything else goes.</summary>
        public static void Normalize(GameContent c, GameState s)
        {
            foreach (var slot in PocketSlots)
            {
                var it = c.Item(Gear.Worn(s, slot));
                bool totem = it != null && it.Totem != null;
                if (totem && Stack(s, slot) == null) s.TotemStacks[slot] = new TotemStack { Count = 1, Charges = it.Totem.Charges };
                if (!totem) s.TotemStacks.Remove(slot);
            }
            foreach (var slot in new List<EquipSlot>(s.TotemStacks.Keys)) if (!IsPocket(slot)) s.TotemStacks.Remove(slot);
        }

        public static string Unit(TotemKind kind) { return kind == TotemKind.Combat ? "kills" : "actions"; }

        /// <summary>"Pocket 1" / "Pocket 2".</summary>
        public static string PocketName(EquipSlot slot) { return slot == EquipSlot.Pocket2 ? "Pocket 2" : "Pocket 1"; }

        /// <summary>"+20% skilling XP for 250 actions".</summary>
        public static string Describe(TotemDef t)
        {
            return "+" + Util.Format.Percent(t.XpBonus) + " " + (t.Kind == TotemKind.Combat ? "combat" : "skilling") + " XP for " + t.Charges + " " + Unit(t.Kind);
        }
    }
}
