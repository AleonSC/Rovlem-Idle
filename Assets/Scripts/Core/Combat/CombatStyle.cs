using System;

namespace Lemrov
{
    /// <summary>
    /// The three ways to fight. Your weapon picks the style: a sword is Melee, a bow Archery, a staff Sorcery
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

        /// <summary>Combat level weights: your best style, each other style, and Hitpoints. They sum to 1, so every skill
        /// at 99 is combat 99.</summary>
        public const double BestStyleWeight = 0.4, OtherStyleWeight = 0.15, HitpointsWeight = 0.3;

        /// <summary>
        /// Combat level (1-99): every style counts, your best most, plus Hitpoints. It is the level monsters roll against
        /// to hit you, and the number to hold up against a monster's <see cref="MonsterDef.CombatLevel"/>.
        /// </summary>
        public static int Level(GameState s)
        {
            int best = BestLevel(s), sum = 0;
            foreach (var id in Skills) sum += s.Level(id);
            double v = BestStyleWeight * best + OtherStyleWeight * (sum - best) + HitpointsWeight * s.Level(SkillIds.Hitpoints);
            return Math.Max(1, Math.Min(XpTable.MaxLevel, (int)Math.Floor(v + 1e-9)));
        }

        /// <summary>Your highest style level. Pieces made for no one style (jewellery) need it.</summary>
        public static int BestLevel(GameState s)
        {
            int best = 1;
            foreach (var id in Skills) best = Math.Max(best, s.Level(id));
            return best;
        }

        /// <summary>Seconds between attacks at about level 50, before talents: Archery is quick, Sorcery slow.</summary>
        public static double AttackSeconds(string style)
        {
            if (style == SkillIds.Ranged) return GameRules.RangedAttackSeconds;
            if (style == SkillIds.Magic) return GameRules.MagicAttackSeconds;
            return GameRules.PlayerAttackSeconds;
        }

        /// <summary>Seconds between attacks at this level of the style, before stance, talents and gear: Melee 3.0s at
        /// level 1 down to 2.0s at 99 (GameRules.AttackLevelSlow / AttackLevelFast), the others in proportion.</summary>
        public static double AttackSeconds(string style, int level)
        {
            double t = Math.Max(0, Math.Min(1, (level - 1) / 98.0));
            return AttackSeconds(style) * (GameRules.AttackLevelSlow + (GameRules.AttackLevelFast - GameRules.AttackLevelSlow) * t);
        }

        /// <summary>Max hit multiplier: makes up for the attack speed, so the three styles deal about the same per second.</summary>
        public static double DamageMultiplier(string style)
        {
            if (style == SkillIds.Ranged) return GameRules.RangedDamage;
            if (style == SkillIds.Magic) return GameRules.MagicDamage;
            return 1;
        }

        /// <summary>True when <paramref name="style"/> is the style <paramref name="m"/> is weak to.</summary>
        public static bool IsWeakTo(MonsterDef m, string style) { return m != null && m.Weakness != null && m.Weakness == style; }

        /// <summary>Accuracy and max hit multiplier against <paramref name="m"/> (null: no monster, 1).</summary>
        public static double WeaknessMultiplier(MonsterDef m, string style) { return IsWeakTo(m, style) ? 1 + GameRules.WeaknessBonus : 1; }

        /// <summary>"Melee, Archery or Sorcery".</summary>
        public static string AnyName(GameContent c)
        {
            var names = new string[Skills.Length];
            for (int i = 0; i < Skills.Length; i++) { var sk = c.Skill(Skills[i]); names[i] = sk != null ? sk.Name : Skills[i]; }
            return string.Join(", ", names, 0, names.Length - 1) + " or " + names[names.Length - 1];
        }
    }
}
