using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The tutorial's tracker card (sidebar, above the Gains tray; portrait: over the tab bar): the step's place
    /// with Hale in it and "FIRST DAY 2/9", the objective, the goals as a checklist (done green, the guide's one gold), a bar and the count. He waves and the card glows gold
    /// while he waits for you. Click to reopen the step's dialog. Hidden once the
    /// tutorial is over.
    /// </summary>
    public sealed class TutorialTracker
    {
        public readonly VisualElement Root;
        readonly VisualElement scene;
        readonly AnimSprite hale;
        readonly Label kicker, objective, note, count;
        readonly Bar bar;
        readonly VisualElement goals;
        readonly List<Label> goalRows = new List<Label>();
        int goalStep = -1;
        long stamp = long.MinValue;

        public TutorialTracker(Action onClick)
        {
            Root = Banner.Card("tutorial-tracker");
            scene = Ui.Div("tutorial-tracker-scene");
            hale = new AnimSprite(48, "tutorial-tracker-hale");
            scene.Add(hale);
            kicker = Ui.Text("", "tutorial-tracker-kicker");
            scene.Add(kicker);
            Root.Add(scene);
            var body = Ui.Div("tutorial-tracker-body");
            objective = Ui.Text("", "tutorial-tracker-objective");
            body.Add(objective);
            goals = Ui.Div("tutorial-tracker-goals");
            body.Add(goals);
            bar = new Bar("tutorial-tracker-bar");
            body.Add(bar);
            var foot = Ui.Div("row", "tutorial-tracker-foot");
            note = Ui.Text("", "tutorial-tracker-note");
            count = Ui.Text("", "tutorial-tracker-count");
            foot.Add(note);
            foot.Add(count);
            body.Add(foot);
            Root.Add(body);
            HoverCard.Hint(Root, "First Day: click to see what Foreman Hale said");
            Ui.OnClick(Root, e => onClick());
            Ui.Show(Root, false);
        }

        public void Refresh(Game game)
        {
            var c = game.Content;
            var s = game.State;
            var step = Tutorial.Current(c, s);
            Ui.Show(Root, step != null && s.Tutorial.Accepted); // hidden under Hale's offer
            if (step == null) return;
            long done = 0, goal = 0;
            for (int i = 0; i < step.Goals.Count; i++) { done += Tutorial.GoalDone(c, s, i); goal += step.Goals[i].Count; }
            bool unseen = Tutorial.DialogDue(c, s);
            bool met = Tutorial.StepMet(c, s); // done: waiting for you to hand it in
            long key = (s.Tutorial.Step * 1000003L + done) * 4 + (unseen ? 1 : 0) + (met ? 2 : 0);
            var pose = TutorialScene.Pose(unseen || met || step.IsTalk ? TutorialScene.Wave : TutorialScene.Ledger);
            if (pose != null) hale.Show(pose, TutorialScene.IdleFrame(Time.unscaledTime));
            if (key == stamp) return;
            stamp = key;
            var def = c.Tutorial;
            Art.Set(scene, TutorialScene.Still(step.Scene));
            Ui.SetText(kicker, def.Name.ToUpperInvariant() + " " + (s.Tutorial.Step + 1) + "/" + def.Steps.Count);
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
