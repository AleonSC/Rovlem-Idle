using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The fold animation (the owner's pick, "gold sweep"), used by the skill panel's node groups and node cards
    /// Needs boxes and loot tables, the foreman bar (<see cref="Morph"/>), the rank side-tab (<see cref="MorphWide"/>), the farm field and pens, the Devotion shrine and altar, the Statistics and Settings folds, and the shop's groups and sections: toggling "open" slides the body's height between 0 and its content, eased out over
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

        /// <summary>For a box whose whole layout changes when it opens (the foreman bar: one line closed, picks and a
        /// wider column open): clicking any of <paramref name="heads"/> toggles "open" through <see cref="Morph"/>.</summary>
        public static void BindMorph(VisualElement box, string key, bool defaultOpen, params VisualElement[] heads)
        {
            BindMorph(box, key, defaultOpen, false, heads);
        }

        /// <param name="wide">True: the box folds sideways (the rank side-tab), so its width runs, not its height.</param>
        public static void BindMorph(VisualElement box, string key, bool defaultOpen, bool wide, params VisualElement[] heads)
        {
            box.EnableInClassList("open", Settings.IsOpen(key, defaultOpen));
            foreach (var head in heads)
                Ui.OnClick(head, e =>
                {
                    bool open = !box.ClassListContains("open");
                    System.Action change = () => box.EnableInClassList("open", open);
                    if (wide) MorphWide(box, change); else Morph(box, change);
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
                    Tween(box, body, run, start, body.layout.height, false);
                };
                body.RegisterCallback(measure);
            }
            else
            {
                box.AddToClassList("folding");
                Tween(box, body, run, from, 0f, false);
            }
        }

        /// <summary>A card that changes its own layout (a node card folding to one row): <paramref name="change"/>
        /// swaps the layout at once, then the card's height runs from the old size to the new one while its content
        /// fades up from dim, so the swap reads as one fold rather than a snap.</summary>
        public static void Morph(VisualElement el, System.Action change)
        {
            int run = ++nextRun;
            runs[el] = run;
            bool onScreen = el.panel != null && el.layout.width > 0;
            float from = el.layout.height;
            change();
            el.style.height = StyleKeyword.Null;
            if (!onScreen) { End(el, el, run, true); return; }
            EventCallback<GeometryChangedEvent> measure = null;
            measure = e =>
            {
                el.UnregisterCallback(measure);
                if (!Current(el, run)) return;
                Tween(el, el, run, from, el.layout.height, true);
            };
            el.RegisterCallback(measure);
        }

        /// <summary><see cref="Morph"/> sideways: the box's width runs from the old size to the new one (held by a px
        /// flex-basis, not growing or shrinking, while it moves) and its content fades up from dim.</summary>
        public static void MorphWide(VisualElement el, System.Action change)
        {
            int run = ++nextRun;
            runs[el] = run;
            bool onScreen = el.panel != null && el.layout.width > 0;
            float from = el.layout.width;
            change();
            System.Action rest = () =>
            {
                el.style.flexBasis = StyleKeyword.Null;
                el.style.flexGrow = new StyleFloat(StyleKeyword.Null);
                el.style.flexShrink = new StyleFloat(StyleKeyword.Null);
                el.style.opacity = new StyleFloat(StyleKeyword.Null);
            };
            rest();
            if (!onScreen) { runs.Remove(el); return; }
            EventCallback<GeometryChangedEvent> measure = null;
            measure = e =>
            {
                el.UnregisterCallback(measure);
                if (!Current(el, run)) return;
                float to = el.layout.width;
                el.style.flexGrow = 0f;
                el.style.flexShrink = 0f;
                el.style.flexBasis = from;
                el.style.opacity = 0.35f;
                float t0 = Time.unscaledTime;
                bool done = false;
                el.schedule.Execute(() =>
                {
                    if (done) return;
                    if (!Current(el, run)) { done = true; return; }
                    float k = Mathf.Clamp01((Time.unscaledTime - t0) / Seconds);
                    float eased = Motion.EaseOut(k);
                    el.style.flexBasis = from + (to - from) * eased;
                    el.style.opacity = 0.35f + 0.65f * eased;
                    if (k >= 1) { done = true; runs.Remove(el); rest(); }
                }).Every(0).Until(() => done);
            };
            el.RegisterCallback(measure);
        }

        static bool Current(VisualElement body, int run) { int r; return runs.TryGetValue(body, out r) && r == run; }

        static void Tween(VisualElement box, VisualElement body, int run, float from, float to, bool fade)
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
                float k = Mathf.Clamp01((Time.unscaledTime - t0) / Seconds);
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
