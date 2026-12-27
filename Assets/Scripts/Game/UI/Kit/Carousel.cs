using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Scrolling list with no scrollbar, used for the sidebar and every scrolling panel. Add children to
    /// <see cref="Content"/>. Mouse wheel, drag (with fling) and the two chevrons scroll it with easing,
    /// and it stops at both ends. The fade and chevron at an end only show while there is more that way.
    /// Vertical by default; SetHorizontal(true) for a sideways strip. When everything fits, nothing shows.
    /// A drag never also clicks the item under it.
    /// </summary>
    public sealed class Carousel : VisualElement
    {
        const float DragThreshold = 6f, WheelPixels = 50f, Ease = 14f;
        /// <summary>Fling friction (1/s): speed decays by e^-Friction·t, so a fling travels velocity / Friction.</summary>
        const float Friction = 4f, MaxFling = 6000f;

        /// <summary>Every carousel on screen; <see cref="TickAll"/> moves them.</summary>
        static readonly List<Carousel> live = new List<Carousel>();

        readonly VisualElement track;
        readonly VisualElement fadeStart, fadeEnd;
        readonly VisualElement chevronStart, chevronEnd;
        readonly VisualElement chevronStartIcon, chevronEndIcon;

        bool horizontal, scrollable, moreBefore, moreAfter, firstState = true;
        float lastLength, lastView, max;
        int wheels, drags;
        float offset, target, placed = float.NaN;
        bool pressing, caught, flinging;
        int pointerId = -1;
        float pressPos, pressCross, pressOffset, lastPos, lastTime, velocity;

        /// <summary>The list itself. <c>Add</c> on the carousel puts children here too.</summary>
        public VisualElement Content { get { return track; } }

        public override VisualElement contentContainer { get { return track; } }

        /// <summary>Live numbers for the F1 dev tool.</summary>
        public string DebugInfo
        {
            get
            {
                return (scrollable ? "scrollable" : "fits") + "  ·  list " + Mathf.Round(lastLength) + "px  ·  view " + Mathf.Round(lastView) +
                    "px  ·  offset " + Mathf.Round(offset) + " → " + Mathf.Round(target) + " of " + Mathf.Round(max) + "  ·  wheel events " + wheels + "  ·  drags " + drags;
            }
        }

        /// <summary>True from a drag past the threshold until the next press.</summary>
        public bool Dragged { get; private set; }

        /// <summary>
        /// Vertical only: the carousel is as tall as its list (the track is absolute, so it has no height of its own)
        /// and only scrolls when a parent's max-height squeezes it. For lists in windows sized by their content.
        /// </summary>
        public bool FitContent;
        float fitHeight = -1;
        const float FitSlack = 2.5f;

        /// <summary>Pixels one chevron click scrolls (about three items).</summary>
        public float Step = 150f;

        public Carousel(params string[] classes)
        {
            AddToClassList("carousel");
            foreach (var c in classes) AddToClassList(c);
            track = Ui.Div("carousel-track");
            track.usageHints = UsageHints.DynamicTransform; // scrolled by transform: no relayout or re-tessellation
            hierarchy.Add(track);

            fadeStart = Ui.Div("carousel-fade", "fade-start");
            fadeEnd = Ui.Div("carousel-fade", "fade-end");
            fadeStart.pickingMode = PickingMode.Ignore;
            fadeEnd.pickingMode = PickingMode.Ignore;
            hierarchy.Add(fadeStart);
            hierarchy.Add(fadeEnd);

            chevronStart = Ui.Div("carousel-chevron", "chevron-start");
            chevronEnd = Ui.Div("carousel-chevron", "chevron-end");
            chevronStartIcon = Ui.Div("chevron-icon");
            chevronEndIcon = Ui.Div("chevron-icon");
            chevronStart.Add(chevronStartIcon);
            chevronEnd.Add(chevronEndIcon);
            Ui.OnClick(chevronStart, e => { ScrollBy(-Step); e.StopPropagation(); });
            Ui.OnClick(chevronEnd, e => { ScrollBy(Step); e.StopPropagation(); });
            hierarchy.Add(chevronStart);
            hierarchy.Add(chevronEnd);

            // Trickle-down: the carousel sees wheel and pointer events before the items inside it can use them.
            RegisterCallback<WheelEvent>(OnWheel, TrickleDown.TrickleDown);
            RegisterCallback<PointerDownEvent>(OnDown, TrickleDown.TrickleDown);
            RegisterCallback<PointerMoveEvent>(OnMove, TrickleDown.TrickleDown);
            RegisterCallback<PointerUpEvent>(OnUp, TrickleDown.TrickleDown);
            // A press can lose its release: a button under it captures the pointer, or the item is rebuilt by its
            // own click (buying a cosmetic). Then end the press, so the list never sticks to the mouse.
            RegisterCallback<PointerCaptureOutEvent>(e => EndPress());
            RegisterCallback<PointerCancelEvent>(e => EndPress());
            RegisterCallback<ClickEvent>(e => { if (Dragged || caught) e.StopPropagation(); }, TrickleDown.TrickleDown);
            RegisterCallback<AttachToPanelEvent>(e => { hiddenKnown = false; if (!live.Contains(this)) live.Add(this); });
            // Hiding it (or an ancestor) zeroes its layout and showing it lays it out again: both change its geometry,
            // so that's when the display walk in Hidden() is redone, not every frame.
            RegisterCallback<GeometryChangedEvent>(e => hiddenKnown = false);
            RegisterCallback<DetachFromPanelEvent>(e => live.Remove(this));
            SetHorizontal(false);
        }

        public void SetHorizontal(bool on)
        {
            horizontal = on;
            EnableInClassList("horizontal", on);
            Art.Set(fadeStart, Art.Load("Ui", on ? "fade_left" : "fade_top"));
            Art.Set(fadeEnd, Art.Load("Ui", on ? "fade_right" : "fade_bottom"));
            Art.Set(chevronStartIcon, Art.Load("Ui", on ? "chevron_left" : "chevron_up"));
            Art.Set(chevronEndIcon, Art.Load("Ui", on ? "chevron_right" : "chevron_down"));
            Step = on ? 390f : 150f;
            offset = target = 0;
            placed = float.NaN;
        }

        /// <summary>Jump back to the start (e.g. when a new page opens).</summary>
        public void ScrollToStart() { offset = target = 0; flinging = false; Place(); }

        public void ScrollBy(float pixels)
        {
            if (flinging) { flinging = false; target = offset; } // a wheel or chevron during a fling starts from where it is
            target = Mathf.Clamp(target + pixels, 0, max);
        }

        /// <summary>
        /// Scroll just enough that <paramref name="child"/> (anything inside the list) is in view, ignoring the last
        /// <paramref name="endInset"/> pixels of the view (something covering that end, like the bank's item sheet).
        /// Does nothing until the child has been laid out.
        /// </summary>
        public void ScrollIntoView(VisualElement child, float endInset = 0)
        {
            var c = child.worldBound;
            var t = track.worldBound;
            if (float.IsNaN(c.width) || c.width <= 0 || float.IsNaN(t.width)) return;
            float pos = horizontal ? c.x - t.x : c.y - t.y;
            float size = horizontal ? c.width : c.height;
            float view = (horizontal ? layout.width : layout.height) - endInset;
            if (float.IsNaN(view) || view <= 0) return;
            if (flinging) { flinging = false; target = offset; }
            if (pos < target) target = pos;
            else if (pos + size > target + view) target = pos + size - view;
            target = Mathf.Max(0, target); // Tick clamps the far end once it knows the list's length
        }

        /// <summary>Scroll so <paramref name="child"/> (anything inside the list) sits at the start of the view.
        /// Returns false, doing nothing, until the child has been laid out (call again next frame).</summary>
        public bool ScrollToChild(VisualElement child)
        {
            var c = child.worldBound;
            var t = track.worldBound;
            if (float.IsNaN(c.height) || c.height <= 0 || float.IsNaN(t.height)) return false;
            flinging = false;
            target = Mathf.Max(0, horizontal ? c.x - t.x : c.y - t.y); // Tick clamps the far end
            return true;
        }

        /// <summary>Scroll so <paramref name="child"/> sits in the middle of the view (its start, if it's bigger than that).
        /// Returns false, doing nothing, until the child has been laid out.</summary>
        public bool CentreChild(VisualElement child)
        {
            if (!ScrollToChild(child)) return false;
            float size = horizontal ? child.worldBound.width : child.worldBound.height;
            float view = horizontal ? layout.width : layout.height;
            if (!float.IsNaN(view) && view > size) target = Mathf.Max(0, target - (view - size) / 2);
            return true;
        }

        // ---------------- Input ----------------

        void OnWheel(WheelEvent e)
        {
            wheels++;
            if (!scrollable) return;
            ScrollBy(Mathf.Clamp(e.delta.y, -3f, 3f) * WheelPixels);
            e.StopPropagation();
        }

        void OnDown(PointerDownEvent e)
        {
            if (pressing && Dragged && e.pointerId != pointerId) return; // a second finger doesn't take over a scroll
            Dragged = false;
            caught = false;
            if (!scrollable || IsControl(e.target as VisualElement)) return;
            // A press on a moving list stops it, and doesn't click what slid under the finger.
            if (flinging || Mathf.Abs(target - offset) > 1) { target = offset; flinging = false; caught = true; }
            pressing = true;
            pointerId = e.pointerId;
            pressPos = lastPos = Axis(e.position);
            pressCross = Cross(e.position);
            pressOffset = offset;
            lastTime = Time.unscaledTime;
            velocity = 0;
        }

        void OnMove(PointerMoveEvent e)
        {
            if (!pressing || e.pointerId != pointerId) return;
            if (e.pressedButtons == 0) { EndPress(); return; } // released somewhere we didn't hear about
            float pos = Axis(e.position);
            if (!Dragged)
            {
                float along = Mathf.Abs(pos - pressPos), across = Mathf.Abs(Cross(e.position) - pressCross);
                if (across > DragThreshold && across > along) { pressing = false; return; } // a sideways drag isn't a scroll
                if (along <= DragThreshold) return;
                Dragged = true;
                HoverCard.Hide();
                drags++;
                this.CapturePointer(pointerId);
            }
            // Smooth the speed over ~50ms of real time, not per event: several moves can land in one frame.
            float now = Time.unscaledTime, dt = now - lastTime;
            if (dt > 0.0005f)
            {
                velocity = Mathf.Lerp(velocity, -(pos - lastPos) / dt, 1 - Mathf.Exp(-dt / 0.05f));
                lastPos = pos;
                lastTime = now;
            }
            offset = target = Mathf.Clamp(pressOffset - (pos - pressPos), 0, max);
            Place();
        }

        void OnUp(PointerUpEvent e)
        {
            if (!pressing || e.pointerId != pointerId) return;
            pressing = false;
            if (this.HasPointerCapture(pointerId)) this.ReleasePointer(pointerId);
            if (Time.unscaledTime - lastTime > 0.08f) velocity = 0; // the finger stopped before lifting: no fling
            // Fling: carry on at the finger's speed and slow down with friction, so there's no jump at release.
            if (Dragged && Mathf.Abs(velocity) > 50f) { velocity = Mathf.Clamp(velocity, -MaxFling, MaxFling); flinging = true; }
        }

        /// <summary>Drop the current press without scrolling: something inside took the drag (bank tiles).</summary>
        public void CancelPress() { EndPress(); }

        void EndPress()
        {
            if (!pressing) return;
            pressing = false;
            if (this.HasPointerCapture(pointerId)) this.ReleasePointer(pointerId);
        }

        float Axis(Vector3 p) { return horizontal ? p.x : p.y; }
        float Cross(Vector3 p) { return horizontal ? p.y : p.x; }

        /// <summary>Text boxes keep their own drags (selecting text).</summary>
        static bool IsControl(VisualElement e)
        {
            for (; e != null; e = e.parent)
                if (e is TextField) return true;
            return false;
        }

        // ---------------- Per frame ----------------

        /// <summary>Moves every carousel on screen. Call once a frame.</summary>
        public static void TickAll(float dt)
        {
            for (int i = live.Count - 1; i >= 0; i--) live[i].Tick(dt);
        }

        /// <summary>Measure, ease towards the target and place the track.</summary>
        void Tick(float dt)
        {
            // Closed windows keep their carousels attached with display: none (their zeroed layout would reset the scroll).
            if (!hiddenKnown) { hidden = Hidden(); hiddenKnown = true; }
            if (hidden) return;
            float length = horizontal ? track.layout.width : track.layout.height;
            float view = horizontal ? layout.width : layout.height;
            // Only the part on screen counts, in case a parent grew past the bottom of the window.
            var root = panel != null ? panel.visualTree : null;
            if (root != null)
            {
                float onScreen = horizontal ? root.layout.width - worldBound.x : root.layout.height - worldBound.y;
                if (!float.IsNaN(onScreen) && onScreen > 0) view = Mathf.Min(view, onScreen);
            }
            // Grow at once, but shrink only past a couple of pixels: in a centred window, a new height moves the list by
            // half a pixel, which can round its measured height 1px the other way and flip-flop every frame (vibration).
            if (FitContent && !horizontal && !float.IsNaN(length) && (length > fitHeight + 0.5f || length < fitHeight - FitSlack))
            {
                fitHeight = length;
                style.height = length;
            }
            lastLength = length;
            lastView = view;
            if (float.IsNaN(length) || float.IsNaN(view)) return;

            max = Mathf.Max(0, length - view);
            scrollable = max > 1;
            if (!scrollable) max = 0;
            target = Mathf.Clamp(target, 0, max);
            if (flinging)
            {
                offset += velocity * dt;
                velocity *= Mathf.Exp(-Friction * dt);
                if (offset <= 0 || offset >= max || Mathf.Abs(velocity) < 20f) flinging = false;
                offset = target = Mathf.Clamp(offset, 0, max);
            }
            else if (!(pressing && Dragged))
            {
                offset += (target - offset) * (1 - Mathf.Exp(-Ease * dt));
                if (Mathf.Abs(target - offset) < 0.25f) offset = target;
                offset = Mathf.Clamp(offset, 0, max);
            }
            Place();
        }

        bool hidden, hiddenKnown;

        bool Hidden()
        {
            for (VisualElement e = this; e != null; e = e.parent)
                if (e.resolvedStyle.display == DisplayStyle.None) return true;
            return false;
        }

        void Place()
        {
            // Translate, not top/left: moving by layout would relayout the whole list every frame it scrolls.
            // Sub-pixel while moving (whole-pixel steps stutter as the ease slows); whole pixels at rest, so art stays crisp.
            bool moving = flinging || (pressing && Dragged) || offset != target;
            float px = moving ? -offset : -Mathf.Round(offset);
            if (px != placed)
            {
                placed = px;
                track.style.translate = horizontal ? new Translate(px, 0) : new Translate(0, px);
            }
            bool before = offset > 1, after = offset < max - 1;
            if (firstState || before != moreBefore || after != moreAfter)
            {
                firstState = false;
                moreBefore = before;
                moreAfter = after;
                EnableInClassList("more-before", before);
                EnableInClassList("more-after", after);
            }
        }
    }
}
