using System.Collections.Generic;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Popup from the proficiency button in a skill's header: the skill's overall proficiency (Core
    /// <see cref="Proficiency.SkillPercent"/>), its unlocks (<see cref="Proficiency.SkillUnlocks"/>: active, next, locked)
    /// and every node's proficiency and how much of its share it has filled, least first. Questing has no nodes: its
    /// percent, count and tiles come from quests (<see cref="QuestDef.Proficiency"/>).
    /// </summary>
    public static class SkillProficiencyWindow
    {
        public static void Open(VisualElement from, Game game, SkillDef skill)
        {
            var body = Ui.Div("skill-prof");
            Fill(body, game, skill);
            var layer = Popup.Open(from, Art.Skill(skill.Id), skill.Name + " proficiency", null, body, "skill-prof-popup");
            Popup.Live(layer, body, () => Key(game, skill), b => Fill(b, game, skill));
        }

        /// <summary>What the popup shows, in short: the percent and each node's level and share (to 1%).</summary>
        static long Key(Game game, SkillDef skill)
        {
            var ss = game.State.Skill(skill.Id);
            long k = game.SkillProficiency(skill.Id);
            if (skill.Kind == SkillKind.Quest) return k * 1000 + Quests.DoneCount(game.Content, game.State);
            foreach (var n in skill.Nodes)
                if (Proficiency.CountsForSkill(n) && Cartography.Known(game.State, n))
                    k = k * 31 + ss.ProficiencyLevel(n.Id) * 1000 + (int)(Proficiency.NodeShareFilled(skill, ss, n) * 100);
            return k;
        }

        static void Fill(VisualElement body, Game game, SkillDef skill)
        {
            var ss = game.State.Skill(skill.Id);
            int pct = game.SkillProficiency(skill.Id);
            var next = Proficiency.NextSkillUnlock(Proficiency.UnlocksFor(skill.Id), pct);
            bool quests = skill.Kind == SkillKind.Quest;
            var nodes = new List<NodeDef>();
            foreach (var n in skill.Nodes) if (Proficiency.CountsForSkill(n) && Cartography.Known(game.State, n)) nodes.Add(n); // hidden ones once found

            // Intro: the framed medal and what the percent means.
            var intro = Ui.Div("row", "skill-prof-intro");
            intro.Add(Banner.Frame(Art.Sprite(Art.Load("Ui", "icon_proficiency"), 0, "Proficiency"), "skill-prof-frame"));
            intro.Add(Ui.Text(quests ? "Every quest you finish adds its share: more for longer quests with higher requirements."
                : "Proficiency earned on your " + nodes.Count + " " + skill.Name + " nodes, each up to its share. 100% = about " + GameRules.SkillProficiencyHours + " hours of work, spread over every node.", "skill-prof-sub"));
            body.Add(intro);

            // The big percent box, its bar and the summary line.
            var top = Ui.Div("row", "skill-prof-top");
            top.Add(Ui.Text(pct + "%", "skill-prof-big"));
            var topCol = Ui.Div("skill-prof-top-col");
            var bar = new Bar("skill-prof-bar");
            bar.Set(pct / 100.0);
            topCol.Add(bar);
            var fill = new Dictionary<NodeDef, double>();
            foreach (var n in nodes) fill[n] = Proficiency.NodeShareFilled(skill, ss, n);
            int full = 0;
            foreach (var n in nodes) if (fill[n] >= 1) full++;
            var line = Ui.Div("row", "skill-prof-line");
            line.Add(Ui.Text(quests ? Quests.DoneCount(game.Content, game.State) + " of " + game.Content.QuestList.Count + " quests done"
                : full + " of " + nodes.Count + " nodes at their share", "skill-prof-count"));
            line.Add(Ui.Text(next != null ? "Next unlock: " + next.Percent + "%" : "Every unlock reached", "skill-prof-next"));
            topCol.Add(line);
            top.Add(topCol);
            body.Add(top);

            // Unlocks: skill-wide bonuses on top of each node's own proficiency.
            body.Add(Banner.Section("Unlocks", quests ? "for every quest from then on" : "skill-wide, on top of each node's own proficiency", "skill-prof-section"));
            foreach (var u in Proficiency.UnlocksFor(skill.Id))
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

            if (quests) { QuestTiles(body, game); return; }

            // Your nodes, least filled first: their shares are what's left to earn.
            body.Add(Banner.Section("Your nodes", "least filled first: each counts up to its share", "skill-prof-section"));
            nodes.Sort((a, b) =>
            {
                double xa = fill[a], xb = fill[b];
                return xa != xb ? xa.CompareTo(xb) : a.LevelRequired.CompareTo(b.LevelRequired);
            });
            var grid = Ui.Div("row", "skill-prof-nodes");
            foreach (var n in nodes)
            {
                int lvl = ss.ProficiencyLevel(n.Id);
                double filled = fill[n];
                var tile = Banner.DimCard("row", "skill-prof-node");
                tile.EnableInClassList("maxed", filled >= 1);
                tile.Add(Banner.Well(Art.Sprite(Art.Node(n), 0, n.Name), "skill-prof-node-well"));
                var col = Ui.Div("skill-prof-node-col");
                var nameRow = Ui.Div("row", "skill-prof-node-row");
                nameRow.Add(Ui.Text(n.Name, "skill-prof-node-name"));
                nameRow.Add(Ui.Text(lvl.ToString(), "skill-prof-node-lvl"));
                col.Add(nameRow);
                var nb = new Bar("skill-prof-node-bar");
                nb.Set(filled); // the bar is the node's share; the number is its own proficiency level
                col.Add(nb);
                tile.Add(col);
                HoverCard.Hint(tile, n.Name + ": proficiency " + lvl + " · " + (int)(filled * 100) + "% of its share · " + Proficiency.Benefits(lvl, n.Inputs.Count > 0));
                grid.Add(tile);
            }
            body.Add(grid);
        }

        /// <summary>Questing's tiles: every quest with the proficiency it gives, its bar full once it is done.</summary>
        static void QuestTiles(VisualElement body, Game game)
        {
            body.Add(Banner.Section("Your quests", "what each one adds when you finish it", "skill-prof-section"));
            var grid = Ui.Div("row", "skill-prof-nodes");
            foreach (var q in game.Content.QuestList)
            {
                bool done = Quests.IsDone(game.State, q.Id);
                var tile = Banner.DimCard("row", "skill-prof-node");
                tile.EnableInClassList("maxed", done);
                tile.Add(Banner.Well(Art.Sprite(Art.Load("Quests", q.Id), 0, q.Name), "skill-prof-node-well"));
                var col = Ui.Div("skill-prof-node-col");
                var nameRow = Ui.Div("row", "skill-prof-node-row");
                nameRow.Add(Ui.Text(q.Name, "skill-prof-node-name"));
                nameRow.Add(Ui.Text("+" + q.Proficiency + "%", "skill-prof-node-lvl"));
                col.Add(nameRow);
                var bar = new Bar("skill-prof-node-bar");
                bar.Set(done ? 1 : 0);
                col.Add(bar);
                tile.Add(col);
                HoverCard.Attach(tile, WikiKind.Quest, q.Id);
                grid.Add(tile);
            }
            body.Add(grid);
        }
    }
}
