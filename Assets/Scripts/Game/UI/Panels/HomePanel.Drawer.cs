using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The Home's side window (the map's drawer: right of the picture, or its lower half upright). The top tells about what's
    /// picked and holds its main action as a ribbon: an item from the list (place it, or build it with Construction right
    /// here), a placed piece (move, flip, take down; a Ribbon Board's pegs), a closed room (its door) or a wallpaper or
    /// floor (buy, use). Under it the list, in pages: furniture (what's in the bank first, then what can be built, then
    /// what needs a higher level), wallpapers, floors, and a board's ribbons.
    /// </summary>
    public sealed partial class HomePanel
    {
        enum Show { None, Item, Piece, Room, Decor }
        enum Tab { Furniture, Walls, Floors, Ribbons }
        enum Filter { All, Floor, Wall, Rugs, Doors, Displays }

        VisualElement drawer, detail, tabRow, chipRow, list, pager;
        Show show;
        Tab tab;
        Filter filter;
        /// <summary>The item or decor shown (Item, Decor), or the placed piece (Piece).</summary>
        string pickedId;
        PlacedPiece picked;
        /// <summary>Building more of an item that's already in the bank.</summary>
        bool makeMore;
        int page;
        float listHeight;
        /// <summary>The ribbon was built for a held piece that didn't fit.</summary>
        bool ribbonBlocked;
        /// <summary>The recipe shown (null: none), its timer, and its materials' bank counts.</summary>
        NodeDef makes;
        ActionTimer timer;
        readonly List<KeyValuePair<Label, ItemStack>> haves = new List<KeyValuePair<Label, ItemStack>>();
        List<ItemDef> furniture;

        VisualElement BuildDrawerFrame()
        {
            drawer = Banner.Card("map-drawer", "home-drawer");
            detail = Ui.Div("home-detail");
            drawer.Add(detail);
            tabRow = Ui.Div("row", "home-list-tabs");
            drawer.Add(tabRow);
            chipRow = Ui.Div("row", "home-chips");
            drawer.Add(chipRow);
            list = Ui.Div("home-list");
            list.RegisterCallback<GeometryChangedEvent>(e =>
            {
                float h = list.layout.height;
                if (float.IsNaN(h) || Mathf.Abs(h - listHeight) < 1f) return;
                listHeight = h; // more or fewer rows to a page
                drawerDirty = true;
            });
            drawer.Add(list);
            pager = Ui.Div("row", "home-pager");
            drawer.Add(pager);
            drawer.Add(Ui.CloseBtn(ToggleDrawer, "Done", "map-drawer-close"));
            return drawer;
        }

        /// <summary>Furniture in level order.</summary>
        List<ItemDef> Furniture
        {
            get
            {
                if (furniture != null) return furniture;
                furniture = new List<ItemDef>();
                foreach (var n in game.Content.Skill(Home.SkillId).Nodes)
                {
                    var it = n.Outputs.Count > 0 ? game.Content.Item(n.Outputs[0].ItemId) : null;
                    if (it != null && it.Furniture != null) furniture.Add(it);
                }
                Ui.StableSort(furniture, (a, b) => Recipe(a.Id).LevelRequired.CompareTo(Recipe(b.Id).LevelRequired));
                return furniture;
            }
        }

        NodeDef Recipe(string itemId) { return game.Content.Skill(Home.SkillId).Node("build_" + itemId); }
        long InBank(string itemId) { return game.State.Bank.Count(itemId); }
        int Level { get { return game.State.Skill(Home.SkillId).Level; } }

        /// <summary>The recipe being built now (null: Construction isn't what you're doing).</summary>
        NodeDef Building
        {
            get { var a = game.CurrentAction as SkillAction; return a != null && a.Node.SkillId == Home.SkillId ? a.Node : null; }
        }

        /// <summary>What the side window shows. Bank counts that only change a number are kept up by TickDrawer: rebuilding
        /// for them would lose clicks.</summary>
        Stamp DrawerStamp()
        {
            var s = new Stamp().Add(game.HomeVersion).Add(Level).Add(Building);
            foreach (var it in Furniture) s = s.Add(InBank(it.Id));
            if (makes != null) s = s.Add(game.CanStartSkill(Home.SkillId, makes.Id) == null);
            if (show == Show.Decor) s = s.Add(game.CanBuyDecor(pickedId) == null);
            if (tab == Tab.Ribbons) foreach (var m in game.Content.MonsterList) s = s.Add(InBank(Home.RibbonId(m.Id)));
            return s;
        }

        void TickDrawer()
        {
            foreach (var kv in haves) Ui.SetHave(kv.Key, InBank(kv.Value.ItemId), kv.Value.Count);
            if (timer != null) timer.Set(Building == makes && makes != null ? game.CurrentAction.Progress01 : 0);
        }

        // ---------------------------------------------------------------- picking

        void Pick(PlacedPiece p)
        {
            show = Show.Piece;
            picked = p;
            pickedId = p.ItemId;
            tab = p.Ribbons != null ? Tab.Ribbons : Tab.Furniture;
            page = 0;
            dirty = true;
        }

        /// <summary>A list tile clicked: held at once when there's one in the bank.</summary>
        void PickItem(string id)
        {
            LetGo();
            show = Show.Item;
            pickedId = id;
            picked = null;
            makeMore = false;
            if (InBank(id) > 0 && PlaceSomewhere(id) == null) Hold(id);
            dirty = true;
        }

        void PickTab(Tab t)
        {
            LetGo();
            tab = t;
            page = 0;
            if (t == Tab.Furniture) { show = Show.None; picked = null; }
            else if (t != Tab.Ribbons)
            {
                show = Show.Decor;
                picked = null;
                var kind = t == Tab.Walls ? DecorKind.Wall : DecorKind.Floor;
                var now = Decor.InRoom(game.State, roomId, kind);
                pickedId = now != null ? now.Id : DecorOf(kind)[0].Id;
            }
            dirty = true;
        }

        /// <summary>Why the item can't go in any room now (a door already up, a door whose own rooms are closed), or null.</summary>
        string PlaceSomewhere(string id)
        {
            string why = null;
            foreach (var r in Home.Rooms)
            {
                var w = Home.RoomProblem(game.Content, game.State, r.Id, id);
                if (w == null) return null;
                if (why == null) why = w;
            }
            return why;
        }

        static List<DecorDef> DecorOf(DecorKind kind)
        {
            var l = new List<DecorDef>();
            foreach (var d in Decor.All) if (d.Kind == kind) l.Add(d);
            return l;
        }

        // ---------------------------------------------------------------- the top: what's picked

        void BuildDrawer()
        {
            if (show == Show.Piece && (picked == null || RoomOf(picked) == null)) { show = Show.None; picked = null; }
            if (show == Show.Room && IsOpen(roomId)) show = Show.None;
            if (tab == Tab.Ribbons && (show != Show.Piece || picked.Ribbons == null)) { tab = Tab.Furniture; page = 0; }
            if (show == Show.None) { show = Show.Item; pickedId = Pool()[0].Id; makeMore = false; }
            detail.Clear();
            haves.Clear();
            timer = null;
            makes = null;
            ribbonBlocked = heldId != null && HeldProblem() != null;
            if (show == Show.Item) ItemDetail();
            else if (show == Show.Piece) PieceDetail();
            else if (show == Show.Room) RoomDetail();
            else DecorDetail();
            BuildList();
            RefreshMarks();
        }

        void ItemDetail()
        {
            var it = game.Content.Item(pickedId);
            var f = it.Furniture;
            var node = Recipe(it.Id);
            long n = InBank(it.Id), up = Home.PlacedCount(game.State, it.Id);
            bool low = node.LevelRequired > Level;
            string note = n > 0 ? Format.Whole(n) + " TO PLACE" : "";
            if (up > 0) note += (n > 0 ? "  ·  " : "") + Format.Whole(up) + " PLACED";
            Top(n > 0 ? "IN THE BANK" : low ? "LOCKED" : "NOT BUILT", n > 0 ? "good" : low ? "off" : null, note, Art.Sprite(Art.Item(it.Id), 0, it.Name),
                "LV " + node.LevelRequired, it.Name, KindText(f), it.Description + (f.Opens != null ? " Opens the " + Home.Room(f.Opens).Name + "." : ""));
            if (heldId != null) HeldActions();
            else if (n > 0 && !makeMore && Building != node)
            {
                Ribbon("PLACE IT", PlaceSomewhere(it.Id), () => Hold(it.Id));
                Small(Ui.Btn("Build more", () => { makeMore = true; dirty = true; }, "btn-small"));
            }
            else
            {
                Making(node);
                if (n > 0 && Building != node) Small(Ui.Btn("Back", () => { makeMore = false; dirty = true; }, "btn-ghost", "btn-small"));
            }
        }

        void PieceDetail()
        {
            var it = game.Content.Item(picked.ItemId);
            var f = it.Furniture;
            var p = picked;
            Top("PLACED", "good", "IN THE " + Home.Room(RoomOf(p).Id).Name.ToUpperInvariant(), Art.Sprite(Art.Item(it.Id), 0, it.Name), "LV " + Recipe(it.Id).LevelRequired,
                it.Name, KindText(f), f.Pegs > 0 ? "Each ribbon hung here gives more damage against its monster." : it.Description);
            if (p.Ribbons != null && heldId == null) Pegs(p);
            if (heldId != null) { HeldActions(); return; }
            Ribbon("MOVE IT", null, () => Lift(p));
            Small(Ui.Btn("Flip", Turn, "btn-small"), Ui.Btn("Take down", TakeDown, "btn-danger", "btn-small"));
        }

        /// <summary>While a piece is held: put it down where it shows, flip it, or let go.</summary>
        void HeldActions()
        {
            Ribbon("PUT IT HERE", ribbonBlocked ? HeldProblem() : null, PutDown);
            Small(Ui.Btn("Flip", Turn, "btn-small"), Ui.Btn("Cancel", LetGo, "btn-ghost", "btn-small"));
        }

        void RoomDetail()
        {
            var r = Home.Room(roomId);
            var door = game.Content.Item(r.Door);
            int at = Array.IndexOf(Home.Rooms, r);
            string a = "AEIOU".IndexOf(door.Name[0]) >= 0 ? "an " : "a ";
            Top("LOCKED", "off", "ROOM " + (at + 1) + " OF " + Home.Rooms.Length, Art.Sprite(Art.Item(door.Id), 0, door.Name), "LV " + Recipe(door.Id).LevelRequired,
                "The " + r.Name, "OPENS WITH: " + door.Name.ToUpperInvariant(), "Put " + a + door.Name + " in " + (at > 1 ? "an earlier room" : "the Hall") + " to open it.");
            if (InBank(door.Id) > 0) Ribbon("PLACE THE " + door.Name.ToUpperInvariant(), PlaceSomewhere(door.Id), () => PickItem(door.Id));
            else Making(Recipe(door.Id));
        }

        void DecorDetail()
        {
            var d = Decor.Get(pickedId);
            string room = Home.Room(roomId).Name;
            bool owned = game.State.HomeDecor.Owned.Contains(d.Id), used = Decor.InRoom(game.State, roomId, d.Kind) == d;
            var swatch = Swatch(d);
            Top(used ? "IN USE" : owned ? "YOURS" : "FOR SALE", owned ? "good" : null, owned ? "ANY ROOM, FREE" : "", swatch, null, d.Name,
                d.Kind == DecorKind.Wall ? "WALLPAPER" : "FLOOR", "Bought once, then free to use in every room.");
            if (used) Ribbon("PUT BACK THE OLD", null, () => UseDecor(d.Kind, null));
            else if (owned) Ribbon("USE IN THE " + room.ToUpperInvariant(), IsOpen(roomId) ? null : "That room isn't open yet.", () => UseDecor(d.Kind, d.Id));
            else Ribbon("BUY  ·  " + Format.Whole(d.Cost), game.CanBuyDecor(d.Id), () =>
            {
                string why;
                if (game.BuyDecor(d.Id, out why)) UseDecor(d.Kind, d.Id);
                else toasts.Show(why, "toast-danger");
            });
        }

        void UseDecor(DecorKind kind, string id)
        {
            var why = game.SetRoomDecor(roomId, kind, id);
            if (why != null) toasts.Show(why, "toast-danger");
        }

        static string KindText(FurnitureDef f)
        {
            string kind = f.Pegs > 0 ? "DISPLAY" : f.Kind.ToString().ToUpperInvariant();
            return kind + "  ·  " + f.Width + " WIDE" + (f.Pegs > 0 ? "  ·  " + f.Pegs + " PEGS" : "");
        }

        /// <summary>The status tag and note, the portrait, the name, the kind and a line about it.</summary>
        void Top(string status, string tone, string note, VisualElement art, string level, string name, string kind, string text)
        {
            var head = Ui.Div("row", "map-info-head");
            var tag = Banner.Tag(status, "map-info-status");
            if (tone != null) tag.AddToClassList(tone);
            head.Add(tag);
            head.Add(Ui.Text(note, "map-info-coord"));
            detail.Add(head);
            var row = Ui.Div("row", "home-info-top");
            row.Add(level != null ? Banner.Portrait(art, level, "home-info-portrait") : Banner.Frame(art, "home-info-portrait"));
            var col = Ui.Div("home-info-col");
            col.Add(Ui.Text(name, "home-info-name"));
            col.Add(Ui.Text(kind, "home-info-kind"));
            col.Add(Ui.Text(text, "home-info-text"));
            row.Add(col);
            detail.Add(row);
        }

        /// <summary>The main action. <paramref name="why"/>: why it can't be done (shown under it; empty: the ribbon says it), or null.</summary>
        void Ribbon(string text, string why, Action act)
        {
            var b = Ui.Btn(text, act, why == null ? "btn-primary" : "btn-secondary");
            b.SetEnabled(why == null);
            var r = Banner.Ribbon(b, "map-info-ribbon", "home-ribbon");
            r.EnableInClassList("off", why != null);
            r.EnableInClassList("long", text.Length > 14);
            detail.Add(r);
            if (!string.IsNullOrEmpty(why)) detail.Add(Ui.Text(why, "map-info-why", "home-why"));
        }

        void Small(params Button[] buttons)
        {
            var row = Ui.Div("row", "home-small");
            foreach (var b in buttons) row.Add(b);
            detail.Add(row);
        }

        /// <summary>The recipe: its time and XP, its materials against the bank, and the ribbon that starts building. It builds
        /// on like any Construction action, until it's stopped or the materials run out.</summary>
        void Making(NodeDef node)
        {
            makes = node;
            timer = new ActionTimer("action-timer-inline", "map-info-timer");
            timer.SetStats(game.ActionSeconds(node), game.XpPerAction(node));
            detail.Add(timer);
            var mats = Ui.Div("row", "home-mats");
            foreach (var i in node.Inputs)
            {
                var m = Ui.Div("row", "home-mat");
                m.Add(Art.Sprite(Art.Item(i.ItemId), 0, game.Content.ItemName(i.ItemId), "home-mat-icon"));
                m.Add(Ui.Text(Format.Whole(i.Count), "home-mat-need"));
                var have = Ui.Text("", "home-mat-have");
                m.Add(have);
                haves.Add(new KeyValuePair<Label, ItemStack>(have, i));
                HoverCard.Attach(m, WikiKind.Item, i.ItemId);
                mats.Add(m);
            }
            detail.Add(mats);
            if (Building == node)
            {
                Ribbon("BUILDING", "", null);
                Small(Ui.Btn("Stop", () => game.StopAction(), "btn-ghost", "btn-small"));
                return;
            }
            var why = game.CanStartSkill(Home.SkillId, node.Id);
            bool low = node.LevelRequired > Level;
            Ribbon(low ? "CONSTRUCTION LV " + node.LevelRequired : why == null ? "BUILD" : why == "Missing materials" ? "NEED MATERIALS" : "LOCKED",
                why == null ? null : low || why == "Missing materials" ? "" : why, () =>
                {
                    string no;
                    if (!game.StartSkill(Home.SkillId, node.Id, out no)) toasts.Show(no, "toast-danger");
                });
            if (why == null && game.CurrentAction != null) detail.Add(Ui.Text("Stops what you're doing now", "map-info-hint"));
        }

        void TakeDown()
        {
            var v = RoomOf(picked);
            if (v == null) return;
            var id = picked.ItemId;
            var why = game.PickUpFurniture(v.Id, game.PiecesIn(v.Id).IndexOf(picked));
            if (why != null) { toasts.Show(why, "toast-danger"); return; }
            show = Show.Item; // back in the bank, ready to place again
            pickedId = id;
            picked = null;
            makeMore = false;
        }

        void ClearRoom()
        {
            LetGo();
            int n = game.ClearRoom(roomId);
            if (n > 0) toasts.Show(Plural(n, "piece") + " back in the bank.", "toast-info");
            if (game.PiecesIn(roomId) != null) toasts.Show("A door stays while the room behind it has furniture.", "toast-danger");
        }

        // ---------------------------------------------------------------- ribbons

        /// <summary>The board's pegs: a click takes the ribbon off; the list hangs another on the first free peg.</summary>
        void Pegs(PlacedPiece p)
        {
            var row = Ui.Div("row", "home-pegs");
            for (int i = 0; i < p.Ribbons.Length; i++)
            {
                int peg = i;
                var id = p.Ribbons[i];
                var slot = Banner.Well(id != null ? Art.Sprite(Art.Item(id), 0, id) : Banner.Diamond("home-peg"), "home-peg-slot");
                slot.EnableInClassList("empty", id == null);
                HoverCard.Hint(slot, id != null ? RibbonText(id) + ". Click to take it off" : "An empty peg: click a ribbon below");
                if (id != null) Ui.OnClick(slot, e => game.TakeDownRibbon(RoomOf(p).Id, game.PiecesIn(RoomOf(p).Id).IndexOf(p), peg));
                row.Add(slot);
            }
            detail.Add(row);
        }

        string RibbonText(string id)
        {
            var m = RibbonMonster(id);
            return game.Content.ItemName(id) + (m != null ? ": +" + Format.Percent(GameRules.RibbonDamage * (1 + Gloves.Value(game.Content, game.State, Home.SkillId, GlovePerk.Proud))) + " damage against the " + m.Name : "");
        }

        void Hang(string id)
        {
            var v = RoomOf(picked);
            int peg = Array.IndexOf(picked.Ribbons, null);
            if (v == null) return;
            var why = peg < 0 ? "Every peg is taken: take one down first." : game.HangRibbon(v.Id, game.PiecesIn(v.Id).IndexOf(picked), peg, id);
            if (why != null) toasts.Show(why, "toast-danger");
        }

        // ---------------------------------------------------------------- the list

        /// <summary>The furniture that passes the filter: in the bank, then what can be built, then what needs a level.</summary>
        List<ItemDef> Pool()
        {
            var pool = new List<ItemDef>();
            foreach (var it in Furniture) if (Passes(it.Furniture)) pool.Add(it);
            Ui.StableSort(pool, (a, b) => Rank(a).CompareTo(Rank(b)));
            return pool;
        }

        int Rank(ItemDef it) { return InBank(it.Id) > 0 ? 0 : Recipe(it.Id).LevelRequired <= Level ? 1 : 2; }

        bool Passes(FurnitureDef f)
        {
            switch (filter)
            {
                case Filter.Floor: return f.Kind == FurnitureKind.Floor;
                case Filter.Wall: return f.Kind == FurnitureKind.Wall && f.Pegs == 0;
                case Filter.Rugs: return f.Kind == FurnitureKind.Rug;
                case Filter.Doors: return f.Kind == FurnitureKind.Door;
                case Filter.Displays: return f.Pegs > 0;
                default: return true;
            }
        }

        void BuildList()
        {
            tabRow.Clear();
            ListTab("FURNITURE", Tab.Furniture);
            ListTab("WALLPAPER", Tab.Walls);
            ListTab("FLOORS", Tab.Floors);
            if (show == Show.Piece && picked.Ribbons != null) ListTab("RIBBONS", Tab.Ribbons);
            chipRow.Clear();
            Ui.Show(chipRow, tab == Tab.Furniture);
            foreach (Filter f in Enum.GetValues(typeof(Filter)))
            {
                var kind = f;
                var c = Ui.Div("chip", "home-chip");
                c.Add(Ui.Text(f.ToString(), "chip-label"));
                c.EnableInClassList("selected", filter == f);
                Ui.OnClick(c, e => { filter = kind; page = 0; drawerDirty = true; });
                chipRow.Add(c);
            }

            var tiles = new List<Func<VisualElement>>();
            if (tab == Tab.Furniture) foreach (var it in Pool()) { var item = it; tiles.Add(() => ItemTile(item)); }
            else if (tab == Tab.Ribbons)
            {
                foreach (var m in game.Content.MonsterList)
                {
                    var id = Home.RibbonId(m.Id);
                    if (InBank(id) > 0) tiles.Add(() => RibbonTile(id));
                }
            }
            else foreach (var d in DecorOf(tab == Tab.Walls ? DecorKind.Wall : DecorKind.Floor)) { var decor = d; tiles.Add(() => DecorTile(decor)); }

            bool big = tab == Tab.Walls || tab == Tab.Floors;
            int cols = big ? 3 : portrait ? 6 : 5;
            float rowHeight = big ? 98 : portrait ? 54 : 64; // home.uss: the tile and the gap under it
            int rowsShown = Math.Max(1, Mathf.FloorToInt((listHeight + 6) / rowHeight)), per = rowsShown * cols;
            int pages = Math.Max(1, (tiles.Count + per - 1) / per);
            page = Math.Max(0, Math.Min(page, pages - 1));
            list.Clear();
            for (int r = 0; r < rowsShown && page * per + r * cols < tiles.Count; r++)
            {
                var row = Ui.Div("row", "home-tile-row");
                for (int c = 0; c < cols; c++)
                {
                    int i = page * per + r * cols + c;
                    row.Add(i < tiles.Count ? tiles[i]() : Ui.Div("home-tile-gap"));
                }
                Ui.MarkEnds(row);
                list.Add(row);
            }
            if (tab == Tab.Ribbons) RibbonNote(tiles.Count);
            BuildPager(pages);
        }

        void RibbonNote(int waiting)
        {
            int found = 0;
            foreach (var m in game.Content.MonsterList) if (game.OwnedCount(Home.RibbonId(m.Id)) > 0) found++;
            list.Add(Ui.Text((waiting == 0 ? "None waiting in the bank. " : "") + "Found " + found + " of " + game.Content.MonsterList.Count + " ribbons. Each monster drops its own, about 1 in "
                + Format.Whole((long)Math.Round(1 / GameRules.RibbonChance)) + " kills, once.", "home-list-note"));
        }

        void BuildPager(int pages)
        {
            pager.Clear();
            if (tab == Tab.Furniture && game.PiecesIn(roomId) != null)
            {
                var clear = Ui.Btn("Clear room", ClearRoom, "btn-danger", "btn-small");
                HoverCard.Hint(clear, "Every piece in the " + Home.Room(roomId).Name + " goes back to the bank");
                pager.Add(clear);
            }
            pager.Add(Ui.Div("home-fill"));
            if (pages < 2) return;
            var back = Ui.IconBtn("chevron_left", () => { page--; drawerDirty = true; }, "Back");
            back.SetEnabled(page > 0);
            pager.Add(back);
            pager.Add(Ui.Text((page + 1) + " of " + pages, "home-page"));
            var next = Ui.IconBtn("chevron_right", () => { page++; drawerDirty = true; }, "Next");
            next.SetEnabled(page < pages - 1);
            pager.Add(next);
        }

        void ListTab(string label, Tab t)
        {
            var b = Ui.Btn(label, () => PickTab(t), "tab", "home-list-tab");
            b.EnableInClassList("selected", tab == t);
            tabRow.Add(b);
        }

        VisualElement ItemTile(ItemDef it)
        {
            long n = InBank(it.Id);
            int level = Recipe(it.Id).LevelRequired;
            var e = Banner.Well(Art.Sprite(Art.Item(it.Id), 0, it.Name), "home-tile");
            e.userData = it.Id; // what a drag lifts (HomePanel.Hold.cs)
            bool on = (show == Show.Item || show == Show.Piece) && pickedId == it.Id || show == Show.Room && Home.Room(roomId).Door == it.Id;
            e.EnableInClassList("selected", on);
            e.EnableInClassList("none", n <= 0);
            e.EnableInClassList("locked", n <= 0 && level > Level);
            e.Add(Ui.Text(n > 0 ? Format.Compact(n) : level > Level ? "LV " + level : "BUILD", "home-tile-tag"));
            HoverCard.Hint(e, it.Name + (n > 0 ? ": click or drag to place it" : level > Level ? ": Construction level " + level : ": none in the bank yet, build one"));
            Ui.OnClick(e, ev =>
            {
                if (suppressClick) { suppressClick = false; return; } // the end of a drag
                PickItem(it.Id);
            });
            return e;
        }

        VisualElement RibbonTile(string id)
        {
            var e = Banner.Well(Art.Sprite(Art.Item(id), 0, id), "home-tile");
            HoverCard.Hint(e, RibbonText(id) + ". Click to hang it");
            Ui.OnClick(e, ev => Hang(id));
            return e;
        }

        VisualElement DecorTile(DecorDef d)
        {
            bool owned = game.State.HomeDecor.Owned.Contains(d.Id), used = Decor.InRoom(game.State, roomId, d.Kind) == d;
            var e = Ui.Div("home-tile", "home-decor-tile", "banner-well");
            e.EnableInClassList("selected", show == Show.Decor && pickedId == d.Id);
            e.Add(Swatch(d));
            e.Add(Ui.Text(d.Name, "home-decor-name"));
            e.Add(Ui.Text(used ? "In use" : owned ? "Yours" : Format.Compact(d.Cost) + " coins", "home-decor-cost"));
            Ui.OnClick(e, ev => { show = Show.Decor; pickedId = d.Id; drawerDirty = true; });
            return e;
        }

        static VisualElement Swatch(DecorDef d)
        {
            var s = Ui.Div("home-decor-swatch");
            Art.Set(s, Art.Load("Home", "decor_" + d.Id));
            return s;
        }
    }
}
