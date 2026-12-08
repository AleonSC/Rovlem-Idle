using System;
using System.Collections.Generic;

namespace Rovlem
{
    public enum UpgradeKind
    {
        /// <summary>Tool tier: cuts action time. Only the best owned tier counts.</summary>
        Tool,
        /// <summary>Repeatable "know-how": +Value speed per level, cost grows each level.</summary>
        Efficiency,
        /// <summary>Extra worker: each adds Value workers; progress speed scales with the worker count.</summary>
        Worker,
    }

    /// <summary>
    /// Something the shop sells for coins (and for tools, bars) that makes a skill faster. Data only: adding a 4th worker
    /// or a new tool tier is one more definition in ContentDb, no code.
    /// </summary>
    public sealed class UpgradeDef
    {
        public string Id { get; set; }
        public string Name { get; set; }
        public string Description { get; set; }
        public string SkillId { get; set; }
        public UpgradeKind Kind { get; set; }
        public int LevelRequired { get; set; }
        /// <summary>Upgrade that must be owned first (previous tool tier, previous worker), or null.</summary>
        public string Requires { get; set; }
        public long BaseCost { get; set; }
        /// <summary>Cost multiplier per level already owned (repeatables).</summary>
        public double CostGrowth { get; set; }
        public int MaxLevel { get; set; }
        /// <summary>Tool: action time cut (0.10 = -10%). Efficiency: speed per level. Worker: workers added.</summary>
        public double Value { get; set; }
        /// <summary>Tools: "bronze", "iron", "steel", "duskite", "starsteel" (art and scene visuals use it).</summary>
        public string Material { get; set; }
        /// <summary>Items used up when buying, besides coins (tools: bars of their metal).</summary>
        public readonly List<ItemStack> Materials = new List<ItemStack>();

        public UpgradeDef()
        {
            LevelRequired = 1;
            CostGrowth = 1;
            MaxLevel = 1;
        }

        public long CostAt(int ownedLevel)
        {
            return (long)Math.Round(BaseCost * Math.Pow(CostGrowth, ownedLevel));
        }
    }

    /// <summary>A skill's speed from the shop. Action time is divided by SpeedMultiplier.</summary>
    public struct SkillBoosts
    {
        public int Workers;
        public double ToolCut;
        public UpgradeDef Tool;
        public int EfficiencyLevels;
        public double EfficiencyBonus;

        public double SpeedMultiplier
        {
            get { return Math.Max(1, Workers) * (1 + EfficiencyBonus) / Math.Max(0.05, 1 - ToolCut); }
        }

        public static SkillBoosts Of(GameContent content, GameState state, string skillId)
        {
            var b = new SkillBoosts { Workers = 1 };
            foreach (var u in content.UpgradesForSkill(skillId))
            {
                int lvl = state.UpgradeLevel(u.Id);
                if (lvl <= 0) continue;
                switch (u.Kind)
                {
                    case UpgradeKind.Tool:
                        if (u.Value > b.ToolCut) { b.ToolCut = u.Value; b.Tool = u; }
                        break;
                    case UpgradeKind.Efficiency:
                        b.EfficiencyLevels += lvl;
                        b.EfficiencyBonus += u.Value * lvl;
                        break;
                    case UpgradeKind.Worker:
                        b.Workers += (int)Math.Round(u.Value * lvl);
                        break;
                }
            }
            return b;
        }
    }
}
