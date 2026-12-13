using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Every item the player owns as a tile grid in slot order, with a totals strip in the header, search, sort
    /// over the grid, and a detail card for the selected item (the lock toggle is a padlock on the selected tile;
    /// set as combat food, file in a tab). Tabs: "All" (every tab's slots, then the untabbed ones) and the
    /// player's own tabs, made with "+" (name typed, icon picked by clicking an item in the bank) and dragged to
    /// reorder. Items are dragged onto another slot to move there (in any tab), onto a tab to file them in it, or
    /// onto "+" to start a new tab with them. On touch, hold a tile first so a swipe still scrolls. An item that
    /// runs out leaves a placeholder (a ghost tile) if its placeholder is on (per item, in its card). Selling happens in the Shop, not
    /// here. Items not looked at yet show NEW (and "N new" on their tabs) until pointed at, opened, or the bank is left. Tiles are kept and updated
    /// in place when the bank changes. The detail card is the item's simple card (as on hover) with the item's
    /// buttons under it. It rebuilds for a new selection; only the card part rebuilds when the item's count
    /// changes, so the buttons stay put while you click them. Portrait: the detail is a sheet over the grid (closed
    /// by its ✕ or by tapping the item again), and the tabs and sort chips scroll sideways (<see cref="SetPortrait"/>).
    /// </summary>
    public sealed partial class BankPanel : Panel
    {
        readonly Game game;
        readonly Toasts toasts;
        readonly Action<string> openWiki;
        readonly Label statItems, statValue, statLocked, allCount;
        readonly VisualElement tabRow, customRow, tools;
        // The totals strip: at the foot of the detail card in landscape, in the header in portrait (see SetPortrait).
        readonly VisualElement header, stats;
        // Portrait only: the tabs and the sort chips each scroll sideways on one line (see SetPortrait).
        readonly Carousel tabScroll, sortScroll;
        bool portrait;
        // Frames left to keep the open tab / the selected tile scrolled into view (layout settles over a few frames).
        int revealTab, revealSelected;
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
        readonly VisualElement detail, detailBody;
        /// <summary>How much of the grid the portrait item sheet covers (0 in landscape or with no sheet).</summary>
        float sheetCover = -1;
        readonly KeyedRows<Tile> tiles;
        readonly Label emptyText;
        readonly List<VisualElement> order = new List<VisualElement>();
        readonly Action<string, long> onBank;
        bool dirty = true, detailDirty = true;
        long detailCount = -1;
        VisualElement detailCard;
        string lastTyped = "", query = "";
        string selectedId;
        enum SortBy { Slots, Name, Value, Count, Category }
        SortBy sort;
        readonly VisualElement sortRow;

        sealed class Tile
        {
            public VisualElement Root;
            public Label Count;
            public VisualElement Lock;
            public int LockShown = -1; // which padlock art is set: -1 none yet, 0 open, 1 locked
            public VisualElement Bookmark;
        }

        /// <summary>"N new" pips on the All tab and each custom tab (items not looked at yet).</summary>
        Label allNew;
        readonly List<Label> customNew = new List<Label>();

        public BankPanel(Game game, Toasts toasts, Action<string> openWiki = null) : base("panel", "bank-panel")
        {
            this.openWiki = openWiki;
            this.game = game;
            this.toasts = toasts;
            onBank = (id, delta) => dirty = true;
            game.State.Bank.Changed += onBank;

            VisualElement col;
            header = Ui.Header(Art.Badge(Art.Skill("bank"), "Bank", "tone-gold"), "Bank", out col);
            stats = Ui.Div("bank-stats");
            statItems = Stat(stats, "Items");
            statValue = Stat(stats, "Total value");
            statValue.AddToClassList("bank-stat-gold");
            statLocked = Stat(stats, "Locked");
            Ui.MarkEnds(stats);
            Root.Add(header);

            // Plain Buttons, not Ui.Btn: the skins' .btn looks would fight the underline tab style.
            tabRow = Ui.Div("bank-tabs");
            allBtn = new Button(() => { if (!suppressClick) OpenTab(-1); });
            allBtn.AddToClassList("bank-tab");
            allBtn.Add(Ui.Text("All", "bank-tab-name"));
            allCount = Ui.Text("0", "bank-tab-count");
            allBtn.Add(allCount);
            allNew = NewPip(allBtn);
            tabRow.Add(allBtn);
            customRow = Ui.Div("bank-custom-tabs");
            tabRow.Add(customRow);
            addTabBtn = new Button(() => OpenEditor(-1)) { text = "+" };
            addTabBtn.AddToClassList("bank-tab");
            addTabBtn.AddToClassList("bank-tab-add");
            HoverCard.Hint(addTabBtn, "Make a tab (or drop an item here)");
            tabRow.Add(addTabBtn);
            editTabBtn = Ui.Btn("Edit tab", () => OpenEditor(custom), "btn-ghost", "btn-small", "bank-tab-edit");
            tabRow.Add(editTabBtn);
            Root.Add(tabRow);
            tabScroll = new Carousel("bank-tab-scroll");
            tabScroll.SetHorizontal(true);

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
            editCol.Add(Ui.Text("Pick an item below as this tab's icon.", "dim", "small", "bank-editor-hint"));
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
            tools = Ui.Div("row", "bank-tools");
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
            main.Add(tools);
            sortScroll = new Carousel("bank-sort-scroll");
            sortScroll.SetHorizontal(true);
            MarkSort();

            scroll = new Carousel("panel-scroll");
            grid = Ui.Div("item-grid");
            tiles = new KeyedRows<Tile>(grid, id => MakeTile(game.Content.Item(id), id), t => t.Root);
            scroll.Add(grid);
            emptyText = Ui.Text("Your bank is empty. Everything you gather ends up here.", "dim", "empty-text");
            scroll.Add(emptyText);
            main.Add(scroll);
            split.Add(main);

            // Landscape: a column right of the grid. Portrait: a sheet over the bottom of the grid (USS), with a
            // close button, hidden while nothing is selected; its contents scroll when they're taller than it.
            detail = Ui.Div("card", "item-detail");
            var sheetBar = Ui.Div("bank-sheet-bar");
            sheetBar.Add(Ui.Div("bank-sheet-handle"));
            sheetBar.Add(Ui.CloseBtn(CloseDetail, "Close", "bank-sheet-close"));
            detail.Add(sheetBar);
            var detailScroll = new Carousel("item-detail-scroll") { FitContent = true };
            detailBody = Ui.Div("item-detail-body");
            detailScroll.Add(detailBody);
            detail.Add(detailScroll);
            detail.Add(stats);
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

        /// <summary>
        /// Portrait: "All" and the custom tabs go in a sideways carousel ("+" and "Edit tab" stay outside it, always
        /// reachable), and so do the sort chips. Landscape: both wrap as plain rows.
        /// </summary>
        public override void SetPortrait(bool p)
        {
            if (p == portrait) return;
            portrait = p;
            if (p)
            {
                tabScroll.Add(allBtn);
                tabScroll.Add(customRow);
                tabRow.Insert(0, tabScroll);
                sortScroll.Add(sortRow);
                tools.Insert(1, sortScroll);
                header.Add(stats);
            }
            else
            {
                tabRow.Insert(0, allBtn);
                tabRow.Insert(1, customRow);
                tabScroll.RemoveFromHierarchy();
                tools.Insert(1, sortRow);
                sortScroll.RemoveFromHierarchy();
                detail.Add(stats);
            }
            revealTab = 3;
        }


        /// <summary>Open a custom tab (index), or -1 for All.</summary>
        void OpenTab(int index)
        {
            custom = index;
            if (editing >= 0 && editing != index) CloseEditor();
            MarkTabs();
            revealTab = 3;
            dirty = true;
        }

        string TabName() { return custom >= 0 ? game.BankTabLabel(custom) : "All"; }

        /// <summary>Rebuild the custom tab buttons after this panel added, renamed, moved or removed one.</summary>
        void BuildCustomTabs()
        {
            builtTabsVersion = tabsVersion;
            customRow.Clear();
            customCounts.Clear();
            customNew.Clear();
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
                if (!string.IsNullOrEmpty(list[i].Name)) b.Add(Ui.Text(list[i].Name, "bank-tab-name"));
                else HoverCard.Hint(b, game.BankTabLabel(i));
                var n = Ui.Text("0", "bank-tab-count");
                b.Add(n);
                customCounts.Add(n);
                customNew.Add(NewPip(b));
                customRow.Add(b);
            }
            MarkTabs();
            revealTab = 3;
        }

        // ---------------- Tab editor ----------------

        void OpenEditor(int index)
        {
            if (index == -1 && game.State.BankTabs.Count >= Game.MaxBankTabs) return;
            editing = index;
            var t = index >= 0 ? game.State.BankTabs[index] : null;
            Ui.SetText(editTitle, t == null ? "New tab" : "Edit " + game.BankTabLabel(index));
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

        public override void OnShow() { dirty = detailDirty = true; }

        /// <summary>Leaving the bank: every item on show has been seen.</summary>
        public override void OnHide()
        {
            foreach (var t in order) game.MarkBankSeen((string)t.userData);
            dirty = true;
        }

        static Label NewPip(VisualElement parent)
        {
            var l = Ui.Text("", "bank-tab-new");
            l.pickingMode = PickingMode.Ignore;
            Ui.Show(l, false);
            parent.Add(l);
            return l;
        }

        /// <summary>Pointing at or opening a new tile counts as seeing it.</summary>
        void SeeTile(VisualElement root, string id)
        {
            if (!root.ClassListContains("new")) return;
            game.MarkBankSeen(id);
            root.EnableInClassList("new", false);
            dirty = true; // tab pips recount
        }
        public override void Unbind() { game.State.Bank.Changed -= onBank; }

        void MarkSort()
        {
            foreach (var c in sortRow.Children())
                if (c is Button) c.EnableInClassList("selected", (SortBy)c.userData == sort);
        }

        public override void Refresh()
        {
            if (dragKind != DragKind.None && !dragging && touchPress && Time.unscaledTime - pressTime >= TouchHold) StartDrag();
            // Normalise the query only when the typed text changed, not every frame.
            string typed = search.value ?? "";
            if (typed != lastTyped) { lastTyped = typed; query = typed.Trim().ToLowerInvariant(); dirty = true; }
            string q = query;
            if (builtTabsVersion != tabsVersion && !dragging) { BuildCustomTabs(); dirty = true; }
            // Don't move tiles out from under a drag; catch up when it ends.
            if (dirty && !dragging)
            {
                dirty = false;
                Sync(q);
            }
            if (detailDirty) { detailDirty = false; BuildDetail(); }
            UpdatePortraitScroll();
        }

        /// <summary>
        /// Portrait: pad the grid by the item sheet's height so its last row can scroll clear of the sheet, keep a
        /// newly selected tile out from under the sheet, and keep the open tab in view in the tab strip.
        /// </summary>
        void UpdatePortraitScroll()
        {
            float cover = 0;
            if (detail.resolvedStyle.position == Position.Absolute && detail.resolvedStyle.display == DisplayStyle.Flex)
            {
                cover = detail.layout.height;
                if (float.IsNaN(cover)) cover = 0;
            }
            if (Mathf.Abs(cover - sheetCover) > 0.5f)
            {
                sheetCover = cover;
                if (cover > 0) grid.style.paddingBottom = cover + 20;
                else grid.style.paddingBottom = new StyleLength(StyleKeyword.Null);
            }
            if (revealSelected > 0 && !dragging)
            {
                revealSelected--;
                foreach (var t in order)
                    if ((string)t.userData == selectedId) { scroll.ScrollIntoView(t, cover); break; }
            }
            if (revealTab > 0 && portrait && !dragging)
            {
                revealTab--;
                var el = custom < 0 ? allBtn : custom < customRow.childCount ? customRow[custom] : null;
                if (el != null) tabScroll.ScrollIntoView(el);
            }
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
            foreach (var id in slots)
            {
                var item = c.Item(id);
                long count = bank.Count(id);
                string name = item != null ? item.Name : id;
                if (q.Length > 0 && !name.ToLowerInvariant().Contains(q)) continue;
                var tile = tiles.Get(id);
                bool ghost = count <= 0;
                Ui.SetText(tile.Count, ghost ? "" : Format.Compact(count));
                tile.Root.EnableInClassList("placeholder", ghost);
                bool isLocked = game.State.LockedItems.Contains(id);
                tile.Root.EnableInClassList("locked", isLocked);
                // The padlock: always on locked tiles; on the selected tile it's also shown open, as the lock toggle.
                bool canLock = item == null || item.Category != ItemCategory.Currency;
                Ui.Show(tile.Lock, isLocked || (canLock && id == selectedId));
                tile.Lock.EnableInClassList("open", !isLocked);
                if (tile.LockShown != (isLocked ? 1 : 0))
                {
                    tile.LockShown = isLocked ? 1 : 0;
                    Art.Set(tile.Lock, Art.Load("Ui", isLocked ? "lock" : "unlock"));
                    HoverCard.Hint(tile.Lock, isLocked ? "Locked: won't be sold. Click to unlock." : "Click to lock (keep from selling).");
                }
                Ui.Show(tile.Bookmark, !ghost && game.HasBankPlaceholder(id)); // a ghost tile already says it
                tile.Root.EnableInClassList("selected", id == selectedId);
                tile.Root.EnableInClassList("new", game.IsNewInBank(id));
                order.Add(tile.Root);
            }
            tiles.End();
            // Reorder only if needed (moving elements resets hover).
            bool inOrder = grid.childCount == order.Count;
            for (int i = 0; inOrder && i < order.Count; i++) inOrder = grid[i] == order[i];
            if (!inOrder) foreach (var e in order) e.BringToFront();

            long value = game.BankValue();
            int distinct = 0, locked = 0, fresh = 0;
            foreach (var st in bank.Items)
            {
                if (st.Count <= 0) continue;
                distinct++;
                if (game.IsNewInBank(st.ItemId)) fresh++;
                if (game.State.LockedItems.Contains(st.ItemId)) locked++;
            }
            for (int i = 0; i < tabs.Count && i < customCounts.Count; i++)
            {
                int n = 0;
                int nNew = 0;
                foreach (var id in tabs[i].Items) { if (bank.Count(id) > 0) n++; if (game.IsNewInBank(id)) nNew++; }
                Ui.SetText(customCounts[i], Format.Whole(n));
                if (i < customNew.Count) { Ui.SetText(customNew[i], nNew + " new"); Ui.Show(customNew[i], nNew > 0); }
            }
            Ui.SetText(allCount, Format.Whole(distinct));
            Ui.SetText(allNew, fresh + " new");
            Ui.Show(allNew, fresh > 0);

            Ui.Show(emptyText, order.Count == 0);
            Ui.SetText(emptyText, distinct == 0 && custom < 0 ? "Your bank is empty. Everything you gather ends up here."
                : q.Length > 0 ? "Nothing in " + TabName() + " matches \"" + q + "\"."
                : "Nothing in " + TabName() + " yet. Drag items onto this tab to file them here.");
            Ui.SetText(statItems, Format.Whole(distinct));
            Ui.SetText(statValue, Format.Compact(value) + "g");
            Ui.SetText(statLocked, Format.Whole(locked));
            if (selectedId != null && !slots.Contains(selectedId) && !bank.Has(selectedId)) { selectedId = null; detailDirty = true; }
            UpdateDetailCounts();
        }

        Tile MakeTile(ItemDef item, string id)
        {
            var tile = new Tile { Root = Ui.Div("item-tile") };
            tile.Root.userData = id;
            tile.Root.Add(ItemIcon.Make(item, id, "icon-large"));
            tile.Count = Ui.Text("", "item-count");
            tile.Root.Add(tile.Count);
            tile.Lock = Art.Slot(0, "item-lock", "lock-icon");
            tile.Lock.RegisterCallback<ClickEvent>(e =>
            {
                e.StopPropagation();
                if (suppressClick || editing != -2) return;
                game.SetLocked(id, !game.State.LockedItems.Contains(id));
                dirty = detailDirty = true;
            });
            tile.Root.Add(tile.Lock);
            tile.Bookmark = Art.Sprite(Art.Load("Ui", "bookmark"), 0, "Placeholder on", "item-bookmark");
            tile.Bookmark.pickingMode = PickingMode.Ignore;
            tile.Root.Add(tile.Bookmark);
            var isNew = Ui.Text("NEW", "item-new"); // shown by USS while the tile is .new
            isNew.pickingMode = PickingMode.Ignore;
            tile.Root.Add(isNew);
            var root = tile.Root;
            tile.Root.RegisterCallback<PointerEnterEvent>(e => SeeTile(root, id));
            tile.Root.RegisterCallback<ClickEvent>(e => { SeeTile(root, id); TileClicked(id); });
            return tile;
        }

        void TileClicked(string id)
        {
            if (suppressClick) return;
            if (editing != -2) { SetEditIcon(id); return; } // the tab editor is open: pick its icon
            if (portrait && id == selectedId) { CloseDetail(); return; } // tapping the open item again closes its sheet
            selectedId = id;
            revealSelected = 3;
            dirty = detailDirty = true;
        }

        void CloseDetail()
        {
            selectedId = null;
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
    }
}
