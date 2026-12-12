using System;
using System.Collections.Generic;

namespace Rovlem
{
    /// <summary>
    /// Farming: a career in three ranks. A Farmhand picks crops in other people's fields (plain gathering nodes). A
    /// Farmer works a field of <see cref="GameRules.FarmPlotCount"/> plots (<see cref="GameState.FarmPlots"/>); a
    /// Farm Owner opens the last of them (<see cref="GameRules.FarmPlotRanks"/>) and hires farmhands. The first plot
    /// is open; the rest are unlocked in order at a Farming level for coins (<see cref="UnlockPlot"/>). The skill's
    /// plot nodes are crops (<see cref="NodeDef.Plot"/>): you choose which one to plant in an empty plot
    /// (<see cref="Plant"/>), which takes one of its <see cref="NodeDef.Seed"/> from the bank and needs the crop's
    /// Farming level. Seeds are loot (monsters, pickpockets, bird nests). A planted plot grows on its own, whatever
    /// you're doing, over the crop's grow time (<see cref="ActionSeconds(NodeDef)"/>: mastery, tools and know-how make
    /// it faster; hired workers don't), then waits ripe until harvested (<see cref="Harvest"/>, instant: the crop, XP
    /// and mastery of one action) and is left empty; the plot remembers its crop for <see cref="PlantAll"/>.
    /// Hired farmhands (the skill's workers) each work a plot from the far end of the open field inwards: they plant
    /// it with its last crop when a seed turns up, harvest it the moment it ripens and replant it. All of it runs in
    /// <see cref="Tick"/>, so offline time grows and harvests too.
    /// </summary>
    public sealed partial class Game
    {
        SkillDef farmSkill;
        bool farmSkillKnown;

        /// <summary>The skill whose nodes are crops (Farming), or null.</summary>
        public SkillDef FarmSkill
        {
            get
            {
                if (!farmSkillKnown)
                {
                    farmSkillKnown = true;
                    foreach (var s in Content.SkillList) if (s.HasPlots) { farmSkill = s; break; }
                }
                return farmSkill;
            }
        }

        /// <summary>Plots in the field, open or not.</summary>
        public int PlotCount { get { return State.FarmPlots.Length; } }

        static bool InField(int plot) { return plot >= 0 && plot < GameRules.FarmPlotCount; }

        public bool PlotUnlocked(int plot) { return InField(plot) && plot < State.FarmPlotsOpen; }

        /// <summary>Null if your Farming rank works this plot (GameRules.FarmPlotRanks), else which rank it needs.</summary>
        public string PlotRankLock(int plot)
        {
            var skill = FarmSkill;
            if (!InField(plot) || skill == null || !skill.HasRanks) return null;
            int need = Math.Min(GameRules.FarmPlotRanks[plot], skill.Ranks.Count - 1);
            return Ranks.Of(State, skill.Id) >= need ? null : "Requires " + skill.Ranks[need].Name + " rank";
        }

        /// <summary>Null if you can unlock the plot now (the next one, your level, the coins), else why not.</summary>
        public string CanUnlockPlot(int plot)
        {
            if (!InField(plot)) return "No such plot";
            if (PlotUnlocked(plot)) return "Already unlocked";
            if (plot != State.FarmPlotsOpen) return "Unlock the plots before it first";
            var rank = PlotRankLock(plot);
            if (rank != null) return rank;
            var skill = FarmSkill;
            int level = GameRules.FarmPlotLevels[plot];
            if (skill != null && State.Level(skill.Id) < level) return "Requires " + skill.Name + " level " + level;
            long cost = GameRules.FarmPlotCosts[plot];
            if (!State.Bank.Has(ItemIds.Coins, cost)) return "Needs " + Util.Format.Whole(cost) + " coins";
            return null;
        }

        /// <summary>Pay for the next plot and open it.</summary>
        public bool UnlockPlot(int plot, out string reason)
        {
            reason = CanUnlockPlot(plot);
            if (reason != null) return false;
            long cost = GameRules.FarmPlotCosts[plot];
            if (cost > 0) State.Bank.TryRemove(ItemIds.Coins, cost);
            State.FarmPlotsOpen = plot + 1;
            return true;
        }

        /// <summary>A crop you may plant: a plot node with its level (and rank) reached.</summary>
        public bool CropOpen(NodeDef crop)
        {
            return crop != null && crop.Plot && crop.QuestId == null && Ranks.NodeLock(Content, State, crop) == null;
        }

        /// <summary>The crop growing in (or last planted in) the plot, or null.</summary>
        public NodeDef PlotCrop(int plot)
        {
            if (!InField(plot) || FarmSkill == null) return null;
            var id = State.FarmPlots[plot].CropId;
            return id != null ? FarmSkill.Node(id) : null;
        }

        /// <summary>Something is growing in the plot.</summary>
        public bool PlotPlanted(int plot)
        {
            return PlotUnlocked(plot) && State.FarmPlots[plot].Planted && PlotCrop(plot) != null;
        }

        /// <summary>An open plot with nothing growing in it.</summary>
        public bool PlotEmpty(int plot) { return PlotUnlocked(plot) && !PlotPlanted(plot); }

        /// <summary>Seconds the plot has grown since it was planted (capped at its grow time while it waits ripe; 0 when empty).</summary>
        public double PlotGrown(int plot) { return PlotPlanted(plot) ? State.FarmPlots[plot].Grown : 0; }

        /// <summary>0..1: how far the plot has grown.</summary>
        public double PlotProgress01(int plot)
        {
            if (!PlotPlanted(plot)) return 0;
            double grow = ActionSeconds(PlotCrop(plot));
            return grow <= 0 ? 1 : Math.Min(1, PlotGrown(plot) / grow);
        }

        /// <summary>Seconds until the plot is ripe (0 once it is, or when empty).</summary>
        public double PlotSecondsLeft(int plot)
        {
            return PlotPlanted(plot) ? Math.Max(0, ActionSeconds(PlotCrop(plot)) - PlotGrown(plot)) : 0;
        }

        public bool PlotRipe(int plot)
        {
            return PlotPlanted(plot) && PlotGrown(plot) >= ActionSeconds(PlotCrop(plot)) - 1e-9;
        }

        /// <summary>Plots growing this crop right now.</summary>
        public int CropsGrowing(NodeDef crop)
        {
            int n = 0;
            if (crop != null)
                for (int i = 0; i < PlotCount; i++) if (PlotPlanted(i) && PlotCrop(i) == crop) n++;
            return n;
        }

        /// <summary>The first open plot with nothing growing, or -1.</summary>
        public int FirstEmptyPlot()
        {
            for (int i = 0; i < PlotCount; i++) if (PlotEmpty(i)) return i;
            return -1;
        }

        /// <summary>
        /// Which hired farmhand works this plot: 0 for the first hired (the last open plot), 1 for the second (the one
        /// before it), and so on; -1 when it's yours.
        /// </summary>
        public int FarmhandAt(int plot)
        {
            if (!PlotUnlocked(plot) || FarmSkill == null) return -1;
            int fromEnd = State.FarmPlotsOpen - 1 - plot;
            return fromEnd < Boosts(FarmSkill.Id).Hired ? fromEnd : -1;
        }

        /// <summary>Null if you can plant this crop in the plot now (open and empty, the crop's level, a seed), else why not.</summary>
        public string CanPlant(int plot, string cropId)
        {
            if (!PlotUnlocked(plot)) return "That plot is locked";
            if (PlotPlanted(plot)) return "Something is already growing there";
            var rankLock = PlotRankLock(plot);
            if (rankLock != null) return rankLock;
            var crop = FarmSkill != null && cropId != null ? FarmSkill.Node(cropId) : null;
            if (crop == null || !crop.Plot) return "That isn't a crop";
            var locked = Ranks.NodeLock(Content, State, crop);
            if (locked != null) return locked;
            if (!State.Bank.Has(crop.Seed)) return "No " + Content.ItemName(crop.Seed) + ": seeds drop from monsters, pickpockets and bird nests";
            return null;
        }

        /// <summary>Plant a crop in an empty plot: one seed from the bank (the Farmer's Gloves give it a head start).</summary>
        public bool Plant(int plot, string cropId, out string reason)
        {
            reason = CanPlant(plot, cropId);
            if (reason != null) return false;
            var crop = FarmSkill.Node(cropId);
            State.Bank.TryRemove(crop.Seed, 1);
            var p = State.FarmPlots[plot];
            p.CropId = crop.Id;
            p.Planted = true;
            p.Grown = ActionSeconds(crop) * Gloves.Value(Content, State, crop.SkillId, GlovePerk.Regrow);
            return true;
        }

        /// <summary>
        /// The crop a quick click plants in an empty plot: the one it last grew if you can plant it now, else the
        /// highest-level crop you have a seed and the level for. Null when you can plant nothing.
        /// </summary>
        public NodeDef SuggestedCrop(int plot)
        {
            if (!PlotEmpty(plot)) return null;
            var last = PlotCrop(plot);
            if (last != null && CanPlant(plot, last.Id) == null) return last;
            NodeDef best = null;
            if (FarmSkill != null)
                foreach (var n in FarmSkill.Nodes)
                    if (CanPlant(plot, n.Id) == null && (best == null || n.LevelRequired > best.LevelRequired)) best = n;
            return best;
        }

        /// <summary>Plant every empty plot again with the crop it last grew, where you have its seed. Returns how many.</summary>
        public int PlantAll()
        {
            int n = 0;
            string why;
            for (int i = 0; i < PlotCount; i++)
                if (PlotEmpty(i) && State.FarmPlots[i].CropId != null && Plant(i, State.FarmPlots[i].CropId, out why)) n++;
            return n;
        }

        /// <summary>Null if you can harvest the plot now, else why not.</summary>
        public string CanHarvest(int plot)
        {
            if (!PlotUnlocked(plot)) return "That plot is locked";
            if (!PlotPlanted(plot)) return "Nothing is growing there: plant a seed";
            if (!PlotRipe(plot)) return PlotCrop(plot).Name + " is still growing: ripe in " + Util.Format.Duration(PlotSecondsLeft(plot));
            return null;
        }

        /// <summary>Harvest a ripe plot by hand: the crop, XP and mastery. Your plot is left empty for you to plant
        /// again; a farmhand's is replanted by them.</summary>
        public bool Harvest(int plot, out string reason)
        {
            reason = CanHarvest(plot);
            if (reason != null) return false;
            double head = HarvestPlot(plot, false);
            if (FarmhandAt(plot) < 0 || !Replant(plot, head)) State.FarmPlots[plot].Planted = false;
            return true;
        }

        /// <summary>Harvest every ripe plot. Returns how many.</summary>
        public int HarvestAll()
        {
            int n = 0;
            string why;
            for (int i = 0; i < PlotCount; i++) if (PlotRipe(i) && Harvest(i, out why)) n++;
            return n;
        }

        /// <summary>A farmhand replants the plot with its last crop, starting <paramref name="grown"/> seconds in.
        /// False (and the plot left empty) without a seed or the crop's level.</summary>
        bool Replant(int plot, double grown)
        {
            var p = State.FarmPlots[plot];
            var crop = PlotCrop(plot);
            if (CropOpen(crop) && State.Bank.TryRemove(crop.Seed, 1))
            {
                p.Planted = true;
                p.Grown = grown;
                return true;
            }
            p.Planted = false;
            p.Grown = 0;
            return false;
        }

        /// <summary>One harvest: the crop (doubled on a mastery proc), XP, mastery, pet and wish-orb rolls. Returns the
        /// seconds a farmhand's replanted plot starts on (the Farmer's Gloves give it a head start).</summary>
        double HarvestPlot(int plot, bool farmhand)
        {
            var node = PlotCrop(plot);
            var info = new ActionCompletedInfo { SkillId = node.SkillId, NodeId = node.Id, Xp = node.Xp, Farmhand = farmhand, Plot = plot };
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
        /// Planted plots grow for dt. Yours wait ripe for you; a farmhand plants theirs with its last crop when a seed
        /// turns up and harvests it each time it ripens (as often as dt allows, while there are seeds to replant it).
        /// </summary>
        void TickPlots(double dt)
        {
            var skill = FarmSkill;
            if (skill == null) return;
            bool growing = false;
            for (int i = 0; i < PlotCount; i++)
            {
                if (!PlotUnlocked(i)) continue;
                var p = State.FarmPlots[i];
                bool hand = FarmhandAt(i) >= 0;
                if (!PlotPlanted(i) && (!hand || p.CropId == null || !Replant(i, 0))) continue;
                growing = true;
                var crop = PlotCrop(i);
                double grow = ActionSeconds(crop), t = p.Grown + dt;
                if (!hand)
                {
                    p.Grown = Math.Min(grow, t); // waits ripe for you
                    continue;
                }
                for (int guard = 0; t >= grow && guard < MaxHarvestsPerTick; guard++)
                {
                    t -= grow;
                    double head = HarvestPlot(i, true);
                    if (!Replant(i, head)) break; // out of seeds: the plot is left empty
                    t += head;
                    grow = ActionSeconds(crop); // mastery may have made it quicker
                }
                if (p.Planted) p.Grown = Math.Min(grow, t);
            }
            // "Time trained" for Farming is the time its field has been growing.
            if (growing) State.Stats.Add(Stat.SkillSeconds(skill.Id), dt);
        }

        /// <summary>Safety net: harvests one plot may make in a single tick.</summary>
        const int MaxHarvestsPerTick = 100000;
    }
}
