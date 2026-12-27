using System;
using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>The Trading Post (<see cref="TradingPost"/>): buying from a stall's rotating stock and selling to it.</summary>
    public sealed partial class Game
    {
        List<StallDef> stalls;
        Dictionary<string, StallGood> stallGoods;
        Dictionary<string, string> stallOf;
        // The current restock's offer per stall, and the restock it was picked for.
        Dictionary<string, List<StallGood>> offers;
        HashSet<string> offered;
        int offersWindow = int.MinValue;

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

        /// <summary>The current restock (<see cref="TradingPost.WindowOf"/>): never earlier than one already bought in, so
        /// setting the clock back can't refill it.</summary>
        public int TradeWindow() { return Math.Max(TradingPost.WindowOf(Now()), State.Trade.Window); }

        /// <summary>What a stall offers in the current restock (empty if there's no such stall), in the stall's order.</summary>
        public List<StallGood> TradeOffer(string skillId)
        {
            RefreshOffers();
            List<StallGood> list;
            return offers.TryGetValue(skillId ?? "", out list) ? list : new List<StallGood>();
        }

        /// <summary>The item is for sale in the current restock.</summary>
        public bool TradeOnOffer(string itemId) { RefreshOffers(); return itemId != null && offered.Contains(itemId); }

        void RefreshOffers()
        {
            int w = TradeWindow();
            if (offers != null && w == offersWindow) return;
            offers = new Dictionary<string, List<StallGood>>();
            offered = new HashSet<string>();
            foreach (var st in Stalls)
            {
                var o = TradingPost.Offer(st, w);
                offers[st.SkillId] = o;
                foreach (var g in o) offered.Add(g.ItemId);
            }
            offersWindow = w;
        }

        /// <summary>Units of an item a stall still has for sale in this restock (0 if it isn't on offer).</summary>
        public long TradeStockLeft(string itemId)
        {
            var g = StallGood(itemId);
            if (g == null || !TradeOnOffer(itemId)) return 0;
            long bought;
            if (State.Trade.Window != TradeWindow() || !State.Trade.Bought.TryGetValue(itemId, out bought)) bought = 0;
            return Math.Max(0, g.Stock - bought);
        }

        /// <summary>Time until the stalls restock with a new pick (the next 4-hour mark).</summary>
        public TimeSpan TradeRestockIn() { return TradingPost.UntilRotate(Now()); }

        /// <summary>The most of an item you could buy now: stock and coins allowing.</summary>
        public long TradeMaxBuy(string itemId)
        {
            var g = StallGood(itemId);
            if (g == null || !TradeOnOffer(itemId) || !TradingPost.Open(State)) return 0;
            return Math.Min(TradeStockLeft(itemId), State.Coins / g.Price);
        }

        /// <summary>Buy count of an item from its stall. Bought, not gained: it doesn't count as found or gathered.
        /// Returns why not, or null.</summary>
        public string TradeBuy(string itemId, long count)
        {
            var g = StallGood(itemId);
            if (!TradingPost.Open(State)) return "The Trading Post isn't on your map yet";
            if (g == null) return "No stall sells that";
            if (!TradeOnOffer(itemId)) return "Not in stock: the stall has other goods until it restocks";
            if (count <= 0) return "Pick an amount";
            long left = TradeStockLeft(itemId);
            if (left <= 0) return "Sold out until the stall restocks";
            if (count > left) return "Only " + left + " left until the stall restocks";
            long cost = g.Price * count;
            if (State.Coins < cost) return "Not enough coins";
            if (State.Bank.Take(ItemIds.Coins, cost) != cost) return "Not enough coins";
            int w = TradeWindow();
            if (State.Trade.Window != w) { State.Trade.Bought.Clear(); State.Trade.Window = w; }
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
        /// bonus for your level in the stall's skill, rounded down.</summary>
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

        /// <summary>Coins <see cref="TradeSellAll"/> would earn at a stall.</summary>
        public long ValueOfTradeSellAll(string skillId)
        {
            long v = 0;
            var stall = Stall(skillId);
            if (stall == null || !TradingPost.Open(State)) return 0;
            foreach (var g in stall.Goods) if (SellsWithAll(g.ItemId)) v += TradeSellPrice(g.ItemId, State.Bank.Count(g.ItemId));
            return v;
        }

        /// <summary>Sell a stall all you have of its goods, except what every "Sell all" keeps (<see cref="SellsWithAll(string)"/>: locked
        /// items, your combat food and tea). Returns coins gained.</summary>
        public long TradeSellAll(string skillId)
        {
            long coins = 0;
            var stall = Stall(skillId);
            if (stall == null) return 0;
            foreach (var g in stall.Goods) if (SellsWithAll(g.ItemId)) coins += TradeSell(g.ItemId, State.Bank.Count(g.ItemId));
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
