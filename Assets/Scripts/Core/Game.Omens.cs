using System;
using System.Collections.Generic;

namespace Lemrov
{
    // Divination (Omens.cs): the surge that moves from one energy to the next, and the omens readings charge.
    public sealed partial class Game
    {
        /// <summary>The surge moved on to the next energy.</summary>
        public event Action SurgeChanged;
        /// <summary>An omen's readings, uses, or hold changed.</summary>
        public event Action OmensChanged;
        /// <summary>An omen's last reading is done: it waits to come true.</summary>
        public event Action<NodeDef> OmenCharged;
        /// <summary>An omen came true: which, and what it did ("9 more Rubies").</summary>
        public event Action<NodeDef, string> OmenCameTrue;

        // ---------------- The surge ----------------

        /// <summary>What the surge adds to a wisp now (0.5 = 50% more energy), or 0.</summary>
        public double SurgeBonus(NodeDef node)
        {
            string e = Surge.EnergyOf(node);
            return e != null && e == State.SurgeEnergy ? SurgePower : 0;
        }

        /// <summary>How much more the surging energy gives you (the Diviner's Gloves add to it).</summary>
        public double SurgePower { get { return GameRules.SurgeBonus + Gloves.Value(Content, State, Omens.SkillId, GlovePerk.Surging); } }

        /// <summary>Seconds until this energy surges (0: it does now); infinity if it takes no turn at your level.</summary>
        public double SurgeIn(string energy)
        {
            if (energy == State.SurgeEnergy) return 0;
            if (!Surge.Joins(Content, State, energy)) return double.PositiveInfinity;
            double t = State.SurgeLeft;
            for (string e = Surge.Next(Content, State, State.SurgeEnergy); e != energy; e = Surge.Next(Content, State, e)) t += GameRules.SurgeSeconds;
            return t;
        }

        /// <summary>Tick or untick "Follow the surge": ticked, you move to your best wisp of the surging energy, now and at each change.</summary>
        public void SetFollowSurge(bool on)
        {
            if (State.FollowSurge == on) return;
            State.FollowSurge = on;
            FollowSurge();
            if (OmensChanged != null) OmensChanged();
        }

        /// <summary>The best wisp of an energy you can draw now, or null.</summary>
        public NodeDef BestWisp(string energy)
        {
            NodeDef best = null;
            foreach (var n in Content.Skill(Omens.SkillId).Nodes)
                if (Surge.EnergyOf(n) == energy && Ranks.NodeOpen(Content, State, n) && (best == null || n.LevelRequired > best.LevelRequired)) best = n;
            return best;
        }

        /// <summary>Move to the surging energy's best wisp, if you're drawing one by hand (not from the queue) and follow the surge.</summary>
        void FollowSurge()
        {
            var sa = current as SkillAction;
            if (!State.FollowSurge || State.QueueActive != null || sa == null || Surge.EnergyOf(sa.Node) == null || Surge.EnergyOf(sa.Node) == State.SurgeEnergy) return;
            var best = BestWisp(State.SurgeEnergy);
            string why;
            if (best != null) StartSkill(Omens.SkillId, best.Id, out why);
        }

        /// <summary>The surge's clock ran for dt (Tick stops at each change, so never past one).</summary>
        void TickSurge(double dt)
        {
            State.SurgeLeft -= dt;
            if (State.SurgeLeft > 1e-9) return;
            State.SurgeEnergy = Surge.Next(Content, State, State.SurgeEnergy);
            State.SurgeLeft = GameRules.SurgeSeconds;
            InvalidateStats(); // another energy gives more now
            FollowSurge();
            if (SurgeChanged != null) SurgeChanged();
        }

        // ---------------- Charging omens ----------------

        /// <summary>Readings done towards an omen (0 while it waits).</summary>
        public int OmenReadings(NodeDef node)
        {
            int n;
            return node != null && State.OmenReadings.TryGetValue(node.Id, out n) ? n : 0;
        }

        /// <summary>Uses left on an omen that waits or is coming true; 0 if it isn't charged.</summary>
        public int OmenUsesLeft(NodeDef node)
        {
            int n;
            return node != null && State.OmenLeft.TryGetValue(node.Id, out n) ? n : 0;
        }

        /// <summary>Charged omens, in level order.</summary>
        public List<NodeDef> OmensWaiting()
        {
            var list = Omens.All(Content);
            list.RemoveAll(n => !State.OmenLeft.ContainsKey(n.Id));
            return list;
        }

        /// <summary>Null if this omen can be read now, else why not.</summary>
        public string OmenFullReason(NodeDef node)
        {
            if (node.Omen == null) return null;
            if (State.OmenLeft.ContainsKey(node.Id)) return node.Name + " is waiting to come true";
            return State.OmenLeft.Count >= Omens.MaxWaiting ? Omens.MaxWaiting + " omens are waiting already" : null;
        }

        /// <summary>Null if the node has room for another action, else why not: a full well (Arcana), or an omen that waits.</summary>
        public string FullReason(NodeDef node) { return WellFullReason(node) ?? OmenFullReason(node); }

        /// <summary>One reading done: the last one charges the omen.</summary>
        internal void ReadOmen(NodeDef node)
        {
            int n = OmenReadings(node) + 1;
            if (n < node.Omen.Readings) State.OmenReadings[node.Id] = n;
            else
            {
                State.OmenReadings.Remove(node.Id);
                State.OmenLeft[node.Id] = node.Omen.Uses;
                State.Stats.Add(Stat.OmensCharged, 1);
                if (OmenCharged != null) OmenCharged(node);
            }
            if (OmensChanged != null) OmensChanged();
        }

        /// <summary>Whether the player holds this omen back.</summary>
        public bool OmenHeld(NodeDef node) { return node != null && State.OmensHeld.Contains(node.Id); }

        /// <summary>Hold a waiting omen back, or let it come. False if it isn't waiting.</summary>
        public bool HoldOmen(string nodeId, bool hold)
        {
            if (!State.OmenLeft.ContainsKey(nodeId ?? "")) return false;
            if (hold ? !State.OmensHeld.Add(nodeId) : !State.OmensHeld.Remove(nodeId)) return true;
            if (OmensChanged != null) OmensChanged();
            return true;
        }

        // ---------------- Coming true ----------------

        /// <summary>The omen of this kind that may come true now (charged, not held back), or null.</summary>
        internal NodeDef OmenDue(OmenKind kind)
        {
            if (State.OmenLeft.Count == 0) return null; // asked on every action
            foreach (var n in Content.Skill(Omens.SkillId).Nodes)
                if (n.Omen != null && n.Omen.Kind == kind && State.OmenLeft.ContainsKey(n.Id) && !State.OmensHeld.Contains(n.Id)) return n;
            return null;
        }

        /// <summary>One use of a due omen. The first makes it come true (counted, announced); the last frees its place.</summary>
        internal void SpendOmen(NodeDef node, string did)
        {
            int left = OmenUsesLeft(node);
            bool first = left == node.Omen.Uses;
            if (left > 1) State.OmenLeft[node.Id] = left - 1; else { State.OmenLeft.Remove(node.Id); State.OmensHeld.Remove(node.Id); }
            if (first)
            {
                State.Stats.Add(Stat.OmensTrue, 1);
                if (OmenCameTrue != null) OmenCameTrue(node, did);
            }
            if (OmensChanged != null) OmensChanged();
        }

        /// <summary>Omen of the Vein: the first gem a Mining action gave is ten.</summary>
        internal void OmenOfTheVein(ActionCompletedInfo info)
        {
            var omen = OmenDue(OmenKind.Vein);
            if (omen == null) return;
            foreach (var g in info.Gained)
            {
                if (!ContentDb.IsGem(g.ItemId)) continue;
                int more = (int)omen.Omen.Power - 1;
                GainDrop(g.ItemId, more, info.Gained, Rng);
                SpendOmen(omen, more + " more " + Util.Format.Plural(Content.ItemName(g.ItemId), more));
                return;
            }
        }

        /// <summary>Omen of Plenty: this harvest gives its crop again.</summary>
        void OmenOfPlenty(NodeDef crop, ActionCompletedInfo info)
        {
            var omen = OmenDue(OmenKind.Plenty);
            if (omen == null) return;
            long before = Total(info.Gained);
            MoreCrop(crop, info, omen.Omen.Power - 1);
            long more = Total(info.Gained) - before;
            if (more > 0) SpendOmen(omen, Util.Format.Whole(more) + " more from your " + crop.Name);
        }

        static long Total(List<ItemStack> list)
        {
            long n = 0;
            foreach (var s in list) n += s.Count;
            return n;
        }

        /// <summary>Omen of the Unseen: this theft can't be caught. False without the omen, or if it couldn't be anyway.</summary>
        internal bool OmenOfTheUnseen(NodeDef mark, double chance)
        {
            if (chance >= 1 || mark.QuestId != null) return false;
            var omen = OmenDue(OmenKind.Unseen);
            if (omen == null) return false;
            SpendOmen(omen, "You can't be caught for " + omen.Omen.Uses + " thefts");
            return true;
        }

        /// <summary>Omen of the Beast: the outputs with the beast's rare find likelier, one use spent. The same list without the omen.</summary>
        internal IList<Drop> OmenOfTheBeast(NodeDef beast, IList<Drop> outputs)
        {
            var omen = beast.RareFind == null ? null : OmenDue(OmenKind.Beast);
            if (omen == null) return outputs;
            var list = new List<Drop>(outputs);
            for (int i = 0; i < list.Count; i++)
            {
                var d = list[i];
                if (d.ItemId != beast.RareFind) continue;
                d.Chance = Math.Min(1, d.Chance * omen.Omen.Power);
                list[i] = d;
            }
            SpendOmen(omen, "Rare finds are " + omen.Omen.Power + " times as likely for " + omen.Omen.Uses + " catches");
            return list;
        }

        /// <summary>Ill Omen: whether the monster that shows up now is a giant. Never in a dungeon or against a quest foe, and with nobody
        /// watching only if you'd win.</summary>
        internal NodeDef IllOmenFor(MonsterDef m, DungeonDef dungeon)
        {
            if (dungeon != null || Content.IsQuestBoss(m)) return null;
            var omen = OmenDue(OmenKind.Giant);
            return omen == null || (IsSimulating && !Omens.WouldWin(Content, State, m, omen.Omen.Health)) ? null : omen;
        }

        /// <summary>Omen of the Star: a dungeon's chest opens again.</summary>
        void OmenOfTheStar(DungeonDef d, List<Drop> chest, List<ItemStack> loot)
        {
            var omen = OmenDue(OmenKind.Star);
            if (omen == null) return;
            for (int i = 1; i < (int)omen.Omen.Power; i++) RollDrops(chest, 1, loot);
            SpendOmen(omen, "The " + d.Name + " chest opened twice");
        }

        /// <summary>Siphon: what a monster gives in energy comes half again as much when a staff brings it down.</summary>
        internal void SiphonEnergy(List<ItemStack> loot)
        {
            int n = loot.Count;
            for (int i = 0; i < n; i++)
            {
                if (!Surge.IsEnergy(loot[i].ItemId)) continue;
                double more = loot[i].Count * GameRules.SiphonBonus;
                int whole = (int)Math.Floor(more);
                if (Rng.NextDouble() < more - whole) whole++;
                if (whole > 0) GainDrop(loot[i].ItemId, whole, loot, Rng);
            }
        }
    }
}
