using System;

namespace Lemrov
{
    /// <summary>
    /// Stature: the player's composure while thieving, a second bar beside HP. Getting caught knocks it down; at 0
    /// you're knocked out (a long stun, then it refills). Teas (<see cref="ItemDef.Stature"/>) restore it.
    /// Thieving only for now; built so combat can hit it later.
    /// </summary>
    public static class PlayerStature
    {
        public static double Max(GameState s) { return GameRules.StatureBase + GameRules.StaturePerThievingLevel * s.Level("thieving"); }

        /// <summary>Stature now (a stored negative means full).</summary>
        public static double Current(GameState s) { return s.PlayerStature < 0 ? Max(s) : s.PlayerStature; }

        /// <summary>Rounded up, so it never reads 0 while you're still standing.</summary>
        public static long Shown(GameState s) { return (long)Math.Ceiling(Current(s)); }

        public static bool IsLow(GameState s) { return Current(s) < Max(s) * PlayerHealth.LowFraction; }

        public static void Ensure(GameState s) { if (s.PlayerStature < 0) s.PlayerStature = Max(s); }

        /// <summary>Lose Stature. Stops at 0: a negative value means "full", so it must never go below.</summary>
        public static void Hurt(GameState s, double damage)
        {
            Ensure(s);
            s.PlayerStature = Math.Max(0, s.PlayerStature - damage);
        }

        public static void Refill(GameState s) { s.PlayerStature = Max(s); }

        public static void Regen(GameState s, double seconds)
        {
            Ensure(s);
            double max = Max(s);
            if (s.PlayerStature < max) s.PlayerStature = Math.Min(max, s.PlayerStature + max * GameRules.StatureRegenPerSecond * seconds);
        }

        // ---- Workers: each has their own hidden Stature (same max and regen as yours; they drink no tea). ----

        /// <summary>Worker w's Stature now (w = 0 for the first worker).</summary>
        public static double WorkerCurrent(GameState s, int w)
        {
            return w < s.WorkerStature.Count && s.WorkerStature[w] >= 0 ? s.WorkerStature[w] : Max(s);
        }

        /// <summary>Worker w was caught: they lose their own Stature, not yours. Stops at 0.</summary>
        public static void HurtWorker(GameState s, int w, double damage)
        {
            while (s.WorkerStature.Count <= w) s.WorkerStature.Add(-1);
            s.WorkerStature[w] = Math.Max(0, WorkerCurrent(s, w) - damage);
        }

        public static void RefillWorker(GameState s, int w) { if (w < s.WorkerStature.Count) s.WorkerStature[w] = -1; }

        /// <summary>Workers' Stature regenerates at your rate while thieving; a full one goes back to "full" (-1).</summary>
        public static void RegenWorkers(GameState s, double seconds)
        {
            double max = Max(s);
            for (int w = 0; w < s.WorkerStature.Count; w++)
            {
                if (s.WorkerStature[w] < 0) continue;
                double v = s.WorkerStature[w] + max * GameRules.StatureRegenPerSecond * seconds;
                s.WorkerStature[w] = v >= max ? -1 : v;
            }
        }

        /// <summary>Drink the chosen tea while below <see cref="GameRules.TeaThreshold"/>.</summary>
        public static void AutoDrink(Game game)
        {
            var st = game.State;
            var tea = game.Content.Item(st.TeaItemId);
            if (tea == null || tea.Stature <= 0) return;
            double max = Max(st);
            while (st.PlayerStature > 0 && st.PlayerStature < max * GameRules.TeaThreshold && st.Bank.TryRemove(tea.Id, 1))
            {
                double before = st.PlayerStature;
                st.PlayerStature = Math.Min(max, st.PlayerStature + tea.Stature);
                st.Stats.Add(Stat.TeaDrunk, 1);
                st.Stats.Add(Stat.StatureRestored, st.PlayerStature - before);
                game.RaiseFoodEaten(tea);
            }
        }
    }
}
