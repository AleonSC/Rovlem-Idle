using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Rovlem.Util;

namespace Rovlem.Unity.UI
{
    /// <summary>
    /// The action queue: the running step with its progress, then the waiting steps. Each step has a
    /// limit (until it stops / N actions / N minutes / until level N) you can change, and can be moved
    /// or removed. Steps are added with "+ Queue" on node and monster cards. Runs offline too.
    /// </summary>
    public sealed class QueuePanel : Panel
    {
        readonly Game game;
        readonly VisualElement runningBox;
        readonly VisualElement list;
        readonly Button startBtn, pauseBtn, clearBtn;
        Bar runningBar;
        Label runningText;
        bool dirty = true;
        long statusStamp;
        readonly System.Action onQueueChanged;

        public QueuePanel(Game game) : base("panel", "queue-panel")
        {
            this.game = game;
            onQueueChanged = () => dirty = true;
            game.QueueChanged += onQueueChanged;

            var header = Ui.Header(Art.Badge(Art.Skill("queue"), "Queue", "tone-gold"), "Action queue",
                "Line up actions; each runs until its limit, then the next starts. Works offline.");
            var btns = Ui.Div("row", "queue-buttons");
            startBtn = Ui.Btn("Start queue", () => { game.StartQueue(); dirty = true; }, "btn-primary", "btn-small");
            pauseBtn = Ui.Btn("Pause", () => { game.PauseQueue(); dirty = true; }, "btn-secondary", "btn-small");
            clearBtn = Ui.Btn("Clear", () => { game.ClearQueue(); dirty = true; }, "btn-ghost", "btn-small");
            btns.Add(startBtn);
            btns.Add(pauseBtn);
            btns.Add(clearBtn);
            header.Add(btns);
            Root.Add(header);

            runningBox = Ui.Div("card", "queue-running");
            Root.Add(runningBox);
            var scroll = new ScrollView();
            scroll.AddToClassList("panel-scroll");
            list = Ui.Div("queue-list");
            scroll.Add(list);
            Root.Add(scroll);
        }

        public override void OnShow() { dirty = true; }
        public override void Unbind() { game.QueueChanged -= onQueueChanged; }

        public override void Refresh()
        {
            if (dirty) { dirty = false; Build(); }
            var q = game.State.QueueActive;
            if (q != null && runningBar != null)
            {
                runningBar.Set(q.Limit == QueueLimit.UntilStops ? (game.CurrentAction != null ? game.CurrentAction.Progress01 : 0) : q.Progress(game.State));
                var st = game.State;
                if (new Stamp().Add(q).Add(Math.Floor(q.Done)).Add(q.Limit == QueueLimit.Level ? st.Level(q.SkillId) : 0).Changed(ref statusStamp))
                    Ui.SetText(runningText, Status(q));
            }
        }

        string Status(QueueEntry q)
        {
            switch (q.Limit)
            {
                case QueueLimit.Actions: return Format.Whole(q.Done) + " / " + q.Amount + (q.IsCombat ? " kills" : " actions");
                case QueueLimit.Minutes: return Format.Duration(q.Done) + " / " + Format.Duration(q.Amount * 60.0);
                case QueueLimit.Level: return "Level " + game.State.Level(q.SkillId) + " / " + q.Amount;
                default: return "until it stops";
            }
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
                row.Add(c);
                runningBox.Add(row);
                runningBar = new Bar("bar-xp");
                if (q.IsCombat) runningBar.AddToClassList("tone-danger");
                else runningBar.SetColor(Theme.Skill(q.SkillId));
                statusStamp = 0;
                runningBox.Add(runningBar);
            }

            list.Clear();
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
            string why = Problem(e);
            if (why != null) c.Add(Ui.Text(why, "danger-text", "small"));
            row.Add(c);

            // Limit: click to cycle the kind; -/+ change the amount.
            var limit = Ui.Div("row", "queue-limit");
            limit.Add(Ui.Btn(e.LimitText(), () => game.CycleQueuedLimit(i), "btn-secondary", "btn-small", "queue-limit-btn"));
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

        /// <summary>Why a step would be skipped right now (level or materials), or null.</summary>
        string Problem(QueueEntry e)
        {
            if (e.IsCombat) return null;
            var s = game.Content.Skill(e.SkillId);
            var n = s != null ? s.Node(e.NodeId) : null;
            if (n == null) return "Unknown";
            if (game.State.Level(e.SkillId) < n.LevelRequired) return "Needs level " + n.LevelRequired + " (will be skipped)";
            return null;
        }

        VisualElement Icon(QueueEntry e, int px)
        {
            Texture2D tex = null;
            if (e.IsCombat) tex = Art.Monster(e.MonsterId);
            else
            {
                var s = game.Content.Skill(e.SkillId);
                var n = s != null ? s.Node(e.NodeId) : null;
                if (n != null) tex = Art.Node(n);
            }
            var icon = Art.Sprite(tex, px, e.What(game.Content), "queue-icon");
            return e.IsCombat ? HoverCard.Attach(icon, WikiKind.Monster, e.MonsterId) : HoverCard.Attach(icon, WikiKind.Node, e.NodeId);
        }
    }
}
