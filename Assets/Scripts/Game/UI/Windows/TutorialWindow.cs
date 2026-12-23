using System;
using System.Collections.Generic;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The tutorial's dialog (Tutorial.cs; mockups/first-day-living): the day's trail of steps, the step's place with Hale
    /// and you in it (<see cref="TutorialScene"/>), his lines, what to do and its pay, and
    /// the main button ("Let's go"; on a Talk step it finishes the step). Once a goal step's goals are met it's the
    /// hand-in instead: your line, the goals done, and the hand-in button (the next step's dialog follows). Opens by
    /// itself when a step begins, and from the sidebar tracker. The lines show one at a time ("Next") in one box; the job,
    /// its pay and the step's button come with the last. "Skip tutorial" asks once more before it skips.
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
            bool handIn = Tutorial.StepMet(c, game.State);
            VisualElement layer = null;

            var card = Card(def.Name, "tutorial-window");
            var scroll = new Carousel("modal-scroll", "fd-scroll") { FitContent = true }; // on short phone screens
            card.Add(scroll);
            card.Add(Ui.CloseBtn(() => Popup.Dismiss(layer), "Close", "fd-close"));
            var body = Ui.Div("fd-body");
            scroll.Add(body);
            body.Add(TutorialTrail.Build(def, index));
            var scene = new TutorialScene(step.Scene, step.Place);
            body.Add(scene.Root);

            // The lines come one at a time ("Next") in one box; the job, its pay and the step's own button with the last.
            var says = new List<DialogueLine>();
            if (handIn)
            {
                says.Add(new DialogueLine(DialogueLine.Player, step.DoneLine));
                says.Add(new DialogueLine(def.NpcId, step.DoneReply));
            }
            else says.AddRange(step.Lines);
            var lines = new List<VisualElement>();
            var typing = new List<Typewriter>(); // each line writes itself out as it shows (Typewriter)
            for (int i = 0; i < says.Count; i++) lines.Add(Talk(game, says[i], i, says.Count, typing));
            foreach (var l in lines) body.Add(l);
            var rest = Ui.Div("row", "fd-job"); // shown with the last line
            rest.EnableInClassList("talk", step.IsTalk);
            if (!step.IsTalk)
            {
                var goals = Ui.Div("tutorial-goals");
                for (int i = 0; i < step.Goals.Count; i++) goals.Add(GoalRow(game, step, i));
                rest.Add(goals);
            }
            rest.Add(Pay(c, step));
            body.Add(rest);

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
                toasts.Show("Tutorial skipped: everything is open in the skill bar", "toast-info");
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
                int at = shown - 1;
                for (int i = 0; i < lines.Count; i++) Ui.Show(lines[i], i == at);
                bool last = shown >= lines.Count;
                Ui.Show(rest, last);
                Ui.SetText(go, last ? label : "NEXT");
                bool you = says[at].Speaker == DialogueLine.Player;
                var goods = handIn && !you ? HandedOver(step) : null;
                scene.Speak(you, Pose(step, says, at, handIn, index), () => typing[at].Typing);
                if (goods != null) scene.HandOver(GoalIcon(goods), (int)Math.Min(3, goods.Count));
                typing[at].Play(); // fades in and writes itself out
            };
            go = Ui.Btn(label, () =>
            {
                if (typing[shown - 1].Typing) { typing[shown - 1].Finish(); return; } // first click: finish the line
                if (shown < lines.Count)
                {
                    shown++;
                    show();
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

            layer = Popup.OpenCard(from, card);
            return layer;
        }

        /// <summary>First Day's card: square and gold, its name on a plank across the top edge.</summary>
        internal static VisualElement Card(string title, params string[] classes)
        {
            var card = Banner.Card("card", "modal", "popup", "fd");
            foreach (var c in classes) card.AddToClassList(c);
            var head = Ui.Div("fd-plank-row");
            head.pickingMode = PickingMode.Ignore;
            head.Add(Banner.Plank(title.ToUpperInvariant(), false, "banner-head-plank", "fd-plank"));
            card.Add(head);
            return card;
        }

        /// <summary>How Hale stands for a line: he waves you in, and off at the end; holds his hand out for what you bring;
        /// points as he sends you to work; else he reads from his day book, pointing on every other line of his.</summary>
        static string Pose(TutorialStep step, List<DialogueLine> says, int at, bool handIn, int index)
        {
            if (handIn) return HandedOver(step) != null ? TutorialScene.Take : TutorialScene.Ledger;
            bool last = at == says.Count - 1;
            if (index == 0 && at == 0 || last && step.IsTalk) return TutorialScene.Wave;
            if (last) return TutorialScene.Point;
            int his = 0;
            for (int i = 0; i < at; i++) if (says[i].Speaker != DialogueLine.Player) his++;
            return his % 2 == 1 ? TutorialScene.Point : TutorialScene.Ledger;
        }

        /// <summary>The goal whose goods you show Hale at the hand-in: the last thing made or gathered. Null when there's
        /// nothing to carry (a fight, a sale, the hen in her pen).</summary>
        static TutorialGoal HandedOver(TutorialStep step)
        {
            TutorialGoal goods = null;
            foreach (var g in step.Goals) if (g.ItemId != null && g.NodeId != null && g.Place == null) goods = g;
            return goods;
        }

        /// <summary>A line in the box under the scene: the speaker's name on a tab (gold at the left; yours steel at the
        /// right), the words, "2 of 5" and a ◆ while there are more.</summary>
        internal static VisualElement Talk(Game game, DialogueLine l, int i, int of, List<Typewriter> typing)
        {
            var c = game.Content;
            bool you = l.Speaker == DialogueLine.Player;
            var npc = c.Npc(l.Speaker);
            var box = Banner.Card("fd-talk");
            box.EnableInClassList("you", you);
            box.Add(Ui.Text((you ? "You" : npc != null ? npc.Name : l.Speaker).ToUpperInvariant(), "fd-talk-who"));
            var text = Ui.Text("", "fd-talk-text");
            box.Add(text);
            if (of > 1)
            {
                var foot = Ui.Div("row", "fd-talk-foot");
                foot.Add(Ui.Text((i + 1) + " of " + of, "fd-talk-count"));
                if (i < of - 1) foot.Add(Banner.Gem("fd-talk-more"));
                box.Add(foot);
            }
            typing.Add(new Typewriter(text, box, text, Dialogue.Fill(c, game.State, l.Text), you));
            return box;
        }

        /// <summary>The plain dialogs' line (declining the offer, the UI tour's): "[portrait] FOREMAN HALE: text"; the player's lines sit on the right. Its text writes itself out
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

        /// <summary>The step's pay, a tile each: its coins and what it opens.</summary>
        static VisualElement Pay(GameContent c, TutorialStep step)
        {
            var row = Ui.Div("row", "fd-pay");
            if (step.Coins > 0) row.Add(PayTile(Art.Item(ItemIds.Coins), Format.Whole(step.Coins), "coins", false));
            if (c.Tutorial.Steps[c.Tutorial.Steps.Count - 1] == step)
            {
                row.Add(PayTile(Art.Load("Ui", "unlock"), "Everything", "opens", true));
                return row;
            }
            foreach (var k in step.Reveals)
            {
                var sk = c.Skill(k);
                if (sk != null && sk.Kind == SkillKind.Combat) continue; // they come with Combat
                if (k == Tutorial.Gear) continue;
                row.Add(PayTile(Art.Skill(k), sk != null ? sk.Name : char.ToUpperInvariant(k[0]) + k.Substring(1), "opens", true));
            }
            return row;
        }

        static VisualElement PayTile(UnityEngine.Texture2D icon, string what, string word, bool opens)
        {
            var tile = Ui.Div("fd-pay-tile");
            tile.EnableInClassList("opens", opens);
            tile.Add(Art.Sprite(icon, 0, what, "fd-pay-icon"));
            tile.Add(Ui.Text(what, "fd-pay-what"));
            tile.Add(Ui.Text(word, "fd-pay-word"));
            return tile;
        }
    }
}
