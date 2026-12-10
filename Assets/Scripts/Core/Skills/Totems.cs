using System.Collections.Generic;

namespace Rovlem
{
    /// <summary>Skilling totems boost every non-combat skill; combat totems boost Melee, Ranged, Magic and Hitpoints.</summary>
    public enum TotemKind { Skilling, Combat }

    /// <summary>
    /// A crafted, used-up XP boost (<see cref="ItemDef.Totem"/>). Its whole stack goes in a pocket
    /// (<see cref="Game.PocketTotem"/>); each one lasts <see cref="Charges"/> successful actions (skilling) or kills (combat).
    /// </summary>
    public sealed class TotemDef
    {
        public TotemKind Kind;
        /// <summary>Extra XP while active: 0.2 = +20%.</summary>
        public double XpBonus;
        public int Charges;
    }

    /// <summary>
    /// A pocket's stack of totems (saved). <see cref="Count"/> includes the one in use; <see cref="Charges"/> is what that
    /// one has left (full until it first boosts something).
    /// </summary>
    public sealed class Pocket
    {
        public string ItemId;
        public long Count;
        public int Charges;
    }

    public static class Totems
    {
        public static readonly TotemKind[] Kinds = { TotemKind.Skilling, TotemKind.Combat };

        /// <summary>Which totem boosts a skill: combat skills use the combat totem, every other skill the skilling one.</summary>
        public static TotemKind KindFor(GameContent c, string skillId)
        {
            var s = c.Skill(skillId);
            return s != null && s.Kind == SkillKind.Combat ? TotemKind.Combat : TotemKind.Skilling;
        }

        /// <summary>The totem def in a pocket, or null if it's empty (or holds something unknown).</summary>
        public static TotemDef Def(GameContent c, Pocket p)
        {
            if (p == null || p.Count <= 0) return null;
            var it = c.Item(p.ItemId);
            return it != null ? it.Totem : null;
        }

        /// <summary>Index of the pocket whose totem boosts this kind right now: the first one holding that kind (the
        /// others wait their turn), or -1.</summary>
        public static int ActiveIndex(GameContent c, GameState s, TotemKind kind)
        {
            for (int i = 0; i < s.Pockets.Length; i++)
            {
                var d = Def(c, s.Pockets[i]);
                if (d != null && d.Kind == kind) return i;
            }
            return -1;
        }

        public static Pocket Active(GameContent c, GameState s, TotemKind kind)
        {
            int i = ActiveIndex(c, s, kind);
            return i >= 0 ? s.Pockets[i] : null;
        }

        /// <summary>Index of the pocket holding this item, or -1.</summary>
        public static int PocketOf(GameState s, string itemId)
        {
            for (int i = 0; i < s.Pockets.Length; i++)
                if (s.Pockets[i] != null && s.Pockets[i].ItemId == itemId) return i;
            return -1;
        }

        /// <summary>XP bonus for a skill right now (0 without an active totem).</summary>
        public static double Bonus(GameContent c, GameState s, string skillId)
        {
            var sk = c.Skill(skillId);
            if (sk != null && sk.Kind == SkillKind.Quest) return 0; // quest XP comes in lumps: no totem
            var d = Def(c, Active(c, s, KindFor(c, skillId)));
            return d != null ? d.XpBonus : 0;
        }

        /// <summary>Totems a pocket gives back when emptied: a started one is used up.</summary>
        public static long Refund(GameContent c, Pocket p)
        {
            var d = Def(c, p);
            if (d == null) return 0;
            return p.Charges >= d.Charges ? p.Count : p.Count - 1;
        }

        public static string Unit(TotemKind kind) { return kind == TotemKind.Combat ? "kills" : "actions"; }

        public static string PocketName(int index) { return "Pocket " + (index + 1); }

        /// <summary>"+20% skilling XP for 250 actions".</summary>
        public static string Describe(TotemDef t)
        {
            return "+" + Util.Format.Percent(t.XpBonus) + " " + (t.Kind == TotemKind.Combat ? "combat" : "skilling") + " XP for " + t.Charges + " " + Unit(t.Kind);
        }
    }
}
