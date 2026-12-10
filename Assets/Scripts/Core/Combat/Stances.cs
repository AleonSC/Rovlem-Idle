using System;
using System.Collections.Generic;

namespace Rovlem
{
    /// <summary>A way to fight within a style (Melee and Ranged; Magic picks a spell instead).</summary>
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
        /// <summary>Above 0: after each monster attack you strike back, up to this share of your max hit.</summary>
        public double Counter;
        public string Description;
    }

    /// <summary>
    /// Stances: Melee (Faster, Stronger, Cautious) and Ranged (Quick, Precision, Sniper). One per style, none by default
    /// (plain attacks). Only the stance of the style you fight with applies. Picked with <see cref="Game.SetStance"/>.
    /// </summary>
    public static class Stances
    {
        public static readonly IList<StanceDef> All = new List<StanceDef>
        {
            new StanceDef { Id = "fast", Style = SkillIds.Melee, Name = "Faster", Speed = 0.8, Damage = 0.8,
                Description = "Attack 20% faster for 20% less damage" },
            new StanceDef { Id = "strong", Style = SkillIds.Melee, Name = "Stronger", Speed = 1.25, Damage = 1.25,
                Description = "Attack 25% slower for 25% more damage" },
            new StanceDef { Id = "cautious", Style = SkillIds.Melee, Name = "Cautious", Damage = 0.7, Evasion = 0.25, Counter = 0.85,
                Description = "+25% defence, 30% less damage, and strike back after every enemy attack" },
            new StanceDef { Id = "quick", Style = SkillIds.Ranged, Name = "Quick shot", Speed = 0.8, Damage = 0.8,
                Description = "Shoot 20% faster for 20% less damage" },
            new StanceDef { Id = "precision", Style = SkillIds.Ranged, Name = "Precision shot", Speed = 1.25, Damage = 1.25,
                Description = "Shoot 25% slower for 25% more damage" },
            new StanceDef { Id = "sniper", Style = SkillIds.Ranged, Name = "Sniper shot", Speed = 1.15, MonsterSlow = 1.3,
                Description = "Enemies attack 30% slower; you shoot 15% slower" },
        }.AsReadOnly();

        public static StanceDef Get(string id)
        {
            foreach (var s in All) if (s.Id == id) return s;
            return null;
        }

        /// <summary>The stances of one style, in display order (none for Magic).</summary>
        public static List<StanceDef> For(string style)
        {
            var list = new List<StanceDef>();
            foreach (var s in All) if (s.Style == style) list.Add(s);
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

        public static double Speed(GameContent c, GameState s) { var a = Active(c, s); return a != null ? a.Speed : 1; }
        public static double Damage(GameContent c, GameState s) { var a = Active(c, s); return a != null ? a.Damage : 1; }
        public static double Evasion(GameContent c, GameState s) { var a = Active(c, s); return a != null ? a.Evasion : 0; }
        public static double MonsterSlow(GameContent c, GameState s) { var a = Active(c, s); return a != null ? a.MonsterSlow : 1; }
        public static double Counter(GameContent c, GameState s) { var a = Active(c, s); return a != null ? a.Counter : 0; }
    }
}
