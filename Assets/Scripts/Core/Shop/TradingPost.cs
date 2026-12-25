using System;
using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>What the Trading Post saves: the restock its stock was last bought from, and how much of each item went.</summary>
    public sealed class TradeState
    {
        /// <summary>The restock (<see cref="TradingPost.WindowOf"/>) the counts below belong to; -1 = nothing bought yet.</summary>
        public int Window = -1;
        /// <summary>Units bought in that restock, by item.</summary>
        public readonly Dictionary<string, long> Bought = new Dictionary<string, long>();
    }

    /// <summary>One item at a stall: where it comes from, its stock per restock and its price (when it's on offer:
    /// <see cref="TradingPost.Offer"/>).</summary>
    public sealed class StallGood
    {
        public string ItemId;
        /// <summary>The level of the lowest node in the stall's skill that makes it.</summary>
        public int Level;
        /// <summary>Units for sale in a restock that offers it.</summary>
        public long Stock;
        /// <summary>Coins per unit you pay.</summary>
        public long Price;
    }

    /// <summary>A stall: one skill's goods.</summary>
    public sealed class StallDef
    {
        public string SkillId;
        /// <summary>The skill's goods, lowest level first.</summary>
        public readonly List<StallGood> Goods = new List<StallGood>();
    }

    /// <summary>
    /// The Trading Post: one stall per gathering or processing skill, opened by exploring its point of interest on the
    /// Cartography map (<see cref="PoiId"/>). A stall sells its skill's goods, a rotating pick of them that changes every
    /// <see cref="GameRules.TradeRotateHours"/> hours (<see cref="Offer"/>), each with a stock per restock, at
    /// <see cref="GameRules.TradeBuyMarkup"/> times their value, the same for everyone; and buys the skill's goods for
    /// more than the shop once you rank up in it (<see cref="SellBonus"/>). The best sell price stays below the buy
    /// price, so nothing can be bought and sold back at a profit. Rules in <c>Game.TradingPost.cs</c>.
    /// </summary>
    public static class TradingPost
    {
        /// <summary>The point of interest that opens it (ContentDb.CartographySkill).</summary>
        public const string PoiId = "poi_trading_post";

        public static bool Open(GameState s) { return s.PoisExplored.Contains(PoiId); }

        /// <summary>
        /// The stalls, in skill order. An item belongs to the skill of the lowest-level node whose main output it is
        /// (cargo, coins and quest nodes aside), if it's a material, bar or food with a value. Skills with no such
        /// item get no stall.
        /// </summary>
        public static List<StallDef> Build(GameContent c)
        {
            var home = new Dictionary<string, NodeDef>();
            foreach (var sk in c.SkillList)
            {
                if (sk.Kind != SkillKind.Gathering && sk.Kind != SkillKind.Processing) continue;
                foreach (var n in sk.Nodes)
                {
                    if (n.Outputs.Count == 0) continue;
                    var d = n.Outputs[0];
                    if (d.Cargo || d.OneOf != null || !Traded(c.Item(d.ItemId))) continue;
                    NodeDef was;
                    if (!home.TryGetValue(d.ItemId, out was) || n.LevelRequired < was.LevelRequired) home[d.ItemId] = n;
                }
            }
            var stalls = new List<StallDef>();
            foreach (var sk in c.SkillList)
            {
                StallDef stall = null;
                foreach (var kv in home)
                {
                    if (kv.Value.SkillId != sk.Id) continue;
                    if (stall == null) stall = new StallDef { SkillId = sk.Id };
                    var item = c.Item(kv.Key);
                    stall.Goods.Add(new StallGood { ItemId = kv.Key, Level = kv.Value.LevelRequired, Price = BuyPrice(item), Stock = StockFor(kv.Value) });
                }
                if (stall == null) continue;
                // Lowest level first, then by value, then id: a stable order.
                stall.Goods.Sort((a, b) =>
                {
                    int x = a.Level.CompareTo(b.Level);
                    if (x != 0) return x;
                    x = c.Item(a.ItemId).SellValue.CompareTo(c.Item(b.ItemId).SellValue);
                    return x != 0 ? x : string.CompareOrdinal(a.ItemId, b.ItemId);
                });
                stalls.Add(stall);
            }
            return stalls;
        }

        /// <summary>A material, bar or food with a value: what stalls trade.</summary>
        static bool Traded(ItemDef item)
        {
            return item != null && item.SellValue > 0 && !item.Unique
                && (item.Category == ItemCategory.Resource || item.Category == ItemCategory.Bar || item.Category == ItemCategory.Food);
        }

        /// <summary>Coins per unit a stall asks: its value × the markup, rounded up.</summary>
        public static long BuyPrice(ItemDef item)
        {
            return Math.Max(1, (long)Math.Ceiling(item.SellValue * GameRules.TradeBuyMarkup - 1e-9));
        }

        /// <summary>A restock's stock: what its node makes in <see cref="GameRules.TradeStockMinutes"/> at base speed,
        /// rounded to tens (at least 10).</summary>
        public static long StockFor(NodeDef node)
        {
            var d = node.Outputs[0];
            double perAction = d.Chance * (d.Min + d.Max) / 2.0;
            double n = GameRules.TradeStockMinutes * 60 / Math.Max(0.1, node.ActionSeconds) * perAction;
            return Math.Max(10, (long)Math.Round(n / 10) * 10);
        }

        /// <summary>The restock a time falls in: local 4-hour blocks from midnight (<see cref="GameRules.TradeRotateHours"/>),
        /// counted from the same epoch as <see cref="Dailies.DayOf"/>.</summary>
        public static int WindowOf(DateTime utc)
        {
            var local = DateTime.SpecifyKind(utc, DateTimeKind.Utc) + TimeZoneInfo.Local.GetUtcOffset(utc);
            int perDay = 24 / GameRules.TradeRotateHours;
            return Dailies.DayOf(utc) * perDay + local.Hour / GameRules.TradeRotateHours;
        }

        /// <summary>Time until the next restock.</summary>
        public static TimeSpan UntilRotate(DateTime utc)
        {
            var local = DateTime.SpecifyKind(utc, DateTimeKind.Utc) + TimeZoneInfo.Local.GetUtcOffset(utc);
            var next = local.Date.AddHours((local.Hour / GameRules.TradeRotateHours + 1) * GameRules.TradeRotateHours);
            return next - local;
        }

        /// <summary>How many of a stall's goods each restock offers: <see cref="GameRules.TradeOfferShare"/> of them,
        /// at least <see cref="GameRules.TradeOfferMin"/>, never more than it has.</summary>
        public static int OfferSize(StallDef stall)
        {
            int n = stall.Goods.Count;
            int k = Math.Max(GameRules.TradeOfferMin, (int)Math.Ceiling(n * GameRules.TradeOfferShare - 1e-9));
            return Math.Min(n, k);
        }

        /// <summary>The goods a stall offers in a restock: <see cref="OfferSize"/> of them, picked at random but the same
        /// for everyone and every time for that stall and restock; in the stall's order.</summary>
        public static List<StallGood> Offer(StallDef stall, int window)
        {
            int n = stall.Goods.Count, k = OfferSize(stall);
            var idx = new int[n];
            for (int i = 0; i < n; i++) idx[i] = i;
            // A stable seed (string.GetHashCode differs between runtimes): FNV-1a of the skill, mixed with the restock.
            uint h = 2166136261;
            foreach (char ch in stall.SkillId) { h ^= ch; h *= 16777619; }
            ulong x = ((ulong)h << 32) ^ (uint)window ^ 0x9E3779B97F4A7C15UL;
            for (int i = 0; i < k; i++)
            {
                // splitmix64 step, then a partial Fisher-Yates: the first k slots end up a random pick.
                x += 0x9E3779B97F4A7C15UL;
                ulong z = x;
                z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9UL;
                z = (z ^ (z >> 27)) * 0x94D049BB133111EBUL;
                z ^= z >> 31;
                int j = i + (int)(z % (ulong)(n - i));
                int t = idx[i]; idx[i] = idx[j]; idx[j] = t;
            }
            Array.Sort(idx, 0, k);
            var list = new List<StallGood>(k);
            for (int i = 0; i < k; i++) list.Add(stall.Goods[idx[i]]);
            return list;
        }

        /// <summary>The share a stall adds to the shop's price for its skill's goods: by your rank in it (by level in a
        /// skill without ranks): 0, then <see cref="GameRules.TradeSellPractitioner"/>, then <see cref="GameRules.TradeSellMaster"/>.</summary>
        public static double SellBonus(GameContent c, GameState s, string skillId)
        {
            return SellBonusAt(RankOf(c, s, skillId));
        }

        public static double SellBonusAt(int rank)
        {
            return rank >= Ranks.Master ? GameRules.TradeSellMaster : rank >= Ranks.Practitioner ? GameRules.TradeSellPractitioner : 0;
        }

        /// <summary>Your rank in a skill for the stall: the one you hold (Apprentice 0, Practitioner 1, Master 2), or what the
        /// level would be in a skill without ranks.</summary>
        public static int RankOf(GameContent c, GameState s, string skillId)
        {
            var sk = c.Skill(skillId);
            if (sk != null && sk.HasRanks) return Ranks.Of(s, skillId);
            int lvl = s.Level(skillId);
            return lvl >= Ranks.MasterLevel ? Ranks.Master : lvl >= Ranks.PractitionerLevel ? Ranks.Practitioner : Ranks.Apprentice;
        }
    }
}
