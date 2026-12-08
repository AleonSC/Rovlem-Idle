using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Rovlem.Util;

namespace Rovlem.Unity.UI
{
    /// <summary>
    /// Every item the player owns as a tile grid in slot order, with a totals strip in the header, search, sort
    /// and the placeholder switch over the grid, and a detail card for the selected item (sell one/half/all, lock,
    /// set as combat food, file in a tab). Tabs: "All" (every tab's slots, then the untabbed ones) and the
    /// player's own tabs, made with "+" (name typed, icon picked by clicking an item in the bank) and dragged to
    /// reorder. Items are dragged onto another slot to move there (in any tab), onto a tab to file them in it, or
    /// onto "+" to start a new tab with them. On touch, hold a tile first so a swipe still scrolls. An item that
    /// runs out leaves a placeholder (a ghost tile) while placeholders are on. The footer's "Sell all" sells
    /// everything unlocked in the open tab (asks first unless turned off in Settings). Tiles are kept and updated
    /// in place when the bank changes. The detail card is the item's simple card (as on hover) with the item's
    /// buttons under it. It rebuilds for a new selection; only the card part rebuilds when the item's count
    /// changes, so the buttons stay put while you click them.
    /// </summary>
    public sealed class BankPanel : Panel
    {
        // Under the carousel's own 6 px, so a mouse drag on a tile lifts the tile before the grid starts to scroll.
        const float DragThreshold = 5f, TouchHold = 0.35f;

        readonly Game game;
        readonly Toasts toasts;
        readonly Action<string> openWiki;
        readonly Label statItems, statValue, statLocked, sellInfo, allCount;
        readonly VisualElement tabRow, customRow;
        readonly Button allBtn, addTabBtn, editTabBtn;
        /// <summary>The open custom tab (index into State.BankTabs), or -1 for All.</summary>
        int custom = -1;
        readonly List<Label> customCounts = new List<Label>();
        int tabsVersion, builtTabsVersion = -1;
        // Tab editor: -2 closed, -1 making a new tab, else the index being edited. While open, clicking a tile picks the icon.
        int editing = -2;
        string editIcon;
        readonly VisualElement editor, editIconBox;
        readonly Label editTitle;
        readonly TextField editName;
        readonly Button deleteTabBtn;
        readonly TextField search;
        readonly Carousel scroll;
        readonly VisualElement grid;
        readonly VisualElement detail;
        readonly KeyedRows<Tile> tiles;
        readonly Label emptyText;
        readonly List<VisualElement> order = new List<VisualElement>();
        readonly Action<string, long> onBank;
        bool dirty = true, detailDirty = true;
        long detailCount = -1;
        VisualElement detailCard;
        string lastSearch = "";
        string selectedId;
        enum SortBy { Slots, Name, Value, Count, Category }
        SortBy sort;
        readonly VisualElement sortRow;
        readonly Button placeholderChip;
        readonly Button sellAllBtn;
        float confirmUntil = -1;

        // Drag and drop (items and tabs), all handled on Root.
        enum DragKind { None, Item, Tab }
        DragKind dragKind;
        bool dragging, touchPress, suppressClick;
        int dragPointer = -1, dragTab;
        string dragItem;
        float pressX, pressY, lastX, lastY, pressTime;
        VisualElement dragSource, dragGhost, dropTarget;

        sealed class Tile
        {
            public VisualElement Root;
            public Label Count;
            public VisualElement Lock;
        }

        public BankPanel(Game game, Toasts toasts, Action<string> openWiki = null) : base("panel", "bank-panel")
        {
            this.openWiki = openWiki;
            this.game = game;
            this.toasts = toasts;
            onBank = (id, delta) => dirty = true;
            game.State.Bank.Changed += onBank;

            VisualElement col;
            var header = Ui.Header(Art.Badge(Art.Skill("bank"), "Bank", "tone-gold"), "Bank", out col);
            var stats = Ui.Div("bank-stats");
            statItems = Stat(stats, "Items");
            statValue = Stat(stats, "Total value");
            statValue.AddToClassList("bank-stat-gold");
            statLocked = Stat(stats, "Locked");
            header.Add(stats);
            Root.Add(header);

            // Plain Buttons, not Ui.Btn: the skins' .btn looks would fight the underline tab style.
            tabRow = Ui.Div("bank-tabs");
            allBtn = new Button(() => { if (!suppressClick) OpenTab(-1); });
            allBtn.AddToClassList("bank-tab");
            allBtn.Add(Ui.Text("All", "bank-tab-name"));
            allCount = Ui.Text("0", "bank-tab-count");
            allBtn.Add(allCount);
            tabRow.Add(allBtn);
            customRow = Ui.Div("bank-custom-tabs");
            tabRow.Add(customRow);
            addTabBtn = new Button(() => OpenEditor(-1)) { text = "+" };
            addTabBtn.AddToClassList("bank-tab");
            addTabBtn.AddToClassList("bank-tab-add");
            addTabBtn.tooltip = "Make a tab (or drop an item here)";
            tabRow.Add(addTabBtn);
            editTabBtn = Ui.Btn("Edit tab", () => OpenEditor(custom), "btn-ghost", "btn-small", "bank-tab-edit");
            tabRow.Add(editTabBtn);
            Root.Add(tabRow);

            editor = Ui.Div("card", "bank-tab-editor");
            editTitle = Ui.Text("", "bank-editor-title");
            editor.Add(editTitle);
            var editRow = Ui.Div("row", "bank-editor-row");
            editIconBox = Ui.Div("bank-editor-icon");
            editRow.Add(editIconBox);
            var editCol = Ui.Div("bank-editor-col");
            editName = new TextField { maxLength = Game.MaxBankTabName, value = "" };
            editName.AddToClassList("bank-editor-name");
            editName.textEdition.placeholder = "Tab name";
            editCol.Add(editName);
            editCol.Add(Ui.Text("Click an item in your bank to make it this tab's icon.", "dim", "small"));
            editRow.Add(editCol);
            editor.Add(editRow);
            var editBtns = Ui.Div("row", "bank-editor-buttons");
            editBtns.Add(Ui.Btn("Save", SaveEditor, "btn-primary", "btn-small"));
            editBtns.Add(Ui.Btn("Cancel", CloseEditor, "btn-ghost", "btn-small"));
            deleteTabBtn = Ui.Btn("Delete tab", DeleteTab, "btn-danger", "btn-small", "bank-editor-delete");
            editBtns.Add(deleteTabBtn);
            editor.Add(editBtns);
            Ui.Show(editor, false);
            Root.Add(editor);

            var split = Ui.Div("bank-split");
            var main = Ui.Div("bank-main");
            var tools = Ui.Div("row", "bank-tools");
            search = new TextField { value = "" };
            search.AddToClassList("search-field");
            search.AddToClassList("bank-search");
            search.textEdition.placeholder = "Search items…";
            search.textEdition.hidePlaceholderOnFocus = true;
            tools.Add(search);
            sortRow = Ui.Div("chip-row", "bank-sort");
            sortRow.Add(Ui.Text("Sort", "dim", "small", "bank-sort-label"));
            foreach (SortBy sb in Enum.GetValues(typeof(SortBy)))
            {
                var mode = sb;
                var chip = Ui.Btn(sb == SortBy.Slots ? "Your order" : sb.ToString(), () => { sort = mode; MarkSort(); dirty = true; }, "chip");
                chip.userData = mode;
                sortRow.Add(chip);
            }
            tools.Add(sortRow);
            placeholderChip = Ui.Btn("Placeholders", () => { game.SetBankPlaceholders(!game.State.BankPlaceholders); MarkPlaceholders(); dirty = detailDirty = true; }, "chip", "bank-placeholder-chip");
            placeholderChip.tooltip = "Keep an empty ghost slot when an item runs out, so it comes back in the same place. Turning this off clears them.";
            tools.Add(placeholderChip);
            main.Add(tools);
            MarkSort();
            MarkPlaceholders();

            scroll = new Carousel("panel-scroll");
            grid = Ui.Div("item-grid");
            tiles = new KeyedRows<Tile>(grid, id => MakeTile(game.Content.Item(id), id), t => t.Root);
            scroll.Add(grid);
            emptyText = Ui.Text("Your bank is empty. Everything you gather ends up here.", "dim", "empty-text");
            scroll.Add(emptyText);
            main.Add(scroll);

            var footer = Ui.Div("bank-footer");
            sellInfo = Ui.Text("", "dim", "small", "bank-sell-info");
            footer.Add(sellInfo);
            sellAllBtn = Ui.Btn("Sell all", SellAllClicked, "btn-danger", "btn-small", "bank-sell-all");
            footer.Add(sellAllBtn);
            main.Add(footer);
            split.Add(main);

            detail = Ui.Div("card", "item-detail");
            split.Add(detail);
            Root.Add(split);

            Root.RegisterCallback<PointerDownEvent>(OnDown, TrickleDown.TrickleDown);
            Root.RegisterCallback<PointerMoveEvent>(OnMove, TrickleDown.TrickleDown);
            Root.RegisterCallback<PointerUpEvent>(OnUp, TrickleDown.TrickleDown);
            // Only our own capture ending (a tab button loses its capture to Root when a drag starts).
            Root.RegisterCallback<PointerCaptureOutEvent>(e => { if (e.target == Root) CancelDrag(); });
            MarkTabs();
        }

        static Label Stat(VisualElement strip, string label)
        {
            var cell = Ui.Div("bank-stat");
            cell.Add(Ui.Text(label, "dim", "small"));
            var v = Ui.Text("0", "bank-stat-value");
            cell.Add(v);
            strip.Add(cell);
            return v;
        }

        void MarkTabs()
        {
            allBtn.EnableInClassList("selected", custom < 0);
            int i = 0;
            foreach (var c in customRow.Children()) c.EnableInClassList("selected", i++ == custom);
            Ui.Show(editTabBtn, custom >= 0);
            addTabBtn.SetEnabled(game.State.BankTabs.Count < Game.MaxBankTabs);
        }

        void MarkPlaceholders() { placeholderChip.EnableInClassList("selected", game.State.BankPlaceholders); }

        /// <summary>Open a custom tab (index), or -1 for All.</summary>
        void OpenTab(int index)
        {
            custom = index;
            confirmUntil = -1;
            if (editing >= 0 && editing != index) CloseEditor();
            MarkTabs();
            dirty = true;
        }

        string TabName() { return custom >= 0 ? game.State.BankTabs[custom].Name : "All"; }

        /// <summary>Rebuild the custom tab buttons after this panel added, renamed, moved or removed one.</summary>
        void BuildCustomTabs()
        {
            builtTabsVersion = tabsVersion;
            customRow.Clear();
            customCounts.Clear();
            var list = game.State.BankTabs;
            if (custom >= list.Count) custom = -1;
            for (int i = 0; i < list.Count; i++)
            {
                int index = i;
                var b = new Button(() => { if (!suppressClick) OpenTab(index); });
                b.AddToClassList("bank-tab");
                b.AddToClassList("bank-tab-custom");
                b.userData = i;
                if (list[i].IconId != null) b.Add(ItemIcon.Plain(game.Content.Item(list[i].IconId), list[i].IconId, "icon-small"));
                b.Add(Ui.Text(list[i].Name, "bank-tab-name"));
                var n = Ui.Text("0", "bank-tab-count");
                b.Add(n);
                customCounts.Add(n);
                customRow.Add(b);
            }
            MarkTabs();
        }

        // ---------------- Tab editor ----------------

        void OpenEditor(int index)
        {
            if (index == -1 && game.State.BankTabs.Count >= Game.MaxBankTabs) return;
            editing = index;
            var t = index >= 0 ? game.State.BankTabs[index] : null;
            Ui.SetText(editTitle, t == null ? "New tab" : "Edit " + t.Name);
            editName.value = t != null ? t.Name : "";
            SetEditIcon(t != null ? t.IconId : selectedId);
            Ui.Show(deleteTabBtn, t != null);
            Ui.Show(editor, true);
            Root.EnableInClassList("bank-picking", true);
            editName.Focus();
        }

        void SetEditIcon(string id)
        {
            editIcon = game.Content.Item(id) != null ? id : null;
            editIconBox.Clear();
            if (editIcon != null) editIconBox.Add(ItemIcon.Plain(game.Content.Item(editIcon), editIcon, "icon-large"));
            else editIconBox.Add(Ui.Text("?", "bank-editor-noicon"));
        }

        void SaveEditor()
        {
            if (editing == -1)
            {
                int i = game.AddBankTab(editName.value, editIcon);
                if (i >= 0) custom = i;
            }
            else if (editing >= 0) game.EditBankTab(editing, editName.value, editIcon);
            tabsVersion++;
            CloseEditor();
            dirty = detailDirty = true;
        }

        void CloseEditor()
        {
            editing = -2;
            Ui.Show(editor, false);
            Root.EnableInClassList("bank-picking", false);
        }

        void DeleteTab()
        {
            if (editing < 0) return;
            game.RemoveBankTab(editing);
            CloseEditor();
            custom = -1;
            tabsVersion++;
            dirty = detailDirty = true;
        }

        // ---------------- Drag and drop ----------------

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
            // Touch has to hold a tile still before it lifts, so a swipe over the grid still scrolls it.
            touchPress = dragKind == DragKind.Item && e.pointerType != "mouse";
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
            Root.CapturePointer(dragPointer);
            dragSource.AddToClassList("drag-source");
            if (dragKind == DragKind.Tab) { dragSource.AddToClassList("tab-dragging"); MoveTabLive(); return; } // the tab itself slides
            dragGhost = Ui.Div("bank-drag-ghost");
            dragGhost.Add(ItemIcon.Plain(game.Content.Item(dragItem), dragItem, "icon-large"));
            dragGhost.pickingMode = PickingMode.Ignore;
            Root.Add(dragGhost);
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
            if (!game.MoveBankTabTo(dragTab, want)) return;
            dragSource.RemoveFromHierarchy();
            customRow.Insert(want, dragSource);
            var count = customCounts[dragTab];
            customCounts.RemoveAt(dragTab);
            customCounts.Insert(want, count);
            dragTab = want;
            custom = openTab != null ? tabs.IndexOf(openTab) : -1;
            MarkTabs();
        }

        void MoveGhost()
        {
            if (dragKind == DragKind.Tab) { MoveTabLive(); return; }
            var r = Root.worldBound;
            dragGhost.style.left = lastX - r.x - 24;
            dragGhost.style.top = lastY - r.y - 24;
            var t = DropTargetAt(lastX, lastY);
            if (t == dropTarget) return;
            if (dropTarget != null) dropTarget.RemoveFromClassList("drop-target");
            dropTarget = t;
            if (dropTarget != null) dropTarget.AddToClassList("drop-target");
        }

        VisualElement DropTargetAt(float x, float y)
        {
            foreach (var c in customRow.Children()) if (c != dragSource && Inside(c, x, y)) return c;
            if (Inside(allBtn, x, y)) return allBtn;
            if (addTabBtn.enabledSelf && Inside(addTabBtn, x, y)) return addTabBtn;
            if (!Inside(scroll, x, y)) return null;
            foreach (var t in order) if (t != dragSource && Inside(t, x, y)) return t;
            return null;
        }

        void Drop()
        {
            // A tab was already moved while dragging; rebuild so each button's click opens its new index.
            if (dragKind == DragKind.Tab) { tabsVersion++; return; }
            var t = dropTarget;
            if (t == null) return;
            if (t == allBtn) game.MoveBankItem(dragItem, -1, -1);
            else if (t == addTabBtn)
            {
                int i = game.AddBankTab(game.Content.ItemName(dragItem), dragItem);
                if (i >= 0) { game.MoveBankItem(dragItem, i, -1); tabsVersion++; }
            }
            else if (t.userData is int) game.MoveBankItem(dragItem, (int)t.userData, -1);
            else
            {
                // Onto another slot: take that slot (the rest shift along), in that item's tab.
                string onto = (string)t.userData;
                int group = game.BankTabOf(onto);
                var slots = game.BankSlots(group);
                int at = slots.IndexOf(onto), from = slots.IndexOf(dragItem);
                game.MoveBankItem(dragItem, group, from >= 0 && from < at ? at + 1 : at);
            }
            dirty = detailDirty = true;
        }

        void CancelDrag()
        {
            if (dragging && dragKind == DragKind.Tab) tabsVersion++; // tabs moved live: rebuild even if the drag was cut short
            if (dragging && Root.HasPointerCapture(dragPointer)) Root.ReleasePointer(dragPointer);
            if (dragSource != null) { dragSource.RemoveFromClassList("drag-source"); dragSource.RemoveFromClassList("tab-dragging"); }
            if (dropTarget != null) dropTarget.RemoveFromClassList("drop-target");
            if (dragGhost != null) dragGhost.RemoveFromHierarchy();
            dragGhost = dropTarget = dragSource = null;
            dragging = false;
            dragKind = DragKind.None;
            dragPointer = -1;
        }

        public override void OnShow() { dirty = detailDirty = true; confirmUntil = -1; }
        public override void Unbind() { game.State.Bank.Changed -= onBank; }

        void MarkSort()
        {
            foreach (var c in sortRow.Children())
                if (c is Button) c.EnableInClassList("selected", (SortBy)c.userData == sort);
        }

        public override void Refresh()
        {
            if (confirmUntil > 0 && Time.unscaledTime > confirmUntil) { confirmUntil = -1; UpdateSellAll(); }
            if (dragKind != DragKind.None && !dragging && touchPress && Time.unscaledTime - pressTime >= TouchHold) StartDrag();
            string q = (search.value ?? "").Trim().ToLowerInvariant();
            if (q != lastSearch) { lastSearch = q; dirty = true; }
            if (builtTabsVersion != tabsVersion && !dragging) { BuildCustomTabs(); dirty = true; }
            // Don't move tiles out from under a drag; catch up when it ends.
            if (dirty && !dragging)
            {
                dirty = false;
                Sync(q);
            }
            if (detailDirty) { detailDirty = false; BuildDetail(); }
        }

        /// <summary>Bring the tiles in line with the bank: add/remove tiles, update counts, locks and order.</summary>
        void Sync(string q)
        {
            var bank = game.State.Bank;
            var c = game.Content;
            var tabs = game.State.BankTabs;
            var slots = custom >= 0 ? game.BankSlots(custom) : game.BankAllSlots();
            switch (sort)
            {
                case SortBy.Name: slots.Sort((a, b) => string.Compare(c.ItemName(a), c.ItemName(b), StringComparison.CurrentCulture)); break;
                case SortBy.Value: StableSort(slots, (a, b) => Worth(b).CompareTo(Worth(a))); break;
                case SortBy.Count: StableSort(slots, (a, b) => bank.Count(b).CompareTo(bank.Count(a))); break;
                case SortBy.Category: StableSort(slots, (a, b) => CategoryOrder(a).CompareTo(CategoryOrder(b))); break;
            }

            order.Clear();
            tiles.Begin();
            int sellStacks = 0;
            foreach (var id in slots)
            {
                var item = c.Item(id);
                long count = bank.Count(id);
                if (count > 0 && game.SellsWithAll(id)) sellStacks++;
                string name = item != null ? item.Name : id;
                if (q.Length > 0 && !name.ToLowerInvariant().Contains(q)) continue;
                var tile = tiles.Get(id);
                bool ghost = count <= 0;
                Ui.SetText(tile.Count, ghost ? "" : Format.Compact(count));
                tile.Root.EnableInClassList("placeholder", ghost);
                bool isLocked = game.State.LockedItems.Contains(id);
                tile.Root.EnableInClassList("locked", isLocked);
                Ui.Show(tile.Lock, isLocked);
                tile.Root.EnableInClassList("selected", id == selectedId);
                order.Add(tile.Root);
            }
            tiles.End();
            // Reorder only if needed (moving elements resets hover).
            bool inOrder = grid.childCount == order.Count;
            for (int i = 0; inOrder && i < order.Count; i++) inOrder = grid[i] == order[i];
            if (!inOrder) foreach (var e in order) e.BringToFront();

            long value = 0;
            int distinct = 0, locked = 0;
            foreach (var st in bank.Items)
            {
                if (st.Count <= 0) continue;
                distinct++;
                var item = c.Item(st.ItemId);
                if (item != null && item.Category != ItemCategory.Currency) value += item.SellValue * st.Count;
                if (game.State.LockedItems.Contains(st.ItemId)) locked++;
            }
            for (int i = 0; i < tabs.Count && i < customCounts.Count; i++)
            {
                int n = 0;
                foreach (var id in tabs[i].Items) if (bank.Count(id) > 0) n++;
                Ui.SetText(customCounts[i], Format.Whole(n));
            }
            Ui.SetText(allCount, Format.Whole(distinct));

            Ui.Show(emptyText, order.Count == 0);
            Ui.SetText(emptyText, distinct == 0 && custom < 0 ? "Your bank is empty. Everything you gather ends up here."
                : q.Length > 0 ? "Nothing in " + TabName() + " matches \"" + q + "\"."
                : "Nothing in " + TabName() + " yet. Drag items onto this tab to file them here.");
            Ui.SetText(statItems, Format.Whole(distinct));
            Ui.SetText(statValue, Format.Compact(value) + "g");
            Ui.SetText(statLocked, Format.Whole(locked));
            Ui.SetText(sellInfo, "Sells every unlocked item " + (custom < 0 ? "in your bank" : "in " + TabName()) + "  ·  "
                + sellStacks + (sellStacks == 1 ? " stack" : " stacks") + "  ·  locked items and your combat food are kept");
            if (selectedId != null && !slots.Contains(selectedId) && !bank.Has(selectedId)) { selectedId = null; detailDirty = true; }
            UpdateSellAll();
            UpdateDetailCounts();
        }

        Tile MakeTile(ItemDef item, string id)
        {
            var tile = new Tile { Root = Ui.Div("item-tile") };
            tile.Root.userData = id;
            tile.Root.Add(ItemIcon.Make(item, id, "icon-large"));
            tile.Count = Ui.Text("", "item-count");
            tile.Root.Add(tile.Count);
            tile.Lock = LockIcon("item-lock");
            tile.Root.Add(tile.Lock);
            tile.Root.RegisterCallback<ClickEvent>(e => TileClicked(id));
            return tile;
        }

        void TileClicked(string id)
        {
            if (suppressClick) return;
            if (editing != -2) { SetEditIcon(id); return; } // the tab editor is open: pick its icon
            selectedId = id;
            dirty = detailDirty = true;
        }

        /// <summary>List.Sort isn't stable; keep first-seen order for ties so tiles don't jump around.</summary>
        static void StableSort(List<string> list, Comparison<string> cmp)
        {
            var index = new Dictionary<string, int>();
            for (int i = 0; i < list.Count; i++) index[list[i]] = i;
            list.Sort((a, b) => { int x = cmp(a, b); return x != 0 ? x : index[a].CompareTo(index[b]); });
        }

        int CategoryOrder(string id)
        {
            var it = game.Content.Item(id);
            return it != null ? (int)it.Category : 99;
        }

        long Worth(string id)
        {
            var it = game.Content.Item(id);
            return it != null ? it.SellValue * game.State.Bank.Count(id) : 0;
        }

        static VisualElement LockIcon(string cls)
        {
            return Art.Sprite(Art.Load("Ui", "lock"), 0, "Locked", cls, "lock-icon");
        }

        void UpdateSellAll()
        {
            long v = custom >= 0 ? game.ValueOfSellAllInBankTab(custom) : game.ValueOfSellAll();
            sellAllBtn.SetEnabled(v > 0);
            Ui.SetText(sellAllBtn, confirmUntil > 0 ? "Sure? Sell for " + Format.Compact(v) + "g" : v > 0 ? "Sell all  ·  " + Format.Compact(v) + "g" : "Sell all");
            sellAllBtn.EnableInClassList("confirming", confirmUntil > 0);
        }

        void SellAllClicked()
        {
            if (Settings.ConfirmSellAll && confirmUntil < 0)
            {
                confirmUntil = Time.unscaledTime + 4f;
                UpdateSellAll();
                return;
            }
            confirmUntil = -1;
            long coins = custom >= 0 ? game.SellAllInBankTab(custom) : game.SellAllUnlocked();
            if (coins > 0) toasts.Show("Sold everything unlocked" + (custom < 0 ? "" : " in " + TabName()) + " for " + Format.Compact(coins) + " coins", "toast-info", null, Art.Item(ItemIds.Coins));
            dirty = true;
        }

        /// <summary>Rebuild the card part when the selected item's count changed (its "In your bank" row).</summary>
        void UpdateDetailCounts()
        {
            if (selectedId == null || detailCard == null) return;
            if (game.State.Bank.Count(selectedId) != detailCount) FillDetailCard();
        }

        void FillDetailCard()
        {
            detailCard.Clear();
            detailCount = game.State.Bank.Count(selectedId);
            var item = game.Content.Item(selectedId);
            var tip = HoverCard.Tip(WikiKind.Item, selectedId);
            if (tip == null) return;
            // The count goes on the icon; the "In your bank" row becomes the stack's worth.
            bool sells = item != null && item.Category != ItemCategory.Currency && item.SellValue > 0;
            foreach (var sec in tip.Sections)
                for (int i = sec.Lines.Count - 1; i >= 0; i--)
                    if (sec.Lines[i].Label == "In your bank")
                    {
                        if (sells && detailCount > 0) sec.Lines[i] = new WikiLine("Stack worth", Format.Compact(detailCount * item.SellValue) + "g", null, Wiki.ToneGood);
                        else sec.Lines.RemoveAt(i);
                    }
            var icon = Ui.Div("item-detail-icon");
            icon.Add(ItemIcon.Make(item, selectedId, "icon-large"));
            icon.Add(Ui.Text(Format.Compact(detailCount), "item-detail-count"));
            HoverCard.Fill(detailCard, tip, icon);
        }

        void BuildDetail()
        {
            detail.Clear();
            detailCard = null;
            var item = game.Content.Item(selectedId);
            if (item == null)
            {
                detail.Add(Ui.Text("Select an item", "dim"));
                return;
            }
            // Same simple card as on hover (category, sell price, bank count, sources, uses), then the buttons.
            detailCard = Ui.Div("item-detail-card");
            detail.Add(detailCard);
            FillDetailCard();
            if (openWiki != null) detail.Add(Ui.Btn("Open in wiki", () => openWiki(item.Id), "btn-ghost", "btn-small"));
            if (game.IsBankPlaceholder(item.Id))
            {
                detail.Add(Ui.Text("Placeholder: this slot waits for the item to come back.", "dim", "small", "detail-line"));
                detail.Add(Ui.Btn("Remove placeholder", () => { game.RemoveBankPlaceholder(item.Id); selectedId = null; dirty = detailDirty = true; }, "btn-ghost", "btn-small"));
            }
            var tabsList = game.State.BankTabs;
            if (tabsList.Count > 0)
            {
                // File the item in one of the player's tabs (or none). Dragging onto a tab does the same.
                int filed = game.BankTabOf(item.Id);
                var row = Ui.Div("chip-row", "bank-file-row");
                row.Add(Ui.Text("Tab", "dim", "small", "bank-file-label"));
                for (int i = -1; i < tabsList.Count; i++)
                {
                    int index = i;
                    var chip = Ui.Btn(i < 0 ? "None" : tabsList[i].Name, () => { game.SetItemBankTab(item.Id, index); dirty = detailDirty = true; }, "chip");
                    if (i >= 0 && tabsList[i].IconId != null) chip.Insert(0, ItemIcon.Plain(game.Content.Item(tabsList[i].IconId), tabsList[i].IconId, "icon-small"));
                    chip.EnableInClassList("selected", i == filed);
                    row.Add(chip);
                }
                detail.Add(row);
            }
            bool locked = game.State.LockedItems.Contains(item.Id);
            if (item.Category != ItemCategory.Currency)
            {
                var lockBtn = Ui.Btn(locked ? "Locked: won't sell" : "Lock (keep from selling)",
                    () => { game.SetLocked(item.Id, !locked); dirty = detailDirty = true; }, locked ? "btn-primary" : "btn-ghost", "btn-small", "bank-lock");
                lockBtn.Insert(0, LockIcon("btn-icon"));
                detail.Add(lockBtn);
            }
            if (item.Heal > 0)
            {
                bool isFood = game.State.FoodItemId == item.Id;
                detail.Add(Ui.Btn(isFood ? "Equipped as food" : "Use as combat food",
                    () => { game.SetFood(isFood ? null : item.Id); dirty = detailDirty = true; }, isFood ? "btn-ghost" : "btn-secondary"));
            }
            if (item.Equip != null)
            {
                string why = game.CanEquip(item.Id);
                var equip = Ui.Btn(why == null ? "Equip" : why, () =>
                {
                    string reason;
                    if (game.Equip(item.Id, out reason)) toasts.Show("Equipped " + item.Name, "toast-info", null, Art.Item(item.Id));
                    else toasts.Show(reason, "toast-danger");
                    dirty = detailDirty = true;
                }, why == null ? "btn-primary" : "btn-ghost", "btn-small");
                equip.SetEnabled(why == null);
                detail.Add(equip);
            }
            if (item.Totem != null)
            {
                var act = Totems.Active(game.State, item.Totem.Kind);
                var actItem = act != null ? game.Content.Item(act.ItemId) : null;
                if (actItem != null)
                    detail.Add(Ui.Text("Active now: " + actItem.Name + ", " + Format.Whole(act.Charges) + " " + Totems.Unit(item.Totem.Kind) + " left"
                        + (act.ItemId == item.Id ? " (using this adds its charges)" : " (using this replaces it)"), "dim", "small"));
                detail.Add(Ui.Btn("Use totem", () =>
                {
                    string reason;
                    if (game.UseTotem(item.Id, out reason)) toasts.Show(item.Name + ": " + Totems.Describe(item.Totem), "toast-level", null, Art.Item(item.Id));
                    else toasts.Show(reason, "toast-danger");
                    dirty = detailDirty = true;
                }, "btn-primary", "btn-small"));
            }
            if (item.Category != ItemCategory.Currency && !locked && game.State.Bank.Count(item.Id) > 0)
            {
                var sell = Ui.Div("row", "sell-row");
                sell.Add(Ui.Btn("Sell 1", () => toasts.Sell(game, item.Id, 1), "btn-secondary", "btn-small"));
                sell.Add(Ui.Btn("Sell half", () => toasts.Sell(game, item.Id, game.State.Bank.Count(item.Id) / 2), "btn-secondary", "btn-small"));
                sell.Add(Ui.Btn("Sell all", () => toasts.Sell(game, item.Id, game.State.Bank.Count(item.Id)), "btn-danger", "btn-small"));
                detail.Add(sell);
            }
        }
    }
}
