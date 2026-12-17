using System.Collections.Generic;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The dev tools' Quests tab: one row per quest with its status tag and where it stands, then Next step
    /// (Game.DevQuestStep: starts it, or finishes the current step, skipping its cost; a choice takes its first answer),
    /// Finish (Game.DevFinishQuest: every step, rewards paid) and Reset (Game.DevResetQuest: back to not started,
    /// rewards kept). Finish all / Reset all at the top.
    /// </summary>
    public sealed partial class DevPanel
    {
        sealed class QuestRow { public QuestDef Quest; public Label Status, Step; public Button Next, Finish; public long Stamp = -1; }
        readonly List<QuestRow> questRows = new List<QuestRow>();
        VisualElement questList;

        VisualElement BuildQuestsView()
        {
            var view = Ui.Div("dev-view");
            var top = Ui.Div("row", "dev-skills-top");
            top.Add(Banner.Section("Every quest", "next step skips its cost", "dev-grow"));
            top.Add(Banner.Ribbon(Ui.Btn("FINISH ALL", FinishAllQuests, "btn-primary"), "small"));
            top.Add(Ui.Btn("Reset all", ResetAllQuests, "btn-small", "dev-reset-all"));
            view.Add(top);
            var scroll = new Carousel("dev-scroll");
            questList = Ui.Div("dev-quests");
            scroll.Add(questList);
            view.Add(scroll);
            return view;
        }

        void BuildQuests()
        {
            questList.Clear();
            questRows.Clear();
            if (game == null) return;
            foreach (var q in game.Content.QuestList)
            {
                var quest = q;
                var row = Ui.Div("row", "dev-row", "dev-quest");
                row.Add(Banner.Well(Art.Sprite(Art.Load("Quests", q.Id), Art.Px1, q.Name), "dev-row-well"));
                var text = Ui.Div("dev-row-text");
                var title = Ui.Div("row", "dev-quest-title");
                title.Add(Ui.Text(q.Name, "dev-row-title"));
                var r = new QuestRow { Quest = q };
                r.Status = Banner.Tag("", "dev-quest-status");
                title.Add(r.Status);
                text.Add(title);
                r.Step = Ui.Text("", "dim", "small");
                text.Add(r.Step);
                row.Add(text);
                r.Next = Ui.Btn("Next step", () => { game.DevQuestStep(quest.Id); }, "btn-small");
                r.Finish = Ui.Btn("Finish", () => FinishQuest(quest), "btn-small");
                row.Add(r.Next);
                row.Add(r.Finish);
                row.Add(Ui.Btn("Reset", () => { game.DevResetQuest(quest.Id); }, "btn-ghost", "btn-small"));
                questRows.Add(r);
                questList.Add(row);
            }
        }

        void RefreshQuests()
        {
            foreach (var r in questRows)
            {
                var p = Quests.Progress(game.State, r.Quest.Id);
                var status = Quests.Status(game.Content, game.State, r.Quest);
                var stamp = new Stamp().Add((long)status).Add(p != null ? p.Step : -1).Add(Quests.StepDone(game.State, r.Quest));
                if (!stamp.Changed(ref r.Stamp)) continue;
                bool done = status == QuestStatus.Done;
                Ui.SetText(r.Status, StatusName(status));
                r.Status.EnableInClassList("dim", status != QuestStatus.Done);
                Ui.SetText(r.Step, StepText(r.Quest, p, status));
                r.Next.SetEnabled(!done);
                r.Finish.SetEnabled(!done);
            }
        }

        static string StatusName(QuestStatus s)
        {
            switch (s)
            {
                case QuestStatus.Locked: return "LOCKED";
                case QuestStatus.Ready: return "READY";
                case QuestStatus.InProgress: return "IN PROGRESS";
                default: return "DONE";
            }
        }

        string StepText(QuestDef q, QuestProgress p, QuestStatus status)
        {
            if (status == QuestStatus.Done) return "Finished · " + q.Steps.Count + " steps";
            if (p == null) return "Not started · " + q.Steps.Count + " steps";
            var step = Quests.Current(game.State, q);
            string line = "Step " + (p.Step + 1) + " of " + q.Steps.Count;
            if (step == null) return line;
            if (!string.IsNullOrEmpty(step.Objective)) line += ": " + step.Objective;
            if (step.StatKey != null && step.Goal > 1) line += " (" + Format.Whole(Quests.StepDone(game.State, q)) + "/" + Format.Whole(step.Goal) + ")";
            return line;
        }

        void FinishQuest(QuestDef q)
        {
            if (game.DevFinishQuest(q.Id)) toasts.Show(q.Name + " finished", "toast-dev", null, Art.Load("Quests", q.Id), 1.5f);
        }

        void FinishAllQuests()
        {
            foreach (var q in game.Content.QuestList) game.DevFinishQuest(q.Id);
            toasts.Show("All quests finished", "toast-dev", null, null, 1.5f);
        }

        void ResetAllQuests()
        {
            foreach (var q in game.Content.QuestList) game.DevResetQuest(q.Id);
            toasts.Show("All quests reset", "toast-dev", null, null, 1.5f);
        }
    }
}
