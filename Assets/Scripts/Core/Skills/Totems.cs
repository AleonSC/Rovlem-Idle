using System.Collections.Generic;

namespace Rovlem
{
    /// <summary>Skilling totems boost every non-combat skill; combat totems boost Melee, Ranged, Magic and Hitpoints.</summary>
    public enum TotemKind { Skilling, Combat }

    /// <summary>
    /// A crafted, used-up XP boost (<see cref="ItemDef.Totem"/>). Using one from the bank makes it the active totem of
    /// its kind for <see cref="Charges"/> successful actions (skilling) or kills (combat).
    /// </summary>
    public sealed class TotemDef
    {
        public TotemKind Kind;
        /// <summary>Extra XP while active: 0.2 = +20%.</summary>
        public double XpBonus;
        public int Charges;
    }

    /// <summary>The totem of one kind in use and its charges left (saved).</summary>
    public sealed class ActiveTotem
    {
        public string ItemId;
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

        public static ActiveTotem Active(GameState s, TotemKind kind)
        {
            ActiveTotem t;
            return s.Totems.TryGetValue(kind, out t) && t.Charges > 0 ? t : null;
        }

        /// <summary>XP bonus for a skill right now (0 without an active totem).</summary>
        public static double Bonus(GameContent c, GameState s, string skillId)
        {
            var sk = c.Skill(skillId);
            if (sk != null && sk.Kind == SkillKind.Quest) return 0; // quest XP comes in lumps: no totem
            var a = Active(s, KindFor(c, skillId));
            if (a == null) return 0;
            var it = c.Item(a.ItemId);
            return it != null && it.Totem != null ? it.Totem.XpBonus : 0;
        }

        public static string Unit(TotemKind kind) { return kind == TotemKind.Combat ? "kills" : "actions"; }

        /// <summary>"+20% skilling XP for 250 actions".</summary>
        public static string Describe(TotemDef t)
        {
            return "+" + Util.Format.Percent(t.XpBonus) + " " + (t.Kind == TotemKind.Combat ? "combat" : "skilling") + " XP for " + t.Charges + " " + Unit(t.Kind);
        }
    }
}
