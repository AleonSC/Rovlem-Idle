using System;
using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>The Trading Post (<see cref="TradingPost"/>): buying a stall's daily stock and selling to it.</summary>
    public sealed partial class Game
    {
        List<StallDef> stalls;
        Dictionary<string, StallGood> stallGoods;
        Dictionary<string, string> stallOf;

        /// <summary>The stalls, in skill order (built once from the content).</summary>
        public List<StallDef> Stalls
        {
            get
            {
                if (stalls != null) return stalls;
                stalls = TradingPost.Build(Content);
                stallGoods = new Dictionary<string, StallGood>();
                stallOf = new Dictionary<string, string>();
                foreach (var st in stalls)
                    foreach (var g in st.Goods) { stallGoods[g.ItemId] = g; stallOf[g.ItemId] = st.SkillId; }
                return stalls;
            }
        }

        public StallDef Stall(string skillId) { foreach (var s in Stalls) if (s.SkillId == skillId) return s; return null; }

        /// <summary>An item's place at its stall, or null if no stall trades it.</summary>
        public StallGood StallGood(string itemId)
        {
            if (stalls == null) { var unused = Stalls; }
            StallGood g;
            return itemId != null && stallGoods.TryGetValue(itemId, out g) ? g : null;
        }

        /// <summary>The skill whose stall trades an item, or null.</summary>
        public string StallSkill(string itemId)
        {
            if (stalls == null) { var unused = Stalls; }
            string s;
            return itemId != null && stallOf.TryGetValue(itemId, out s) ? s : null;
        }

        /// <summary>Today's day number for the stock: never earlier than a day already bought on, so setting the clock
        /// back can't refill it.</summary>
        int TradeDay() { return Math.Max(Dailies.DayOf(Now()), State.Trade.Day); }

        /// <summary>Units of an item a stall still has for sale today (0 if it doesn't sell it).</summary>
        public long TradeStockLeft(string itemId)
        {
            var g = StallGood(itemId);
            if (g == null || !g.Buyable) return 0;
            long bought;
            if (State.Trade.Day != TradeDay() || !State.Trade.Bought.TryGetValue(itemId, out bought)) bought = 0;
            return Math.Max(0, g.Stock - bought);
        }

        /// <summary>Time until the stalls restock (the next local midnight).</summary>
        public TimeSpan TradeRestockIn() { return Dailies.UntilReset(Now()); }

        /// <summary>The most of an item you could buy now: stock and coins allowing.</summary>
        public long TradeMaxBuy(string itemId)
        {
            var g = StallGood(itemId);
            if (g == null || !g.Buyable || !TradingPost.Open(State)) return 0;
            return Math.Min(TradeStockLeft(itemId), State.Coins / g.Price);
        }

        /// <summary>Buy count of an item from its stall. Bought, not gained: it doesn't count as found or gathered.
        /// Returns why not, or null.</summary>
        public string TradeBuy(string itemId, long count)
        {
            var g = StallGood(itemId);
            if (!TradingPost.Open(State)) return "The Trading Post isn't on your map yet";
            if (g == null || !g.Buyable) return "No stall sells that";
            if (count <= 0) return "Pick an amount";
            long left = TradeStockLeft(itemId);
            if (left <= 0) return "Sold out for today";
            if (count > left) return "Only " + left + " left today";
            long cost = g.Price * count;
            if (State.Coins < cost) return "Not enough coins";
            if (State.Bank.Take(ItemIds.Coins, cost) != cost) return "Not enough coins";
            int day = TradeDay();
            if (State.Trade.Day != day) { State.Trade.Bought.Clear(); State.Trade.Day = day; }
            long had;
            State.Trade.Bought.TryGetValue(itemId, out had);
            State.Trade.Bought[itemId] = had + count;
            State.Bank.Add(itemId, count);
            NormalizeBank();
            State.Stats.Add(Stat.TradeBought, count);
            State.Stats.Add(Stat.TradeCoinsSpent, cost);
            RaiseItemGained(itemId, count);
            return null;
        }

        /// <summary>Coins a stall pays for count of an item: the shop's price (<see cref="SellPrice"/>) plus your
        /// rank's bonus in the stall's skill, rounded down.</summary>
        public long TradeSellPrice(string itemId, long count)
        {
            var skill = StallSkill(itemId);
            if (skill == null || count <= 0) return 0;
            long shop = SellPrice(itemId, count);
            double b = TradingPost.SellBonus(Content, State, skill);
            return b <= 0 ? shop : (long)Math.Floor(shop * (1 + b) + 1e-6);
        }

        /// <summary>Sell up to count of an item to its stall. Locked items stay. Returns coins gained.</summary>
        public long TradeSell(string itemId, long count)
        {
            if (!TradingPost.Open(State) || StallSkill(itemId) == null || count <= 0 || State.LockedItems.Contains(itemId)) return 0;
            count = Math.Min(count, State.Bank.Count(itemId));
            if (count <= 0) return 0;
            long coins = TradeSellPrice(itemId, count);
            long shop = SellPrice(itemId, count);
            if (State.Bank.Take(itemId, count) != count) return 0;
            GainItem(ItemIds.Coins, coins);
            State.Stats.Add(Stat.ItemSold(itemId), count);
            State.Stats.Add(Stat.CoinsFromSales, coins);
            if (coins > shop) State.Stats.Add(Stat.TradeBonusCoins, coins - shop);
            if (State.FoodItemId == itemId && State.Bank.Count(itemId) <= 0) State.FoodItemId = null;
            if (State.TeaItemId == itemId && State.Bank.Count(itemId) <= 0) State.TeaItemId = null;
            return coins;
        }

        /// <summary>Dev tool: chart the Trading Post's tile and explore its site (no reward or XP), so it opens.</summary>
        public void DevOpenTradingPost()
        {
            var poi = Content.Poi(TradingPost.PoiId);
            if (poi == null) return;
            State.MapCharted.Add(poi.Tile);
            State.MapSurveys.Remove(poi.Tile);
            State.PoiProgress.Remove(poi.Id);
            State.PoisExplored.Add(poi.Id);
            InvalidateStats();
        }
    }
}
