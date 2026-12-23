using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The tutorial's guide: a soft gold glow around the one thing to click next (a sidebar entry, a node or monster
    /// card, a tab, the tracker) and a "◆ OPEN MINING" pointer beside it with an arrow. It lives on its own layer over
    /// the screen (so scrolling lists don't clip the glow), follows its target every frame and never takes clicks.
    /// GameScreen.Tutorial picks the target; this only draws it.
    /// </summary>
    public sealed class TutorialGuide
    {
        public enum Side { Right, Left, Below, Above }

        public readonly VisualElement Root;
        readonly VisualElement glow, pointer, arrow;
        readonly Label label;
        VisualElement target;
        Side side;

        public TutorialGuide()
        {
            Root = Ignore(Ui.Div("guide-layer"));
            glow = Ignore(Ui.Div("guide-glow"));
            Root.Add(glow);
            pointer = Ignore(Ui.Div("guide-pointer"));
            arrow = Ignore(Art.Slot(0, "guide-arrow"));
            pointer.Add(arrow);
            var plank = Ignore(Ui.Div("row", "guide-label"));
            plank.Add(Ignore(Ui.Div("guide-gem")));
            label = Ui.Text("", "guide-label-text");
            Ignore(label);
            plank.Add(label);
            pointer.Add(plank);
            Root.Add(pointer);
            Hide();
        }

        static readonly Dictionary<VisualElement, string> texts = new Dictionary<VisualElement, string>();

        /// <summary>Panels mark what the guide may point at (class "tutorial-guide"), with the pointer's words
        /// ("BUY A HEN"); GameScreen glows the first marked one on show.</summary>
        public static void Mark(VisualElement e, bool on, string text)
        {
            e.EnableInClassList("tutorial-guide", on);
            if (on) texts[e] = text; else texts.Remove(e);
        }

        /// <summary>The words a panel gave with <see cref="Mark"/>, or null.</summary>
        public static string TextOf(VisualElement e)
        {
            string t;
            return texts.TryGetValue(e, out t) ? t : null;
        }

        static VisualElement Ignore(VisualElement e) { e.pickingMode = PickingMode.Ignore; return e; }

        /// <summary>Glow <paramref name="on"/> with <paramref name="text"/> beside it on <paramref name="where"/>; null hides it.</summary>
        public void Point(VisualElement on, string text, Side where)
        {
            target = on;
            if (on == null) { Hide(); return; }
            Ui.SetText(label, text);
            if (where != side || arrow.userData == null)
            {
                side = where;
                pointer.EnableInClassList("right", where == Side.Right);
                pointer.EnableInClassList("left", where == Side.Left);
                pointer.EnableInClassList("below", where == Side.Below);
                pointer.EnableInClassList("above", where == Side.Above);
                Art.Set(arrow, Art.Load("Ui", where == Side.Right ? "chevron_left" : where == Side.Left ? "chevron_right" : where == Side.Below ? "chevron_up" : "chevron_down"));
            }
        }

        void Hide() { Ui.Show(glow, false); Ui.Show(pointer, false); }

        /// <summary>Each frame: follow the target (hidden while it's off screen or scrolled out of its list) and breathe.</summary>
        public void Update()
        {
            if (target == null) return;
            Rect r;
            if (!OnScreen(target, out r)) { Hide(); return; }
            var at = Root.WorldToLocal(r.position);
            r = new Rect(at.x, at.y, r.width, r.height);
            float t = Time.unscaledTime;
            const float pad = 16; // the glow art's halo reaches this far out
            glow.style.left = r.x - pad; glow.style.top = r.y - pad;
            glow.style.width = r.width + 2 * pad; glow.style.height = r.height + 2 * pad;
            glow.style.opacity = 0.55f + 0.25f * Mathf.Sin(t * 2.4f); // a slow breath
            Ui.Show(glow, true);

            float pw = pointer.resolvedStyle.width, ph = pointer.resolvedStyle.height;
            Ui.Show(pointer, true);
            if (float.IsNaN(pw) || pw <= 0) { pointer.style.opacity = 0; return; } // measured next frame
            pointer.style.opacity = 1;
            float bob = 3 * Mathf.Sin(t * 4f), x, y;
            if (side == Side.Right) { x = r.xMax + 8 + bob; y = r.center.y - ph / 2; }
            else if (side == Side.Left) { x = r.xMin - pw - 8 - bob; y = r.center.y - ph / 2; }
            else if (side == Side.Below) { x = r.center.x - pw / 2; y = r.yMax + 6 + bob; }
            else { x = r.center.x - pw / 2; y = r.yMin - ph - 6 - bob; }
            float w = Root.resolvedStyle.width;
            if (!float.IsNaN(w)) x = Mathf.Clamp(x, 4, Mathf.Max(4, w - pw - 4));
            pointer.style.left = x;
            pointer.style.top = y;
        }

        /// <summary>The target's box on screen, if it's shown: in the tree, not hidden by itself or a parent, and at
        /// least half inside any scrolling list it sits in.</summary>
        public static bool OnScreen(VisualElement e, out Rect r)
        {
            r = e.worldBound;
            if (e.panel == null || r.width <= 0 || r.height <= 0 || float.IsNaN(r.width)) return false;
            for (var p = e; p != null; p = p.parent)
            {
                if (p.ClassListContains("hidden") || p.resolvedStyle.display == DisplayStyle.None) return false;
                if (p != e && p is Carousel)
                {
                    var v = p.worldBound;
                    float ix = Mathf.Min(r.xMax, v.xMax) - Mathf.Max(r.xMin, v.xMin);
                    float iy = Mathf.Min(r.yMax, v.yMax) - Mathf.Max(r.yMin, v.yMin);
                    if (ix < r.width / 2 || iy < r.height / 2) return false;
                }
            }
            return true;
        }
    }
}
