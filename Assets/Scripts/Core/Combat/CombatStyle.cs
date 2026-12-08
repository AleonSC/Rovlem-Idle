using System;

namespace Rovlem
{
    /// <summary>
    /// The three ways to fight. Your weapon picks the style: a sword is Melee, a bow Ranged, a staff Magic
    /// (<see cref="EquipStats.SkillId"/>); with no weapon you punch (Melee). The style's skill gives accuracy and
    /// max hit, earns the XP, and its skill tree (<see cref="Talents"/>) applies.
    /// </summary>
    public static class CombatStyle
    {
        /// <summary>The style skills, in display order.</summary>
        public static readonly string[] Skills = { SkillIds.Melee, SkillIds.Ranged, SkillIds.Magic };

        public static bool IsStyle(string skillId) { return Array.IndexOf(Skills, skillId) >= 0; }

        /// <summary>The style in use: the worn weapon's skill, Melee without one.</summary>
        public static string Of(GameContent c, GameState s)
        {
            var it = c.Item(Gear.Worn(s, EquipSlot.Weapon));
            return it != null && it.Equip != null && IsStyle(it.Equip.SkillId) ? it.Equip.SkillId : SkillIds.Melee;
        }

        /// <summary>Combat level: your best style. Armour needs it, and it is the level monsters roll against to hit you.</summary>
        public static int Level(GameState s)
        {
            int best = 1;
            foreach (var id in Skills) best = Math.Max(best, s.Level(id));
            return best;
        }

        /// <summary>Seconds between attacks before talents: Ranged is quick, Magic slow.</summary>
        public static double AttackSeconds(string style)
        {
            if (style == SkillIds.Ranged) return GameRules.RangedAttackSeconds;
            if (style == SkillIds.Magic) return GameRules.MagicAttackSeconds;
            return GameRules.PlayerAttackSeconds;
        }

        /// <summary>Max hit multiplier: makes up for the attack speed, so the three styles deal about the same per second.</summary>
        public static double DamageMultiplier(string style)
        {
            if (style == SkillIds.Ranged) return GameRules.RangedDamage;
            if (style == SkillIds.Magic) return GameRules.MagicDamage;
            return 1;
        }

        /// <summary>"Melee, Ranged or Magic".</summary>
        public static string AnyName(GameContent c)
        {
            var names = new string[Skills.Length];
            for (int i = 0; i < Skills.Length; i++) { var sk = c.Skill(Skills[i]); names[i] = sk != null ? sk.Name : Skills[i]; }
            return string.Join(", ", names, 0, names.Length - 1) + " or " + names[names.Length - 1];
        }
    }
}
