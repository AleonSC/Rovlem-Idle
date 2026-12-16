using System;
using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>
    /// Thieving's Stealth vs Perception. Each mark has a fixed perception (<see cref="TheftDef.Perception"/>); your
    /// stealth on it is your Thieving level + your proficiency of that mark + the stealth gear you wear
    /// (<see cref="ItemDef.Stealth"/>: unique finds from marks and jobs, at least one for every gear slot). Gear goes in
    /// your Thieving gear set (<see cref="Outfits.SkillOf"/>), pocket items in a pocket (shared by every set).
    /// Success = min(1, (100 + stealth) / (100 + perception)), so a new mark is risky and mastering it takes you to
    /// 100%; the top marks also need some stealth gear. Stealth above perception adds a chance to double the loot, and
    /// stealth raises the chance of the job's stealth item. Nothing is saved: it's worked out from levels, proficiency
    /// and what you wear.
    /// </summary>
    public static class Stealth
    {
        /// <summary>A job's perception from its level: the Thieving level you'll have by then
        /// (<see cref="GameRules.PerceptionLevelsAhead"/> past it, 99 at most) + proficiency 99 + <see cref="GearNeeded"/>.</summary>
        public static int PerceptionFor(int level)
        {
            return Math.Min(XpTable.MaxLevel, level + GameRules.PerceptionLevelsAhead) + XpTable.MaxLevel + GearNeeded(level);
        }

        /// <summary>The gear stealth a job of this level needs on top of mastering it: a curve, a little early and nearly
        /// the full set at the top (<see cref="GameRules.PerceptionGearPower"/>).</summary>
        public static int GearNeeded(int level)
        {
            return (int)Math.Round(GameRules.PerceptionGearBase
                + GameRules.PerceptionGearTop * Math.Pow(Math.Max(0, level) / GameRules.PerceptionTopLevel, GameRules.PerceptionGearPower));
        }

        /// <summary>The skill whose gear set stealth gear goes in.</summary>
        public const string SkillId = "thieving";

        /// <summary>What a slot holds for thieving: the pockets as they are, every other slot from the Thieving gear set
        /// (what you wear while it's on, else its active loadout, which is put on when you start thieving).</summary>
        public static string InThievingGear(GameState s, EquipSlot slot)
        {
            if (!GearSets.InSet(slot) || s.GearSetWorn == SkillId) return Gear.Worn(s, slot);
            GearSet set;
            string id;
            return s.GearSets.TryGetValue(SkillId, out set) && set.Presets[set.Active].TryGetValue(slot, out id) ? id : null;
        }

        /// <summary>True if this stealth item is in your thieving gear (<see cref="InThievingGear"/>).</summary>
        public static bool Wearing(GameState s, string itemId)
        {
            foreach (var slot in Gear.Slots) if (InThievingGear(s, slot) == itemId) return true;
            return false;
        }

        /// <summary>Stealth from the stealth gear in your thieving gear (<see cref="InThievingGear"/>).</summary>
        public static int FromItems(GameContent c, GameState s)
        {
            int total = 0;
            foreach (var slot in Gear.Slots)
            {
                var it = c.Item(InThievingGear(s, slot));
                if (it != null && it.Stealth > 0) total += it.Stealth;
            }
            return total;
        }

        /// <summary>The most stealth gear can give: the best item for each slot, the two best pocket items.</summary>
        public static int MaxFromItems(GameContent c)
        {
            int total = 0;
            foreach (var slot in Gear.Slots)
            {
                if (slot == EquipSlot.Pocket2) continue;
                int best = 0, second = 0;
                foreach (var it in c.StealthItemList)
                {
                    if (it.Equip == null || it.Equip.Slot != slot) continue;
                    if (it.Stealth > best) { second = best; best = it.Stealth; }
                    else if (it.Stealth > second) second = it.Stealth;
                }
                total += best + (slot == EquipSlot.Pocket ? second : 0);
            }
            return total;
        }

        /// <summary>"+3 stealth on every Thieving job · wear it in your Thieving gear set" (a pocket item: "in a pocket").</summary>
        public static string Describe(ItemDef it)
        {
            return "+" + it.Stealth + " stealth on every Thieving job  ·  "
                + (it.Equip != null && Totems.IsPocket(it.Equip.Slot) ? "wear it in a pocket" : "wear it in your Thieving gear set");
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

        /// <summary>The stealth item a mark or job drops, or null.</summary>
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
