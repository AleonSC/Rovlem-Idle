using System;
using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>What the Trading Post saves: the day its stock was last bought from, and how much of each item went.</summary>
    public sealed class TradeState
    {
        /// <summary>The day (<see cref="Dailies.DayOf"/>) the counts below belong to; -1 = nothing bought yet.</summary>
        public int Day = -1;
        /// <summary>Units bought today, by item.</summary>
        public readonly Dictionary<string, long> Bought = new Dictionary<string, long>();
    }

    /// <summary>One item at a stall: where it comes from, and (if <see cref="Buyable"/>) its daily stock and price.</summary>
    public sealed class StallGood
    {
        public string ItemId;
        /// <summary>The level of the lowest node in the stall's skill that makes it.</summary>
        public int Level;
        /// <summary>Sold to you (tier 1-2: made below <see cref="GameRules.TradeBuyBelowLevel"/>).</summary>
        public bool Buyable;
        /// <summary>Units for sale each day (0 when not buyable).</summary>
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
    /// Cartography map (<see cref="PoiId"/>). A stall sells its skill's tier 1-2 materials with a daily stock, at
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
                    var g = new StallGood { ItemId = kv.Key, Level = kv.Value.LevelRequired };
                    g.Buyable = g.Level < GameRules.TradeBuyBelowLevel;
                    if (g.Buyable)
                    {
                        g.Price = BuyPrice(item);
                        g.Stock = StockFor(kv.Value);
                    }
                    stall.Goods.Add(g);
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

        /// <summary>A day's stock: what its node makes in <see cref="GameRules.TradeStockMinutes"/> at base speed,
        /// rounded to tens (at least 10).</summary>
        public static long StockFor(NodeDef node)
        {
            var d = node.Outputs[0];
            double perAction = d.Chance * (d.Min + d.Max) / 2.0;
            double n = GameRules.TradeStockMinutes * 60 / Math.Max(0.1, node.ActionSeconds) * perAction;
            return Math.Max(10, (long)Math.Round(n / 10) * 10);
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

        /// <summary>Your rank in a skill for the stall: claimed (Apprentice 0, Practitioner 1, Master 2), or what the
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
