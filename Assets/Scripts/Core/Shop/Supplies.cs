using System.Collections.Generic;
using Lemrov.Util;

namespace Lemrov
{
    /// <summary>
    /// The shop's supplies (ItemDef.ShopPrice without Equip): what each is for, in a sentence or two, on its card. A new
    /// supply that none of these cover needs a line here (GameContent.Validate).
    /// </summary>
    public static class Supplies
    {
        /// <summary>Sold on the Supplies tab: bought by the amount, not worn.</summary>
        public static bool Is(ItemDef it) { return it.ShopPrice > 0 && it.Equip == null; }

        /// <summary>The animal a supply is (it lives in a pen), or null.</summary>
        public static NodeDef Animal(GameContent c, ItemDef it)
        {
            var s = it.ShopSkill != null ? c.Skill(it.ShopSkill) : null;
            if (s != null) foreach (var n in s.Nodes) if (n.Animal && n.Stock == it.Id && n.RareOf == null) return n;
            return null;
        }

        /// <summary>"Heals 10 in a fight.", "Lives in a small pen and eats potatoes. ...", "" when it isn't known.</summary>
        public static string Describe(GameContent c, ItemDef it)
        {
            if (it.Heal > 0) return "Heals " + it.Heal + " in a fight.";
            var pet = Animal(c, it);
            if (pet != null)
                return "Lives in " + Game.PenName(pet.PenTier) + " and eats " + Many(c, pet.Feed, 2) + ". Gives " + Produce(c, pet) + " at each harvest.";
            if (it.Id == Composting.ItemId)
                return "With Auto-compost on, each planting takes 1 and that harvest gives +" + Format.Percent(GameRules.CompostBonus) + " crops.";
            if (it.Arrow != null) return "Fired by your bow: " + Arrows.Describe(it.Arrow) + ".";
            foreach (var sp in c.SpellList)
                foreach (var g in sp.Glyphs)
                    if (g.ItemId == it.Id) return "Cast with your staff: " + g.Count + " for each " + sp.Name + ".";
            int recipes = 0;
            var user = c.Skill(it.ShopSkill);
            foreach (var n in user.Nodes)
                foreach (var i in n.Inputs)
                    if (i.ItemId == it.Id) { recipes++; break; }
            return recipes == 0 ? "" : "Used up by " + recipes + " " + user.Name + (recipes == 1 ? " recipe." : " recipes.");
        }

        /// <summary>What is fed or given by weight, not by the piece: "18 wool".</summary>
        static readonly HashSet<string> Loose = new HashSet<string> { "wool", "milk", "wheat", "starwheat" };

        static string Many(GameContent c, string id, long n)
        {
            return (Loose.Contains(id) ? c.ItemName(id) : Format.Plural(c.ItemName(id), n)).ToLowerInvariant();
        }

        /// <summary>"20 feathers and 4 eggs".</summary>
        static string Produce(GameContent c, NodeDef n)
        {
            var parts = new List<string>();
            foreach (var d in n.Outputs) parts.Add((d.Min == d.Max ? d.Min.ToString() : d.Min + "–" + d.Max) + " " + Many(c, d.ItemId, d.Max));
            if (parts.Count < 2) return parts.Count == 0 ? "nothing" : parts[0];
            string last = parts[parts.Count - 1];
            parts.RemoveAt(parts.Count - 1);
            return string.Join(", ", parts.ToArray()) + " and " + last;
        }
    }
}
