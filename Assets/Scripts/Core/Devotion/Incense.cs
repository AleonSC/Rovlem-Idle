using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>
    /// A stick of Devotion incense (<see cref="ItemDef.Incense"/>): lit in the censer, it helps every pyre burn and lasts
    /// <see cref="Actions"/> Devotion actions (any but making incense: <see cref="Incense.UsesCharge"/>). Each effect is a fraction; 0 = none.
    /// </summary>
    public sealed class IncenseDef
    {
        /// <summary>Devotion actions one stick lasts.</summary>
        public int Actions;
        /// <summary>Favor per burn ×(1 + Favor).</summary>
        public double Favor;
        /// <summary>Chance a burn spares its offering (adds to the Acolyte's Gloves).</summary>
        public double Spare;
        /// <summary>Pyres burn ×(1 + Speed) as fast.</summary>
        public double Speed;
        /// <summary>The relic turns up ×(1 + Relic) as often.</summary>
        public double Relic;
        /// <summary>This share of each burn's favor also goes to every other god you can worship.</summary>
        public double Share;
    }

    /// <summary>The censer (saved): the incense picked, Devotion actions left on the lit stick (0 = none lit), and whether the next
    /// stick is lit from the bank when one burns out.</summary>
    public sealed class CenserState
    {
        public string ItemId;
        public int Actions;
        public bool Auto = true;
    }

    /// <summary>Devotion's censer: one stick of incense burns at a time, one charge per Devotion action (Game.Incense.cs).</summary>
    public static class Incense
    {
        /// <summary>Does this action use a charge of the lit stick? Every Devotion action but making incense.</summary>
        public static bool UsesCharge(string skillId, NodeDef node)
        {
            if (skillId != Devotion.SkillId || node == null) return false;
            foreach (var o in node.Outputs) if (o.ItemId != null && o.ItemId.StartsWith("incense_")) return false;
            return true;
        }

        /// <summary>The lit stick's incense, or null.</summary>
        public static IncenseDef Lit(GameContent c, GameState s)
        {
            var p = s.Censer;
            if (p.ItemId == null || p.Actions <= 0) return null;
            var it = c.Item(p.ItemId);
            return it != null ? it.Incense : null;
        }

        /// <summary>True when nothing burns but the bank holds incense: the censer icon glows to say "light one".</summary>
        public static bool Ready(GameContent c, GameState s)
        {
            if (Lit(c, s) != null) return false;
            foreach (var it in c.ItemList)
                if (it.Incense != null && s.Bank.Has(it.Id, 1)) return true;
            return false;
        }

        /// <summary>"+10% favor · 20% chance to spare the offering".</summary>
        public static string Effect(IncenseDef d)
        {
            var parts = new List<string>();
            if (d.Favor > 0) parts.Add("+" + Util.Format.Percent(d.Favor) + " favor per burn");
            if (d.Spare > 0) parts.Add(Util.Format.Percent(d.Spare) + " chance a burn spares its offering");
            if (d.Speed > 0) parts.Add("pyres burn " + Util.Format.Percent(d.Speed) + " faster");
            if (d.Relic > 0) parts.Add(d.Relic >= 0.999 && d.Relic <= 1.001 ? "relics found twice as often" : "relics found " + Util.Format.Percent(d.Relic) + " more often");
            if (d.Share > 0) parts.Add(Util.Format.Percent(d.Share) + " of each burn's favor to every other god");
            return string.Join(", ", parts.ToArray());
        }

        /// <summary>"+10% favor per burn, for 25 actions".</summary>
        public static string Describe(IncenseDef d) { return Effect(d) + ", for " + d.Actions + " Devotion actions"; }

        /// <summary>Load fix-up: incense gone from the game is dropped (the Auto-light choice stays).</summary>
        public static void Normalize(GameContent c, GameState s)
        {
            var p = s.Censer;
            var it = p.ItemId != null ? c.Item(p.ItemId) : null;
            if (it == null || it.Incense == null) { p.ItemId = null; p.Actions = 0; return; }
            if (p.Actions < 0) p.Actions = 0;
            if (p.Actions > it.Incense.Actions) p.Actions = it.Incense.Actions;
        }
    }
}
