using System;
using System.Collections.Generic;
using System.Globalization;
using UnityEngine;
using UnityEngine.UIElements;
using Rovlem.Util;

namespace Rovlem.Unity.UI
{
    /// <summary>
    /// The Exchange (sidebar): live sell/buy prices for the basic resources (<see cref="Exchange"/>), each with its
    /// change over the last hour, and a 24h price chart for the item picked. Sell or buy in steps of 1, 100 or all.
    /// </summary>
    public sealed class ExchangePanel : Panel
    {
        const double ChartSeconds = 24 * 3600;
        const int ChartPoints = 96;

        sealed class Row
        {
            public string ItemId;
            public VisualElement Root;
            public Label Sell, Buy, Trend, Owned, Stock;
            public readonly List<Button> BuyButtons = new List<Button>();
        }

        readonly Game game;
        readonly Toasts toasts;
        readonly List<Row> rows = new List<Row>();
        readonly LineChart chart;
        readonly LineChart.Series line;
        readonly Label chartTitle;
        string selected;
        float nextUpdate;

        public ExchangePanel(Game game, Toasts toasts) : base("panel", "exchange-panel")
        {
            this.game = game;
            this.toasts = toasts;
            Root.Add(Ui.Header(Art.Badge(Art.Skill("exchange"), "Exchange", "tone-gold"), "Exchange",
                "Prices drift through the day. Sell high, buy low. Big sales push a price down for a few hours."));

            var titleRow = Ui.Div("row", "exchange-chart-title");
            line = new LineChart.Series { Swatch = Ui.Div("legend-swatch", "tone-gold") };
            titleRow.Add(line.Swatch);
            chartTitle = Ui.Text("", "legend-name");
            titleRow.Add(chartTitle);
            Root.Add(titleRow);
            var frame = Ui.Div("graphs-frame", "exchange-chart");
            chart = new LineChart { XSpan = ChartSeconds };
            chart.Lines.Add(line);
            frame.Add(chart);
            Root.Add(frame);

            var scroll = new Carousel("panel-scroll");
            var list = Ui.Div("exchange-list");
            foreach (var id in game.ExchangeGoods) list.Add(BuildRow(id));
            scroll.Add(list);
            Root.Add(scroll);
            if (game.ExchangeGoods.Count > 0) Select(game.ExchangeGoods[0]);
        }

        VisualElement BuildRow(string itemId)
        {
            var item = game.Content.Item(itemId);
            var r = new Row { ItemId = itemId, Root = Ui.Div("card", "exchange-row") };
            r.Root.Add(Art.Sprite(Art.Item(itemId), Art.Px1, item.Name, "exchange-icon"));
            var info = Ui.Div("exchange-info");
            info.Add(Ui.Text(item.Name, "exchange-name"));
            r.Owned = Ui.Text("", "dim", "exchange-owned");
            info.Add(r.Owned);
            r.Stock = Ui.Text("", "small", "exchange-stock");
            info.Add(r.Stock);
            HoverCard.Hint(r.Stock, "Units on sale. Bought stock refills in about " + Format.Duration(Exchange.RestockSeconds)
                + "; now and then an item runs out for a few hours.");
            r.Root.Add(info);

            var prices = Ui.Div("exchange-prices");
            r.Sell = Ui.Text("", "exchange-sell");
            r.Buy = Ui.Text("", "dim", "exchange-buy");
            r.Trend = Ui.Text("", "exchange-trend");
            prices.Add(r.Sell);
            prices.Add(r.Buy);
            prices.Add(r.Trend);
            r.Root.Add(prices);
            HoverCard.Hint(r.Sell, "Coins per unit you get for selling now");
            HoverCard.Hint(r.Buy, "Coins per unit to buy now");
            HoverCard.Hint(r.Trend, "Market change over the last hour");

            var actions = Ui.Div("exchange-actions");
            var sellRow = Ui.Div("row");
            sellRow.Add(Ui.Btn("Sell 1", () => Sell(itemId, 1), "btn-small"));
            sellRow.Add(Ui.Btn("Sell 100", () => Sell(itemId, 100), "btn-small"));
            sellRow.Add(Ui.Btn("Sell all", () => Sell(itemId, long.MaxValue), "btn-small"));
            var buyRow = Ui.Div("row");
            r.BuyButtons.Add(Ui.Btn("Buy 1", () => Buy(itemId, 1), "btn-small"));
            r.BuyButtons.Add(Ui.Btn("Buy 100", () => Buy(itemId, 100), "btn-small"));
            r.BuyButtons.Add(Ui.Btn("Buy max", () => Buy(itemId, long.MaxValue), "btn-small"));
            foreach (var b in r.BuyButtons) buyRow.Add(b);
            actions.Add(sellRow);
            actions.Add(buyRow);
            r.Root.Add(actions);

            r.Root.RegisterCallback<ClickEvent>(e => Select(itemId));
            rows.Add(r);
            return r.Root;
        }

        void Sell(string itemId, long count)
        {
            long n = Math.Min(count, game.State.Bank.Count(itemId));
            long coins = game.ExchangeSell(itemId, count);
            if (n > 0 && coins > 0) toasts.Show("Sold " + Format.Whole(n) + " " + game.Content.Item(itemId).Name + " for " + Format.Whole(coins) + " coins", "toast-info", null, Art.Item(itemId));
            else if (game.State.LockedItems.Contains(itemId)) toasts.Show("That item is locked in the bank", "toast-info");
            nextUpdate = 0;
        }

        void Buy(string itemId, long count)
        {
            long got = game.ExchangeBuy(itemId, count);
            if (got > 0) toasts.Show("Bought " + Format.Whole(got) + " " + game.Content.Item(itemId).Name, "toast-info", null, Art.Item(itemId));
            else if (game.ExchangeStock(itemId) <= 0) toasts.Show("Out of stock", "toast-info");
            else toasts.Show("Not enough coins", "toast-info");
            nextUpdate = 0;
        }

        void Select(string itemId)
        {
            selected = itemId;
            foreach (var r in rows) r.Root.EnableInClassList("selected", r.ItemId == itemId);
            nextUpdate = 0;
        }

        public override void OnShow() { nextUpdate = 0; }

        public override void Refresh()
        {
            if (Time.unscaledTime < nextUpdate) return;
            nextUpdate = Time.unscaledTime + 1f;
            foreach (var r in rows)
            {
                Ui.SetText(r.Sell, Price(game.ExchangeSellPrice(r.ItemId)));
                Ui.SetText(r.Buy, "buy " + Price(game.ExchangeBuyPrice(r.ItemId)));
                double now = game.ExchangeMarketPrice(r.ItemId, 0), hourAgo = game.ExchangeMarketPrice(r.ItemId, 3600);
                double change = hourAgo > 0 ? now / hourAgo - 1 : 0;
                Ui.SetText(r.Trend, (change >= 0 ? "▲ " : "▼ ") + Format.Percent(Math.Abs(change)));
                r.Trend.EnableInClassList("up", change >= 0);
                r.Trend.EnableInClassList("down", change < 0);
                Ui.SetText(r.Owned, "In bank: " + Format.Whole(game.State.Bank.Count(r.ItemId)));
                long stock = game.ExchangeStock(r.ItemId);
                var ends = game.ExchangeShortageEnds(r.ItemId);
                if (ends != null)
                    Ui.SetText(r.Stock, "Out of stock · back in " + Format.Duration(Math.Max(60, (ends.Value - game.Now()).TotalSeconds)));
                else Ui.SetText(r.Stock, "Stock: " + Format.Whole(stock) + " / " + Format.Whole(Exchange.StockCap));
                r.Stock.EnableInClassList("empty", stock <= 0);
                r.Root.EnableInClassList("shortage", ends != null);
                foreach (var b in r.BuyButtons) b.SetEnabled(stock > 0);
            }
            if (selected == null) return;
            Ui.SetText(chartTitle, game.Content.Item(selected).Name + ": market price, last 24 hours");
            line.Points.Clear();
            for (int i = 0; i <= ChartPoints; i++)
            {
                double ago = ChartSeconds * (1 - i / (double)ChartPoints);
                line.Points.Add(new Vector2((float)(ChartSeconds - ago), (float)game.ExchangeMarketPrice(selected, ago)));
            }
            chart.Redraw(Price, "-24 hours");
        }

        static string Price(double v) { return v.ToString("0.00", CultureInfo.InvariantCulture); }
    }
}
