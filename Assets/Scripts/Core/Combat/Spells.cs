using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>
    /// A Sorcery spell: what the Sorcery style (a staff worn) attacks with. Each attack casts the picked spell, using its
    /// glyphs, and adds <see cref="MaxHit"/> to your flat max hit (before the style's damage and talents) and
    /// <see cref="Accuracy"/> to your gear accuracy. No spell or out of its glyphs, no attack: the fight stops (<see cref="Ammo"/>).
    /// </summary>
    public sealed class SpellDef
    {
        public string Id { get; set; }
        public string Name { get; set; }
        /// <summary>Sorcery level needed to pick it.</summary>
        public int Level { get; set; }
        /// <summary>Flat max hit bonus.</summary>
        public int MaxHit { get; set; }
        /// <summary>Accuracy bonus, added to gear accuracy.</summary>
        public int Accuracy { get; set; }
        /// <summary>Glyphs used up by every cast.</summary>
        public readonly List<ItemStack> Glyphs = new List<ItemStack>();
    }

    public static class Spells
    {
        /// <summary>The spell you have picked, if your Sorcery level allows it. Null for none.</summary>
        public static SpellDef Picked(GameContent c, GameState s)
        {
            var sp = c.Spell(s.SpellId);
            return sp != null && s.Level(SkillIds.Magic) >= sp.Level ? sp : null;
        }

        /// <summary>The spell your next attack casts: picked, the Sorcery style is on, and the bank holds its glyphs. Else null.</summary>
        public static SpellDef Casting(GameContent c, GameState s) { return Casting(c, s, CombatStyle.Of(c, s)); }

        /// <summary>As <see cref="Casting(GameContent, GameState)"/>, with the style in use already known.</summary>
        internal static SpellDef Casting(GameContent c, GameState s, string style)
        {
            var sp = Picked(c, s);
            if (sp == null || style != SkillIds.Magic || Ammo.Free(c, s) || !s.Bank.HasAll(sp.Glyphs)) return null;
            return sp;
        }

        /// <summary>The highest spell your Sorcery level allows and the bank has glyphs for, or null.</summary>
        public static SpellDef BestCastable(GameContent c, GameState s)
        {
            SpellDef best = null;
            foreach (var sp in c.SpellList)
                if (s.Level(SkillIds.Magic) >= sp.Level && s.Bank.HasAll(sp.Glyphs)) best = sp;
            return best;
        }

        /// <summary>How many casts the bank's glyphs cover.</summary>
        public static long CastsLeft(GameState s, SpellDef sp)
        {
            long n = long.MaxValue;
            foreach (var g in sp.Glyphs) n = System.Math.Min(n, s.Bank.Count(g.ItemId) / g.Count);
            return n == long.MaxValue ? 0 : n;
        }

        /// <summary>"2 Air Glyph + 1 Fire Glyph".</summary>
        public static string Cost(GameContent c, SpellDef sp)
        {
            var parts = new List<string>();
            foreach (var g in sp.Glyphs) parts.Add(g.Count + " " + c.ItemName(g.ItemId));
            return string.Join(" + ", parts.ToArray());
        }

        /// <summary>"max hit +18 · accuracy +16 · 2 Air Glyph + 1 Fire Glyph per cast".</summary>
        public static string Describe(GameContent c, SpellDef sp)
        {
            return "max hit +" + sp.MaxHit + " · accuracy +" + sp.Accuracy + " · " + Cost(c, sp) + " per cast";
        }
    }
}
