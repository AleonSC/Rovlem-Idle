using System;

namespace Lemrov
{
    // Arcana's wells (Wells.cs): casts fill a store; the skill it serves drinks from it while it works and is faster
    // while it holds any. Plots drink by the minute in TickPlots, other skills an action at a time in SkillAction.
    public sealed partial class Game
    {
        /// <summary>A well's store went from empty to holding some, or ran dry (UI refresh; speeds changed).</summary>
        public event Action WellsChanged;

        /// <summary>The store's amount now.</summary>
        public double WellHeld(WellDef w) { return Math.Min(w.Cap, Wells.Held(State, w)); }

        /// <summary>Null if this well can be cast now (its store has room), else why not.</summary>
        public string WellFullReason(NodeDef node)
        {
            if (node.Well == null || !Wells.Full(State, node.Well)) return null;
            return "The " + node.Well.StoreName.ToLowerInvariant() + " is full";
        }

        /// <summary>One cast landed: its store fills by PerCast (more with the Arcana gloves), up to the cap.</summary>
        internal void FillWell(NodeDef node)
        {
            var w = node.Well;
            double before = Wells.Held(State, w);
            double add = w.PerCast * (1 + Gloves.Value(Content, State, node.SkillId, GlovePerk.Wellspring));
            SetWell(w, Math.Min(w.Cap, before + add));
        }

        void SetWell(WellDef w, double v)
        {
            double before = Wells.Held(State, w);
            if (v <= 1e-9) State.Wells.Remove(w.Store);
            else State.Wells[w.Store] = v;
            if ((before > 0) != (v > 1e-9))
            {
                InvalidateStats(); // a speed well started or stopped helping
                if (WellsChanged != null) WellsChanged();
            }
        }

        /// <summary>An action of another skill landed: every speed well helping it drinks one unit.</summary>
        internal void DrinkWells(NodeDef node)
        {
            if (node.Well != null || node.QuestId != null) return;
            foreach (var n in Wells.All(Content))
            {
                var w = n.Well;
                if (!Wells.SpeedsNode(w, node)) continue;
                double held = Wells.Held(State, w);
                if (held > 0) SetWell(w, Math.Max(0, held - 1));
            }
        }

        /// <summary>
        /// The field grows for dt: each plot well holding any waters the growing plots it helps (they drink
        /// <see cref="Wells.PlotDrinkPerMinute"/> a minute each) and they grow faster for as much of dt as the store lasts.
        /// Returns, per plot tier, how many seconds of growth dt gives (dt itself when nothing is watered).
        /// </summary>
        internal double[] WaterPlots(double dt, int[] growingPerTier)
        {
            var grow = new double[growingPerTier.Length];
            for (int t = 0; t < grow.Length; t++) grow[t] = dt;
            foreach (var n in Wells.All(Content))
            {
                var w = n.Well;
                if (w.Helps != WellHelp.Plots && w.Helps != WellHelp.Trees) continue;
                double held = Wells.Held(State, w);
                if (held <= 0) continue;
                int drinkers = 0;
                for (int t = 0; t < grow.Length; t++) if (Wells.WatersTier(w, t)) drinkers += growingPerTier[t];
                if (drinkers == 0) continue;
                double need = drinkers * Wells.PlotDrinkPerMinute * dt / 60.0;
                double share = need <= held ? 1 : held / need; // part of dt the water lasts
                for (int t = 0; t < grow.Length; t++)
                    if (Wells.WatersTier(w, t)) grow[t] += dt * share * w.Bonus;
                SetWell(w, Math.Max(0, held - need));
            }
            return grow;
        }

        /// <summary>Extra share of a harvest from plot wells holding water now (0.1 = 10% more).</summary>
        internal double WellHarvestBonus(NodeDef crop)
        {
            double b = 0;
            foreach (var n in Wells.All(Content))
            {
                var w = n.Well;
                if (w.Harvest > 0 && Wells.WatersTier(w, crop.PlotTier) && Wells.Held(State, w) > 0) b += w.Harvest;
            }
            return b;
        }

        /// <summary>How fast a planted crop grows now (1 = its own pace; 1.2 = watered by a 20% well).</summary>
        public double PlotGrowthRate(NodeDef crop)
        {
            double r = 1;
            foreach (var n in Wells.All(Content))
            {
                var w = n.Well;
                if ((w.Helps == WellHelp.Plots || w.Helps == WellHelp.Trees) && Wells.WatersTier(w, crop.PlotTier) && Wells.Held(State, w) > 0) r += w.Bonus;
            }
            return r;
        }

        /// <summary>Whether any well holding some helps this plot's crop (the farm shows the plot watered).</summary>
        public bool PlotWatered(int plot)
        {
            return PlotPlanted(plot) && PlotGrowthRate(PlotCrop(plot)) > 1;
        }

        /// <summary>Seconds a full store of this well lasts at today's use: growing plots it helps, or null when it isn't
        /// drained by time (action wells). 0 when nothing drinks from it.</summary>
        public double? WellSecondsLeft(WellDef w)
        {
            if (w.Helps != WellHelp.Plots && w.Helps != WellHelp.Trees) return null;
            int drinkers = 0;
            var skill = FarmSkill;
            if (skill != null)
                for (int i = 0; i < PlotCount; i++)
                    if (PlotPlanted(i) && !PlotRipe(i) && Wells.WatersTier(w, PlotCrop(i).PlotTier)) drinkers++;
            if (drinkers == 0) return 0;
            return WellHeld(w) / (drinkers * Wells.PlotDrinkPerMinute) * 60.0;
        }
    }
}
