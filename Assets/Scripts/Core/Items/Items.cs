namespace Rovlem
{
    /// <summary>Item ids the code relies on directly.</summary>
    public static class ItemIds
    {
        public const string Coins = "coins";
    }

    public enum ItemCategory { Resource, Bar, Food, Equipment, Currency, Misc }

    /// <summary>Static definition of an item. Instances live in the Bank as (id, count).</summary>
    public sealed class ItemDef
    {
        public string Id { get; set; }
        public string Name { get; set; }
        public ItemCategory Category { get; set; }
        public int SellValue { get; set; }
        /// <summary>HP restored when eaten (Food only).</summary>
        public int Heal { get; set; }
    }

    public struct ItemStack
    {
        public string ItemId;
        public long Count;
        public ItemStack(string itemId, long count) { ItemId = itemId; Count = count; }
        public override string ToString() { return Count + "x " + ItemId; }
    }

    /// <summary>One entry of a node's or monster's loot: Chance (0..1) to get Min..Max of ItemId.</summary>
    public struct Drop
    {
        public string ItemId;
        public int Min;
        public int Max;
        public double Chance;
        public Drop(string itemId, int min = 1, int max = 1, double chance = 1)
        {
            ItemId = itemId; Min = min; Max = max; Chance = chance;
        }
    }
}
