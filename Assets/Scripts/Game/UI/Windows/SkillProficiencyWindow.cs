using System.Collections.Generic;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Popup from the proficiency button in a skill's header: the skill's overall proficiency (Core
    /// <see cref="Proficiency.SkillPercent"/>), its unlocks (<see cref="Proficiency.SkillUnlocks"/>: active, next, locked)
    /// and every node's proficiency, lowest first.
    /// </summary>
    public static class SkillProficiencyWindow
    {
        public static void Open(VisualElement from, Game game, SkillDef skill)
        {
            var ss = game.State.Skill(skill.Id);
            int pct = game.SkillProficiency(skill.Id);
            var next = Proficiency.NextSkillUnlock(pct);
            var nodes = new List<NodeDef>(skill.Nodes);

            var body = Ui.Div("skill-prof");
            // Intro: the framed medal and what the percent means.
            var intro = Ui.Div("row", "skill-prof-intro");
            intro.Add(Banner.Frame(Art.Sprite(Art.Load("Ui", "icon_proficiency"), 0, "Proficiency"), "skill-prof-frame"));
            intro.Add(Ui.Text("How far your " + nodes.Count + " " + skill.Name + " nodes are toward 99. 100% = every node at 99.", "skill-prof-sub"));
            body.Add(intro);

            // The big percent box, its bar and the summary line.
            var top = Ui.Div("row", "skill-prof-top");
            top.Add(Ui.Text(pct + "%", "skill-prof-big"));
            var topCol = Ui.Div("skill-prof-top-col");
            var bar = new Bar("skill-prof-bar");
            bar.Set(pct / 100.0);
            topCol.Add(bar);
            int maxed = 0;
            foreach (var n in nodes) if (ss.ProficiencyLevel(n.Id) >= XpTable.MaxLevel) maxed++;
            var line = Ui.Div("row", "skill-prof-line");
            line.Add(Ui.Text(maxed + " of " + nodes.Count + " nodes at 99", "skill-prof-count"));
            line.Add(Ui.Text(next != null ? "Next unlock: " + next.Percent + "%" : "Every unlock reached", "skill-prof-next"));
            topCol.Add(line);
            top.Add(topCol);
            body.Add(top);

            // Unlocks: skill-wide bonuses on top of each node's own proficiency.
            body.Add(Banner.Section("Unlocks", "skill-wide, on top of each node's own proficiency", "skill-prof-section"));
            foreach (var u in Proficiency.SkillUnlocks)
            {
                bool active = pct >= u.Percent, isNext = u == next;
                var row = Banner.DimCard("row", "skill-prof-unlock");
                row.EnableInClassList("active", active);
                row.EnableInClassList("next", isNext);
                row.EnableInClassList("locked", !active && !isNext);
                row.Add(Banner.Tag(u.Percent + "%", "skill-prof-unlock-pct"));
                row.Add(Ui.Text(u.Text(skill.Name), "skill-prof-unlock-text"));
                var state = Ui.Div("row", "skill-prof-unlock-state");
                if (active)
                {
                    state.Add(Banner.Gem("skill-prof-gem"));
                    state.Add(Ui.Text("ACTIVE", "skill-prof-active"));
                }
                else if (isNext) state.Add(Ui.Text((u.Percent - pct) + "% to go", "skill-prof-togo"));
                else state.Add(Art.Sprite(Art.Load("Ui", "lock"), 0, "Locked", "skill-prof-lock"));
                row.Add(state);
                body.Add(row);
            }

            // Your nodes, lowest first: raising these lifts the average most.
            body.Add(Banner.Section("Your nodes", "lowest first: raising these lifts the average most", "skill-prof-section"));
            nodes.Sort((a, b) =>
            {
                double xa = ss.GetProficiencyXp(a.Id), xb = ss.GetProficiencyXp(b.Id);
                return xa != xb ? xa.CompareTo(xb) : a.LevelRequired.CompareTo(b.LevelRequired);
            });
            var grid = Ui.Div("row", "skill-prof-nodes");
            foreach (var n in nodes)
            {
                int lvl = ss.ProficiencyLevel(n.Id);
                var tile = Banner.DimCard("row", "skill-prof-node");
                tile.EnableInClassList("maxed", lvl >= XpTable.MaxLevel);
                tile.Add(Banner.Well(Art.Sprite(Art.Node(n), 0, n.Name), "skill-prof-node-well"));
                var col = Ui.Div("skill-prof-node-col");
                var nameRow = Ui.Div("row", "skill-prof-node-row");
                nameRow.Add(Ui.Text(n.Name, "skill-prof-node-name"));
                nameRow.Add(Ui.Text(lvl.ToString(), "skill-prof-node-lvl"));
                col.Add(nameRow);
                var nb = new Bar("skill-prof-node-bar");
                nb.Set(lvl >= XpTable.MaxLevel ? 1 : (lvl - 1) / 98.0);
                col.Add(nb);
                tile.Add(col);
                HoverCard.Hint(tile, n.Name + ": proficiency " + lvl + " · " + Proficiency.Benefits(lvl, n.Inputs.Count > 0));
                grid.Add(tile);
            }
            body.Add(grid);
            Popup.Open(from, skill.Name + " proficiency", body, "skill-prof-popup");
        }
    }
}
