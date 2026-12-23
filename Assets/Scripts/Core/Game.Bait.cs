using System;

namespace Lemrov
{
    public sealed partial class Game
    {
        // ---------------- Hunter's bait (Bait.cs) ----------------

        /// <summary>Raised when a beast's bait is ticked or unticked.</summary>
        public event Action BaitChanged;

        /// <summary>Whether the player ticked this beast's bait.</summary>
        public bool BaitOn(NodeDef node) { return node != null && node.Bait != null && State.BaitOn.Contains(node.Id); }

        /// <summary>Catches left on the bait in this beast's trap (0: none set out).</summary>
        public int BaitLeft(NodeDef node)
        {
            int n;
            return node != null && State.BaitLeft.TryGetValue(node.Id, out n) ? n : 0;
        }

        /// <summary>Bait is in the trap and ticked: the catch running now is quicker.</summary>
        internal bool BaitSet(NodeDef node) { return BaitOn(node) && BaitLeft(node) > 0; }

        /// <summary>Your next catch of this beast would be quicker: its bait is ticked and in the trap or the bank.</summary>
        public bool Baited(NodeDef node) { return BaitOn(node) && (BaitLeft(node) > 0 || State.Bank.Has(node.Bait)); }

        /// <summary>Tick or untick a beast's bait. False if it isn't a beast that takes any.</summary>
        public bool SetBait(string nodeId, bool on)
        {
            var skill = Content.Skill(Bait.SkillId);
            var node = skill == null ? null : skill.Node(nodeId);
            if (node == null || node.Bait == null) return false;
            if (on ? !State.BaitOn.Add(nodeId) : !State.BaitOn.Remove(nodeId)) return true;
            var hunting = CurrentAction as SkillAction;
            if (on && hunting != null && hunting.Node == node) SetOutBait(node);
            if (BaitChanged != null) BaitChanged();
            return true;
        }

        /// <summary>Put a fresh bait in the trap if the last one is used up, it's ticked and the bank holds some. Only when a
        /// hunt starts, after each of your catches and when the box is ticked, so long and short ticks agree.</summary>
        internal void SetOutBait(NodeDef node)
        {
            if (!BaitOn(node) || BaitLeft(node) > 0 || !State.Bank.TryRemove(node.Bait, 1)) return;
            State.BaitLeft[node.Id] = GameRules.BaitCatches;
            State.Stats.Add(Stat.BaitUsed, 1);
        }

        /// <summary>One of your catches came in quicker for the bait: it lasts one less.</summary>
        internal void SpendBait(NodeDef node)
        {
            int left = BaitLeft(node) - 1;
            if (left > 0) State.BaitLeft[node.Id] = left; else State.BaitLeft.Remove(node.Id);
            State.Stats.Add(Stat.BaitedCatches, 1);
        }

        /// <summary>Whether a ticked beast takes this item (Sell all keeps it).</summary>
        public bool IsBaitInUse(string itemId)
        {
            var skill = State.BaitOn.Count == 0 ? null : Content.Skill(Bait.SkillId);
            if (skill == null) return false;
            foreach (var id in State.BaitOn)
            {
                var n = skill.Node(id);
                if (n != null && n.Bait == itemId) return true;
            }
            return false;
        }

        /// <summary>How fast you work a node next to a plain hired worker: 1, or more with bait in the trap.</summary>
        static double OwnPace(bool baited) { return baited ? 1 / (1 - GameRules.BaitCut) : 1; }

        /// <summary>Seconds per action of the whole crew, as <see cref="ActionSeconds(NodeDef)"/>, with your bait helping your
        /// own catches (hired trappers don't use it).</summary>
        public double CrewSeconds(NodeDef node) { return CrewSeconds(node, Baited(node)); }

        internal double CrewSeconds(NodeDef node, bool baited)
        {
            double all = ActionSeconds(node);
            if (!baited) return all;
            double power = Crewed(node) ? Boosts(node.SkillId).WorkerPower : 1;
            return all * power / (power - 1 + OwnPace(true));
        }
    }
}
