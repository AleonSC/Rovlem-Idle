using System;
using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>
    /// Thieving's Stealth vs Perception. Each mark has a fixed perception (<see cref="TheftDef.Perception"/>); your
    /// stealth on it is your Thieving level + your proficiency of that mark + the stealth items in your bank
    /// (<see cref="ItemDef.Stealth"/>, one unique find per pickpocket mark). Success = min(1, (100 + stealth) /
    /// (100 + perception)), so a new mark is risky and mastering it takes you to 100%; the top marks also need some
    /// stealth items. Stealth above perception adds a chance to double the loot, and stealth raises the chance of the
    /// mark's stealth item. Nothing is saved: it's worked out from levels, proficiency and the bank.
    /// </summary>
    public static class Stealth
    {
        /// <summary>A mark's perception from its level (<see cref="GameRules.PerceptionPerLevel"/>).</summary>
        public static int PerceptionFor(int level)
        {
            return (int)Math.Round(GameRules.PerceptionBase + GameRules.PerceptionPerLevel * level);
        }

        /// <summary>Stealth from the stealth items in the bank (each counts once).</summary>
        public static int FromItems(GameContent c, GameState s)
        {
            int total = 0;
            foreach (var it in c.StealthItemList) if (s.Bank.Count(it.Id) > 0) total += it.Stealth;
            return total;
        }

        /// <summary>Stealth from every stealth item there is.</summary>
        public static int MaxFromItems(GameContent c)
        {
            int total = 0;
            foreach (var it in c.StealthItemList) total += it.Stealth;
            return total;
        }

        /// <summary>Your stealth on a mark: Thieving level + proficiency of that mark + stealth items.</summary>
        public static int Of(GameContent c, GameState s, NodeDef node)
        {
            return s.Level(node.SkillId) + s.Skill(node.SkillId).ProficiencyLevel(node.Id) + FromItems(c, s);
        }

        /// <summary>Extra chance to double a mark's loot: <see cref="GameRules.StealthDoublePerPoint"/> per point of
        /// stealth above its perception, up to <see cref="GameRules.StealthDoubleMax"/>.</summary>
        public static double DoubleBonus(NodeDef node, int stealth)
        {
            if (node.Theft == null) return 0;
            return Math.Max(0, Math.Min(GameRules.StealthDoubleMax, (stealth - node.Theft.Perception) * GameRules.StealthDoublePerPoint));
        }

        /// <summary>The stealth item drop's chance is multiplied by this: (100 + stealth) / (100 + perception), at least 1.</summary>
        public static double ItemFactor(NodeDef node, int stealth)
        {
            if (node.Theft == null) return 1;
            return Math.Max(1, (GameRules.StealthBase + stealth) / (GameRules.StealthBase + node.Theft.Perception));
        }

        /// <summary>The loot with each stealth item's chance multiplied by factor (the list itself when nothing changes).</summary>
        public static IList<Drop> BoostItems(GameContent c, IList<Drop> loot, double factor)
        {
            if (factor <= 1) return loot;
            List<Drop> boosted = null;
            for (int i = 0; i < loot.Count; i++)
            {
                var it = c.Item(loot[i].ItemId);
                if (it == null || it.Stealth <= 0) continue;
                if (boosted == null) boosted = new List<Drop>(loot);
                var d = loot[i];
                d.Chance = Math.Min(1, d.Chance * factor);
                boosted[i] = d;
            }
            return boosted ?? loot;
        }

        /// <summary>The stealth item a mark drops, or null.</summary>
        public static ItemDef ItemOf(GameContent c, NodeDef node)
        {
            foreach (var d in node.Outputs)
            {
                var it = c.Item(d.ItemId);
                if (it != null && it.Stealth > 0) return it;
            }
            return null;
        }
    }
}
