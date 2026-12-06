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

        public QueuePanel(Game game) : base("panel", "queue-panel")
        {
            this.game = game;
            game.QueueChanged += () => dirty = true;

            var header = Ui.Div("panel-header");
            header.Add(Art.Badge(Art.Skill("queue"), "Queue", Theme.Gold));
            var col = Ui.Div("header-col");
            col.Add(Ui.Text("Action queue", "h1"));
            col.Add(Ui.Text("Line up actions; each runs until its limit, then the next starts. Works offline.", "dim", "small"));
            header.Add(col);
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

        public override void Refresh()
        {
            if (dirty) { dirty = false; Build(); }
            var q = game.State.QueueActive;
            if (q != null && runningBar != null)
            {
                runningBar.Set(q.Limit == QueueLimit.UntilStops ? (game.CurrentAction != null ? game.CurrentAction.Progress01 : 0) : q.Progress(game.State));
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
                runningBar.SetColor(q.IsCombat ? Theme.Danger : Theme.Skill(q.SkillId));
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
            limit.Add(Ui.Btn(e.LimitText(), () => { CycleLimit(e); }, "btn-secondary", "btn-small", "queue-limit-btn"));
            if (e.Limit != QueueLimit.UntilStops)
            {
                limit.Add(Ui.Btn("−", () => Change(e, -1), "btn-ghost", "btn-small"));
                limit.Add(Ui.Btn("+", () => Change(e, +1), "btn-ghost", "btn-small"));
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

        void CycleLimit(QueueEntry e)
        {
            switch (e.Limit)
            {
                case QueueLimit.UntilStops: e.Limit = QueueLimit.Actions; e.Amount = e.IsCombat ? 50 : 100; break;
                case QueueLimit.Actions: e.Limit = QueueLimit.Minutes; e.Amount = 30; break;
                case QueueLimit.Minutes:
                    if (e.IsCombat) { e.Limit = QueueLimit.UntilStops; e.Amount = 0; }
                    else { e.Limit = QueueLimit.Level; e.Amount = System.Math.Min(XpTable.MaxLevel, game.State.Level(e.SkillId) + 5); }
                    break;
                default: e.Limit = QueueLimit.UntilStops; e.Amount = 0; break;
            }
            dirty = true;
        }

        void Change(QueueEntry e, int dir)
        {
            int step = e.Limit == QueueLimit.Actions ? (e.Amount >= 100 ? 50 : 10) : e.Limit == QueueLimit.Minutes ? 15 : 1;
            int min = e.Limit == QueueLimit.Level ? 2 : step;
            int max = e.Limit == QueueLimit.Level ? XpTable.MaxLevel : 100000;
            e.Amount = System.Math.Max(min, System.Math.Min(max, e.Amount + dir * step));
            dirty = true;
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

        /// <summary>"+ Queue" from a card: a sensible default limit for the kind of action.</summary>
        public static QueueEntry DefaultFor(Game game, NodeDef node)
        {
            bool processing = node.Inputs.Count > 0;
            return QueueEntry.Skill(node.SkillId, node.Id, processing ? QueueLimit.UntilStops : QueueLimit.Minutes, processing ? 0 : 30);
        }
    }
}
