using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The action queue: how much of the 24 hours is planned, the running step with its progress, then the
    /// waiting steps. Each step has a time (−/+/Max) and an optional early stop (N actions / level N), and
    /// can be moved or removed. Steps are added with "+ Queue" on node and monster cards. Runs offline too.
    /// </summary>
    public sealed class QueuePanel : Panel
    {
        readonly Game game;
        readonly VisualElement runningBox, runningBody;
        readonly VisualElement list;
        readonly Button startBtn, pauseBtn, clearBtn;
        Bar runningBar;
        Label runningText, runningWarn;
        VisualElement runningWarnRow;
        readonly VisualElement planBar;
        readonly Label planTime, planFree;
        /// <summary>The planned strip's segments: the running step's time left (if any) first, then each waiting step.</summary>
        readonly List<VisualElement> planSegs = new List<VisualElement>();
        long planStamp;
        bool dirty = true;
        long statusStamp;
        Throttle rowCheck;
        readonly System.Action onQueueChanged;
        /// <summary>Each waiting step's problem and early-stop warning, refreshed in place as levels and speed change.</summary>
        readonly List<RowNotes> rowNotes = new List<RowNotes>();

        sealed class RowNotes
        {
            public QueueEntry Entry;
            public Label Problem, Warn;
            public VisualElement WarnRow;
        }

        public QueuePanel(Game game) : base("panel", "queue-panel")
        {
            this.game = game;
            onQueueChanged = () => dirty = true;
            game.QueueChanged += onQueueChanged;

            // Banner header: the queue's art in a gold frame, title and subtitle, then the buttons on the right.
            var header = Ui.Div("panel-header", "queue-head");
            header.Add(Banner.Frame(Art.Sprite(Art.Skill("queue"), 0, "Queue", "queue-head-icon"), "queue-head-frame"));
            var col = Ui.Div("header-col");
            col.Add(Ui.Text("Action queue", "h1"));
            col.Add(Ui.Text("Plan up to 24 hours of actions; each runs for its time, then the next starts. Works offline.", "dim", "small"));
            header.Add(col);
            var btns = Ui.Div("row", "queue-buttons");
            startBtn = Ui.Btn("Start queue", StartClicked, "btn-primary");
            pauseBtn = Ui.Btn("Pause", () => { game.PauseQueue(); dirty = true; });
            clearBtn = Ui.Btn("Clear", () => { game.ClearQueue(); dirty = true; }, "btn-ghost");
            btns.Add(startBtn);
            btns.Add(pauseBtn);
            btns.Add(clearBtn);
            header.Add(btns);
            Root.Add(header);

            // Planned strip: PLANNED 8h 42m  of 24h · 15h 18m free, over a bar with one segment per step.
            var plan = Banner.DimCard("queue-plan");
            var line = Ui.Div("queue-plan-line");
            line.Add(Ui.Text("PLANNED", "queue-plan-label"));
            planTime = Ui.Text("", "queue-plan-time");
            line.Add(planTime);
            planFree = Ui.Text("", "queue-plan-free");
            line.Add(planFree);
            plan.Add(line);
            planBar = Ui.Div("queue-plan-bar");
            plan.Add(planBar);
            Root.Add(plan);

            runningBox = Banner.Card("queue-running");
            runningBody = Ui.Div("queue-running-body");
            runningBox.Add(runningBody);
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
            if (rowCheck.Due(0.5f)) foreach (var n in rowNotes) FillNotes(n);
            double planned = game.QueueSecondsPlanned;
            if (new Stamp().Add(Math.Floor(planned / 60)).Add(planSegs.Count).Changed(ref planStamp))
            {
                Ui.SetText(planTime, Format.Minutes((int)Math.Ceiling(planned / 60 - 1e-9)));
                Ui.SetText(planFree, "of 24h · " + Format.Minutes(game.QueueMinutesFree) + " free");
                planFree.EnableInClassList("danger-text", game.QueueMinutesFree < 1);
                SizePlanSegments();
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
                    Ui.Show(runningWarnRow, warn != null);
                }
            }
        }

        string Status(QueueEntry q)
        {
            string time = Format.Duration(q.Elapsed) + " / " + Format.Minutes(q.Minutes);
            switch (q.Limit)
            {
                case QueueLimit.Actions: return time + " · " + Format.Whole(q.Done) + " / " + Format.Whole(q.Amount) + (q.IsCombat ? " kills" : " actions");
                case QueueLimit.Level: return time + " · level " + game.State.Level(q.SkillId) + " / " + q.Amount;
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

            BuildPlanSegments();
            planStamp = 0;

            runningBody.Clear();
            runningBar = null;
            var q = st.QueueActive;
            runningBox.EnableInClassList("idle", q == null);
            if (q == null)
            {
                // Nothing running: a centred card with the queue's art in a well, a title and a hint.
                runningBody.Add(Banner.Well(Art.Sprite(Art.Skill("queue"), 0, "Queue", "queue-idle-icon"), "queue-idle-well"));
                bool paused = st.Queue.Count > 0;
                runningBody.Add(Ui.Text(paused ? "Paused" : "Nothing queued", "queue-idle-title"));
                runningBody.Add(Ui.Text(paused ? "Press Start queue to run the steps below." : "Use \"+ Queue\" on any node, recipe or monster.", "dim", "small", "queue-idle-hint"));
            }
            else
            {
                var row = Ui.Div("queue-now-row");
                row.Add(Banner.Frame(Icon(q, "queue-now-icon"), "queue-now-frame"));
                var c = Ui.Div("queue-now-col");
                var kick = Ui.Div("queue-now-kicker");
                kick.Add(Banner.Gem("queue-now-gem"));
                kick.Add(Ui.Text("NOW", "queue-now"));
                c.Add(kick);
                c.Add(Ui.Text(q.What(game.Content), "queue-now-name"));
                runningText = Ui.Text("", "queue-now-status");
                c.Add(runningText);
                row.Add(c);
                string stop = q.StopText();
                if (stop.Length > 0) row.Add(Banner.Tag("STOP AT " + stop.Substring(4).ToUpperInvariant(), "dim", "queue-now-stop"));
                runningBody.Add(row);
                runningBar = new Bar("queue-now-bar");
                if (q.IsCombat) runningBar.AddToClassList("tone-danger");
                else runningBar.SetColor(Theme.Skill(q.SkillId));
                runningBody.Add(runningBar);
                runningWarnRow = WarnRow(out runningWarn);
                runningBody.Add(runningWarnRow);
                statusStamp = 0;
            }

            list.Clear();
            rowNotes.Clear();
            if (st.Queue.Count == 0) return;
            list.Add(Banner.Section("Up next", st.Queue.Count == 1 ? "1 step" : st.Queue.Count + " steps", "queue-section"));
            for (int i = 0; i < st.Queue.Count; i++) list.Add(Row(i, st.Queue[i]));
            var end = Ui.Div("queue-end");
            end.Add(Banner.Gem("queue-end-gem"));
            end.Add(Ui.Text("Then: idle.", "dim", "small"));
            list.Add(end);
        }

        /// <summary>One segment per step in the planned strip, coloured by its skill (combat red).</summary>
        void BuildPlanSegments()
        {
            planBar.Clear();
            planSegs.Clear();
            var st = game.State;
            if (st.QueueActive != null) AddPlanSegment(st.QueueActive);
            foreach (var e in st.Queue) AddPlanSegment(e);
        }

        void AddPlanSegment(QueueEntry e)
        {
            var seg = Ui.Div("queue-plan-seg");
            seg.EnableInClassList("first", planSegs.Count == 0);
            if (e.IsCombat) seg.AddToClassList("combat");
            else seg.style.backgroundColor = Theme.Skill(e.SkillId); // content colour (as Bar.SetColor)
            seg.userData = e;
            planBar.Add(seg);
            planSegs.Add(seg);
        }

        /// <summary>Width = the step's minutes out of the 24 hours (the running step: its time left).</summary>
        void SizePlanSegments()
        {
            var active = game.State.QueueActive;
            foreach (var seg in planSegs)
            {
                var e = (QueueEntry)seg.userData;
                double sec = e == active ? e.SecondsLeft : e.Minutes * 60.0;
                seg.style.width = Length.Percent((float)Math.Max(0, Math.Min(100, sec / (QueueEntry.MaxTotalMinutes * 60.0) * 100)));
            }
        }

        /// <summary>"◆ 500 actions takes about 52m: ..." in gold; hidden until there is a warning.</summary>
        static VisualElement WarnRow(out Label text)
        {
            var row = Ui.Div("queue-warn");
            row.Add(Banner.Gem("queue-warn-gem"));
            text = Ui.Text("", "queue-warn-text");
            row.Add(text);
            Ui.Show(row, false);
            return row;
        }

        VisualElement Row(int index, QueueEntry e)
        {
            int i = index;
            var row = Ui.Div("queue-row");
            var idx = Ui.Div("queue-index");
            idx.Add(Ui.Div("queue-index-gem"));
            idx.Add(Ui.Text((index + 1).ToString(), "queue-index-num"));
            row.Add(idx);
            row.Add(Banner.Well(Icon(e, "queue-row-icon"), "queue-row-well"));
            var c = Ui.Div("queue-row-text");
            c.Add(Ui.Text(e.What(game.Content), "queue-row-name"));
            var notes = new RowNotes { Entry = e, Problem = Ui.Text("", "danger-text", "queue-row-problem") };
            notes.WarnRow = WarnRow(out notes.Warn);
            c.Add(notes.Problem);
            c.Add(notes.WarnRow);
            FillNotes(notes);
            rowNotes.Add(notes);
            row.Add(c);

            // Time: −/+ in 15 min (under an hour) or 1 h steps; Max takes all the free time.
            var time = Ui.Div("queue-stepper", "queue-time-stepper");
            time.Add(Ui.IconBtn("icon_minus", () => game.StepQueuedMinutes(i, -1), "Less time", "queue-pm", "first"));
            time.Add(Ui.Text(Format.Minutes(e.Minutes), "queue-time"));
            time.Add(Ui.IconBtn("icon_plus", () => game.StepQueuedMinutes(i, +1), "More time", "queue-pm"));
            time.Add(HoverCard.Hint(Ui.Btn("Max", () => game.StepQueuedMinutes(i, 0), "btn-ghost", "btn-small", "queue-max"), "Use all the free time"));
            row.Add(time);

            // Early stop: click to cycle the kind; −/+ change the amount.
            var limit = Ui.Div("queue-stepper", "queue-stop");
            string stop = e.StopText();
            var stopBtn = Ui.Btn(stop.Length == 0 ? "No early stop" : "Stop at " + stop.Substring(4), () => game.CycleQueuedLimit(i), "btn-small", "queue-stop-btn", "first");
            stopBtn.EnableInClassList("set", stop.Length > 0);
            limit.Add(HoverCard.Hint(stopBtn, "Stop early: after a number of actions, at a level, or not at all"));
            if (e.Limit != QueueLimit.UntilStops)
            {
                limit.Add(Ui.IconBtn("icon_minus", () => game.StepQueuedAmount(i, -1), "Stop sooner", "queue-pm"));
                limit.Add(Ui.IconBtn("icon_plus", () => game.StepQueuedAmount(i, +1), "Stop later", "queue-pm"));
            }
            else limit.Add(Ui.Div("queue-stop-spacer"));
            row.Add(limit);

            var moves = Ui.Div("queue-stepper", "queue-moves");
            moves.Add(Ui.IconBtn("chevron_up", () => { game.MoveQueued(i, -1); }, "Move up", "first"));
            moves.Add(Ui.IconBtn("chevron_down", () => { game.MoveQueued(i, +1); }, "Move down"));
            moves.Add(Ui.CloseBtn(() => { game.RemoveQueued(i); }, "Remove from queue"));
            row.Add(moves);
            return row;
        }

        void FillNotes(RowNotes n)
        {
            string why = Problem(n.Entry);
            Ui.SetText(n.Problem, why ?? "");
            Ui.Show(n.Problem, why != null);
            string warn = game.QueueStopWarning(n.Entry);
            Ui.SetText(n.Warn, warn ?? "");
            Ui.Show(n.WarnRow, warn != null);
        }

        /// <summary>Why a step would be skipped right now, or null. Missing materials aren't a problem yet:
        /// an earlier step may make them.</summary>
        string Problem(QueueEntry e)
        {
            string why = game.QueueProblem(e);
            return why == null || why == "Missing materials" ? null : why + " (will be skipped)";
        }

        /// <summary>The step's art (sized in USS by <paramref name="cls"/>), with its wiki hover card.</summary>
        VisualElement Icon(QueueEntry e, string cls)
        {
            var tex = e.IsCombat ? Art.ForWiki(game.Content, WikiKind.Monster, e.MonsterId) : Art.ForWiki(game.Content, WikiKind.Node, e.NodeId);
            var icon = Art.Sprite(tex, 0, e.What(game.Content), cls);
            return e.IsCombat ? HoverCard.Attach(icon, WikiKind.Monster, e.MonsterId) : HoverCard.Attach(icon, WikiKind.Node, e.NodeId);
        }
    }
}
