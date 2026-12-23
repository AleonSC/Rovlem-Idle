using System;
using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>Dungeon runs (<see cref="DungeonDef"/>): starting one, and the chest at the end (CombatAction walks the fights).</summary>
    public sealed partial class Game
    {
        /// <summary>A run's chest was opened: which dungeon, whether the boss fell, and what it held.</summary>
        public event Action<DungeonRun> DungeonCleared;

        /// <summary>Enter a dungeon: its runs repeat until you leave. False with why it can't be entered.</summary>
        public bool StartDungeon(string dungeonId, out string reason) { return StartDungeon(dungeonId, false, 0, out reason); }

        bool StartDungeon(string dungeonId, bool slayer, double wait, out string reason)
        {
            var d = Content.Dungeon(dungeonId);
            reason = d == null ? "Unknown dungeon " + dungeonId : Dungeons.Locked(State, d);
            return reason == null && BeginFight(Content.Monster(d.MonsterAt(0)), d, slayer, wait, out reason);
        }

        /// <summary>The last fight of a run is won (CombatAction.Killed): the chest, the counters.</summary>
        internal DungeonRun OpenChest(DungeonDef d, bool boss)
        {
            var run = new DungeonRun { Dungeon = d, Boss = boss };
            RollDrops(boss ? d.Chest : d.SmallChest, 1, run.Loot);
            OmenOfTheStar(d, boss ? d.Chest : d.SmallChest, run.Loot); // Divination: it opens twice
            State.Stats.Add(Stat.DungeonRuns(d.Id), 1);
            State.Stats.Add(Stat.DungeonRunsTotal, 1);
            return run;
        }

        internal void RaiseCleared(DungeonRun run)
        {
            if (DungeonCleared != null) DungeonCleared(run);
            var q = State.QueueActive;
            CountForQueue(q != null && q.DungeonId == run.Dungeon.Id);
        }

        /// <summary>Dev tool: open every dungeon, as if its place on the map was explored (no reward).</summary>
        public void DevOpenDungeons()
        {
            foreach (var d in Content.DungeonList) State.PoisExplored.Add(d.PoiId);
            InvalidateStats();
            SlayerCheck();
        }
    }
}
