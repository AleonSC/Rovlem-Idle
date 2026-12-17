using System;
using System.Collections.Generic;

namespace Lemrov
{
    public enum UpgradeKind
    {
        /// <summary>Tool tier: +Value speed. Every owned tier stacks (bronze to starsteel: +50%).</summary>
        Tool,
        /// <summary>Repeatable "encyclopedia": +Value speed per level, cost grows each level.</summary>
        Efficiency,
        /// <summary>Extra worker: each adds Value workers; progress speed scales with the worker count.</summary>
        Worker,
        /// <summary>Processing only, repeatable: +Value chance per level to keep a recipe's inputs.</summary>
        Thrift,
        /// <summary>Processing only, repeatable: +Value chance per level to double a recipe's output.</summary>
        Surplus,
        /// <summary>Gathering only, one-off: a foreman gathers on a node you pick while you train something else
        /// (Game.Foreman.cs), at GameRules.ForemanRate of your speed. No XP.</summary>
        Foreman,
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
        /// <summary>Tool: speed added (0.10 = +10%). Efficiency: speed per level. Worker: workers added.
        /// Thrift / Surplus: chance per level to keep inputs / make extra output.</summary>
        public double Value { get; set; }
        /// <summary>Tools: "bronze", "iron", "steel", "duskite", "starsteel" (art and scene visuals use it).</summary>
        public string Material { get; set; }
        /// <summary>True for upgrades bought many times (encyclopedia, thrift, surplus).</summary>
        public bool Repeatable { get { return MaxLevel > 1; } }
        /// <summary>Items used up when buying, besides coins (tools: bars of their metal).</summary>
        public readonly List<ItemStack> Materials = new List<ItemStack>();

        public UpgradeDef()
        {
            LevelRequired = 1;
            CostGrowth = 1;
            MaxLevel = 1;
        }

        /// <summary>Shop group / wiki type name of a kind.</summary>
        public static string KindName(UpgradeKind k)
        {
            switch (k)
            {
                case UpgradeKind.Tool: return "Tool";
                case UpgradeKind.Worker: return "Worker";
                case UpgradeKind.Efficiency: return "Encyclopedia";
                case UpgradeKind.Thrift: return "Thrift";
                case UpgradeKind.Foreman: return "Foreman";
                default: return "Surplus";
            }
        }

        public long CostAt(int ownedLevel)
        {
            return (long)Math.Round(BaseCost * Math.Pow(CostGrowth, ownedLevel));
        }
    }

    /// <summary>
    /// A skill's boosts from the shop. Action time is divided by SpeedMultiplier; processing recipes also get
    /// KeepChance / ExtraChance on top of proficiency's.
    /// </summary>
    public struct SkillBoosts
    {
        public int Workers;
        /// <summary>Sum of every owned tool tier's speed.</summary>
        public double ToolBonus;
        public int Tools;
        /// <summary>Best tool owned (its metal shows in the work scene), or null.</summary>
        public UpgradeDef Tool;
        public int EfficiencyLevels;
        public double EfficiencyBonus;
        public double KeepChance;
        /// <summary>Surplus: extra resource chance (Game.ExtraChance).</summary>
        public double ExtraChance;
        /// <summary>Overtime is running: each hired worker works GameRules.OvertimeWorkerBonus faster.</summary>
        public bool Overtime;
        /// <summary>A temp worker is booked (only while nobody is hired): works like one hired worker.</summary>
        public bool Temp;

        /// <summary>Hired workers (not counting you or a temp worker).</summary>
        public int Hired { get { return Math.Max(0, Workers - 1); } }

        /// <summary>Everyone working in the scene: you, the hired workers and a temp worker.</summary>
        public int Crew { get { return Workers + (Temp ? 1 : 0); } }

        /// <summary>Workers' combined output: you count 1, each hired worker 1 (1.5 on overtime), a temp worker 1.</summary>
        public double WorkerPower
        {
            get { return 1 + Hired * (Overtime ? 1 + GameRules.OvertimeWorkerBonus : 1) + (Temp ? 1 : 0); }
        }

        public double SpeedMultiplier
        {
            get { return WorkerPower * (1 + EfficiencyBonus) * (1 + ToolBonus); }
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
                        b.ToolBonus += u.Value;
                        b.Tools++;
                        if (b.Tool == null || u.Value >= b.Tool.Value) b.Tool = u; // list is in tier order: last owned wins
                        break;
                    case UpgradeKind.Efficiency:
                        b.EfficiencyLevels += lvl;
                        b.EfficiencyBonus += u.Value * lvl;
                        break;
                    case UpgradeKind.Worker:
                        b.Workers += (int)Math.Round(u.Value * lvl);
                        break;
                    case UpgradeKind.Thrift:
                        b.KeepChance += u.Value * lvl;
                        break;
                    case UpgradeKind.Surplus:
                        b.ExtraChance += u.Value * lvl;
                        break;
                }
            }
            b.Overtime = b.Hired > 0 && state.OvertimeLeft(skillId) > 0;
            b.Temp = b.Hired == 0 && state.TempWorkerLeft(skillId) > 0;
            return b;
        }
    }
}
