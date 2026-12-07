using System;

namespace Rovlem
{
    /// <summary>The player's HP outside one fight: shared by combat and thieving (getting caught hurts).</summary>
    public static class PlayerHealth
    {
        public static double Max(GameState s) { return CombatFormulas.PlayerMaxHp(s.Level(SkillIds.Hitpoints)); }

        /// <summary>HP now (a stored negative means full).</summary>
        public static double Current(GameState s) { return s.PlayerHp < 0 ? Max(s) : s.PlayerHp; }

        /// <summary>Below the share of max HP the UI warns at.</summary>
        public static bool IsLow(GameState s) { return Current(s) < Max(s) * LowFraction; }
        public const double LowFraction = 0.3;

        /// <summary>A fresh profile (or one revived) starts at full HP.</summary>
        public static void Ensure(GameState s) { if (s.PlayerHp < 0) s.PlayerHp = Max(s); }

        public static void Regen(GameState s, double seconds)
        {
            Ensure(s);
            double max = Max(s);
            if (s.PlayerHp < max) s.PlayerHp = Math.Min(max, s.PlayerHp + max * GameRules.HpRegenPerSecond * seconds);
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
            }
        }
    }
}
