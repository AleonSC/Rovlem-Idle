using System;
using System.Collections.Generic;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The tutorial's tracker card (sidebar, above the Gains tray; portrait: under the top bar, sliding down out of it
    /// when it appears and when a step is ready to hand in): Hale's portrait,
    /// "FIRST DAY · 2/7", the objective, the goals as a checklist (done green, the guide's one gold), a bar and the count. Click to reopen the step's dialog. Hidden once the
    /// tutorial is over.
    /// </summary>
    public sealed class TutorialTracker
    {
        public readonly VisualElement Root;
        readonly VisualElement portrait;
        readonly Label kicker, objective, note, count;
        readonly Bar bar;
        readonly VisualElement goals;
        readonly List<Label> goalRows = new List<Label>();
        int goalStep = -1;
        long stamp = long.MinValue;
        bool shown;

        public TutorialTracker(Action onClick)
        {
            Root = Banner.Card("tutorial-tracker");
            var head = Ui.Div("row", "tutorial-tracker-head");
            portrait = Art.Slot(Art.Px1, "tutorial-tracker-portrait");
            head.Add(Banner.Well(portrait, "tutorial-tracker-well"));
            var col = Ui.Div("tutorial-tracker-col");
            kicker = Ui.Text("", "tutorial-tracker-kicker");
            objective = Ui.Text("", "tutorial-tracker-objective");
            col.Add(kicker);
            col.Add(objective);
            head.Add(col);
            Root.Add(head);
            goals = Ui.Div("tutorial-tracker-goals");
            Root.Add(goals);
            bar = new Bar("tutorial-tracker-bar");
            Root.Add(bar);
            var foot = Ui.Div("row", "tutorial-tracker-foot");
            note = Ui.Text("", "tutorial-tracker-note");
            count = Ui.Text("", "tutorial-tracker-count");
            foot.Add(note);
            foot.Add(count);
            Root.Add(foot);
            HoverCard.Hint(Root, "First Day: click to see what Foreman Hale said");
            Ui.OnClick(Root, e => onClick());
            Ui.Show(Root, false);
        }

        public void Refresh(Game game)
        {
            var c = game.Content;
            var s = game.State;
            var step = Tutorial.Current(c, s);
            bool show = step != null && s.Tutorial.Accepted; // hidden under Hale's offer
            Ui.Show(Root, show);
            if (show && !shown) Drop();
            shown = show;
            if (step == null) return;
            long done = 0, goal = 0;
            for (int i = 0; i < step.Goals.Count; i++) { done += Tutorial.GoalDone(c, s, i); goal += step.Goals[i].Count; }
            bool unseen = Tutorial.DialogDue(c, s);
            bool met = Tutorial.StepMet(c, s); // done: waiting for you to hand it in
            long key = (s.Tutorial.Step * 1000003L + done) * 4 + (unseen ? 1 : 0) + (met ? 2 : 0);
            if (key == stamp) return;
            stamp = key;
            var def = c.Tutorial;
            Art.Set(portrait, Art.Load("Quests", "npc_" + def.NpcId));
            Ui.SetText(kicker, def.Name.ToUpperInvariant() + " · " + (s.Tutorial.Step + 1) + "/" + def.Steps.Count);
            Ui.SetText(objective, step.Objective);
            RefreshGoals(c, s, step);
            bar.Set(goal > 0 ? (double)done / goal : 1);
            var npc = c.Npc(def.NpcId);
            string who = npc != null ? npc.Name.Substring(npc.Name.LastIndexOf(' ') + 1) : "the foreman";
            bool talk = step.IsTalk || unseen || met;
            Ui.SetText(note, met ? "Done! Talk to " + who : talk ? "Talk to " + who : "Then talk to " + who);
            Ui.SetText(count, goal > 0 ? Format.Whole(done) + " / " + Format.Whole(goal) : "");
            Root.EnableInClassList("waiting", talk); // gold: Hale has something to say, or waits for your hand-in
        }

        /// <summary>Slides the card down from above (".tracker-up", portrait only in USS) to say Hale wants you.</summary>
        public void Drop()
        {
            Root.AddToClassList("tracker-up");
            UiRoot.After(0.05f, () => Root.RemoveFromClassList("tracker-up"));
        }

        /// <summary>One row per goal (only when a step has more than one): a diamond, the label and its count.</summary>
        void RefreshGoals(GameContent c, GameState s, TutorialStep step)
        {
            if (goalStep != s.Tutorial.Step)
            {
                goalStep = s.Tutorial.Step;
                goals.Clear();
                goalRows.Clear();
                if (step.Goals.Count > 1)
                    foreach (var g in step.Goals)
                    {
                        var row = Ui.Div("row", "tutorial-tracker-goal");
                        row.Add(Ui.Div("tutorial-tracker-gem"));
                        var label = Ui.Text("", "tutorial-tracker-goal-text");
                        row.Add(label);
                        goals.Add(row);
                        goalRows.Add(label);
                    }
                Ui.Show(goals, goalRows.Count > 0);
            }
            int next = Tutorial.NextGoal(c, s);
            for (int i = 0; i < goalRows.Count; i++)
            {
                var g = step.Goals[i];
                long done = Tutorial.GoalDone(c, s, i);
                Ui.SetText(goalRows[i], g.Label + " " + Format.Whole(done) + "/" + Format.Whole(g.Count));
                var row = goalRows[i].parent;
                row.EnableInClassList("done", done >= g.Count);
                row.EnableInClassList("now", i == next);
            }
        }
    }
}
