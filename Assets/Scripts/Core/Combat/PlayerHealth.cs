using System;
using Lemrov.Util;

namespace Lemrov
{
    /// <summary>
    /// The player's HP outside one fight. Combat only: thieving uses <see cref="PlayerStature"/>. Hitpoints' Survival
    /// tree (<see cref="Talents.Survival"/>) changes max HP, damage taken, food and the auto-eat lines here.
    /// There is no natural HP regen: food (auto-eat) and regen potions heal.
    /// </summary>
    public static class PlayerHealth
    {
        public static double Max(GameContent c, GameState s)
        {
            return CombatFormulas.PlayerMaxHp(s.Level(SkillIds.Hitpoints)) * (1 + Talents.Survival(c, s, TalentEffect.MaxHp));
        }

        /// <summary>HP now (a stored negative means full).</summary>
        public static double Current(GameContent c, GameState s) { return s.PlayerHp < 0 ? Max(c, s) : s.PlayerHp; }

        /// <summary>HP as the UI shows it: rounded up, so it never reads 0 while you're still standing.</summary>
        public static long Shown(GameContent c, GameState s) { return (long)Math.Ceiling(Current(c, s)); }

        /// <summary>Below the share of max HP the UI warns at.</summary>
        public static bool IsLow(GameContent c, GameState s) { return Current(c, s) < Max(c, s) * LowFraction; }
        public const double LowFraction = 0.3;

        /// <summary>A fresh profile (or one revived) starts at full HP.</summary>
        public static void Ensure(GameContent c, GameState s) { if (s.PlayerHp < 0) s.PlayerHp = Max(c, s); }

        /// <summary>Take damage. HP stops at 0: a negative value means "full", so it must never go below.</summary>
        public static void Hurt(GameContent c, GameState s, double damage)
        {
            Ensure(c, s);
            s.PlayerHp = Math.Max(0, s.PlayerHp - damage);
        }

        /// <summary>Share of a hit you take after Hardy, gear that shelters you, and Last Stand while under <see cref="GameRules.LastStandFraction"/>
        /// of max HP (at most <see cref="GameRules.MaxDamageCut"/> off).</summary>
        public static double DamageTaken(GameContent c, GameState s)
        {
            double cut = SteadyCut(c, s);
            if (Current(c, s) < Max(c, s) * GameRules.LastStandFraction) cut += Talents.Survival(c, s, TalentEffect.LastStand);
            return 1 - Math.Min(GameRules.MaxDamageCut, cut);
        }

        static double SteadyCut(GameContent c, GameState s) { return Talents.Survival(c, s, TalentEffect.Toughness) + GearEffects.Of(c, s, GearEffect.Shelter); }

        /// <summary>Share of a hit you take on average from full HP (Hardy and gear, no Last Stand), for the fight forecasts.</summary>
        public static double DamageTakenSteady(GameContent c, GameState s)
        {
            return 1 - Math.Min(GameRules.MaxDamageCut, SteadyCut(c, s));
        }

        /// <summary>HP one bite of this food heals (Hearty Appetite and the fighting style's food talent).</summary>
        public static double FoodHeal(GameContent c, GameState s, ItemDef food)
        {
            return food == null ? 0 : food.Heal * (1 + FoodHealBonus(c, s));
        }

        /// <summary>Extra food healing: Hearty Appetite plus the style's own (Second Wind, Field Dressing, Meditation).</summary>
        public static double FoodHealBonus(GameContent c, GameState s)
        {
            return Talents.Survival(c, s, TalentEffect.FoodHeal) + Talents.Bonus(c, s, CombatStyle.Of(c, s), TalentEffect.FoodHeal);
        }

        /// <summary>HP a food item in the bank is worth on average, the bites Light Eater saves included.</summary>
        public static double FoodValue(GameContent c, GameState s, ItemDef food)
        {
            return FoodHeal(c, s, food) / (1 - Math.Min(0.9, Talents.Survival(c, s, TalentEffect.LightEater)));
        }

        /// <summary>The auto-eat line as a share of max HP (Watchful raises it).</summary>
        public static double AutoEatAt(GameContent c, GameState s)
        {
            return Math.Min(GameRules.MaxAutoEatThreshold, GameRules.AutoEatThreshold + Talents.Survival(c, s, TalentEffect.AutoEat));
        }

        /// <summary>The after-kill eat line as a share of max HP (Steady Breath), or 0 without it.</summary>
        public static double RestEatAt(GameContent c, GameState s)
        {
            double more = Talents.Survival(c, s, TalentEffect.RestEat);
            return more > 0 ? Math.Min(GameRules.MaxRestEatThreshold, AutoEatAt(c, s) + more) : 0;
        }

        /// <summary>HP regained a second while fighting: only from a regen potion (share of max HP a second).</summary>
        public static double RegenPerSecond(GameContent c, GameState s)
        {
            return Max(c, s) * Potions.Bonus(c, s, PotionEffect.Regen);
        }

        /// <summary>The stun at 0 Stature (Shake It Off takes seconds off).</summary>
        public static double KnockoutSeconds(GameContent c, GameState s)
        {
            return Math.Max(GameRules.MinKnockoutSeconds, GameRules.KnockoutStunSeconds - Talents.Survival(c, s, TalentEffect.Knockout));
        }

        /// <summary>HP hit 0: refill, count it, and stop the action with a message for the player.</summary>
        public static void KnockOut(Game game, string stat, string message)
        {
            var st = game.State;
            st.PlayerHp = Max(game.Content, st);
            st.Stats.Add(stat, 1);
            game.StopAction(message);
        }

        /// <summary>Regenerate <paramref name="perSecond"/> HP a second over <paramref name="seconds"/> (a regen potion).</summary>
        public static void Regen(GameContent c, GameState s, double perSecond, double seconds)
        {
            if (perSecond <= 0) return;
            Ensure(c, s);
            double max = Max(c, s);
            if (s.PlayerHp < max) s.PlayerHp = Math.Min(max, s.PlayerHp + perSecond * seconds);
        }

        /// <summary>Eat one of the chosen food now (the Combat panel's Eat button). A fight allows it
        /// <see cref="GameRules.ManualEatSeconds"/> after the last bite. Null if eaten, else why not.</summary>
        public static string EatOne(Game game)
        {
            var st = game.State;
            var food = game.Content.Item(st.FoodItemId);
            if (food == null || food.Heal <= 0) return "Choose a food first";
            if (Current(game.Content, st) >= Max(game.Content, st)) return "You're at full HP";
            if (st.Bank.Count(food.Id) <= 0) return "No " + food.Name + " left";
            var fight = game.CurrentAction as CombatAction;
            if (fight != null && fight.ManualEatCooldownLeft > 0) return "Still eating: " + Format.Seconds(fight.ManualEatCooldownLeft);
            Bite(game, food);
            if (fight != null) fight.Ate();
            return null;
        }

        /// <summary>One bite of the chosen food if below the auto-eat line. True if eaten. In a fight it waits
        /// <see cref="GameRules.EatSeconds"/> after the last bite (<see cref="CombatAction"/> keeps the wait).</summary>
        public static bool AutoEat(Game game)
        {
            var c = game.Content;
            var st = game.State;
            var food = c.Item(st.FoodItemId);
            if (food == null || food.Heal <= 0) return false;
            double line = Max(c, st) * AutoEatAt(c, st);
            if (!(st.PlayerHp > 0 && st.PlayerHp < line && st.Bank.Count(food.Id) > 0)) return false;
            Bite(game, food);
            return true;
        }

        /// <summary>Steady Breath: after a kill, one bite if under <see cref="RestEatAt"/>, but only a whole bite (none
        /// that would heal past max HP). True if eaten.</summary>
        public static bool RestEat(Game game)
        {
            var c = game.Content;
            var st = game.State;
            var food = c.Item(st.FoodItemId);
            double at = RestEatAt(c, st);
            if (food == null || food.Heal <= 0 || at <= 0) return false;
            Ensure(c, st);
            double max = Max(c, st), line = max * at;
            if (!(st.PlayerHp > 0 && st.PlayerHp < line && st.PlayerHp + FoodHeal(c, st, food) <= max && st.Bank.Count(food.Id) > 0)) return false;
            Bite(game, food);
            return true;
        }

        /// <summary>One bite: heal (Hearty Appetite), and use up the food unless Light Eater saves it.</summary>
        static void Bite(Game game, ItemDef food)
        {
            var c = game.Content;
            var st = game.State;
            double light = Talents.Survival(c, st, TalentEffect.LightEater);
            if (!(light > 0 && game.Rng.NextDouble() < light)) st.Bank.TryRemove(food.Id, 1);
            else st.Stats.Add(Stat.FoodSaved, 1);
            Ensure(c, st);
            double before = st.PlayerHp;
            st.PlayerHp = Math.Min(Max(c, st), st.PlayerHp + FoodHeal(c, st, food));
            st.Stats.Add(Stat.FoodEaten, 1);
            st.Stats.Add(Stat.HpHealed, st.PlayerHp - before);
            game.RaiseFoodEaten(food);
        }
    }
}
