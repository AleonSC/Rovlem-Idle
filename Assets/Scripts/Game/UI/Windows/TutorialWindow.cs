using System;
using System.Collections.Generic;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The tutorial's dialog (Tutorial.cs): Foreman Hale's lines for the step you're on, its objective and reward, and
    /// the main button ("Let's go"; on a Talk step it finishes the step). Once a goal step's goals are met it's the
    /// hand-in instead: your line, the goals done, and the hand-in button (the next step's dialog follows). Opens by
    /// itself when a step begins, and from the sidebar tracker. The lines show one at a time ("Next"); the objective,
    /// reward and the step's button come with the last. "Skip tutorial" asks once more before it skips.
    /// </summary>
    public static class TutorialWindow
    {
        /// <summary>Open the current step's dialog. <paramref name="open"/> shows a sidebar page (the step's Opens).
        /// Returns the popup layer, or null when there's no step.</summary>
        public static VisualElement Open(VisualElement from, Game game, Toasts toasts, Action<string> open)
        {
            var c = game.Content;
            var def = c.Tutorial;
            var step = Tutorial.Current(c, game.State);
            if (def == null || step == null) return null;
            game.MarkTutorialSeen(); // closing it with ✕ is fine: the tracker opens it again
            int index = game.State.Tutorial.Step;
            var npc = c.Npc(def.NpcId);

            var sub = Ui.Div("row", "tutorial-sub");
            sub.Add(Ui.Text((npc != null ? npc.Name + " · " + npc.Title : ""), "dim", "small"));
            var body = Ui.Div("tutorial-body");

            var steps = Ui.Div("row", "tutorial-steps");
            Label kickText;
            steps.Add(Banner.Kicker("STEP " + (index + 1) + " OF " + def.Steps.Count, out kickText, "tutorial-kicker"));
            var dots = Ui.Div("row", "tutorial-dots");
            for (int i = 0; i < def.Steps.Count; i++)
            {
                if (i > 0) dots.Add(Ui.Div("tutorial-dot-link"));
                var d = Banner.Diamond("tutorial-dot");
                d.EnableInClassList("done", i < index);
                d.EnableInClassList("current", i == index);
                dots.Add(d);
            }
            steps.Add(dots);
            body.Add(steps);

            // The lines come one at a time ("Next"); the objective, reward and the step's own button after the last.
            bool handIn = Tutorial.StepMet(c, game.State);
            var lines = new List<VisualElement>();
            var typing = new List<Typewriter>(); // each line writes itself out as it shows (Typewriter)
            if (handIn)
            {
                lines.Add(Line(game, new DialogueLine(DialogueLine.Player, step.DoneLine), typing));
                lines.Add(Line(game, new DialogueLine(def.NpcId, step.DoneReply), typing));
            }
            else foreach (var l in step.Lines) lines.Add(Line(game, l, typing));
            foreach (var l in lines) body.Add(l);
            var rest = new List<VisualElement>(); // shown with the last line

            VisualElement layer = null;
            if (!step.IsTalk)
            {
                var row = Ui.Div("row", "tutorial-objective-row");
                var goals = Ui.Div("tutorial-goals");
                for (int i = 0; i < step.Goals.Count; i++) goals.Add(GoalRow(game, step, i));
                row.Add(goals);
                row.Add(RewardBox(c, step));
                var section = Banner.Section("OBJECTIVE", null, "tutorial-section");
                body.Add(section);
                body.Add(row);
                rest.Add(section);
                rest.Add(row);
            }
            else if (step.Coins > 0 || step.Items.Count > 0)
            {
                var row = Ui.Div("row", "tutorial-objective-row", "talk");
                row.Add(RewardBox(c, step));
                body.Add(row);
                rest.Add(row);
            }

            var foot = Ui.Div("row", "tutorial-foot");
            Button skip = null;
            bool asked = false;
            skip = Ui.Btn("Skip tutorial", () =>
            {
                if (!asked)
                {
                    asked = true;
                    Ui.SetText(skip, "Skip? Click again");
                    return;
                }
                game.SkipTutorial();
                toasts.Show("Tutorial skipped: everything is open in the sidebar", "toast-info");
                Popup.Dismiss(layer);
            }, "btn-ghost", "btn-small", "tutorial-skip");
            HoverCard.Hint(skip, "Open everything now and skip the rest of First Day (its rewards too). Also in Settings.");
            foot.Add(skip);
            foot.Add(Ui.Div("spacer"));
            string label = (handIn ? step.DoneButton : step.Button).ToUpperInvariant();
            int shown = 1;
            Button go = null;
            Action show = () =>
            {
                for (int i = 0; i < lines.Count; i++) Ui.Show(lines[i], i < shown);
                bool last = shown >= lines.Count;
                foreach (var e in rest) Ui.Show(e, last);
                Ui.SetText(go, last ? label : "NEXT");
            };
            go = Ui.Btn(label, () =>
            {
                if (typing[shown - 1].Typing) { typing[shown - 1].Finish(); return; } // first click: finish the line
                if (shown < lines.Count)
                {
                    shown++;
                    show();
                    typing[shown - 1].Play(); // fades in and writes itself out
                    return;
                }
                string opens = handIn ? null : step.Opens; // a hand-in: the next step's dialog opens next
                game.TutorialContinue();
                Popup.Dismiss(layer);
                if (opens != null && open != null) open(opens);
            }, "btn-primary", "tutorial-go");
            foot.Add(Banner.Ribbon(go, "tutorial-ribbon"));
            body.Add(foot);
            show();
            typing[0].Play();

            layer = Popup.Open(from, Art.Load("Quests", "npc_" + def.NpcId), def.Name, sub, body, "tutorial-window");
            return layer;
        }

        /// <summary>"[portrait] FOREMAN HALE: text"; the player's lines sit on the right. Its text writes itself out
        /// (added to <paramref name="typing"/>; played when the line shows).</summary>
        internal static VisualElement Line(Game game, DialogueLine l, List<Typewriter> typing)
        {
            var c = game.Content;
            bool you = l.Speaker == DialogueLine.Player;
            var npc = c.Npc(l.Speaker);
            string name = you ? "You" : npc != null ? npc.Name : l.Speaker;
            var row = Ui.Div("row", "tutorial-line");
            row.EnableInClassList("you", you);
            var tex = you ? Art.Load("Characters", "player") : Art.Load("Quests", "npc_" + l.Speaker);
            row.Add(Banner.Well(Art.Sprite(tex, Art.Px1, name, "tutorial-portrait"), "tutorial-portrait-well"));
            var bubble = Ui.Div("tutorial-bubble");
            bubble.Add(Ui.Text(name.ToUpperInvariant(), "tutorial-speaker"));
            var text = Ui.Text("", "tutorial-text");
            bubble.Add(text);
            row.Add(bubble);
            typing.Add(new Typewriter(row, bubble, text, Dialogue.Fill(c, game.State, l.Text), you));
            return row;
        }

        /// <summary>One goal: its icon, label, a bar and "3 / 10".</summary>
        static VisualElement GoalRow(Game game, TutorialStep step, int i)
        {
            var g = step.Goals[i];
            long done = Tutorial.GoalDone(game.Content, game.State, i);
            var row = Ui.Div("row", "tutorial-goal");
            row.EnableInClassList("met", done >= g.Count);
            row.Add(Banner.Well(Art.Sprite(GoalIcon(g), Art.Px1, g.Label, "tutorial-goal-icon"), "tutorial-goal-well"));
            var col = Ui.Div("tutorial-goal-col");
            col.Add(Ui.Text(g.Label, "h2", "tutorial-goal-label"));
            var bar = new Bar("tutorial-goal-bar");
            bar.Set(g.Count > 0 ? (double)done / g.Count : 0);
            if (g.SkillId != null) bar.SetColor(Theme.Skill(g.SkillId));
            col.Add(bar);
            row.Add(col);
            row.Add(Ui.Text(Format.Whole(done) + " / " + Format.Whole(g.Count), "tutorial-goal-count"));
            return row;
        }

        internal static UnityEngine.Texture2D GoalIcon(TutorialGoal g)
        {
            if (g.ItemId != null) return Art.Item(g.ItemId);
            if (g.MonsterId != null) return Art.Monster(g.MonsterId);
            return Art.Skill(g.SkillId);
        }

        /// <summary>REWARD: the step's coins, items and what it opens.</summary>
        static VisualElement RewardBox(GameContent c, TutorialStep step)
        {
            var box = Ui.Div("tutorial-reward");
            box.Add(Ui.Text("REWARD", "tutorial-reward-caps"));
            if (step.Coins > 0)
            {
                var coins = Ui.Div("row", "tutorial-reward-coins");
                coins.Add(Art.Sprite(Art.Item(ItemIds.Coins), 16, "Coins", "tutorial-reward-icon"));
                coins.Add(Ui.Text(Format.Whole(step.Coins), "tutorial-reward-num"));
                coins.Add(Ui.Text("coins", "tutorial-reward-word"));
                box.Add(coins);
            }
            foreach (var it in step.Items)
            {
                var row = Ui.Div("row", "tutorial-reward-coins");
                row.Add(Art.Sprite(Art.Item(it.ItemId), 16, c.ItemName(it.ItemId), "tutorial-reward-icon"));
                row.Add(Ui.Text(Format.Whole(it.Count), "tutorial-reward-num"));
                row.Add(Ui.Text(c.ItemName(it.ItemId), "tutorial-reward-word"));
                box.Add(row);
            }
            string opens = OpensText(c, step);
            if (opens != null) box.Add(Ui.Text(opens, "dim", "small", "tutorial-reward-opens"));
            return box;
        }

        /// <summary>"+ Mining opens", "+ Fishing and Cooking open", "+ Everything opens" (the last step).</summary>
        static string OpensText(GameContent c, TutorialStep step)
        {
            if (c.Tutorial.Steps[c.Tutorial.Steps.Count - 1] == step) return "+ Everything opens";
            var names = new List<string>();
            foreach (var k in step.Reveals)
            {
                var sk = c.Skill(k);
                if (sk != null && sk.Kind == SkillKind.Combat) continue; // they come with Combat
                if (k == Tutorial.Gear) continue;
                names.Add(sk != null ? sk.Name : char.ToUpperInvariant(k[0]) + k.Substring(1));
            }
            if (names.Count == 0) return null;
            return "+ " + (names.Count == 1 ? names[0] + " opens" : string.Join(", ", names.GetRange(0, names.Count - 1).ToArray()) + " and " + names[names.Count - 1] + " open");
        }
    }
}
