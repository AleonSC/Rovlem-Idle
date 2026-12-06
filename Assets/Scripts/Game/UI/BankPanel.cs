using System.Collections.Generic;
using System.Linq;
using UnityEngine;
using UnityEngine.UIElements;
using Rovlem.Util;

namespace Rovlem.Unity.UI
{
    /// <summary>
    /// Every item the player owns as a tile grid, with search, total value, and a detail card for the
    /// selected item (sell one/half/all, lock, set as combat food). Sort chips order the grid; "Sell all
    /// unlocked" sells everything not locked (asks first unless turned off in Settings). The grid only
    /// rebuilds when the bank, the sort or the locks change.
    /// </summary>
    public sealed class BankPanel : Panel
    {
        readonly Game game;
        readonly Toasts toasts;
        readonly System.Action<string> openWiki;
        readonly Label summary;
        readonly TextField search;
        readonly VisualElement grid;
        readonly VisualElement detail;
        readonly Dictionary<string, Tile> tiles = new Dictionary<string, Tile>();
        bool dirty = true;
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
        }

        public BankPanel(Game game, Toasts toasts, System.Action<string> openWiki = null) : base("panel", "bank-panel")
        {
            this.openWiki = openWiki;
            this.game = game;
            this.toasts = toasts;
            game.State.Bank.Changed += (id, delta) => dirty = true;

            var header = Ui.Div("panel-header");
            header.Add(Art.Badge(Art.Skill("bank"), "Bank", Theme.Gold));
            var col = Ui.Div("header-col");
            col.Add(Ui.Text("Bank", "h1"));
            summary = Ui.Text("", "dim", "small");
            col.Add(summary);
            header.Add(col);
            search = new TextField { value = "" };
            search.AddToClassList("search-field");
            header.Add(search);
            Root.Add(header);

            var tools = Ui.Div("row", "bank-tools");
            sortRow = Ui.Div("chip-row", "bank-sort");
            sortRow.Add(Ui.Text("Sort", "dim", "small", "bank-sort-label"));
            foreach (SortBy sb in System.Enum.GetValues(typeof(SortBy)))
            {
                var mode = sb;
                var chip = Ui.Btn(sb.ToString(), () => { sort = mode; MarkSort(); dirty = true; }, "chip");
                chip.userData = mode;
                sortRow.Add(chip);
            }
            tools.Add(sortRow);
            sellAllBtn = Ui.Btn("Sell all unlocked", SellAllClicked, "btn-danger", "btn-small", "bank-sell-all");
            tools.Add(sellAllBtn);
            Root.Add(tools);
            MarkSort();

            var split = Ui.Div("bank-split");
            var scroll = new ScrollView();
            scroll.AddToClassList("panel-scroll");
            grid = Ui.Div("item-grid");
            scroll.Add(grid);
            split.Add(scroll);
            detail = Ui.Div("card", "item-detail");
            split.Add(detail);
            Root.Add(split);
        }

        public override void OnShow() { dirty = true; confirmUntil = -1; }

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
            if (!dirty) return;
            dirty = false;
            Rebuild(q);
        }

        void Rebuild(string q)
        {
            var bank = game.State.Bank;
            var c = game.Content;
            long value = 0;
            int distinct = 0;
            grid.Clear();
            tiles.Clear();
            var stacks = bank.Items.ToList();
            switch (sort)
            {
                case SortBy.Name: stacks = stacks.OrderBy(st => c.ItemName(st.ItemId)).ToList(); break;
                case SortBy.Value: stacks = stacks.OrderByDescending(st => Worth(st)).ToList(); break;
                case SortBy.Count: stacks = stacks.OrderByDescending(st => st.Count).ToList(); break;
                case SortBy.Category: stacks = stacks.OrderBy(st => c.Item(st.ItemId) != null ? (int)c.Item(st.ItemId).Category : 99).ThenBy(st => c.ItemName(st.ItemId)).ToList(); break;
            }
            foreach (var stack in stacks)
            {
                var item = c.Item(stack.ItemId);
                distinct++;
                value += item != null ? item.SellValue * stack.Count : 0;
                string name = item != null ? item.Name : stack.ItemId;
                if (q.Length > 0 && !name.ToLowerInvariant().Contains(q)) continue;

                var id = stack.ItemId;
                var tile = new Tile { Root = Ui.Div("item-tile") };
                tile.Root.tooltip = name;
                tile.Root.Add(ItemIcon.Make(item, id, "icon-large"));
                tile.Count = Ui.Text(Format.Compact(stack.Count), "item-count");
                tile.Root.Add(tile.Count);
                if (game.State.LockedItems.Contains(id))
                {
                    tile.Root.AddToClassList("locked");
                    tile.Root.Add(LockIcon("item-lock"));
                }
                tile.Root.EnableInClassList("selected", id == selectedId);
                tile.Root.RegisterCallback<ClickEvent>(e => { selectedId = id; dirty = true; });
                tiles[id] = tile;
                grid.Add(tile.Root);
            }
            if (distinct == 0) grid.Add(Ui.Text("Your bank is empty. Everything you gather ends up here.", "dim", "empty-text"));
            Ui.SetText(summary, distinct + " items  ·  worth " + Format.Compact(value) + " coins");
            if (selectedId != null && !bank.Has(selectedId)) selectedId = null;
            UpdateSellAll();
            BuildDetail();
        }

        static VisualElement LockIcon(string cls)
        {
            var e = Art.Sprite(Art.Load("Ui", "lock"), 9, "Locked", cls);
            e.style.width = 9 * 2;
            e.style.height = 11 * 2;
            return e;
        }

        long Worth(ItemStack st)
        {
            var it = game.Content.Item(st.ItemId);
            return it != null ? it.SellValue * st.Count : 0;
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
            if (coins > 0) toasts.Show("Sold everything unlocked for " + Format.Compact(coins) + " coins", "toast-info", Theme.Gold, Art.Item(ItemIds.Coins));
            dirty = true;
        }

        void BuildDetail()
        {
            detail.Clear();
            var item = game.Content.Item(selectedId);
            if (item == null)
            {
                detail.Add(Ui.Text("Select an item", "dim"));
                return;
            }
            long count = game.State.Bank.Count(item.Id);
            var top = Ui.Div("row");
            top.Add(ItemIcon.Make(item, item.Id, "icon-large"));
            var col = Ui.Div("header-col");
            col.Add(WikiLinks.Item(game.Content, item.Id, "h2"));
            col.Add(Ui.Text(item.Category.ToString(), "dim", "small"));
            top.Add(col);
            detail.Add(top);
            detail.Add(Ui.Text("Owned: " + Format.Whole(count), "detail-line"));
            if (openWiki != null) detail.Add(Ui.Btn("Open in wiki", () => openWiki(item.Id), "btn-ghost", "btn-small"));
            bool locked = game.State.LockedItems.Contains(item.Id);
            if (item.Category != ItemCategory.Currency)
            {
                var lockBtn = Ui.Btn(locked ? "Locked: won't sell" : "Lock (keep from selling)",
                    () => { game.SetLocked(item.Id, !locked); dirty = true; }, locked ? "btn-primary" : "btn-ghost", "btn-small", "bank-lock");
                lockBtn.Insert(0, LockIcon("btn-icon"));
                detail.Add(lockBtn);
            }
            if (item.Category != ItemCategory.Currency)
                detail.Add(Ui.Text("Sells for " + item.SellValue + " each (" + Format.Compact(item.SellValue * count) + " total)", "detail-line"));
            if (item.Heal > 0)
            {
                detail.Add(Ui.Text("Heals " + item.Heal + " HP", "good-text"));
                bool isFood = game.State.FoodItemId == item.Id;
                detail.Add(Ui.Btn(isFood ? "Equipped as food" : "Use as combat food",
                    () => { game.State.FoodItemId = isFood ? null : item.Id; dirty = true; }, isFood ? "btn-ghost" : "btn-secondary"));
            }
            if (item.Category != ItemCategory.Currency && !locked)
            {
                var sell = Ui.Div("row", "sell-row");
                sell.Add(Ui.Btn("Sell 1", () => Sell(item, 1), "btn-secondary", "btn-small"));
                sell.Add(Ui.Btn("Sell half", () => Sell(item, game.State.Bank.Count(item.Id) / 2), "btn-secondary", "btn-small"));
                sell.Add(Ui.Btn("Sell all", () => Sell(item, game.State.Bank.Count(item.Id)), "btn-danger", "btn-small"));
                detail.Add(sell);
            }
        }

        void Sell(ItemDef item, long count)
        {
            long coins = game.SellItem(item.Id, count);
            if (coins > 0) toasts.Show("Sold for " + Format.Compact(coins) + " coins", "toast-info", Theme.Gold);
        }
    }
}
