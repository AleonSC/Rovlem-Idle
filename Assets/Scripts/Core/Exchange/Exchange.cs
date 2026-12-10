using System;
using System.Collections.Generic;

namespace Rovlem
{
    /// <summary>
    /// The Exchange: a simulated market for the basic resources (the outputs of every level 1 gathering node).
    /// A price is the item's SellValue times a market multiplier that drifts with time, times a pressure factor
    /// from the player's own trades (selling pushes it down, buying up; it fades back over time).
    /// The multiplier is a pure function of item id and time, so offline catch-up and reloads see the same prices.
    /// Game reads it at <see cref="GameState.MarketUtc"/>, which never goes back, so turning the clock back can't
    /// return to an old price.
    /// </summary>
    public static class Exchange
    {
        /// <summary>The market multiplier stays in this band.</summary>
        public const double MinMultiplier = 0.6, MaxMultiplier = 1.6;
        /// <summary>Buying costs this much more than selling.</summary>
        public const double Spread = 0.15;
        /// <summary>Units traded for the price to move by a factor of e (before the clamp).</summary>
        public const double PressureUnits = 2000;
        /// <summary>Half the pressure is gone after this long.</summary>
        public const double PressureHalfLifeSeconds = 2 * 3600;
        public const double MinPressureFactor = 0.5, MaxPressureFactor = 1.5;

        /// <summary>Most units of an item on sale at once.</summary>
        public const int StockCap = 500;
        /// <summary>Time for an emptied stock to fill back up to the cap.</summary>
        public const double RestockSeconds = 4 * 3600;
        /// <summary>Shortages come in windows this long; each window an item has <see cref="ShortageChance"/> to be gone.</summary>
        public const double ShortageWindowSeconds = 3 * 3600;
        public const double ShortageChance = 0.12;

        /// <summary>Units restocked per second.</summary>
        public static double RestockPerSecond { get { return StockCap / RestockSeconds; } }

        /// <summary>When the shortage covering <paramref name="utc"/> ends, or null if the item is in supply then.
        /// A pure function of item and time, like prices.</summary>
        public static DateTime? ShortageEnds(string itemId, DateTime utc)
        {
            double w = Math.Floor((utc - Epoch).TotalSeconds / ShortageWindowSeconds);
            double roll = (Knot(Hash(itemId) ^ 0x51ed270bu, (long)w) + 1) / 2;
            if (roll >= ShortageChance) return null;
            return Epoch.AddSeconds((w + 1) * ShortageWindowSeconds);
        }

        static readonly DateTime Epoch = new DateTime(2024, 1, 1, 0, 0, 0, DateTimeKind.Utc);

        /// <summary>Items traded: the main output of each level 1 gathering node (no thieving, no coins), in content order.</summary>
        public static List<string> Goods(GameContent content)
        {
            var list = new List<string>();
            foreach (var s in content.SkillList)
            {
                if (s.Kind != SkillKind.Gathering) continue;
                foreach (var n in s.Nodes)
                {
                    if (n.LevelRequired != 1 || n.Theft != null || n.Inputs.Count > 0 || n.Outputs.Count == 0) continue;
                    var id = n.Outputs[0].ItemId;
                    var item = content.Item(id);
                    if (item != null && item.SellValue > 0 && item.Category != ItemCategory.Currency && !list.Contains(id)) list.Add(id); // not a wage (Sailing)
                }
            }
            return list;
        }

        /// <summary>Market multiplier for an item at a time: two layers of smooth noise (2h and 12h swings).</summary>
        public static double Multiplier(string itemId, DateTime utc)
        {
            double hours = (utc - Epoch).TotalHours;
            uint seed = Hash(itemId);
            double n = 0.65 * Noise(seed, hours / 12.0) + 0.35 * Noise(seed ^ 0x9e3779b9u, hours / 2.0);
            // n is in [-1, 1]: map 0 to 1x, -1 to the minimum and +1 to the maximum.
            double m = n >= 0 ? 1 + n * (MaxMultiplier - 1) : 1 + n * (1 - MinMultiplier);
            return Math.Max(MinMultiplier, Math.Min(MaxMultiplier, m));
        }

        /// <summary>Price factor from the player's recent trades (positive pressure = sold).</summary>
        public static double PressureFactor(double pressure)
        {
            return Math.Max(MinPressureFactor, Math.Min(MaxPressureFactor, Math.Exp(-pressure / PressureUnits)));
        }

        /// <summary>Coins per unit when selling (fractional; totals round down).</summary>
        public static double SellPrice(ItemDef item, DateTime utc, double pressure)
        {
            return item.SellValue * Multiplier(item.Id, utc) * PressureFactor(pressure);
        }

        /// <summary>Coins per unit when buying (fractional; totals round up). Never below the bank's sell value,
        /// so buying here and selling to the bank never pays.</summary>
        public static double BuyPrice(ItemDef item, DateTime utc, double pressure)
        {
            return Math.Max(item.SellValue * (1 + Spread), SellPrice(item, utc, pressure) * (1 + Spread));
        }

        /// <summary>
        /// Coins for selling count units in one go, starting at pressure: each unit sells at the price the units
        /// before it left, so one big sale moves the price as much as many small ones (fractional; totals round down).
        /// </summary>
        public static double SellTotal(ItemDef item, DateTime utc, double pressure, long count)
        {
            if (count <= 0) return 0;
            return item.SellValue * Multiplier(item.Id, utc) * FactorIntegral(pressure, pressure + count);
        }

        /// <summary>
        /// Coins for buying count units in one go, starting at pressure: each unit costs what the units before it left.
        /// Selling the same units straight back always returns less, so buying and selling can't make coins on its own
        /// (fractional; totals round up).
        /// </summary>
        public static double BuyTotal(ItemDef item, DateTime utc, double pressure, long count)
        {
            if (count <= 0) return 0;
            double m = Multiplier(item.Id, utc);
            double a = pressure - count, b = pressure;
            // The unit price is max(SellValue, SellValue * m * factor) * (1 + Spread); m * factor >= 1 up to x = U ln m.
            double edge = m * MaxPressureFactor < 1 ? double.NegativeInfinity
                : m * MinPressureFactor >= 1 ? double.PositiveInfinity
                : PressureUnits * Math.Log(m);
            double marketTo = Math.Min(b, edge), floorFrom = Math.Max(a, edge);
            double units = (marketTo > a ? m * FactorIntegral(a, marketTo) : 0) + (b > floorFrom ? b - floorFrom : 0);
            return item.SellValue * (1 + Spread) * units;
        }

        /// <summary>Integral of <see cref="PressureFactor"/> over pressure from a to b (a &lt;= b).</summary>
        public static double FactorIntegral(double a, double b)
        {
            return b <= a ? 0 : FactorAntiderivative(b) - FactorAntiderivative(a);
        }

        static double FactorAntiderivative(double x)
        {
            double hiEdge = -PressureUnits * Math.Log(MaxPressureFactor); // below: the factor is capped at the max
            double loEdge = -PressureUnits * Math.Log(MinPressureFactor); // above: the factor is held at the min
            if (x <= hiEdge) return MaxPressureFactor * (x - hiEdge) - PressureUnits * MaxPressureFactor;
            if (x >= loEdge) return MinPressureFactor * (x - loEdge) - PressureUnits * MinPressureFactor;
            return -PressureUnits * Math.Exp(-x / PressureUnits);
        }

        /// <summary>Pressure left after dt seconds.</summary>
        public static double Decay(double pressure, double dt)
        {
            return pressure * Math.Pow(0.5, dt / PressureHalfLifeSeconds);
        }

        // Smooth value noise: a random value per whole step, cosine-blended between steps. Range [-1, 1].
        static double Noise(uint seed, double t)
        {
            double f = Math.Floor(t);
            long k = (long)f;
            double a = Knot(seed, k), b = Knot(seed, k + 1);
            double u = (1 - Math.Cos((t - f) * Math.PI)) / 2;
            return a + (b - a) * u;
        }

        static double Knot(uint seed, long k)
        {
            uint h = seed ^ (uint)k ^ (uint)(k >> 32) * 0x85ebca6bu;
            h ^= h >> 16; h *= 0x7feb352du; h ^= h >> 15; h *= 0x846ca68bu; h ^= h >> 16;
            return h / (double)uint.MaxValue * 2 - 1;
        }

        static uint Hash(string s)
        {
            uint h = 2166136261u;
            foreach (char c in s) { h ^= c; h *= 16777619u; }
            return h;
        }
    }
}
