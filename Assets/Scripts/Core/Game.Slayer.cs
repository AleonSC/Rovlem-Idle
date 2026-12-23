using System;
using System.Collections.Generic;
using Lemrov.Util;

namespace Lemrov
{
    /// <summary>
    /// Slayer (<see cref="SlayerState"/>, <see cref="Slayer"/>): a poster names what to defeat; kills it wants give Slayer XP,
    /// and finishing it pays points. The next poster starts by itself, and a hunt started from the Slayer page follows it.
    /// </summary>
    public sealed partial class Game
    {
        /// <summary>Slayer's rolls (posters, its pet) come from their own stream, so adding it moved no other roll.</summary>
        public readonly IRng SlayerRng;

        /// <summary>The board, the task or the points changed (UI refresh). Not raised while catching up offline.</summary>
        public event Action SlayerChanged;
        /// <summary>A task was finished: which, and the points it paid.</summary>
        public event Action<SlayerTask, int> SlayerTaskDone;

        void RaiseSlayerChanged() { InvalidateStats(); if (!IsSimulating && SlayerChanged != null) SlayerChanged(); }

        /// <summary>Post what's missing: the first task and a full board, once there is something to hunt.</summary>
        internal void SlayerCheck()
        {
            var st = State.Slayer;
            bool had = st.Current != null;
            int posters = st.Board.Count;
            if (!had)
            {
                var pool = Slayer.Targets(Content, State);
                if (pool.Count == 0) return;
                // The toughest you're a match for (the pool is toughest first), else the easiest there is.
                int level = CombatStyle.Level(State);
                string first = pool.Find(id => Slayer.LevelOf(Content, id) <= level) ?? pool[pool.Count - 1];
                st.Current = NewTask(first);
                st.Board.RemoveAll(t => t.TargetId == first);
            }
            FillBoard();
            if (!had || st.Board.Count != posters) RaiseSlayerChanged();
        }

        /// <summary>A poster for a target: its usual size, give or take a fifth, a round number.</summary>
        SlayerTask NewTask(string targetId)
        {
            var d = Content.Dungeon(targetId);
            double size = (d != null ? d.TaskRuns : Content.Monster(targetId).TaskKills)
                * (1 + GameRules.SlayerAmountSpread * (2 * SlayerRng.NextDouble() - 1));
            int amount = d != null ? (int)Math.Max(1, Math.Round(size)) : (int)Math.Max(10, Math.Round(size / 10) * 10);
            return new SlayerTask { MonsterId = d == null ? targetId : null, DungeonId = d != null ? targetId : null, Amount = amount, Why = SlayerReasons.Roll(targetId, d != null, SlayerRng) };
        }

        /// <summary>Random posters on the empty places, never the current target nor one already up. If none on the board is at
        /// or below your combat level, the last one drawn makes way for one that is.</summary>
        void FillBoard()
        {
            var st = State.Slayer;
            var pool = Slayer.Targets(Content, State);
            pool.RemoveAll(id => (st.Current != null && st.Current.TargetId == id) || st.Board.Exists(t => t.TargetId == id));
            bool drew = false;
            while (st.Board.Count < GameRules.SlayerPosters && pool.Count > 0)
            {
                int k = SlayerRng.Range(0, pool.Count - 1);
                st.Board.Add(NewTask(pool[k]));
                pool.RemoveAt(k);
                drew = true;
            }
            int level = CombatStyle.Level(State);
            if (!drew || st.Board.Exists(t => Slayer.LevelOf(Content, t.TargetId) <= level)) return;
            string fair = pool.Find(id => Slayer.LevelOf(Content, id) <= level);
            if (fair != null) st.Board[st.Board.Count - 1] = NewTask(fair);
        }

        // ---------------- Kills (CombatAction.Killed) ----------------

        /// <summary>An attack on what the poster wants: time and actions for Slayer, and a chance at its pet.</summary>
        internal void SlayerSwing(MonsterDef m, DungeonDef d, double seconds)
        {
            if (!Slayer.Wants(State, m.Id, d)) return;
            State.Stats.Add(Stat.SkillActions(SkillIds.Slayer), 1);
            State.Stats.Add(Stat.SkillSeconds(SkillIds.Slayer), seconds);
            RollPet(SkillIds.Slayer, seconds, SlayerRng);
        }

        /// <summary>A kill: when the poster wants it, Slayer XP and one more on a monster task.</summary>
        internal void SlayerKill(MonsterDef m, DungeonDef d)
        {
            if (!Slayer.Wants(State, m.Id, d)) return;
            State.Stats.Add(Stat.SlayerKills, 1);
            AddXp(SkillIds.Slayer, Slayer.XpPerKill(m));
            if (!State.Slayer.Current.IsDungeon) SlayerProgress();
        }

        /// <summary>A dungeon run done: one more on a dungeon task that wants it.</summary>
        internal void SlayerRun(DungeonDef d)
        {
            var t = State.Slayer.Current;
            if (t != null && t.DungeonId == d.Id) SlayerProgress();
        }

        void SlayerProgress()
        {
            var st = State.Slayer;
            var t = st.Current;
            t.Done++;
            if (t.Done < t.Amount) { if (!IsSimulating && SlayerChanged != null) SlayerChanged(); return; }
            int points = Slayer.Points(t);
            st.Points += points;
            State.Stats.Add(Stat.SlayerTasks, 1);
            State.Stats.Add(Stat.SlayerPoints, points);
            var next = SlayerNext();
            if (next != null) st.Board.Remove(next);
            st.Current = next;
            st.Picked = null;
            st.Board.RemoveAll(x => x.Done == 0); // a new board; posters you've started on stay up
            if (next == null) SlayerCheck(); // nothing else to hunt: the same target again
            FillBoard();
            if (SlayerTaskDone != null) SlayerTaskDone(t, points);
            RaiseSlayerChanged();
        }

        /// <summary>The poster that comes after this one: the picked one, else the first that isn't Deadly to you, else the first.</summary>
        public SlayerTask SlayerNext()
        {
            var board = State.Slayer.Board;
            if (board.Count == 0) return null;
            return board.Find(t => t.TargetId == State.Slayer.Picked)
                ?? board.Find(t => Slayer.ThreatOf(Content, State, t) != Threat.Deadly) ?? board[0];
        }

        // ---------------- Hunting ----------------

        /// <summary>Hunt what the poster wants. The fight goes on to the next poster by itself.</summary>
        public bool StartSlayer(out string reason) { return StartSlayer(0, out reason); }

        bool StartSlayer(double wait, out string reason)
        {
            SlayerCheck();
            var t = State.Slayer.Current;
            if (t == null) { reason = "Nothing to hunt yet: " + SlayerOpens(); return false; }
            return t.IsDungeon ? StartDungeon(t.DungeonId, true, wait, out reason) : StartMonster(t.MonsterId, true, wait, out reason);
        }

        /// <summary>What opens Slayer: the first area with something to hunt.</summary>
        public string SlayerOpens()
        {
            foreach (var a in Content.AreaList)
                foreach (var id in a.MonsterIds)
                    if (Content.Monster(id).TaskKills > 0) return Areas.IsOpen(State, a) ? "raise your combat level" : Areas.Requirement(a);
            return "";
        }

        /// <summary>After a kill of a hunt started from the Slayer page: go after the new poster once this one's target no
        /// longer counts. If that can't start (no ammo) or would be Deadly, the fight just goes on.</summary>
        internal void SlayerFollow(CombatAction fight)
        {
            if (!fight.ForSlayer || current != fight || State.QueueActive != null || Slayer.Wants(State, fight.Monster.Id, fight.Dungeon)) return;
            var next = State.Slayer.Current;
            if (next == null || Slayer.ThreatOf(Content, State, next) == Threat.Deadly) return;
            string why;
            StartSlayer(GameRules.MonsterRespawnSeconds, out why);
        }

        /// <summary>Whether you hunt what the poster wants right now (wherever it was started from).</summary>
        public bool OnSlayerTask
        {
            get { var f = current as CombatAction; return f != null && Slayer.Wants(State, f.Monster.Id, f.Dungeon); }
        }

        // ---------------- The board ----------------

        SlayerTask Poster(string targetId) { return targetId == null ? null : State.Slayer.Board.Find(t => t.TargetId == targetId); }

        /// <summary>Pick the poster that comes next (again: no pick). Null if done, else why not.</summary>
        public string PickPoster(string targetId)
        {
            if (Poster(targetId) == null) return "That poster is gone";
            State.Slayer.Picked = State.Slayer.Picked == targetId ? null : targetId;
            RaiseSlayerChanged();
            return null;
        }

        /// <summary>Work on this poster now instead: the current one goes up in its place, with what you've done on it.</summary>
        public string SwapPoster(string targetId)
        {
            var st = State.Slayer;
            var t = Poster(targetId);
            if (t == null || st.Current == null) return "That poster is gone";
            st.Board[st.Board.IndexOf(t)] = st.Current;
            st.Current = t;
            if (st.Picked == targetId) st.Picked = null;
            RaiseSlayerChanged();
            return null;
        }

        /// <summary>Why fresh posters can't be bought now (null: they can).</summary>
        public string CanFreshPosters()
        {
            var st = State.Slayer;
            if (st.Current == null) return "Nothing is posted yet";
            var pool = Slayer.Targets(Content, State);
            if (pool.FindAll(id => id != st.Current.TargetId).Count <= st.Board.Count) return "Nothing else to post yet: open more areas";
            if (st.Board.TrueForAll(t => t.Done > 0)) return "Every poster is one you've started on";
            return Short(GameRules.SlayerRerollPoints);
        }

        /// <summary>New posters for points (those you've started on stay up). Null if done, else why not.</summary>
        public string FreshPosters()
        {
            string why = CanFreshPosters();
            if (why != null) return why;
            SpendPoints(GameRules.SlayerRerollPoints);
            var st = State.Slayer;
            st.Board.RemoveAll(t => t.Done == 0);
            if (Poster(st.Picked) == null) st.Picked = null;
            FillBoard();
            RaiseSlayerChanged();
            return null;
        }

        /// <summary>Why this poster can't be torn down now (null: it can).</summary>
        public string CanTearDown(string targetId)
        {
            var st = State.Slayer;
            if (Poster(targetId) == null) return "That poster is gone";
            if (st.Torn.Count >= GameRules.SlayerTornMax) return GameRules.SlayerTornMax + " are torn down already: put one back up first";
            if (Slayer.Targets(Content, State).Count <= GameRules.SlayerPosters) return "Too few to hunt yet: open more areas";
            return Short(GameRules.SlayerTearPoints);
        }

        /// <summary>Tear a poster down for points: its target is never posted again, and another takes its place. Null if
        /// done, else why not.</summary>
        public string TearDown(string targetId)
        {
            string why = CanTearDown(targetId);
            if (why != null) return why;
            SpendPoints(GameRules.SlayerTearPoints);
            var st = State.Slayer;
            st.Board.Remove(Poster(targetId));
            st.Torn.Add(targetId);
            if (st.Picked == targetId) st.Picked = null;
            FillBoard();
            RaiseSlayerChanged();
            return null;
        }

        /// <summary>Let a torn-down target be posted again (free).</summary>
        public void PutBackUp(string targetId)
        {
            if (!State.Slayer.Torn.Remove(targetId)) return;
            FillBoard();
            RaiseSlayerChanged();
        }

        // ---------------- What points buy ----------------

        string Short(long points) { return State.Slayer.Points < points ? "Needs " + points + " " + Slayer.PointsName : null; }

        void SpendPoints(long points)
        {
            State.Slayer.Points -= points;
            State.Stats.Add(Stat.SlayerPointsSpent, points);
        }

        public bool OwnsSlayerCharm { get { return OwnedCount(Slayer.Charm) > 0; } }

        /// <summary>Why the charm can't be bought now (null: it can).</summary>
        public string CanBuySlayerCharm() { return OwnsSlayerCharm ? "Already yours" : Short(GameRules.SlayerCharmPoints); }

        public string BuySlayerCharm()
        {
            string why = CanBuySlayerCharm();
            if (why != null) return why;
            SpendPoints(GameRules.SlayerCharmPoints);
            GainItem(Slayer.Charm, 1);
            RaiseSlayerChanged();
            return null;
        }

        public bool OwnsSlayerOutfit { get { return OwnsCosmetic(CosmeticDef.OutfitPrefix + Slayer.HunterOutfit); } }

        /// <summary>Why the Bounty Hunter outfit can't be bought now (null: it can).</summary>
        public string CanBuySlayerOutfit() { return OwnsSlayerOutfit ? "Already yours" : Short(GameRules.SlayerOutfitPoints); }

        public string BuySlayerOutfit()
        {
            string why = CanBuySlayerOutfit();
            if (why != null) return why;
            SpendPoints(GameRules.SlayerOutfitPoints);
            UnlockCosmetic(CosmeticDef.OutfitPrefix + Slayer.HunterOutfit);
            RaiseSlayerChanged();
            return null;
        }

        /// <summary>Dev tool: add points (not counted as earned).</summary>
        public void DevGiveSlayerPoints(long n) { State.Slayer.Points += n; RaiseSlayerChanged(); }

        /// <summary>Dev tool: one kill (or run) short of finishing the current task.</summary>
        public void DevAlmostTask()
        {
            var t = State.Slayer.Current;
            if (t != null) { t.Done = t.Amount - 1; RaiseSlayerChanged(); }
        }
    }
}
