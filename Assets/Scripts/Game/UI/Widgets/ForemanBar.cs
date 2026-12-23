using System.Collections.Generic;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Under a skill's work scene: once the skill's foreman is hired (Shop), pick the node they work while you're
    /// elsewhere, see what they're doing, or send them home. Hidden until hired, and for skills that sell no foreman.
    /// Folds to the title and status; clicking them shows the node picks (closed by default, the choice is saved).
    /// </summary>
    public sealed class ForemanBar
    {
        public readonly VisualElement Root;
        readonly Game game;
        readonly SkillDef skill;
        readonly Toasts toasts;
        readonly Label status;
        readonly Button home;
        readonly List<VisualElement> chips = new List<VisualElement>();
        long stamp;

        /// <summary>False when the skill sells no foreman: leave Root out of the panel.</summary>
        public readonly bool Available;

        public ForemanBar(Game game, SkillDef skill, Toasts toasts)
        {
            this.game = game;
            this.skill = skill;
            this.toasts = toasts;
            // A dim banner strip (gold edge while the foreman works).
            Root = Banner.DimCard("card", "foreman-bar", "hidden");
            var u = game.ForemanUpgrade(skill.Id);
            Available = u != null;
            if (!Available) return;

            // The head (chevron, icon in a well, title and status) is the folded line. Portrait stacks the head, the
            // picks and Send home (USS).
            var head = Ui.Div("row", "foreman-head");
            var caret = Art.Sprite(Art.Load("Ui", "chevron_right"), 0, ">", "fold-caret", "foreman-caret");
            head.Add(caret);
            var well = Ui.Div("foreman-well");
            well.Add(HoverCard.Attach(Art.Sprite(Art.Upgrade(u), 0, u.Name, "foreman-icon"), WikiKind.Upgrade, u.Id));
            head.Add(well);
            var col = Ui.Div("foreman-col");
            var title = Ui.Div("row");
            title.Add(Ui.Text(skill.ForemanTitle, "card-title", "foreman-title"));
            col.Add(title);
            status = Ui.Text("", "small", "foreman-status");
            col.Add(status);
            head.Add(col);
            Root.Add(head);
            FoldMotion.BindMorph(Root, "fold.foreman/" + skill.Id, false, col, caret);
            HoverCard.Hint(col, "Gathers at " + Format.Percent(GameRules.ForemanRate) + " of your speed on the node you pick, whenever you're not training "
                + skill.Name + ", offline too. No XP.");

            var picks = Ui.Div("foreman-nodes");
            foreach (var n in skill.Nodes)
            {
                if (!Game.ForemanCanWork(n)) continue;
                var chip = Ui.Div("foreman-node");
                chip.userData = n;
                chip.Add(Art.Sprite(Art.Node(n), Art.Px1, n.Name, "foreman-node-icon"));
                chip.Add(Ui.LevelBadge(n.LevelRequired));
                var id = n.Id;
                Ui.OnClick(chip, e => Assign(id));
                chips.Add(chip);
                picks.Add(chip);
            }
            Root.Add(picks);
            home = Ui.Btn("Send home", () => Assign(null), "btn-small", "foreman-home");
            Root.Add(home);
        }

        public void Refresh()
        {
            if (!Available) return;
            bool hired = game.HasForeman(skill.Id);
            var node = game.ForemanNode(skill.Id);
            bool working = game.ForemanWorking(skill.Id);
            // The status line follows these (hired, the node, whether it's open: stats, whether you train the skill):
            // stamp them first and build the text only when they move.
            var sa = game.CurrentAction as SkillAction;
            bool training = sa != null && sa.Skill == skill;
            var sig = new Stamp().Add(hired).Add(node).Add(working).Add(training).Add(game.StatVersion)
                .Add(game.State.Level(skill.Id)).Add(game.State.Upgrades.Count);
            if (node != null && working) sig = sig.Add(game.ForemanSeconds(node));
            if (!sig.Changed(ref stamp)) return;
            string text = game.ForemanStatus(skill.Id);

            Ui.Show(Root, hired);
            if (!hired) return;
            Root.EnableInClassList("active", working);
            Ui.SetText(status, working ? text + "  ·  a trip every " + Format.Seconds(game.ForemanSeconds(node)) : text);
            Ui.Show(home, node != null);
            foreach (var chip in chips)
            {
                var n = (NodeDef)chip.userData;
                string why = game.CanAssignForeman(skill.Id, n.Id);
                Ui.Show(chip, Cartography.Known(game.State, n)); // a hidden node shows once it's found
                chip.EnableInClassList("selected", node == n);
                chip.EnableInClassList("locked", why != null);
                HoverCard.Hint(chip, why != null ? n.Name + ": " + why : n.Name + "  ·  a trip every " + Format.Seconds(game.ForemanSeconds(n)));
            }
        }

        void Assign(string nodeId)
        {
            string why;
            if (!game.AssignForeman(skill.Id, nodeId, out why)) { toasts.Show(why, "toast-danger"); return; }
            stamp = 0;
            if (nodeId == null) toasts.Show(skill.Name + " " + skill.ForemanWord + " sent home", "toast-info", null, Art.Skill(skill.Id));
            else toasts.Show(skill.Name + " " + skill.ForemanWord + ": " + skill.Node(nodeId).Name, "toast-level", null, Art.Node(skill.Node(nodeId)));
        }
    }
}
