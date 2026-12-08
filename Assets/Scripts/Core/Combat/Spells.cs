using System.Collections.Generic;

namespace Rovlem
{
    /// <summary>
    /// A Magic spell. While the combat style is Magic, each swing casts the picked spell instead: it uses the
    /// spell's glyphs (hit or miss), aims with Magic level + <see cref="Accuracy"/> and hits up to <see cref="MaxHit"/>.
    /// Strength and weapon bonuses don't apply; armour still protects you.
    /// </summary>
    public sealed class SpellDef
    {
        public string Id { get; set; }
        public string Name { get; set; }
        /// <summary>Magic level needed to pick it.</summary>
        public int Level { get; set; }
        public int MaxHit { get; set; }
        /// <summary>Accuracy bonus, like a weapon's (Rating(magic level, Accuracy)).</summary>
        public int Accuracy { get; set; }
        /// <summary>Glyphs used up by every cast.</summary>
        public readonly List<ItemStack> Glyphs = new List<ItemStack>();
    }

    public static class Spells
    {
        /// <summary>The spell cast now: the one picked if your Magic level allows it, else the first spell. Null if there are none.</summary>
        public static SpellDef Active(GameContent c, GameState s)
        {
            var sp = c.Spell(s.SpellId);
            if (sp != null && s.Level(SkillIds.Magic) >= sp.Level) return sp;
            return c.SpellList.Count > 0 ? c.SpellList[0] : null;
        }

        /// <summary>"2 Air Glyph + 1 Fire Glyph".</summary>
        public static string Cost(GameContent c, SpellDef sp)
        {
            var parts = new List<string>();
            foreach (var g in sp.Glyphs) parts.Add(g.Count + " " + c.ItemName(g.ItemId));
            return string.Join(" + ", parts.ToArray());
        }

        /// <summary>"max hit 75 · accuracy +26 · 2 Air Glyph + 1 Fire Glyph per cast".</summary>
        public static string Describe(GameContent c, SpellDef sp)
        {
            return "max hit " + sp.MaxHit + " · accuracy +" + sp.Accuracy + " · " + Cost(c, sp) + " per cast";
        }
    }
}
