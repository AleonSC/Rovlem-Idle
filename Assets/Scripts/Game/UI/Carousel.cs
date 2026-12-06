using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace Rovlem.Unity.UI
{
    /// <summary>
    /// Endless list with no scrollbar: the content is built three times end to end and the scroll
    /// position wraps by one copy, so it loops forever. Mouse wheel, drag (with fling) and the two
    /// chevrons scroll it with easing; the ends fade out. Vertical in the sidebar, horizontal in the
    /// portrait tab strip. When one copy fits, it stops looping and hides the fades and chevrons.
    /// Clicks on items should check <see cref="Dragged"/> so a drag doesn't also select.
    /// </summary>
    public sealed class Carousel : VisualElement
    {
        const int Copies = 3;
        const float DragThreshold = 6f, WheelPixels = 50f, Ease = 14f;

        readonly Action<VisualElement> fillCopy;
        readonly VisualElement track;
        readonly List<VisualElement> copies = new List<VisualElement>();
        readonly VisualElement fadeStart, fadeEnd;
        readonly VisualElement chevronStart, chevronEnd;
        readonly VisualElement chevronStartIcon, chevronEndIcon;

        bool horizontal, looping;
        float lastLength, lastView;
        int wheels, drags, remeasures;

        /// <summary>Live numbers for the F1 dev tool.</summary>
        public string DebugInfo
        {
            get
            {
                return (looping ? "looping" : "not looping") + "  ·  list " + Mathf.Round(lastLength) + "px  ·  view " + Mathf.Round(lastView) +
                    "px  ·  offset " + Mathf.Round(offset) + " → " + Mathf.Round(target) + "  ·  wheel events " + wheels + "  ·  drags " + drags + "  ·  re-measures " + remeasures +
                    "\ncopy " + Mathf.Round(copyLength) + "px  ·  spacing " + (copies.Count > 1 ? Mathf.Round(horizontal ? copies[1].layout.x - copies[0].layout.x : copies[1].layout.y - copies[0].layout.y).ToString() : "-") +
                    "  ·  track at " + Mathf.Round(horizontal ? track.layout.x : track.layout.y) + "  ·  carousel " + Mathf.Round(layout.height) + "px tall";
            }
        }
        float offset, target, copyLength;
        bool pressing;
        int pointerId = -1;
        float pressPos, pressOffset, lastPos, lastTime, velocity;

        /// <summary>True from a drag past the threshold until the next press (items ignore that click).</summary>
        public bool Dragged { get; private set; }

        /// <summary>Pixels one chevron click scrolls (about three items).</summary>
        public float Step = 150f;

        public Carousel(Action<VisualElement> fillCopy, params string[] classes)
        {
            this.fillCopy = fillCopy;
            AddToClassList("carousel");
            foreach (var c in classes) AddToClassList(c);
            track = Ui.Div("carousel-track");
            Add(track);

            fadeStart = Ui.Div("carousel-fade", "fade-start");
            fadeEnd = Ui.Div("carousel-fade", "fade-end");
            fadeStart.pickingMode = PickingMode.Ignore;
            fadeEnd.pickingMode = PickingMode.Ignore;
            Add(fadeStart);
            Add(fadeEnd);

            chevronStart = Ui.Div("carousel-chevron", "chevron-start");
            chevronEnd = Ui.Div("carousel-chevron", "chevron-end");
            chevronStartIcon = Ui.Div("chevron-icon");
            chevronEndIcon = Ui.Div("chevron-icon");
            chevronStart.Add(chevronStartIcon);
            chevronEnd.Add(chevronEndIcon);
            chevronStart.RegisterCallback<ClickEvent>(e => { target -= Step; e.StopPropagation(); });
            chevronEnd.RegisterCallback<ClickEvent>(e => { target += Step; e.StopPropagation(); });
            Add(chevronStart);
            Add(chevronEnd);

            // Trickle-down: the carousel sees wheel and pointer events before the items inside it can use them.
            RegisterCallback<WheelEvent>(OnWheel, TrickleDown.TrickleDown);
            RegisterCallback<PointerDownEvent>(OnDown, TrickleDown.TrickleDown);
            RegisterCallback<PointerMoveEvent>(OnMove, TrickleDown.TrickleDown);
            RegisterCallback<PointerUpEvent>(OnUp, TrickleDown.TrickleDown);
            SetHorizontal(false);
        }

        /// <summary>Rebuild every copy (call when the items change).</summary>
        public void Rebuild()
        {
            track.Clear();
            copies.Clear();
            for (int i = 0; i < Copies; i++)
            {
                var copy = Ui.Div("carousel-copy");
                fillCopy(copy);
                copies.Add(copy);
                track.Add(copy);
            }
            copyLength = 0;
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
            copyLength = 0; // re-measure
        }

        // ---------------- Input ----------------

        void OnWheel(WheelEvent e)
        {
            wheels++;
            if (!looping) return;
            target += Mathf.Clamp(e.delta.y, -3f, 3f) * WheelPixels;
            e.StopPropagation();
        }

        void OnDown(PointerDownEvent e)
        {
            Dragged = false;
            if (!looping) return;
            pressing = true;
            pointerId = e.pointerId;
            pressPos = lastPos = Axis(e.position);
            pressOffset = offset;
            lastTime = Time.unscaledTime;
            velocity = 0;
        }

        void OnMove(PointerMoveEvent e)
        {
            if (!pressing || e.pointerId != pointerId) return;
            float pos = Axis(e.position);
            if (!Dragged && Mathf.Abs(pos - pressPos) > DragThreshold)
            {
                Dragged = true;
                drags++;
                this.CapturePointer(pointerId);
            }
            if (!Dragged) return;
            float now = Time.unscaledTime, dt = Mathf.Max(0.001f, now - lastTime);
            velocity = Mathf.Lerp(velocity, -(pos - lastPos) / dt, 0.5f);
            lastPos = pos;
            lastTime = now;
            offset = target = pressOffset - (pos - pressPos);
            Wrap();
            pressOffset = offset + (pos - pressPos); // keep the drag anchored across a wrap
        }

        void OnUp(PointerUpEvent e)
        {
            if (!pressing || e.pointerId != pointerId) return;
            pressing = false;
            if (this.HasPointerCapture(pointerId)) this.ReleasePointer(pointerId);
            if (Dragged) target = offset + velocity * 0.25f; // fling
        }

        float Axis(Vector3 p) { return horizontal ? p.x : p.y; }

        // ---------------- Per frame ----------------

        /// <summary>Measure, ease towards the target and place the track. Call every frame.</summary>
        public void Tick(float dt)
        {
            if (copies.Count == 0) return;
            float length = horizontal ? copies[0].layout.width : copies[0].layout.height;
            float view = horizontal ? layout.width : layout.height;
            // Only the part on screen counts, in case a parent grew past the bottom of the window.
            var root = panel != null ? panel.visualTree : null;
            if (root != null)
            {
                float onScreen = horizontal ? root.layout.width - worldBound.x : root.layout.height - worldBound.y;
                if (!float.IsNaN(onScreen) && onScreen > 0) view = Mathf.Min(view, onScreen);
            }
            lastLength = length;
            lastView = view;
            if (float.IsNaN(length) || float.IsNaN(view) || length <= 0) return;

            // Hysteresis so a list right at the edge can't flip between looping and not every frame.
            bool loop = looping ? length > view - 8 : length > view + 1;
            if (loop != looping)
            {
                looping = loop;
                copyLength = length;
                offset = target = looping ? length : 0;
                remeasures++;
                EnableInClassList("no-loop", !looping);
                for (int i = 1; i < copies.Count; i++) Ui.Show(copies[i], looping);
            }
            else if (Mathf.Abs(length - copyLength) > 1f)
            {
                // The list changed size: keep the place within it and any scroll still easing in.
                float ahead = target - offset;
                offset = copyLength > 0 && looping ? length + Mod(offset, copyLength) / copyLength * length : (looping ? length : 0);
                target = offset + ahead;
                copyLength = length;
                remeasures++;
            }
            if (looping && !(pressing && Dragged))
            {
                offset += (target - offset) * (1 - Mathf.Exp(-Ease * dt));
                if (Mathf.Abs(target - offset) < 0.25f) offset = target;
                Wrap();
            }
            if (horizontal) { track.style.left = -Mathf.Round(offset); track.style.top = 0; }
            else { track.style.top = -Mathf.Round(offset); track.style.left = 0; }
        }

        /// <summary>Keep the offset on the middle copy; the target moves with it so easing carries on.</summary>
        void Wrap()
        {
            if (!looping) return;
            while (offset < copyLength) { offset += copyLength; target += copyLength; }
            while (offset >= 2 * copyLength) { offset -= copyLength; target -= copyLength; }
        }

        static float Mod(float a, float m) { return ((a % m) + m) % m; }
    }
}
