using System;
using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>A way to fight within a style (Melee and Archery; Sorcery picks a spell instead).</summary>
    public sealed class StanceDef
    {
        public string Id;
        /// <summary>The style it belongs to (<see cref="CombatStyle.Skills"/>).</summary>
        public string Style;
        public string Name;
        /// <summary>Multiplies the seconds between your attacks (below 1 is faster).</summary>
        public double Speed = 1;
        /// <summary>Multiplies your max hit.</summary>
        public double Damage = 1;
        /// <summary>Added to the evasion multiplier (0.25 = +25% defence).</summary>
        public double Evasion;
        /// <summary>Multiplies the seconds between the monster's attacks (above 1 is slower).</summary>
        public double MonsterSlow = 1;
        /// <summary>You don't attack on your own timer: you strike back once after each monster attack instead.</summary>
        public bool Counter;
        public string Description;
    }

    /// <summary>
    /// Stances: Melee (Faster, Stronger, Cautious) and Archery (Quick, Precision, Sniper). One per style, none by default
    /// (plain attacks). Only the stance of the style you fight with applies. Picked with <see cref="Game.SetStance"/>.
    /// </summary>
    public static class Stances
    {
        /// <summary>Every stance, in display order. Don't change it.</summary>
        public static readonly StanceDef[] All =
        {
            new StanceDef { Id = "fast", Style = SkillIds.Melee, Name = "Faster", Speed = 0.8, Damage = 0.8,
                Description = "Attack 20% faster for 20% less damage" },
            new StanceDef { Id = "strong", Style = SkillIds.Melee, Name = "Stronger", Speed = 1.25, Damage = 1.25,
                Description = "Attack 25% slower for 25% more damage" },
            new StanceDef { Id = "cautious", Style = SkillIds.Melee, Name = "Cautious", Damage = 0.85, Evasion = 0.25, Counter = true,
                Description = "+25% defence; only attack after the enemy attacks, for 15% less damage" },
            new StanceDef { Id = "quick", Style = SkillIds.Ranged, Name = "Quick shot", Speed = 0.8, Damage = 0.8,
                Description = "Shoot 20% faster for 20% less damage" },
            new StanceDef { Id = "precision", Style = SkillIds.Ranged, Name = "Precision shot", Speed = 1.25, Damage = 1.25,
                Description = "Shoot 25% slower for 25% more damage" },
            new StanceDef { Id = "sniper", Style = SkillIds.Ranged, Name = "Sniper shot", Speed = 1.15, MonsterSlow = 1.3,
                Description = "Enemies attack 30% slower; you shoot 15% slower" },
        };

        public static StanceDef Get(string id)
        {
            for (int i = 0; i < All.Length; i++) if (All[i].Id == id) return All[i];
            return null;
        }

        /// <summary>The stances of one style, in display order (none for Sorcery).</summary>
        public static List<StanceDef> For(string style)
        {
            var list = new List<StanceDef>();
            for (int i = 0; i < All.Length; i++) if (All[i].Style == style) list.Add(All[i]);
            return list;
        }

        /// <summary>The stance picked for a style, or null.</summary>
        public static StanceDef Picked(GameState s, string style)
        {
            string id;
            if (!s.Stances.TryGetValue(style, out id)) return null;
            var def = Get(id);
            return def != null && def.Style == style ? def : null;
        }

        /// <summary>The stance in use: the one picked for the style you fight with, or null.</summary>
        public static StanceDef Active(GameContent c, GameState s) { return Picked(s, CombatStyle.Of(c, s)); }

        // The stance's effects, or what plain attacks get with none (null).
        internal static double SpeedOf(StanceDef a) { return a != null ? a.Speed : 1; }
        internal static double DamageOf(StanceDef a) { return a != null ? a.Damage : 1; }
        internal static double EvasionOf(StanceDef a) { return a != null ? a.Evasion : 0; }
        internal static double MonsterSlowOf(StanceDef a) { return a != null ? a.MonsterSlow : 1; }
        internal static bool CounterOf(StanceDef a) { return a != null && a.Counter; }

        public static double Speed(GameContent c, GameState s) { return SpeedOf(Active(c, s)); }
        public static double Damage(GameContent c, GameState s) { return DamageOf(Active(c, s)); }
        public static double Evasion(GameContent c, GameState s) { return EvasionOf(Active(c, s)); }
        public static double MonsterSlow(GameContent c, GameState s) { return MonsterSlowOf(Active(c, s)); }
        public static bool Counter(GameContent c, GameState s) { return CounterOf(Active(c, s)); }
    }
}
