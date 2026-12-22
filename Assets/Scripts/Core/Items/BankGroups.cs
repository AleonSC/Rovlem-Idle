using System;
using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>The bank's Category sort, finer than <see cref="ItemCategory"/> (whose Resource holds logs, ores, seeds and
    /// raw fish alike). Groups show in this order.</summary>
    public enum BankGroup
    {
        Coins, Logs, Planks, Bark, Ores, Bars, Gems, Building, Cloth, Hides, RawFish, RawMeat, Produce, Crops, Herbs, Seeds, Saplings,
        Remains, Animals, Supplies, Food, Tea, Potions, WeaponParts, Weapons, Ammo, Armour, Jewellery, Skilling, Totems,
        Incense, Workplaces, Furniture, Ribbons, Finds, Other
    }

    /// <summary>Sorts items into <see cref="BankGroup"/>s; within a group they keep the content's order (low tier to high).</summary>
    public static class BankGroups
    {
        /// <summary>Items told apart by the start of their id.</summary>
        static readonly KeyValuePair<string, BankGroup>[] Prefixes =
        {
            P("log_", BankGroup.Logs), P("bark_", BankGroup.Bark), P("ore_", BankGroup.Ores), P("hide_", BankGroup.Hides),
            P("nails_", BankGroup.Building), P("plank", BankGroup.Planks), P("unstrung_", BankGroup.WeaponParts),
            P("blank_staff_", BankGroup.WeaponParts), P("glyph_", BankGroup.Ammo), P("lockpick", BankGroup.Supplies),
            P("wish_orb_", BankGroup.Finds), P("relic_", BankGroup.Skilling)
        };

        /// <summary>Items nothing in their id or data tells apart.</summary>
        static readonly Dictionary<string, BankGroup> Named = Name(
            BankGroup.Bark, "parchment",
            BankGroup.Ores, "coal clay sand",
            BankGroup.Gems, "amethyst sapphire emerald ruby diamond",
            BankGroup.Building, "molten_glass brick window_pane",
            BankGroup.Cloth, "flax cotton wool golden_fleece thread cloth",
            BankGroup.RawMeat, "raw_chicken raw_duck raw_rabbit raw_goat raw_mutton raw_pork raw_beef raw_yak raw_bison",
            BankGroup.Produce, "egg milk truffle",
            BankGroup.Crops, "potato onion cabbage wheat pumpkin emberpepper starwheat",
            BankGroup.Herbs, "mint sage thyme lavender moonleaf",
            BankGroup.Remains, "feather bones ash weeds burnt_food compost",
            BankGroup.Supplies, "cooking_dish vial treasure_map sea_chart scouting_report",
            BankGroup.WeaponParts, "bowstring",
            BankGroup.Jewellery, "gold_ring",
            BankGroup.Workplaces, "logging_camp hay_rack rowboat foragers_basket bellows scribes_desk fletchers_bench skiff raft ship "
                + "tool_chest mine_cart iron_stove wheelbarrow crowbar altar apothecary_table arcane_lectern carpenters_bench",
            BankGroup.Finds, "bird_nest flat_pebble firmament_chip");

        public static BankGroup Of(ItemDef it)
        {
            if (it == null) return BankGroup.Other;
            BankGroup named;
            if (Named.TryGetValue(it.Id, out named)) return named;
            if (it.Outfit != null || it.Glove != null || it.HeldTool != null || it.Stealth > 0) return BankGroup.Skilling;
            if (it.Potion != null) return BankGroup.Potions;
            if (it.Totem != null) return BankGroup.Totems;
            if (it.Incense != null) return BankGroup.Incense;
            if (it.Dedication != null) return BankGroup.Animals;
            if (it.Arrow != null) return BankGroup.Ammo;
            if (it.RibbonOf != null) return BankGroup.Ribbons;
            if (it.Furniture != null) return BankGroup.Furniture;
            if (it.Equip != null)
            {
                if (it.Equip.Slot == EquipSlot.Weapon) return BankGroup.Weapons;
                return it.Jewel != null || it.Equip.Slot == EquipSlot.Amulet || it.Equip.Slot == EquipSlot.Ring ? BankGroup.Jewellery : BankGroup.Armour;
            }
            foreach (var p in Prefixes)
                if (it.Id.StartsWith(p.Key, StringComparison.Ordinal)) return p.Value;
            if (it.Id.EndsWith("_seed", StringComparison.Ordinal)) return BankGroup.Seeds;
            if (it.Id.EndsWith("_sapling", StringComparison.Ordinal)) return BankGroup.Saplings;
            switch (it.Category)
            {
                case ItemCategory.Currency: return BankGroup.Coins;
                case ItemCategory.Bar: return BankGroup.Bars;
                case ItemCategory.Food: return it.Stature > 0 ? BankGroup.Tea : BankGroup.Food;
            }
            return it.Id.StartsWith("raw_", StringComparison.Ordinal) ? BankGroup.RawFish : BankGroup.Other;
        }

        /// <summary>Sorts item ids by group, then style (weapons and armour: melee, archery, sorcery, any), then the content's order.</summary>
        public static void Sort(List<string> ids, GameContent content)
        {
            var place = new Dictionary<string, int>();
            for (int i = 0; i < content.ItemList.Count; i++) place[content.ItemList[i].Id] = i;
            var keys = new Dictionary<string, long>();
            for (int i = 0; i < ids.Count; i++)
            {
                var it = content.Item(ids[i]);
                // Unknown ids go last, in the order they came.
                int at = it != null ? place[it.Id] : content.ItemList.Count + i;
                keys[ids[i]] = ((long)Of(it) * 10 + Style(it)) * 1000000 + at;
            }
            ids.Sort((a, b) => keys[a].CompareTo(keys[b]));
        }

        static int Style(ItemDef it)
        {
            if (it == null || it.Equip == null) return 0;
            var group = Of(it);
            if (group != BankGroup.Weapons && group != BankGroup.Armour) return 0;
            switch (it.Equip.SkillId)
            {
                case SkillIds.Melee: return 0;
                case SkillIds.Ranged: return 1;
                case SkillIds.Magic: return 2;
                default: return 3;
            }
        }

        static KeyValuePair<string, BankGroup> P(string prefix, BankGroup group) { return new KeyValuePair<string, BankGroup>(prefix, group); }

        /// <summary>Pairs of a group and its item ids, split by spaces.</summary>
        static Dictionary<string, BankGroup> Name(params object[] pairs)
        {
            var map = new Dictionary<string, BankGroup>();
            for (int i = 0; i < pairs.Length; i += 2)
                foreach (var id in ((string)pairs[i + 1]).Split(' ')) map.Add(id, (BankGroup)pairs[i]);
            return map;
        }
    }
}
