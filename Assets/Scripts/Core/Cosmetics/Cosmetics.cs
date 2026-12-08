using System.Collections.Generic;

namespace Rovlem
{
    /// <summary>
    /// A part of the interface a cosmetic replaces. One cosmetic is equipped per slot.
    /// To add a slot: add it here, give it one default cosmetic in ContentDb, and style its classes in Rovlem.uss.
    /// </summary>
    public enum CosmeticSlot
    {
        /// <summary>Colour palette (the USS variables: background, panels, text, accents).</summary>
        Theme,
        /// <summary>Card and panel edges.</summary>
        Frame,
        /// <summary>The texture behind the content area.</summary>
        Background,
        /// <summary>Button look (plain and main buttons; danger and toggle buttons keep their colours).</summary>
        Button,
        /// <summary>Mouse pointer (a pixel sprite; the default is the system pointer).</summary>
        Cursor,
    }

    /// <summary>
    /// A purely visual unlock. Its id is also the USS class the UI puts on the app root while it is
    /// equipped, so its look lives in Rovlem.uss (".theme_ember { --gold: ... }").
    /// </summary>
    public sealed class CosmeticDef
    {
        public string Id { get; set; }
        public string Name { get; set; }
        public CosmeticSlot Slot { get; set; }
        public string Description { get; set; }
        /// <summary>The slot's starting look: always owned and used when nothing else is equipped.</summary>
        public bool IsDefault { get; set; }
        /// <summary>Coin price in the Appearance screen. 0 = not for sale (default, or unlocked by
        /// <see cref="Game.UnlockCosmetic"/> from elsewhere: achievements, events, ...).</summary>
        public long Cost { get; set; }
    }

    /// <summary>Saved per profile: cosmetics unlocked and what is equipped in each slot.</summary>
    public sealed class CosmeticState
    {
        /// <summary>Unlocked cosmetic ids (defaults are owned without being listed).</summary>
        public readonly HashSet<string> Owned = new HashSet<string>();
        /// <summary>Slot -> cosmetic id. A missing slot means the slot's default.</summary>
        public readonly Dictionary<CosmeticSlot, string> Equipped = new Dictionary<CosmeticSlot, string>();
    }
}
