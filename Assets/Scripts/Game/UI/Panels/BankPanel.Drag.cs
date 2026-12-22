using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>Bank drag and drop: items onto slots, tabs and "+", and tabs along the tab row. All handled on Root.
    /// How the lifted item and the tiles around it move: BankPanel.Motion.cs.</summary>
    public sealed partial class BankPanel
    {
        // Under the carousel's own 6 px, so a mouse drag on a tile lifts the tile before the grid starts to scroll.
        const float DragThreshold = 5f, TouchHold = 0.35f;

        enum DragKind { None, Item, Tab }
        DragKind dragKind;
        bool dragging, touchPress, suppressClick;
        int dragPointer = -1, dragTab;
        string dragItem;
        float pressX, pressY, lastX, lastY, pressTime;
        VisualElement dragSource;
        /// <summary>The tab (or "+") under the lifted item.</summary>
        VisualElement dropTarget;
        /// <summary>The lifted item is over the grid, so a drop puts it in <see cref="hole"/>.</summary>
        bool overSlot;

        static bool Inside(VisualElement e, float x, float y)
        {
            var r = e.worldBound;
            return x >= r.x && x <= r.xMax && y >= r.y && y <= r.yMax;
        }

        /// <summary>The element under the press that can be dragged: a tile (userData = item id) or a custom tab.</summary>
        static VisualElement Draggable(VisualElement e, string cls)
        {
            for (; e != null; e = e.parent) if (e.ClassListContains(cls)) return e;
            return null;
        }

        void OnDown(PointerDownEvent e)
        {
            suppressClick = false;
            if (dragKind != DragKind.None) return;
            var target = e.target as VisualElement;
            var tile = Draggable(target, "item-tile");
            var tabBtn = tile == null ? Draggable(target, "bank-tab-custom") : null;
            if (tile != null && sort == SortBy.Slots && editing == -2) { dragKind = DragKind.Item; dragItem = (string)tile.userData; dragSource = tile; }
            else if (tabBtn != null) { dragKind = DragKind.Tab; dragTab = (int)tabBtn.userData; dragSource = tabBtn; }
            else return;
            dragPointer = e.pointerId;
            pressX = lastX = e.position.x;
            pressY = lastY = e.position.y;
            pressTime = Time.unscaledTime;
            // Touch has to hold a tile or tab still before it lifts, so a swipe still scrolls the grid or the tab strip.
            touchPress = e.pointerType != "mouse";
        }

        void OnMove(PointerMoveEvent e)
        {
            if (dragKind == DragKind.None || e.pointerId != dragPointer) return;
            if (e.pressedButtons == 0 && !dragging) { dragKind = DragKind.None; return; }
            lastX = e.position.x;
            lastY = e.position.y;
            if (!dragging)
            {
                float dx = lastX - pressX, dy = lastY - pressY;
                if (dx * dx + dy * dy < DragThreshold * DragThreshold) return;
                if (touchPress) { dragKind = DragKind.None; return; } // moved before the hold: a scroll
                StartDrag();
            }
            MoveGhost();
            e.StopPropagation();
        }

        void OnUp(PointerUpEvent e)
        {
            if (dragKind == DragKind.None || e.pointerId != dragPointer) return;
            if (dragging)
            {
                lastX = e.position.x;
                lastY = e.position.y;
                Drop();
                suppressClick = true;
                e.StopPropagation();
            }
            CancelDrag();
        }

        void StartDrag()
        {
            dragging = true;
            scroll.CancelPress();
            HoverCard.CancelHold(); // lifting a tile isn't a hold for the wiki
            Root.CapturePointer(dragPointer);
            dragSource.AddToClassList("drag-source");
            if (dragKind == DragKind.Tab) { dragSource.AddToClassList("tab-dragging"); MoveTabLive(); return; } // the tab itself slides
            LiftItem();
            MoveGhost();
        }

        /// <summary>
        /// Tab drag: put the dragged tab after every other tab left of the pointer on its line (or on a line above),
        /// moving it in the row and in the save as it goes, so the others slide aside. Dropping anywhere keeps it.
        /// </summary>
        void MoveTabLive()
        {
            int want = 0;
            foreach (var c in customRow.Children())
            {
                if (c == dragSource) continue;
                var r = c.worldBound;
                if (r.yMax < lastY || (lastY >= r.y && r.x + r.width * 0.5f < lastX)) want++;
            }
            if (want == dragTab) return;
            var tabs = game.State.BankTabs;
            var openTab = custom >= 0 ? tabs[custom] : null;
            var editedTab = editing >= 0 ? tabs[editing] : null; // the open tab editor follows its tab
            if (!game.MoveBankTabTo(dragTab, want)) return;
            dragSource.RemoveFromHierarchy();
            customRow.Insert(want, dragSource);
            var count = customCounts[dragTab];
            customCounts.RemoveAt(dragTab);
            customCounts.Insert(want, count);
            dragTab = want;
            custom = openTab != null ? tabs.IndexOf(openTab) : -1;
            if (editedTab != null)
            {
                editing = tabs.IndexOf(editedTab);
                Ui.SetText(editTitle, "editing " + game.BankTabLabel(editing));
            }
            MarkTabs();
        }

        void MoveGhost()
        {
            if (dragKind == DragKind.Tab) { MoveTabLive(); return; }
            var t = DropTabAt(lastX, lastY);
            int at = t == null && OverGrid(lastX, lastY) ? SlotAt(lastX, lastY) : -1;
            overSlot = at >= 0;
            // Over a tab the others close up behind it; over nothing its old slot opens again.
            hole = overSlot ? at : t != null ? ShownTiles.Count - 1 : holeFrom;
            if (t == dropTarget) return;
            if (dropTarget != null) dropTarget.RemoveFromClassList("drop-target");
            dropTarget = t;
            if (dropTarget != null) dropTarget.AddToClassList("drop-target");
        }

        VisualElement DropTabAt(float x, float y)
        {
            foreach (var c in customRow.Children()) if (Inside(c, x, y)) return c;
            if (Inside(allBtn, x, y)) return allBtn;
            return addTabBtn.enabledSelf && Inside(addTabBtn, x, y) ? addTabBtn : null;
        }

        /// <summary>On the part of the grid you can see (not the tiles under the portrait item sheet).</summary>
        bool OverGrid(float x, float y)
        {
            return Inside(scroll, x, y) && !(sheetCover > 0 && Inside(detail, x, y));
        }

        void Drop()
        {
            // A tab was already moved while dragging; rebuild so each button's click opens its new index.
            if (dragKind == DragKind.Tab) { tabsVersion++; return; }
            var t = dropTarget;
            if (t == null)
            {
                if (overSlot && hole != holeFrom) game.MoveBankItemOnto(dragItem, (string)ShownTiles[hole].userData);
                Land(overSlot ? Landing.Float : Landing.Home, -1);
            }
            else
            {
                int tab = t == allBtn ? -1 : t == addTabBtn ? game.AddBankTab(game.Content.ItemName(dragItem), dragItem) : (int)t.userData;
                if (t == addTabBtn && tab < 0) { Land(Landing.Home, -1); return; }
                if (t == addTabBtn) tabsVersion++;
                game.MoveBankItem(dragItem, tab, -1);
                Land(Landing.Tab, tab);
            }
            dirty = detailDirty = true;
        }

        void CancelDrag()
        {
            if (dragging && dragKind == DragKind.Tab) tabsVersion++; // tabs moved live: rebuild even if the drag was cut short
            if (dragging && Root.HasPointerCapture(dragPointer)) Root.ReleasePointer(dragPointer);
            if (dragSource != null) { dragSource.RemoveFromClassList("drag-source"); dragSource.RemoveFromClassList("tab-dragging"); }
            if (dropTarget != null) dropTarget.RemoveFromClassList("drop-target");
            if (slotMark != null) slotMark.RemoveFromHierarchy();
            if (landing == Landing.None && ghost != null) { ghost.RemoveFromHierarchy(); ghost = null; } // cut short: no drop
            slotMark = dropTarget = dragSource = null;
            hole = holeFrom = -1;
            overSlot = false;
            dragging = false;
            dragKind = DragKind.None;
            dragPointer = -1;
        }
    }
}
