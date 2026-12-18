using System;
using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>One thing a tutorial step asks for: a statistic to raise by <see cref="Count"/> from when the step began
    /// ("chop 10 Normal Logs" = ItemGained(log_normal) + 10).</summary>
    public sealed class TutorialGoal
    {
        /// <summary>The statistic that counts it (a <see cref="Stat"/> key).</summary>
        public string StatKey;
        public long Count;
        /// <summary>"Chop Normal Logs": the line in the dialog and the tracker.</summary>
        public string Label;
        /// <summary>The item shown beside it (null: the skill or monster).</summary>
        public string ItemId;
        /// <summary>Where it's done: a skill's node, or a monster. Its card glows gold while the goal is open.</summary>
        public string SkillId;
        public string NodeId;
        public string MonsterId;
        /// <summary>The sidebar key where the guide sends you, when it isn't the skill or monster's (the hen is bought in
        /// the Shop). Null: <see cref="Tutorial.GoalPlace"/> works it out.</summary>
        public string Place;
    }

    /// <summary>One step of the tutorial: Foreman Hale's lines, then what to do. A step without goals is a Talk step
    /// (done by pressing its button).</summary>
    public sealed class TutorialStep
    {
        public string Id;
        /// <summary>The tracker's line: "Chop 10 Normal Logs".</summary>
        public string Objective;
        /// <summary>Said when the step begins (the dialog that opens by itself).</summary>
        public readonly List<DialogueLine> Lines = new List<DialogueLine>();
        public readonly List<TutorialGoal> Goals = new List<TutorialGoal>();
        /// <summary>The dialog's main button ("Let's go"); a Talk step finishes on it.</summary>
        public string Button;
        /// <summary>Goal steps: what you say when you hand it in ("Ten logs, as asked."), shown once the goals are met.</summary>
        public string DoneLine;
        /// <summary>Goal steps: Hale's reply to the hand-in ("Let's see... good and dry."), under your line.</summary>
        public string DoneReply;
        /// <summary>Goal steps: the hand-in button ("Show him").</summary>
        public string DoneButton;
        /// <summary>What the button opens (a sidebar key: a skill id, <see cref="Tutorial.Combat"/>, <see cref="Tutorial.Shop"/>), or null.</summary>
        public string Opens;
        /// <summary>Sidebar entries that appear once this step is done (<see cref="Tutorial.Reached"/>).</summary>
        public readonly List<string> Reveals = new List<string>();
        /// <summary>Paid when the step is done.</summary>
        public long Coins;
        /// <summary>Items given when the step is done.</summary>
        public readonly List<ItemStack> Items = new List<ItemStack>();

        public bool IsTalk { get { return Goals.Count == 0; } }
    }

    /// <summary>The tutorial ("First Day"): a short chain of steps a new profile is walked through. Skippable.</summary>
    public sealed class TutorialDef
    {
        public string Name;
        /// <summary>Who speaks (an NPC id).</summary>
        public string NpcId;
        /// <summary>Sidebar entries a new profile starts with.</summary>
        public readonly List<string> Start = new List<string>();
        public readonly List<TutorialStep> Steps = new List<TutorialStep>();
    }

    /// <summary>Saved tutorial progress, and the one-time tips already shown. A default one is "no tutorial" (finished):
    /// old saves and test games load like that; <see cref="Tutorial.Begin"/> starts it for a new profile.</summary>
    public sealed class TutorialState
    {
        /// <summary>Index of the step you're on (Steps.Count once done).</summary>
        public int Step;
        public bool Done = true;
        /// <summary>The player took the quest from Hale's offer (a new profile starts with it offered, not accepted;
        /// old saves and test games load accepted).</summary>
        public bool Accepted = true;
        /// <summary>Done by pressing Skip (no rewards).</summary>
        public bool Skipped;
        /// <summary>The last step whose dialog the player has seen.</summary>
        public int Seen = int.MaxValue;
        /// <summary>Each goal's statistic when the step began.</summary>
        public readonly List<double> Baselines = new List<double>();
        /// <summary>Sidebar entries opened so far (only read while the tutorial runs).</summary>
        public readonly HashSet<string> Revealed = new HashSet<string>();
        /// <summary>One-time tips already shown (<see cref="Tips"/>).</summary>
        public readonly HashSet<string> TipsSeen = new HashSet<string>();
    }

    /// <summary>Tutorial rules that only read state (the actions are in Game.Tutorial.cs).</summary>
    public static class Tutorial
    {
        // Sidebar keys that aren't skills (the Unity layer's "#bank" etc. without the '#').
        public const string Bank = "bank";
        public const string Shop = "shop";
        public const string Queue = "queue";
        public const string Combat = "combat";
        public const string Pets = "pets";
        public const string Completion = "completion";
        public const string Achievements = "achievements";
        public const string Statistics = "statistics";
        public const string Wiki = "wiki";
        /// <summary>Top-bar buttons: Gear comes with Combat; Daily tasks and the potion belt once it's over.</summary>
        public const string Gear = "gear";
        public const string Daily = "daily";
        public const string Potions = "potions";
        /// <summary>The Reaper's Hall: shows once Beyond the Tear is done.</summary>
        public const string Hall = "hall";

        public static bool Active(GameState s) { return !s.Tutorial.Done; }

        /// <summary>Start the tutorial (a new profile).</summary>
        public static void Begin(GameContent c, GameState s)
        {
            var t = s.Tutorial;
            t.Step = 0;
            t.Done = c.Tutorial == null || c.Tutorial.Steps.Count == 0;
            t.Skipped = false;
            t.Accepted = false;
            t.Seen = -1;
            t.Revealed.Clear();
            if (c.Tutorial != null) foreach (var k in c.Tutorial.Start) t.Revealed.Add(k);
            SetBaselines(c, s);
        }

        /// <summary>Each goal of the current step counts from now.</summary>
        internal static void SetBaselines(GameContent c, GameState s)
        {
            var t = s.Tutorial;
            t.Baselines.Clear();
            var step = Current(c, s);
            if (step == null) return;
            foreach (var g in step.Goals) t.Baselines.Add(s.Stats.Get(g.StatKey));
        }

        /// <summary>The step you're on, or null when there's no tutorial running.</summary>
        public static TutorialStep Current(GameContent c, GameState s)
        {
            var def = c.Tutorial;
            var t = s.Tutorial;
            return t.Done || def == null || t.Step < 0 || t.Step >= def.Steps.Count ? null : def.Steps[t.Step];
        }

        /// <summary>Progress on goal <paramref name="i"/> of the current step, capped at its count.</summary>
        public static long GoalDone(GameContent c, GameState s, int i)
        {
            var step = Current(c, s);
            if (step == null || i < 0 || i >= step.Goals.Count) return 0;
            var g = step.Goals[i];
            double base0 = i < s.Tutorial.Baselines.Count ? s.Tutorial.Baselines[i] : 0;
            return (long)Math.Max(0, Math.Min(g.Count, s.Stats.Get(g.StatKey) - base0));
        }

        /// <summary>Every goal of the current step is met: it waits for the player to hand it in (false for Talk steps).</summary>
        public static bool StepMet(GameContent c, GameState s)
        {
            var step = Current(c, s);
            if (step == null || step.IsTalk) return false;
            for (int i = 0; i < step.Goals.Count; i++) if (GoalDone(c, s, i) < step.Goals[i].Count) return false;
            return true;
        }

        /// <summary>The dialog to show by itself: a step (or the farewell) the player hasn't seen yet. Not before the
        /// quest is accepted (<see cref="OfferDue"/>).</summary>
        public static bool DialogDue(GameContent c, GameState s)
        {
            var t = s.Tutorial;
            return c.Tutorial != null && !t.Done && t.Accepted && t.Seen < t.Step;
        }

        /// <summary>A new profile's first screen: Hale offers the quest, and nothing else can be done until the player
        /// accepts it or declines the tutorial.</summary>
        public static bool OfferDue(GameContent c, GameState s)
        {
            return c.Tutorial != null && !s.Tutorial.Done && !s.Tutorial.Accepted;
        }

        /// <summary>Coins over every step (the offer and the decline warning show it).</summary>
        public static long TotalCoins(GameContent c)
        {
            long n = 0;
            if (c.Tutorial != null) foreach (var st in c.Tutorial.Steps) n += st.Coins;
            return n;
        }

        /// <summary>Items over every step, summed by item, in the order they are first given.</summary>
        public static List<ItemStack> TotalItems(GameContent c)
        {
            var list = new List<ItemStack>();
            if (c.Tutorial == null) return list;
            foreach (var st in c.Tutorial.Steps)
                foreach (var it in st.Items)
                {
                    int i = list.FindIndex(x => x.ItemId == it.ItemId);
                    if (i < 0) list.Add(it);
                    else list[i] = new ItemStack(it.ItemId, list[i].Count + it.Count);
                }
            return list;
        }

        /// <summary>The open goal (if any) worked at this node or monster: its card gets the quest glow.</summary>
        public static bool Wants(GameContent c, GameState s, string nodeId, string monsterId)
        {
            var step = Current(c, s);
            if (step == null) return false;
            for (int i = 0; i < step.Goals.Count; i++)
            {
                var g = step.Goals[i];
                if (GoalDone(c, s, i) >= g.Count) continue;
                if (nodeId != null && g.NodeId == nodeId) return true;
                if (monsterId != null && g.MonsterId == monsterId) return true;
            }
            return false;
        }

        /// <summary>Whether the combat list shows this monster: while the current step has a monster goal (met or not,
        /// until it is handed in), only that step's monsters show; otherwise every monster does.</summary>
        public static bool ShowsMonster(GameContent c, GameState s, string monsterId)
        {
            var step = Current(c, s);
            if (step == null) return true;
            bool any = false;
            foreach (var g in step.Goals)
            {
                if (g.MonsterId == null) continue;
                if (g.MonsterId == monsterId) return true;
                any = true;
            }
            return !any;
        }

        /// <summary>The first open goal of the current step: the one the guide points at. -1 when there is none (a Talk
        /// step, every goal met, or no tutorial).</summary>
        public static int NextGoal(GameContent c, GameState s)
        {
            var step = Current(c, s);
            if (step == null) return -1;
            for (int i = 0; i < step.Goals.Count; i++) if (GoalDone(c, s, i) < step.Goals[i].Count) return i;
            return -1;
        }

        /// <summary>The sidebar key where a goal is worked: its <see cref="TutorialGoal.Place"/>, Combat for a monster, its
        /// skill, else what the step opens.</summary>
        public static string GoalPlace(TutorialStep step, TutorialGoal g)
        {
            if (g.Place != null) return g.Place;
            if (g.MonsterId != null) return Combat;
            if (g.SkillId != null) return g.SkillId;
            return step.Opens;
        }

        /// <summary>The guide's target: whether this node or monster is where the next goal (<see cref="NextGoal"/>) is
        /// worked. Only one card glows at a time; <see cref="Wants"/> tags every open goal's card.</summary>
        public static bool Guides(GameContent c, GameState s, string nodeId, string monsterId)
        {
            int i = NextGoal(c, s);
            if (i < 0) return false;
            var g = Current(c, s).Goals[i];
            return (nodeId != null && g.NodeId == nodeId) || (monsterId != null && g.MonsterId == monsterId);
        }

        /// <summary>The item the next goal has you buy in the Shop (the guide points at its Buy button), or null.</summary>
        public static string GuidedBuy(GameContent c, GameState s)
        {
            int i = NextGoal(c, s);
            if (i < 0) return null;
            var g = Current(c, s).Goals[i];
            return g.Place == Shop && g.ItemId != null ? g.ItemId : null;
        }

        /// <summary>The next goal is tending an animal (the guide points at the pen: place it, Tend, Play).</summary>
        public static bool GuidesCare(GameContent c, GameState s)
        {
            int i = NextGoal(c, s);
            return i >= 0 && Current(c, s).Goals[i].StatKey == Stat.AnimalCare;
        }

        /// <summary>The next goal is a sale (the guide points at the Shop's Sell tab).</summary>
        public static bool GuidesSale(GameContent c, GameState s)
        {
            int i = NextGoal(c, s);
            return i >= 0 && Current(c, s).Goals[i].StatKey == Stat.CoinsFromSales;
        }

        /// <summary>
        /// Whether a sidebar entry (a skill id or one of the keys above) shows. While the tutorial runs, only what it
        /// has opened. After it (or with no tutorial): everything, except a few that wait for their first use: Pets
        /// (a pet found) and Achievements (one unlocked). Questing always shows, so locked quests show what to aim for.
        /// </summary>
        public static bool Reached(GameContent c, GameState s, string key)
        {
            if (Active(s)) return s.Tutorial.Revealed.Contains(key);
            if (key == Pets) return s.Pets.Count > 0;
            if (key == Hall) return ReaperHall.Open(s);
            if (key == Achievements) return s.Achievements.Count > 0;
            return true;
        }
    
        /// <summary>Content rules for the tutorial (GameContent.Validate).</summary>
        public static void Validate(GameContent c, Action<bool, string> need, Action<string, string> unique)
        {
            var def = c.Tutorial;
            if (def == null) return;
            need(!string.IsNullOrEmpty(def.Name), "tutorial: needs a name");
            need(c.Npc(def.NpcId) != null, "tutorial: speaker " + def.NpcId + " is not an NPC");
            need(def.Steps.Count > 0 && def.Steps[def.Steps.Count - 1].IsTalk, "tutorial: needs steps, the last a Talk step (the farewell)");
            Action<string, string> key = (where, k) =>
                need(c.Skill(k) != null || Array.IndexOf(Keys, k) >= 0, where + ": unknown sidebar key " + k);
            foreach (var k in def.Start) key("tutorial start", k);
            foreach (var st in def.Steps)
            {
                unique("tutorial step", st.Id);
                need(!string.IsNullOrEmpty(st.Objective) && !string.IsNullOrEmpty(st.Button) && st.Lines.Count > 0, st.Id + ": tutorial step needs an objective, a button and lines");
                need(st.IsTalk || (!string.IsNullOrEmpty(st.DoneLine) && !string.IsNullOrEmpty(st.DoneReply) && !string.IsNullOrEmpty(st.DoneButton)),
                    st.Id + ": a goal step needs a DoneLine, a DoneReply and a DoneButton (the hand-in)");
                foreach (var l in st.Lines) need(l.Speaker == DialogueLine.Player || c.Npc(l.Speaker) != null, st.Id + ": unknown speaker " + l.Speaker);
                foreach (var k in st.Reveals) key(st.Id, k);
                if (st.Opens != null) key(st.Id + " opens", st.Opens);
                foreach (var it in st.Items) need(c.Item(it.ItemId) != null && it.Count > 0, st.Id + ": bad item reward " + it.ItemId);
                foreach (var g in st.Goals)
                {
                    need(!string.IsNullOrEmpty(g.StatKey) && g.Count > 0 && !string.IsNullOrEmpty(g.Label), st.Id + ": a goal needs a statistic, a count and a label");
                    need(g.ItemId == null || c.Item(g.ItemId) != null, st.Id + ": unknown item " + g.ItemId);
                    need(g.NodeId == null || c.Node(g.SkillId, g.NodeId) != null, st.Id + ": unknown node " + g.SkillId + "/" + g.NodeId);
                    need(g.MonsterId == null || c.Monster(g.MonsterId) != null, st.Id + ": unknown monster " + g.MonsterId);
                    need(g.ItemId != null || g.MonsterId != null || g.SkillId != null, st.Id + ": a goal needs an item, monster or skill to show");
                    if (g.Place != null) key(st.Id + " goal place", g.Place);
                }
            }
        }

        /// <summary>The sidebar keys that aren't skills.</summary>
        public static readonly string[] Keys = { Bank, Shop, Queue, Combat, Pets, Completion, Achievements, Statistics, Wiki, Gear, Daily, Potions, Hall };
    }
}
