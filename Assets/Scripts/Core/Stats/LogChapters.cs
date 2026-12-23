using System;
using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>A chapter of the completion log, in the order of its tabs.</summary>
    public enum LogChapter { Materials, Food, Weapons, Armour, Skilling, Magic, Home, Curios, Pets, Monsters }

    /// <summary>
    /// Which chapter of the completion log an entry belongs to. Items sort themselves by what they are (a potion, a
    /// weapon, furniture); <see cref="Placed"/> names the few whose definition doesn't tell. An item nothing sorts lands
    /// in Curios, and the ContentWiredIn test asks for its place.
    /// </summary>
    public static class LogChapters
    {
        public const int Count = (int)LogChapter.Monsters + 1;

        /// <summary>Plain Misc items a definition doesn't sort: their chapter by id.</summary>
        static readonly Dictionary<string, LogChapter> Placed = new Dictionary<string, LogChapter>
        {
            { "amethyst", LogChapter.Materials }, { "sapphire", LogChapter.Materials }, { "emerald", LogChapter.Materials },
            { "ruby", LogChapter.Materials }, { "diamond", LogChapter.Materials }, { "gold_ring", LogChapter.Materials },
            { "feather", LogChapter.Materials }, { "bones", LogChapter.Materials }, { "weeds", LogChapter.Materials },
            { Burning.ItemId, LogChapter.Materials }, { Composting.ItemId, LogChapter.Materials },
            { "cooking_dish", LogChapter.Materials }, { "vial", LogChapter.Materials }, { "flat_pebble", LogChapter.Materials },
            { "crowbar", LogChapter.Skilling }, { "lockpicks", LogChapter.Skilling },
            { ItemIds.ScoutingReport, LogChapter.Curios }, { "sea_chart", LogChapter.Curios }, { "firmament_chip", LogChapter.Curios },
        };

        /// <summary>The chapter's name on its tab.</summary>
        public static string Name(LogChapter ch) { return ch.ToString(); }

        /// <summary>The chapter's full title, on its page and in the contents.</summary>
        public static string Title(LogChapter ch)
        {
            switch (ch)
            {
                case LogChapter.Food: return "Food and potions";
                case LogChapter.Skilling: return "Skilling gear";
                case LogChapter.Magic: return "Magic and relics";
                case LogChapter.Home: return "Home and works";
                default: return Name(ch);
            }
        }

        public static LogChapter Of(GameContent c, ItemDef it) { return Find(c, it) ?? LogChapter.Curios; }

        /// <summary>The chapter an item sorts into, or null when nothing says (add it to <see cref="Placed"/>).</summary>
        public static LogChapter? Find(GameContent c, ItemDef it)
        {
            LogChapter placed;
            if (Placed.TryGetValue(it.Id, out placed)) return placed;
            if (it.Category == ItemCategory.Resource || it.Category == ItemCategory.Bar) return LogChapter.Materials;
            if (it.Category == ItemCategory.Food || it.Potion != null) return LogChapter.Food;
            if (it.Outfit != null || it.Glove != null || it.HeldTool != null || it.Jewel != null || Starts(it, "lockpick_")) return LogChapter.Skilling;
            if (it.Arrow != null || it.Equip != null && (it.Equip.Slot == EquipSlot.Weapon || it.Equip.Slot == EquipSlot.Shield)
                || Starts(it, "unstrung_") || Starts(it, "blank_staff_")) return LogChapter.Weapons;
            if (it.Equip != null) return LogChapter.Armour;
            if (it.Furniture != null || c.IsRankWorkplace(it.Id)) return LogChapter.Home;
            if (it.Totem != null || it.Incense != null || c.GodOfRelic(it.Id) != null || c.WishOrbList.Contains(it) || Starts(it, "glyph_")) return LogChapter.Magic;
            if (it.RibbonOf != null || it.Dedication != null || it.Contents != null || it.Category == ItemCategory.Currency) return LogChapter.Curios;
            return null;
        }

        static bool Starts(ItemDef it, string prefix) { return it.Id.StartsWith(prefix, StringComparison.Ordinal); }

        /// <summary>A chapter's items, in content order (none for Pets and Monsters). Sorted once per content and shared: don't change it.</summary>
        public static List<ItemDef> Items(GameContent c, LogChapter ch)
        {
            if (c.LogChapterItems == null || c.LogChapterItemsFor != c.ItemList.Count)
            {
                var lists = new List<ItemDef>[Count];
                for (int i = 0; i < Count; i++) lists[i] = new List<ItemDef>();
                foreach (var it in c.ItemList) lists[(int)Of(c, it)].Add(it);
                c.LogChapterItems = lists;
                c.LogChapterItemsFor = c.ItemList.Count;
            }
            return c.LogChapterItems[(int)ch];
        }
    }
}
