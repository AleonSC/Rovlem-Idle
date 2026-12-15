using System;

namespace Lemrov
{
    /// <summary>
    /// The tutorial (Tutorial.cs): goal steps finish by themselves once their statistics are reached (checked once a
    /// second of game time, so offline too); Talk steps finish on their button. Each finished step pays its coins and
    /// opens its sidebar entries; the last one ends the tutorial and everything shows.
    /// </summary>
    public sealed partial class Game
    {
        /// <summary>A tutorial step was finished (the tutorial moved on, or ended).</summary>
        public event Action<TutorialStep> TutorialStepDone;

        /// <summary>Finish the current step if its goals are met. Runs with the achievement check.</summary>
        public void CheckTutorial()
        {
            if (Tutorial.StepMet(Content, State)) FinishTutorialStep();
        }

        /// <summary>The step's dialog was shown: it doesn't open by itself again (the tracker reopens it).</summary>
        public void MarkTutorialSeen()
        {
            var t = State.Tutorial;
            if (!t.Done) t.Seen = Math.Max(t.Seen, t.Step);
        }

        /// <summary>The dialog's button: a Talk step finishes; any step's dialog counts as seen.</summary>
        public string TutorialContinue()
        {
            var t = State.Tutorial;
            if (Content.Tutorial == null || t.Skipped) return "No tutorial";
            t.Seen = Math.Max(t.Seen, t.Step);
            var step = Tutorial.Current(Content, State);
            if (step != null && step.IsTalk) FinishTutorialStep();
            return null;
        }

        /// <summary>Skip the rest: everything opens, no rewards.</summary>
        public void SkipTutorial()
        {
            var t = State.Tutorial;
            if (t.Done) return;
            t.Done = true;
            t.Skipped = true;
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
            if (t.Step >= def.Steps.Count) { t.Done = true; t.Baselines.Clear(); }
            else Tutorial.SetBaselines(Content, State);
            if (TutorialStepDone != null) TutorialStepDone(step);
        }
    }
}
