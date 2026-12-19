using System;
using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>What an ability does when it fires (<see cref="CombatAction"/>).</summary>
    public enum AbilityKind
    {
        /// <summary>One hit at <see cref="AbilityDef.Power"/> × your max hit.</summary>
        Strike,
        /// <summary>A normal hit; if it lands, the enemy skips its next attack.</summary>
        Stun,
        /// <summary>A normal hit; if it lands, the enemy bleeds <see cref="AbilityDef.Power"/> × your max hit over
        /// <see cref="AbilityDef.Duration"/> seconds.</summary>
        Bleed,
        /// <summary><see cref="AbilityDef.Hits"/> hits, each rolled on its own at <see cref="AbilityDef.Power"/>.</summary>
        Flurry,
        /// <summary>Fires by itself, not on your swing: right after the enemy misses you, a strike back at
        /// <see cref="AbilityDef.Power"/>.</summary>
        Riposte,
        /// <summary>Only ready while the enemy is under <see cref="GameRules.ExecuteBelow"/> of its HP: a hit at
        /// <see cref="AbilityDef.Power"/>.</summary>
        Execute,
        /// <summary>A normal hit, then +<see cref="AbilityDef.Power"/> accuracy and max hit for
        /// <see cref="AbilityDef.Duration"/> seconds.</summary>
        BattleCry,
        /// <summary>Can't miss: a hit at <see cref="AbilityDef.Power"/>.</summary>
        SureHit,
        /// <summary>No attack: for <see cref="AbilityDef.Duration"/> seconds the enemy takes +<see cref="AbilityDef.Power"/>
        /// damage from you.</summary>
        Mark,
        /// <summary>A normal attack, then your next <see cref="AbilityDef.Hits"/> attacks come <see cref="AbilityDef.Power"/>
        /// sooner (0.5 = half the wait).</summary>
        Haste,
        /// <summary>A normal attack, then a ward absorbs the next <see cref="AbilityDef.Hits"/> enemy hits that land.</summary>
        Shield,
        /// <summary>A hit at <see cref="AbilityDef.Power"/>; you heal <see cref="GameRules.DrainShare"/> of the damage.</summary>
        Drain,
    }

    /// <summary>
    /// An ability: an attack a combat style's proficiency unlocks (<see cref="Abilities"/>). Switched on, it joins the
    /// style's rotation; it fires on your next swing once its cooldown is over.
    /// </summary>
    public sealed class AbilityDef
    {
        public string Id;
        /// <summary>The combat style it belongs to (a style skill id).</summary>
        public string Style;
        public string Name;
        public AbilityKind Kind;
        /// <summary>The style's proficiency level that unlocks it.</summary>
        public int Proficiency;
        /// <summary>Seconds before it can fire again.</summary>
        public double Cooldown;
        /// <summary>Damage multiplier (Strike, Flurry, Riposte, Execute), bleed share of max hit, or Battle Cry's bonus.</summary>
        public double Power = 1;
        /// <summary>Flurry's number of hits, Haste's quicker attacks, Shield's absorbed hits.</summary>
        public int Hits = 1;
        /// <summary>Archery and Sorcery: arrows fired or spell casts' worth of glyphs it uses (0 = none; Melee uses none).</summary>
        public int Ammo = 1;
        /// <summary>Bleed, Battle Cry and Mark: seconds it lasts.</summary>
        public double Duration;
        /// <summary>One plain line: "Hits for 200% of your max hit".</summary>
        public string Description;
    }

    /// <summary>
    /// Style proficiency and abilities. Landing hits with a style gives it proficiency XP (1-99, the skill XP table;
    /// <see cref="GameRules.ProficiencyPerDamage"/> per point of damage). Proficiency unlocks the style's abilities and
    /// rotation slots (<see cref="SlotLevels"/>). Switched-on abilities sit in the rotation in order; on each swing the
    /// first one that is ready fires (Riposte waits for the enemy to miss). Only the style you fight with uses its
    /// rotation. Rules for switching them in Game.Abilities.cs; what they do in <see cref="CombatAction"/>.
    /// </summary>
    public static class Abilities
    {
        /// <summary>Proficiency at which each rotation slot opens: two at the start, then 20, 50 and 90.</summary>
        public static readonly int[] SlotLevels = { 1, 1, 20, 50, 90 };

        public static double ProficiencyXp(GameState s, string style)
        {
            double xp;
            return style != null && s.StyleProficiency.TryGetValue(style, out xp) ? xp : 0;
        }

        public static int Level(GameState s, string style) { return XpTable.LevelForXp(ProficiencyXp(s, style)); }

        /// <summary>Rotation slots open at a proficiency level.</summary>
        public static int Slots(int level)
        {
            int n = 0;
            foreach (var l in SlotLevels) if (level >= l) n++;
            return n;
        }

        public static int Slots(GameState s, string style) { return Slots(Level(s, style)); }

        /// <summary>The proficiency the next slot opens at, or 0 when every slot is open.</summary>
        public static int NextSlotLevel(int level)
        {
            foreach (var l in SlotLevels) if (level < l) return l;
            return 0;
        }

        public static bool Unlocked(GameState s, AbilityDef a) { return a != null && Level(s, a.Style) >= a.Proficiency; }

        /// <summary>The switched-on ability ids of a style, in rotation order (as saved).</summary>
        public static List<string> RotationIds(GameState s, string style)
        {
            List<string> list;
            if (!s.Rotation.TryGetValue(style, out list)) s.Rotation[style] = list = new List<string>();
            return list;
        }

        public static bool IsOn(GameState s, AbilityDef a) { return a != null && RotationIds(s, a.Style).Contains(a.Id); }

        /// <summary>The style's rotation as it fights: switched-on, unlocked abilities in order, as many as it has slots.</summary>
        public static List<AbilityDef> Rotation(GameContent c, GameState s, string style)
        {
            var list = new List<AbilityDef>();
            Rotation(c, s, style, list);
            return list;
        }

        /// <summary><see cref="Rotation(GameContent, GameState, string)"/> into a reused list (the fight asks every swing).</summary>
        public static void Rotation(GameContent c, GameState s, string style, List<AbilityDef> into)
        {
            into.Clear();
            List<string> ids;
            if (style == null || !s.Rotation.TryGetValue(style, out ids)) return;
            int slots = Slots(s, style);
            foreach (var id in ids)
            {
                if (into.Count >= slots) break;
                var a = c.Ability(id);
                if (a != null && a.Style == style && Unlocked(s, a)) into.Add(a);
            }
        }

        /// <summary>Null if the ability can be switched on, else why not.</summary>
        public static string CanSwitchOn(GameContent c, GameState s, AbilityDef a)
        {
            if (a == null) return "Unknown ability";
            if (!Unlocked(s, a)) return "Needs " + c.Skill(a.Style).Name + " proficiency " + a.Proficiency;
            if (IsOn(s, a)) return null;
            int lvl = Level(s, a.Style);
            if (Rotation(c, s, a.Style).Count >= Slots(lvl))
            {
                int next = NextSlotLevel(lvl);
                return "Your rotation is full: switch one off" + (next > 0 ? ", or reach proficiency " + next + " for another slot" : "");
            }
            return null;
        }

        /// <summary>Share of the enemy's attacks a stun or ward in the rotation skips (one per cooldown, a ward per hit it
        /// absorbs; at most half).</summary>
        public static double SkipShare(GameContent c, GameState s, string style, double swingSeconds, double enemySeconds)
        {
            double skip = 0;
            foreach (var a in Rotation(c, s, style))
                if (a.Kind == AbilityKind.Stun || a.Kind == AbilityKind.Shield)
                    skip += (a.Kind == AbilityKind.Shield ? a.Hits : 1) * enemySeconds / Math.Max(swingSeconds, a.Cooldown);
            return Math.Min(0.5, skip);
        }

        /// <summary>Rough extra damage per second the rotation adds, as a share of plain attacks (+0.31 = +31%), for
        /// the Combat panel. Each ability fires once per cooldown (at most once a swing); Riposte and Execute count half.</summary>
        public static double DamageBonus(GameContent c, GameState s, string style, double swingSeconds)
        {
            if (swingSeconds <= 0) return 0;
            double extra = 0;
            foreach (var a in Rotation(c, s, style))
            {
                double perUse;
                switch (a.Kind)
                {
                    case AbilityKind.Strike: perUse = a.Power - 1; break;
                    case AbilityKind.Flurry: perUse = a.Power * a.Hits - 1; break;
                    case AbilityKind.Bleed: perUse = a.Power * 2; break; // bleed is a share of max hit: twice an average hit
                    case AbilityKind.Riposte: perUse = a.Power / 2; break;
                    case AbilityKind.Execute: perUse = (a.Power - 1) / 2; break;
                    case AbilityKind.BattleCry: perUse = a.Power * 2 * Math.Min(a.Duration, a.Cooldown) / swingSeconds; break;
                    case AbilityKind.SureHit: case AbilityKind.Drain: perUse = a.Power - 1; break;
                    case AbilityKind.Mark: perUse = a.Power * Math.Min(a.Duration, a.Cooldown) / swingSeconds - 1; break; // no attack of its own
                    case AbilityKind.Haste: perUse = a.Power * a.Hits; break; // swings gained
                    default: perUse = 0; break;
                }
                extra += perUse * swingSeconds / Math.Max(swingSeconds, a.Cooldown);
            }
            return extra;
        }
    }
}
