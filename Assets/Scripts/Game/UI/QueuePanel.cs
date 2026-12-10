using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Rovlem.Util;

namespace Rovlem.Unity.UI
{
    /// <summary>
    /// The action queue: how much of the 24 hours is planned, the running step with its progress, then the
    /// waiting steps. Each step has a time (−/+/Max) and an optional early stop (N actions / level N), and
    /// can be moved or removed. Steps are added with "+ Queue" on node and monster cards. Runs offline too.
    /// </summary>
    public sealed class QueuePanel : Panel
    {
        readonly Game game;
        readonly VisualElement runningBox;
        readonly VisualElement list;
        readonly Button startBtn, pauseBtn, clearBtn;
        Bar runningBar;
        Label runningText, runningWarn;
        readonly Bar planBar;
        readonly Label planText;
        long planStamp;
        bool dirty = true;
        long statusStamp;
        float nextRowCheck;
        readonly System.Action onQueueChanged;
        /// <summary>Each waiting step's problem and early-stop warning, refreshed in place as levels and speed change.</summary>
        readonly List<RowNotes> rowNotes = new List<RowNotes>();

        sealed class RowNotes
        {
            public QueueEntry Entry;
            public Label Problem, Warn;
        }

        public QueuePanel(Game game) : base("panel", "queue-panel")
        {
            this.game = game;
            onQueueChanged = () => dirty = true;
            game.QueueChanged += onQueueChanged;

            var header = Ui.Header(Art.Badge(Art.Skill("queue"), "Queue", "tone-gold"), "Action queue",
                "Plan up to 24 hours of actions; each runs for its time, then the next starts. Works offline.");
            var btns = Ui.Div("row", "queue-buttons");
            startBtn = Ui.Btn("Start queue", StartClicked, "btn-primary", "btn-small");
            pauseBtn = Ui.Btn("Pause", () => { game.PauseQueue(); dirty = true; }, "btn-secondary", "btn-small");
            clearBtn = Ui.Btn("Clear", () => { game.ClearQueue(); dirty = true; }, "btn-ghost", "btn-small");
            btns.Add(startBtn);
            btns.Add(pauseBtn);
            btns.Add(clearBtn);
            header.Add(btns);
            Root.Add(header);

            var plan = Ui.Div("queue-plan");
            planText = Ui.Text("", "small", "queue-plan-text");
            plan.Add(planText);
            planBar = new Bar("bar-xp");
            planBar.AddToClassList("tone-gold");
            plan.Add(planBar);
            Root.Add(plan);

            runningBox = Ui.Div("card", "queue-running");
            Root.Add(runningBox);
            var scroll = new Carousel("panel-scroll");
            list = Ui.Div("queue-list");
            scroll.Add(list);
            Root.Add(scroll);
        }

        public override void OnShow() { dirty = true; }
        public override void Unbind() { game.QueueChanged -= onQueueChanged; }

        public override void Refresh()
        {
            if (dirty) { dirty = false; Build(); }
            if (Time.unscaledTime >= nextRowCheck)
            {
                nextRowCheck = Time.unscaledTime + 0.5f;
                foreach (var n in rowNotes) FillNotes(n);
            }
            double planned = game.QueueSecondsPlanned, max = QueueEntry.MaxTotalMinutes * 60.0;
            if (new Stamp().Add(Math.Floor(planned / 60)).Changed(ref planStamp))
            {
                Ui.SetText(planText, "Planned " + Format.Minutes((int)Math.Ceiling(planned / 60 - 1e-9)) + " of 24h  ·  " + Format.Minutes(game.QueueMinutesFree) + " free");
                planBar.Set(planned / max);
                planText.EnableInClassList("danger-text", game.QueueMinutesFree < 1);
            }
            var q = game.State.QueueActive;
            if (q != null && runningBar != null)
            {
                runningBar.Set(q.Progress(game.State));
                var st = game.State;
                if (new Stamp().Add(q).Add(Math.Floor(q.Elapsed)).Add(Math.Floor(q.Done)).Add(q.Limit == QueueLimit.Level ? st.Level(q.SkillId) : 0).Changed(ref statusStamp))
                {
                    Ui.SetText(runningText, Status(q));
                    string warn = game.QueueStopWarning(q);
                    Ui.SetText(runningWarn, warn ?? "");
                    Ui.Show(runningWarn, warn != null);
                }
            }
        }

        string Status(QueueEntry q)
        {
            string time = Format.Duration(q.Elapsed) + " / " + Format.Minutes(q.Minutes);
            switch (q.Limit)
            {
                case QueueLimit.Actions: return time + "  ·  " + Format.Whole(q.Done) + " / " + q.Amount + (q.IsCombat ? " kills" : " actions");
                case QueueLimit.Level: return time + "  ·  level " + game.State.Level(q.SkillId) + " / " + q.Amount;
                default: return time;
            }
        }

        float startClicked = -1;

        /// <summary>Start, or Skip once running: a double-click on Start mustn't skip (and drop) the first step.</summary>
        void StartClicked()
        {
            if (game.State.QueueActive != null && Ui.TooSoon(startClicked)) return;
            startClicked = Time.unscaledTime;
            game.StartQueue();
            dirty = true;
        }

        void Build()
        {
            var st = game.State;
            Ui.Show(startBtn, st.Queue.Count > 0);
            Ui.SetText(startBtn, st.QueueActive != null ? "Skip to next" : "Start queue");
            Ui.Show(pauseBtn, st.QueueActive != null);
            Ui.Show(clearBtn, st.Queue.Count > 0);

            runningBox.Clear();
            runningBar = null;
            var q = st.QueueActive;
            if (q == null)
            {
                runningBox.Add(Ui.Text(st.Queue.Count > 0 ? "Paused. Press Start queue to run the steps below." : "Nothing queued. Use \"+ Queue\" on any node, recipe or monster.", "dim"));
            }
            else
            {
                var row = Ui.Div("row");
                row.Add(Icon(q, Art.Px2));
                var c = Ui.Div("header-col");
                c.Add(Ui.Text("NOW", "queue-now"));
                c.Add(Ui.Text(q.What(game.Content), "h2"));
                runningText = Ui.Text("", "dim", "small");
                c.Add(runningText);
                runningWarn = Ui.Text("", "gold-text", "small", "queue-warn");
                c.Add(runningWarn);
                row.Add(c);
                runningBox.Add(row);
                runningBar = new Bar("bar-xp");
                if (q.IsCombat) runningBar.AddToClassList("tone-danger");
                else runningBar.SetColor(Theme.Skill(q.SkillId));
                statusStamp = 0;
                runningBox.Add(runningBar);
            }

            list.Clear();
            rowNotes.Clear();
            for (int i = 0; i < st.Queue.Count; i++) list.Add(Row(i, st.Queue[i]));
            if (st.Queue.Count > 0) list.Add(Ui.Text("Then: idle.", "dim", "small", "queue-end"));
        }

        VisualElement Row(int index, QueueEntry e)
        {
            int i = index;
            var row = Ui.Div("queue-row");
            row.Add(Ui.Text((index + 1).ToString(), "queue-index"));
            row.Add(Icon(e, Art.Px1));
            var c = Ui.Div("header-col");
            c.Add(Ui.Text(e.What(game.Content), "card-title"));
            var notes = new RowNotes { Entry = e, Problem = Ui.Text("", "danger-text", "small"), Warn = Ui.Text("", "gold-text", "small", "queue-warn") };
            c.Add(notes.Problem);
            c.Add(notes.Warn);
            FillNotes(notes);
            rowNotes.Add(notes);
            row.Add(c);

            // Time: −/+ in 15 min (under an hour) or 1 h steps; Max takes all the free time.
            var time = Ui.Div("row", "queue-limit");
            time.Add(Ui.Btn("−", () => game.StepQueuedMinutes(i, -1), "btn-ghost", "btn-small"));
            time.Add(Ui.Text(Format.Minutes(e.Minutes), "queue-time"));
            time.Add(Ui.Btn("+", () => game.StepQueuedMinutes(i, +1), "btn-ghost", "btn-small"));
            time.Add(Ui.Btn("Max", () => game.StepQueuedMinutes(i, 0), "btn-ghost", "btn-small"));
            row.Add(time);

            // Early stop: click to cycle the kind; −/+ change the amount.
            var limit = Ui.Div("row", "queue-limit");
            string stop = e.StopText();
            limit.Add(Ui.Btn(stop.Length == 0 ? "No early stop" : "Stop at " + stop.Substring(4), () => game.CycleQueuedLimit(i), "btn-secondary", "btn-small", "queue-limit-btn"));
            if (e.Limit != QueueLimit.UntilStops)
            {
                limit.Add(Ui.Btn("−", () => game.StepQueuedAmount(i, -1), "btn-ghost", "btn-small"));
                limit.Add(Ui.Btn("+", () => game.StepQueuedAmount(i, +1), "btn-ghost", "btn-small"));
            }
            row.Add(limit);
            row.Add(Ui.Btn("▲", () => { game.MoveQueued(i, -1); }, "btn-ghost", "btn-small"));
            row.Add(Ui.Btn("▼", () => { game.MoveQueued(i, +1); }, "btn-ghost", "btn-small"));
            row.Add(Ui.Btn("✕", () => { game.RemoveQueued(i); }, "btn-ghost", "btn-small"));
            return row;
        }

        void FillNotes(RowNotes n)
        {
            string why = Problem(n.Entry);
            Ui.SetText(n.Problem, why ?? "");
            Ui.Show(n.Problem, why != null);
            string warn = game.QueueStopWarning(n.Entry);
            Ui.SetText(n.Warn, warn ?? "");
            Ui.Show(n.Warn, warn != null);
        }

        /// <summary>Why a step would be skipped right now, or null. Missing materials aren't a problem yet:
        /// an earlier step may make them.</summary>
        string Problem(QueueEntry e)
        {
            string why = game.QueueProblem(e);
            return why == null || why == "Missing materials" ? null : why + " (will be skipped)";
        }

        VisualElement Icon(QueueEntry e, int px)
        {
            var tex = e.IsCombat ? Art.ForWiki(game.Content, WikiKind.Monster, e.MonsterId) : Art.ForWiki(game.Content, WikiKind.Node, e.NodeId);
            var icon = Art.Sprite(tex, px, e.What(game.Content), "queue-icon");
            return e.IsCombat ? HoverCard.Attach(icon, WikiKind.Monster, e.MonsterId) : HoverCard.Attach(icon, WikiKind.Node, e.NodeId);
        }
    }
}
