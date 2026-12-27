namespace Lemrov
{
    /// <summary>
    /// What a node waits for: its quest, its skill's level and, where it has one, Construction's shack or the map.
    /// Nothing else gates a skill: there are no ranks and nothing to buy first. Only needs content and state, so the UI,
    /// wiki, foremen and dailies share it with Game.
    /// </summary>
    public static class NodeLocks
    {
        /// <summary>Null if the node is open, else why not.</summary>
        public static string Lock(GameContent c, GameState s, NodeDef node)
        {
            string why;
            Check(c, s, node, true, out why);
            return why;
        }

        /// <summary>True if the node is open (<see cref="Lock"/> is null), without building a reason.</summary>
        public static bool Open(GameContent c, GameState s, NodeDef node)
        {
            string why;
            return Check(c, s, node, false, out why);
        }

        /// <summary>The rules behind Lock and Open. explain false leaves reason null (nothing is built).</summary>
        static bool Check(GameContent c, GameState s, NodeDef node, bool explain, out string reason)
        {
            reason = null;
            var sk = c.Skill(node.SkillId);
            if (sk == null) { if (explain) reason = "Unknown skill"; return false; }
            if (!Quests.NodeOpen(s, node))
            {
                if (explain)
                {
                    var q = c.Quest(node.RequiresQuest);
                    reason = "Finish the quest " + (q != null ? q.Name : node.RequiresQuest) + " first";
                }
                return false;
            }
            if (s.Level(sk.Id) < node.LevelRequired) { if (explain) reason = "Requires " + sk.Name + " level " + node.LevelRequired; return false; }
            if (!Shack.CheckLock(c, s, node, explain, out reason)) return false;
            return Cartography.CheckLock(c, s, node, explain, out reason);
        }
    }
}
