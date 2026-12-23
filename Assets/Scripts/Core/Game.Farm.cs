using System;
using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>
    /// Farming: a career in three ranks, each with its own tier of plots (<see cref="GameRules.FarmPlotTier"/>): a
    /// Farmhand does chores (plain gathering nodes) and works vegetable beds, a Farmer adds herb planters, a Farm Owner
    /// fruit trees and hires farmhands. The field is <see cref="GameRules.FarmPlotCount"/> plots
    /// (<see cref="GameState.FarmPlots"/>), five per tier; the first bed is open and the rest are unlocked in order
    /// within their tier at a Farming level for coins (<see cref="UnlockPlot"/>). The skill's plot nodes are crops
    /// (<see cref="NodeDef.Plot"/>), each growing only in plots of its tier (<see cref="NodeDef.PlotTier"/>): you choose
    /// which one to plant in an empty plot (<see cref="Plant"/>), which takes one of its <see cref="NodeDef.Seed"/> from
    /// the bank and needs the crop's Farming level (and rank). Seeds are loot (monsters, pickpockets, bird nests, chores).
    /// A planted plot grows on its own, whatever you're doing, over the crop's grow time (<see cref="ActionSeconds(NodeDef)"/>:
    /// proficiency, tools and encyclopedia make it faster; hired workers don't), then waits ripe until harvested
    /// (<see cref="Harvest"/>, instant: the crop, XP and proficiency of one action) and is left empty; the plot remembers its
    /// crop for <see cref="PlantAll"/>. A fruit tree (<see cref="NodeDef.Perennial"/>) grows again after each harvest
    /// with no new sapling, until uprooted (<see cref="Uproot"/>).
    /// Hired farmhands (the skill's workers) each work an open plot from the far end of the field inwards: they plant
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

        public bool PlotUnlocked(int plot) { return InField(plot) && State.FarmPlots[plot].Open; }

        /// <summary>Open plots in the whole field.</summary>
        public int PlotsOpen
        {
            get
            {
                int n = 0;
                for (int i = 0; i < PlotCount; i++) if (PlotUnlocked(i)) n++;
                return n;
            }
        }

        /// <summary>Null if your Farming rank works this plot (its tier), else which rank it needs.</summary>
        public string PlotRankLock(int plot)
        {
            return PlotRankBlocked(plot) ? Ranks.Lock(Content, FarmSkill.Ranks[PlotRankNeeded(plot)]) : null;
        }

        /// <summary>True if your Farming rank is too low for this plot (<see cref="PlotRankLock"/> isn't null).</summary>
        public bool PlotRankBlocked(int plot)
        {
            var skill = FarmSkill;
            if (!InField(plot) || skill == null || !skill.HasRanks) return false;
            return Ranks.Of(State, skill.Id) < PlotRankNeeded(plot);
        }

        int PlotRankNeeded(int plot) { return Math.Min(GameRules.FarmPlotTier(plot), FarmSkill.Ranks.Count - 1); }

        /// <summary>Null if you can unlock the plot now (the one before it in its tier open, your rank and level, the coins), else why not.</summary>
        public string CanUnlockPlot(int plot)
        {
            if (!InField(plot)) return "No such plot";
            if (PlotUnlocked(plot)) return "Already unlocked";
            if (plot % GameRules.FarmPlotsPerTier != 0 && !PlotUnlocked(plot - 1)) return "Unlock the plot before it first";
            var rank = PlotRankLock(plot);
            if (rank != null) return rank;
            var skill = FarmSkill;
            int level = GameRules.FarmPlotLevels[plot];
            if (skill != null && State.Level(skill.Id) < level) return "Requires " + skill.Name + " level " + level;
            long cost = GameRules.FarmPlotCosts[plot];
            if (!State.Bank.Has(ItemIds.Coins, cost)) return "Needs " + Util.Format.Whole(cost) + " coins";
            return null;
        }

        /// <summary>Pay for a plot and open it.</summary>
        public bool UnlockPlot(int plot, out string reason)
        {
            reason = CanUnlockPlot(plot);
            if (reason != null) return false;
            long cost = GameRules.FarmPlotCosts[plot];
            if (cost > 0) State.Bank.TryRemove(ItemIds.Coins, cost);
            State.FarmPlots[plot].Open = true;
            return true;
        }

        /// <summary>A crop you may plant: a plot node with its level (and rank) reached.</summary>
        public bool CropOpen(NodeDef crop)
        {
            return crop != null && crop.Plot && crop.QuestId == null && Ranks.NodeOpen(Content, State, crop);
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

        /// <summary>Seconds until the plot is ripe at today's pace, water included (0 once it is, or when empty).</summary>
        public double PlotSecondsLeft(int plot)
        {
            if (!PlotPlanted(plot)) return 0;
            var crop = PlotCrop(plot);
            return Math.Max(0, ActionSeconds(crop) - PlotGrown(plot)) / PlotGrowthRate(crop); // watered plots grow faster (Game.Wells.cs)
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

        /// <summary>The first open plot with nothing growing (of the crop's tier, given one), or -1.</summary>
        public int FirstEmptyPlot(NodeDef crop = null)
        {
            for (int i = 0; i < PlotCount; i++)
                if (PlotEmpty(i) && (crop == null || GameRules.FarmPlotTier(i) == crop.PlotTier)) return i;
            return -1;
        }

        /// <summary>
        /// Which hired farmhand works this plot: 0 for the first hired (the last open plot), 1 for the second (the one
        /// before it), and so on; -1 when it's yours.
        /// </summary>
        public int FarmhandAt(int plot)
        {
            if (!PlotUnlocked(plot) || FarmSkill == null) return -1;
            int fromEnd = 0;
            for (int i = plot + 1; i < PlotCount; i++) if (PlotUnlocked(i)) fromEnd++;
            return fromEnd < Boosts(FarmSkill.Id).Hired ? fromEnd : -1;
        }

        /// <summary>Null if you can plant this crop in the plot now (open and empty, the crop's level, a seed), else why not.</summary>
        public string CanPlant(int plot, string cropId) { string why; CheckPlant(plot, cropId, true, out why); return why; }

        /// <summary>True if you can plant this crop in the plot now (<see cref="CanPlant"/> is null), without building a reason.</summary>
        public bool CanPlantNow(int plot, string cropId) { string why; return CheckPlant(plot, cropId, false, out why); }

        /// <summary>The rules behind CanPlant and CanPlantNow. explain false leaves reason null (nothing is built).</summary>
        bool CheckPlant(int plot, string cropId, bool explain, out string reason)
        {
            reason = null;
            if (!PlotUnlocked(plot)) { if (explain) reason = "That plot is locked"; return false; }
            if (PlotPlanted(plot)) { if (explain) reason = "Something is already growing there"; return false; }
            if (PlotRankBlocked(plot)) { if (explain) reason = PlotRankLock(plot); return false; }
            var crop = FarmSkill != null && cropId != null ? FarmSkill.Node(cropId) : null;
            if (crop == null || !crop.Plot) { if (explain) reason = "That isn't a crop"; return false; }
            if (crop.PlotTier != GameRules.FarmPlotTier(plot)) { if (explain) reason = crop.Name + " grows in " + TierPlotName(crop.PlotTier); return false; }
            if (explain) { reason = Ranks.NodeLock(Content, State, crop); if (reason != null) return false; }
            else if (!Ranks.NodeOpen(Content, State, crop)) return false;
            if (!State.Bank.Has(crop.Seed)) { if (explain) reason = "No " + Content.ItemName(crop.Seed) + ": seeds drop from monsters, pickpockets, bird nests and chores"; return false; }
            return true;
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
            UseCompost(p);
            return true;
        }

        // ---------------- Compost bin (Composting.cs) ----------------

        /// <summary>A plot just planted (or a tree starting a new crop) takes one compost when Auto-compost is on and the
        /// bank has some.</summary>
        void UseCompost(FarmPlot p)
        {
            p.Composted = State.AutoCompost && p.CropId != Burning.PatchId && State.Bank.TryRemove(Composting.ItemId, 1); // charcoal won't take it
            if (p.Composted) State.Stats.Add(Stat.CompostUsed, 1);
        }

        /// <summary>How many compost the bin could make now from <paramref name="itemId"/> (whole batches in the bank).</summary>
        public long CompostBatches(string itemId)
        {
            var r = Composting.For(itemId);
            return r == null ? 0 : State.Bank.Count(itemId) / r.Count;
        }

        /// <summary>Put junk in the bin: <paramref name="batches"/> lots of the recipe (fewer if the bank runs short) become
        /// that much compost. Returns the compost made.</summary>
        public long MakeCompost(string itemId, long batches)
        {
            var r = Composting.For(itemId);
            batches = Math.Min(batches, CompostBatches(itemId));
            if (r == null || batches <= 0) return 0;
            if (State.Bank.Take(itemId, batches * r.Count) < batches * r.Count) return 0;
            GainItem(Composting.ItemId, batches);
            State.Stats.Add(Stat.CompostMade, batches);
            return batches;
        }

        /// <summary>Every whole batch of every bin recipe. Returns the compost made.</summary>
        public long CompostAll()
        {
            long n = 0;
            foreach (var r in Composting.Recipes) n += MakeCompost(r.ItemId, CompostBatches(r.ItemId));
            return n;
        }

        /// <summary>Compost the bin could make from everything in the bank right now.</summary>
        public long CompostAvailable()
        {
            long n = 0;
            foreach (var r in Composting.Recipes) n += CompostBatches(r.ItemId);
            return n;
        }

        /// <summary>Whether the plot is growing with compost in it.</summary>
        public bool PlotComposted(int plot) { return PlotPlanted(plot) && State.FarmPlots[plot].Composted; }

        /// <summary>"a herb planter": what a plot of the tier is, for messages.</summary>
        public static string TierPlotName(int tier)
        {
            return tier == 0 ? "a vegetable bed" : tier == 1 ? "a herb planter" : "an orchard plot";
        }

        /// <summary>Null if you can dig up what grows in the plot (a tree you'd replace), else why not.</summary>
        public string CanUproot(int plot)
        {
            if (!PlotPlanted(plot)) return "Nothing is growing there";
            if (FarmhandAt(plot) >= 0) return "A farmhand works that plot";
            return null;
        }

        /// <summary>Dig up what grows in the plot (its seed is lost); the plot is left empty.</summary>
        public bool Uproot(int plot, out string reason)
        {
            reason = CanUproot(plot);
            if (reason != null) return false;
            State.FarmPlots[plot].Planted = false;
            State.FarmPlots[plot].Grown = 0;
            State.FarmPlots[plot].Composted = false; // dug in with the roots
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
            if (last != null && CanPlantNow(plot, last.Id)) return last;
            NodeDef best = null;
            if (FarmSkill != null)
                foreach (var n in FarmSkill.Nodes)
                    if (CanPlantNow(plot, n.Id) && (best == null || n.LevelRequired > best.LevelRequired)) best = n;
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

        /// <summary>Harvest a ripe plot by hand: the crop, XP and proficiency. Your plot is left empty for you to plant
        /// again; a farmhand's is replanted by them.</summary>
        public bool Harvest(int plot, out string reason)
        {
            reason = CanHarvest(plot);
            if (reason != null) return false;
            var crop = PlotCrop(plot);
            double head = HarvestPlot(plot, false);
            if (crop.Perennial) { State.FarmPlots[plot].Grown = head; UseCompost(State.FarmPlots[plot]); } // a tree fruits again
            else if (FarmhandAt(plot) < 0 || !Replant(plot, head)) State.FarmPlots[plot].Planted = false;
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

        /// <summary>A farmhand replants the plot with its last crop, starting <paramref name="grown"/> seconds in (a tree
        /// just harvested needs no new sapling). False (and the plot left empty) without a seed or the crop's level.</summary>
        bool Replant(int plot, double grown)
        {
            var p = State.FarmPlots[plot];
            var crop = PlotCrop(plot);
            if (crop != null && crop.Perennial && p.Planted)
            {
                p.Grown = grown;
                UseCompost(p);
                return true;
            }
            if (CropOpen(crop) && crop.PlotTier == GameRules.FarmPlotTier(plot) && State.Bank.TryRemove(crop.Seed, 1))
            {
                p.Planted = true;
                p.Grown = grown;
                UseCompost(p);
                return true;
            }
            p.Planted = false;
            p.Grown = 0;
            p.Composted = false;
            return false;
        }

        /// <summary>One harvest: the crop (doubled on a proficiency proc), XP, proficiency. Returns the
        /// seconds a farmhand's replanted plot starts on (the Farmer's Gloves give it a head start).</summary>
        double HarvestPlot(int plot, bool farmhand)
        {
            var node = PlotCrop(plot);
            var info = new ActionCompletedInfo { SkillId = node.SkillId, NodeId = node.Id, Xp = node.Xp, Farmhand = farmhand, Plot = plot };
            double grow = ActionSeconds(node);
            info.Extra = RollExtra(node, Rng);
            RollDrops(node.Outputs, (1 + info.Extra) * Yield(node), info.Gained);
            var p = State.FarmPlots[plot];
            double water = WellHarvestBonus(node); // Arcana: a watered crop comes in bigger (rolled on what it gave, before compost)
            if (water > 0) MoreCrop(node, info, water);
            if (p.Composted) CompostBonus(node, info);
            p.Composted = false; // used up by this harvest
            OmenOfPlenty(node, info); // Divination: all of it again
            CountAction(node, info.Doubled, false);
            AddXp(node.SkillId, node.Xp, XpCharges.Totem); // a harvest spends a totem charge, not a potion dose
            SpendTotem(TotemKind.Skilling);
            AddProficiencyXp(node.SkillId, node.Id, node.ProficiencyXpPerAction);
            if (ActionCompleted != null) ActionCompleted(info);
            return grow * Gloves.Value(Content, State, node.SkillId, GlovePerk.Regrow);
        }

        /// <summary>A composted harvest: GameRules.CompostBonus more of each crop it gave (the fraction rolled).</summary>
        void CompostBonus(NodeDef node, ActionCompletedInfo info)
        {
            info.Composted = true;
            MoreCrop(node, info, GameRules.CompostBonus);
        }

        /// <summary>share more of each crop the harvest gave (the fraction rolled).</summary>
        void MoreCrop(NodeDef node, ActionCompletedInfo info, double share)
        {
            int n = info.Gained.Count;
            for (int i = 0; i < n; i++)
            {
                var g = info.Gained[i];
                bool crop = false;
                foreach (var d in node.Outputs) if (d.ItemId == g.ItemId) crop = true;
                if (!crop) continue;
                double more = g.Count * share;
                long whole = (long)Math.Floor(more);
                if (Rng.NextDouble() < more - whole) whole++;
                if (whole <= 0) continue;
                GainItem(g.ItemId, whole);
                info.Gained.Add(new ItemStack(g.ItemId, whole));
            }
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
            // Arcana's wells: growing plots drink and grow faster while there's water (Game.Wells.cs).
            var perTier = new int[3];
            for (int i = 0; i < PlotCount; i++)
                if (PlotPlanted(i) && !PlotRipe(i)) perTier[Math.Min(2, Math.Max(0, PlotCrop(i).PlotTier))]++;
            var watered = WaterPlots(dt, perTier);
            // Farmhands work the last open plots (FarmhandAt), worked out once for the whole field.
            int hired = Boosts(skill.Id).Hired, open = PlotsOpen, seen = 0;
            for (int i = 0; i < PlotCount; i++)
            {
                if (!PlotUnlocked(i)) continue;
                seen++;
                var p = State.FarmPlots[i];
                bool hand = open - seen < hired; // open plots after this one
                var crop = p.CropId != null ? skill.Node(p.CropId) : null;
                bool planted = p.Planted && crop != null;
                if (!planted && (!hand || p.CropId == null || !Replant(i, 0))) continue;
                growing = true;
                double grow = ActionSeconds(crop), t = p.Grown + watered[Math.Min(2, Math.Max(0, crop.PlotTier))];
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
                    grow = ActionSeconds(crop); // proficiency may have made it quicker
                }
                if (p.Planted) p.Grown = Math.Min(grow, t);
            }
            // "Time trained" for Farming is the time its field has been growing, and the pet rolls on that time once,
            // however many plots grow, but not twice while you do a farm chore (the action counts and rolls it). Wish orbs
            // come from what you're doing, not from the field.
            var working = current as SkillAction;
            if (growing && (working == null || working.Skill != skill))
            {
                State.Stats.Add(Stat.SkillSeconds(skill.Id), dt);
                RollPet(skill.Id, dt);
            }
        }

        /// <summary>Safety net: harvests one plot may make in a single tick.</summary>
        const int MaxHarvestsPerTick = 100000;
    }
}
