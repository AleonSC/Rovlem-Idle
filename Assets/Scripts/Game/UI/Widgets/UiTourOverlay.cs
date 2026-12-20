using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The UI tour on screen (UiTour.cs): the whole screen dimmed except gold-ringed holes over what a stop is about,
    /// and Hale's callout beside them (his face, the line, step gems, Skip and NEXT / GOT IT). It takes every click
    /// while open, so the tour can't be lost behind another panel. GameScreen finds each stop's targets
    /// (by <see cref="UiTourStep.Target"/>) and calls <see cref="Update"/> every frame, so the holes follow scrolling and resizing.
    /// </summary>
    public sealed class UiTourOverlay
    {
        public readonly VisualElement Root;
        readonly VisualElement dim, rings, callout, pips;
        readonly Label text, count;
        readonly Button next;
        readonly Func<string, List<VisualElement>> targets;
        readonly Action closed;
        readonly Action<string> entered;
        readonly List<Rect> holes = new List<Rect>();
        readonly List<VisualElement> ringPool = new List<VisualElement>();
        int step;

        const float Pad = 6, Gap = 14;
        static readonly Color Veil = new Color(0.02f, 0.016f, 0.012f, 0.74f);

        public UiTourOverlay(Game game, Func<string, List<VisualElement>> targets, Action<string> entered, Action closed)
        {
            this.targets = targets;
            this.closed = closed;
            this.entered = entered;
            Root = Ui.Div("tour-layer");
            dim = Ui.Div("tour-dim");
            dim.pickingMode = PickingMode.Ignore;
            dim.generateVisualContent += Paint;
            Root.Add(dim);
            rings = Ui.Div("tour-rings");
            rings.pickingMode = PickingMode.Ignore;
            Root.Add(rings);

            callout = Banner.Card("card", "tour-call");
            var head = Ui.Div("row", "tour-call-head");
            var npc = game.Content.Npc(game.Content.Tutorial != null ? game.Content.Tutorial.NpcId : "hale");
            var tex = Art.Load("Quests", "npc_" + (npc != null ? npc.Id : "hale"));
            head.Add(Banner.Well(Art.Sprite(tex, Art.Px1, npc != null ? npc.Name : "Hale", "tour-portrait"), "tour-portrait-well"));
            text = Ui.Text("", "tour-text");
            head.Add(text);
            callout.Add(head);
            var foot = Ui.Div("row", "tour-call-foot");
            pips = Ui.Div("row", "tour-pips");
            for (int i = 0; i < UiTour.Steps.Count; i++) pips.Add(Ui.Div("tour-pip"));
            foot.Add(pips);
            count = Ui.Text("", "dim", "small", "tour-count");
            foot.Add(count);
            foot.Add(Ui.Div("spacer"));
            foot.Add(Ui.Btn("Skip", Close, "btn-ghost", "btn-small", "tour-skip"));
            next = Ui.Btn("NEXT", Next, "btn-primary", "tour-next");
            foot.Add(Banner.Ribbon(next, "small", "tour-ribbon"));
            callout.Add(foot);
            Root.Add(callout);
            Show(0);
            Popup.AnimateIn(Root);
        }

        public bool IsOpen { get { return Root.parent != null && !Root.ClassListContains("ui-closing"); } }

        void Show(int i)
        {
            step = i;
            Ui.SetText(text, UiTour.Steps[i].Text);
            Ui.SetText(count, (i + 1) + " / " + UiTour.Steps.Count);
            Ui.SetText(next, i == UiTour.Steps.Count - 1 ? "GOT IT" : "NEXT");
            int k = 0;
            foreach (var p in pips.Children()) p.EnableInClassList("on", k++ == i);
            AudioManager.Sfx("open", 0.35f);
            if (entered != null) entered(UiTour.Steps[i].Target);
        }

        void Next()
        {
            if (step + 1 < UiTour.Steps.Count) Show(step + 1);
            else Close();
        }

        public void Close()
        {
            if (!IsOpen) return;
            Popup.Dismiss(Root);
            if (closed != null) closed();
        }

        /// <summary>Each frame: a hole and a ring over each target on screen, the callout under them (over them when
        /// there's no room below), kept on screen.</summary>
        public void Update()
        {
            if (!IsOpen) return;
            var stop = UiTour.Steps[step];
            holes.Clear();
            foreach (var e in targets(stop.Target))
            {
                Rect r;
                if (e == null || !TutorialGuide.OnScreen(e, out r)) continue;
                var at = Root.WorldToLocal(r.position);
                holes.Add(new Rect(at.x - Pad, at.y - Pad, r.width + 2 * Pad, r.height + 2 * Pad));
            }
            if (stop.Target == UiTour.Nodes && holes.Count > 1)
            {
                // The cards as one block.
                var all = holes[0];
                foreach (var h in holes) all = Rect.MinMaxRect(Mathf.Min(all.xMin, h.xMin), Mathf.Min(all.yMin, h.yMin), Mathf.Max(all.xMax, h.xMax), Mathf.Max(all.yMax, h.yMax));
                holes.Clear();
                holes.Add(all);
            }
            while (ringPool.Count < holes.Count)
            {
                var ring = Ui.Div("tour-ring");
                ring.Add(Ui.Text("CLICK", "tour-tap"));
                rings.Add(ring);
                ringPool.Add(ring);
            }
            bool clicks = stop.Target == UiTour.Click;
            for (int i = 0; i < ringPool.Count; i++)
            {
                var ring = ringPool[i];
                bool on = i < holes.Count;
                Ui.Show(ring, on);
                if (!on) continue;
                var h = holes[i];
                ring.style.left = h.x; ring.style.top = h.y; ring.style.width = h.width; ring.style.height = h.height;
                ring.EnableInClassList("clicks", clicks);
                ring.EnableInClassList("low", h.y < 16); // the CLICK tag goes under a ring at the top edge
            }
            dim.MarkDirtyRepaint();
            PlaceCallout();
        }

        void PlaceCallout()
        {
            float w = Root.resolvedStyle.width, h = Root.resolvedStyle.height;
            float cw = callout.resolvedStyle.width, ch = callout.resolvedStyle.height;
            if (float.IsNaN(w) || float.IsNaN(cw) || cw <= 0) { callout.style.opacity = 0; return; } // measured next frame
            callout.style.opacity = 1;
            float x, y;
            if (holes.Count == 0) { x = (w - cw) / 2; y = (h - ch) / 2; }
            else
            {
                // Under the lowest hole when it fits, else over the highest; lined up with the first hole's left.
                float bottom = 0, top = h;
                foreach (var r in holes) { bottom = Mathf.Max(bottom, r.yMax); top = Mathf.Min(top, r.yMin); }
                var first = holes[holes.Count - 1];
                x = first.x;
                y = bottom + Gap + ch < h ? bottom + Gap : top - Gap - ch;
                if (y < 4) y = (h - ch) / 2;
            }
            callout.style.left = Mathf.Clamp(x, 8, Mathf.Max(8, w - cw - 8));
            callout.style.top = Mathf.Clamp(y, 8, Mathf.Max(8, h - ch - 8));
        }

        /// <summary>The veil, drawn in horizontal bands around the holes (holes never overlap much; where they do the
        /// union stays clear).</summary>
        void Paint(MeshGenerationContext ctx)
        {
            var r = dim.contentRect;
            if (float.IsNaN(r.width) || r.width <= 0) return;
            var p = ctx.painter2D;
            p.fillColor = Veil;
            var ys = new List<float> { 0, r.height };
            foreach (var hole in holes) { ys.Add(Mathf.Clamp(hole.yMin, 0, r.height)); ys.Add(Mathf.Clamp(hole.yMax, 0, r.height)); }
            ys.Sort();
            var spans = new List<Vector2>();
            for (int i = 0; i + 1 < ys.Count; i++)
            {
                float y0 = ys[i], y1 = ys[i + 1];
                if (y1 - y0 < 0.5f) continue;
                spans.Clear();
                foreach (var hole in holes)
                    if (hole.yMin <= y0 && hole.yMax >= y1) spans.Add(new Vector2(hole.xMin, hole.xMax));
                spans.Sort((a, b) => a.x.CompareTo(b.x));
                float x = 0;
                foreach (var s in spans)
                {
                    if (s.x > x) Box(p, x, y0, s.x, y1);
                    x = Mathf.Max(x, s.y);
                }
                if (x < r.width) Box(p, x, y0, r.width, y1);
            }
        }

        static void Box(Painter2D p, float x0, float y0, float x1, float y1)
        {
            p.BeginPath();
            p.MoveTo(new Vector2(x0, y0));
            p.LineTo(new Vector2(x1, y0));
            p.LineTo(new Vector2(x1, y1));
            p.LineTo(new Vector2(x0, y1));
            p.ClosePath();
            p.Fill();
        }
    }
}
