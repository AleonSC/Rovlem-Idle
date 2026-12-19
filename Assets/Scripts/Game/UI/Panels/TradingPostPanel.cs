using System;
using System.Collections.Generic;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The Trading Post (TradingPost.cs), opened by exploring its site on the Cartography map. Left, the stalls (one
    /// per skill, with your level and what the stall pays you); right, the picked stall: what it pays (by your rank,
    /// with a bar to the next), its tier 1-2 goods for sale today (stock, amount, Buy), the next tier shown as not
    /// sold, then your goods it buys (shop price struck through, the stall's price, Sell 100 / Sell all).
    /// mockups/trading-post.
    /// </summary>
    public sealed class TradingPostPanel : Panel
    {
        readonly Game game;
        readonly Toasts toasts;
        readonly Label coins, restock;
        readonly VisualElement closed, body, stallRows, stallCard;
        readonly Dictionary<string, long> amounts = new Dictionary<string, long>();
        /// <summary>Per-frame updates for the stall card's numbers (change-only setters).</summary>
        readonly List<Action> live = new List<Action>();
        readonly List<Action> listLive = new List<Action>();
        string pick;
        long stamp = -1;
        Throttle clock;

        public TradingPostPanel(Game game, Toasts toasts) : base("panel", "trade-panel")
        {
            this.game = game;
            this.toasts = toasts;
            VisualElement left, right, col;
            Root.Add(Banner.Head(Art.Sprite(Art.Skill("trading"), 0, "Trading Post"), "Trading Post", out left, out right, out col));
            var counter = Banner.Card("trade-coins");
            counter.Add(Art.Sprite(Art.Item(ItemIds.Coins), 0, "Coins", "trade-coins-icon"));
            coins = Ui.Text("", "trade-coins-num");
            counter.Add(coins);
            left.Add(counter);
            var clockBox = Banner.DimCard("trade-restock");
            clockBox.Add(Art.Sprite(Art.Load("Ui", "icon_time"), 0, "Restock", "trade-restock-icon"));
            var clockCol = Ui.Div("trade-restock-col");
            clockCol.Add(Ui.Text("NEW STOCK IN", "trade-restock-label"));
            restock = Ui.Text("", "trade-restock-time");
            clockCol.Add(restock);
            clockBox.Add(clockCol);
            HoverCard.Hint(clockBox, "Every stall restocks at midnight, while you're away too.");
            right.Add(clockBox);
            col.Add(Ui.Text("Buy what you don't gather. Sell what you do, for more as you rank up.", "dim"));

            closed = Ui.Text("Find the trading post first: survey the grassland west of camp on the Cartography map.", "hint");
            Root.Add(closed);

            body = Ui.Div("trade-body");
            var list = Banner.DimCard("trade-stalls");
            list.Add(Banner.Section("Stalls", null));
            var listScroll = new Carousel("trade-stall-scroll");
            stallRows = Ui.Div("trade-stall-rows");
            listScroll.Add(stallRows);
            list.Add(listScroll);
            list.Add(Ui.Text("A stall pays you more for its skill's goods as you rank up: +"
                + Format.Percent(GameRules.TradeSellPractitioner) + " at Practitioner (" + Ranks.PractitionerLevel + "), +"
                + Format.Percent(GameRules.TradeSellMaster) + " at Master (" + Ranks.MasterLevel + ").", "dim", "small", "trade-stalls-note"));
            body.Add(list);
            var scroll = new Carousel("panel-scroll", "trade-scroll");
            stallCard = Banner.Card("trade-stall");
            scroll.Add(stallCard);
            body.Add(scroll);
            Root.Add(body);
        }

        public override void OnShow() { stamp = -1; clock.Reset(); }

        public override void Refresh()
        {
            var st = game.State;
            bool open = TradingPost.Open(st);
            Ui.Show(closed, !open);
            Ui.Show(body, open);
            if (!open) return;
            if (pick == null || game.Stall(pick) == null) pick = game.Stalls.Count > 0 ? game.Stalls[0].SkillId : null;
            // Structure: the pick, every skill's rank (stall tags), which of the pick's goods you hold or have locked.
            var s = new Stamp().Add(pick).Add(st.Trade.Day);
            foreach (var sl in game.Stalls) s = s.Add(TradingPost.RankOf(game.Content, st, sl.SkillId));
            var stall = game.Stall(pick);
            if (stall != null)
                foreach (var g in stall.Goods) s = s.Add(st.Bank.Count(g.ItemId) > 0).Add(st.LockedItems.Contains(g.ItemId));
            if (s.Changed(ref stamp)) { BuildList(); BuildStall(); }
            Ui.SetText(coins, Format.Whole(st.Coins));
            if (clock.Due(1f)) Ui.SetText(restock, Format.Duration(Math.Ceiling(game.TradeRestockIn().TotalSeconds)));
            foreach (var a in listLive) a();
            foreach (var a in live) a();
        }

        // ---------------- The stall list ----------------

        void BuildList()
        {
            stallRows.Clear();
            listLive.Clear();
            foreach (var sl in game.Stalls)
            {
                var sk = game.Content.Skill(sl.SkillId);
                var id = sl.SkillId;
                var row = Ui.Div("trade-stall-row");
                row.EnableInClassList("selected", id == pick);
                var well = Banner.Well(Art.Sprite(Art.Skill(id), 0, sk.Name), "trade-stall-well");
                var c = Theme.Skill(id);
                well.style.borderTopColor = c; well.style.borderBottomColor = c; well.style.borderLeftColor = c; well.style.borderRightColor = c;
                row.Add(well);
                var text = Ui.Div("trade-stall-text");
                text.Add(Ui.Text(sk.Name, "trade-stall-name"));
                var lv = Ui.Text("", "dim", "small");
                text.Add(lv);
                row.Add(text);
                double b = TradingPost.SellBonus(game.Content, game.State, id);
                row.Add(b > 0 ? (VisualElement)Banner.Tag("+" + Format.Percent(b), "small", "trade-stall-tag") : Ui.Text("shop price", "dim", "small"));
                listLive.Add(() => Ui.SetText(lv, "Lv " + game.State.Level(id)));
                Ui.OnClick(row, e => { pick = id; stamp = -1; });
                stallRows.Add(row);
            }
        }

        // ---------------- The picked stall ----------------

        void BuildStall()
        {
            stallCard.Clear();
            live.Clear();
            var stall = game.Stall(pick);
            if (stall == null) return;
            var c = game.Content;
            var st = game.State;
            var sk = c.Skill(pick);
            int rank = TradingPost.RankOf(c, st, pick);
            double bonus = TradingPost.SellBonusAt(rank);

            // Head: the skill in a frame, "Woodcutting stall", its rank and level; at the right what it pays you.
            var head = Ui.Div("trade-stall-head");
            head.Add(Banner.Frame(Art.Sprite(Art.Skill(pick), 0, sk.Name), "trade-stall-frame"));
            var title = Ui.Div("trade-stall-title");
            title.Add(Ui.Text(sk.Name + " stall", "h2"));
            var tags = Ui.Div("row", "trade-stall-tags");
            tags.Add(Banner.Tag(RankName(sk, rank).ToUpperInvariant(), "small", "trade-stall-tag-item"));
            var lvTag = Banner.Tag("", "small", "dim", "trade-stall-tag-item");
            tags.Add(lvTag);
            title.Add(tags);
            head.Add(title);
            head.Add(PaysBox(sk, rank, bonus));
            stallCard.Add(head);
            live.Add(() => Ui.SetText(lvTag, "LV " + st.Level(pick)));

            // Buy: today's stock of tier 1-2, then the next tier, never sold.
            stallCard.Add(Banner.Section("Buy · today's stock", "same price for everyone · bought goods give no XP"));
            var buys = Ui.Div("trade-buys");
            StallGood next = null;
            foreach (var g in stall.Goods)
            {
                if (g.Buyable) buys.Add(BuyTile(g));
                else if (next == null) next = g;
            }
            if (next != null) buys.Add(NotSoldTile(next, sk));
            stallCard.Add(buys);

            // Sell: your goods of this skill, at the stall's price.
            stallCard.Add(Banner.Section("Sell to the stall", bonus > 0 ? "pays +" + Format.Percent(bonus) + " over the shop"
                : "pays the shop's price until Practitioner (" + Ranks.PractitionerLevel + ")"));
            var sells = Ui.Div("trade-sells");
            int held = 0;
            foreach (var g in stall.Goods)
            {
                if (st.Bank.Count(g.ItemId) <= 0) continue;
                sells.Add(SellRow(g, bonus));
                held++;
            }
            if (held == 0) sells.Add(Ui.Text("You have none of this stall's goods yet.", "dim", "small", "trade-sells-empty"));
            stallCard.Add(sells);
        }

        static string RankName(SkillDef sk, int rank)
        {
            return sk.HasRanks ? sk.Ranks[Math.Min(rank, sk.Ranks.Count - 1)].Name : Ranks.Names[rank];
        }

        /// <summary>"PAYS YOU +25%", and under it the next rank's bonus with a bar of your level toward it.</summary>
        VisualElement PaysBox(SkillDef sk, int rank, double bonus)
        {
            var box = Ui.Div("trade-pays");
            box.EnableInClassList("earning", bonus > 0);
            var top = Ui.Div("row", "trade-pays-top");
            top.Add(Ui.Text("PAYS YOU", "trade-pays-label"));
            top.Add(Ui.Text(bonus > 0 ? "+" + Format.Percent(bonus) : "Shop price", bonus > 0 ? "trade-pays-value" : "trade-pays-none"));
            box.Add(top);
            if (rank >= Ranks.Master) return box;
            int nextRank = rank + 1;
            int from = rank >= Ranks.Practitioner ? Ranks.PractitionerLevel : 0;
            int to = nextRank == Ranks.Master ? Ranks.MasterLevel : Ranks.PractitionerLevel;
            var line = Ui.Div("row", "trade-pays-next");
            line.Add(Ui.Text(RankName(sk, nextRank) + " (" + to + "): +" + Format.Percent(TradingPost.SellBonusAt(nextRank)), "dim", "small"));
            var have = Ui.Text("", "small", "trade-pays-have");
            line.Add(have);
            box.Add(line);
            var bar = new Bar("bar-thin", "trade-pays-bar");
            bar.SetColor(Theme.Skill(sk.Id));
            box.Add(bar);
            var id = sk.Id;
            live.Add(() =>
            {
                int lvl = game.State.Level(id);
                Ui.SetText(have, Math.Min(lvl, to) + " / " + to);
                bar.Set(Math.Max(0, Math.Min(1, (lvl - from) / (double)(to - from))));
            });
            if (sk.HasRanks) HoverCard.Hint(box, "Claim the rank in " + sk.Name + "'s Ranks to raise what this stall pays.");
            return box;
        }

        VisualElement BuyTile(StallGood g)
        {
            var item = game.Content.Item(g.ItemId);
            var id = g.ItemId;
            var tile = Ui.Div("trade-buy");
            tile.Add(Banner.Well(ItemIcon.Make(item, id, "icon-large"), "trade-buy-well"));
            tile.Add(Ui.Text(item.Name, "trade-buy-name"));
            var price = Ui.Div("row", "trade-buy-price");
            price.Add(Art.Sprite(Art.Item(ItemIds.Coins), 0, "Coins", "trade-coin-small"));
            price.Add(Ui.Text(Format.Whole(g.Price) + "g", "gold-text"));
            price.Add(Ui.Text(" each", "dim", "small"));
            tile.Add(price);
            var stockRow = Ui.Div("row", "trade-buy-stock");
            stockRow.Add(Ui.Text("STOCK TODAY", "trade-buy-label"));
            var stock = Ui.Text("", "small", "trade-buy-left");
            stockRow.Add(stock);
            tile.Add(stockRow);
            var bar = new Bar("bar-thin", "trade-stock-bar");
            tile.Add(bar);

            var amountRow = Ui.Div("row", "trade-amount-row");
            var amount = Ui.Text("", "trade-amount");
            amountRow.Add(Ui.IconBtn("icon_minus", () => SetAmount(id, Amount(id) - Step(Amount(id) - 1)), "Fewer", "btn-ghost", "trade-step"));
            amountRow.Add(amount);
            amountRow.Add(Ui.IconBtn("icon_plus", () => SetAmount(id, Amount(id) + Step(Amount(id))), "More", "btn-ghost", "trade-step"));
            amountRow.Add(Ui.Btn("Max", () => SetAmount(id, game.TradeMaxBuy(id)), "btn-ghost", "btn-small", "trade-max"));
            tile.Add(amountRow);
            var buy = Ui.Btn("", () => Buy(id), "btn-primary", "btn-small", "trade-buy-go");
            tile.Add(buy);
            live.Add(() =>
            {
                long left = game.TradeStockLeft(id);
                long n = Amount(id);
                Ui.SetText(stock, Format.Whole(left) + " / " + Format.Whole(g.Stock));
                bar.Set(g.Stock > 0 ? (double)left / g.Stock : 0);
                Ui.SetText(amount, Format.Whole(n));
                bool can = left > 0 && n <= left && game.State.Coins >= n * g.Price;
                Ui.SetText(buy, left <= 0 ? "SOLD OUT" : "BUY " + Format.Whole(n) + " · " + Format.Whole(n * g.Price) + "g");
                buy.EnableInClassList("btn-primary", can);
                buy.EnableInClassList("btn-secondary", !can);
                buy.SetEnabled(can);
                tile.EnableInClassList("sold-out", left <= 0);
            });
            return tile;
        }

        VisualElement NotSoldTile(StallGood g, SkillDef sk)
        {
            var tile = Ui.Div("trade-buy", "trade-buy-none");
            var item = game.Content.Item(g.ItemId);
            tile.Add(Banner.Well(ItemIcon.Make(item, g.ItemId, "icon-large"), "trade-buy-well"));
            tile.Add(Ui.Text(item != null ? item.Name : g.ItemId, "trade-buy-name"));
            tile.Add(Banner.Tag("NOT SOLD", "small", "trade-not-sold"));
            tile.Add(Ui.Text("Tier 3 and up is never sold. " + Verb(sk) + " it yourself.", "dim", "small", "trade-not-sold-note"));
            return tile;
        }

        /// <summary>"Chop", "Mine"...: the skill's verb, capitalised, or "Make".</summary>
        static string Verb(SkillDef sk)
        {
            string v = string.IsNullOrEmpty(sk.Verb) ? "make" : sk.Verb;
            return char.ToUpperInvariant(v[0]) + v.Substring(1);
        }

        VisualElement SellRow(StallGood g, double bonus)
        {
            var item = game.Content.Item(g.ItemId);
            var id = g.ItemId;
            var row = Ui.Div("trade-sell-row");
            row.Add(Banner.Well(ItemIcon.Make(item, id, "icon-small"), "trade-sell-well"));
            row.Add(Ui.Text(item.Name, "trade-sell-name"));
            var count = Ui.Text("", "trade-sell-count");
            row.Add(count);
            string each = Each(item.SellValue);
            var eachText = Ui.Text(bonus > 0 ? "<s>" + each + "g</s>  <b>" + Each(item.SellValue * (1 + bonus)) + "g</b> each"
                : each + "g each (shop price)", "small", "trade-sell-each");
            eachText.EnableInClassList("raised", bonus > 0);
            row.Add(eachText);
            var total = Ui.Text("", "gold-text", "trade-sell-total");
            row.Add(total);
            var extra = Ui.Text("", "good-text", "small", "trade-sell-extra");
            row.Add(extra);
            var side = Ui.Div("row", "trade-sell-side");
            if (game.State.LockedItems.Contains(id))
            {
                side.Add(Ui.Text("Locked: kept", "dim", "small"));
                row.Add(side);
                live.Add(() => Ui.SetText(count, "×" + Format.Whole(game.State.Bank.Count(id))));
                return row;
            }
            var some = Ui.Btn("Sell 100", () => Sell(id, 100), "btn-danger", "btn-small", "trade-sell-btn");
            var all = Ui.Btn("", () => Sell(id, game.State.Bank.Count(id)), "btn-danger", "btn-small", "trade-sell-btn", "trade-sell-all");
            side.Add(some);
            side.Add(all);
            row.Add(side);
            live.Add(() =>
            {
                long have = game.State.Bank.Count(id);
                long worth = game.TradeSellPrice(id, have);
                Ui.SetText(count, "×" + Format.Whole(have));
                Ui.SetText(total, Format.Whole(worth) + "g");
                long more = worth - game.SellPrice(id, have);
                Ui.SetText(extra, more > 0 ? "+" + Format.Whole(more) + "g extra" : "");
                Ui.SetText(all, "Sell all · " + Format.Compact(worth) + "g");
                Ui.Show(some, have > 100);
            });
            return row;
        }

        /// <summary>A unit price: "1", "1.25", "12.5".</summary>
        static string Each(double v) { return v.ToString("0.##", System.Globalization.CultureInfo.InvariantCulture); }

        // ---------------- Amounts and actions ----------------

        long Amount(string id)
        {
            long n;
            if (!amounts.TryGetValue(id, out n)) n = Math.Min(100, Math.Max(1, game.TradeStockLeft(id)));
            long left = Math.Max(1, game.TradeStockLeft(id));
            return Math.Max(1, Math.Min(n, left));
        }

        void SetAmount(string id, long n) { amounts[id] = Math.Max(1, n); }

        /// <summary>The −/+ step: 1 under 10, 10 under 100, then 100.</summary>
        static long Step(long n) { return n < 10 ? 1 : n < 100 ? 10 : 100; }

        void Buy(string id)
        {
            long n = Amount(id);
            var why = game.TradeBuy(id, n);
            if (why != null) { toasts.Show(why, "toast-danger"); return; }
            toasts.Show("Bought " + Format.Whole(n) + " " + game.Content.ItemName(id), "toast-info", null, Art.Item(id));
        }

        void Sell(string id, long n)
        {
            n = Math.Min(n, game.State.Bank.Count(id));
            long got = game.TradeSell(id, n);
            if (got <= 0) { toasts.Show("Nothing sold", "toast-danger"); return; }
            toasts.Show("Sold " + Format.Whole(n) + " " + game.Content.ItemName(id) + " for " + Format.Whole(got) + " coins", "toast-info", null, Art.Item(ItemIds.Coins));
        }
    }
}
