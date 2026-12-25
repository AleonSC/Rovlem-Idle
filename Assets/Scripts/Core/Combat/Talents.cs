using System;
using System.Collections.Generic;
using Lemrov.Util;

namespace Lemrov
{
    /// <summary>What a talent changes. Each has one icon (Art/Talents/&lt;effect, lower case&gt;).</summary>
    public enum TalentEffect
    {
        /// <summary>+% accuracy rating.</summary>
        Accuracy,
        /// <summary>+% max hit.</summary>
        MaxHit,
        /// <summary>+% evasion rating.</summary>
        Evasion,
        /// <summary>−% time between attacks.</summary>
        Speed,
        /// <summary>Chance a hit is critical: <see cref="GameRules.CritDamage"/> × your max hit.</summary>
        Crit,
        /// <summary>Heal this share of the damage you deal.</summary>
        Lifesteal,
        /// <summary>Chance a kill drops double loot.</summary>
        Loot,
        /// <summary>+% XP in the style's skill.</summary>
        Xp,
        /// <summary>Chance a shot uses no arrow or a cast no glyphs (Archery and Sorcery), adding to the gear's, up to
        /// <see cref="GameRules.MaxFreeAmmo"/>.</summary>
        FreeAmmo,
        // Hitpoints' Survival tree (always on, whatever style you fight with; rules in PlayerHealth):
        /// <summary>+% max HP.</summary>
        MaxHp,
        /// <summary>−% damage taken from every hit.</summary>
        Toughness,
        /// <summary>−% damage taken while under <see cref="GameRules.LastStandFraction"/> of max HP.</summary>
        LastStand,
        /// <summary>+% HP from every bite of food.</summary>
        FoodHeal,
        /// <summary>Chance a bite of food isn't used up.</summary>
        LightEater,
        /// <summary>Seconds off the knock-out at 0 Stature (Value is in seconds, not a share).</summary>
        Knockout,
        /// <summary>+ share of max HP added to the auto-eat line.</summary>
        AutoEat,
        /// <summary>Chance to live through a killing blow on 1 HP, once a fight (each monster).</summary>
        Undying,
        /// <summary>After a kill, eat up to this share of max HP above the auto-eat line (never wasting a bite).</summary>
        RestEat,
    }

    /// <summary>
    /// One box of a combat style's skill tree. Ranks cost one skill point each (<see cref="Talents.PointsEarned"/>);
    /// each rank adds <see cref="Value"/>. Only the tree of the style you fight with applies.
    /// </summary>
    public sealed class TalentDef
    {
        public string Id { get; set; }
        /// <summary>The combat style skill whose tree it is in.</summary>
        public string SkillId { get; set; }
        public string Name { get; set; }
        public TalentEffect Effect { get; set; }
        /// <summary>Bonus per rank: 0.04 = 4%.</summary>
        public double Value { get; set; }
        public int MaxRank { get; set; }
        /// <summary>Talent that must have <see cref="RequiresRank"/> ranks first (the box above it), or null.</summary>
        public string Requires { get; set; }
        public int RequiresRank { get; set; }
        /// <summary>Place in the tree: row 0 is the top, columns are the branches.</summary>
        public int Row { get; set; }
        public int Col { get; set; }
        /// <summary>0: in its branch. -1 or 1: a side node, hanging left or right of the talent at its row and column (the one it needs).</summary>
        public int Side { get; set; }

        public TalentDef() { MaxRank = 5; RequiresRank = 3; }

        /// <summary>"+12% max hit" for a rank (rank 0 shows one rank's worth).</summary>
        public string Describe(int rank)
        {
            double value = Value * Math.Max(1, rank);
            return Effect == TalentEffect.FreeAmmo ? Ammo.Saved(SkillId, value) : Talents.Describe(Effect, value);
        }
    }

    /// <summary>Skill tree rules: points, ranks and the bonuses combat reads.</summary>
    public static class Talents
    {
        /// <summary>Skills with a skill tree: the combat styles (only while you fight with them) and Hitpoints (always on).</summary>
        public static bool HasTree(string skillId) { return CombatStyle.IsStyle(skillId) || skillId == SkillIds.Hitpoints; }

        /// <summary>Hitpoints' Survival tree applies whatever style you fight with.</summary>
        public static double Survival(GameContent c, GameState s, TalentEffect effect) { return Bonus(c, s, SkillIds.Hitpoints, effect); }

        /// <summary>Skill points a style has earned: one every <see cref="GameRules.LevelsPerSkillPoint"/> levels (33 at 99).</summary>
        public static int PointsEarned(int level) { return level / GameRules.LevelsPerSkillPoint; }

        public static int Rank(GameState s, string talentId)
        {
            int r;
            return talentId != null && s.Talents.TryGetValue(talentId, out r) ? r : 0;
        }

        /// <summary>Points put into one style's tree.</summary>
        public static int PointsSpent(GameContent c, GameState s, string skillId)
        {
            int n = 0;
            foreach (var t in c.TalentsFor(skillId)) n += Rank(s, t.Id);
            return n;
        }

        public static int PointsFree(GameContent c, GameState s, string skillId)
        {
            return Math.Max(0, PointsEarned(s.Level(skillId)) - PointsSpent(c, s, skillId));
        }

        /// <summary>The level that gives the next skill point, or 0 when there are no more.</summary>
        public static int NextPointLevel(int level)
        {
            int next = (level / GameRules.LevelsPerSkillPoint + 1) * GameRules.LevelsPerSkillPoint;
            return next <= XpTable.MaxLevel ? next : 0;
        }

        /// <summary>Total of one effect from the ranks in a style's tree (0.12 = 12%).</summary>
        public static double Bonus(GameContent c, GameState s, string skillId, TalentEffect effect)
        {
            if (s.Talents.Count == 0) return 0;
            double total = 0;
            var list = c.TalentsFor(skillId);
            for (int i = 0; i < list.Count; i++)
                if (list[i].Effect == effect) total += Rank(s, list[i].Id) * list[i].Value;
            return total;
        }

        /// <summary>Null if a rank can be bought now, else why not.</summary>
        public static string CanLearn(GameContent c, GameState s, string talentId)
        {
            var t = c.Talent(talentId);
            if (t == null) return "Unknown talent " + talentId;
            int rank = Rank(s, t.Id);
            if (rank >= t.MaxRank) return "Already at rank " + t.MaxRank;
            var need = c.Talent(t.Requires);
            if (need != null && Rank(s, need.Id) < t.RequiresRank) return "Needs " + need.Name + " rank " + t.RequiresRank;
            if (PointsFree(c, s, t.SkillId) <= 0)
            {
                var sk = c.Skill(t.SkillId);
                int next = NextPointLevel(s.Level(t.SkillId));
                return "No skill points" + (next > 0 ? ": the next one is at " + (sk != null ? sk.Name : t.SkillId) + " level " + next : " left");
            }
            return null;
        }

        public static string Describe(TalentEffect effect, double value)
        {
            string pct = Format.Percent(value);
            switch (effect)
            {
                case TalentEffect.Accuracy: return "+" + pct + " accuracy";
                case TalentEffect.MaxHit: return "+" + pct + " max hit";
                case TalentEffect.Evasion: return "+" + pct + " evasion";
                case TalentEffect.Speed: return "−" + pct + " attack time";
                case TalentEffect.Crit: return pct + " critical hits (" + Format.Percent(GameRules.CritDamage) + " of max hit)";
                case TalentEffect.Lifesteal: return "Heal " + pct + " of damage dealt";
                case TalentEffect.Loot: return pct + " chance of double loot";
                case TalentEffect.FreeAmmo: return pct + " of attacks use no ammo";
                case TalentEffect.MaxHp: return "+" + pct + " max HP";
                case TalentEffect.Toughness: return "−" + pct + " damage taken";
                case TalentEffect.LastStand: return "−" + pct + " damage taken under " + Format.Percent(GameRules.LastStandFraction) + " HP";
                case TalentEffect.FoodHeal: return "+" + pct + " healing from food";
                case TalentEffect.LightEater: return pct + " chance a bite of food isn't used";
                case TalentEffect.Knockout: return "−" + Format.Whole(value) + "s knock-out time";
                case TalentEffect.AutoEat: return "Auto-eat " + pct + " sooner";
                case TalentEffect.RestEat: return "After a kill, take a bite while under " + pct + " above the auto-eat line";
                case TalentEffect.Undying: return pct + " chance to live through a killing blow, once a fight";
                default: return "+" + pct + " XP";
            }
        }

        /// <summary>Art/Talents file name for an effect.</summary>
        public static string IconId(TalentEffect effect) { return effect.ToString().ToLowerInvariant(); }
    }
}
