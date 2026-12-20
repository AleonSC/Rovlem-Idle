using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>One stop on the UI tour: what it lights up (the Unity layer finds it by <see cref="Target"/>) and Hale's line.</summary>
    public sealed class UiTourStep
    {
        public readonly string Target;
        public readonly string Text;
        public UiTourStep(string target, string text) { Target = target; Text = text; }
    }

    /// <summary>
    /// The UI tour: a few quick stops Foreman Hale offers once First Day is over (finished, skipped or declined),
    /// and Settings → General replays any time. The offer is due once: ending First Day puts
    /// <see cref="Pending"/> in the tutorial's saved set of shown tips, and making the offer takes it out (so no new
    /// save field; old saves never get it).
    /// </summary>
    public static class UiTour
    {
        /// <summary>Kept in <see cref="TutorialState.TipsSeen"/> while the offer waits.</summary>
        public const string Pending = "ui_tour_pending";

        // What each stop lights up.
        public const string Scene = "scene";
        public const string Nodes = "nodes";
        public const string Click = "click";

        public const string OfferText = "Want a tour? I'll make it quick, I promise.";

        public static readonly List<UiTourStep> Steps = new List<UiTourStep>
        {
            new UiTourStep(Scene, "This animation bar. Character do thing here."),
            new UiTourStep(Nodes, "These are nodes. Player click to do thing."),
            new UiTourStep(Click, "Player click to speed up node tasks."),
        };

        /// <summary>First Day is over and the offer hasn't been made yet.</summary>
        public static bool OfferDue(GameState s) { return s.Tutorial.Done && s.Tutorial.TipsSeen.Contains(Pending); }

        /// <summary>The offer was made (taken or not): it isn't made again.</summary>
        public static void Offered(GameState s) { s.Tutorial.TipsSeen.Remove(Pending); }

        /// <summary>First Day is over (finished or skipped): queue the offer.</summary>
        internal static void Queue(GameState s) { s.Tutorial.TipsSeen.Add(Pending); }
    }
}
