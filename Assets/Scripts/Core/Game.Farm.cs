using System;
using System.Collections.Generic;

namespace Rovlem
{
    /// <summary>
    /// Farming (<see cref="NodeDef.Plot"/>): every plot you've opened (level and rank) is planted (<see cref="Plant"/>)
    /// with its <see cref="NodeDef.Seed"/> from the bank (one seed per crop; seeds are loot: monsters, pickpockets, bird nests).
    /// A planted plot grows on its own, whatever you're doing, over its grow time (<see cref="ActionSeconds(NodeDef)"/>: mastery, tools and know-how make it faster; hired
    /// workers don't). A ripe plot waits until you harvest it (<see cref="Harvest"/>, instant: the crop, XP and mastery
    /// of one action) and is left empty: you plant it again (<see cref="Plant"/>, one seed). Hired farmhands (the skill's workers) each work a plot, from the far end
    /// of the field inwards: the last open plot first, the next one in for the second, and so on. A farmhand harvests
    /// their plot the moment it ripens. All of it runs in <see cref="Tick"/>, so offline time grows and harvests too.
    /// </summary>
    public sealed partial class Game
    {
        /// <summary>Plots grow from the moment they open: false while the level, rank or quest is missing.</summary>
        public bool PlotOpen(NodeDef node)
        {
            return node != null && node.Plot && node.QuestId == null && Ranks.NodeLock(Content, State, node) == null;
        }

        /// <summary>Something is growing in the plot (planted with its seed and not yet harvested).</summary>
        public bool PlotPlanted(NodeDef node)
        {
            return node != null && State.Plots.ContainsKey(node.Id);
        }

        /// <summary>An open plot with nothing in it: it's waiting for a seed.</summary>
        public bool PlotNeedsSeed(NodeDef node)
        {
            return PlotOpen(node) && !PlotPlanted(node);
        }

        /// <summary>Seconds a plot has grown since it was planted (capped at its grow time while it waits ripe; 0 when empty).</summary>
        public double PlotGrown(NodeDef node)
        {
            double g;
            return node != null && State.Plots.TryGetValue(node.Id, out g) ? g : 0;
        }

        /// <summary>0..1: how far a plot has grown.</summary>
        public double PlotProgress01(NodeDef node)
        {
            double grow = ActionSeconds(node);
            return grow <= 0 ? 1 : Math.Min(1, PlotGrown(node) / grow);
        }

        /// <summary>Seconds until a plot is ripe (0 once it is).</summary>
        public double PlotSecondsLeft(NodeDef node)
        {
            return Math.Max(0, ActionSeconds(node) - PlotGrown(node));
        }

        /// <summary>An open plot that has finished growing.</summary>
        public bool PlotRipe(NodeDef node)
        {
            return PlotOpen(node) && PlotPlanted(node) && PlotGrown(node) >= ActionSeconds(node) - 1e-9;
        }

        /// <summary>A skill's open plots, in field order (the skill's node order).</summary>
        public List<NodeDef> OpenPlots(string skillId)
        {
            var list = new List<NodeDef>();
            var skill = Content.Skill(skillId);
            if (skill != null) foreach (var n in skill.Nodes) if (PlotOpen(n)) list.Add(n);
            return list;
        }

        /// <summary>
        /// Which hired farmhand works this plot: 0 for the first hired (the last open plot), 1 for the second (the one
        /// before it), and so on; -1 when it's yours to harvest.
        /// </summary>
        public int FarmhandAt(NodeDef node)
        {
            if (!PlotOpen(node)) return -1;
            var open = OpenPlots(node.SkillId);
            int fromEnd = open.Count - 1 - open.IndexOf(node);
            return fromEnd < Boosts(node.SkillId).Hired ? fromEnd : -1;
        }

        /// <summary>Null if you can harvest the plot now, else why not.</summary>
        public string CanHarvest(string skillId, string nodeId)
        {
            var node = Content.Node(skillId, nodeId);
            if (node == null || !node.Plot) return "That isn't a plot";
            var locked = Ranks.NodeLock(Content, State, node);
            if (locked != null) return locked;
            if (!PlotPlanted(node)) return "Nothing planted in " + node.Name + ": plant a " + Content.ItemName(node.Seed);
            if (!PlotRipe(node)) return node.Name + " is still growing: ripe in " + Util.Format.Duration(PlotSecondsLeft(node));
            return null;
        }

        /// <summary>Harvest a ripe plot by hand: its crop, XP and mastery. The plot is left empty for you to plant
        /// again (a farmhand's plot is replanted by them).</summary>
        public bool Harvest(string skillId, string nodeId, out string reason)
        {
            reason = CanHarvest(skillId, nodeId);
            if (reason != null) return false;
            var node = Content.Node(skillId, nodeId);
            double head = HarvestPlot(node, false);
            if (FarmhandAt(node) >= 0) Replant(node, head);
            else State.Plots.Remove(node.Id);
            return true;
        }

        /// <summary>Null if you can plant the plot now (open, empty, a seed in the bank), else why not.</summary>
        public string CanPlant(string skillId, string nodeId)
        {
            var node = Content.Node(skillId, nodeId);
            if (node == null || !node.Plot) return "That isn't a plot";
            var locked = Ranks.NodeLock(Content, State, node);
            if (locked != null) return locked;
            if (!PlotOpen(node)) return node.Name + " isn't open";
            if (PlotPlanted(node)) return node.Name + " is already planted";
            if (!State.Bank.Has(node.Seed)) return "No " + Content.ItemName(node.Seed) + ": seeds drop from monsters, pickpockets and bird nests";
            return null;
        }

        /// <summary>Plant an empty plot with one seed from the bank (the Farmer's Gloves give it a head start).</summary>
        public bool Plant(string skillId, string nodeId, out string reason)
        {
            reason = CanPlant(skillId, nodeId);
            if (reason != null) return false;
            var node = Content.Node(skillId, nodeId);
            Replant(node, ActionSeconds(node) * Gloves.Value(Content, State, node.SkillId, GlovePerk.Regrow));
            return true;
        }

        /// <summary>Plant every empty plot of the skill you have a seed for. Returns how many.</summary>
        public int PlantAll(string skillId)
        {
            int n = 0;
            var skill = Content.Skill(skillId);
            if (skill == null) return 0;
            foreach (var p in skill.Nodes)
            {
                string why;
                if (PlotNeedsSeed(p) && Plant(skillId, p.Id, out why)) n++;
            }
            return n;
        }

        /// <summary>Plant an empty plot with a seed from the bank, starting <paramref name="grown"/> seconds in. False (and the plot empty) without one.</summary>
        bool Replant(NodeDef node, double grown)
        {
            if (node.Seed != null && State.Bank.TryRemove(node.Seed, 1))
            {
                State.Plots[node.Id] = grown;
                return true;
            }
            State.Plots.Remove(node.Id);
            return false;
        }

        /// <summary>Harvest every ripe plot of the skill (none worked by farmhands: they've already done theirs). Returns how many.</summary>
        public int HarvestAll(string skillId)
        {
            int n = 0;
            var skill = Content.Skill(skillId);
            if (skill == null) return 0;
            foreach (var p in skill.Nodes)
            {
                string why;
                if (PlotRipe(p) && Harvest(skillId, p.Id, out why)) n++;
            }
            return n;
        }

        /// <summary>One harvest: the crop (doubled on a mastery proc), XP, mastery, pet and wish-orb rolls. Returns the
        /// seconds a farmhand's replanted plot starts on (the Farmer's Gloves give it a head start).</summary>
        double HarvestPlot(NodeDef node, bool farmhand)
        {
            var info = new ActionCompletedInfo { SkillId = node.SkillId, NodeId = node.Id, Xp = node.Xp, Farmhand = farmhand };
            double grow = ActionSeconds(node);
            info.Doubled = Rng.NextDouble() < DoubleChance(node);
            RollDrops(node.Outputs, (info.Doubled ? 2 : 1) * Yield(node), info.Gained);
            var stats = State.Stats;
            stats.Add(Stat.SkillActions(node.SkillId), 1);
            stats.Add(Stat.NodeActions(node.Id), 1);
            if (info.Doubled) stats.Add(Stat.SkillDoubles(node.SkillId), 1);
            AddXp(node.SkillId, node.Xp);
            SpendTotem(TotemKind.Skilling);
            AddMasteryXp(node.SkillId, node.Id, node.MasteryXpPerAction);
            // The plot grew for a whole grow time: that's the "action" pets and wish orbs are rolled for.
            RollPet(node.SkillId, grow);
            RollWishOrb(grow);
            if (ActionCompleted != null) ActionCompleted(info);
            return grow * Gloves.Value(Content, State, node.SkillId, GlovePerk.Regrow);
        }

        /// <summary>
        /// Planted plots grow for dt. Yours wait ripe for you; a farmhand plants theirs (a seed from the bank) and
        /// harvests it each time it ripens (as often as dt allows, while there are seeds to replant it).
        /// </summary>
        void TickPlots(double dt)
        {
            foreach (var skill in Content.SkillList)
            {
                if (!skill.HasPlots) continue;
                bool growing = false;
                foreach (var node in skill.Nodes)
                {
                    if (!PlotOpen(node)) continue;
                    // Empty: yours waits for you to plant it (Plant); a farmhand plants theirs when a seed turns up.
                    if (!PlotPlanted(node) && (FarmhandAt(node) < 0 || !Replant(node, 0))) continue;
                    growing = true;
                    double grow = ActionSeconds(node), t = PlotGrown(node) + dt;
                    if (FarmhandAt(node) < 0)
                    {
                        State.Plots[node.Id] = Math.Min(grow, t); // waits ripe for you
                        continue;
                    }
                    for (int guard = 0; t >= grow && guard < MaxHarvestsPerTick; guard++)
                    {
                        t -= grow;
                        double head = HarvestPlot(node, true);
                        if (!Replant(node, head)) break; // out of seeds: the plot is left empty
                        t += head;
                        grow = ActionSeconds(node); // mastery may have made it quicker
                        // A level from that harvest may open a plot further out: the farmhand moves to it and this one
                        // waits ripe for you, as it would between small ticks.
                        if (FarmhandAt(node) < 0) break;
                    }
                    if (PlotPlanted(node)) State.Plots[node.Id] = Math.Min(grow, t);
                }
                // "Time trained" for Farming is the time its field has been growing.
                if (growing) State.Stats.Add(Stat.SkillSeconds(skill.Id), dt);
            }
        }

        /// <summary>Safety net: harvests one plot may make in a single tick.</summary>
        const int MaxHarvestsPerTick = 100000;
    }
}
