using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Popup from the medal icon on a node card: the node's proficiency tree (Core <see cref="Proficiency.Tree"/>), in the
    /// same look as <see cref="SkillProficiencyWindow"/>: the framed node, the big level with its bar and summary line, then
    /// each step as an unlock row (reached: green ◆ ACTIVE, next: gold-lit with levels to go, later: dim with a lock).
    /// </summary>
    public static class ProficiencyTree
    {
        public static void Open(VisualElement from, Game game, NodeDef node)
        {
            var body = Ui.Div("skill-prof", "node-prof");
            Fill(body, game, node);
            var layer = Popup.Open(from, Art.Node(node), node.Name + " proficiency", null, body, "skill-prof-popup", "node-prof-popup");
            Popup.Live(layer, body, () =>
            {
                var s = game.State.Skill(node.SkillId);
                return s.ProficiencyLevel(node.Id) * 1000L + (int)(ProficiencyCurve.ProgressToNext(s.GetProficiencyXp(node.Id)) * 100);
            }, b => Fill(b, game, node));
        }

        static void Fill(VisualElement body, Game game, NodeDef node)
        {
            var ss = game.State.Skill(node.SkillId);
            int level = ss.ProficiencyLevel(node.Id);
            int next = Proficiency.NextMilestone(level);
            bool maxed = level >= XpTable.MaxLevel;

            // Intro: the framed node and what proficiency does.
            var intro = Ui.Div("row", "skill-prof-intro");
            intro.Add(Banner.Frame(Art.Sprite(Art.Node(node), 0, node.Name), "skill-prof-frame"));
            intro.Add(Ui.Text("Proficiency rises as you work this node, up to 99. Each step below makes it faster or better.", "skill-prof-sub"));
            body.Add(intro);

            // The big level box, its bar (progress to the next level) and the summary line.
            var top = Ui.Div("row", "skill-prof-top");
            top.Add(Ui.Text(level.ToString(), "skill-prof-big"));
            var topCol = Ui.Div("skill-prof-top-col");
            var bar = new Bar("skill-prof-bar");
            bar.Set(maxed ? 1 : ProficiencyCurve.ProgressToNext(ss.GetProficiencyXp(node.Id)));
            topCol.Add(bar);
            var line = Ui.Div("row", "skill-prof-line");
            line.Add(Ui.Text(Proficiency.Benefits(level, node.Inputs.Count > 0), "skill-prof-count"));
            line.Add(Ui.Text(next > 0 ? "Next step: proficiency " + next : "Every step reached", "skill-prof-next"));
            topCol.Add(line);
            top.Add(topCol);
            body.Add(top);

            // Steps: what each proficiency level unlocks for this node.
            body.Add(Banner.Section("Steps", "what this node's proficiency unlocks", "skill-prof-section"));
            foreach (var step in Proficiency.Tree(node))
            {
                bool active = level >= step.Level, isNext = step.Level == next;
                var row = Banner.DimCard("row", "skill-prof-unlock");
                row.EnableInClassList("active", active);
                row.EnableInClassList("next", isNext);
                row.EnableInClassList("locked", !active && !isNext);
                row.Add(Banner.Tag(step.Level == 1 ? "EVERY LV" : "LV " + step.Level, "skill-prof-unlock-pct", "node-prof-tag"));
                var col = Ui.Div("node-prof-lines");
                foreach (var l in step.Lines) col.Add(Ui.Text(l, "skill-prof-unlock-text"));
                row.Add(col);
                var state = Ui.Div("row", "skill-prof-unlock-state");
                if (active)
                {
                    state.Add(Banner.Gem("skill-prof-gem"));
                    state.Add(Ui.Text("ACTIVE", "skill-prof-active"));
                }
                else if (isNext) state.Add(Ui.Text((step.Level - level) + " to go", "skill-prof-togo"));
                else state.Add(Art.Sprite(Art.Load("Ui", "lock"), 0, "Locked", "skill-prof-lock"));
                row.Add(state);
                body.Add(row);
            }
        }
    }
}
