using System;

namespace Lemrov
{
    /// <summary>
    /// The tutorial (Tutorial.cs): a goal step's statistics are counted as you play (offline too); once they're reached
    /// the step waits for you to talk to Hale (the dialog's button hands it in). Talk steps finish on their button.
    /// A new profile first gets Hale's offer (accept, or decline = skip). Each finished step pays its coins and items, and opens its sidebar entries; the last one ends the tutorial.
    /// </summary>
    public sealed partial class Game
    {
        /// <summary>A tutorial step was finished (the tutorial moved on, or ended).</summary>
        public event Action<TutorialStep> TutorialStepDone;
        /// <summary>The current step's goals were just reached: it waits for the player to talk to Hale.</summary>
        public event Action<TutorialStep> TutorialStepReady;

        /// <summary>The step whose readiness was last announced (not saved: a reload announces nothing again, the tracker shows it).</summary>
        int tutorialReadyShown = -1;

        /// <summary>Announce the current step's goals being met, once. Runs with the achievement check.</summary>
        public void CheckTutorial()
        {
            int step = State.Tutorial.Step;
            if (step == tutorialReadyShown || !Tutorial.StepMet(Content, State)) return;
            tutorialReadyShown = step;
            if (TutorialStepReady != null) TutorialStepReady(Tutorial.Current(Content, State));
        }

        /// <summary>The step's dialog was shown: it doesn't open by itself again (the tracker reopens it).</summary>
        public void MarkTutorialSeen()
        {
            var t = State.Tutorial;
            if (!t.Done) t.Seen = Math.Max(t.Seen, t.Step);
        }

        /// <summary>The dialog's button: a Talk step finishes, and so does a goal step whose goals are met (handing it
        /// in to Hale); any step's dialog counts as seen.</summary>
        public string TutorialContinue()
        {
            var t = State.Tutorial;
            if (Content.Tutorial == null || t.Skipped) return "No tutorial";
            t.Seen = Math.Max(t.Seen, t.Step);
            var step = Tutorial.Current(Content, State);
            if (step != null && (step.IsTalk || Tutorial.StepMet(Content, State))) FinishTutorialStep();
            return null;
        }

        /// <summary>After an action at a node: once its goal in the current step is met, the job stops (the player
        /// collects only what the step needs; <see cref="Tutorial.Room"/> caps the drops).</summary>
        void TutorialNodeWorked(NodeDef node)
        {
            if (Tutorial.NodeFull(Content, State, node) == null) return;
            StopAction(Content.Tutorial.Name + ": done here. Talk to " + Content.Npc(Content.Tutorial.NpcId).Name);
        }

        /// <summary>The offer's Accept: the quest starts (step 1's dialog opens next).</summary>
        public void AcceptTutorial()
        {
            if (!State.Tutorial.Done) State.Tutorial.Accepted = true;
        }

        /// <summary>Skip the rest (or decline it at the offer): everything opens, no rewards.</summary>
        public void SkipTutorial()
        {
            var t = State.Tutorial;
            if (t.Done) return;
            t.Done = true;
            t.Skipped = true;
            UiTour.Queue(State);
            t.Seen = int.MaxValue;
            t.Baselines.Clear();
        }

        /// <summary>Dev tool: start the tutorial over (what it opened closes again) and forget the tips seen.</summary>
        public void DevRestartTutorial()
        {
            Tutorial.Begin(Content, State);
            State.Tutorial.TipsSeen.Clear();
        }

        /// <summary>Dev tool: finish the current tutorial step without doing it.</summary>
        public void DevTutorialStep()
        {
            State.Tutorial.Seen = Math.Max(State.Tutorial.Seen, State.Tutorial.Step);
            FinishTutorialStep();
        }

        void FinishTutorialStep()
        {
            var def = Content.Tutorial;
            var t = State.Tutorial;
            var step = Tutorial.Current(Content, State);
            if (step == null) return;
            if (step.Coins > 0)
            {
                State.Bank.Add(ItemIds.Coins, step.Coins);
                RaiseItemGained(ItemIds.Coins, step.Coins);
                State.Stats.Add(Stat.CoinsFromTutorial, step.Coins);
            }
            foreach (var k in step.Reveals) t.Revealed.Add(k);
            t.Step++;
            if (t.Step >= def.Steps.Count) { t.Done = true; t.Baselines.Clear(); UiTour.Queue(State); }
            else Tutorial.SetBaselines(Content, State);
            if (TutorialStepDone != null) TutorialStepDone(step);
        }
    }
}
