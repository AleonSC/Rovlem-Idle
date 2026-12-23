using System;
using System.Collections.Generic;
using Lemrov.Util;

namespace Lemrov
{
    /// <summary>What a quest step asks for.</summary>
    public enum QuestStepKind
    {
        /// <summary>Read the dialogue and press the button.</summary>
        Talk,
        /// <summary>Idle a quest-only node (<see cref="QuestStep.Node"/>) for <see cref="QuestStep.Count"/> successful actions.</summary>
        Node,
        /// <summary>Hand in items from the bank.</summary>
        Bring,
        /// <summary>Defeat a one-off quest boss once.</summary>
        Boss,
        /// <summary>Pick one of <see cref="QuestStep.Choices"/>. Saved; later lines and rewards can depend on it.</summary>
        Choice,
    }

    /// <summary>Someone who speaks in quests. Portrait: Art/Quests/&lt;id&gt; (artgen.py).</summary>
    public sealed class NpcDef
    {
        public string Id { get; set; }
        public string Name { get; set; }
        /// <summary>"Ferrywoman": shown under the name.</summary>
        public string Title { get; set; }
    }

    /// <summary>One line of dialogue. <see cref="Speaker"/> is an NPC id, or <see cref="Player"/>.</summary>
    public sealed class DialogueLine
    {
        public const string Player = "you";
        public readonly string Speaker;
        public readonly string Text;
        /// <summary>Only shown when this choice was picked earlier in the quest (null: always).</summary>
        public readonly string IfChoice;

        public DialogueLine(string speaker, string text, string ifChoice = null) { Speaker = speaker; Text = text; IfChoice = ifChoice; }
    }

    public enum RequirementKind { Skill, CombatLevel, Area, Quest }

    /// <summary>Something needed to start a quest: a skill level, a combat level, an open area or a finished quest.</summary>
    public sealed class Requirement
    {
        public RequirementKind Kind;
        /// <summary>Skill, area or quest id (none for CombatLevel).</summary>
        public string Id;
        public int Level;

        public static Requirement Skill(string skillId, int level) { return new Requirement { Kind = RequirementKind.Skill, Id = skillId, Level = level }; }
        public static Requirement Combat(int level) { return new Requirement { Kind = RequirementKind.CombatLevel, Level = level }; }
        public static Requirement AreaOpen(string areaId) { return new Requirement { Kind = RequirementKind.Area, Id = areaId }; }
        public static Requirement QuestDone(string questId) { return new Requirement { Kind = RequirementKind.Quest, Id = questId }; }

        public bool Met(GameContent c, GameState s)
        {
            switch (Kind)
            {
                case RequirementKind.Skill: return s.Level(Id) >= Level;
                case RequirementKind.CombatLevel: return CombatStyle.Level(s) >= Level;
                case RequirementKind.Area: return s.Areas.Contains(Id);
                default: return Quests.IsDone(s, Id);
            }
        }

        /// <summary>"Foraging 60", "Combat level 60", "Hollow Marsh opened", "The Lantern in the Reeds done".</summary>
        public string Describe(GameContent c)
        {
            switch (Kind)
            {
                case RequirementKind.Skill: var sk = c.Skill(Id); return (sk != null ? sk.Name : Id) + " " + Level;
                case RequirementKind.CombatLevel: return "Combat level " + Level;
                case RequirementKind.Area: var a = c.Area(Id); return (a != null ? a.Name : Id) + " opened";
                default: var q = c.Quest(Id); return (q != null ? q.Name : Id) + " done";
            }
        }

        /// <summary>What you have now for levels ("54"), else null.</summary>
        public string Have(GameState s)
        {
            if (Kind == RequirementKind.Skill) return s.Level(Id).ToString();
            if (Kind == RequirementKind.CombatLevel) return CombatStyle.Level(s).ToString();
            return null;
        }
    }

    /// <summary>What finishing a quest (or a choice in it) gives, besides Questing XP.</summary>
    public sealed class QuestReward
    {
        public long Coins;
        public readonly List<ItemStack> Items = new List<ItemStack>();
        /// <summary>A permanent speed bonus in one skill (0.05 = +5%), stacking with the shop.</summary>
        public string SpeedSkillId;
        public double Speed;
        /// <summary>A node that opens for good (<see cref="NodeDef.RequiresQuest"/> names this quest).</summary>
        public string NodeId;
        public string NodeSkillId;

        public bool IsEmpty { get { return Coins == 0 && Items.Count == 0 && SpeedSkillId == null && NodeId == null; } }

        /// <summary>One line per thing given: "5,000 coins", "Lamplighter's Lantern", "+5% Foraging speed for good".</summary>
        public List<string> Describe(GameContent c)
        {
            var texts = new List<string>();
            foreach (var l in Lines(c)) texts.Add(l.Text);
            return texts;
        }

        /// <summary>The lines of <see cref="Describe"/>, each with what it gives (for its icon).</summary>
        public List<QuestRewardLine> Lines(GameContent c)
        {
            var lines = new List<QuestRewardLine>();
            if (Coins > 0) lines.Add(new QuestRewardLine { Text = Format.Whole(Coins) + " coins", ItemId = ItemIds.Coins });
            foreach (var i in Items)
                lines.Add(new QuestRewardLine { Text = (i.Count > 1 ? Format.Whole(i.Count) + " × " : "") + c.ItemName(i.ItemId), ItemId = i.ItemId });
            if (SpeedSkillId != null)
            {
                var sk = c.Skill(SpeedSkillId);
                lines.Add(new QuestRewardLine { Text = "+" + Format.Percent(Speed) + " " + (sk != null ? sk.Name : SpeedSkillId) + " speed for good", SkillId = SpeedSkillId });
            }
            if (NodeId != null)
            {
                var n = c.Node(NodeSkillId, NodeId);
                var sk = c.Skill(NodeSkillId);
                lines.Add(new QuestRewardLine { Text = "New " + (sk != null ? sk.Name : NodeSkillId) + " node: " + (n != null ? n.Name : NodeId), Node = n });
            }
            return lines;
        }
    }

    /// <summary>One thing a quest gives: its text and the item (coins too), skill or node it is about (the other two null).</summary>
    public sealed class QuestRewardLine
    {
        public string Text, ItemId, SkillId;
        public NodeDef Node;
    }

    /// <summary>One answer to a <see cref="QuestStepKind.Choice"/> step.</summary>
    public sealed class QuestChoice
    {
        public string Id;
        /// <summary>The button: "Shatter the lantern".</summary>
        public string Label;
        /// <summary>What it means, shown before picking (the trade-off).</summary>
        public string Hint;
        /// <summary>The journal line once picked.</summary>
        public string Journal;
        public readonly QuestReward Reward = new QuestReward();
    }

    public sealed class QuestStep
    {
        public string Id;
        public QuestStepKind Kind;
        /// <summary>The objective: "Wade the Hollow Reeds".</summary>
        public string Objective;
        /// <summary>The story so far, added to the journal once the step is done.</summary>
        public string Journal;
        /// <summary>Said when the step begins (Talk and Choice: before the button).</summary>
        public readonly List<DialogueLine> Lines = new List<DialogueLine>();
        /// <summary>Talk steps: the button ("I'll find him").</summary>
        public string Button;
        /// <summary>Node steps: the quest-only node (in its skill's <see cref="SkillDef.QuestNodes"/>) and how many successful actions.</summary>
        public NodeDef Node;
        public int Count;
        /// <summary>Bring steps: what to hand in.</summary>
        public readonly List<ItemStack> Items = new List<ItemStack>();
        /// <summary>Boss steps: the one-off foe (<see cref="GameContent.AddQuestBoss"/>).</summary>
        public MonsterDef Boss;
        public readonly List<QuestChoice> Choices = new List<QuestChoice>();
        /// <summary>A quest key item you now carry (journal only, not a bank item): "Tobin's Lantern".</summary>
        public string KeyItem;
        /// <summary>Questing XP for finishing the step.</summary>
        public double Xp;

        /// <summary>The statistic that counts a Node or Boss step's progress; null for the others.</summary>
        public string StatKey
        {
            get
            {
                if (Kind == QuestStepKind.Node) return Stat.NodeActions(Node.Id);
                if (Kind == QuestStepKind.Boss) return Stat.Kills(Boss.Id);
                return null;
            }
        }

        /// <summary>How many it takes: Node actions, 1 boss kill, else 1.</summary>
        public int Goal { get { return Kind == QuestStepKind.Node ? Count : 1; } }
    }

    /// <summary>A story quest: a chain of steps told through dialogue, with requirements to start and a payoff.</summary>
    public sealed class QuestDef
    {
        public string Id;
        public string Name;
        /// <summary>NPC id of who gives it.</summary>
        public string Giver;
        /// <summary>Where it happens (an area id).</summary>
        public string AreaId;
        /// <summary>The hook, shown before starting.</summary>
        public string Summary;
        public readonly List<Requirement> Requires = new List<Requirement>();
        public readonly List<QuestStep> Steps = new List<QuestStep>();
        /// <summary>Questing XP for finishing the quest (on top of each step's).</summary>
        public double Xp;
        /// <summary>Questing proficiency for finishing it, in percent of the whole skill (2 = +2%): more for a longer quest
        /// with higher requirements. Fixed per quest, so adding quests never lowers what players have.</summary>
        public int Proficiency;
        /// <summary>What everyone gets on finishing; a choice can add its own.</summary>
        public readonly QuestReward Reward = new QuestReward();

        public QuestStep Step(string stepId)
        {
            foreach (var s in Steps) if (s.Id == stepId) return s;
            return null;
        }

        /// <summary>Questing XP over the whole quest.</summary>
        public double TotalXp
        {
            get { double x = Xp; foreach (var s in Steps) x += s.Xp; return x; }
        }
    }

    /// <summary>Saved progress in one quest (GameState.Quests).</summary>
    public sealed class QuestProgress
    {
        /// <summary>Index of the step you're on (Steps.Count when done).</summary>
        public int Step;
        /// <summary>The step's statistic when the step began (Node and Boss steps).</summary>
        public double Baseline;
        /// <summary>The choice picked, or null.</summary>
        public string Choice;
        public bool Done;
        public DateTime DoneUtc;
    }

    public enum QuestStatus { Locked, Ready, InProgress, Done }

    /// <summary>Quest rules that only read state (the actions are in Game.Quests.cs).</summary>
    public static class Quests
    {
        public static QuestProgress Progress(GameState s, string questId)
        {
            QuestProgress p;
            return questId != null && s.Quests.TryGetValue(questId, out p) ? p : null;
        }

        public static bool IsDone(GameState s, string questId)
        {
            var p = Progress(s, questId);
            return p != null && p.Done;
        }

        /// <summary>Questing's overall proficiency (0-100): the <see cref="QuestDef.Proficiency"/> of every finished quest.</summary>
        public static int Percent(GameContent c, GameState s)
        {
            int sum = 0;
            foreach (var q in c.QuestList) if (IsDone(s, q.Id)) sum += q.Proficiency;
            return Math.Min(100, sum);
        }

        public static QuestStatus Status(GameContent c, GameState s, QuestDef q)
        {
            var p = Progress(s, q.Id);
            if (p != null) return p.Done ? QuestStatus.Done : QuestStatus.InProgress;
            foreach (var r in q.Requires) if (!r.Met(c, s)) return QuestStatus.Locked;
            return QuestStatus.Ready;
        }

        /// <summary>The step you're on, or null when not started or done.</summary>
        public static QuestStep Current(GameState s, QuestDef q)
        {
            var p = Progress(s, q.Id);
            return p == null || p.Done || p.Step >= q.Steps.Count ? null : q.Steps[p.Step];
        }

        /// <summary>Progress on the current Node or Boss step (capped at its goal); 0 otherwise.</summary>
        public static long StepDone(GameState s, QuestDef q)
        {
            var step = Current(s, q);
            if (step == null || step.StatKey == null) return 0;
            double d = s.Stats.Get(step.StatKey) - Progress(s, q.Id).Baseline;
            return (long)Math.Max(0, Math.Min(step.Goal, d));
        }

        /// <summary>True when the node is a quest node and its quest is on that node's step: it can be worked.</summary>
        public static bool NodeActive(GameContent c, GameState s, NodeDef node)
        {
            if (node == null || node.QuestId == null) return false;
            var q = c.Quest(node.QuestId);
            var step = q == null ? null : Current(s, q);
            return step != null && step.Kind == QuestStepKind.Node && step.Node == node;
        }

        /// <summary>Normal nodes: open unless a quest must be finished first (<see cref="NodeDef.RequiresQuest"/>).</summary>
        public static bool NodeOpen(GameState s, NodeDef node)
        {
            return node.RequiresQuest == null || IsDone(s, node.RequiresQuest);
        }

        /// <summary>The quest boss you're on the step for (null for normal monsters and finished steps).</summary>
        public static QuestDef BossQuest(GameContent c, GameState s, MonsterDef m)
        {
            foreach (var q in c.QuestList)
            {
                var step = Current(s, q);
                if (step != null && step.Kind == QuestStepKind.Boss && step.Boss == m) return q;
            }
            return null;
        }

        /// <summary>Permanent speed from finished quests (and their choices) in a skill: 0.05 = +5%.</summary>
        public static double SpeedBonus(GameContent c, GameState s, string skillId)
        {
            double b = 0;
            foreach (var q in c.QuestList)
            {
                var p = Progress(s, q.Id);
                if (p == null || !p.Done) continue;
                if (q.Reward.SpeedSkillId == skillId) b += q.Reward.Speed;
                var ch = Choice(q, p.Choice);
                if (ch != null && ch.Reward.SpeedSkillId == skillId) b += ch.Reward.Speed;
            }
            return b;
        }

        public static QuestChoice Choice(QuestDef q, string choiceId)
        {
            if (choiceId == null) return null;
            foreach (var st in q.Steps)
                foreach (var ch in st.Choices) if (ch.Id == choiceId) return ch;
            return null;
        }

        /// <summary>A step's lines that apply (lines for another choice are left out).</summary>
        public static List<DialogueLine> Lines(GameState s, QuestDef q, QuestStep step)
        {
            var p = Progress(s, q.Id);
            string choice = p != null ? p.Choice : null;
            var list = new List<DialogueLine>();
            foreach (var l in step.Lines) if (l.IfChoice == null || l.IfChoice == choice) list.Add(l);
            return list;
        }

        /// <summary>The journal so far: one entry per finished step (and the choice made).</summary>
        public static List<string> Journal(GameState s, QuestDef q)
        {
            var list = new List<string>();
            var p = Progress(s, q.Id);
            if (p == null) return list;
            for (int i = 0; i < q.Steps.Count && i < p.Step; i++)
            {
                var st = q.Steps[i];
                if (st.Kind == QuestStepKind.Choice)
                {
                    var ch = Choice(q, p.Choice);
                    if (ch != null && ch.Journal != null) list.Add(ch.Journal);
                }
                else if (!string.IsNullOrEmpty(st.Journal)) list.Add(st.Journal);
            }
            return list;
        }

        /// <summary>Key items picked up so far (journal only).</summary>
        public static List<string> KeyItems(GameState s, QuestDef q)
        {
            var list = new List<string>();
            var p = Progress(s, q.Id);
            if (p == null || p.Done) return list;
            for (int i = 0; i < q.Steps.Count && i < p.Step; i++)
                if (q.Steps[i].KeyItem != null) list.Add(q.Steps[i].KeyItem);
            return list;
        }

        /// <summary>Quests that can be started or are in progress (sidebar badge).</summary>
        public static int Open(GameContent c, GameState s)
        {
            int n = 0;
            foreach (var q in c.QuestList)
            {
                var st = Status(c, s, q);
                if (st == QuestStatus.Ready || st == QuestStatus.InProgress) n++;
            }
            return n;
        }

        /// <summary>Quests finished.</summary>
        public static int DoneCount(GameContent c, GameState s)
        {
            int n = 0;
            foreach (var q in c.QuestList) if (IsDone(s, q.Id)) n++;
            return n;
        }

        /// <summary>The current step needs you to press something (Talk, Bring, Choice), or a Node/Boss step is finished.</summary>
        public static bool WaitingOnPlayer(GameState s, QuestDef q)
        {
            var step = Current(s, q);
            return step != null && (step.Kind == QuestStepKind.Talk || step.Kind == QuestStepKind.Bring || step.Kind == QuestStepKind.Choice);
        }
    }
}
