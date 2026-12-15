using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Popup from the medal icon on a node card: the node's proficiency tree (Core <see cref="Proficiency.Tree"/>) as a
    /// vertical line of steps. Reached steps are lit, the next one is highlighted, later ones are dim.
    /// </summary>
    public static class ProficiencyTree
    {
        public static void Open(VisualElement from, Game game, NodeDef node)
        {
            var ss = game.State.Skill(node.SkillId);
            int level = ss.ProficiencyLevel(node.Id);
            int next = Proficiency.NextMilestone(level);

            var body = Ui.Div("proficiency-tree");
            var head = Ui.Div("row", "proficiency-tree-head");
            head.Add(Ui.Text("Proficiency " + level, "proficiency-text"));
            head.Add(Ui.Text(Proficiency.Benefits(level, node.Inputs.Count > 0), "proficiency-tree-now"));
            body.Add(head);
            var bar = new Bar("bar-thin", "bar-proficiency");
            bar.Set(XpTable.ProgressToNext(ss.GetProficiencyXp(node.Id)));
            body.Add(bar);

            var steps = Proficiency.Tree(node);
            for (int i = 0; i < steps.Count; i++)
            {
                var step = steps[i];
                var row = Ui.Div("proficiency-step");
                row.EnableInClassList("reached", level >= step.Level);
                row.EnableInClassList("next", step.Level == next);
                row.EnableInClassList("last", i == steps.Count - 1);
                var rail = Ui.Div("proficiency-rail");
                rail.Add(Ui.Div("proficiency-line"));
                rail.Add(Ui.Div("proficiency-dot"));
                row.Add(rail);
                var col = Ui.Div("proficiency-step-col");
                col.Add(Ui.Text(step.Level == 1 ? "Every level" : "Proficiency " + step.Level, "proficiency-step-level"));
                foreach (var line in step.Lines) col.Add(Ui.Text(line, "proficiency-step-line"));
                row.Add(col);
                body.Add(row);
            }
            Popup.Open(from, node.Name + " proficiency", body, "proficiency-popup");
        }
    }
}
