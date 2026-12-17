using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>Home drag and drop: lift a piece from the tray and drop it in the room. While it's over the room the
    /// green or red outline shows where it would go; dropping places it (same rules as a tap, Home.PlaceProblem).
    /// Handled on Root, the bank's pattern (BankPanel.Drag.cs).</summary>
    public sealed partial class HomePanel
    {
        // Under the carousel's own 6 px, so a mouse drag lifts the piece before the panel scrolls. Touch must hold first.
        const float DragThreshold = 5f, TouchHold = 0.35f;

        bool dragging, touchPress, suppressClick;
        int dragPointer = -1;
        string dragItem, placingBefore;
        float pressX, pressY, lastX, lastY, pressTime;
        VisualElement dragSource, dragGhost;

        void BindDrag()
        {
            Root.RegisterCallback<PointerDownEvent>(OnDown, TrickleDown.TrickleDown);
            Root.RegisterCallback<PointerMoveEvent>(OnMove, TrickleDown.TrickleDown);
            Root.RegisterCallback<PointerUpEvent>(OnUp, TrickleDown.TrickleDown);
        }

        static VisualElement TrayItemAt(VisualElement e)
        {
            for (; e != null; e = e.parent) if (e.ClassListContains("home-tray-item")) return e;
            return null;
        }

        static bool Inside(VisualElement e, float x, float y)
        {
            var r = e.worldBound;
            return x >= r.x && x <= r.xMax && y >= r.y && y <= r.yMax;
        }

        void OnDown(PointerDownEvent e)
        {
            suppressClick = false;
            if (!editing || dragPointer >= 0) return;
            var item = TrayItemAt(e.target as VisualElement);
            if (item == null || !(item.userData is string)) return;
            dragItem = (string)item.userData;
            dragSource = item;
            dragPointer = e.pointerId;
            pressX = lastX = e.position.x;
            pressY = lastY = e.position.y;
            pressTime = Time.unscaledTime;
            touchPress = e.pointerType != "mouse";
        }

        void OnMove(PointerMoveEvent e)
        {
            if (dragPointer < 0 || e.pointerId != dragPointer) return;
            if (e.pressedButtons == 0 && !dragging) { CancelDrag(); return; }
            lastX = e.position.x;
            lastY = e.position.y;
            if (!dragging)
            {
                float dx = lastX - pressX, dy = lastY - pressY;
                if (dx * dx + dy * dy < DragThreshold * DragThreshold) return;
                // Touch: moving before the hold is a scroll, not a drag.
                if (touchPress && Time.unscaledTime - pressTime < TouchHold) { CancelDrag(); return; }
                StartDrag();
            }
            MoveGhost();
            e.StopPropagation();
        }

        void OnUp(PointerUpEvent e)
        {
            if (dragPointer < 0 || e.pointerId != dragPointer) return;
            if (dragging)
            {
                lastX = e.position.x;
                lastY = e.position.y;
                DropPiece();
                suppressClick = true;
                e.StopPropagation();
            }
            CancelDrag();
        }

        void StartDrag()
        {
            dragging = true;
            scroll.CancelPress();
            HoverCard.CancelHold();
            Root.CapturePointer(dragPointer);
            dragSource.AddToClassList("drag-source");
            placingBefore = placing;
            placing = dragItem; // the room's outline reads what's held
            moving = -1;
            var it = game.Content.Item(dragItem);
            dragGhost = Art.Sprite(Art.Item(dragItem), 0, it != null ? it.Name : dragItem, "home-drag-ghost");
            dragGhost.pickingMode = PickingMode.Ignore;
            dragGhost.style.position = Position.Absolute;
            Root.Add(dragGhost);
            MoveGhost();
        }

        void MoveGhost()
        {
            var r = Root.worldBound;
            dragGhost.style.left = lastX - r.x - 24;
            dragGhost.style.top = lastY - r.y - 24;
            bool over = Inside(room, lastX, lastY);
            dragGhost.EnableInClassList("over-room", over); // the room's own outline takes over
            if (over) Hover(lastX - room.worldBound.x);
            else Ui.Show(ghost, false);
        }

        void DropPiece()
        {
            if (!Inside(room, lastX, lastY)) { placing = placingBefore; return; }
            int col;
            string itemId;
            if (Held(lastX - room.worldBound.x, out col, out itemId) == null) return;
            var why = game.PlaceFurniture(roomId, itemId, col);
            if (why != null) toasts.Show(why, "toast-danger");
            else AudioManager.Sfx("build", 0.5f);
            placing = null;
            dirty = true;
        }

        void CancelDrag()
        {
            if (dragging && Root.HasPointerCapture(dragPointer)) Root.ReleasePointer(dragPointer);
            if (dragSource != null) dragSource.RemoveFromClassList("drag-source");
            if (dragGhost != null) dragGhost.RemoveFromHierarchy();
            if (dragging) { Ui.Show(ghost, false); dirty = true; }
            dragGhost = dragSource = null;
            dragging = false;
            dragPointer = -1;
        }
    }
}
