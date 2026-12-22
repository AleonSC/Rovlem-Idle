using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Placing and moving: one piece is held at a time, from the bank or lifted from its spot. It shows in the room where it
    /// would go, over the grid it can stand on, its cells green (fits) or red (Home.PlaceProblem). A click or a drop puts it
    /// down; from the bank, the next one is held while there are more. With nothing held a drag pans the picture, or
    /// (while the side window is open) moves the piece it started on; a click picks a piece or goes to a room. Pieces are
    /// also dragged in from the side window's list.
    /// </summary>
    public sealed partial class HomePanel
    {
        /// <summary>The item held (null: none), the placed piece it was lifted from (null: from the bank), and where it is.</summary>
        string heldId;
        PlacedPiece heldFrom;
        int heldCol, heldRow;
        bool heldFlip;
        /// <summary>How it shows: the piece, its cells, its light.</summary>
        readonly List<VisualElement> heldParts = new List<VisualElement>();
        VisualElement heldPiece, heldCells;

        /// <summary>Pointers down on the view; the first one's press: where, the camera then, and the piece under it.</summary>
        readonly Dictionary<int, Vector2> pointers = new Dictionary<int, Vector2>();
        Vector2 pressAt;
        float pressCamX, pressCamY, pinchFrom, lastWheel;
        bool pressMoved, pinched;
        PlacedPiece pressPiece;

        // ---------------------------------------------------------------- holding

        /// <summary>Holds an item from the bank, at a free spot of the room shown. A door that can't go in this room (or a
        /// closed room) goes on to the last open one it can.</summary>
        void Hold(string itemId)
        {
            if (Home.RoomProblem(game.Content, game.State, roomId, itemId) != null)
                for (int i = Home.Rooms.Length - 1; i >= 0; i--)
                    if (Home.RoomProblem(game.Content, game.State, Home.Rooms[i].Id, itemId) == null)
                    {
                        roomId = Home.Rooms[i].Id;
                        heroMode = HeroMode.Away;
                        FitRoom();
                        break;
                    }
            heldId = itemId;
            heldFrom = null;
            heldFlip = false;
            FindSpot();
            dirty = true;
        }

        void FindSpot()
        {
            if (Home.FreeSpot(game.Content, game.State, roomId, heldId, out heldCol, out heldRow)) return;
            var f = Home.Def(game.Content, heldId);
            heldCol = (Home.Columns - f.Width) / 2;
            heldRow = Home.UsualRow(f);
        }

        /// <summary>Lifts a placed piece off its spot (it stays there until it's put down elsewhere).</summary>
        void Lift(PlacedPiece p)
        {
            var v = RoomOf(p);
            if (v == null) return;
            roomId = v.Id;
            show = Show.Piece;
            picked = p;
            heldId = p.ItemId;
            heldFrom = p;
            heldCol = p.Col;
            heldRow = p.Row;
            heldFlip = p.Flip;
            dirty = true;
        }

        /// <summary>Lets go: the piece stays in the bank, or where it stood.</summary>
        void LetGo()
        {
            if (heldId == null) return;
            heldId = null;
            heldFrom = null;
            dirty = true;
        }

        string HeldProblem()
        {
            return Home.PlaceProblem(game.Content, game.State, roomId, heldId, heldCol, heldRow, heldFrom != null ? game.PiecesIn(roomId).IndexOf(heldFrom) : -1);
        }

        /// <summary>Puts the held piece down where it shows.</summary>
        void PutDown()
        {
            if (heldId == null) return;
            string why;
            if (heldFrom != null)
            {
                var list = game.PiecesIn(roomId);
                int i = list != null ? list.IndexOf(heldFrom) : -1;
                why = game.MoveFurniture(roomId, i, heldCol, heldRow);
                if (why == null && heldFrom.Flip != heldFlip) game.FlipFurniture(roomId, i);
            }
            else why = game.PlaceFurniture(roomId, heldId, heldCol, heldRow, heldFlip);
            dirty = true;
            if (why != null) { toasts.Show(why, "toast-danger"); return; }
            AudioManager.Sfx("build", 0.5f);
            if (heldFrom == null && game.State.Bank.Count(heldId) > 0 && Home.RoomProblem(game.Content, game.State, roomId, heldId) == null)
            {
                FindSpot(); // the next one
                return;
            }
            if (heldFrom == null)
            {
                var list = game.PiecesIn(roomId);
                picked = list[list.Count - 1];
                show = Show.Piece;
            }
            heldId = null;
            heldFrom = null;
        }

        void Turn()
        {
            if (heldId != null) { heldFlip = !heldFlip; dirty = true; return; }
            var v = picked != null ? RoomOf(picked) : null;
            if (v != null) game.FlipFurniture(v.Id, game.PiecesIn(v.Id).IndexOf(picked));
        }

        /// <summary>Moves the held piece under this point of the view, into another open room too (a piece from the bank).</summary>
        void Aim(float x, float y)
        {
            float ax = ArtX(x), ay = ArtY(y);
            var over = RoomAt(ax, ay);
            bool moved = false;
            if (over != null && over.Id != roomId && heldFrom == null && IsOpen(over.Id))
            {
                roomId = over.Id;
                heroMode = HeroMode.Away;
                moved = true;
            }
            var v = ViewOf(roomId);
            var f = Home.Def(game.Content, heldId);
            int first, last;
            Home.RowRange(f, out first, out last);
            var size = Home.Cells(f, 0, last);
            bool down = f.Kind == FurnitureKind.Wall || f.Kind == FurnitureKind.Rug;
            float cy = (ay - v.Y) / Cell;
            int row = down ? Mathf.RoundToInt(cy - size.Height / 2f) : f.Lies ? Mathf.RoundToInt(cy) : Mathf.FloorToInt(cy + 0.7f);
            int col = Mathf.Clamp(Mathf.RoundToInt((ax - v.X) / Cell - f.Width / 2f), 0, Home.Columns - f.Width);
            row = Mathf.Clamp(row, first, last);
            if (moved) dirty = true;
            else if (col == heldCol && row == heldRow) return;
            heldCol = col;
            heldRow = row;
            if (!moved) { BuildHeld(); drawerDirty |= (HeldProblem() != null) != ribbonBlocked; }
        }

        /// <summary>Draws the held piece, its cells and the grid of rows it can go on.</summary>
        void BuildHeld()
        {
            foreach (var e in heldParts) { Forget(e); e.RemoveFromHierarchy(); }
            heldParts.Clear();
            heldPiece = heldCells = null;
            view.EnableInClassList("holding", heldId != null);
            foreach (var r in rooms) if (heldId == null || r.Id != roomId) Empty(r.Grid);
            if (heldId == null) return;
            var v = ViewOf(roomId);
            var f = Home.Def(game.Content, heldId);
            if (v.Grid.childCount == 0) BuildGrid(v, f);
            var c = Home.Cells(f, heldCol, heldRow);
            heldCells = Put(Ui.Div("home-cells", HeldProblem() == null ? "fits" : "blocked"), c.Col * Cell, c.Row * Cell, c.Width * Cell, c.Height * Cell);
            v.Grid.Add(Held(heldCells));
            heldPiece = Held(Piece(heldId, f, heldCol, heldRow, heldFlip, heldFrom != null ? heldFrom.Ribbons : null));
            heldPiece.AddToClassList("held");
            if (f.Kind != FurnitureKind.Floor) v.Grid.Add(heldPiece);
            heroAt = -1; // TickHero puts it, and a held floor piece, in their place among the others
            var light = Light(heldId, f, heldCol, heldRow);
            if (light != null) v.Lights.Add(Held(light));
        }

        VisualElement Held(VisualElement e) { heldParts.Add(e); Ui.NoPicking(e); return e; }

        void BuildGrid(RoomView v, FurnitureDef f)
        {
            int first, last;
            Home.RowRange(f, out first, out last);
            var top = Home.Cells(f, 0, first);
            var bottom = Home.Cells(f, 0, last);
            int from = top.Row, to = bottom.Row + bottom.Height;
            for (int c = 0; c <= Home.Columns; c++) v.Grid.Add(Put(Ui.Div("home-line"), c * Cell, from * Cell, 0, (to - from) * Cell));
            for (int r = from; r <= to; r++) v.Grid.Add(Put(Ui.Div("home-line"), 0, r * Cell, RoomW, 0));
            Ui.NoPicking(v.Grid);
        }

        // ---------------------------------------------------------------- the view's pointer

        void BindView()
        {
            view.RegisterCallback<PointerDownEvent>(ViewDown);
            view.RegisterCallback<PointerMoveEvent>(ViewMove);
            view.RegisterCallback<PointerUpEvent>(ViewUp);
            view.RegisterCallback<PointerCancelEvent>(e => { pointers.Clear(); pressPiece = null; });
            view.RegisterCallback<PointerLeaveEvent>(e =>
            {
                pointerX = float.NaN;
                if (hot == null) return;
                hot = null;
                RefreshMarks();
            });
            view.RegisterCallback<WheelEvent>(e =>
            {
                e.StopPropagation();
                if (Time.unscaledTime - lastWheel < 0.12f) return; // whole zooms: one a notch, not one an event
                lastWheel = Time.unscaledTime;
                ZoomStep(e.delta.y > 0 ? -1 : 1, e.localMousePosition.x, e.localMousePosition.y);
            });
        }

        void ViewDown(PointerDownEvent e)
        {
            bool mouse = e.pointerType == UnityEngine.UIElements.PointerType.mouse;
            if (mouse && e.button == 1) { LetGo(); return; }
            if (mouse && e.button != 0) return;
            Vector2 at = e.localPosition;
            pointers[e.pointerId] = at;
            view.CapturePointer(e.pointerId); // a drag may end off the view
            if (pointers.Count == 2) { pinchFrom = PinchSpan(); pinched = true; return; }
            if (pointers.Count > 2) return;
            pinched = pressMoved = false;
            pressAt = at;
            pressCamX = camX;
            pressCamY = camY;
            RoomView v;
            pressPiece = open && heldId == null ? PieceAt(ArtX(at.x), ArtY(at.y), out v) : null;
            pointerX = at.x;
            if (heldId != null) Aim(at.x, at.y);
        }

        void ViewMove(PointerMoveEvent e)
        {
            Vector2 at = e.localPosition;
            pointerX = at.x;
            if (pointers.ContainsKey(e.pointerId))
            {
                pointers[e.pointerId] = at;
                if (pointers.Count >= 2)
                {
                    // Whole zooms, so a pinch steps each time the fingers have moved this much apart or together.
                    float span = PinchSpan();
                    if (Mathf.Abs(span - pinchFrom) > 50f) { ZoomStep(span > pinchFrom ? 1 : -1, viewW / 2, viewH / 2); pinchFrom = span; }
                    return;
                }
                if (pinched) return; // the finger left over from a pinch
                if (!pressMoved)
                {
                    if ((at - pressAt).magnitude < DragSlop) return;
                    pressMoved = true;
                    if (pressPiece != null) Lift(pressPiece);
                }
                if (heldId != null) { Aim(at.x, at.y); return; }
                camX = pressCamX - (at.x - pressAt.x) / zoom;
                camY = pressCamY - (at.y - pressAt.y) / zoom;
                fitted = false;
                ApplyCamera();
                return;
            }
            if (heldId != null) { Aim(at.x, at.y); return; }
            RoomView v;
            var over = PieceAt(ArtX(at.x), ArtY(at.y), out v);
            if (over == hot) return;
            hot = over;
            RefreshMarks();
        }

        void ViewUp(PointerUpEvent e)
        {
            if (view.HasPointerCapture(e.pointerId)) view.ReleasePointer(e.pointerId);
            if (!pointers.Remove(e.pointerId) || pointers.Count > 0 || pinched) return;
            if (heldId != null) { PutDown(); return; }
            if (!pressMoved) ClickView(pressAt);
        }

        /// <summary>A click on the picture: a piece is picked, another room gone to, a closed one's door shown.</summary>
        void ClickView(Vector2 at)
        {
            if (Ruins) return;
            RoomView v;
            var p = PieceAt(ArtX(at.x), ArtY(at.y), out v);
            if (p != null)
            {
                if (roomId != v.Id) { roomId = v.Id; heroMode = HeroMode.Away; }
                OpenDrawer();
                Pick(p);
            }
            else if (v != null && (v.Id != roomId || !IsOpen(v.Id))) Go(v.Id);
            else if (show == Show.Piece) { show = Show.None; picked = null; dirty = true; }
        }

        float PinchSpan()
        {
            Vector2 a = Vector2.zero, b = Vector2.zero;
            int i = 0;
            foreach (var p in pointers.Values) { if (i == 0) a = p; else if (i == 1) b = p; i++; }
            return (a - b).magnitude;
        }

        // ---------------------------------------------------------------- dragging in from the list

        const float TileThreshold = 5f;

        bool dragging, suppressClick;
        int dragPointer = -1;
        string dragItem;
        Vector2 dragPress;
        VisualElement dragGhost;

        /// <summary>Handled on Root, the bank's pattern (BankPanel.Drag.cs).</summary>
        void BindDrag()
        {
            Root.RegisterCallback<PointerDownEvent>(TileDown, TrickleDown.TrickleDown);
            Root.RegisterCallback<PointerMoveEvent>(TileMove, TrickleDown.TrickleDown);
            Root.RegisterCallback<PointerUpEvent>(TileUp, TrickleDown.TrickleDown);
        }

        void TileDown(PointerDownEvent e)
        {
            suppressClick = false;
            if (!open || dragPointer >= 0) return;
            var t = e.target as VisualElement;
            while (t != null && !t.ClassListContains("home-tile")) t = t.parent;
            var id = t != null ? t.userData as string : null;
            if (id == null || game.State.Bank.Count(id) <= 0) return;
            dragItem = id;
            dragPointer = e.pointerId;
            dragPress = e.position;
        }

        void TileMove(PointerMoveEvent e)
        {
            if (dragPointer < 0 || e.pointerId != dragPointer) return;
            if (e.pressedButtons == 0 && !dragging) { CancelDrag(); return; }
            Vector2 at = e.position;
            if (!dragging)
            {
                if ((at - dragPress).magnitude < TileThreshold) return;
                dragging = true;
                HoverCard.CancelHold();
                Root.CapturePointer(dragPointer);
                show = Show.Item;
                pickedId = dragItem;
                picked = null;
                Hold(dragItem);
                dragGhost = Art.Sprite(Art.Item(dragItem), 0, dragItem, "home-drag-ghost");
                dragGhost.pickingMode = PickingMode.Ignore;
                Root.Add(dragGhost);
            }
            var r = Root.worldBound;
            dragGhost.style.left = at.x - r.x - 24;
            dragGhost.style.top = at.y - r.y - 24;
            bool over = OverView(at);
            Ui.Show(dragGhost, !over); // the room shows it from here
            if (over && heldId != null) Aim(at.x - view.worldBound.x, at.y - view.worldBound.y);
            e.StopPropagation();
        }

        void TileUp(PointerUpEvent e)
        {
            if (dragPointer < 0 || e.pointerId != dragPointer) return;
            if (dragging)
            {
                if (OverView(e.position)) PutDown();
                else LetGo();
                suppressClick = true;
                e.StopPropagation();
            }
            CancelDrag();
        }

        bool OverView(Vector2 at)
        {
            var r = view.worldBound;
            return at.x >= r.x && at.x < r.xMax && at.y >= r.y && at.y < r.yMax;
        }

        void CancelDrag()
        {
            if (dragging && Root.HasPointerCapture(dragPointer)) Root.ReleasePointer(dragPointer);
            if (dragGhost != null) dragGhost.RemoveFromHierarchy();
            dragGhost = null;
            dragging = false;
            dragPointer = -1;
        }
    }
}
