using System.Collections.Generic;
using UnityEngine.UIElements;
using Rovlem.Util;

namespace Rovlem.Unity.UI
{
    /// <summary>
    /// Every item the player owns as a tile grid, with search, total value, and a detail card for the
    /// selected item (sell one/half/all, set as combat food). The grid only rebuilds when the bank changes.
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

        public override void OnShow() { dirty = true; }

        public override void Refresh()
        {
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
            foreach (var stack in bank.Items)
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
                tile.Root.EnableInClassList("selected", id == selectedId);
                tile.Root.RegisterCallback<ClickEvent>(e => { selectedId = id; dirty = true; });
                tiles[id] = tile;
                grid.Add(tile.Root);
            }
            if (distinct == 0) grid.Add(Ui.Text("Your bank is empty. Everything you gather ends up here.", "dim", "empty-text"));
            Ui.SetText(summary, distinct + " items  ·  worth " + Format.Compact(value) + " coins");
            if (selectedId != null && !bank.Has(selectedId)) selectedId = null;
            BuildDetail();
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
            if (item.Category != ItemCategory.Currency)
                detail.Add(Ui.Text("Sells for " + item.SellValue + " each (" + Format.Compact(item.SellValue * count) + " total)", "detail-line"));
            if (item.Heal > 0)
            {
                detail.Add(Ui.Text("Heals " + item.Heal + " HP", "good-text"));
                bool isFood = game.State.FoodItemId == item.Id;
                detail.Add(Ui.Btn(isFood ? "Equipped as food" : "Use as combat food",
                    () => { game.State.FoodItemId = isFood ? null : item.Id; dirty = true; }, isFood ? "btn-ghost" : "btn-secondary"));
            }
            if (item.Category != ItemCategory.Currency)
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
