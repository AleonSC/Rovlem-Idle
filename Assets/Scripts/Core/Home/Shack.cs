namespace Lemrov
{
    /// <summary>
    /// How Construction is learned: exploring the Abandoned Shack, a Cartography point of interest near camp
    /// (<see cref="PoiId"/>), claims it as your house and teaches the skill. Until then every Construction recipe is
    /// locked and the Home button is shut. The shack starts in ruins: Construction's first recipes are four one-time
    /// repairs (<see cref="NodeDef.Repair"/> 1..<see cref="RepairCount"/>, done in order). Materials (planks) can be
    /// made meanwhile; furniture opens, and the shack becomes the Hall, once all four are done.
    /// </summary>
    public static class Shack
    {
        public const string PoiId = "poi_abandoned_shack";
        public const int RepairCount = 4;

        /// <summary>The repair recipes in order (node ids; Repair = index + 1).</summary>
        public static readonly string[] RepairIds = { "repair_floor", "repair_walls", "repair_roof", "repair_door" };

        /// <summary>The shack is claimed: Construction is learned and the Home button opens.</summary>
        public static bool Learned(GameState s) { return s.PoisExplored.Contains(PoiId); }

        /// <summary>All repairs done: the shack is the Hall, furniture can be built and placed.</summary>
        public static bool Repaired(GameState s) { return s.ShackRepairs >= RepairCount; }

        /// <summary>What a locked Construction recipe says before the shack is found.</summary>
        public const string NotLearned = "Explore the Abandoned Shack on the Cartography map to learn Construction";

        /// <summary>The Construction rules behind <see cref="Ranks.NodeLock"/>: true when open. explain false leaves reason null.</summary>
        internal static bool CheckLock(GameContent c, GameState s, NodeDef node, bool explain, out string reason)
        {
            reason = null;
            if (node.SkillId != Home.SkillId) return true;
            if (!Learned(s)) { if (explain) reason = NotLearned; return false; }
            if (node.Repair > 0)
            {
                if (s.ShackRepairs >= node.Repair) { if (explain) reason = "Already repaired"; return false; }
                if (s.ShackRepairs < node.Repair - 1) { if (explain) reason = "Do the repair before it first"; return false; }
                return true;
            }
            if (!Repaired(s) && MakesFurniture(c, node))
            {
                if (explain) reason = "Repair the shack first (" + s.ShackRepairs + "/" + RepairCount + ")";
                return false;
            }
            return true;
        }

        static bool MakesFurniture(GameContent c, NodeDef node)
        {
            if (node.Outputs.Count == 0) return false;
            var it = c.Item(node.Outputs[0].ItemId);
            return it != null && it.Furniture != null;
        }

        /// <summary>The room backdrop stage while in ruins: 0..RepairCount-1, or -1 once repaired (the Hall's own).</summary>
        public static int Stage(GameState s) { return Repaired(s) ? -1 : s.ShackRepairs; }
    }
}
