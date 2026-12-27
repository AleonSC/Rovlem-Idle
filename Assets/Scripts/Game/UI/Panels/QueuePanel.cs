using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The action queue (mockups/queue-rework): a 24-hour timeline (one segment per step with its art, solid up to the
    /// expected finish, faded for the rest of its time cap), the running step with you at work on it (<see cref="QueueStrip"/>: you
    /// walk on to the next one's place as it starts) over its goal and time cap side by side, the page wearing that place's
    /// backdrop (<see cref="QueueBackdrop"/>), then the waiting steps, one line each (goal chip, cap chip, estimate). Edit opens a step's editor inline
    /// (QueuePanel.Editor.cs): its goal (time only, level, a count, until found) and time cap. Runs offline too.
    /// </summary>
    public sealed partial class QueuePanel : Panel
    {
        readonly Game game;
        readonly VisualElement runningBox, runningBody;
        readonly VisualElement list;
        readonly QueueStrip strip;
        readonly QueueBackdrop backdrop;
        readonly Button startBtn, pauseBtn, clearBtn;
        readonly VisualElement track;
        readonly Label planTime, planFree, planEnd, intro;
        readonly VisualElement ticks;
        readonly Button hourBtn;
        int ticksFor = -1;
        readonly List<PlanSeg> planSegs = new List<PlanSeg>();
        long planStamp;
        bool dirty = true;
        long statusStamp;
        Throttle rowCheck, planCheck, hourCheck;
        readonly System.Action onQueueChanged;
        readonly List<RowNotes> rowNotes = new List<RowNotes>();
        /// <summary>The waiting step whose editor is open (by reference, so it stays open when moved).</summary>
        QueueEntry editing;

        // The running step's goal and time cap boxes.
        Bar goalBar, capBar;
        Label goalValue, goalLeft, capValue, runningWarn;
        VisualElement runningWarnRow;

        sealed class PlanSeg
        {
            public QueueEntry Entry;
            public VisualElement Root, Fill;
            public Label Text;
        }

        sealed class RowNotes
        {
            public QueueEntry Entry;
            public Label Problem, Warn, Eta;
            public VisualElement WarnRow;
        }

        public QueuePanel(Game game) : base("panel", "queue-panel")
        {
            this.game = game;
            onQueueChanged = () => dirty = true;
            game.QueueChanged += onQueueChanged;

            VisualElement btns, col;
            var header = Banner.Head(Art.Sprite(Art.Skill("queue"), 0, "Queue"), "Action queue", out btns, out col, "queue-head");
            intro = Ui.Text("", "dim", "small");
            col.Add(intro);
            btns.AddToClassList("queue-buttons");
            startBtn = Ui.Btn("Start queue", StartClicked, "btn-primary");
            pauseBtn = Ui.Btn("Pause", () => { game.PauseQueue(); dirty = true; });
            clearBtn = Ui.Btn("Clear", () => { game.ClearQueue(); dirty = true; }, "btn-ghost");
            btns.Add(startBtn);
            btns.Add(pauseBtn);
            btns.Add(clearBtn);
            Root.Add(header);

            // Timeline: PLANNED 16h 22m  at most, of 24h · 7h 38m free ... expected done in 13h 10m, the track, hour ticks.
            var plan = Banner.DimCard("queue-plan");
            var line = Ui.Div("queue-plan-line");
            line.Add(Ui.Text("PLANNED", "queue-plan-label"));
            planTime = Ui.Text("", "queue-plan-time");
            line.Add(planTime);
            planFree = Ui.Text("", "queue-plan-free");
            line.Add(planFree);
            planEnd = Ui.Text("", "queue-plan-end");
            line.Add(planEnd);
            // Buy one more hour of queue (GameRules.QueueHourCost), up to the 24-hour offline limit.
            hourBtn = Ui.Btn("", () => { string why; game.BuyQueueHour(out why); }, "btn-small", "queue-hour-btn");
            line.Add(hourBtn);
            plan.Add(line);
            track = Ui.Div("queue-track");
            plan.Add(track);
            ticks = Ui.Div("queue-ticks");
            plan.Add(ticks);
            var legend = Ui.Div("queue-legend");
            legend.Add(Ui.Div("queue-legend-solid"));
            legend.Add(Ui.Text("expected time to the goal", "queue-legend-text"));
            legend.Add(Ui.Div("queue-legend-faded"));
            legend.Add(Ui.Text("rest of the time cap (only if the goal runs long)", "queue-legend-text"));
            plan.Add(legend);
            var scroll = new Carousel("panel-scroll"); // everything under the head: the scene leaves a small screen no room for a list of its own
            Root.Add(scroll);
            scroll.Add(plan);

            runningBox = Banner.Card("queue-running");
            strip = new QueueStrip(game);
            runningBox.Add(strip.Root);
            runningBody = Ui.Div("queue-running-body");
            runningBox.Add(runningBody);
            scroll.Add(runningBox);
            list = Ui.Div("queue-list");
            scroll.Add(list);
            backdrop = new QueueBackdrop(game, Root);
        }

        public override void OnShow() { dirty = true; }
        public override void Unbind()
        {
            game.QueueChanged -= onQueueChanged;
            strip.Unbind();
        }

        public override void SetPortrait(bool portrait)
        {
            strip.SetPortrait(portrait);
            backdrop.SetPortrait(portrait);
        }

        public override void Refresh()
        {
            if (dirty) { dirty = false; Build(); }
            strip.Refresh(game.State.QueueActive);
            backdrop.Refresh(strip.Shown, Time.unscaledDeltaTime);
            int hours = game.QueueHours;
            if (hours != ticksFor) BuildTicks(hours);
            if (hourCheck.Due(1f)) SetHourButton();
            if (rowCheck.Due(0.5f)) foreach (var n in rowNotes) FillNotes(n);
            double planned = game.QueueSecondsPlanned;
            bool due = planCheck.Due(2f);
            if (new Stamp().Add(Math.Floor(planned / 60)).Add(planSegs.Count).Changed(ref planStamp) || due)
            {
                Ui.SetText(planTime, Format.Minutes((int)Math.Ceiling(planned / 60 - 1e-9)));
                Ui.SetText(planFree, "at most, of " + game.QueueHours + "h · " + Format.Minutes(game.QueueMinutesFree) + " free");
                planFree.EnableInClassList("danger-text", game.QueueMinutesFree < 1);
                SizePlanSegments();
            }
            var q = game.State.QueueActive;
            if (q != null && capBar != null)
            {
                capBar.Set(q.Minutes <= 0 ? 1 : Math.Min(1, q.Elapsed / (q.Minutes * 60.0)));
                if (goalBar != null) goalBar.Set(GoalProgress(q));
                var st = game.State;
                if (new Stamp().Add(q).Add(Math.Floor(q.Elapsed)).Add(Math.Floor(q.Done)).Add(q.Limit == QueueLimit.Level ? st.Level(q.SkillId) : 0).Changed(ref statusStamp))
                {
                    Ui.SetText(capValue, Format.Duration(q.Elapsed) + " / " + Format.Minutes(q.Minutes));
                    if (goalValue != null)
                    {
                        Ui.SetText(goalValue, GoalValue(q));
                        Ui.SetText(goalLeft, GoalLeft(q));
                    }
                    string warn = game.QueueStopWarning(q);
                    Ui.SetText(runningWarn, warn ?? "");
                    Ui.Show(runningWarnRow, warn != null);
                }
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
            if (editing != null && !st.Queue.Contains(editing)) editing = null;

            BuildPlanSegments();
            planStamp = 0;
            BuildRunning();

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

        // ---------------- Running step ----------------

        void BuildRunning()
        {
            var st = game.State;
            runningBody.Clear();
            goalBar = capBar = null;
            goalValue = goalLeft = null;
            var q = st.QueueActive;
            runningBox.EnableInClassList("idle", q == null);
            if (q == null)
            {
                runningBody.Add(Banner.Well(Art.Sprite(Art.Skill("queue"), 0, "Queue", "queue-idle-icon"), "queue-idle-well"));
                bool paused = st.Queue.Count > 0;
                runningBody.Add(Ui.Text(paused ? "Paused" : "Nothing queued", "queue-idle-title"));
                runningBody.Add(Ui.Text(paused ? "Press Start queue to run the steps below." : "Use \"+ Queue\" on any node, recipe or monster.", "dim", "small", "queue-idle-hint"));
                return;
            }
            var row = Ui.Div("queue-now-row");
            var c = Ui.Div("queue-now-col");
            var kick = Ui.Div("queue-now-kicker");
            kick.Add(Banner.Gem("queue-now-gem"));
            kick.Add(Ui.Text("NOW", "queue-now"));
            c.Add(kick);
            c.Add(Ui.Text(q.What(game.Content), "queue-now-name"));
            c.Add(Ui.Text(st.Queue.Count > 0 ? "Next: " + st.Queue[0].What(game.Content) : "The last step", "queue-now-status"));
            row.Add(c);
            string goal = q.GoalText(game.Content);
            if (goal != null) row.Add(Banner.Tag("UNTIL " + goal.ToUpperInvariant(), "dim", "queue-now-stop"));
            runningBody.Add(row);

            var boxes = Ui.Div("queue-boxes");
            if (q.Limit != QueueLimit.UntilStops)
            {
                var box = Ui.Div("queue-box", "goal");
                var h = Ui.Div("queue-box-head");
                h.Add(Banner.Gem("queue-box-gem"));
                h.Add(Ui.Text("GOAL · " + goal.ToUpperInvariant(), "queue-box-title"));
                box.Add(h);
                var v = Ui.Div("queue-box-line");
                goalValue = Ui.Text("", "queue-box-value");
                v.Add(goalValue);
                goalLeft = Ui.Text("", "queue-box-left");
                v.Add(goalLeft);
                box.Add(v);
                goalBar = new Bar("queue-box-bar");
                if (q.IsCombat) goalBar.AddToClassList("tone-danger");
                else goalBar.SetColor(Theme.Skill(q.SkillId));
                box.Add(goalBar);
                boxes.Add(box);
            }
            var cap = Ui.Div("queue-box", "cap");
            var ch = Ui.Div("queue-box-head");
            ch.Add(Art.Sprite(Art.Load("Ui", "icon_time"), 0, "Time", "queue-box-icon"));
            ch.Add(Ui.Text(q.Limit == QueueLimit.UntilStops ? "TIME" : "TIME CAP", "queue-box-title"));
            cap.Add(ch);
            var cv = Ui.Div("queue-box-line");
            capValue = Ui.Text("", "queue-box-value");
            cv.Add(capValue);
            cv.Add(Ui.Text(q.Limit == QueueLimit.UntilStops ? "runs its full time" : "ends early at the goal", "queue-box-left", "dim"));
            cap.Add(cv);
            capBar = new Bar("queue-box-bar", "cap-bar");
            cap.Add(capBar);
            boxes.Add(cap);
            runningBody.Add(boxes);
            runningWarnRow = WarnRow(out runningWarn);
            runningBody.Add(runningWarnRow);
            statusStamp = 0;
        }

        /// <summary>0..1 towards the goal alone (the time cap has its own bar).</summary>
        double GoalProgress(QueueEntry q)
        {
            if (q.Limit == QueueLimit.Level)
                return Math.Min(1, game.State.Skill(q.SkillId).Xp / Math.Max(1, XpTable.XpForLevel(q.Amount)));
            return q.Amount <= 0 ? 1 : Math.Min(1, q.Done / q.Amount);
        }

        /// <summary>"Level 32 / 35", "120 / 200 Iron Bar", "34 / 50 kills".</summary>
        string GoalValue(QueueEntry q)
        {
            switch (q.Limit)
            {
                case QueueLimit.Level: return "Level " + game.State.Level(q.SkillId) + " / " + q.Amount;
                case QueueLimit.Actions: return Format.Whole(q.Done) + " / " + Format.Whole(q.Amount) + " " + q.Unit + "s";
                default: return Format.Whole(q.Done) + " / " + Format.Whole(q.Amount) + " " + q.ItemName(game.Content);
            }
        }

        /// <summary>"about 48m left", or for a find "62% chance in the time left".</summary>
        string GoalLeft(QueueEntry q)
        {
            if (q.Limit == QueueLimit.Found)
            {
                double odds = game.QueueFindOdds(q, q.SecondsLeft);
                return odds < 0 ? "" : Format.Percent(odds) + " chance in the time left";
            }
            double sec = game.QueueStopSeconds(q);
            return sec < 0 ? "" : "about " + Format.Duration(sec) + " left";
        }

        // ---------------- Timeline ----------------

        void BuildPlanSegments()
        {
            track.Clear();
            planSegs.Clear();
            var st = game.State;
            if (st.QueueActive != null) AddPlanSegment(st.QueueActive);
            foreach (var e in st.Queue) AddPlanSegment(e);
        }

        void AddPlanSegment(QueueEntry e)
        {
            var seg = new PlanSeg { Entry = e, Root = Ui.Div("queue-seg"), Fill = Ui.Div("queue-seg-fill") };
            seg.Root.EnableInClassList("running", e == game.State.QueueActive);
            if (e.IsCombat) seg.Root.AddToClassList("combat");
            else
            {
                var col = Theme.Skill(e.SkillId); // content colour (as Bar.SetColor)
                seg.Root.style.backgroundColor = Theme.With(col, 0.35f);
                seg.Fill.style.backgroundColor = col;
            }
            seg.Root.Add(seg.Fill);
            seg.Root.Add(Icon(e, "queue-seg-icon"));
            seg.Text = Ui.Text("", "queue-seg-text");
            seg.Root.Add(seg.Text);
            HoverCard.Hint(seg.Root, e.What(game.Content) + ": " + (e.GoalText(game.Content) ?? "time only") + ", cap " + Format.Minutes(e.Minutes));
            track.Add(seg.Root);
            planSegs.Add(seg);
        }

        /// <summary>Hour ticks under the track for a queue of <paramref name="hours"/> (every 1, 2 or 3 hours), and the
        /// intro line; the track and its segments are scaled to the same hours.</summary>
        void BuildTicks(int hours)
        {
            ticksFor = hours;
            ticks.Clear();
            int every = hours <= 8 ? 1 : hours <= 16 ? 2 : 3;
            for (int h = 0; h <= hours; h += every)
            {
                var t = Ui.Text(h + "h", "queue-tick");
                t.style.left = Length.Percent(h / (float)hours * 100f);
                t.EnableInClassList("last", h == hours);
                ticks.Add(t);
            }
            if (hours % every != 0)
            {
                var t = Ui.Text(hours + "h", "queue-tick", "last");
                t.style.left = Length.Percent(100f);
                ticks.Add(t);
            }
            Ui.SetText(intro, "Plan up to " + hours + " hours. Each step runs until its goal or its time cap, then the next starts. Works offline.");
            dirty = true;
            SetHourButton();
        }

        /// <summary>"+1 hour · 2,000 coins": ready look when affordable, hidden once the queue holds 24 hours.</summary>
        void SetHourButton()
        {
            long cost = game.NextQueueHourCost;
            hourBtn.style.display = cost > 0 ? DisplayStyle.Flex : DisplayStyle.None;
            if (cost <= 0) return;
            Ui.SetText(hourBtn, "+1 hour · " + Format.Whole(cost) + " coins");
            string why = game.CanBuyQueueHour();
            bool can = why == null;
            hourBtn.SetEnabled(can);
            hourBtn.EnableInClassList("btn-primary", can);
            hourBtn.EnableInClassList("btn-secondary", !can);
            HoverCard.Hint(hourBtn, can ? "The queue holds one more hour (up to " + GameRules.QueueMaxHours + ")" : why);
        }

        /// <summary>Width = the step's time cap out of the queue's hours (the running step: its time left); the solid part = the time
        /// its goal is expected to take. Also "expected done in".</summary>
        void SizePlanSegments()
        {
            var active = game.State.QueueActive;
            double expected = 0;
            foreach (var seg in planSegs)
            {
                var e = seg.Entry;
                double cap = e == active ? e.SecondsLeft : e.Minutes * 60.0;
                double exp = Expected(e, cap);
                expected += exp;
                seg.Root.style.width = Length.Percent((float)Math.Max(0, Math.Min(100, cap / (game.QueueCapMinutes * 60.0) * 100)));
                seg.Fill.style.width = Length.Percent((float)(cap <= 0 ? 100 : Math.Min(100, exp / cap * 100)));
                Ui.SetText(seg.Text, SegText(e, cap));
            }
            Ui.SetText(planEnd, planSegs.Count == 0 ? "" : "expected done in " + Format.Duration(expected));
        }

        /// <summary>Seconds the step is expected to run: its goal's estimate, at most its cap (time only: the cap).</summary>
        double Expected(QueueEntry e, double cap)
        {
            if (e.Limit == QueueLimit.UntilStops) return cap;
            double est = game.QueueStopSeconds(e);
            return est < 0 ? cap : Math.Min(cap, est);
        }

        string SegText(QueueEntry e, double cap)
        {
            switch (e.Limit)
            {
                case QueueLimit.Level: return "Lv " + e.Amount;
                case QueueLimit.Actions: case QueueLimit.Gained: case QueueLimit.Used: return Format.Compact(e.Amount);
                case QueueLimit.Found: return e.ItemName(game.Content);
                default: return Format.Minutes((int)Math.Ceiling(cap / 60 - 1e-9));
            }
        }

        // ---------------- Waiting steps ----------------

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
            bool open = e == editing;
            var row = Ui.Div("queue-row");
            row.EnableInClassList("open", open);
            var idx = Ui.Div("queue-index");
            idx.Add(Ui.Div("queue-index-gem"));
            idx.Add(Ui.Text((index + 1).ToString(), "queue-index-num"));
            row.Add(idx);
            row.Add(Banner.Well(Icon(e, "queue-row-icon"), "queue-row-well"));
            var c = Ui.Div("queue-row-text");
            c.Add(Ui.Text(e.What(game.Content), "queue-row-name"));
            var chips = Ui.Div("queue-chips");
            chips.Add(GoalChip(e));
            if (e.Limit != QueueLimit.UntilStops) chips.Add(Chip(null, "cap " + Format.Minutes(e.Minutes), "cap"));
            var notes = new RowNotes { Entry = e, Problem = Ui.Text("", "danger-text", "queue-row-problem"), Eta = Ui.Text("", "queue-eta") };
            chips.Add(notes.Eta);
            c.Add(chips);
            notes.WarnRow = WarnRow(out notes.Warn);
            c.Add(notes.Problem);
            c.Add(notes.WarnRow);
            FillNotes(notes);
            rowNotes.Add(notes);
            row.Add(c);

            var acts = Ui.Div("queue-acts");
            acts.Add(Ui.Btn(open ? "Done" : "Edit", () => { editing = open ? null : e; dirty = true; }, open ? "btn-ghost" : "queue-edit-btn", "btn-small", "first"));
            acts.Add(Ui.IconBtn("chevron_up", () => { game.MoveQueued(i, -1); }, "Move up"));
            acts.Add(Ui.IconBtn("chevron_down", () => { game.MoveQueued(i, +1); }, "Move down"));
            acts.Add(Ui.CloseBtn(() => { game.RemoveQueued(game.State.Queue.IndexOf(e)); }, "Remove from queue"));
            row.Add(acts);
            if (open) row.Add(Editor(i, e));
            return row;
        }

        /// <summary>The goal as a chip: the counted item's art (or a ◆) and "200 Iron Bar gained", "Until level 35".</summary>
        VisualElement GoalChip(QueueEntry e)
        {
            switch (e.Limit)
            {
                case QueueLimit.UntilStops: return Chip(null, "Time only · " + Format.Minutes(e.Minutes), "cap");
                case QueueLimit.Level: return Chip(Art.Load("Ui", "icon_xp"), "Until level " + e.Amount);
                case QueueLimit.Actions: return Chip(null, e.GoalText(game.Content));
                case QueueLimit.Found: return Chip(ItemTex(e.ItemId), "Until found: " + e.GoalText(game.Content).Replace(" found", ""));
                default: return Chip(ItemTex(e.ItemId), e.GoalText(game.Content));
            }
        }

        VisualElement Chip(Texture2D icon, string text, string cls = null)
        {
            var chip = Ui.Div("queue-chip");
            if (cls != null) chip.AddToClassList(cls);
            chip.Add(icon != null ? Art.Sprite(icon, 0, text, "queue-chip-icon") : Banner.Gem("queue-chip-gem"));
            chip.Add(Ui.Text(text, "queue-chip-text"));
            return chip;
        }

        Texture2D ItemTex(string itemId) { return itemId == QueueEntry.AnyGear ? Art.Load("Ui", "slot_body") : Art.Item(itemId); }

        void FillNotes(RowNotes n)
        {
            string why = Problem(n.Entry);
            Ui.SetText(n.Problem, why ?? "");
            Ui.Show(n.Problem, why != null);
            string warn = game.QueueStopWarning(n.Entry);
            Ui.SetText(n.Warn, warn ?? "");
            Ui.Show(n.WarnRow, warn != null && n.Entry != editing);
            bool late;
            Ui.SetText(n.Eta, Eta(n.Entry, out late));
            n.Eta.EnableInClassList("warn", late);
        }

        /// <summary>"≈ 2h 10m", or for a find "1% a kill · 76% within cap"; late when the goal won't likely fit the cap.</summary>
        string Eta(QueueEntry e, out bool late)
        {
            late = false;
            if (e.Limit == QueueLimit.UntilStops) return "";
            if (e.Limit == QueueLimit.Found)
            {
                double p = game.QueueFindChance(e), odds = game.QueueFindOdds(e, e.Minutes * 60.0);
                if (p <= 0 || odds < 0) return "";
                late = odds < 0.5;
                return ChanceText(p) + (e.DungeonId != null ? " a run" : e.IsCombat ? " a kill" : " an attempt") + " · " + Format.Percent(odds) + " within cap";
            }
            double sec = game.QueueStopSeconds(e);
            if (sec < 0) return "";
            late = sec > e.Minutes * 60.0;
            return "≈ " + Format.Duration(sec);
        }

        /// <summary>"3%", or "1 in 800" under 1%.</summary>
        static string ChanceText(double p) { return p >= 0.01 ? Format.Percent(p) : "1 in " + Format.Whole(Math.Round(1 / p)); }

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
            if (e.DungeonId != null) return Art.Sprite(Art.DungeonIcon, 0, e.What(game.Content), cls);
            if (e.IsPenRound) return Art.Sprite(Art.Skill(e.SkillId), 0, e.What(game.Content), cls); // every animal: no page of its own
            var tex = e.IsCombat ? Art.ForWiki(game.Content, WikiKind.Monster, e.MonsterId) : Art.ForWiki(game.Content, WikiKind.Node, e.NodeId);
            var icon = Art.Sprite(tex, 0, e.What(game.Content), cls);
            return e.IsCombat ? HoverCard.Attach(icon, WikiKind.Monster, e.MonsterId) : HoverCard.Attach(icon, WikiKind.Node, e.NodeId);
        }
    }
}
