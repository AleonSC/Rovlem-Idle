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
        /// <summary>Endless, opens with the last worker: each hired worker makes +Value more items per level (no XP:
        /// only your own actions give it).</summary>
        Drill,
        /// <summary>Cartography only, repeatable: points of interest need Value fewer surveys per level (Signal Flags).</summary>
        Explore,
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
        /// <summary>True for upgrades bought many times (encyclopedia, thrift, surplus, the endless ones).</summary>
        public bool Repeatable { get { return MaxLevel > 1; } }
        /// <summary>No level cap (late-game coin sinks: Treatise, Crew drills, Abundance). MaxLevel is set to
        /// GameRules.EndlessMaxLevel only so code that counts levels stays finite; show the level alone, never "n / max".</summary>
        public bool Endless { get { return MaxLevel >= GameRules.EndlessMaxLevel; } }
        /// <summary>Requires needs the required upgrade at its max level, not just owned (Treatise after Encyclopedia 20).</summary>
        public bool RequiresMaxed { get; set; }
        /// <summary>The Upgrades/ sprite when it has its own instead of its kind's (Cartography's Drafting Table is a
        /// Surplus with a table on it). Null for the kind's art.</summary>
        public string Art { get; set; }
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
                case UpgradeKind.Drill: return "Crew drills";
                case UpgradeKind.Explore: return "Signal flags";
                default: return "Surplus";
            }
        }

        /// <summary>The Upgrades/ sprite this upgrade shares with its line in every skill, or null for its own (tools:
        /// Upgrades/&lt;id&gt;). The art test and Art.Upgrade both use it.</summary>
        public static string SharedArt(UpgradeDef u)
        {
            if (u.Art != null) return u.Art;
            if (u.Kind == UpgradeKind.Tool) return null;
            if (u.Kind == UpgradeKind.Drill) return "drill";
            if (u.Kind == UpgradeKind.Foreman) return "foreman";
            if (u.Endless && u.Kind == UpgradeKind.Efficiency) return "treatise";
            if (u.Endless && u.Kind == UpgradeKind.Surplus) return "abundance";
            if (u.Kind == UpgradeKind.Efficiency) return "knowhow";
            if (u.Kind == UpgradeKind.Thrift) return "thrift";
            if (u.Kind == UpgradeKind.Surplus) return "surplus";
            return u.Id.Substring(u.Id.LastIndexOf('_') + 1); // workers: worker2..worker5
        }

        public long CostAt(int ownedLevel)
        {
            // Endless lines grow without end: cap the price so it never overflows a long.
            return (long)Math.Round(Math.Min(GameRules.MaxUpgradeCost, BaseCost * Math.Pow(CostGrowth, ownedLevel)));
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
        /// <summary>The worn held tool (<see cref="HeldTools"/>, Cartography's spyglass), or null. Its speed is in ToolBonus.</summary>
        public ItemDef HeldTool;
        /// <summary>The tool's metal the work scene shows: the best tool upgrade's, or the worn held tool's. Null for the starter tool.</summary>
        public string ToolMaterial
        {
            get { return Tool != null ? Tool.Material : HeldTool != null ? HeldTool.HeldTool.Material : null; }
        }
        /// <summary>Signal Flags: share of the surveys a point of interest needs taken off.</summary>
        public double ExploreCut;
        public int EfficiencyLevels;
        public double EfficiencyBonus;
        public double KeepChance;
        /// <summary>Surplus: extra resource chance (Game.ExtraChance).</summary>
        public double ExtraChance;
        /// <summary>Crew drills: each hired worker's extra output (0.05 a level).</summary>
        public double DrillBonus;
        /// <summary>Overtime is running: each hired worker works GameRules.OvertimeWorkerBonus faster.</summary>
        public bool Overtime;
        /// <summary>A temp worker is booked (only while nobody is hired): works like one hired worker.</summary>
        public bool Temp;

        /// <summary>Hired workers (not counting you or a temp worker).</summary>
        public int Hired { get { return Math.Max(0, Workers - 1); } }

        /// <summary>Everyone working in the scene: you, the hired workers and a temp worker.</summary>
        public int Crew { get { return Workers + (Temp ? 1 : 0); } }

        /// <summary>One hired worker's output: 1, 1.5 on overtime, times crew drills.</summary>
        public double HiredPower
        {
            get { return (Overtime ? 1 + GameRules.OvertimeWorkerBonus : 1) * (1 + DrillBonus); }
        }

        /// <summary>Workers' combined output: you count 1, each hired worker <see cref="HiredPower"/>, a temp worker 1.</summary>
        public double WorkerPower
        {
            get { return 1 + Hired * HiredPower + (Temp ? 1 : 0); }
        }

        /// <summary>Crew member i's output: you (0) and a temp worker 1, a hired worker <see cref="HiredPower"/>.</summary>
        public double MemberPower(int i) { return i >= 1 && i <= Hired ? HiredPower : 1; }

        public double SpeedMultiplier
        {
            get { return WorkerPower * OwnSpeed; }
        }

        /// <summary>How much faster you work: tools and the encyclopedia. The crew adds items (<see cref="WorkerPower"/>), not speed.</summary>
        public double OwnSpeed { get { return (1 + EfficiencyBonus) * (1 + ToolBonus); } }

        /// <summary>These boosts with one more level of an upgrade: the shop's "with it".</summary>
        public SkillBoosts With(UpgradeDef u)
        {
            var b = this;
            switch (u.Kind)
            {
                case UpgradeKind.Tool: b.ToolBonus += u.Value; break;
                case UpgradeKind.Efficiency: b.EfficiencyBonus += u.Value; break;
                case UpgradeKind.Worker: b.Workers += (int)Math.Round(u.Value); b.Temp = false; break; // takes the temp worker's place
                case UpgradeKind.Thrift: b.KeepChance += u.Value; break;
                case UpgradeKind.Surplus: b.ExtraChance += u.Value; break;
                case UpgradeKind.Drill: b.DrillBonus += u.Value; break;
                case UpgradeKind.Explore: b.ExploreCut += u.Value; break;
            }
            return b;
        }

        /// <summary>These boosts with a held tool worn in place of the one worn now.</summary>
        public SkillBoosts With(ItemDef heldTool)
        {
            var b = this;
            b.ToolBonus += heldTool.HeldTool.Speed - (HeldTool != null ? HeldTool.HeldTool.Speed : 0);
            b.HeldTool = heldTool;
            return b;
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
                    case UpgradeKind.Drill:
                        b.DrillBonus += u.Value * lvl;
                        break;
                    case UpgradeKind.Explore:
                        b.ExploreCut += u.Value * lvl;
                        break;
                }
            }
            b.HeldTool = HeldTools.WornItem(content, state, skillId);
            if (b.HeldTool != null) b.ToolBonus += b.HeldTool.HeldTool.Speed;
            b.Overtime = b.Hired > 0 && state.OvertimeLeft(skillId) > 0;
            b.Temp = b.Hired == 0 && state.TempWorkerLeft(skillId) > 0;
            return b;
        }
    }
}
