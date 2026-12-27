using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The fold animation (the owner's pick, "gold sweep"), used by the skill panel's node groups (<see cref="Swap"/> from one to another), node cards,
    /// Needs boxes and loot tables, the foreman bar (<see cref="Morph"/>), the farm field and pens, the Devotion shrine and altar, the Statistics and Settings folds, the bank card's sections, the shop's groups and sections, and Combat's drawers: toggling "open" slides the body's height between 0 and its content, eased out over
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
                UiSound.Fold(open);
            });
        }

        /// <summary>For a box whose whole layout changes when it opens (the foreman bar: one line closed, picks and a
        /// wider column open): clicking any of <paramref name="heads"/> toggles "open" through <see cref="Morph"/>.</summary>
        public static void BindMorph(VisualElement box, string key, bool defaultOpen, params VisualElement[] heads)
        {
            box.EnableInClassList("open", Settings.IsOpen(key, defaultOpen));
            foreach (var head in heads)
                Ui.OnClick(head, e =>
                {
                    bool open = !box.ClassListContains("open");
                    System.Action change = () => box.EnableInClassList("open", open);
                    Morph(box, change);
                    Settings.SetOpen(key, open);
                    UiSound.Fold(open);
                });
        }

        /// <summary>Opens or closes <paramref name="box"/>, animated when it is on screen.</summary>
        public static void Set(VisualElement box, VisualElement body, bool open, float seconds = Seconds)
        {
            if (box.ClassListContains("open") == open) return;
            int run = ++nextRun;
            runs[body] = run;
            bool onScreen = box.panel != null && box.layout.width > 0 && !Settings.ReduceMotion;
            float from = body.layout.height; // where it is now (mid-fold or open); 0 when closed
            body.style.opacity = new StyleFloat(StyleKeyword.Null); // a Swap it takes over may have left it dim
            box.EnableInClassList("open", open);
            if (!onScreen) { End(box, body, run, false); return; }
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
                    Tween(box, body, run, start, body.layout.height, false, seconds);
                };
                body.RegisterCallback(measure);
            }
            else
            {
                box.AddToClassList("folding");
                Tween(box, body, run, from, 0f, false, seconds);
            }
        }

        /// <summary>Shuts <paramref name="was"/> and opens <paramref name="now"/> in its place (a skill's groups, one open at a
        /// time): the page swaps at once, so it doesn't jump, and the new body fades up from dim.</summary>
        public static void Swap(VisualElement was, VisualElement wasBody, VisualElement now, VisualElement nowBody)
        {
            Snap(was, wasBody, false);
            int run = Snap(now, nowBody, true);
            if (now.panel == null || Settings.ReduceMotion) return;
            float t0 = Time.unscaledTime;
            bool done = false;
            nowBody.style.opacity = 0.35f;
            runs[nowBody] = run;
            nowBody.schedule.Execute(() =>
            {
                if (done) return;
                float k = Mathf.Clamp01((Time.unscaledTime - t0) / Seconds);
                done = k >= 1 || !Current(nowBody, run);
                if (!done) nowBody.style.opacity = 0.35f + 0.65f * Motion.EaseOut(k);
                else if (Current(nowBody, run)) End(now, nowBody, run, true);
            }).Every(0).Until(() => done);
        }

        /// <summary>Opens or closes at once, ending any run it was on.</summary>
        static int Snap(VisualElement box, VisualElement body, bool open)
        {
            int run = ++nextRun;
            runs[body] = run;
            box.EnableInClassList("open", open);
            End(box, body, run, true);
            return run;
        }

        /// <summary>A card that changes its own layout (a node card folding to one row): <paramref name="change"/>
        /// swaps the layout at once, then the card's height runs from the old size to the new one while its content
        /// fades up from dim, so the swap reads as one fold rather than a snap.</summary>
        public static void Morph(VisualElement el, System.Action change)
        {
            int run = ++nextRun;
            runs[el] = run;
            bool onScreen = el.panel != null && el.layout.width > 0 && !Settings.ReduceMotion;
            float from = el.layout.height;
            change();
            el.style.height = StyleKeyword.Null;
            if (!onScreen) { End(el, el, run, true); return; }
            EventCallback<GeometryChangedEvent> measure = null;
            measure = e =>
            {
                el.UnregisterCallback(measure);
                if (!Current(el, run)) return;
                Tween(el, el, run, from, el.layout.height, true, Seconds);
            };
            el.RegisterCallback(measure);
        }

        static bool Current(VisualElement body, int run) { int r; return runs.TryGetValue(body, out r) && r == run; }

        static void Tween(VisualElement box, VisualElement body, int run, float from, float to, bool fade, float seconds)
        {
            body.style.height = from;
            if (fade) body.style.opacity = 0.35f;
            body.AddToClassList("fold-running"); // clips the cards only while it moves (tags and hovers may jut out)
            float t0 = Time.unscaledTime;
            bool done = false;
            body.schedule.Execute(() =>
            {
                if (done) return;
                if (!Current(body, run)) { done = true; return; }
                float k = Mathf.Clamp01((Time.unscaledTime - t0) / seconds);
                float eased = Motion.EaseOut(k);
                body.style.height = from + (to - from) * eased;
                if (fade) body.style.opacity = 0.35f + 0.65f * eased;
                if (k >= 1) { done = true; End(box, body, run, fade); }
            }).Every(0).Until(() => done);
        }

        /// <summary>The resting state: auto height, and a closed body hidden by USS again.</summary>
        static void End(VisualElement box, VisualElement body, int run, bool fade)
        {
            if (!Current(body, run)) return;
            runs.Remove(body);
            box.RemoveFromClassList("folding");
            body.RemoveFromClassList("fold-running");
            body.style.height = StyleKeyword.Null;
            if (fade) body.style.opacity = new StyleFloat(StyleKeyword.Null); // back to the USS value
        }
    }
}
