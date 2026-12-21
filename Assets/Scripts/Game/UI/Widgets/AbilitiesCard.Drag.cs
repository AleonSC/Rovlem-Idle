using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Abilities tab drag and drop: lift an unlocked ability's icon (a chain tile's frame or a filled rotation slot) and
    /// drop it on an open rotation slot (Core <see cref="Game.PlaceAbility"/>: swaps, takes the slot, or goes last). A
    /// slot's ability dropped off the strip is switched off. Touch has to hold still first, so a swipe still scrolls.
    /// The lifted icon is a gold tile that leans the way it moves and leaves a ◆ trail; open slots pulse, and the one
    /// within reach pulls the tile in (a magnet), grows, glows and spins a ring. The drop itself: AbilitiesCard.Fx.cs.
    /// </summary>
    public sealed partial class AbilitiesCard
    {
        const float DragThreshold = 5f, TouchHold = 0.35f, MagnetRadius = 60f, MagnetPull = 0.45f, GhostHalf = 32f;
        const int TrailLength = 6;

        /// <summary>What an <c>ability-drag</c> element lifts: the ability, and its rotation slot (-1 if not in it).</summary>
        sealed class DragFrom
        {
            public readonly AbilityDef Ability;
            public readonly int Slot;
            public DragFrom(AbilityDef a, int slot) { Ability = a; Slot = slot; }
        }

        readonly System.Action cancelScroll;
        readonly List<VisualElement> slotWells = new List<VisualElement>();
        readonly List<VisualElement> pulses = new List<VisualElement>();
        readonly List<VisualElement> trail = new List<VisualElement>();
        readonly Vector2[] trailPos = new Vector2[TrailLength];
        DragFrom drag;
        bool dragging, touchPress;
        int dragPointer = -1;
        float pressX, pressY, lastX, lastY, pressTime, dragAge, tilt;
        Vector2 ghostPos, ghostPrev;
        VisualElement dragSource, dragGhost, dropTarget, dropWell, dropGlow, dropRing;

        void HookDrag()
        {
            Root.RegisterCallback<PointerDownEvent>(OnDown);
            Root.RegisterCallback<PointerMoveEvent>(OnMove);
            Root.RegisterCallback<PointerUpEvent>(OnUp);
            Root.RegisterCallback<PointerCaptureOutEvent>(e => CancelDrag());
        }

        static bool Inside(VisualElement e, float x, float y)
        {
            var r = e.worldBound;
            return x >= r.x && x <= r.xMax && y >= r.y && y <= r.yMax;
        }

        void OnDown(PointerDownEvent e)
        {
            if (drag != null || e.button != 0) return;
            VisualElement t = e.target as VisualElement;
            for (; t != null && t != Root; t = t.parent)
                if (t.ClassListContains("ability-drag") || t.ClassListContains("ability-locked-frame")) break;
            if (t == null || t == Root) return;
            if (!(t.userData is DragFrom)) { if (t.parent != null) Shake(t.parent); return; } // locked: its tile shakes no
            drag = (DragFrom)t.userData;
            dragSource = t;
            dragPointer = e.pointerId;
            pressX = lastX = e.position.x;
            pressY = lastY = e.position.y;
            pressTime = Time.unscaledTime;
            touchPress = e.pointerType != "mouse";
            if (!touchPress) chain.CancelPress(); // a mouse on an icon drags the ability, not the chain
        }

        void OnMove(PointerMoveEvent e)
        {
            if (drag == null || e.pointerId != dragPointer) return;
            if (e.pressedButtons == 0 && !dragging) { CancelDrag(); return; }
            lastX = e.position.x;
            lastY = e.position.y;
            if (!dragging)
            {
                float dx = lastX - pressX, dy = lastY - pressY;
                if (dx * dx + dy * dy < DragThreshold * DragThreshold) return;
                if (touchPress && Time.unscaledTime - pressTime < TouchHold) { CancelDrag(); return; } // a swipe: scroll
                StartDrag();
            }
            FindTarget();
            e.StopPropagation();
        }

        void OnUp(PointerUpEvent e)
        {
            if (drag == null || e.pointerId != dragPointer) return;
            if (dragging)
            {
                lastX = e.position.x;
                lastY = e.position.y;
                FindTarget();
                Drop();
                e.StopPropagation();
            }
            CancelDrag();
        }

        void StartDrag()
        {
            dragging = true;
            if (cancelScroll != null) cancelScroll();
            chain.CancelPress();
            HoverCard.CancelHold();
            Root.CapturePointer(dragPointer);
            dragSource.AddToClassList("drag-source");

            ghostPos = ghostPrev = Local(new Vector2(lastX, lastY));
            for (int i = 0; i < TrailLength; i++)
            {
                var d = Motion.Dynamic(Ui.Div("ability-trail"));
                d.pickingMode = PickingMode.Ignore;
                fxLayer.Add(d);
                trail.Add(d);
                trailPos[i] = ghostPos;
            }
            dragGhost = Motion.Dynamic(Ui.Div("ability-ghost"));
            dragGhost.pickingMode = PickingMode.Ignore;
            dragGhost.Add(Art.Sprite(Art.Load("Ui", "shadow_soft"), 0, "", "ability-ghost-shadow"));
            dragGhost.Add(Art.Sprite(Art.Load("Ui", "glow_soft"), 0, "", "ability-ghost-glow"));
            dragGhost.Add(Banner.Frame(Art.Sprite(Art.Ability(drag.Ability.Id), 0, drag.Ability.Name, "ability-ghost-icon"), "ability-ghost-frame"));
            fxLayer.Add(dragGhost);
            dragAge = tilt = 0;

            for (int i = 0; i < slotWells.Count; i++)
            {
                if (slotWells[i] == dragSource) continue;
                var p = Ui.Div("ability-slot-pulse");
                p.pickingMode = PickingMode.Ignore;
                slotWells[i].Add(p);
                pulses.Add(p);
            }
            dropGlow = Art.Sprite(Art.Load("Ui", "glow_soft"), 0, "", "ability-drop-glow");
            dropGlow.pickingMode = PickingMode.Ignore;
            dropRing = Motion.Dynamic(Ui.Div("ability-drop-ring"));
            dropRing.pickingMode = PickingMode.Ignore;
            FindTarget();
            DragTick(0);
        }

        /// <summary>The open slot within reach of the pointer (its cell, or near its well's centre), lit up.</summary>
        void FindTarget()
        {
            if (!dragging) return;
            VisualElement best = null, bestWell = null;
            float bestDist = MagnetRadius;
            var at = new Vector2(lastX, lastY);
            for (int i = 0; i < slotCells.Count; i++)
            {
                float d = Vector2.Distance(at, slotWells[i].worldBound.center);
                if (Inside(slotCells[i], lastX, lastY)) d = Mathf.Min(d, MagnetRadius - 1);
                if (d < bestDist) { bestDist = d; best = slotCells[i]; bestWell = slotWells[i]; }
            }
            if (best == dropTarget) return;
            if (dropTarget != null) dropTarget.RemoveFromClassList("drop-target");
            dropTarget = best;
            dropWell = bestWell;
            if (dropTarget == null) { dropGlow.RemoveFromHierarchy(); dropRing.RemoveFromHierarchy(); return; }
            dropTarget.AddToClassList("drop-target");
            dropTarget.Insert(0, dropRing);
            dropTarget.Insert(0, dropGlow); // both behind the well
        }

        /// <summary>Per frame while dragging: the tile follows (pulled toward a slot in reach), leans, trails, pulses.</summary>
        void DragTick(float dt)
        {
            if (!dragging || dragGhost == null) return;
            dragAge += dt;
            var want = Local(new Vector2(lastX, lastY));
            if (dropWell != null) want += (Local(dropWell.worldBound.center) - want) * MagnetPull;
            ghostPos = dt > 0 ? Vector2.Lerp(ghostPos, want, 1f - Mathf.Exp(-dt * 30f)) : want;
            float vx = dt > 0 ? (ghostPos.x - ghostPrev.x) / dt : 0;
            tilt = Mathf.Lerp(tilt, Mathf.Clamp(vx * 0.03f, -22f, 22f), dt > 0 ? 1f - Mathf.Exp(-dt * 12f) : 0);
            ghostPrev = ghostPos;
            float rest = dropTarget != null ? 0.94f : 1.08f;
            float scale = rest + (1.5f - rest) * (1f - Motion.EaseOut(Mathf.Min(1f, dragAge / 0.18f))); // lifts from big
            Motion.Move(dragGhost, ghostPos.x - GhostHalf, ghostPos.y - GhostHalf);
            dragGhost.style.rotate = new Rotate(Angle.Degrees(tilt));
            dragGhost.style.scale = new Scale(Vector2.one * scale);

            for (int i = TrailLength - 1; i > 0; i--) trailPos[i] = trailPos[i - 1];
            trailPos[0] = ghostPos;
            for (int i = 0; i < trail.Count; i++)
            {
                Motion.Move(trail[i], trailPos[i].x - 4f, trailPos[i].y - 4f);
                trail[i].style.scale = new Scale(Vector2.one * (1f - i * 0.13f));
                trail[i].style.opacity = 0.6f - i * 0.09f;
            }
            float beat = 0.5f + 0.5f * Mathf.Sin(dragAge * Mathf.PI * 2f);
            foreach (var p in pulses) p.style.opacity = 0.15f + 0.6f * beat;
            if (dropRing.parent != null) dropRing.style.rotate = new Rotate(Angle.Degrees(45f + dragAge * 150f));
        }

        void Drop()
        {
            string reason = null;
            var ghost = dragGhost;
            dragGhost = null; // the drop's animation owns it now
            if (dropTarget != null)
            {
                if (game.PlaceAbility(drag.Ability.Id, (int)dropTarget.userData, out reason)) burstId = drag.Ability.Id;
                if (reason == null) { Vanish(ghost, 0.94f, 0.6f); ghost = null; }
            }
            else if (drag.Slot >= 0 && !Inside(strip, lastX, lastY))
            {
                if (game.SetAbilityOn(drag.Ability.Id, false, out reason)) { Burst(ghostPos, true); Vanish(ghost, 1.08f, 0.3f); ghost = null; }
            }
            if (ghost != null) SpringBack(ghost, ghostPos, Local(dragSource.worldBound.center), tilt);
            message = reason;
            stamp = 0;
        }

        void CancelDrag()
        {
            if (dragging && Root.HasPointerCapture(dragPointer)) Root.ReleasePointer(dragPointer);
            if (dragSource != null) dragSource.RemoveFromClassList("drag-source");
            if (dropTarget != null) dropTarget.RemoveFromClassList("drop-target");
            if (dragGhost != null) dragGhost.RemoveFromHierarchy();
            if (dropGlow != null) dropGlow.RemoveFromHierarchy();
            if (dropRing != null) dropRing.RemoveFromHierarchy();
            foreach (var t in trail) t.RemoveFromHierarchy();
            foreach (var p in pulses) p.RemoveFromHierarchy();
            trail.Clear();
            pulses.Clear();
            dragGhost = dropTarget = dropWell = dragSource = dropGlow = dropRing = null;
            dragging = false;
            drag = null;
            dragPointer = -1;
        }
    }
}
