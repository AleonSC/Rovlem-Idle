using System;
using Lemrov.Util;

namespace Lemrov
{
    /// <summary>
    /// An optional early stop for a queue step. Every step also has a time (<see cref="QueueEntry.Minutes"/>),
    /// and ends at whichever comes first. A step also ends if its action stops on its own (out of
    /// materials, knocked out, defeated).
    /// </summary>
    public enum QueueLimit
    {
        /// <summary>No early stop: runs its full time.</summary>
        UntilStops,
        /// <summary>Or after N actions (kills in combat, runs in a dungeon).</summary>
        Actions,
        /// <summary>Or once the skill reaches level N (skills only).</summary>
        Level,
        /// <summary>Or after gaining N of an item (<see cref="QueueEntry.ItemId"/>) while the step runs.</summary>
        Gained,
        /// <summary>Or after using up (processing) N of an item.</summary>
        Used,
        /// <summary>Or once N of an item (or any gear piece, <see cref="QueueEntry.AnyGear"/>) drop.</summary>
        Found,
    }

    /// <summary>One step of the action queue: what to do, for how long, and an optional early stop.</summary>
    public sealed class QueueEntry
    {
        /// <summary>The most the queue can ever hold (all hours bought). The queue's own size is
        /// <see cref="Game.QueueCapMinutes"/>: all steps together (what's left of the running one plus every waiting one) fit in it.</summary>
        public const int MaxTotalMinutes = GameRules.QueueMaxHours * 60;

        public string Kind = ActionSave.KindSkill;
        public string SkillId;
        public string NodeId;
        public string MonsterId;
        /// <summary>Combat: clear this dungeon over and over (<see cref="MonsterId"/> is null then).</summary>
        public string DungeonId;
        /// <summary>How long the step runs, at most.</summary>
        public int Minutes;
        /// <summary>Seconds spent on it while running.</summary>
        public double Elapsed;
        public QueueLimit Limit;
        public int Amount;
        /// <summary>Actions done, or items gained / used / found, while running (for those limits).</summary>
        public double Done;
        /// <summary>The item the Gained, Used and Found limits count (<see cref="AnyGear"/>: any equipment piece).</summary>
        public string ItemId;
        /// <summary>Found: only a piece you don't own yet counts (and a step whose item you own is skipped).</summary>
        public bool OnlyNew;

        /// <summary><see cref="ItemId"/> for "any gear piece" (any equipment item).</summary>
        public const string AnyGear = "*gear";

        /// <summary>The limit counts items (gained, used or found).</summary>
        public bool CountsItems { get { return Limit == QueueLimit.Gained || Limit == QueueLimit.Used || Limit == QueueLimit.Found; } }

        /// <summary>Whether an item counts towards this step's item limit.</summary>
        public bool Matches(GameContent c, string itemId)
        {
            if (ItemId == AnyGear) { var it = c.Item(itemId); return it != null && it.Equip != null; }
            return itemId == ItemId;
        }

        public bool IsCombat { get { return Kind == ActionSave.KindCombat; } }

        /// <summary>Seconds still planned for this step.</summary>
        public double SecondsLeft { get { return Math.Max(0, Minutes * 60.0 - Elapsed); } }

        public static QueueEntry Skill(string skillId, string nodeId, int minutes, QueueLimit limit = QueueLimit.UntilStops, int amount = 0)
        {
            return new QueueEntry { SkillId = skillId, NodeId = nodeId, Minutes = minutes, Limit = limit, Amount = amount };
        }

        public static QueueEntry Combat(string monsterId, int minutes, QueueLimit limit = QueueLimit.UntilStops, int amount = 0)
        {
            return new QueueEntry { Kind = ActionSave.KindCombat, MonsterId = monsterId, Minutes = minutes, Limit = limit, Amount = amount };
        }

        public static QueueEntry Dungeon(string dungeonId, int minutes, QueueLimit limit = QueueLimit.UntilStops, int amount = 0)
        {
            return new QueueEntry { Kind = ActionSave.KindCombat, DungeonId = dungeonId, Minutes = minutes, Limit = limit, Amount = amount };
        }

        /// <summary>"+ Queue" from a dungeon's card: 1 hour or 5 runs.</summary>
        public static QueueEntry DefaultFor(DungeonDef dungeon) { return Dungeon(dungeon.Id, 60, QueueLimit.Actions, 5); }

        /// <summary>What one of its actions is called: "action", "kill" or "run".</summary>
        public string Unit { get { return DungeonId != null ? "run" : IsCombat ? "kill" : "action"; } }

        /// <summary>The count a new "N actions" goal starts on.</summary>
        public int DefaultCount { get { return DungeonId != null ? 5 : IsCombat ? 50 : 100; } }

        /// <summary>"+ Queue" from a node card: 1 hour (processing also stops when out of materials).</summary>
        public static QueueEntry DefaultFor(NodeDef node) { return Skill(node.SkillId, node.Id, 60); }

        /// <summary>"+ Queue" for a round of Husbandry's pens (Game.StartRound): ends by itself once every animal is maxed.</summary>
        public static QueueEntry PenRound(string skillId) { return Skill(skillId, Game.PenRoundId, 60); }

        /// <summary>A round of the pens, not a node.</summary>
        public bool IsPenRound { get { return !IsCombat && NodeId == Game.PenRoundId; } }

        /// <summary>"+ Queue" from a monster card: 1 hour or 50 kills.</summary>
        public static QueueEntry DefaultFor(MonsterDef monster) { return Combat(monster.Id, 60, QueueLimit.Actions, 50); }

        /// <summary>Next kind of early stop, with a sensible starting amount. Combat has no level stop.</summary>
        public void CycleLimit(GameState s)
        {
            switch (Limit)
            {
                case QueueLimit.UntilStops: Limit = QueueLimit.Actions; Amount = DefaultCount; break;
                case QueueLimit.Actions:
                    if (IsCombat) { Limit = QueueLimit.UntilStops; Amount = 0; }
                    else { Limit = QueueLimit.Level; Amount = Math.Min(XpTable.MaxLevel, s.Level(SkillId) + 5); }
                    break;
                default: Limit = QueueLimit.UntilStops; Amount = 0; break;
            }
        }

        public const int MaxAmount = 100000;

        /// <summary>Change the early-stop amount by one step (counts: 10, or 50 from 100 up, 500 from 1000 up; levels,
        /// finds and dungeon runs: 1), clamped.</summary>
        public void StepAmount(int dir)
        {
            if (Limit == QueueLimit.UntilStops || dir == 0) return;
            if (Limit == QueueLimit.Found && OnlyNew) { Amount = 1; return; }
            bool ones = Limit == QueueLimit.Level || Limit == QueueLimit.Found || (Limit == QueueLimit.Actions && DungeonId != null);
            int up = dir > 0 ? Amount : Amount - 1;
            int step = ones ? 1 : up >= 1000 ? 500 : up >= 100 ? 50 : 10;
            SetAmount(Amount + Math.Sign(dir) * step);
            if (!ones) Amount = Math.Max(10, Amount > step ? Amount / step * step : Amount); // on the grid, 10 at least
        }

        /// <summary>Set the early-stop amount, clamped to what the limit allows.</summary>
        public void SetAmount(int amount)
        {
            if (Limit == QueueLimit.UntilStops) return;
            int min = Limit == QueueLimit.Level ? 2 : 1;
            int max = Limit == QueueLimit.Level ? XpTable.MaxLevel : Limit == QueueLimit.Found ? 1000 : MaxAmount;
            Amount = Math.Max(min, Math.Min(max, amount));
        }

        /// <summary>Time steps: 15 minutes under an hour, then whole hours.</summary>
        public static int MinuteStep(int minutes, int dir) { return dir > 0 ? (minutes < 60 ? 15 : 60) : (minutes <= 60 ? 15 : 60); }

        public QueueEntry Copy()
        {
            return new QueueEntry { Kind = Kind, SkillId = SkillId, NodeId = NodeId, MonsterId = MonsterId, DungeonId = DungeonId, Minutes = Minutes, Elapsed = Elapsed, Limit = Limit, Amount = Amount, Done = Done, ItemId = ItemId, OnlyNew = OnlyNew };
        }

        public string What(GameContent c)
        {
            if (DungeonId != null) { var d = c.Dungeon(DungeonId); return "Clear the " + (d != null ? d.Name : DungeonId); }
            if (IsCombat) { var m = c.Monster(MonsterId); return "Fight " + (m != null ? m.Name : MonsterId); }
            var s = c.Skill(SkillId);
            if (IsPenRound) return (s != null ? s.Name : SkillId) + ": Tend every animal";
            var n = s != null ? s.Node(NodeId) : null;
            return (s != null ? s.Name : SkillId) + ": " + (n != null ? n.Name : NodeId);
        }

        /// <summary>"1h", "1h or 50 kills", "30m or level 20", "2h or 200 Iron Bar gained".</summary>
        public string LimitText(GameContent c = null) { return Format.Minutes(Minutes) + StopText(c); }

        /// <summary>The early stop: "", " or 50 kills", " or level 20".</summary>
        public string StopText(GameContent c = null)
        {
            string goal = GoalText(c);
            return goal == null ? "" : " or " + goal;
        }

        /// <summary>The goal in a few words: "50 kills", "level 20", "200 Iron Bar gained", "400 Iron Ore used",
        /// "Iron Sword found", "a new gear piece found"; null for time only.</summary>
        public string GoalText(GameContent c)
        {
            switch (Limit)
            {
                case QueueLimit.Actions: return Amount + " " + Format.Plural(Unit, Amount);
                case QueueLimit.Level: return "level " + Amount;
                case QueueLimit.Gained: return Amount + " " + ItemName(c) + " gained";
                case QueueLimit.Used: return Amount + " " + ItemName(c) + " used";
                case QueueLimit.Found:
                    string what = ItemId == AnyGear ? (OnlyNew ? "new gear piece" : "gear piece") : (OnlyNew ? "new " : "") + ItemName(c);
                    return (Amount == 1 ? (ItemId == AnyGear || OnlyNew ? "a " : "") : Amount + " × ") + what + " found";
                default: return null;
            }
        }

        /// <summary>The counted item's name ("any gear" for <see cref="AnyGear"/>).</summary>
        public string ItemName(GameContent c)
        {
            if (ItemId == AnyGear) return "gear";
            var it = c != null && ItemId != null ? c.Item(ItemId) : null;
            return it != null ? it.Name : ItemId ?? "?";
        }

        /// <summary>0..1: time spent, or nearer the early stop if that is further along.</summary>
        public double Progress(GameState s)
        {
            double p = Minutes <= 0 ? 1 : Math.Min(1, Elapsed / (Minutes * 60.0));
            switch (Limit)
            {
                case QueueLimit.Actions: case QueueLimit.Gained: case QueueLimit.Used: case QueueLimit.Found:
                    return Math.Max(p, Amount <= 0 ? 1 : Math.Min(1, Done / Amount));
                case QueueLimit.Level: return Math.Max(p, Math.Min(1, XpOrZero(s) / Math.Max(1, XpTable.XpForLevel(Amount))));
                default: return p;
            }
        }

        double XpOrZero(GameState s) { return SkillId != null ? s.Skill(SkillId).Xp : 0; }

        public bool Reached(GameState s)
        {
            if (Elapsed >= Minutes * 60.0) return true;
            switch (Limit)
            {
                case QueueLimit.Actions: case QueueLimit.Gained: case QueueLimit.Used: case QueueLimit.Found: return Done >= Amount;
                case QueueLimit.Level: return !IsCombat && s.Level(SkillId) >= Amount;
                default: return false;
            }
        }
    }
}
