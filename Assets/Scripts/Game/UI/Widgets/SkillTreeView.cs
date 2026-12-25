using System.Collections.Generic;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// A combat style page's Skill tree tab (<see cref="StylePage"/>), drawn as a tree: the style's icon at the top
    /// splits into its branches (Core <see cref="TalentDef.Col"/>), each a trunk of talents joined by links (gold once
    /// open). Diamonds hang off some talents: a side node (<see cref="TalentDef.Side"/>), or an empty socket for one later. Click a talent to see it in
    /// the details card at the right, where + Rank spends a point. Rules in Core <see cref="Talents"/>.
    /// </summary>
    public sealed class SkillTreeView
    {
        public readonly VisualElement Root;
        readonly Game game;
        readonly SkillDef skill;
        string selected, message;
        readonly System.Func<VisualElement> headLead;

        /// <summary>Where the empty sockets go: (row, column, side) with side -1 left, 1 right. Look only; a side node there takes its place.</summary>
        static readonly int[,] Sockets = { { 0, 0, -1 }, { 1, 1, 1 }, { 1, 2, 1 }, { 2, 0, -1 }, { 2, 2, -1 } };

        /// <param name="headLead">Optional: builds an element for the head's left end (Hitpoints' Vitals button).</param>
        public SkillTreeView(Game game, SkillDef skill, System.Func<VisualElement> headLead = null)
        {
            this.game = game;
            this.skill = skill;
            this.headLead = headLead;
            Root = Ui.Div("skilltree-tab");
            Redraw();
        }

        public void Redraw()
        {
            Root.Clear();
            var c = game.Content;
            var st = game.State;
            int level = st.Level(skill.Id), free = Talents.PointsFree(c, st, skill.Id), spent = Talents.PointsSpent(c, st, skill.Id);
            int nextPoint = Talents.NextPointLevel(level);
            bool always = !CombatStyle.IsStyle(skill.Id); // Hitpoints' Survival tree works whatever you fight with
            bool active = always || CombatStyle.Of(c, st) == skill.Id;
            var talents = new List<TalentDef>(c.TalentsFor(skill.Id));
            talents.Sort((a, b) => a.Col != b.Col ? a.Col.CompareTo(b.Col) : a.Row != b.Row ? a.Row.CompareTo(b.Row) : System.Math.Abs(a.Side).CompareTo(System.Math.Abs(b.Side)));
            if (talents.Count == 0) return;
            if (c.Talent(selected) == null)
            {
                selected = talents[0].Id;
                foreach (var t in talents) if (game.CanLearnTalent(t.Id) == null) { selected = t.Id; break; }
            }

            var head = Ui.Div("row", "tree-head");
            if (headLead != null) head.Add(headLead());
            var points = Banner.Tag((free == 0 ? "NO" : free.ToString()) + (free == 1 ? " POINT" : " POINTS") + " TO SPEND", "skilltree-points");
            points.EnableInClassList("off", free == 0);
            head.Add(points);
            head.Add(Ui.Text(spent + " spent  ·  1 point every " + GameRules.LevelsPerSkillPoint + " " + skill.Name + " levels"
                + (nextPoint > 0 ? "  ·  next at level " + nextPoint : ""), "tree-head-note"));
            var note = Ui.Div("row", "skilltree-note", "tree-head-active");
            note.Add(Banner.Gem("skilltree-note-gem"));
            note.Add(Ui.Text(always ? "Always on, whatever style you fight with" : active ? "Active: you fight with " + skill.Name : "Only while you fight with " + skill.Name, "small", "skilltree-note-text"));
            note.EnableInClassList("active", active);
            head.Add(note);
            var reset = Ui.Btn("Reset", () => { game.ResetTalents(skill.Id); message = "Points refunded"; Redraw(); }, "btn-ghost", "btn-small");
            reset.SetEnabled(spent > 0);
            HoverCard.Hint(reset, "Take every point back. Free.");
            head.Add(reset);
            Root.Add(head);

            var row = Ui.Div("row", "tree-row");
            row.Add(BuildTree(talents));
            row.Add(BuildDetail(c.Talent(selected), free));
            Root.Add(row);
            var status = Ui.Text(message ?? "", "small", "skilltree-status");
            Ui.Show(status, !string.IsNullOrEmpty(message));
            Root.Add(status);
            message = null;
        }

        VisualElement BuildTree(List<TalentDef> talents)
        {
            var c = game.Content;
            var st = game.State;
            var area = Ui.Div("tree-area");
            area.Add(Banner.Frame(Art.Sprite(Art.Skill(skill.Id), 0, skill.Name), "tree-root"));
            area.Add(Ui.Div("tree-stem"));
            var cols = new SortedDictionary<int, List<TalentDef>>();
            foreach (var t in talents)
            {
                if (t.Side != 0) continue; // drawn beside the talent it needs
                List<TalentDef> l;
                if (!cols.TryGetValue(t.Col, out l)) cols[t.Col] = l = new List<TalentDef>();
                l.Add(t);
            }
            var colsRow = Ui.Div("row", "tree-cols");
            int ci = 0, last = cols.Count - 1;
            foreach (var kv in cols)
            {
                var col = Ui.Div("tree-col");
                // The branch bar: half lines meet the next column's, then a drop to the first talent.
                var top = Ui.Div("tree-branch-top");
                if (ci > 0) top.Add(Ui.Div("tree-bar", "left"));
                if (ci < last) top.Add(Ui.Div("tree-bar", "right"));
                top.Add(Ui.Div("tree-drop"));
                col.Add(top);
                foreach (var t in kv.Value)
                {
                    var need = c.Talent(t.Requires);
                    bool open = need == null || Talents.Rank(st, need.Id) >= t.RequiresRank;
                    if (need != null)
                    {
                        var link = Ui.Div("tree-link");
                        link.EnableInClassList("open", open);
                        HoverCard.Hint(link, open ? "Open" : "Needs " + need.Name + " rank " + t.RequiresRank);
                        col.Add(link);
                    }
                    var tier = Ui.Div("row", "tree-tier");
                    tier.Add(Beside(talents, t, -1));
                    tier.Add(Node(t, open));
                    tier.Add(Beside(talents, t, 1));
                    col.Add(tier);
                }
                colsRow.Add(col);
                ci++;
            }
            area.Add(colsRow);
            var legend = Ui.Div("row", "tree-legend");
            legend.Add(Ui.Div("tree-socket-gem", "small"));
            legend.Add(Ui.Text("Side node socket: coming later", "tree-legend-text"));
            area.Add(legend);
            return area;
        }

        /// <summary>What hangs left (-1) or right (1) of a talent: its side node, an empty socket or nothing.</summary>
        VisualElement Beside(List<TalentDef> talents, TalentDef t, int side)
        {
            foreach (var s in talents)
                if (s.Side == side && s.Row == t.Row && s.Col == t.Col) return SideNode(s, Talents.Rank(game.State, t.Id) >= s.RequiresRank);
            return Socket(t.Row, t.Col, side);
        }

        static VisualElement Socket(int row, int col, int side)
        {
            var box = Ui.Div("row", "tree-socket-space");
            box.EnableInClassList("left", side < 0);
            bool has = false;
            for (int i = 0; i < Sockets.GetLength(0); i++)
                if (Sockets[i, 0] == row && Sockets[i, 1] == col && Sockets[i, 2] == side) has = true;
            if (!has) return box;
            box.Add(Ui.Div("tree-socket-stub"));
            var gem = Ui.Div("tree-socket-gem");
            HoverCard.Hint(gem, "A socket for a side node (coming later)");
            box.Add(gem);
            return box;
        }

        /// <summary>A side node: a diamond on a link from its talent's frame, clicked and ranked up like any other.</summary>
        VisualElement SideNode(TalentDef t, bool open)
        {
            var box = Ui.Div("row", "tree-socket-space", "filled");
            box.EnableInClassList("left", t.Side < 0);
            var link = Ui.Div("tree-side-link");
            link.EnableInClassList("open", open);
            box.Add(link);
            var gem = Ui.Div("tree-side-gem");
            gem.Add(Art.Sprite(Art.Talent(t.Effect), 0, t.Name, "tree-side-sprite"));
            var well = Ui.Div("tree-side-well");
            well.Add(gem);
            box.Add(Fill(Ui.Div("tree-node", "side"), well, t, open));
            return box;
        }

        VisualElement Node(TalentDef t, bool open)
        {
            return Fill(Ui.Div("tree-node"), Banner.Frame(Art.Sprite(Art.Talent(t.Effect), 0, t.Name), "tree-node-frame"), t, open);
        }

        /// <summary>A node's parts, the same for a branch talent and a side node: its icon's frame with a lock or +, name, rank pips and click.</summary>
        VisualElement Fill(VisualElement node, VisualElement frame, TalentDef t, bool open)
        {
            int rank = Talents.Rank(game.State, t.Id);
            bool can = game.CanLearnTalent(t.Id) == null;
            node.EnableInClassList("learned", rank > 0);
            node.EnableInClassList("maxed", rank >= t.MaxRank);
            node.EnableInClassList("locked", !open);
            node.EnableInClassList("selected", t.Id == selected);
            if (!open) frame.Add(Art.Sprite(Art.Load("Ui", "lock"), 0, "Locked", "tree-node-lock"));
            if (can) frame.Add(Banner.Tag("+", "tree-node-plus"));
            node.Add(frame);
            node.Add(Ui.Text(t.Name, "tree-node-name"));
            node.Add(Pips(rank, t.MaxRank, "tree-pips"));
            HoverCard.Hint(node, t.Name + ": " + t.Describe(1) + " per rank" + (open ? "" : "\nNeeds " + game.Content.Talent(t.Requires).Name + " rank " + t.RequiresRank));
            var id = t.Id;
            Ui.OnClick(node, e => { selected = id; Redraw(); });
            return node;
        }

        static VisualElement Pips(int rank, int max, string cls)
        {
            var pips = Ui.Div("row", cls);
            for (int i = 0; i < max; i++)
            {
                var p = Ui.Div("tree-pip");
                p.EnableInClassList("on", i < rank);
                pips.Add(p);
            }
            return pips;
        }

        VisualElement BuildDetail(TalentDef t, int free)
        {
            var c = game.Content;
            int rank = Talents.Rank(game.State, t.Id);
            string why = game.CanLearnTalent(t.Id);
            var card = Banner.Card("card", "tree-detail");
            card.Add(Ui.Text(t.Side != 0 ? "SIDE NODE" : "TIER " + (t.Row + 1), "tree-detail-kicker"));
            card.Add(Banner.Frame(Art.Sprite(Art.Talent(t.Effect), 0, t.Name), "tree-detail-frame"));
            card.Add(Ui.Text(t.Name, "tree-detail-name"));
            var rankRow = Ui.Div("row", "tree-detail-rank");
            rankRow.Add(Pips(rank, t.MaxRank, "tree-pips"));
            rankRow.Add(Ui.Text(rank + " / " + t.MaxRank, "tree-detail-rank-text"));
            card.Add(rankRow);
            card.Add(Ui.Text(t.Describe(1) + " per rank", "tree-detail-desc"));
            card.Add(Banner.Rule("tree-detail-rule"));
            card.Add(Line("Now", rank > 0 ? t.Describe(rank) : "Nothing yet", null));
            card.Add(Line("Next rank", rank < t.MaxRank ? t.Describe(rank + 1) : "Maxed", rank < t.MaxRank ? "up" : null));
            var opens = new List<string>();
            foreach (var o in c.TalentsFor(skill.Id)) if (o.Requires == t.Id) opens.Add(o.Name + " at rank " + o.RequiresRank);
            if (opens.Count > 0) card.Add(Line("Opens", string.Join(", ", opens.ToArray()), null));
            var need = c.Talent(t.Requires);
            if (need != null) card.Add(Line("Needs", need.Name + " rank " + t.RequiresRank, Talents.Rank(game.State, need.Id) >= t.RequiresRank ? null : "down"));
            card.Add(Ui.Div("spacer"));
            var id = t.Id;
            var btn = Ui.Btn("+ RANK", () =>
            {
                string reason;
                if (!game.LearnTalent(id, out reason)) message = reason;
                Redraw();
            }, why == null ? "btn-primary" : "btn-secondary");
            btn.SetEnabled(why == null);
            var ribbon = Banner.Ribbon(btn, "tree-rank-ribbon");
            ribbon.EnableInClassList("off", why != null);
            card.Add(ribbon);
            card.Add(Ui.Text(why ?? (free + (free == 1 ? " point" : " points") + " to spend"), "tree-detail-why"));
            return card;
        }

        static VisualElement Line(string label, string value, string tone)
        {
            var l = Ui.Div("row", "tree-detail-line");
            l.Add(Ui.Text(label, "tree-detail-label"));
            var v = Ui.Text(value, "tree-detail-value");
            if (tone != null) v.AddToClassList(tone);
            l.Add(v);
            return l;
        }
    }
}
