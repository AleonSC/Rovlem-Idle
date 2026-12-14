using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Popup from Combat → Skill trees: one combat style's talents (Core <see cref="Talents"/>) in three columns, top
    /// to bottom. Click a talent to spend a skill point on it; the popup redraws itself after every change.
    /// </summary>
    public static class SkillTree
    {
        public static void Open(VisualElement from, Game game, string skillId)
        {
            var skill = game.Content.Skill(skillId);
            if (skill == null) return;
            Popup.Open(from, skill.Name + " skill tree", Build(game, skill), "skilltree-popup");
        }

        /// <summary>The tree as an element to put anywhere (the Melee, Ranged and Magic pages show it inline).</summary>
        public static VisualElement Build(Game game, SkillDef skill)
        {
            var body = Ui.Div("skilltree");
            Fill(body, game, skill, null);
            return body;
        }

        /// <summary>Redraw a tree made by <see cref="Build"/> (after a level-up or a weapon change).</summary>
        public static void Redraw(VisualElement body, Game game, SkillDef skill) { Fill(body, game, skill, null); }

        static void Fill(VisualElement body, Game game, SkillDef skill, string message)
        {
            body.Clear();
            var c = game.Content;
            var st = game.State;
            int level = st.Level(skill.Id), free = Talents.PointsFree(c, st, skill.Id), spent = Talents.PointsSpent(c, st, skill.Id);
            int next = Talents.NextPointLevel(level);
            bool active = CombatStyle.Of(c, st) == skill.Id;

            var head = Ui.Div("row", "skilltree-head");
            head.Add(Banner.Frame(Art.Sprite(Art.Skill(skill.Id), 0, skill.Name), "skilltree-frame"));
            var col = Ui.Div("header-col");
            var pointsRow = Ui.Div("row");
            var points = Banner.Tag((free == 0 ? "NO" : free.ToString()) + (free == 1 ? " POINT" : " POINTS") + " TO SPEND", "skilltree-points");
            points.EnableInClassList("off", free == 0);
            pointsRow.Add(points);
            col.Add(pointsRow);
            col.Add(Ui.Text("Level " + level + "  ·  " + spent + " spent" + (next > 0 ? "  ·  next point at level " + next : ""), "dim", "small"));
            head.Add(col);
            var reset = Ui.Btn("Reset", () => { game.ResetTalents(skill.Id); Fill(body, game, skill, "Points refunded"); }, "btn-ghost", "btn-small");
            reset.SetEnabled(spent > 0);
            HoverCard.Hint(reset, "Take every point back. Free.");
            head.Add(reset);
            body.Add(head);
            var note = Ui.Div("row", "skilltree-note");
            note.Add(Banner.Gem("skilltree-note-gem"));
            note.Add(Ui.Text(active ? "Active: you are fighting with " + skill.Name + "."
                : "Only applies while you fight with a " + skill.Name + " weapon.", "small", "skilltree-note-text"));
            note.EnableInClassList("active", active);
            body.Add(note);

            // Columns are the branches; a talent's row is its place down the column.
            var grid = Ui.Div("skilltree-grid");
            var cols = new System.Collections.Generic.SortedDictionary<int, VisualElement>();
            var talents = new System.Collections.Generic.List<TalentDef>(c.TalentsFor(skill.Id));
            talents.Sort((a, b) => a.Col != b.Col ? a.Col.CompareTo(b.Col) : a.Row.CompareTo(b.Row));
            foreach (var t in talents)
            {
                VisualElement column;
                if (!cols.TryGetValue(t.Col, out column)) { cols[t.Col] = column = Ui.Div("skilltree-col"); grid.Add(column); }
                var talent = t;
                int rank = Talents.Rank(st, t.Id);
                string why = game.CanLearnTalent(t.Id);
                var need = c.Talent(t.Requires);
                bool open = need == null || Talents.Rank(st, need.Id) >= t.RequiresRank;
                if (need != null)
                {
                    var link = Ui.Div("talent-link");
                    link.Add(Ui.Div("talent-link-line"));
                    link.Add(Ui.Div("talent-link-gem"));
                    link.EnableInClassList("open", open);
                    column.Add(link);
                }
                // Square card: the icon in a well and the rank as a tag; its edge says learned / can learn / maxed (◆).
                var tile = Ui.Div("talent");
                tile.Add(Banner.Diamond());
                tile.EnableInClassList("learned", rank > 0);
                tile.EnableInClassList("maxed", rank >= t.MaxRank);
                tile.EnableInClassList("picked", rank >= t.MaxRank); // shows its ◆
                tile.EnableInClassList("can", why == null);
                tile.EnableInClassList("locked", !open);
                var top = Ui.Div("row", "talent-top");
                top.Add(Banner.Well(Art.Sprite(Art.Talent(t.Effect), Art.Px1, t.Name, "talent-icon"), "talent-well"));
                var rankTag = Banner.Tag(rank + " / " + t.MaxRank, "small", "talent-rank");
                rankTag.EnableInClassList("off", rank == 0);
                top.Add(rankTag);
                tile.Add(top);
                tile.Add(Ui.Text(t.Name, "talent-name"));
                tile.Add(Ui.Text(rank > 0 ? t.Describe(rank) : t.Describe(1) + " per rank", "talent-desc"));
                if (!open) tile.Add(Ui.Text("Needs " + need.Name + " " + t.RequiresRank, "talent-need"));
                HoverCard.Hint(tile, t.Name + ": " + t.Describe(1) + " per rank, up to " + t.Describe(t.MaxRank)
                    + (why != null ? "\n" + why : "\nClick to spend a point"));
                Ui.OnClick(tile, e =>
                {
                    string reason;
                    Fill(body, game, skill, game.LearnTalent(talent.Id, out reason) ? null : reason);
                });
                column.Add(tile);
            }
            body.Add(grid);
            var status = Ui.Text(message ?? "", "small", "skilltree-status");
            Ui.Show(status, !string.IsNullOrEmpty(message));
            body.Add(status);
        }
    }
}
