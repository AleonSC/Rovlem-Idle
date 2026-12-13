using System;
using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>Trading on the Exchange (Exchange.cs): fluctuating prices for the basic resources.</summary>
    public sealed partial class Game
    {
        List<string> exchangeGoods;

        /// <summary>Items the Exchange trades.</summary>
        public List<string> ExchangeGoods { get { return exchangeGoods ?? (exchangeGoods = Exchange.Goods(Content)); } }

        public bool OnExchange(string itemId) { return ExchangeGoods.Contains(itemId); }

        double Pressure(string itemId)
        {
            double p;
            return State.ExchangePressure.TryGetValue(itemId, out p) ? p : 0;
        }

        /// <summary>Units you can buy now: the cap less what you bought and hasn't restocked, or 0 in a shortage.</summary>
        public long ExchangeStock(string itemId)
        {
            if (!OnExchange(itemId) || ExchangeShortageEnds(itemId) != null) return 0;
            double taken;
            State.ExchangeTaken.TryGetValue(itemId, out taken);
            return Math.Max(0, (long)Math.Floor(Exchange.StockCap - taken));
        }

        /// <summary>When the item's current shortage ends, or null if it's in supply.</summary>
        public DateTime? ExchangeShortageEnds(string itemId) { return Exchange.ShortageEnds(itemId, MarketNow()); }

        /// <summary>The time the market reads: the clock, but never earlier than any time it has already shown
        /// (<see cref="GameState.MarketUtc"/>), so turning the clock back can't bring back an old price.</summary>
        public DateTime MarketNow()
        {
            var now = Now();
            return now > State.MarketUtc ? now : State.MarketUtc;
        }

        /// <summary>Coins per unit for selling now (0 if not traded here).</summary>
        public double ExchangeSellPrice(string itemId)
        {
            return OnExchange(itemId) ? Exchange.SellPrice(Content.Item(itemId), MarketNow(), Pressure(itemId)) : 0;
        }

        /// <summary>Coins per unit for buying now (0 if not traded here).</summary>
        public double ExchangeBuyPrice(string itemId)
        {
            return OnExchange(itemId) ? Exchange.BuyPrice(Content.Item(itemId), MarketNow(), Pressure(itemId)) : 0;
        }

        /// <summary>The market price (no pressure from your trades) <paramref name="secondsAgo"/> before now, for charts.</summary>
        public double ExchangeMarketPrice(string itemId, double secondsAgo)
        {
            var item = Content.Item(itemId);
            return item == null ? 0 : item.SellValue * Exchange.Multiplier(itemId, MarketNow().AddSeconds(-secondsAgo));
        }

        /// <summary>Coins selling count now would give: each unit at the price the ones before it left.</summary>
        public long ExchangeSellValue(string itemId, long count)
        {
            if (!OnExchange(itemId) || count <= 0) return 0;
            return (long)Math.Floor(Exchange.SellTotal(Content.Item(itemId), MarketNow(), Pressure(itemId), count));
        }

        /// <summary>Sell up to count on the Exchange, the price falling as you sell. Locked items can't be sold. Returns coins gained.</summary>
        public long ExchangeSell(string itemId, long count)
        {
            if (!OnExchange(itemId) || count <= 0 || State.LockedItems.Contains(itemId)) return 0;
            count = Math.Min(count, State.Bank.Count(itemId));
            if (count <= 0) return 0;
            long coins = ExchangeSellValue(itemId, count);
            if (State.Bank.Take(itemId, count) != count) return 0;
            GainItem(ItemIds.Coins, coins);
            State.ExchangePressure[itemId] = Pressure(itemId) + count;
            State.Stats.Add(Stat.ItemSold(itemId), count);
            State.Stats.Add(Stat.CoinsFromSales, coins);
            if (State.FoodItemId == itemId && State.Bank.Count(itemId) <= 0) State.FoodItemId = null;
            if (State.TeaItemId == itemId && State.Bank.Count(itemId) <= 0) State.TeaItemId = null;
            return coins;
        }

        /// <summary>Total cost of buying count now: each unit at the price the ones before it left.</summary>
        public long ExchangeBuyCost(string itemId, long count)
        {
            if (!OnExchange(itemId) || count <= 0) return 0;
            return (long)Math.Ceiling(Exchange.BuyTotal(Content.Item(itemId), MarketNow(), Pressure(itemId), count));
        }

        /// <summary>Buy up to count on the Exchange, as many as the stock and your coins allow. Returns how many were bought.</summary>
        public long ExchangeBuy(string itemId, long count)
        {
            if (!OnExchange(itemId) || count <= 0) return 0;
            count = Math.Min(count, ExchangeStock(itemId));
            if (count <= 0) return 0;
            if (ExchangeBuyCost(itemId, count) > State.Coins)
            {
                // The cost rises with count: find the most you can afford.
                long lo = 0, hi = count;
                while (lo < hi)
                {
                    long mid = lo + (hi - lo + 1) / 2;
                    if (ExchangeBuyCost(itemId, mid) <= State.Coins) lo = mid; else hi = mid - 1;
                }
                count = lo;
            }
            if (count <= 0) return 0;
            long cost = ExchangeBuyCost(itemId, count);
            if (State.Bank.Take(ItemIds.Coins, cost) != cost) return 0;
            State.Bank.Add(itemId, count); // bought, not gained: doesn't count toward items obtained
            RaiseItemGained(itemId, count);
            State.ExchangePressure[itemId] = Pressure(itemId) - count;
            double taken;
            State.ExchangeTaken.TryGetValue(itemId, out taken);
            State.ExchangeTaken[itemId] = taken + count;
            return count;
        }

        /// <summary>Your trades' effect on prices fades and stock refills with time (called from Tick, so also offline).</summary>
        void TickExchange(double dt)
        {
            State.MarketUtc = MarketNow();
            if (State.ExchangeTaken.Count > 0)
            {
                exchangeKeys.Clear();
                exchangeKeys.AddRange(State.ExchangeTaken.Keys);
                foreach (var id in exchangeKeys)
                {
                    double left = State.ExchangeTaken[id] - Exchange.RestockPerSecond * dt;
                    if (left <= 0) State.ExchangeTaken.Remove(id);
                    else State.ExchangeTaken[id] = left;
                }
            }
            if (State.ExchangePressure.Count > 0)
            {
                exchangeKeys.Clear();
                exchangeKeys.AddRange(State.ExchangePressure.Keys);
                foreach (var id in exchangeKeys)
                {
                    double p = Exchange.Decay(State.ExchangePressure[id], dt);
                    if (Math.Abs(p) < 0.5) State.ExchangePressure.Remove(id);
                    else State.ExchangePressure[id] = p;
                }
            }
            exchangeKeys.Clear();
        }

        /// <summary>Scratch list of keys for TickExchange (a dictionary can't change while it's walked).</summary>
        readonly List<string> exchangeKeys = new List<string>();
    }
}
