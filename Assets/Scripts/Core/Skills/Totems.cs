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
        /// <summary>The gem carved into it (its eyes), or null for plain wood.</summary>
        public string Gem;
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

        /// <summary>Seconds to carve each wood's totem (<see cref="Woods"/> order): 30s up to 10 minutes, about x1.65 a wood.</summary>
        public static readonly double[] CraftSeconds = { 30, 50, 80, 135, 220, 365, 600 };

        /// <summary>Logs one totem takes.</summary>
        public const int Logs = 15;

        /// <summary>Item id of a totem: <c>totem_oak</c> (bone: <c>bone_totem_oak</c>).</summary>
        public static string ItemId(TotemKind kind, string wood)
        {
            return (kind == TotemKind.Combat ? "bone_totem_" : "totem_") + wood;
        }

        /// <summary>The woods, plainest first (ids in <see cref="ItemId"/>).</summary>
        public static readonly string[] Woods = { "normal", "oak", "willow", "maple", "yew", "ironwood", "elderwood" };

        /// <summary>Old tiered ids (save v21 and older) and the one totem each became: totem_oak_3 is totem_oak.</summary>
        public static Dictionary<string, string> OldTierIds()
        {
            var m = new Dictionary<string, string>();
            foreach (var w in Woods)
                foreach (var kind in Kinds)
                    for (int tier = 2; tier <= 5; tier++)
                    {
                        string id = ItemId(kind, w);
                        m[id + "_" + tier] = id;
                        m["craft_" + id + "_" + tier] = "craft_" + id;
                    }
            return m;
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
