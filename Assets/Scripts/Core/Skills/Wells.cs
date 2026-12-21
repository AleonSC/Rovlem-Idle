using System;
using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>What a well's store helps once it holds any (<see cref="WellDef.Helps"/>).</summary>
    public enum WellHelp
    {
        /// <summary>Every growing farm plot grows Bonus faster (0.2 = 20% more growth a second) and harvests give Harvest more.</summary>
        Plots,
        /// <summary>Herb planters and fruit trees (plot tiers 1 and 2) grow Bonus faster.</summary>
        Trees,
        /// <summary>The served skill's actions are Bonus faster (speed ×1 + Bonus); each one drinks a unit.</summary>
        Actions,
        /// <summary>Cartography's surveys only are Bonus faster; each one drinks a unit.</summary>
        Surveys,
    }

    /// <summary>
    /// An Arcana well (<see cref="NodeDef.Well"/>): each cast adds <see cref="PerCast"/> to a store (up to
    /// <see cref="Cap"/>, saved in <see cref="GameState.Wells"/> by <see cref="Store"/>). While the store holds any, the
    /// skill it serves works faster and drinks from it: growing plots a unit a minute each, other skills a unit an action.
    /// </summary>
    public sealed class WellDef
    {
        /// <summary>The store's id and word ("water"); one store per well.</summary>
        public string Store;
        /// <summary>The store's name ("Water store").</summary>
        public string StoreName;
        /// <summary>The skill it serves.</summary>
        public string SkillId;
        public WellHelp Helps;
        /// <summary>Speed (or growth) bonus while the store holds any: 0.2 = 20% faster.</summary>
        public double Bonus;
        /// <summary>Plots only: extra crop from a harvest while watered (0.1 = 10% more).</summary>
        public double Harvest;
        public double PerCast, Cap;
    }

    /// <summary>Arcana's wells: the stores, what they help and how fast they drain (rules in Game.Wells.cs).</summary>
    public static class Wells
    {
        public const string SkillId = "arcana";
        /// <summary>Units a growing plot drinks a minute (Plots and Trees wells).</summary>
        public const double PlotDrinkPerMinute = 1;

        /// <summary>Every well node in the content, in node order.</summary>
        public static List<NodeDef> All(GameContent c)
        {
            if (c == lastContent && lastList != null) return lastList;
            var list = new List<NodeDef>();
            foreach (var s in c.SkillList) foreach (var n in s.Nodes) if (n.Well != null) list.Add(n);
            lastContent = c;
            lastList = list;
            return list;
        }

        static GameContent lastContent;
        static List<NodeDef> lastList;

        /// <summary>The store's amount now (0 when never filled).</summary>
        public static double Held(GameState s, WellDef w)
        {
            double v;
            return w != null && s.Wells.TryGetValue(w.Store, out v) ? v : 0;
        }

        public static bool Full(GameState s, WellDef w) { return Held(s, w) >= w.Cap - 1e-9; }

        /// <summary>Whether this well helps this node (a speed well on its skill's actions; surveys only for Surveys).</summary>
        public static bool SpeedsNode(WellDef w, NodeDef node)
        {
            if (node.QuestId != null || node.Well != null || node.SkillId != w.SkillId) return false;
            if (w.Helps == WellHelp.Actions) return !node.Plot && !node.Animal;
            if (w.Helps == WellHelp.Surveys) return node.Survey != null;
            return false;
        }

        /// <summary>Whether this plot-tier crop drinks from the well and grows faster.</summary>
        public static bool WatersTier(WellDef w, int tier)
        {
            return w.Helps == WellHelp.Plots || (w.Helps == WellHelp.Trees && tier >= 1);
        }

        /// <summary>The speed bonus a node gets from wells holding any now (multiplied together; 0 = none).</summary>
        public static double SpeedBonus(GameContent c, GameState s, NodeDef node)
        {
            double m = 1;
            foreach (var n in All(c))
                if (SpeedsNode(n.Well, node) && Held(s, n.Well) > 0) m *= 1 + n.Well.Bonus;
            return m - 1;
        }

        /// <summary>What it does in words: "Crops grow 20% faster, +10% harvest".</summary>
        public static string Describe(WellDef w)
        {
            string p = Util.Format.Percent(w.Bonus);
            switch (w.Helps)
            {
                case WellHelp.Plots: return "Crops grow " + p + " faster, +" + Util.Format.Percent(w.Harvest) + " harvest";
                case WellHelp.Trees: return "Herbs and trees grow " + p + " faster";
                case WellHelp.Surveys: return "Surveys " + p + " faster";
                default: return SkillName(w.SkillId) + " " + p + " faster";
            }
        }

        /// <summary>How the store drains, in words.</summary>
        public static string DrainText(WellDef w)
        {
            if (w.Helps == WellHelp.Plots) return "each growing plot drinks " + PlotDrinkPerMinute + " " + w.Store + " a minute";
            if (w.Helps == WellHelp.Trees) return "each growing herb or tree drinks " + PlotDrinkPerMinute + " " + w.Store + " a minute";
            if (w.Helps == WellHelp.Surveys) return "each survey uses 1 " + w.Store;
            return "each " + SkillName(w.SkillId) + " action uses 1 " + w.Store;
        }

        static string SkillName(string id)
        {
            return id.Length == 0 ? id : char.ToUpperInvariant(id[0]) + id.Substring(1);
        }
    }
}
