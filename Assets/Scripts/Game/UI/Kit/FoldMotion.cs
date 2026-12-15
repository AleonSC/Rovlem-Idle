using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The fold animation (the owner's pick, "gold sweep"), used by the skill panel's node groups, the farm field and the
    /// shop's groups and sections: toggling "open" slides the body's height between 0 and its content, eased out over
    /// <see cref="Seconds"/>, while USS sweeps the header's gold line out (.node-group-rule, the shop group's
    /// .banner-section-line). UI Toolkit can't transition to an auto height, so the body runs on a px height measured
    /// from layout and goes back to auto when done. USS must keep the body shown while its box has "folding" (closing).
    /// </summary>
    public static class FoldMotion
    {
        /// <summary>How long a fold takes; matches the rule's transition-duration in skills.uss.</summary>
        public const float Seconds = 0.22f;

        /// <summary>Which run each body is on, so a click mid-fold takes over from the running one.</summary>
        static readonly Dictionary<VisualElement, int> runs = new Dictionary<VisualElement, int>();
        static int nextRun;

        /// <summary>Like <see cref="Ui.Fold"/>, but clicking <paramref name="head"/> animates <paramref name="body"/>.</summary>
        public static void Bind(VisualElement box, VisualElement head, VisualElement body, string key, bool defaultOpen = false)
        {
            body.AddToClassList("fold-motion");
            box.EnableInClassList("open", Settings.IsOpen(key, defaultOpen));
            Ui.OnClick(head, e =>
            {
                bool open = !box.ClassListContains("open");
                Set(box, body, open);
                Settings.SetOpen(key, open);
            });
        }

        /// <summary>Opens or closes <paramref name="box"/>, animated when it is on screen.</summary>
        public static void Set(VisualElement box, VisualElement body, bool open)
        {
            if (box.ClassListContains("open") == open) return;
            int run = ++nextRun;
            runs[body] = run;
            bool onScreen = box.panel != null && box.layout.width > 0;
            float from = body.layout.height; // where it is now (mid-fold or open); 0 when closed
            box.EnableInClassList("open", open);
            if (!onScreen) { End(box, body, run); return; }
            if (open)
            {
                // Measure at full (auto) height in the layout pass, then start from where it was before the paint.
                float start = box.ClassListContains("folding") ? from : 0f;
                box.RemoveFromClassList("folding");
                body.style.height = StyleKeyword.Null;
                EventCallback<GeometryChangedEvent> measure = null;
                measure = e =>
                {
                    body.UnregisterCallback(measure);
                    if (!Current(body, run)) return;
                    Tween(box, body, run, start, body.layout.height);
                };
                body.RegisterCallback(measure);
            }
            else
            {
                box.AddToClassList("folding");
                Tween(box, body, run, from, 0f);
            }
        }

        static bool Current(VisualElement body, int run) { int r; return runs.TryGetValue(body, out r) && r == run; }

        static void Tween(VisualElement box, VisualElement body, int run, float from, float to)
        {
            body.style.height = from;
            body.AddToClassList("fold-running"); // clips the cards only while it moves (tags and hovers may jut out)
            float t0 = Time.unscaledTime;
            bool done = false;
            body.schedule.Execute(() =>
            {
                if (done) return;
                if (!Current(body, run)) { done = true; return; }
                float k = Mathf.Clamp01((Time.unscaledTime - t0) / Seconds);
                body.style.height = from + (to - from) * Motion.EaseOut(k);
                if (k >= 1) { done = true; End(box, body, run); }
            }).Every(0).Until(() => done);
        }

        /// <summary>The resting state: auto height, and a closed body hidden by USS again.</summary>
        static void End(VisualElement box, VisualElement body, int run)
        {
            if (!Current(body, run)) return;
            runs.Remove(body);
            box.RemoveFromClassList("folding");
            body.RemoveFromClassList("fold-running");
            body.style.height = StyleKeyword.Null;
        }
    }
}
