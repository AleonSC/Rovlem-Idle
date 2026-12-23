using System;

namespace Lemrov
{
    /// <summary>
    /// A place that gets quicker the longer you stay (<see cref="NodeDef.Settles"/>: the Wild Hive, whose bees calm down).
    /// Each full minute of one unbroken stretch there makes it <see cref="GameRules.SettlePerMinute"/> faster, up to
    /// <see cref="GameRules.SettleMax"/>. Leaving, even for a moment, starts it over. The stretch lives on the action
    /// (<see cref="SkillAction.Stayed"/>) and in its save, so it goes on while you're away. A foreman gets none of it.
    /// </summary>
    public static class Settling
    {
        const double Minute = 60;

        /// <summary>Whole minutes stayed that count, up to the one that reaches the most.</summary>
        static int Minutes(double stayed)
        {
            // The slack is for the live game's many small ticks, whose sum can fall a hair short of the minute.
            return Math.Min(MaxMinutes, (int)Math.Floor(stayed / Minute + 1e-9));
        }

        /// <summary>Minutes it takes to be fully settled in.</summary>
        public static int MaxMinutes { get { return (int)Math.Ceiling(GameRules.SettleMax / GameRules.SettlePerMinute - 1e-9); } }

        /// <summary>"5% faster every minute you stay, up to 25%".</summary>
        public static string Describe()
        {
            return Util.Format.Percent(GameRules.SettlePerMinute) + " faster every minute you stay, up to " + Util.Format.Percent(GameRules.SettleMax);
        }

        /// <summary>Extra speed after this many seconds there (0.10 = 10% faster).</summary>
        public static double Bonus(double stayed) { return Math.Min(GameRules.SettleMax, Minutes(stayed) * GameRules.SettlePerMinute); }

        /// <summary>Seconds until it next gets faster; infinity once fully settled in.</summary>
        public static double SecondsToNext(double stayed)
        {
            int m = Minutes(stayed);
            return m >= MaxMinutes ? double.PositiveInfinity : (m + 1) * Minute - stayed;
        }
    }
}
