using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    // The picked good's card, in the look of the Shop's Skills card (exchange.uss .shop-card, .shop-tier-*): its name, five amounts
    // as growing piles (any other through Custom), the price against your coins, two numbers, and Buy or Sell.
    public sealed partial class TradingPostPanel
    {
        sealed class Lot { public VisualElement Root; public Label Label; public readonly List<VisualElement> Icons = new List<VisualElement>(); }

        static readonly string[] SellLots = { "10", "100", "Half", "Keep 1", "All" };
        const int SellAllLot = 4;

        readonly List<Lot> lots = new List<Lot>();
        VisualElement deal, dealTop, dealNameSlot, dealBody, dealLine, dealBuyWrap;
        Label dealKicker, dealText, dealLineNum, dealLineText, leftLabel, leftNum, rightLabel, rightNum, dealLocked;
        Button dealCustom, dealBuy, dealSell;
        TextField dealField;
        /// <summary>The box you last chose for buying and for selling (kept from good to good), and the one used now: the same, or the
        /// nearest that this good can do. -1: a typed amount, for this good only.</summary>
        int buyLot = 1, sellLot = SellAllLot, lot;
        long dealStamp = -1;

        VisualElement BuildDeal()
        {
            deal = Banner.Card("shop-card", "trade-deal");
            dealBody = Ui.Div("shop-card-body");
            deal.Add(dealBody);
            dealBody.Add(Banner.Kicker("", out dealKicker, "shop-card-kicker", "trade-deal-kicker"));
            dealTop = Ui.Div("trade-deal-top");
            dealNameSlot = Ui.Div("trade-deal-name-slot");
            dealTop.Add(dealNameSlot);
            dealBody.Add(dealTop);
            dealText = Ui.Text("", "shop-card-text", "trade-deal-text");
            dealBody.Add(dealText);
            dealBody.Add(Banner.Rule("shop-card-rule"));
            var strip = Ui.Div("shop-tier-strip");
            for (int i = 0; i < SellLots.Length; i++) strip.Add(MakeLot(i));
            dealBody.Add(strip);
            dealCustom = Ui.Btn("Custom", () => { PickLot(-1); RefreshDeal(); dealField.Focus(); }, "btn-ghost", "btn-small", "trade-custom");
            dealBody.Add(dealCustom);
            dealField = new TextField { maxLength = 9, value = "" };
            dealField.AddToClassList("buy-card-amount");
            dealField.AddToClassList("trade-custom-amount");
            dealBody.Add(dealField);
            dealBody.Add(Banner.Rule("shop-card-rule"));
            dealLine = Ui.Div("row", "trade-deal-line");
            dealLine.Add(Art.Sprite(Art.Item(ItemIds.Coins), 0, "Coins", "trade-deal-coin"));
            dealLineNum = Ui.Text("", "trade-deal-num");
            dealLine.Add(dealLineNum);
            dealLineText = Ui.Text("", "trade-deal-each");
            dealLine.Add(dealLineText);
            dealBody.Add(dealLine);
            var pair = Ui.Div("trade-pair");
            leftNum = PairCell(pair, out leftLabel);
            rightNum = PairCell(pair, out rightLabel);
            Ui.MarkEnds(pair);
            dealBody.Add(pair);
            dealBody.Add(Ui.Div("shop-card-spacer"));
            dealBuy = Ui.Btn("", BuyPicked);
            dealBuyWrap = Banner.Ribbon(dealBuy, "shop-card-buy", "trade-buy");
            dealBody.Add(dealBuyWrap);
            dealSell = Ui.Btn("", SellPicked, "btn-danger", "trade-sell");
            dealBody.Add(dealSell);
            dealLocked = Ui.Text("Locked in your bank: unlock it there to sell it.", "shop-card-lock", "trade-locked");
            dealBody.Add(dealLocked);
            return deal;
        }

        static Label PairCell(VisualElement pair, out Label label)
        {
            var cell = Ui.Div("trade-pair-cell");
            label = Ui.Text("", "sell-stat-label");
            cell.Add(label);
            var num = Ui.Text("", "trade-pair-num");
            cell.Add(num);
            pair.Add(cell);
            return num;
        }

        /// <summary>An amount: the good itself, one more of it in each box, over its label.</summary>
        VisualElement MakeLot(int i)
        {
            var l = new Lot { Root = Ui.Div("shop-tier-pip", "trade-lot") };
            var well = Ui.Div("shop-well", "shop-tier-well", "trade-pile-" + (i + 1));
            for (int k = 0; k <= i; k++)
            {
                var icon = Art.Slot(0, "trade-pile-icon", "at-" + k);
                l.Icons.Add(icon);
                well.Add(icon);
            }
            l.Root.Add(well);
            l.Label = Ui.Text("", "shop-tier-label");
            l.Root.Add(l.Label);
            Ui.NoPicking(l.Root);
            l.Root.pickingMode = PickingMode.Position;
            Ui.OnClick(l.Root, e => PickLot(i));
            lots.Add(l);
            return l.Root;
        }

        /// <summary>Portrait: the coins line sits beside the name, to keep the card low.</summary>
        void PlaceDeal()
        {
            dealLine.RemoveFromHierarchy();
            if (portrait) dealTop.Add(dealLine);
            else dealBody.Insert(dealBody.IndexOf(leftNum.parent.parent), dealLine);
            if (portrait && lot < 0) PickLot(selling ? SellAllLot : 1); // no room for Custom there
        }

        // ---------------- Amounts ----------------

        long LotAmount(int i)
        {
            if (!selling) return BuyCard.Lots[i];
            long have = game.State.Bank.Count(pick);
            return i == 0 ? 10 : i == 1 ? 100 : i == 2 ? have / 2 : i == 3 ? have - 1 : have;
        }

        long Amount()
        {
            if (lot >= 0) return LotAmount(lot);
            long v = 0;
            foreach (char ch in dealField.value ?? "") if (ch >= '0' && ch <= '9') v = v * 10 + (ch - '0');
            return v;
        }

        /// <summary>Whether the amount can be bought (in stock, and you have the coins) or sold (you have it) now.</summary>
        bool Can(long n)
        {
            if (n <= 0) return false;
            return selling ? n <= game.State.Bank.Count(pick) : n <= game.TradeMaxBuy(pick);
        }

        void PickLot(int i)
        {
            lot = i;
            if (i >= 0) { if (selling) sellLot = i; else buyLot = i; }
            dealStamp = -1;
        }

        // ---------------- Showing it ----------------

        /// <summary>The pick changed: its name, pictures and amounts, then its numbers.</summary>
        void ShowDeal()
        {
            Ui.Show(deal, pick != null);
            ShowStand(pick != null ? Art.Item(pick) : null);
            dealStamp = -1;
            if (pick == null) return;
            lot = selling ? sellLot : buyLot;
            if (selling) { if (!Can(LotAmount(lot))) lot = SellAllLot; }
            else while (lot > 0 && !Can(LotAmount(lot))) lot--;
            var tex = Art.Item(pick);
            Ui.SetText(dealKicker, selling ? "SELLING" : "BUYING");
            dealNameSlot.Clear();
            dealNameSlot.Add(WikiLinks.Item(game.Content, pick, "shop-card-name"));
            for (int i = 0; i < lots.Count; i++)
            {
                foreach (var icon in lots[i].Icons) Art.Set(icon, tex);
                Ui.SetText(lots[i].Label, selling ? SellLots[i] : "×" + BuyCard.Lots[i]);
            }
            dealField.value = "";
            Ui.SetText(leftLabel, selling ? "SHOP PAYS" : "YOU HAVE");
            Ui.SetText(rightLabel, selling ? "THEY PAY" : "AFTER");
        }

        /// <summary>Per frame; writes only when an amount, your coins, the stock or the price changed.</summary>
        void RefreshDeal()
        {
            if (pick == null) return;
            long n = Amount(), have = game.State.Bank.Count(pick), left = selling ? 0 : game.TradeStockLeft(pick), purse = game.State.Coins;
            bool locked = selling && game.State.LockedItems.Contains(pick);
            if (!new Stamp().Add(pick).Add(selling).Add(lot).Add(n).Add(have).Add(left).Add(purse).Add(locked).Add(game.TradeSellPrice(pick, 1000000))
                .Changed(ref dealStamp)) return;
            for (int i = 0; i < lots.Count; i++)
            {
                lots[i].Root.EnableInClassList("next", i == lot);
                lots[i].Root.EnableInClassList("locked", locked || !Can(LotAmount(i)));
            }
            Ui.Show(dealCustom, lot >= 0);
            Ui.Show(dealField, lot < 0);
            Ui.Show(dealBuyWrap, !selling);
            Ui.Show(dealSell, selling && !locked);
            Ui.Show(dealLocked, locked);
            if (selling) ShowSale(n, have);
            else ShowPurchase(n, have, left, purse);
        }

        void ShowPurchase(long n, long have, long left, long purse)
        {
            var g = game.StallGood(pick);
            long cost = g.Price * n;
            bool afford = purse >= cost;
            Ui.SetText(dealText, Format.Whole(g.Price) + "g each, " + (left > 0 ? Format.Whole(left) + " left until the next stock" : "sold out until the next stock"));
            Ui.SetText(dealLineNum, Format.Whole(purse) + " / " + Format.Whole(cost));
            dealLineNum.EnableInClassList("good-text", afford);
            dealLineNum.EnableInClassList("danger-text", !afford);
            Ui.SetText(dealLineText, "coins");
            Ui.SetText(leftNum, Format.Whole(have));
            Ui.SetText(rightNum, Format.Whole(have + Math.Max(0, n)));
            bool can = Can(n);
            Ui.SetText(dealBuy, left <= 0 ? "SOLD OUT" : n > left ? "ONLY " + Format.Whole(left) + " LEFT" : n <= 0 ? "BUY" : "BUY - " + Format.Compact(cost) + "g");
            dealBuy.SetEnabled(can);
            dealBuy.EnableInClassList("btn-primary", can);
            dealBuy.EnableInClassList("btn-secondary", !can);
            dealBuyWrap.EnableInClassList("off", !can);
            HoverCard.Hint(dealBuyWrap, can ? null : left <= 0 ? "Sold out until the next restock" : n <= 0 ? "Type how many to buy"
                : n > left ? "Only " + Format.Whole(left) + " left in stock" : "Need " + Format.Compact(cost - purse) + " more coins");
        }

        void ShowSale(long n, long have)
        {
            double bonus = TradingPost.SellBonus(game.Content, game.State, stallId);
            long shop = game.SellPrice(pick, n), pays = game.TradeSellPrice(pick, n);
            Ui.SetText(dealText, bonus > 0 ? "They pay " + Format.Percent(bonus) + " more than the shop" : "They pay the shop's price");
            Ui.SetText(dealLineNum, Each(game.TradeSellPrice(pick, 1000000)) + "g");
            dealLineNum.EnableInClassList("good-text", bonus > 0);
            dealLineNum.EnableInClassList("danger-text", false);
            Ui.SetText(dealLineText, bonus > 0 ? "each, the shop pays " + Each(game.SellPrice(pick, 1000000)) + "g" : "each");
            Ui.SetText(leftNum, Format.Whole(shop) + "g");
            Ui.SetText(rightNum, Format.Whole(pays) + "g");
            bool can = Can(n);
            string sum = Format.Whole(n) + "  ·  " + Format.Whole(pays) + "g";
            if (sum.Length > 20) sum = Format.Compact(n) + "  ·  " + Format.Compact(pays) + "g"; // too wide for a 4:3 screen's card
            Ui.SetText(dealSell, n > have ? "YOU HAVE " + Format.Whole(have) : n <= 0 ? "SELL" : "SELL " + sum);
            dealSell.SetEnabled(can);
        }

        /// <summary>A unit price from what a million sell for: "1", "1.25", "12.5".</summary>
        static string Each(long million) { return (million / 1e6).ToString("0.##", System.Globalization.CultureInfo.InvariantCulture); }

        // ---------------- Doing it ----------------

        void BuyPicked()
        {
            // The second half of a double-click mustn't buy what was picked in its place.
            if (pick == null || selling || Ui.TooSoon(pickMoved)) return;
            long n = Amount();
            var why = game.TradeBuy(pick, n);
            if (why != null) { toasts.Show(why, "toast-danger"); return; }
            toasts.Show("Bought " + Format.Whole(n) + " " + game.Content.ItemName(pick), "toast-info", null, Art.Item(pick));
        }

        void SellPicked()
        {
            if (pick == null || !selling || Ui.TooSoon(pickMoved)) return;
            long n = Math.Min(Amount(), game.State.Bank.Count(pick));
            long got = game.TradeSell(pick, n);
            if (got <= 0) { toasts.Show("Nothing sold", "toast-danger"); return; }
            toasts.Show("Sold " + Format.Whole(n) + " " + game.Content.ItemName(pick) + " for " + Format.Whole(got) + " coins", "toast-info", null, Art.Item(ItemIds.Coins));
        }
    }
}
