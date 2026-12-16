using System;

namespace Lemrov
{
    /// <summary>The player's HP outside one fight. Combat only: thieving uses <see cref="PlayerStature"/>.</summary>
    public static class PlayerHealth
    {
        public static double Max(GameState s) { return CombatFormulas.PlayerMaxHp(s.Level(SkillIds.Hitpoints)); }

        /// <summary>HP now (a stored negative means full).</summary>
        public static double Current(GameState s) { return s.PlayerHp < 0 ? Max(s) : s.PlayerHp; }

        /// <summary>HP as the UI shows it: rounded up, so it never reads 0 while you're still standing.</summary>
        public static long Shown(GameState s) { return (long)Math.Ceiling(Current(s)); }

        /// <summary>Below the share of max HP the UI warns at.</summary>
        public static bool IsLow(GameState s) { return Current(s) < Max(s) * LowFraction; }
        public const double LowFraction = 0.3;

        /// <summary>A fresh profile (or one revived) starts at full HP.</summary>
        public static void Ensure(GameState s) { if (s.PlayerHp < 0) s.PlayerHp = Max(s); }

        /// <summary>Take damage. HP stops at 0: a negative value means "full", so it must never go below.</summary>
        public static void Hurt(GameState s, double damage)
        {
            Ensure(s);
            s.PlayerHp = Math.Max(0, s.PlayerHp - damage);
        }

        /// <summary>HP hit 0: refill, count it, and stop the action with a message for the player.</summary>
        public static void KnockOut(Game game, string stat, string message)
        {
            var st = game.State;
            st.PlayerHp = Max(st);
            st.Stats.Add(stat, 1);
            game.StopAction(message);
        }

        public static void Regen(GameState s, double seconds)
        {
            Ensure(s);
            double max = Max(s);
            if (s.PlayerHp < max) s.PlayerHp = Math.Min(max, s.PlayerHp + max * GameRules.HpRegenPerSecond * seconds);
        }

        /// <summary>Eat one of the chosen food now (the Combat panel's Eat button). Null if eaten, else why not.</summary>
        public static string EatOne(Game game)
        {
            var st = game.State;
            var food = game.Content.Item(st.FoodItemId);
            if (food == null || food.Heal <= 0) return "Choose a food first";
            double max = Max(st);
            if (Current(st) >= max) return "You're at full HP";
            if (!st.Bank.TryRemove(food.Id, 1)) return "No " + food.Name + " left";
            Ensure(st);
            double before = st.PlayerHp;
            st.PlayerHp = Math.Min(max, st.PlayerHp + food.Heal);
            st.Stats.Add(Stat.FoodEaten, 1);
            st.Stats.Add(Stat.HpHealed, st.PlayerHp - before);
            game.RaiseFoodEaten(food);
            return null;
        }

        /// <summary>Eat the chosen food while below the auto-eat threshold.</summary>
        public static void AutoEat(Game game)
        {
            var st = game.State;
            var food = game.Content.Item(st.FoodItemId);
            if (food == null || food.Heal <= 0) return;
            double max = Max(st);
            while (st.PlayerHp > 0 && st.PlayerHp < max * GameRules.AutoEatThreshold && st.Bank.TryRemove(food.Id, 1))
            {
                double before = st.PlayerHp;
                st.PlayerHp = Math.Min(max, st.PlayerHp + food.Heal);
                st.Stats.Add(Stat.FoodEaten, 1);
                st.Stats.Add(Stat.HpHealed, st.PlayerHp - before);
                game.RaiseFoodEaten(food);
            }
        }
    }
}
