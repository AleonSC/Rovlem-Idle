using System;
using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>
    /// Farming's compost bin (Game.Farm.cs): junk goes in (<see cref="Recipes"/>: 5 Weeds or 3 Burnt Food), compost comes
    /// out at once (no XP). Planting with one compost (<see cref="GameState.AutoCompost"/>) gives that plot's next harvest
    /// <see cref="GameRules.CompostBonus"/> more crops.
    /// </summary>
    public static class Composting
    {
        public const string ItemId = "compost";

        /// <summary>Its price in Farming's section of the shop's Supplies tab.</summary>
        public const int ShopPrice = 15;

        /// <summary>One bin recipe: <see cref="Count"/> of <see cref="ItemId"/> make one compost.</summary>
        public sealed class Recipe
        {
            public readonly string ItemId;
            public readonly int Count;
            public Recipe(string itemId, int count) { ItemId = itemId; Count = count; }
        }

        /// <summary>What the bin takes, in the order the strip shows it.</summary>
        public static readonly Recipe[] Recipes = { new Recipe("weeds", 5), new Recipe(Burning.ItemId, 3) };

        /// <summary>The bin's recipe for an item, or null.</summary>
        public static Recipe For(string itemId)
        {
            foreach (var r in Recipes) if (r.ItemId == itemId) return r;
            return null;
        }

        /// <summary>"4–6": a crop's harvest range with compost (each end raised by the bonus, rounded).</summary>
        public static int Boosted(int count) { return (int)Math.Round(count * (1 + GameRules.CompostBonus), MidpointRounding.AwayFromZero); }
    }
}
