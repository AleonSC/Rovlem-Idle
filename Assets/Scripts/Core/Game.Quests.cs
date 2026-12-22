using System;
using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>
    /// Story quests (Quests.cs): start one, then each step in turn. Node steps are idled like any skill node and
    /// boss steps fought like any monster, so both run offline; Talk, Bring and Choice steps wait for the player.
    /// A finished step pays Questing XP; the last one also pays the quest's rewards.
    /// </summary>
    public sealed partial class Game
    {
        /// <summary>A quest step was finished (the quest moved on, or ended).</summary>
        public event Action<QuestDef, QuestStep> QuestStepDone;
        /// <summary>A quest was finished and its rewards paid.</summary>
        public event Action<QuestDef> QuestCompleted;
        /// <summary>A quest was started.</summary>
        public event Action<QuestDef> QuestStarted;

        /// <summary>Null when the quest can be started, else why not.</summary>
        public string CanStartQuest(string questId)
        {
            var q = Content.Quest(questId);
            if (q == null) return "Unknown quest " + questId;
            if (Quests.Progress(State, questId) != null) return Quests.IsDone(State, questId) ? "Already done" : "Already started";
            foreach (var r in q.Requires)
                if (!r.Met(Content, State)) return "Requires " + r.Describe(Content);
            return null;
        }

        public string StartQuest(string questId)
        {
            string why = CanStartQuest(questId);
            if (why != null) return why;
            var q = Content.Quest(questId);
            var p = new QuestProgress();
            State.Quests[questId] = p;
            InvalidateStats();
            State.Stats.Add(Stat.QuestsStarted, 1);
            BeginStep(q, p);
            if (QuestStarted != null) QuestStarted(q);
            return null;
        }

        /// <summary>Talk step: the player read it and pressed the button.</summary>
        public string QuestTalk(string questId)
        {
            QuestDef q; QuestProgress p; QuestStep step;
            string why = OnStep(questId, QuestStepKind.Talk, out q, out p, out step);
            if (why != null) return why;
            FinishStep(q, p);
            return null;
        }

        /// <summary>Bring step: hand in the items from the bank.</summary>
        public string QuestHandIn(string questId)
        {
            QuestDef q; QuestProgress p; QuestStep step;
            string why = OnStep(questId, QuestStepKind.Bring, out q, out p, out step);
            if (why != null) return why;
            foreach (var i in step.Items)
                if (State.Bank.Count(i.ItemId) < i.Count) return "Not enough " + Content.ItemName(i.ItemId);
            State.Bank.TryRemoveAll(step.Items);
            FinishStep(q, p);
            return null;
        }

        /// <summary>Choice step: pick an answer. Saved for good.</summary>
        public string QuestChoose(string questId, string choiceId)
        {
            QuestDef q; QuestProgress p; QuestStep step;
            string why = OnStep(questId, QuestStepKind.Choice, out q, out p, out step);
            if (why != null) return why;
            QuestChoice pick = null;
            foreach (var ch in step.Choices) if (ch.Id == choiceId) pick = ch;
            if (pick == null) return "Unknown choice " + choiceId;
            p.Choice = pick.Id;
            FinishStep(q, p);
            return null;
        }

        /// <summary>Node step: start working the quest node (same as starting it from its skill page).</summary>
        public string StartQuestNode(string questId)
        {
            QuestDef q; QuestProgress p; QuestStep step;
            string why = OnStep(questId, QuestStepKind.Node, out q, out p, out step);
            if (why != null) return why;
            StartSkill(step.Node.SkillId, step.Node.Id, out why);
            return why;
        }

        /// <summary>Boss step: fight the quest boss. Fighting stops once it's beaten.</summary>
        public string StartQuestBoss(string questId)
        {
            QuestDef q; QuestProgress p; QuestStep step;
            string why = OnStep(questId, QuestStepKind.Boss, out q, out p, out step);
            if (why != null) return why;
            StartCombat(step.Boss.Id, out why);
            return why;
        }

        string OnStep(string questId, QuestStepKind kind, out QuestDef q, out QuestProgress p, out QuestStep step)
        {
            q = Content.Quest(questId);
            p = Quests.Progress(State, questId);
            step = q == null ? null : Quests.Current(State, q);
            if (q == null) return "Unknown quest " + questId;
            if (p == null) return "Start the quest first";
            if (step == null) return "The quest is done";
            if (step.Kind != kind) return "Not this step";
            return null;
        }

        /// <summary>Set up the step the quest is now on (counts from now).</summary>
        void BeginStep(QuestDef q, QuestProgress p)
        {
            if (p.Step >= q.Steps.Count) return;
            var key = q.Steps[p.Step].StatKey;
            p.Baseline = key != null ? State.Stats.Get(key) : 0;
        }

        void FinishStep(QuestDef q, QuestProgress p)
        {
            var step = q.Steps[p.Step];
            InvalidateStats(); // quest steps open nodes and bosses; finished quests speed skills up
            AddXp(SkillIds.Questing, step.Xp, XpCharges.None);
            State.Stats.Add(Stat.QuestSteps, 1);
            p.Step++;
            if (p.Step >= q.Steps.Count) Complete(q, p);
            else BeginStep(q, p);
            if (QuestStepDone != null) QuestStepDone(q, step);
            if (p.Done && QuestCompleted != null) QuestCompleted(q);
        }

        void Complete(QuestDef q, QuestProgress p)
        {
            // The XP first: what the quest shows it gives, before the proficiency it adds can unlock more.
            AddXp(SkillIds.Questing, q.Xp, XpCharges.None);
            p.Done = true;
            p.DoneUtc = Now();
            InvalidateStats(); // its proficiency and speed count from now
            State.Stats.Add(Stat.QuestsDone, 1);
            Pay(q.Reward);
            var ch = Quests.Choice(q, p.Choice);
            if (ch != null) Pay(ch.Reward);
        }

        void Pay(QuestReward r)
        {
            if (r.Coins > 0)
            {
                State.Bank.Add(ItemIds.Coins, r.Coins);
                RaiseItemGained(ItemIds.Coins, r.Coins); // counts in the "Earned" history, like achievement coins
                State.Stats.Add(Stat.CoinsFromQuests, r.Coins);
            }
            foreach (var i in r.Items) GainItem(i.ItemId, i.Count);
        }

        /// <summary>After a node action: a quest node step that reached its count finishes and stops the action.</summary>
        void QuestNodeWorked(string nodeId)
        {
            foreach (var q in Content.QuestList)
            {
                var step = Quests.Current(State, q);
                if (step == null || step.Kind != QuestStepKind.Node || step.Node.Id != nodeId) continue;
                if (Quests.StepDone(State, q) < step.Goal) continue;
                StopAction(q.Name + ": " + step.Objective + " done");
                FinishStep(q, Quests.Progress(State, q.Id));
            }
        }

        /// <summary>After a kill: a beaten quest boss finishes its step and ends the fight.</summary>
        void QuestBossKilled(string monsterId)
        {
            foreach (var q in Content.QuestList)
            {
                var step = Quests.Current(State, q);
                if (step == null || step.Kind != QuestStepKind.Boss || step.Boss.Id != monsterId) continue;
                if (Quests.StepDone(State, q) < step.Goal) continue;
                StopAction(q.Name + ": " + step.Boss.Name + " defeated");
                FinishStep(q, Quests.Progress(State, q.Id));
            }
        }

        /// <summary>Dev tool: finish the current step of a quest (starting it if needed), skipping its cost. Choices take the first answer.</summary>
        public void DevQuestStep(string questId)
        {
            var q = Content.Quest(questId);
            if (q == null || Quests.IsDone(State, questId)) return;
            var p = Quests.Progress(State, questId);
            if (p == null) { p = new QuestProgress(); State.Quests[questId] = p; BeginStep(q, p); InvalidateStats(); return; }
            var step = Quests.Current(State, q);
            if (step.Kind == QuestStepKind.Choice && step.Choices.Count > 0) p.Choice = step.Choices[0].Id;
            var sa = current as SkillAction;
            var ca = current as CombatAction;
            if ((sa != null && sa.Node == step.Node) || (ca != null && ca.Monster == step.Boss)) StopAction(null);
            FinishStep(q, p);
        }

        /// <summary>Dev tool: <see cref="DevQuestStep"/> until the quest is done (rewards paid as in play). False if unknown.</summary>
        public bool DevFinishQuest(string questId)
        {
            var q = Content.Quest(questId);
            if (q == null) return false;
            for (int i = 0; i <= q.Steps.Count + 1 && !Quests.IsDone(State, questId); i++) DevQuestStep(questId);
            return Quests.IsDone(State, questId);
        }

        /// <summary>Dev tool: forget a quest (back to not started). Rewards already paid stay.</summary>
        public void DevResetQuest(string questId) { State.Quests.Remove(questId); InvalidateStats(); }
    }
}
