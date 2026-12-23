using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>First Day's trail: a picture per step from sunrise to moonrise (TutorialStep.Icon). Done ones are dimmed with
    /// a green ◆, the one you're on is bigger with a gold edge and glow, later ones grey.</summary>
    public static class TutorialTrail
    {
        /// <summary><paramref name="current"/>: the step you're on; -1: none yet, every picture lit (Hale's offer).</summary>
        public static VisualElement Build(TutorialDef def, int current)
        {
            var trail = Ui.Div("row", "fd-trail");
            trail.Add(Art.Sprite(Art.Load("FirstDay", "sun"), 0, "Dawn", "fd-orb"));
            for (int i = 0; i < def.Steps.Count; i++)
            {
                var st = def.Steps[i];
                if (i > 0)
                {
                    var link = Ui.Div("fd-link");
                    link.EnableInClassList("done", i <= current);
                    trail.Add(link);
                }
                var stop = Ui.Div("fd-stop");
                stop.EnableInClassList("all", current < 0);
                stop.EnableInClassList("done", i < current);
                stop.EnableInClassList("now", i == current);
                stop.EnableInClassList("later", current >= 0 && i > current);
                if (i == current)
                {
                    var glow = Ui.Div("fd-stop-glow");
                    glow.pickingMode = PickingMode.Ignore;
                    stop.Add(glow);
                }
                int cut = st.Icon.IndexOf('/');
                stop.Add(Art.Sprite(Art.Load(st.Icon.Substring(0, cut), st.Icon.Substring(cut + 1)), 0, st.Objective, "fd-stop-icon"));
                if (i < current) stop.Add(Ui.Div("fd-stop-gem"));
                HoverCard.Hint(stop, (i + 1) + " of " + def.Steps.Count + ": " + st.Objective);
                trail.Add(stop);
            }
            trail.Add(Art.Sprite(Art.Load("FirstDay", "moon"), 0, "Night", "fd-orb"));
            return trail;
        }
    }
}
