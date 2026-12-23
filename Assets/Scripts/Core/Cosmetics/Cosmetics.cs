using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>
    /// A part of the interface a cosmetic replaces. One cosmetic is equipped per slot.
    /// To add a slot: add it here, give it one default cosmetic in ContentDb, and style its classes in Styles/cosmetics.uss.
    /// </summary>
    public enum CosmeticSlot
    {
        /// <summary>Colour palette (the USS variables: background, panels, text, accents). Only the default lives here:
        /// players set their own colours for free (<see cref="ThemeColors"/>, <see cref="CosmeticState.Colors"/>).</summary>
        Theme,
        /// <summary>Card and panel edges.</summary>
        Frame,
        /// <summary>The texture behind the content area.</summary>
        Background,
        /// <summary>Mouse pointer (a pixel sprite; the default is the system pointer).</summary>
        Cursor,
        /// <summary>The character's outfit shape (<see cref="CharacterLooks.Outfits"/>). What is worn is saved in the look, not in
        /// <see cref="CosmeticState.Equipped"/>.</summary>
        Outfit,
        /// <summary>The weapon the character shows (<see cref="CharacterLooks.Weapons"/>). Saved in the look too.</summary>
        Weapon,
    }

    /// <summary>
    /// A purely visual unlock. Its id is also the USS class the UI puts on the app root while it is
    /// equipped, so its look lives in the USS (".frame_iron .card { ... }").
    /// </summary>
    public sealed class CosmeticDef
    {
        public string Id { get; set; }
        public string Name { get; set; }
        public CosmeticSlot Slot { get; set; }
        public string Description { get; set; }
        /// <summary>The slot's starting look: always owned and used when nothing else is equipped.</summary>
        public bool IsDefault { get; set; }
        /// <summary>Coin price in the shop's Cosmetics tab. 0 = not for sale (default, or unlocked by
        /// <see cref="Game.UnlockCosmetic"/> from elsewhere: achievements, events, ...).</summary>
        public long Cost { get; set; }
        /// <summary>Not sold for coins: the Reaper's Hall unlocks it with souls (Cost stays 0).</summary>
        public bool HallOnly { get; set; }
        /// <summary>Not sold for coins: Slayer points unlock it (Cost stays 0).</summary>
        public bool SlayerOnly { get; set; }
        /// <summary>Owned from the start like the default (the empty-handed "None" weapon).</summary>
        public bool Free { get; set; }

        public const string OutfitPrefix = "outfit_", WeaponPrefix = "weapon_";
        /// <summary>Dresses the character (Outfit, Weapon) instead of the interface: worn through the look, no USS class.</summary>
        public static bool IsLook(CosmeticSlot slot) { return slot == CosmeticSlot.Outfit || slot == CosmeticSlot.Weapon; }
        /// <summary>The <see cref="CharacterLooks"/> id an outfit or weapon cosmetic is for ("outfit_knight" -> "knight").</summary>
        public string LookId { get { return Id.Substring(Id.IndexOf('_') + 1); } }
    }

    /// <summary>Saved per profile: cosmetics unlocked and what is equipped in each slot.</summary>
    public sealed class CosmeticState
    {
        /// <summary>Unlocked cosmetic ids (defaults are owned without being listed).</summary>
        public readonly HashSet<string> Owned = new HashSet<string>();
        /// <summary>Slot -> cosmetic id. A missing slot means the slot's default.</summary>
        public readonly Dictionary<CosmeticSlot, string> Equipped = new Dictionary<CosmeticSlot, string>();
        /// <summary>The player's own colours, a wheel pick per part. A missing part keeps the default theme's colours.</summary>
        public readonly Dictionary<ThemePart, ThemePick> Colors = new Dictionary<ThemePart, ThemePick>();
    }
}
