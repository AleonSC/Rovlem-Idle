using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Rovlem.Util;

namespace Rovlem.Unity.UI
{
    /// <summary>
    /// Every item the player owns as a tile grid, with search, total value, and a detail card for the
    /// selected item (sell one/half/all, lock, set as combat food). Sort chips order the grid; "Sell all
    /// unlocked" sells everything not locked (asks first unless turned off in Settings). Tiles are kept
    /// and updated in place when the bank changes; the detail card rebuilds only for a new selection.
    /// </summary>
    public sealed class BankPanel : Panel
    {
        readonly Game game;
        readonly Toasts toasts;
        readonly Action<string> openWiki;
        readonly Label summary;
        readonly TextField search;
        readonly VisualElement grid;
        readonly VisualElement detail;
        readonly Dictionary<string, Tile> tiles = new Dictionary<string, Tile>();
        readonly Label emptyText;
        readonly List<VisualElement> order = new List<VisualElement>();
        readonly Action<string, long> onBank;
        bool dirty = true, detailDirty = true;
        Label ownedText, worthText;
        string lastSearch = "";
        string selectedId;
        enum SortBy { Default, Name, Value, Count, Category }
        SortBy sort;
        readonly VisualElement sortRow;
        readonly Button sellAllBtn, keepBtn;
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
            summary = Ui.Text("", "dim", "small");
            col.Add(summary);
            search = new TextField { value = "" };
            search.AddToClassList("search-field");
            header.Add(search);
            Root.Add(header);

            var tools = Ui.Div("row", "bank-tools");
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
            keepBtn = Ui.Btn("Keep materials", () => { game.State.SellAllKeepsMaterials = !game.State.SellAllKeepsMaterials; MarkKeep(); }, "chip", "bank-keep");
            keepBtn.tooltip = "Sell all skips ores, raw food and bars: things a skill or the shop uses up.";
            tools.Add(keepBtn);
            sellAllBtn = Ui.Btn("Sell all unlocked", SellAllClicked, "btn-danger", "btn-small", "bank-sell-all");
            tools.Add(sellAllBtn);
            Root.Add(tools);
            MarkSort();
            MarkKeep();

            var split = Ui.Div("bank-split");
            var scroll = new Carousel("panel-scroll");
            grid = Ui.Div("item-grid");
            scroll.Add(grid);
            emptyText = Ui.Text("Your bank is empty. Everything you gather ends up here.", "dim", "empty-text");
            scroll.Add(emptyText);
            split.Add(scroll);
            detail = Ui.Div("card", "item-detail");
            split.Add(detail);
            Root.Add(split);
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
            int distinct = 0;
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
            var shown = new HashSet<string>();
            foreach (var stack in stacks)
            {
                var item = c.Item(stack.ItemId);
                distinct++;
                value += item != null ? item.SellValue * stack.Count : 0;
                string name = item != null ? item.Name : stack.ItemId;
                if (q.Length > 0 && !name.ToLowerInvariant().Contains(q)) continue;

                var id = stack.ItemId;
                Tile tile;
                if (!tiles.TryGetValue(id, out tile)) { tile = MakeTile(item, id); tiles[id] = tile; grid.Add(tile.Root); }
                Ui.SetText(tile.Count, Format.Compact(stack.Count));
                bool locked = game.State.LockedItems.Contains(id);
                tile.Root.EnableInClassList("locked", locked);
                Ui.Show(tile.Lock, locked);
                tile.Root.EnableInClassList("selected", id == selectedId);
                shown.Add(id);
                order.Add(tile.Root);
            }
            var gone = new List<string>();
            foreach (var kv in tiles) if (!shown.Contains(kv.Key)) gone.Add(kv.Key);
            foreach (var id in gone) { tiles[id].Root.RemoveFromHierarchy(); tiles.Remove(id); }
            // Reorder only if needed (moving elements resets hover).
            bool inOrder = grid.childCount == order.Count;
            for (int i = 0; inOrder && i < order.Count; i++) inOrder = grid[i] == order[i];
            if (!inOrder) foreach (var e in order) e.BringToFront();

            Ui.Show(emptyText, distinct == 0);
            Ui.SetText(summary, distinct + " items  ·  worth " + Format.Compact(value) + " coins");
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

        void MarkKeep()
        {
            keepBtn.EnableInClassList("selected", game.State.SellAllKeepsMaterials);
            Ui.SetText(keepBtn, (game.State.SellAllKeepsMaterials ? "✓ " : "") + "Keep materials");
            UpdateSellAll();
        }

        void UpdateSellAll()
        {
            long v = game.ValueOfSellAll();
            sellAllBtn.SetEnabled(v > 0);
            Ui.SetText(sellAllBtn, confirmUntil > 0 ? "Sure? Sell for " + Format.Compact(v) + "g" : v > 0 ? "Sell all unlocked (" + Format.Compact(v) + "g)" : "Sell all unlocked");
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
            long coins = game.SellAllUnlocked();
            if (coins > 0) toasts.Show("Sold everything unlocked for " + Format.Compact(coins) + " coins", "toast-info", null, Art.Item(ItemIds.Coins));
            dirty = true;
        }

        /// <summary>The detail card's counts, without rebuilding its buttons.</summary>
        void UpdateDetailCounts()
        {
            var item = game.Content.Item(selectedId);
            if (item == null || ownedText == null) return;
            long count = game.State.Bank.Count(item.Id);
            Ui.SetText(ownedText, "Owned: " + Format.Whole(count));
            if (worthText != null) Ui.SetText(worthText, "Sells for " + item.SellValue + " each (" + Format.Compact(item.SellValue * count) + " total)");
        }

        void BuildDetail()
        {
            detail.Clear();
            ownedText = worthText = null;
            var item = game.Content.Item(selectedId);
            if (item == null)
            {
                detail.Add(Ui.Text("Select an item", "dim"));
                return;
            }
            var top = Ui.Div("row");
            top.Add(ItemIcon.Make(item, item.Id, "icon-large"));
            var col = Ui.Div("header-col");
            col.Add(WikiLinks.Item(game.Content, item.Id, "h2"));
            col.Add(Ui.Text(item.Category.ToString(), "dim", "small"));
            top.Add(col);
            detail.Add(top);
            ownedText = Ui.Text("", "detail-line");
            detail.Add(ownedText);
            if (openWiki != null) detail.Add(Ui.Btn("Open in wiki", () => openWiki(item.Id), "btn-ghost", "btn-small"));
            bool locked = game.State.LockedItems.Contains(item.Id);
            if (item.Category != ItemCategory.Currency)
            {
                var lockBtn = Ui.Btn(locked ? "Locked: won't sell" : "Lock (keep from selling)",
                    () => { game.SetLocked(item.Id, !locked); dirty = detailDirty = true; }, locked ? "btn-primary" : "btn-ghost", "btn-small", "bank-lock");
                lockBtn.Insert(0, LockIcon("btn-icon"));
                detail.Add(lockBtn);
                worthText = Ui.Text("", "detail-line");
                detail.Add(worthText);
            }
            if (item.Heal > 0)
            {
                detail.Add(Ui.Text("Heals " + item.Heal + " HP", "good-text"));
                bool isFood = game.State.FoodItemId == item.Id;
                detail.Add(Ui.Btn(isFood ? "Equipped as food" : "Use as combat food",
                    () => { game.SetFood(isFood ? null : item.Id); dirty = detailDirty = true; }, isFood ? "btn-ghost" : "btn-secondary"));
            }
            if (item.Equip != null)
            {
                var e = item.Equip;
                var sk = game.Content.Skill(e.SkillId);
                detail.Add(Ui.Text(Gear.SlotName(e.Slot) + ": " + Gear.Describe(e), "good-text"));
                string why = game.CanEquip(item.Id);
                detail.Add(Ui.Text("Requires " + (sk != null ? sk.Name : e.SkillId) + " level " + e.Level, "dim", "small"));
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
                detail.Add(Ui.Text(Totems.Describe(item.Totem), "good-text"));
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
            UpdateDetailCounts();
        }
    }
}
