namespace Rovlem
{
    /// <summary>Something the player is doing over time: a skill node or a fight.</summary>
    public abstract class GameAction
    {
        protected readonly Game Game;
        protected GameAction(Game game) { Game = game; }

        /// <summary>Short text for UI and offline reports ("Woodcutting: Oak Tree").</summary>
        public abstract string Describe { get; }
        /// <summary>0..1 through the current action/attack, for progress bars and animation timing.</summary>
        public abstract double Progress01 { get; }
        /// <summary>
        /// Advance by dt seconds. Returns the seconds it did not use because the action ended part-way
        /// (0 while it keeps running), so the queue can hand them to the next step.
        /// </summary>
        public abstract double Tick(double dt);
        /// <summary>Active play hook: speed up the current action.</summary>
        public abstract void ActiveClick();
        public abstract ActionSave Capture();
    }
}
