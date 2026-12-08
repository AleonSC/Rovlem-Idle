using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Rovlem.Util;

namespace Rovlem.Unity.UI
{
    /// <summary>
    /// Every item the player owns as a tile grid split into category tabs, with a totals strip in the header,
    /// search and sort over the grid, and a detail card for the selected item (sell one/half/all, lock, set as
    /// combat food). The footer's "Sell all" sells everything unlocked in the open tab (asks first unless
    /// turned off in Settings). Tiles are kept
    /// and updated in place when the bank changes. The detail card is the item's simple card (as on hover)
    /// with the item's buttons under it. It rebuilds for a new selection; only the card part rebuilds when the
    /// item's count changes, so the buttons stay put while you click them.
    /// </summary>
    public sealed class BankPanel : Panel
    {
        readonly Game game;
        readonly Toasts toasts;
        readonly Action<string> openWiki;
        readonly Label statItems, statValue, statLocked, sellInfo;
        readonly VisualElement tabRow;
        readonly Dictionary<Tab, Label> tabCounts = new Dictionary<Tab, Label>();
        enum Tab { All, Resources, Bars, Food, Equipment, Misc }
        Tab tab;
        readonly TextField search;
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
        enum SortBy { Default, Name, Value, Count, Category }
        SortBy sort;
        readonly VisualElement sortRow;
        readonly Button sellAllBtn;
        float confirmUntil = -1;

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

            tabRow = Ui.Div("bank-tabs");
            foreach (Tab t in Enum.GetValues(typeof(Tab)))
            {
                var tt = t;
                // A plain Button, not Ui.Btn: the skins' .btn looks would fight the underline tab style.
                var b = new Button(() => { tab = tt; confirmUntil = -1; MarkTabs(); dirty = true; });
                b.AddToClassList("bank-tab");
                b.userData = t;
                b.Add(Ui.Text(t.ToString(), "bank-tab-name"));
                var n = Ui.Text("0", "bank-tab-count");
                b.Add(n);
                tabCounts[t] = n;
                tabRow.Add(b);
            }
            Root.Add(tabRow);
            MarkTabs();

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
                var chip = Ui.Btn(sb.ToString(), () => { sort = mode; MarkSort(); dirty = true; }, "chip");
                chip.userData = mode;
                sortRow.Add(chip);
            }
            tools.Add(sortRow);
            main.Add(tools);
            MarkSort();

            var scroll = new Carousel("panel-scroll");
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

        /// <summary>The category a tab shows; null for All (which also holds coins).</summary>
        static ItemCategory? TabCategory(Tab t)
        {
            switch (t)
            {
                case Tab.Resources: return ItemCategory.Resource;
                case Tab.Bars: return ItemCategory.Bar;
                case Tab.Food: return ItemCategory.Food;
                case Tab.Equipment: return ItemCategory.Equipment;
                case Tab.Misc: return ItemCategory.Misc;
                default: return null;
            }
        }

        static bool InTab(Tab t, ItemDef item)
        {
            var cat = TabCategory(t);
            return cat == null || (item != null && item.Category == cat.Value);
        }

        void MarkTabs()
        {
            foreach (var c in tabRow.Children()) c.EnableInClassList("selected", (Tab)c.userData == tab);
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
            string q = (search.value ?? "").Trim().ToLowerInvariant();
            if (q != lastSearch) { lastSearch = q; dirty = true; }
            if (dirty)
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
            long value = 0;
            int distinct = 0, locked = 0, sellStacks = 0;
            var perTab = new Dictionary<Tab, int>();
            foreach (Tab t in Enum.GetValues(typeof(Tab))) perTab[t] = 0;
            var stacks = new List<ItemStack>(bank.Items);
            Comparison<ItemStack> byName = (a, b) => string.Compare(c.ItemName(a.ItemId), c.ItemName(b.ItemId), StringComparison.CurrentCulture);
            switch (sort)
            {
                case SortBy.Name: stacks.Sort(byName); break;
                case SortBy.Value: StableSort(stacks, (a, b) => Worth(b).CompareTo(Worth(a))); break;
                case SortBy.Count: StableSort(stacks, (a, b) => b.Count.CompareTo(a.Count)); break;
                case SortBy.Category: stacks.Sort((a, b) => { int x = CategoryOrder(a).CompareTo(CategoryOrder(b)); return x != 0 ? x : byName(a, b); }); break;
            }

            order.Clear();
            tiles.Begin();
            foreach (var stack in stacks)
            {
                var item = c.Item(stack.ItemId);
                distinct++;
                if (item != null && item.Category != ItemCategory.Currency) value += item.SellValue * stack.Count;
                if (game.State.LockedItems.Contains(stack.ItemId)) locked++;
                foreach (Tab t in Enum.GetValues(typeof(Tab))) if (InTab(t, item)) perTab[t]++;
                if (!InTab(tab, item)) continue;
                if (game.SellsWithAll(stack.ItemId)) sellStacks++;
                string name = item != null ? item.Name : stack.ItemId;
                if (q.Length > 0 && !name.ToLowerInvariant().Contains(q)) continue;

                var id = stack.ItemId;
                var tile = tiles.Get(id);
                Ui.SetText(tile.Count, Format.Compact(stack.Count));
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

            Ui.Show(emptyText, order.Count == 0);
            Ui.SetText(emptyText, distinct == 0 ? "Your bank is empty. Everything you gather ends up here."
                : q.Length > 0 ? "Nothing in " + tab + " matches \"" + q + "\"." : "Nothing in " + tab + " yet.");
            Ui.SetText(statItems, Format.Whole(distinct));
            Ui.SetText(statValue, Format.Compact(value) + "g");
            Ui.SetText(statLocked, Format.Whole(locked));
            foreach (var kv in tabCounts) Ui.SetText(kv.Value, Format.Whole(perTab[kv.Key]));
            Ui.SetText(sellInfo, "Sells every unlocked item " + (tab == Tab.All ? "in your bank" : "in " + tab) + "  ·  "
                + sellStacks + (sellStacks == 1 ? " stack" : " stacks") + "  ·  locked items and your combat food are kept");
            if (selectedId != null && !bank.Has(selectedId)) { selectedId = null; detailDirty = true; }
            UpdateSellAll();
            UpdateDetailCounts();
        }

        Tile MakeTile(ItemDef item, string id)
        {
            var tile = new Tile { Root = Ui.Div("item-tile") };
            tile.Root.Add(ItemIcon.Make(item, id, "icon-large"));
            tile.Count = Ui.Text("", "item-count");
            tile.Root.Add(tile.Count);
            tile.Lock = LockIcon("item-lock");
            tile.Root.Add(tile.Lock);
            tile.Root.RegisterCallback<ClickEvent>(e => { selectedId = id; dirty = detailDirty = true; });
            return tile;
        }

        /// <summary>List.Sort isn't stable; keep first-seen order for ties so tiles don't jump around.</summary>
        static void StableSort(List<ItemStack> list, Comparison<ItemStack> cmp)
        {
            var index = new Dictionary<string, int>();
            for (int i = 0; i < list.Count; i++) index[list[i].ItemId] = i;
            list.Sort((a, b) => { int x = cmp(a, b); return x != 0 ? x : index[a.ItemId].CompareTo(index[b.ItemId]); });
        }

        int CategoryOrder(ItemStack st)
        {
            var it = game.Content.Item(st.ItemId);
            return it != null ? (int)it.Category : 99;
        }

        static VisualElement LockIcon(string cls)
        {
            return Art.Sprite(Art.Load("Ui", "lock"), 0, "Locked", cls, "lock-icon");
        }

        long Worth(ItemStack st)
        {
            var it = game.Content.Item(st.ItemId);
            return it != null ? it.SellValue * st.Count : 0;
        }

        void UpdateSellAll()
        {
            long v = game.ValueOfSellAll(TabCategory(tab));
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
            long coins = game.SellAllUnlocked(TabCategory(tab));
            if (coins > 0) toasts.Show("Sold everything unlocked" + (tab == Tab.All ? "" : " in " + tab) + " for " + Format.Compact(coins) + " coins", "toast-info", null, Art.Item(ItemIds.Coins));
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
            if (item.Category != ItemCategory.Currency && !locked)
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
