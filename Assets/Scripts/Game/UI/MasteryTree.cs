using UnityEngine.UIElements;
using Rovlem.Util;

namespace Rovlem.Unity.UI
{
    /// <summary>
    /// Popup from the medal icon on a node card: the node's mastery tree (Core <see cref="Mastery.Tree"/>) as a
    /// vertical line of steps. Reached steps are lit, the next one is highlighted, later ones are dim.
    /// </summary>
    public static class MasteryTree
    {
        public static void Open(VisualElement from, Game game, NodeDef node)
        {
            var ss = game.State.Skill(node.SkillId);
            int level = ss.MasteryLevel(node.Id);
            int next = Mastery.NextMilestone(level);

            var body = Ui.Div("mastery-tree");
            var head = Ui.Div("row", "mastery-tree-head");
            head.Add(Ui.Text("Mastery " + level, "mastery-text"));
            head.Add(Ui.Text(Mastery.Benefits(level, node.Inputs.Count > 0), "mastery-tree-now"));
            body.Add(head);
            var bar = new Bar("bar-thin", "bar-mastery");
            bar.Set(XpTable.ProgressToNext(ss.GetMasteryXp(node.Id)));
            body.Add(bar);

            var steps = Mastery.Tree(node);
            for (int i = 0; i < steps.Count; i++)
            {
                var step = steps[i];
                var row = Ui.Div("mastery-step");
                row.EnableInClassList("reached", level >= step.Level);
                row.EnableInClassList("next", step.Level == next);
                row.EnableInClassList("last", i == steps.Count - 1);
                var rail = Ui.Div("mastery-rail");
                rail.Add(Ui.Div("mastery-line"));
                rail.Add(Ui.Div("mastery-dot"));
                row.Add(rail);
                var col = Ui.Div("mastery-step-col");
                col.Add(Ui.Text(step.Level == 1 ? "Every level" : "Mastery " + step.Level, "mastery-step-level"));
                foreach (var line in step.Lines) col.Add(Ui.Text(line, "mastery-step-line"));
                row.Add(col);
                body.Add(row);
            }
            Popup.Open(from, node.Name + " mastery", body, "mastery-popup");
        }
    }
}
