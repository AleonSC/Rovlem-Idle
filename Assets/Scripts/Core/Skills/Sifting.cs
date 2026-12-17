using System;
using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>
    /// Farming's Sift Weeds (a Farm chores card, <see cref="NodeDef.SiftsSeeds"/>): each sift uses its weeds and has
    /// <see cref="GameRules.SiftSeedChance"/> of a seed for a crop you can plant now (level and rank; never a tree
    /// sapling). Higher crops are rarer: the i-th open crop, lowest first, weighs 1 / (i + <see cref="WeightOffset"/>).
    /// The node's own Outputs list every seed it can ever give (for the completion log and the wiki's sources).
    /// </summary>
    public static class Sifting
    {
        /// <summary>Weights 1/3, 1/4, 1/5...: the first crop about three times the seventh.</summary>
        public const double WeightOffset = 3;

        /// <summary>Crops whose seed a sift can give: plot crops that aren't trees (nor the Charcoal Patch, planted with
        /// burnt food), lowest level first.</summary>
        public static List<NodeDef> Crops(GameContent c)
        {
            var list = new List<NodeDef>();
            foreach (var s in c.SkillList)
                foreach (var n in s.Nodes)
                    if (n.Plot && !n.Perennial && n.Seed != null && n.QuestId == null && n.Id != Burning.PatchId) list.Add(n);
            list.Sort((a, b) => a.LevelRequired != b.LevelRequired ? a.LevelRequired.CompareTo(b.LevelRequired) : string.CompareOrdinal(a.Id, b.Id));
            return list;
        }

        /// <summary>The seed chances for these crops (in order): GameRules.SiftSeedChance shared by weight.</summary>
        public static List<Drop> Share(IList<NodeDef> crops)
        {
            var list = new List<Drop>();
            double total = 0;
            for (int i = 0; i < crops.Count; i++) total += 1 / (i + WeightOffset);
            for (int i = 0; i < crops.Count; i++)
                list.Add(new Drop(crops[i].Seed, 1, 1, GameRules.SiftSeedChance * (1 / (i + WeightOffset)) / total));
            return list;
        }

        /// <summary>One sift for this profile: a seed per crop you can plant now, with its chance. Empty if none.</summary>
        public static List<Drop> Loot(Game g)
        {
            var open = new List<NodeDef>();
            foreach (var n in Crops(g.Content)) if (g.CropOpen(n)) open.Add(n);
            return Share(open);
        }
    }
}
