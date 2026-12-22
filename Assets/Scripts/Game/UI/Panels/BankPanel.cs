using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Every item the player owns as a tile grid in slot order (banner style: README "UI style"), with search and sort
    /// over the grid and a detail card for the selected item with a totals strip at its foot (the lock toggle is an
    /// open padlock on the selected tile; a tile's framed status icon shows a padlock when locked, the set's icon for
    /// gear a loadout holds or you wear, a bookmark on a ghost slot). Tabs: "All" (every tab's slots, then the untabbed ones) and the
    /// player's own tabs, made with "+" (name typed, icon picked by clicking an item in the bank) and dragged to
    /// reorder. Items are dragged onto another slot to move there (in any tab), onto a tab to file them in it, or
    /// onto "+" to start a new tab with them. On touch, hold a tile first so a swipe still scrolls. An item that
    /// runs out leaves a placeholder (a ghost tile) if its placeholder is on (per item, in its card). Selling happens in the Shop, not
    /// here. Items not looked at yet show NEW (and "N new" on their tabs) until pointed at, opened, or the bank is left. Tiles are kept and updated
    /// in place when the bank changes. The detail card is the item's simple card (as on hover) under a banner head, with the item's
    /// buttons under it. It rebuilds for a new selection; when the item's count changes only the count on its icon
    /// changes, so the buttons stay put while you click them. Portrait: the detail is a sheet over the grid (closed
    /// by its ✕ or by tapping the item again), and the tabs and sort chips scroll sideways (<see cref="SetPortrait"/>).
    /// With living light backdrops on, the page stands in a vault (<see cref="RoomBackdrop"/>).
    /// </summary>
    public sealed partial class BankPanel : Panel
    {
        readonly Game game;
        readonly Toasts toasts;
        readonly Action<string> openWiki;
        /// <summary>Opens the gear window on a gear set (the Set picker's gear button); null hides the button.</summary>
        readonly Action<string> openGear;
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
        /// <summary>The vault behind the page (living light).</summary>
        readonly RoomBackdrop room;
        readonly VisualElement grid;
        readonly VisualElement detail, detailBody, detailFoot;
        readonly Button wikiBtn;
        /// <summary>How much of the grid the portrait item sheet covers (0 in landscape or with no sheet).</summary>
        float sheetCover = -1;
        readonly KeyedRows<Tile> tiles;
        readonly Label emptyText;
        /// <summary>The tiles on show, in grid order.</summary>
        List<VisualElement> ShownTiles { get { return tiles.Order; } }
        readonly Action<string, long> onBank;
        bool dirty = true, detailDirty = true;
        /// <summary>Items whose count changed but that neither appeared nor ran out, while the sort doesn't go by
        /// count: only their tiles' counts and the totals need updating, not a full <see cref="Sync"/>.</summary>
        readonly HashSet<string> countsChanged = new HashSet<string>();
        /// <summary>Item names in lower case, for the search.</summary>
        readonly Dictionary<string, string> lowerNames = new Dictionary<string, string>();
        long detailCount = -1;
        VisualElement detailCard;
        /// <summary>The count on the detail card's icon, updated in place as the bank changes.</summary>
        Label detailCountLabel;
        string lastTyped = "", query = "";
        string selectedId;
        enum SortBy { Slots, Name, Value, Count, Category }
        SortBy sort;
        readonly VisualElement sortRow;
        /// <summary>The Skilling filter chip: on, the open tab shows only skilling items (<see cref="Game.IsSkillingItem"/>).</summary>
        readonly Button skillingChip;
        bool skillingOnly;

        sealed class Tile
        {
            public VisualElement Root;
            public Label Count;
            /// <summary>The selected, unlocked tile's open padlock (top-left): click to lock.</summary>
            public VisualElement Lock;
            /// <summary>Framed status icon top-right: a padlock (locked; click to unlock), the set's icon (gear a
            /// loadout holds or you wear), or a bookmark (a placeholder ghost slot).</summary>
            public VisualElement Status, StatusIcon;
            public string StatusShown, StatusHint; // what the status shows now ("lock", "set:<key>", "ghost"; null for nothing) and its hint
            public VisualElement Bookmark;
        }

        /// <summary>Gear a loadout holds (or you wear), by item id: the set's key and a hint. Rebuilt every <see cref="Sync"/>.</summary>
        readonly Dictionary<string, KeyValuePair<string, string>> inLoadout = new Dictionary<string, KeyValuePair<string, string>>();

        void FindLoadoutGear()
        {
            inLoadout.Clear();
            var c = game.Content;
            foreach (var kv in game.State.GearSets)
                for (int i = 0; i < kv.Value.Presets.Length; i++)
                {
                    if (game.IsWornLoadout(kv.Key, i)) continue;
                    foreach (var id in kv.Value.Presets[i].Values)
                        if (id != null && !inLoadout.ContainsKey(id))
                            inLoadout[id] = new KeyValuePair<string, string>(kv.Key, "Held in your " + GearSets.Name(c, kv.Key) + " " + GearSets.PresetName(i).ToLowerInvariant());
                }
            string worn = game.WornGearSet ?? game.CombatSet;
            foreach (var kv in game.State.Equipment)
                if (GearSets.InSet(kv.Key) && kv.Value != null && !inLoadout.ContainsKey(kv.Value))
                    inLoadout[kv.Value] = new KeyValuePair<string, string>(worn, "Wearing one (" + GearSets.Name(c, worn) + " gear)");
        }

        /// <summary>Point the tile's status icon at <paramref name="what"/> (change-only).</summary>
        void SetStatus(Tile tile, string what, Texture2D art, string hint)
        {
            Ui.Show(tile.Status, what != null);
            if (what == tile.StatusShown && hint == tile.StatusHint) return;
            tile.StatusShown = what;
            tile.StatusHint = hint;
            tile.Status.EnableInClassList("lock", what == "lock");
            tile.Status.EnableInClassList("clickable", what == "lock"); // only the padlock does something
            if (what == null) return;
            Art.Set(tile.StatusIcon, art);
            HoverCard.Hint(tile.Status, hint);
        }

        /// <summary>"N new" pips on the All tab and each custom tab (items not looked at yet).</summary>
        Label allNew;
        readonly List<Label> customNew = new List<Label>();

        public BankPanel(Game game, Toasts toasts, Action<string> openWiki = null, Action<string> openGear = null) : base("panel", "bank-panel")
        {
            this.openWiki = openWiki;
            this.openGear = openGear;
            this.game = game;
            this.toasts = toasts;
            onBank = OnBankChanged;
            game.State.Bank.Changed += onBank;

            // Banner head (Banner.Head): the bank's art, "◆ BANK ◆" on a plank; the totals sit at its right in portrait.
            VisualElement headCol;
            Root.Add(Banner.Head(Art.Sprite(Art.Skill("bank"), 0, "Bank"), "Bank", out header, out headCol, "bank-head"));
            stats = Ui.Div("bank-stats");
            statItems = Stat(stats, "Items");
            statValue = Stat(stats, "Total value");
            statValue.AddToClassList("bank-stat-gold");
            statLocked = Stat(stats, "Locked");
            Ui.MarkEnds(stats);

            // Plain Buttons, not Ui.Btn: the skins' .btn looks would fight the tab style (bank.uss).
            tabRow = Ui.Div("bank-tabs");
            allBtn = new Button(() => { if (!suppressClick) OpenTab(-1); });
            allBtn.AddToClassList("bank-tab");
            allBtn.Add(Ui.Text("ALL", "bank-tab-name"));
            allCount = Banner.Tag("0", "small", "bank-tab-count");
            allBtn.Add(allCount);
            allNew = Ui.Pip(allBtn, "bank-tab-new");
            tabRow.Add(allBtn);
            customRow = Ui.Div("bank-custom-tabs");
            tabRow.Add(customRow);
            addTabBtn = new Button(() => OpenEditor(-1)) { text = "+" };
            addTabBtn.AddToClassList("bank-tab");
            addTabBtn.AddToClassList("bank-tab-add");
            HoverCard.Hint(addTabBtn, "Make a tab (or drop an item here)");
            tabRow.Add(addTabBtn);
            editTabBtn = Ui.Btn("Edit tab", () => OpenEditor(custom), "btn-small", "bank-tab-edit");
            tabRow.Add(editTabBtn);
            Root.Add(tabRow);
            tabScroll = new Carousel("bank-tab-scroll");
            tabScroll.SetHorizontal(true);

            // Tab editor: a banner card (section title with what's being edited, the framed icon, name, buttons).
            editor = Banner.Card("bank-tab-editor");
            editor.Add(Banner.Section("Bank tab", out editTitle, "bank-editor-title"));
            var editRow = Ui.Div("row", "bank-editor-row");
            editIconBox = Banner.Frame(null, "bank-editor-icon");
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
            // Square search field with a magnifier inside its left end.
            var searchBox = Ui.Div("bank-search");
            search = new TextField { value = "" };
            search.AddToClassList("bank-search-input");
            search.textEdition.placeholder = "Search items…";
            search.textEdition.hidePlaceholderOnFocus = true;
            searchBox.Add(search);
            var glass = Art.Sprite(Art.Skill("magnifier"), 0, "Search", "bank-search-icon");
            glass.pickingMode = PickingMode.Ignore;
            searchBox.Add(glass);
            tools.Add(searchBox);
            sortRow = Ui.Div("chip-row", "bank-sort");
            sortRow.Add(Ui.Text("Sort", "dim", "small", "bank-sort-label"));
            foreach (SortBy sb in Enum.GetValues(typeof(SortBy)))
            {
                var mode = sb;
                var chip = new Button(() => { sort = mode; MarkSort(); dirty = true; }) { text = sb == SortBy.Slots ? "Your order" : sb.ToString() };
                chip.AddToClassList("banner-chip");
                chip.userData = mode;
                sortRow.Add(chip);
            }
            // The Skilling filter ends the same strip, after a thin rule (a toggle; the sort chips are pick-one).
            sortRow.Add(Ui.Div("bank-sort-rule"));
            skillingChip = new Button(() => { skillingOnly = !skillingOnly; skillingChip.EnableInClassList("selected", skillingOnly); dirty = true; }) { text = "Skilling" };
            skillingChip.AddToClassList("banner-chip");
            HoverCard.Hint(skillingChip, "Only skilling items: outfits, skill gloves, jewellery, stealth items and relics");
            sortRow.Add(skillingChip);
            tools.Add(sortRow);
            main.Add(tools);
            sortScroll = new Carousel("bank-sort-scroll");
            sortScroll.SetHorizontal(true);
            MarkSort();

            scroll = new Carousel("panel-scroll");
            grid = Ui.Div("item-grid");
            tiles = new KeyedRows<Tile>(grid, id => MakeTile(game.Content.Item(id), id), t => t.Root);
            // A row added or a resize while tiles are off their slots: measure the slots again.
            grid.RegisterCallback<GeometryChangedEvent>(e => { if (moving && e.target == grid) MeasureSlots(); });
            scroll.Add(grid);
            emptyText = Ui.Text("Your bank is empty. Everything you gather ends up here.", "dim", "empty-text");
            scroll.Add(emptyText);
            main.Add(scroll);
            // The vault's iron rack round the grid (living light only, rooms.uss).
            var rack = Ui.Div("bank-rack-frame");
            rack.pickingMode = PickingMode.Ignore;
            main.Insert(0, rack);
            foreach (var side in new[] { "left", "right" })
                foreach (var end in new[] { "top", "bottom" })
                {
                    var corner = Ui.Div("bank-rack-corner", side, end);
                    corner.pickingMode = PickingMode.Ignore;
                    main.Add(corner);
                }
            split.Add(main);

            // Landscape: a column right of the grid. Portrait: a sheet over the bottom of the grid (USS), with a
            // close button, hidden while nothing is selected; its contents scroll when they're taller than it.
            // A banner card with the wiki button in its top-right corner and the placeholder toggle at its foot,
            // above the totals strip.
            detail = Banner.Card("item-detail", "bank-detail");
            var sheetBar = Ui.Div("bank-sheet-bar");
            sheetBar.Add(Ui.Div("bank-sheet-handle"));
            sheetBar.Add(Ui.CloseBtn(CloseDetail, "Close", "bank-sheet-close"));
            detail.Add(sheetBar);
            var detailScroll = new Carousel("item-detail-scroll") { FitContent = true };
            detailBody = Ui.Div("item-detail-body");
            detailScroll.Add(detailBody);
            detail.Add(detailScroll);
            detailFoot = Ui.Div("bank-detail-foot");
            detail.Add(detailFoot);
            detail.Add(stats);
            if (openWiki != null)
            {
                wikiBtn = new Button(() => { if (selectedId != null) this.openWiki(selectedId); });
                wikiBtn.AddToClassList("bank-wiki-btn");
                wikiBtn.Add(Art.Sprite(Art.Skill("wiki"), 0, "Wiki", "bank-wiki-icon"));
                HoverCard.Hint(wikiBtn, "Open in wiki");
                detail.Add(wikiBtn);
            }
            split.Add(detail);
            Root.Add(split);

            Root.RegisterCallback<PointerDownEvent>(OnDown, TrickleDown.TrickleDown);
            Root.RegisterCallback<PointerMoveEvent>(OnMove, TrickleDown.TrickleDown);
            Root.RegisterCallback<PointerUpEvent>(OnUp, TrickleDown.TrickleDown);
            // Only our own capture ending (a tab button loses its capture to Root when a drag starts).
            Root.RegisterCallback<PointerCaptureOutEvent>(e => { if (e.target == Root) CancelDrag(); });
            MarkTabs();
            room = new RoomBackdrop(Root, "bank", 48f, 36f);
        }

        static Label Stat(VisualElement strip, string label)
        {
            var cell = Ui.Div("bank-stat");
            cell.Add(Ui.Text(label.ToUpperInvariant(), "bank-stat-label"));
            var v = Ui.Text("0", "bank-stat-value");
            cell.Add(v);
            strip.Add(cell);
            return v;
        }

        void MarkTabs()
        {
            allBtn.EnableInClassList("selected", custom < 0);
            allCount.EnableInClassList("off", custom >= 0);
            int i = 0;
            foreach (var c in customRow.Children())
            {
                c.EnableInClassList("selected", i == custom);
                if (i < customCounts.Count) customCounts[i].EnableInClassList("off", i != custom);
                i++;
            }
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
                if (list[i].IconId != null)
                {
                    var tabIcon = ItemIcon.Plain(game.Content.Item(list[i].IconId), list[i].IconId, "icon-small");
                    tabIcon.AddToClassList("bank-tab-icon");
                    b.Add(tabIcon);
                }
                if (!string.IsNullOrEmpty(list[i].Name)) b.Add(Ui.Text(list[i].Name.ToUpperInvariant(), "bank-tab-name"));
                else HoverCard.Hint(b, game.BankTabLabel(i));
                var n = Banner.Tag("0", "small", "bank-tab-count");
                b.Add(n);
                customCounts.Add(n);
                customNew.Add(Ui.Pip(b, "bank-tab-new"));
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
            Ui.SetText(editTitle, t == null ? "new" : "editing " + game.BankTabLabel(index));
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
            if (editIcon != null)
            {
                var icon = ItemIcon.Plain(game.Content.Item(editIcon), editIcon, "icon-large");
                icon.AddToClassList("banner-frame-sprite");
                editIconBox.Add(icon);
            }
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
            CancelDrag();
            EndMotion();
            foreach (var t in ShownTiles) game.MarkBankSeen((string)t.userData);
            dirty = true;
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

        void MarkSort() { Ui.MarkSelected(sortRow, sort); }

        void OnBankChanged(string id, long delta)
        {
            if (dirty) return; // a full Sync is coming anyway
            long now = game.State.Bank.Count(id);
            // A tile appears or turns into a placeholder, or the order goes by counts: everything may move.
            if (now <= 0 || now - delta <= 0 || sort == SortBy.Count || sort == SortBy.Value) { dirty = true; return; }
            countsChanged.Add(id);
        }

        public override void Refresh()
        {
            room.Tick(portrait);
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
                countsChanged.Clear();
                Sync(q);
            }
            else if (countsChanged.Count > 0 && !dragging) UpdateCounts();
            if (detailDirty) { detailDirty = false; BuildDetail(); }
            UpdatePortraitScroll();
            TickMotion();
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
                foreach (var t in ShownTiles)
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
                case SortBy.Value: Ui.StableSort(slots, (a, b) => Worth(b).CompareTo(Worth(a))); break;
                case SortBy.Count: Ui.StableSort(slots, (a, b) => bank.Count(b).CompareTo(bank.Count(a))); break;
                case SortBy.Category: Ui.StableSort(slots, (a, b) => CategoryOrder(a).CompareTo(CategoryOrder(b))); break;
            }

            FindLoadoutGear();
            tiles.Begin();
            foreach (var id in slots)
            {
                var item = c.Item(id);
                long count = bank.Count(id);
                if (q.Length > 0 && !LowerName(item, id).Contains(q)) continue;
                if (skillingOnly && !game.IsSkillingItem(id)) continue;
                var tile = tiles.Get(id);
                bool ghost = count <= 0;
                Ui.SetText(tile.Count, ghost ? "0" : Format.Compact(count));
                tile.Root.EnableInClassList("placeholder", ghost);
                bool isLocked = game.State.LockedItems.Contains(id);
                tile.Root.EnableInClassList("locked", isLocked);
                // Status top-right: locked beats held gear beats a ghost slot's bookmark.
                KeyValuePair<string, string> held;
                if (isLocked) SetStatus(tile, "lock", Art.Load("Ui", "lock"), "Locked: won't be sold. Click to unlock.");
                else if (inLoadout.TryGetValue(id, out held)) SetStatus(tile, "set:" + held.Key, Art.Skill(held.Key), held.Value);
                else if (ghost) SetStatus(tile, "ghost", Art.Load("Ui", "bookmark"), "Placeholder: this slot waits for the item to come back");
                else SetStatus(tile, null, null, null);
                // The selected tile's open padlock is the lock toggle (a locked tile's status padlock unlocks it).
                bool canLock = item == null || item.Category != ItemCategory.Currency;
                Ui.Show(tile.Lock, !isLocked && canLock && id == selectedId);
                Ui.Show(tile.Bookmark, !ghost && game.HasBankPlaceholder(id)); // a ghost tile already says it
                tile.Root.EnableInClassList("selected", id == selectedId);
                tile.Root.EnableInClassList("new", game.IsNewInBank(id));
            }
            tiles.End();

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
                if (i < customNew.Count) Ui.SetPip(customNew[i], nNew, " new");
            }
            Ui.SetText(allCount, Format.Whole(distinct));
            Ui.SetPip(allNew, fresh, " new");

            Ui.Show(emptyText, tiles.Count == 0);
            Ui.SetText(emptyText, distinct == 0 && custom < 0 ? "Your bank is empty. Everything you gather ends up here."
                : skillingOnly ? "No skilling items in " + TabName() + (q.Length > 0 ? " match \"" + q + "\"." : ". Outfits, skill gloves, jewellery, stealth items and relics show here.")
                : q.Length > 0 ? "Nothing in " + TabName() + " matches \"" + q + "\"."
                : "Nothing in " + TabName() + " yet. Drag items onto this tab to file them here.");
            Ui.SetText(statItems, Format.Whole(distinct));
            Ui.SetText(statValue, Format.Compact(value) + "g");
            Ui.SetText(statLocked, Format.Whole(locked));
            if (selectedId != null && !bank.Has(selectedId) && !slots.Contains(selectedId)) { selectedId = null; detailDirty = true; }
            UpdateDetailCounts();
        }

        /// <summary>Only counts changed (see <see cref="countsChanged"/>): those tiles, the total value and the detail.</summary>
        void UpdateCounts()
        {
            var bank = game.State.Bank;
            Tile tile;
            foreach (var id in countsChanged)
                if (tiles.TryGet(id, out tile)) Ui.SetText(tile.Count, Format.Compact(bank.Count(id)));
            countsChanged.Clear();
            Ui.SetText(statValue, Format.Compact(game.BankValue()) + "g");
            UpdateDetailCounts();
        }

        string LowerName(ItemDef item, string id)
        {
            string lower;
            if (!lowerNames.TryGetValue(id, out lower)) lowerNames[id] = lower = (item != null ? item.Name : id).ToLowerInvariant();
            return lower;
        }

        Tile MakeTile(ItemDef item, string id)
        {
            var tile = new Tile { Root = Ui.Div("item-tile", "bank-tile") };
            tile.Root.userData = id;
            // The selected tile's gold glow (Art/Ui/glow_ring around the tile, shown by USS while .selected).
            var glow = Ui.Div("bank-tile-glow");
            glow.pickingMode = PickingMode.Ignore;
            tile.Root.Add(glow);
            tile.Root.Add(ItemIcon.Make(item, id, "icon-large"));
            tile.Count = Ui.Text("", "item-count");
            tile.Root.Add(tile.Count);
            EventCallback<ClickEvent> toggleLock = e =>
            {
                e.StopPropagation();
                if (suppressClick || editing != -2) return;
                game.SetLocked(id, !game.State.LockedItems.Contains(id));
                dirty = detailDirty = true;
            };
            tile.Lock = Ui.Div("bank-tile-badge", "item-lock");
            tile.Lock.Add(Art.Sprite(Art.Load("Ui", "unlock"), 0, "Unlocked", "bank-tile-badge-icon"));
            HoverCard.Hint(tile.Lock, "Click to lock (keep from selling).");
            Ui.OnClick(tile.Lock, toggleLock);
            Ui.Show(tile.Lock, false);
            tile.Root.Add(tile.Lock);
            tile.Status = Ui.Div("bank-tile-badge", "bank-tile-status");
            tile.StatusIcon = Art.Slot(0, "bank-tile-badge-icon");
            tile.Status.Add(tile.StatusIcon);
            Ui.OnClick(tile.Status, e => { if (tile.StatusShown == "lock") toggleLock(e); });
            Ui.Show(tile.Status, false);
            tile.Root.Add(tile.Status);
            tile.Bookmark = Art.Sprite(Art.Load("Ui", "bookmark"), 0, "Placeholder on", "item-bookmark");
            tile.Bookmark.pickingMode = PickingMode.Ignore;
            tile.Root.Add(tile.Bookmark);
            var isNew = Banner.Tag("NEW", "small", "item-new"); // shown by USS while the tile is .new
            isNew.pickingMode = PickingMode.Ignore;
            tile.Root.Add(isNew);
            var root = tile.Root;
            tile.Root.RegisterCallback<PointerEnterEvent>(e => SeeTile(root, id));
            Ui.OnClick(tile.Root, e => { SeeTile(root, id); TileClicked(id); });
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
