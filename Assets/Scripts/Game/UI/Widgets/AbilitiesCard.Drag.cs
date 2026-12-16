using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Abilities tab drag and drop: lift an unlocked ability's icon (a tile's frame or a filled rotation slot) and drop it
    /// on an open rotation slot (Core <see cref="Game.PlaceAbility"/>: swaps, takes the slot, or goes last). A slot's
    /// ability dropped off the strip is switched off. Touch has to hold still first, so a swipe still scrolls the page.
    /// </summary>
    public sealed partial class AbilitiesCard
    {
        const float DragThreshold = 5f, TouchHold = 0.35f;

        /// <summary>What an <c>ability-drag</c> element lifts: the ability, and its rotation slot (-1 if not in it).</summary>
        sealed class DragFrom
        {
            public readonly AbilityDef Ability;
            public readonly int Slot;
            public DragFrom(AbilityDef a, int slot) { Ability = a; Slot = slot; }
        }

        readonly System.Action cancelScroll;
        DragFrom drag;
        bool dragging, touchPress;
        int dragPointer = -1;
        float pressX, pressY, lastX, lastY, pressTime;
        VisualElement dragSource, dragGhost, dropTarget;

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
            for (; t != null && t != Root; t = t.parent) if (t.ClassListContains("ability-drag")) break;
            if (t == null || t == Root || !(t.userData is DragFrom)) return;
            drag = (DragFrom)t.userData;
            dragSource = t;
            dragPointer = e.pointerId;
            pressX = lastX = e.position.x;
            pressY = lastY = e.position.y;
            pressTime = Time.unscaledTime;
            touchPress = e.pointerType != "mouse";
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
            MoveGhost();
            e.StopPropagation();
        }

        void OnUp(PointerUpEvent e)
        {
            if (drag == null || e.pointerId != dragPointer) return;
            if (dragging)
            {
                lastX = e.position.x;
                lastY = e.position.y;
                MoveGhost();
                Drop();
                e.StopPropagation();
            }
            CancelDrag();
        }

        void StartDrag()
        {
            dragging = true;
            if (cancelScroll != null) cancelScroll();
            HoverCard.CancelHold();
            Root.CapturePointer(dragPointer);
            dragSource.AddToClassList("drag-source");
            dragGhost = Banner.Frame(Art.Sprite(Art.Ability(drag.Ability.Id), 0, drag.Ability.Name, "ability-ghost-icon"), "ability-ghost");
            dragGhost.pickingMode = PickingMode.Ignore;
            Root.Add(dragGhost);
        }

        void MoveGhost()
        {
            if (dragGhost == null) return;
            var r = Root.worldBound;
            dragGhost.style.left = lastX - r.x - 26;
            dragGhost.style.top = lastY - r.y - 26;
            VisualElement t = null;
            foreach (var c in slotCells) if (Inside(c, lastX, lastY)) t = c;
            if (t == dropTarget) return;
            if (dropTarget != null) dropTarget.RemoveFromClassList("drop-target");
            dropTarget = t;
            if (dropTarget != null) dropTarget.AddToClassList("drop-target");
        }

        void Drop()
        {
            string reason = null;
            if (dropTarget != null) game.PlaceAbility(drag.Ability.Id, (int)dropTarget.userData, out reason);
            else if (drag.Slot >= 0 && !Inside(strip, lastX, lastY)) game.SetAbilityOn(drag.Ability.Id, false, out reason);
            message = reason;
            stamp = 0;
        }

        void CancelDrag()
        {
            if (dragging && Root.HasPointerCapture(dragPointer)) Root.ReleasePointer(dragPointer);
            if (dragSource != null) dragSource.RemoveFromClassList("drag-source");
            if (dropTarget != null) dropTarget.RemoveFromClassList("drop-target");
            if (dragGhost != null) dragGhost.RemoveFromHierarchy();
            dragGhost = dropTarget = dragSource = null;
            dragging = false;
            drag = null;
            dragPointer = -1;
        }
    }
}
