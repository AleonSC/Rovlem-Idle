using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The Home (Home.cs), opened from the top bar's house icon: the rooms as tabs, the open room drawn as a strip
    /// (backdrop plus the placed furniture), what the house gives, and Edit mode: tap a piece in the tray, then a spot
    /// in the room (green fits, red doesn't); tap a placed piece to move or take it down. Tapping a Ribbon Board opens
    /// its popup to hang ribbons. Tray pieces can also be dragged into the room (HomePanel.Drag.cs). Your character walks
    /// about the room and steps out of the way while you place things (HomePanel.Hero.cs). mockups/homestead.
    /// </summary>
    public sealed partial class HomePanel : Panel
    {
        /// <summary>The room art's size in native pixels (Art/Home/room_*): 17 columns of 16 px, 48 high.</summary>
        const float RoomW = Home.Columns * 16f, RoomH = 48f, FloorLine = 44f;

        readonly Game game;
        readonly Carousel scroll;
        /// <summary>Everything drawn in the room with its kind and column, laid out again in pixels when the room resizes.</summary>
        readonly List<KeyValuePair<VisualElement, KeyValuePair<FurnitureDef, int>>> laid = new List<KeyValuePair<VisualElement, KeyValuePair<FurnitureDef, int>>>();
        readonly Toasts toasts;
        /// <summary>Opens a sidebar panel by key (the shack card's Open Cartography / Open Construction).</summary>
        readonly Action<string> select;
        readonly VisualElement tabs, stage, room, pieces, ghost, grid, effects, editBar, trayCard, tray, chips, pickedBox;
        readonly Label status, pieceCount;
        readonly Button editBtn, clearBtn;
        string roomId = Home.Hall;
        bool editing;
        /// <summary>Edit mode: the tray item picked to place (null), or the placed piece picked to move (index, -1).</summary>
        string placing;
        int moving = -1;
        /// <summary>Tray filter: null = all, else a kind.</summary>
        FurnitureKind? filter;
        long stamp = -1;
        bool dirty = true;
        /// <summary>The open Ribbon Board popup's body and its piece, rebuilt when the house changes.</summary>
        VisualElement boardBody;
        int boardIndex = -1;
        string boardRoom;

        public HomePanel(Game game, Toasts toasts, Action<string> select) : base("panel", "home-panel")
        {
            this.game = game;
            this.toasts = toasts;
            this.select = select;
            VisualElement left, right, col;
            Root.Add(Banner.Head(Art.Sprite(Art.Skill("home"), 0, "Home"), "Home", out left, out right, out col));
            pieceCount = Ui.Text("", "dim", "small", "home-count");
            left.Add(pieceCount);
            editBtn = Ui.Btn("Edit", ToggleEdit, "btn-primary", "btn-small", "home-edit-btn");
            right.Add(editBtn);
            col.Add(Ui.Text("Your house. Build furniture with Construction and place it here; Edit also sells wallpaper and floors.", "dim"));

            tabs = Ui.Div("row", "home-tabs");
            Root.Add(tabs);

            scroll = new Carousel("panel-scroll", "home-scroll");
            var bodyCol = Ui.Div("home-body"); // one column in the carousel, as the Reaper's Hall: cards keep their height
            stage = Banner.Card("home-stage");
            room = Ui.Div("home-room");
            room.RegisterCallback<GeometryChangedEvent>(e => FitHeight());
            AddDecorLayers();
            pieces = Layer(Ui.Div("home-pieces"));
            room.Add(pieces);
            BuildHero();
            grid = Layer(Ui.Div("home-grid"));
            grid.pickingMode = PickingMode.Ignore;
            for (int i = 0; i < Home.Columns; i++) { var cell = Ui.Div("home-cell"); cell.pickingMode = PickingMode.Ignore; grid.Add(cell); }
            room.Add(grid);
            ghost = Ui.Div("home-ghost");
            ghost.style.position = Position.Absolute;
            ghost.pickingMode = PickingMode.Ignore;
            room.Add(ghost);
            room.RegisterCallback<PointerMoveEvent>(e => { if (!dragging) Hover(e.localPosition.x); });
            room.RegisterCallback<PointerLeaveEvent>(e => { if (!dragging) Ui.Show(ghost, false); });
            room.RegisterCallback<PointerDownEvent>(e => TapRoom(e.localPosition.x));
            stage.Add(room);
            status = Ui.Text("", "dim", "small", "home-status");
            stage.Add(status);
            editBar = Ui.Div("row", "home-edit-bar");
            pickedBox = Ui.Div("row", "home-picked");
            editBar.Add(pickedBox);
            editBar.Add(Ui.Div("home-fill"));
            clearBtn = Ui.Btn("Clear room", ClearRoom, "btn-danger", "btn-small");
            editBar.Add(clearBtn);
            stage.Add(editBar);
            bodyCol.Add(stage);
            bodyCol.Add(BuildShackCard());

            trayCard = Banner.DimCard("home-tray-card");
            trayCard.Add(Banner.Section("Your furniture", "in the bank"));
            chips = Ui.Div("row", "chip-row", "home-chips");
            trayCard.Add(chips);
            tray = Ui.Div("row", "home-tray");
            trayCard.Add(tray);
            bodyCol.Add(trayCard);
            bodyCol.Add(BuildDecorCard());

            var give = Banner.DimCard("home-effects-card");
            give.Add(Banner.Section("What your home gives", null));
            effects = Ui.Div("home-effects");
            give.Add(effects);
            bodyCol.Add(give);
            scroll.Add(bodyCol);
            Root.Add(scroll);
            BindDrag();
        }

        public override void OnShow() { dirty = true; heroMode = HeroMode.Away; } // the character walks in again

        public override void OnHide()
        {
            CancelDrag();
            if (editing) ToggleEdit();
        }

        public override void Refresh()
        {
            TickHero(Mathf.Min(Time.unscaledDeltaTime, 0.1f));
            var s = new Stamp().Add(game.HomeVersion).Add(game.State.Bank.Version).Add(game.State.PoisExplored.Count)
                .Add(game.State.MapCharted.Count).Add(game.State.Skill(Cartography.SkillId).Level); // the shack card's steps
            if (s.Changed(ref stamp)) dirty = true;
            if (!dirty) return;
            dirty = false;
            Build();
            if (boardBody != null) BuildBoard();
        }

        void FitHeight()
        {
            float w = room.resolvedStyle.width;
            if (float.IsNaN(w) || w <= 0) return;
            float h = Mathf.Round(w * RoomH / RoomW);
            if (Math.Abs(room.resolvedStyle.height - h) > 0.5f) room.style.height = h;
            Layout();
        }

        /// <summary>An absolute layer over the whole room, sized in pixels by <see cref="Layout"/> (percent sizes
        /// inside the room came out as zero in Unity, hiding every piece).</summary>
        static VisualElement Layer(VisualElement e)
        {
            e.style.position = Position.Absolute;
            e.style.left = 0f;
            e.style.top = 0f;
            return e;
        }

        /// <summary>The room's inner width in pixels (the art's 272 px scaled), or 0 before the first layout.</summary>
        float InnerWidth()
        {
            float w = room.contentRect.width;
            return float.IsNaN(w) || w <= 0 ? 0 : w;
        }

        /// <summary>Sizes the layers to the room and puts every piece at its column, in pixels.</summary>
        void Layout()
        {
            float w = InnerWidth();
            if (w <= 0) return;
            float h = w * RoomH / RoomW;
            foreach (var layer in new[] { pieces, grid }) { layer.style.width = w; layer.style.height = h; }
            LayoutDecor(w, h);
            foreach (var kv in laid) Place(kv.Key, kv.Value.Key, kv.Value.Value);
        }

        // ---------------------------------------------------------------- build

        void Build()
        {
            var open = Home.OpenRooms(game.Content, game.State);
            if (!open.Contains(roomId)) roomId = Home.Hall;
            Ui.SetText(pieceCount, Plural(game.State.Home.PieceCount, "piece") + " placed");
            BuildTabs(open);
            BuildRoom();
            BuildEdit();
            BuildDecor();
            BuildEffects();
            BuildShack();
        }

        void BuildTabs(HashSet<string> open)
        {
            tabs.Clear();
            foreach (var r in Home.Rooms)
            {
                var id = r.Id;
                bool isOpen = open.Contains(id);
                var t = Ui.Btn(isOpen ? r.Name : r.Name + " (locked)", () => { if (roomId != id) heroMode = HeroMode.Away; roomId = id; moving = -1; dirty = true; }, "tab", "home-tab");
                t.EnableInClassList("selected", id == roomId);
                t.EnableInClassList("locked", !isOpen);
                t.SetEnabled(isOpen);
                if (!isOpen && r.Door != null)
                {
                    var door = game.Content.Item(r.Door);
                    HoverCard.Hint(t, "Place a " + (door != null ? door.Name : r.Door) + " to open the " + r.Name + ".");
                }
                tabs.Add(t);
            }
        }

        void BuildRoom()
        {
            var tex = Art.Load("Home", RoomArt());
            room.style.backgroundImage = tex != null ? new StyleBackground(tex) : new StyleBackground(StyleKeyword.None);
            room.EnableInClassList("editing", editing);
            pieces.Clear();
            laid.Clear();
            var list = game.PiecesIn(roomId);
            if (list != null)
            {
                // Rugs first, then wall pieces, then floor pieces and doors on top.
                for (int pass = 0; pass < 3; pass++)
                    for (int i = 0; i < list.Count; i++)
                    {
                        var f = Home.Def(game.Content, list[i].ItemId);
                        if (f == null) continue;
                        int layer = f.Kind == FurnitureKind.Rug ? 0 : f.Kind == FurnitureKind.Wall ? 1 : 2;
                        if (layer == pass) pieces.Add(Piece(list[i], f, i));
                    }
            }
            Ui.Show(grid, editing);
            Ui.Show(ghost, false);
            string hint;
            if (!editing) hint = list == null && Shack.Repaired(game.State) ? "An empty room. Press Edit to place furniture." : null;
            else if (placing != null) hint = "Tap a spot in the room to place it.";
            else if (moving >= 0) hint = "Tap a spot to move it there.";
            else hint = "Pick a piece below, or tap one in the room.";
            Ui.SetText(status, hint ?? "");
            Ui.Show(status, hint != null);
        }

        /// <summary>A placed piece: its sprite, a square max(2, width) cells wide, centred on its cells; floor pieces
        /// stand on the floor line, rugs lie on the floor, wall pieces hang near the top. Ribbons show on Displays.</summary>
        VisualElement Piece(PlacedPiece p, FurnitureDef f, int index)
        {
            var it = game.Content.Item(p.ItemId);
            var e = Art.Sprite(Art.Item(p.ItemId), 0, it != null ? it.Name : p.ItemId, "home-piece");
            e.style.position = Position.Absolute;
            laid.Add(new KeyValuePair<VisualElement, KeyValuePair<FurnitureDef, int>>(e, new KeyValuePair<FurnitureDef, int>(f, p.Col)));
            Place(e, f, p.Col);
            e.EnableInClassList("picked", editing && index == moving);
            e.EnableInClassList("board", f.Pegs > 0);
            if (p.Ribbons != null)
            {
                var row = Ui.Div("row", "home-piece-ribbons");
                row.EnableInClassList("grand", p.Ribbons.Length > 3);
                row.pickingMode = PickingMode.Ignore;
                foreach (var r in p.Ribbons)
                {
                    var rib = r != null ? Art.Sprite(Art.Item(r), 0, r, "home-ribbon") : Ui.Div("home-peg");
                    rib.pickingMode = PickingMode.Ignore;
                    row.Add(rib);
                }
                e.Add(row);
            }
            HoverCard.Hint(e, it != null ? it.Name + (f.Pegs > 0 && !editing ? ": tap to hang ribbons" : "") : p.ItemId);
            Ui.OnClick(e, ev =>
            {
                if (editing && placing != null) return; // placing: the tap goes to the room under it
                ev.StopPropagation();
                if (editing)
                {
                    placing = null;
                    moving = moving == index ? -1 : index;
                    dirty = true;
                }
                else if (f.Pegs > 0) OpenBoard(roomId, index);
            });
            // A tap on a piece picks it, not the spot under it (unless a tray piece is being placed).
            e.RegisterCallback<PointerDownEvent>(ev => { if (placing == null) ev.StopPropagation(); });
            return e;
        }

        /// <summary>Positions a sprite element (a piece or the ghost) for a piece of this kind at a column, in pixels
        /// from the room's width (<see cref="Layout"/> runs it again when the room resizes).</summary>
        void Place(VisualElement e, FurnitureDef f, int col)
        {
            float px = InnerWidth() / RoomW; // screen pixels per art pixel
            if (px <= 0) return; // laid out on the room's first GeometryChanged
            float size = Math.Max(2, f.Width) * 16f;
            float centre = (col + f.Width / 2f) * 16f;
            float top;
            if (f.Kind == FurnitureKind.Wall) top = 4f;
            else if (f.Kind == FurnitureKind.Rug) top = RoomH - size;
            else top = FloorLine - size;
            e.style.left = Mathf.Round((centre - size / 2f) * px);
            e.style.width = Mathf.Round(size * px);
            e.style.top = Mathf.Round(top * px);
            e.style.height = Mathf.Round(size * px);
        }

        // ---------------------------------------------------------------- edit mode

        void ToggleEdit()
        {
            if (!editing && !Shack.Repaired(game.State)) return; // the shack is furnished once it's repaired
            editing = !editing;
            placing = null;
            moving = -1;
            Ui.SetText(editBtn, editing ? "Done" : "Edit");
            dirty = true;
        }

        /// <summary>The piece being placed or moved, with the column a tap at x (room-local pixels) would put it at.</summary>
        FurnitureDef Held(float x, out int col, out string itemId)
        {
            itemId = placing;
            if (itemId == null && moving >= 0)
            {
                var list = game.PiecesIn(roomId);
                if (list != null && moving < list.Count) itemId = list[moving].ItemId;
            }
            col = -1;
            var f = itemId != null ? Home.Def(game.Content, itemId) : null;
            float w = InnerWidth();
            if (f == null || w <= 0) return null;
            int cell = (int)Math.Floor(x / w * Home.Columns);
            col = Math.Max(0, Math.Min(Home.Columns - f.Width, cell - (f.Width - 1) / 2));
            return f;
        }

        void Hover(float x)
        {
            if (!editing) return;
            int col;
            string itemId;
            var f = Held(x, out col, out itemId);
            if (f == null) { Ui.Show(ghost, false); return; }
            Place(ghost, f, col);
            bool fits = Home.PlaceProblem(game.Content, game.State, roomId, itemId, col, placing != null ? -1 : moving) == null;
            ghost.EnableInClassList("fits", fits);
            ghost.EnableInClassList("blocked", !fits);
            Art.Set(ghost, Art.Item(itemId));
            Ui.Show(ghost, true);
        }

        void TapRoom(float x)
        {
            if (!editing || dragging) return;
            int col;
            string itemId;
            var f = Held(x, out col, out itemId);
            if (f == null) return;
            string why;
            if (placing != null)
            {
                why = game.PlaceFurniture(roomId, itemId, col);
                if (why == null)
                {
                    AudioManager.Sfx("build", 0.5f);
                    if (game.State.Bank.Count(itemId) <= 0) placing = null; // keep placing while you have more
                }
            }
            else
            {
                why = game.MoveFurniture(roomId, moving, col);
                if (why == null) moving = -1;
            }
            if (why != null) toasts.Show(why, "toast-danger");
            dirty = true;
        }

        void PickUp()
        {
            if (moving < 0) return;
            var why = game.PickUpFurniture(roomId, moving);
            if (why != null) toasts.Show(why, "toast-danger");
            else moving = -1;
            dirty = true;
        }

        void ClearRoom()
        {
            int n = game.ClearRoom(roomId);
            moving = -1;
            if (n > 0) toasts.Show(Plural(n, "piece") + " back in the bank.", "toast-info");
            if (game.PiecesIn(roomId) != null) toasts.Show("A door stays while the room behind it has furniture.", "toast-danger");
            dirty = true;
        }

        void BuildEdit()
        {
            Ui.Show(editBar, editing);
            Ui.Show(trayCard, editing);
            if (!editing) return;
            clearBtn.SetEnabled(game.PiecesIn(roomId) != null);
            // The picked piece: its name and, for a placed one, Take down.
            pickedBox.Clear();
            var list = game.PiecesIn(roomId);
            if (list == null || moving >= list.Count) moving = -1;
            string id = placing ?? (moving >= 0 ? list[moving].ItemId : null);
            if (id != null)
            {
                var it = game.Content.Item(id);
                pickedBox.Add(Art.Sprite(Art.Item(id), Art.Px1, it != null ? it.Name : id, "home-picked-icon"));
                pickedBox.Add(Ui.Text(it != null ? it.Name : id, "home-picked-name"));
                if (moving >= 0) pickedBox.Add(Ui.Btn("Take down", PickUp, "btn-danger", "btn-small"));
                pickedBox.Add(Ui.Btn("Cancel", () => { placing = null; moving = -1; dirty = true; }, "btn-ghost", "btn-small"));
            }

            chips.Clear();
            Chip("All", null);
            Chip("Floor", FurnitureKind.Floor);
            Chip("Wall", FurnitureKind.Wall);
            Chip("Rugs", FurnitureKind.Rug);
            Chip("Doors", FurnitureKind.Door);

            tray.Clear();
            int shown = 0;
            foreach (var stack in game.State.Bank.Items)
            {
                var f = Home.Def(game.Content, stack.ItemId);
                if (f == null || stack.Count <= 0 || (filter.HasValue && f.Kind != filter.Value)) continue;
                tray.Add(TrayItem(stack.ItemId, stack.Count, f));
                shown++;
            }
            if (shown == 0) tray.Add(Ui.Text(filter.HasValue ? "None of these in the bank." : "No furniture in the bank. Build some with Construction.", "dim", "small"));
        }

        void Chip(string label, FurnitureKind? kind)
        {
            var c = Ui.Div("chip");
            c.Add(Ui.Text(label, "chip-label"));
            c.EnableInClassList("selected", filter == kind);
            Ui.OnClick(c, e => { filter = kind; dirty = true; });
            chips.Add(c);
        }

        VisualElement TrayItem(string id, long count, FurnitureDef f)
        {
            var it = game.Content.Item(id);
            var e = Banner.Well(Art.Sprite(Art.Item(id), 0, it != null ? it.Name : id), "home-tray-item");
            e.userData = id; // what a drag lifts (HomePanel.Drag.cs)
            e.EnableInClassList("selected", placing == id);
            if (count > 1) e.Add(Ui.Text(Format.Whole(count), "home-tray-count"));
            string where = f.Kind == FurnitureKind.Wall ? "on the wall" : f.Kind == FurnitureKind.Rug ? "a rug" : f.Kind == FurnitureKind.Door ? "a door" : "on the floor";
            string hint = (it != null ? it.Name : id) + ": " + where + ", " + Plural(f.Width, "cell") + " wide";
            if (f.Pegs > 0) hint += ", " + Plural(f.Pegs, "ribbon peg");
            if (f.Opens != null) hint += ", opens the " + Home.Room(f.Opens).Name;
            HoverCard.Hint(e, hint + ".");
            Ui.OnClick(e, ev =>
            {
                if (suppressClick) { suppressClick = false; return; } // the end of a drag
                placing = placing == id ? null : id;
                moving = -1;
                dirty = true;
            });
            return e;
        }

        // ---------------------------------------------------------------- effects

        void BuildEffects()
        {
            effects.Clear();
            var hung = Home.HungRibbons(game.State);
            int rooms = Home.OpenRooms(game.Content, game.State).Count;
            effects.Add(Ui.Text(rooms + " of " + Home.Rooms.Length + " rooms open.", "small"));
            if (hung.Count == 0)
            {
                effects.Add(Ui.Text("Hang a monster's ribbon on a Ribbon Board for more damage against it. Ribbons drop rarely in fights.", "dim", "small"));
                return;
            }
            foreach (var id in hung)
            {
                var it = game.Content.Item(id);
                var m = it != null && it.RibbonOf != null ? game.Content.Monster(it.RibbonOf) : null;
                if (m == null) continue;
                var row = Ui.Div("row", "home-effect");
                row.Add(Art.Sprite(Art.Item(id), Art.Px1, it.Name, "home-effect-icon"));
                row.Add(Ui.Text("+" + Format.Percent(Home.RibbonBonus(game.Content, game.State, m)) + " damage against the " + m.Name, "small"));
                effects.Add(row);
            }
        }

        // ---------------------------------------------------------------- Ribbon Board popup

        void OpenBoard(string inRoom, int index)
        {
            var list = game.PiecesIn(inRoom);
            if (list == null || index >= list.Count) return;
            var it = game.Content.Item(list[index].ItemId);
            boardRoom = inRoom;
            boardIndex = index;
            boardBody = Ui.Div("home-board");
            var body = boardBody;
            BuildBoard();
            Popup.Open(Root, Art.Item(list[index].ItemId), it != null ? it.Name : "Ribbon Board",
                Ui.Text("Each ribbon adds damage against its monster.", "dim"), body, "home-board-popup");
            body.RegisterCallback<DetachFromPanelEvent>(e => { if (boardBody == body) boardBody = null; });
        }

        void BuildBoard()
        {
            var list = game.PiecesIn(boardRoom);
            boardBody.Clear();
            if (list == null || boardIndex >= list.Count || list[boardIndex].Ribbons == null)
            {
                boardBody.Add(Ui.Text("This board was taken down.", "dim"));
                return;
            }
            var p = list[boardIndex];
            var pegs = Ui.Div("row", "home-board-pegs");
            int free = -1;
            for (int i = 0; i < p.Ribbons.Length; i++)
            {
                int peg = i;
                var slot = Banner.DimCard("home-board-peg");
                var r = p.Ribbons[i];
                if (r == null)
                {
                    if (free < 0) free = i;
                    slot.Add(Ui.Div("home-peg", "home-peg-big"));
                    slot.Add(Ui.Text("Empty", "dim", "small"));
                }
                else
                {
                    var it = game.Content.Item(r);
                    slot.Add(Art.Sprite(Art.Item(r), Art.Px2, it != null ? it.Name : r));
                    slot.Add(Ui.Text(it != null ? it.Name : r, "small", "home-board-name"));
                    slot.Add(Ui.Btn("Take down", () => { game.TakeDownRibbon(boardRoom, boardIndex, peg); dirty = true; }, "btn-ghost", "btn-small"));
                }
                pegs.Add(slot);
            }
            boardBody.Add(pegs);

            boardBody.Add(Banner.Section("Ribbons in the bank", null));
            int found = 0, total = 0, inBank = 0;
            foreach (var m in game.Content.MonsterList)
            {
                total++;
                var id = Home.RibbonId(m.Id);
                if (game.OwnedCount(id) > 0) found++;
                if (game.State.Bank.Count(id) <= 0) continue;
                inBank++;
                var row = Ui.Div("row", "home-board-row");
                var it = game.Content.Item(id);
                row.Add(Art.Sprite(Art.Item(id), Art.Px1, it != null ? it.Name : id));
                row.Add(Ui.Text(it != null ? it.Name : id, "home-board-row-name"));
                var hang = Ui.Btn("Hang", () =>
                {
                    var why = game.HangRibbon(boardRoom, boardIndex, free, id);
                    if (why != null) toasts.Show(why, "toast-danger");
                    dirty = true;
                }, free >= 0 ? "btn-primary" : "btn-secondary", "btn-small");
                hang.SetEnabled(free >= 0);
                if (free < 0) HoverCard.Hint(hang, "Every peg is taken: take one down first.");
                row.Add(hang);
                boardBody.Add(row);
            }
            if (inBank == 0) boardBody.Add(Ui.Text("None waiting in the bank.", "dim", "small"));
            boardBody.Add(Ui.Text("Found " + found + " of " + total + " ribbons. Each monster drops its own, about 1 in "
                + Format.Whole((long)Math.Round(1 / GameRules.RibbonChance)) + " kills, once.", "dim", "small", "home-board-found"));
        }

        static string Plural(long n, string word) { return Format.Whole(n) + " " + word + (n == 1 ? "" : "s"); }
    }
}
