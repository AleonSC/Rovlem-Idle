using System;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The tutorial's tracker card (sidebar, above the Gains tray; portrait: over the tab bar): Hale's portrait,
    /// "FIRST DAY · 2/7", the objective, a bar and the count. Click to reopen the step's dialog. Hidden once the
    /// tutorial is over.
    /// </summary>
    public sealed class TutorialTracker
    {
        public readonly VisualElement Root;
        readonly VisualElement portrait;
        readonly Label kicker, objective, note, count;
        readonly Bar bar;
        long stamp = long.MinValue;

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
            Ui.Show(Root, step != null);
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
            bar.Set(goal > 0 ? (double)done / goal : 1);
            var npc = c.Npc(def.NpcId);
            string who = npc != null ? npc.Name.Substring(npc.Name.LastIndexOf(' ') + 1) : "the foreman";
            bool talk = step.IsTalk || unseen || met;
            Ui.SetText(note, met ? "Done! Talk to " + who : talk ? "Talk to " + who : "Then talk to " + who);
            Ui.SetText(count, goal > 0 ? Format.Whole(done) + " / " + Format.Whole(goal) : "");
            Root.EnableInClassList("waiting", talk); // gold: Hale has something to say, or waits for your hand-in
        }
    }
}
