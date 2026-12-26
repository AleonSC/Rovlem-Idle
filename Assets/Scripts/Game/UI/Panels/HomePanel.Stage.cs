using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The Home's stage: one picture (Art/Home/outside, painted by Tools/ArtGen/art/house.py) with the four rooms set in
    /// the cut-open house. Drag to look around, the wheel, a pinch or + / - to zoom (whole pixels), the house button fits
    /// the room; the plan (bottom right, while the side window is shut) shows every room and goes to the one clicked.
    /// Everything in the picture is kept in art pixels (<see cref="Put"/>) and laid out again when the zoom changes; a
    /// pan only moves <see cref="world"/>.
    /// </summary>
    public sealed partial class HomePanel
    {
        // Art pixels; the numbers match house.py and construction.py.
        const float WorldW = 1760f, WorldH = 960f, HouseX = 592f, HouseY = 134f, Timber = 8f, Cell = 16f;
        const float RoomW = Home.Columns * Cell, RoomH = Home.Rows * Cell, WallH = Home.WallRows * Cell;
        const float CardPad = 5f, DrawerWidth = 354f, PortraitDrawer = 0.55f; // the last two as the map's drawer (skills.uss)
        const float DragSlop = 6f, GlowSize = 156f;

        /// <summary>One room in the picture: its layers from the back forward.</summary>
        sealed class RoomView
        {
            public string Id;
            /// <summary>Its top left corner in the picture, art px, and its place in the plan (0 or 1 across, 0..2 down).</summary>
            public float X, Y;
            public int PlanCol, PlanRow;
            public VisualElement Box, Back, Wall, Floor, Low, Grid, Up, Lights, Dark;
            /// <summary>The floor pieces in <see cref="Up"/> with the row their feet are on (art px), back to front.</summary>
            public readonly List<KeyValuePair<float, VisualElement>> Standing = new List<KeyValuePair<float, VisualElement>>();
            public VisualElement Tag, Plan, PlanDots;
            public Label TagText;
        }

        readonly List<RoomView> rooms = new List<RoomView>();
        /// <summary>Where each element is in its parent, in art px.</summary>
        readonly Dictionary<VisualElement, Rect> placed = new Dictionary<VisualElement, Rect>();
        VisualElement stage, view, world, outside, caption, plan, hotMark, pickedMark;
        Label captionText;
        float zoom = 1f, camX, camY; // the art px in the middle of the view
        float viewW, viewH;
        bool viewSet, fitted;
        /// <summary>The piece under the mouse, and how far across the view the pointer was last seen (px; NaN: off it).</summary>
        PlacedPiece hot;
        float pointerX = float.NaN;

        VisualElement BuildStage()
        {
            stage = Banner.Card("home-stage", "map-scene");
            view = Ui.Div("map-view", "home-view");
            world = Ui.Div("home-world");
            view.Add(world);
            outside = Ui.Div("home-art");
            world.Add(Put(outside, 0, 0, WorldW, WorldH));
            foreach (var r in Home.Rooms) BuildRoomView(r.Id);
            hotMark = Ui.Div("home-mark", "hot");
            pickedMark = Ui.Div("home-mark");
            world.Add(hotMark);
            world.Add(pickedMark);
            foreach (var v in rooms) // the names, over everything
            {
                v.Tag = Ui.Div("home-room-tag");
                v.TagText = Ui.Text("", "home-room-tag-text");
                v.Tag.Add(v.TagText);
                world.Add(v.Tag);
            }
            BuildHero();
            Ui.NoPicking(world); // the view takes every pointer and works out what's under it
            stage.Add(view);
            BindView();

            caption = Ui.Div("row", "map-caption", "home-caption");
            caption.Add(Banner.Gem("map-caption-gem"));
            captionText = Ui.Text("", "map-caption-text");
            caption.Add(captionText);
            caption.Add(Banner.Gem("map-caption-gem"));
            Ui.NoPicking(caption);
            stage.Add(caption);

            var zoomBox = Ui.Div("map-zoom");
            zoomBox.Add(Ui.IconBtn("icon_plus", () => ZoomStep(1, viewW / 2, viewH / 2), "Closer", "map-zoom-btn"));
            zoomBox.Add(Ui.IconBtn("icon_minus", () => ZoomStep(-1, viewW / 2, viewH / 2), "Further out", "map-zoom-btn"));
            zoomBox.Add(Ui.IconBtn(Art.Skill("home"), FitRoom, "The whole room", "map-zoom-btn", "map-zoom-art"));
            stage.Add(zoomBox);
            BuildPlan();
            stage.Add(BuildDrawerFrame());
            stage.Add(BuildShackCard());
            stage.RegisterCallback<GeometryChangedEvent>(e => FitStage(false));
            return stage;
        }

        void BuildRoomView(string id)
        {
            var v = new RoomView { Id = id, PlanCol = id == Home.Workshop ? 1 : 0, PlanRow = id == Home.Upstairs ? 0 : id == Home.Cellar ? 2 : 1 };
            v.X = HouseX + Timber + v.PlanCol * (RoomW + Timber);
            v.Y = HouseY + Timber + v.PlanRow * (RoomH + Timber);
            v.Box = Put(Ui.Div("home-room"), v.X, v.Y, RoomW, RoomH);
            v.Back = Layer(v, "home-art");
            v.Wall = Put(Ui.Div("home-art"), 0, 0, RoomW, WallH);
            v.Floor = Put(Ui.Div("home-art"), 0, WallH, RoomW, RoomH - WallH);
            v.Box.Add(v.Wall);
            v.Box.Add(v.Floor);
            v.Low = Layer(v, "home-layer"); // rugs, the trapdoor, then the wall pieces and doors
            v.Grid = Layer(v, "home-layer");
            v.Up = Layer(v, "home-layer");
            v.Lights = Layer(v, "home-layer");
            Art.Set(Layer(v, "home-art"), Art.Load("Home", "room_shade"));
            v.Dark = Layer(v, "home-dark");
            v.Dark.Add(Art.Sprite(Art.Load("Ui", "lock"), 0, "Locked", "home-dark-lock"));
            world.Add(v.Box);
            rooms.Add(v);
        }

        VisualElement Layer(RoomView v, string cls)
        {
            var e = Put(Ui.Div(cls), 0, 0, RoomW, RoomH);
            v.Box.Add(e);
            return e;
        }

        RoomView ViewOf(string id)
        {
            foreach (var v in rooms) if (v.Id == id) return v;
            return rooms[0];
        }

        // ---------------------------------------------------------------- layout in art pixels

        /// <summary>Places an element in its parent, in art px (a zero width or height: a 1 px line).</summary>
        VisualElement Put(VisualElement e, float x, float y, float w, float h)
        {
            var r = new Rect(x, y, w, h);
            Rect old;
            if (placed.TryGetValue(e, out old) && old == r) return e;
            placed[e] = r;
            Size(e, r);
            return e;
        }

        /// <summary>Art px to screen px at this zoom. Both edges are rounded, so neighbours always meet.</summary>
        void Size(VisualElement e, Rect r)
        {
            float x = Mathf.Round(r.x * zoom), y = Mathf.Round(r.y * zoom);
            e.style.position = Position.Absolute;
            e.style.left = x;
            e.style.top = y;
            e.style.width = Mathf.Max(1f, Mathf.Round(r.xMax * zoom) - x);
            e.style.height = Mathf.Max(1f, Mathf.Round(r.yMax * zoom) - y);
        }

        /// <summary>Empties a layer and forgets where its elements were.</summary>
        void Empty(VisualElement layer)
        {
            foreach (var c in layer.Children()) Forget(c);
            layer.Clear();
        }

        void Forget(VisualElement e)
        {
            placed.Remove(e);
            foreach (var c in e.Children()) Forget(c);
        }

        // ---------------------------------------------------------------- camera

        /// <summary>The view fills the card, less the side window. <paramref name="refit"/>: the side window opened or shut,
        /// so a fitted room is fitted again.</summary>
        void FitStage(bool refit)
        {
            float w = stage.layout.width - 2 * CardPad, h = stage.layout.height - 2 * CardPad;
            if (float.IsNaN(w) || w <= 0 || float.IsNaN(h) || h <= 0) return;
            bool drawer = open || Ruins;
            stage.EnableInClassList("drawer-open", drawer);
            if (drawer)
            {
                if (portrait) h = Mathf.Round(h * (1 - PortraitDrawer));
                else w -= DrawerWidth;
            }
            bool same = Mathf.Abs(w - viewW) < 0.5f && Mathf.Abs(h - viewH) < 0.5f;
            viewW = w;
            viewH = h;
            view.style.left = CardPad;
            view.style.top = CardPad;
            view.style.width = w;
            view.style.height = h;
            if (!viewSet || fitted && (refit || !same)) FitRoom();
            else ApplyCamera();
        }

        /// <summary>The largest whole zoom at which the room fits (upright phones: whatever fills the width).</summary>
        float RoomZoom()
        {
            float z = Mathf.Min((viewW + (portrait ? 0 : Timber)) / (RoomW + (portrait ? 4 : 0)), viewH / RoomH);
            return portrait ? Mathf.Clamp(z, 0.5f, 4f) : Mathf.Clamp(Mathf.Floor(z), 1f, 5f);
        }

        void FitRoom()
        {
            if (viewW <= 0) return; // the first layout does it
            var v = ViewOf(roomId);
            camX = v.X + RoomW / 2;
            camY = v.Y + RoomH / 2;
            viewSet = fitted = true;
            SetZoom(RoomZoom());
        }

        /// <summary>The zooms the wheel steps through; upright phones also have the room's own fit and the whole house.</summary>
        List<float> Zooms()
        {
            var z = new List<float> { 1, 2, 3, 4 };
            if (portrait)
            {
                z.Add(RoomZoom());
                z.Add(Mathf.Min(1f, viewW / (2 * RoomW + 6 * Timber)));
                z.Sort();
            }
            return z;
        }

        /// <summary>One step closer (1) or further out (-1), keeping what's at this point of the view where it is.</summary>
        void ZoomStep(int step, float x, float y)
        {
            float to = zoom;
            var all = Zooms();
            if (step > 0) { for (int i = all.Count - 1; i >= 0; i--) if (all[i] > zoom + 0.02f) to = all[i]; }
            else foreach (var z in all) if (z < zoom - 0.02f) to = z;
            if (to == zoom) return;
            float ax = ArtX(x), ay = ArtY(y);
            camX = ax - (x - viewW / 2) / to;
            camY = ay - (y - viewH / 2) / to;
            fitted = false;
            SetZoom(to);
        }

        void SetZoom(float to)
        {
            bool changed = to != zoom;
            zoom = to;
            if (changed) foreach (var kv in placed) Size(kv.Key, kv.Value);
            ApplyCamera();
        }

        /// <summary>Moves the picture under the view (never past its edges; centred when it's the smaller).</summary>
        void ApplyCamera()
        {
            float w = viewW / zoom, h = viewH / zoom;
            camX = w > WorldW ? WorldW / 2 : Mathf.Clamp(camX, w / 2, WorldW - w / 2);
            camY = h > WorldH ? WorldH / 2 : Mathf.Clamp(camY, h / 2, WorldH - h / 2);
            world.style.left = Mathf.Round(viewW / 2 - camX * zoom);
            world.style.top = Mathf.Round(viewH / 2 - camY * zoom);
            LayoutTags();
        }

        float ArtX(float x) { return camX + (x - viewW / 2) / zoom; }
        float ArtY(float y) { return camY + (y - viewH / 2) / zoom; }

        RoomView RoomAt(float artX, float artY)
        {
            if (Ruins) return null;
            foreach (var v in rooms)
                if (artX >= v.X && artX < v.X + RoomW && artY >= v.Y && artY < v.Y + RoomH) return v;
            return null;
        }

        // ---------------------------------------------------------------- the rooms and their pieces

        void BuildHouse(HashSet<string> open)
        {
            bool ruins = Ruins;
            Art.Set(outside, Art.Load("Home", ruins ? "outside_shack" : "outside"));
            world.EnableInClassList("home-unfound", !Shack.Learned(game.State));
            hot = null;
            foreach (var v in rooms)
            {
                bool isOpen = open.Contains(v.Id);
                Ui.Show(v.Box, !ruins || v.Id == Home.Hall);
                Art.Set(v.Back, Art.Load("Home", v.Id == Home.Hall ? HallArt() : "room_" + v.Id));
                SetDecor(v.Wall, v.Id, DecorKind.Wall);
                SetDecor(v.Floor, v.Id, DecorKind.Floor);
                Ui.Show(v.Dark, !isOpen);
                Empty(v.Grid);
                BuildPieces(v);
                Ui.SetText(v.TagText, Home.Room(v.Id).Name.ToUpperInvariant() + (isOpen ? "" : "  ·  NEEDS " + game.Content.ItemName(Home.Room(v.Id).Door).ToUpperInvariant()));
                v.Tag.EnableInClassList("locked", !isOpen);
                v.Plan.EnableInClassList("selected", v.Id == roomId);
                v.Plan.EnableInClassList("locked", !isOpen);
            }
            Ui.Show(plan, !ruins);
            BuildHeld();
            LayoutTags();
            RefreshMarks();
        }

        void SetDecor(VisualElement layer, string room, DecorKind kind)
        {
            var d = Decor.InRoom(game.State, room, kind);
            Art.Set(layer, d != null ? Art.Load("Home", "decor_" + d.Id) : null);
            Ui.Show(layer, d != null);
        }

        void BuildPieces(RoomView v)
        {
            Empty(v.Low);
            hero.RemoveFromHierarchy(); // it stands among the pieces: TickHero puts it back
            heroAt = -1;
            Empty(v.Up);
            Empty(v.Lights);
            v.PlanDots.Clear();
            v.Standing.Clear();
            var list = game.PiecesIn(v.Id);
            if (list == null) return;
            // Rugs, then the trapdoor, then what's on the wall; floor pieces from the wall forward.
            var order = new List<PlacedPiece>(list);
            Ui.StableSort(order, (a, b) => Depth(a).CompareTo(Depth(b)));
            foreach (var p in order)
            {
                var f = Home.Def(game.Content, p.ItemId);
                if (f == null) continue;
                Dot(v, f, p);
                if (p == heldFrom) continue; // it's in your hand
                var e = Piece(p.ItemId, f, p.Col, p.Row, p.Flip, p.Ribbons);
                if (f.Kind == FurnitureKind.Floor)
                {
                    v.Up.Add(e);
                    v.Standing.Add(new KeyValuePair<float, VisualElement>((p.Row + 1) * Cell, e));
                }
                else v.Low.Add(e);
                var light = Light(p.ItemId, f, p.Col, p.Row);
                if (light != null) v.Lights.Add(light);
            }
        }

        int Depth(PlacedPiece p)
        {
            var f = Home.Def(game.Content, p.ItemId);
            if (f == null || f.Kind == FurnitureKind.Rug) return 0;
            if (f.Kind == FurnitureKind.Floor) return 10 + p.Row;
            return f.Lies ? 1 : 2;
        }

        /// <summary>The square a piece's sprite fills in its room, art px: max(2, width) cells a side, centred on its cells. A
        /// floor piece stands a little up from its row's edge; a door at the foot of the wall.</summary>
        static Rect Box(FurnitureDef f, int col, int row)
        {
            if (f.Kind == FurnitureKind.Rug) return new Rect(col * Cell, row * Cell, f.Width * Cell, 2 * Cell);
            float size = Math.Max(2, f.Width) * Cell, x = (col + f.Width / 2f) * Cell - size / 2, y;
            if (f.Kind == FurnitureKind.Wall) y = row * Cell;
            else y = (row + 1) * Cell - size + (f.Kind == FurnitureKind.Floor ? -3 : f.Lies ? 6 : 3);
            return new Rect(x, y, size, size);
        }

        /// <summary>A piece as it stands in a room, at its size next to the others (its item icon fills its frame).</summary>
        static Texture2D PieceArt(string itemId)
        {
            return Art.Load("Home", "piece_" + itemId) ?? Art.Item(itemId);
        }

        /// <summary>A piece as it stands in a room: its shadow, its sprite and the ribbons on its pegs.</summary>
        VisualElement Piece(string itemId, FurnitureDef f, int col, int row, bool flip, string[] ribbons)
        {
            var b = Box(f, col, row);
            var e = Put(Ui.Div("home-piece"), b.x, b.y, b.width, b.height);
            if (f.Kind == FurnitureKind.Floor) e.Add(Put(Ui.Div("home-shadow"), b.width / 2 - f.Width * Cell / 2 + 1, b.height - 3, f.Width * Cell - 2, 4));
            else if (f.Kind == FurnitureKind.Wall && row > 0) // on the wall just behind it
            {
                var d = Drawn(itemId);
                e.Add(Put(Ui.Div("home-shadow", "wall"), d.x * b.width + 2, d.y * b.height + 3, d.width * b.width - 1, d.height * b.height));
            }
            var sprite = Put(Art.Sprite(PieceArt(itemId), 0, game.Content.ItemName(itemId), "home-piece-sprite"), 0, 0, b.width, b.height);
            if (flip) sprite.style.scale = new Scale(new Vector2(-1f, 1f));
            e.Add(sprite);
            if (ribbons != null)
                for (int i = 0; i < ribbons.Length; i++)
                    if (ribbons[i] != null)
                    {
                        // The pegs in the board's 32 px art (construction.py RIBBON_PEGS: one row at y 6; the grand board two, y 5 and 14).
                        float k = b.width / 32f, px = 9 + 7 * (i % 3), py = ribbons.Length <= 3 ? 6 : i < 3 ? 5 : 14;
                        e.Add(Put(Art.Sprite(Art.Item(ribbons[i]), 0, ribbons[i], "home-piece-sprite"), (px - 3.75f) * k, (py - 1.7f) * k, 8.5f * k, 8.5f * k));
                    }
            Ui.NoPicking(e);
            return e;
        }

        /// <summary>Firelight round a hearth, candlelight under the chandelier (null: it gives none).</summary>
        VisualElement Light(string itemId, FurnitureDef f, int col, int row)
        {
            bool fire = itemId.EndsWith("_hearth");
            if (!fire && itemId != "chandelier") return null;
            var b = Box(f, col, row);
            var e = Ui.Div("home-art", "home-glow");
            Art.Set(e, Art.Load("Home", "glow"));
            Ui.NoPicking(e);
            return Put(e, b.center.x - GlowSize / 2, b.y + b.height * (fire ? 0.75f : 0.4f) - GlowSize / 2, GlowSize, GlowSize);
        }

        /// <summary>The fires waver.</summary>
        void TickGlow()
        {
            float t = Time.unscaledTime;
            foreach (var v in rooms)
            {
                int i = 0;
                foreach (var e in v.Lights.Children()) e.style.opacity = 0.88f + 0.07f * Mathf.Sin(t * 5.9f + ++i * 2f) + 0.05f * Mathf.Sin(t * 14f + i);
            }
        }

        static readonly Dictionary<string, Rect> drawn = new Dictionary<string, Rect>();

        /// <summary>The part of a piece's art that is drawn, 0..1 (what a click on it hits, and its outline).</summary>
        static Rect Drawn(string itemId)
        {
            Rect r;
            if (drawn.TryGetValue(itemId, out r)) return r;
            r = new Rect(0, 0, 1, 1);
            var tex = PieceArt(itemId);
            if (tex != null && tex.isReadable) // it is (PixelArtImporter)
            {
                var px = tex.GetPixels32();
                int w = tex.width, h = tex.height, x0 = w, x1 = 0, y0 = h, y1 = 0;
                for (int i = 0; i < px.Length; i++)
                {
                    if (px[i].a < 40) continue;
                    int x = i % w, y = h - 1 - i / w; // rows run bottom up
                    x0 = Math.Min(x0, x);
                    x1 = Math.Max(x1, x + 1);
                    y0 = Math.Min(y0, y);
                    y1 = Math.Max(y1, y + 1);
                }
                if (x1 > x0) r = new Rect((float)x0 / w, (float)y0 / h, (float)(x1 - x0) / w, (float)(y1 - y0) / h);
            }
            return drawn[itemId] = r;
        }

        /// <summary>The drawn part of a placed piece, in its room's art px.</summary>
        static Rect Hit(PlacedPiece p, FurnitureDef f)
        {
            var b = Box(f, p.Col, p.Row);
            if (f.Kind == FurnitureKind.Rug) return b;
            var d = Drawn(p.ItemId);
            float x = p.Flip ? 1 - d.xMax : d.x;
            return new Rect(b.x + x * b.width, b.y + d.y * b.height, d.width * b.width, d.height * b.height);
        }

        /// <summary>The front piece at this point of the picture (null: none, or the room is closed), and its room.</summary>
        PlacedPiece PieceAt(float artX, float artY, out RoomView v)
        {
            v = RoomAt(artX, artY);
            var list = v != null ? game.PiecesIn(v.Id) : null;
            if (list == null) return null;
            PlacedPiece best = null;
            foreach (var p in list)
            {
                var f = Home.Def(game.Content, p.ItemId);
                if (f == null) continue;
                var r = Hit(p, f);
                float x = artX - v.X, y = artY - v.Y;
                if (x >= r.x && x < r.xMax && y >= r.y && y < r.yMax && (best == null || Depth(p) >= Depth(best))) best = p;
            }
            return best;
        }

        /// <summary>The outlines round the picked piece and the one under the mouse.</summary>
        void RefreshMarks()
        {
            Mark(pickedMark, open && heldId == null && show == Show.Piece ? picked : null);
            Mark(hotMark, heldId == null && hot != picked ? hot : null);
        }

        void Mark(VisualElement mark, PlacedPiece p)
        {
            var v = p != null ? RoomOf(p) : null;
            Ui.Show(mark, v != null);
            if (v == null) return;
            var r = Hit(p, Home.Def(game.Content, p.ItemId));
            Put(mark, v.X + r.x - 1, v.Y + r.y - 1, r.width + 2, r.height + 2);
        }

        /// <summary>The room a placed piece stands in (null: it was taken down).</summary>
        RoomView RoomOf(PlacedPiece p)
        {
            foreach (var v in rooms)
            {
                var list = game.PiecesIn(v.Id);
                if (list != null && list.Contains(p)) return v;
            }
            return null;
        }

        /// <summary>The rooms' names: on closed rooms always, on open ones when zoomed out to the whole house.</summary>
        void LayoutTags()
        {
            foreach (var v in rooms)
            {
                bool locked = v.Tag.ClassListContains("locked");
                Ui.Show(v.Tag, !Ruins && (locked || zoom < 1.5f));
                v.Tag.style.left = Mathf.Round((v.X + RoomW / 2) * zoom);
                v.Tag.style.top = Mathf.Round((v.Y + (locked ? RoomH / 2 + 36 / zoom : 14)) * zoom);
            }
        }

        // ---------------------------------------------------------------- the plan

        const float PlanCellW = 4f, PlanCellH = 3.8f;

        void BuildPlan()
        {
            plan = Ui.Div("home-plan");
            foreach (var v in rooms)
            {
                var id = v.Id;
                v.Plan = Ui.Div("home-plan-room");
                v.Plan.style.left = 8 + v.PlanCol * 73;
                v.Plan.style.top = 8 + v.PlanRow * 55;
                v.PlanDots = Ui.Div("home-plan-dots");
                v.PlanDots.pickingMode = PickingMode.Ignore;
                v.Plan.Add(v.PlanDots);
                v.Plan.Add(Art.Sprite(Art.Load("Ui", "lock"), 0, "Locked", "home-plan-lock"));
                HoverCard.Hint(v.Plan, "The " + Home.Room(id).Name);
                Ui.OnClick(v.Plan, e => Go(id));
                plan.Add(v.Plan);
            }
            stage.Add(plan);
        }

        void Dot(RoomView v, FurnitureDef f, PlacedPiece p)
        {
            var c = Home.Cells(f, p.Col, p.Row);
            var dot = Ui.Div("home-plan-dot", f.Kind == FurnitureKind.Door ? "door" : f.Kind == FurnitureKind.Rug ? "rug" : f.Kind == FurnitureKind.Wall ? "wall" : "floor");
            dot.style.left = c.Col * PlanCellW;
            dot.style.top = c.Row * PlanCellH;
            dot.style.width = c.Width * PlanCellW - 1;
            dot.style.height = Mathf.Max(3f, c.Height * PlanCellH - 1);
            dot.pickingMode = PickingMode.Ignore;
            v.PlanDots.Add(dot);
        }

        // ---------------------------------------------------------------- the hint

        void RefreshCaption()
        {
            bool bad = false;
            string text;
            if (Ruins) text = Shack.Learned(game.State) ? "The Abandoned Shack" : "Not found yet";
            else if (heldId != null)
            {
                var why = HeldProblem();
                bad = why != null;
                text = (why ?? (portrait ? "Tap a spot" : "Click to place")).TrimEnd('.') + "  ·  " + game.Content.ItemName(heldId);
            }
            else if (hot != null) text = game.Content.ItemName(hot.ItemId) + "  ·  click to change it";
            else if (!IsOpen(roomId)) text = "The " + Home.Room(roomId).Name + " is locked";
            else if (portrait) text = open ? "Drag a piece to move it" : "Tap a piece to change it";
            else text = open ? "Drag furniture to move it  ·  drag the room to look around" : "Click any piece to change it  ·  drag to look around, scroll to zoom";
            Ui.SetText(captionText, text);
            caption.EnableInClassList("bad", bad);
        }
    }
}
