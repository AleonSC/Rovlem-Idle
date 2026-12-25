using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>
    /// An arrow (<see cref="ItemDef.Arrow"/>): the Archery style's ammo. Bows fire the arrow you picked, or else the best
    /// one the bank holds that your Archery level allows; each shot uses one and adds <see cref="MaxHit"/> to your flat max hit (before the style's
    /// damage and talents) and <see cref="Accuracy"/> to your gear accuracy. No arrows, no shot: the fight stops.
    /// </summary>
    public sealed class ArrowDef
    {
        /// <summary>Archery level needed to fire it.</summary>
        public int Level { get; set; }
        /// <summary>Flat max hit bonus.</summary>
        public int MaxHit { get; set; }
        /// <summary>Accuracy bonus, added to gear accuracy.</summary>
        public int Accuracy { get; set; }
        /// <summary>Barbed: each hit bleeds for this share of its damage more, over <see cref="GameRules.BarbSeconds"/> (0.04 = 4%).</summary>
        public double Bleed { get; set; }
    }

    public static class Arrows
    {
        /// <summary>The arrow your next shot fires: the bow is worn (Archery style) and the bank holds it. Else null.</summary>
        public static ItemDef Firing(GameContent c, GameState s)
        {
            return CombatStyle.Of(c, s) == SkillIds.Ranged && !Ammo.Free(c, s) ? Picked(c, s) ?? Best(c, s) : null;
        }

        /// <summary>The arrow the player picked (<see cref="Game.SetArrow"/>) while it can be fired: held, and Archery allows
        /// it. Null when none is picked or it ran out (bows fire <see cref="Best"/> then).</summary>
        public static ItemDef Picked(GameContent c, GameState s)
        {
            var it = c.Item(s.ArrowId);
            return it != null && it.Arrow != null && it.Arrow.Level <= s.Level(SkillIds.Ranged) && s.Bank.Count(it.Id) > 0 ? it : null;
        }

        /// <summary>The best arrow in the bank your Archery level allows (the list is in level order), whatever you hold.</summary>
        public static ItemDef Best(GameContent c, GameState s)
        {
            ItemDef best = null;
            int lvl = s.Level(SkillIds.Ranged);
            foreach (var it in c.ArrowList)
                if (it.Arrow.Level <= lvl && s.Bank.Count(it.Id) > 0) best = it;
            return best;
        }

        /// <summary>"max hit +5 · accuracy +5", and "bleeds for 4% more" when barbed.</summary>
        public static string Describe(ArrowDef a)
        {
            return "max hit +" + a.MaxHit + " · accuracy +" + a.Accuracy + (a.Bleed > 0 ? " · bleeds for " + Util.Format.Percent(a.Bleed) + " more" : "");
        }
    }

    /// <summary>What Archery and Sorcery use up: arrows and glyphs. Melee needs nothing, nor does a tier 0 weapon.</summary>
    public static class Ammo
    {
        /// <summary>"12% of shots use no arrow", or of casts no glyphs for Sorcery.</summary>
        public static string Saved(string skillId, double chance)
        {
            return Util.Format.Percent(chance) + (skillId == SkillIds.Magic ? " of casts use no glyphs" : " of shots use no arrow");
        }

        /// <summary>True while the worn weapon needs no ammo (<see cref="EquipStats.NoAmmo"/>): no arrows or glyphs are
        /// used, and none add their bonus.</summary>
        public static bool Free(GameContent c, GameState s)
        {
            var it = c.Item(Gear.Worn(s, EquipSlot.Weapon));
            return it != null && it.Equip != null && it.Equip.NoAmmo;
        }

        /// <summary>Null if your style can attack now, else why not ("Out of arrows: ...").</summary>
        public static string Problem(GameContent c, GameState s) { return Problem(c, s, CombatStyle.Of(c, s)); }

        /// <summary>As <see cref="Problem(GameContent, GameState)"/>, with the style in use already known.</summary>
        internal static string Problem(GameContent c, GameState s, string style)
        {
            if (Free(c, s)) return null;
            if (style == SkillIds.Ranged)
                return Arrows.Best(c, s) == null ? "Out of arrows: fletch some in Fletching" : null;
            if (style == SkillIds.Magic)
            {
                if (Spells.Casting(c, s, style) != null) return null;
                var sp = Spells.Picked(c, s);
                return sp == null ? "Sorcery needs a spell and its glyphs: make glyphs in Inscription, then pick a spell in Combat"
                    : "Out of glyphs for " + sp.Name + " (" + Spells.Cost(c, sp) + " per cast)";
            }
            return null;
        }
    }
}
