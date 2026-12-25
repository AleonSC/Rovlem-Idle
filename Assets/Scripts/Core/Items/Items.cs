using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>Item ids the code relies on directly.</summary>
    public static class ItemIds
    {
        public const string Coins = "coins";
        /// <summary>Cartography's scouting report: a kill uses one for an extra drop roll (CombatAction).</summary>
        public const string ScoutingReport = "scouting_report";
    }

    public enum ItemCategory { Resource, Bar, Food, Equipment, Currency, Misc }

    /// <summary>A bank tab the player made: a name, an item whose sprite is its icon, and its item slots in order
    /// (placeholders included). An item is in at most one tab; All shows every tab's slots, then the untabbed ones.</summary>
    public sealed class BankTab
    {
        public string Name;
        public string IconId;
        public readonly List<string> Items = new List<string>();
    }

    /// <summary>Static definition of an item. Instances live in the Bank as (id, count).</summary>
    public sealed class ItemDef
    {
        public string Id { get; set; }
        public string Name { get; set; }
        /// <summary>One short line of flavour for the hover card (<see cref="Descriptions"/>).</summary>
        public string Description { get; set; }
        public ItemCategory Category { get; set; }
        public int SellValue { get; set; }
        /// <summary>HP restored when eaten (Food only).</summary>
        public int Heal { get; set; }
        /// <summary>Stature restored when drunk while thieving (teas: Food items that don't heal HP).</summary>
        public int Stature { get; set; }
        /// <summary>Wearable gear (Equipment only): slot, bonuses and level needed. Null for everything else.</summary>
        public EquipStats Equip { get; set; }
        /// <summary>Used-up XP boost (Crafting totems). Null for everything else.</summary>
        public TotemDef Totem { get; set; }
        /// <summary>Archery ammo (<see cref="Arrows"/>): used up one per shot. Null for everything else.</summary>
        public ArrowDef Arrow { get; set; }
        /// <summary>Searched from the bank (bird nests): each one searched is used up and rolls these. Null for everything else.</summary>
        public List<Drop> Contents { get; set; }
        /// <summary>A skilling outfit (<see cref="Outfits"/>): bought in the shop, fills several slots, boosts one skill's XP.
        /// Null for everything else.</summary>
        public OutfitDef Outfit { get; set; }
        /// <summary>Skill gloves (<see cref="Gloves"/>): bought in the shop at level 99, a perk for one skill. Null for everything else.</summary>
        public GloveDef Glove { get; set; }
        /// <summary>A held tool (<see cref="HeldTools"/>, Cartography's spyglass): bought in the shop, worn in its skill's
        /// weapon slot for speed. Null for everything else.</summary>
        public HeldToolDef HeldTool { get; set; }
        /// <summary>Skilling jewellery (<see cref="Jewellery"/>): crafted, speeds up or adds XP to a few skills. Null for everything else.</summary>
        public JewelDef Jewel { get; set; }
        /// <summary>Thieving stealth while worn in your Thieving gear set or a pocket (<see cref="Stealth"/>): unique
        /// gear found on a Thieving job. 0 for everything else.</summary>
        public int Stealth { get; set; }
        /// <summary>You can own at most one (wish orbs, stealth gear, relics): <see cref="Game.GainItem"/> drops any extra.</summary>
        public bool Unique { get; set; }
        /// <summary>A Herblore potion (<see cref="Potions"/>): drunk onto the potion belt. Null for everything else.</summary>
        public PotionDef Potion { get; set; }
        /// <summary>Devotion incense (<see cref="Lemrov.Incense"/>): lit in the censer, helps the pyres. Null for everything else.</summary>
        public IncenseDef Incense { get; set; }
        /// <summary>A Husbandry animal's worth on Devotion's Altar (favor and a Rite). Null for everything else.</summary>
        public DedicationDef Dedication { get; set; }
        /// <summary>A supply sold in a skill's shop page (Herblore's vials): coins per one. 0 = not sold.</summary>
        public int ShopPrice { get; set; }
        /// <summary>The skill whose shop page sells it (with <see cref="ShopPrice"/>).</summary>
        public string ShopSkill { get; set; }
        /// <summary>Furniture (<see cref="Home"/>): built by Construction, placed at home. Null for everything else.</summary>
        public FurnitureDef Furniture { get; set; }
        /// <summary>A ribbon: the monster it drops from; hung on a Display at home it gives more damage against that
        /// monster (<see cref="Home.RibbonBonus"/>). Null for everything else.</summary>
        public string RibbonOf { get; set; }
    }

    public struct ItemStack
    {
        public string ItemId;
        public long Count;
        public ItemStack(string itemId, long count) { ItemId = itemId; Count = count; }
        public override string ToString() { return Count + "x " + ItemId; }
    }

    /// <summary>One entry of a node's or monster's loot: Chance (0..1) to get Min..Max of ItemId. With OneOf set, a
    /// hit gives one of those items at random instead (ItemId is OneOf[0], for icons). Label set: loot lists show one
    /// row with that name ("Random fish"); unset: they list each item at Chance / OneOf.Length.</summary>
    public struct Drop
    {
        public string ItemId;
        public int Min;
        public int Max;
        public double Chance;
        public string[] OneOf;
        public string Label;
        /// <summary>Another skill's material carried as cargo (Sailing's voyages, monsters' drops): a supply's extra roll
        /// (<see cref="NodeDef.Supply"/>'s sea charts, Combat's scouting reports) skips it, so it stays under the skill
        /// that makes it.</summary>
        public bool Cargo;
        /// <summary>A Husbandry animal's produce that takes this many harvests to grow at full happiness (the Golden Fleece);
        /// 0 or 1: some at every harvest.</summary>
        public int Harvests;
        public Drop(string itemId, int min = 1, int max = 1, double chance = 1)
        {
            ItemId = itemId; Min = min; Max = max; Chance = chance; OneOf = null; Label = null; Cargo = false; Harvests = 0;
        }

        /// <summary>A pen animal's produce that grows over several harvests: one every <paramref name="harvests"/> at full happiness.</summary>
        public static Drop Grown(string itemId, int harvests)
        {
            var d = new Drop(itemId);
            d.Harvests = harvests;
            return d;
        }

        /// <summary>What a fully happy pen animal gives of it at a harvest, on average.</summary>
        public double PerHarvest { get { return (double)Min / System.Math.Max(1, Harvests); } }

        /// <summary>A <see cref="Cargo"/> drop: a supply's extra roll skips it.</summary>
        public static Drop AsCargo(string itemId, int min = 1, int max = 1, double chance = 1)
        {
            var d = new Drop(itemId, min, max, chance);
            d.Cargo = true;
            return d;
        }

        /// <summary>What a supply's extra roll rolls (a sea chart, a scouting report): the drops but their <see cref="Cargo"/>.</summary>
        public static IList<Drop> WithoutCargo(IList<Drop> drops)
        {
            bool any = false;
            foreach (var d in drops) if (d.Cargo) { any = true; break; }
            if (!any) return drops;
            var list = new List<Drop>(drops.Count);
            foreach (var d in drops) if (!d.Cargo) list.Add(d);
            return list;
        }

        /// <summary>Chance to get Min..Max of one of the items, picked evenly.</summary>
        public static Drop Random(string label, int min, int max, double chance, params string[] items)
        {
            var d = new Drop(items[0], min, max, chance);
            d.OneOf = items; d.Label = label;
            return d;
        }

        /// <summary>It can give this item: its own, or one of an unlabelled pool's (a labelled one, "Random fish", stands for itself).</summary>
        public bool Gives(string itemId)
        {
            return ItemId == itemId || OneOf != null && Label == null && System.Array.IndexOf(OneOf, itemId) >= 0;
        }

        /// <summary>What a loot list shows: this drop, or for an unlabelled OneOf, each item at its own share.</summary>
        public static List<Drop> Listed(IList<Drop> drops)
        {
            var list = new List<Drop>(drops.Count);
            foreach (var d in drops)
            {
                if (d.OneOf == null || d.Label != null) { list.Add(d); continue; }
                foreach (var id in d.OneOf) { var one = new Drop(id, d.Min, d.Max, d.Chance / d.OneOf.Length); one.Cargo = d.Cargo; list.Add(one); }
            }
            return list;
        }
    }

    /// <summary>How likely a drop is, by its chance per roll.</summary>
    public enum DropRarity { Always, Common, Uncommon, Rare, VeryRare }

    public static class Rarity
    {
        /// <summary>Always = 100%, Common ≥ 25%, Uncommon ≥ 5%, Rare ≥ 1%, Very rare below.</summary>
        public static DropRarity Of(double chance)
        {
            if (chance >= 1) return DropRarity.Always;
            if (chance >= 0.25) return DropRarity.Common;
            if (chance >= 0.05) return DropRarity.Uncommon;
            if (chance >= 0.01) return DropRarity.Rare;
            return DropRarity.VeryRare;
        }

        public static DropRarity Of(Drop d) { return Of(d.Chance); }

        public static string Name(DropRarity r)
        {
            switch (r)
            {
                case DropRarity.Always: return "Always";
                case DropRarity.Common: return "Common";
                case DropRarity.Uncommon: return "Uncommon";
                case DropRarity.Rare: return "Rare";
                default: return "Very rare";
            }
        }

        /// <summary>USS class suffix: "always", "common", "uncommon", "rare", "veryrare".</summary>
        public static string Key(DropRarity r) { return r.ToString().ToLowerInvariant(); }

        /// <summary>
        /// How rare <paramref name="itemId"/> is in these drops: its likeliest entry (one of a OneOf at its share),
        /// or null when none of them gives it.
        /// </summary>
        public static DropRarity? OfItem(IList<Drop> drops, string itemId)
        {
            double best = -1;
            if (drops != null)
                foreach (var d in drops)
                {
                    double c = -1;
                    if (d.OneOf != null) { if (System.Array.IndexOf(d.OneOf, itemId) >= 0) c = d.Chance / d.OneOf.Length; }
                    else if (d.ItemId == itemId) c = d.Chance;
                    if (c > best) best = c;
                }
            return best < 0 ? (DropRarity?)null : Of(best);
        }

        /// <summary>Rare or very rare (under 5% a roll): a drop worth a fanfare.</summary>
        public static bool IsRare(DropRarity? r) { return r.HasValue && r.Value >= DropRarity.Rare; }
    }
}
