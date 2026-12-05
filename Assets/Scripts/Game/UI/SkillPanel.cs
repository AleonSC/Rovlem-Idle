using System.Collections.Generic;
using System.Text;
using UnityEngine.UIElements;
using Rovlem.Util;

namespace Rovlem.Unity.UI
{
    /// <summary>
    /// One skill: header with level and XP, then a card per node. Click a card to start it; click the
    /// active card to work faster (active play). Locked nodes show their level requirement.
    /// </summary>
    public sealed class SkillPanel : Panel
    {
        readonly Game game;
        readonly SkillDef skill;
        readonly Toasts toasts;
        readonly Label levelText;
        readonly Label xpText;
        readonly Bar xpBar;
        readonly List<NodeCard> cards = new List<NodeCard>();
        readonly WorkScene scene;
        readonly Label boostText;

        public SkillPanel(Game game, SkillDef skill, Toasts toasts) : base("panel", "skill-panel")
        {
            this.game = game;
            this.skill = skill;
            this.toasts = toasts;
            var color = Theme.Skill(skill.Id);

            var header = Ui.Div("panel-header");
            header.Add(Art.Badge(Art.Skill(skill.Id), skill.Name, color));
            var col = Ui.Div("header-col");
            var row = Ui.Div("row");
            row.Add(Ui.Text(skill.Name, "h1"));
            levelText = Ui.Text("", "level-pill");
            row.Add(levelText);
            col.Add(row);
            xpBar = new Bar("bar-xp");
            xpBar.SetColor(color);
            col.Add(xpBar);
            xpText = Ui.Text("", "dim", "small");
            col.Add(xpText);
            header.Add(col);
            boostText = Ui.Text("", "boost-pill");
            boostText.tooltip = "Speed from the shop: workers, tools and know-how";
            if (game.Content.UpgradesForSkill(skill.Id).Count > 0) header.Add(boostText);
            Root.Add(header);

            scene = new WorkScene(game, skill);
            if (scene.Available) Root.Add(scene.Root);

            Root.Add(Ui.Text(skill.Kind == SkillKind.Processing
                ? "Uses materials from your bank. Click the active recipe to work faster."
                : "Click the active node to work faster.", "hint"));

            var scroll = new ScrollView();
            scroll.AddToClassList("panel-scroll");
            var grid = Ui.Div("card-grid");
            foreach (var n in skill.Nodes)
            {
                var card = new NodeCard(this, n);
                cards.Add(card);
                grid.Add(card.Root);
            }
            scroll.Add(grid);
            Root.Add(scroll);

            game.ActionCompleted += info =>
            {
                if (game.IsSimulating || info.SkillId != skill.Id || Root.panel == null) return;
                foreach (var c in cards) if (c.Node.Id == info.NodeId) c.Hit();
            };
        }

        public override void Refresh()
        {
            var ss = game.State.Skill(skill.Id);
            int lvl = ss.Level;
            Ui.SetText(levelText, "Lv " + lvl);
            xpBar.Set(XpTable.ProgressToNext(ss.Xp));
            Ui.SetText(xpText, lvl >= XpTable.MaxLevel
                ? Format.Whole(ss.Xp) + " xp · max level"
                : Format.Whole(ss.Xp) + " / " + Format.Whole(XpTable.XpForLevel(lvl + 1)) + " xp");
            var b = game.Boosts(skill.Id);
            Ui.SetText(boostText, ShopPanel.BoostSummary(b));
            foreach (var c in cards) c.Refresh(ss);
            scene.Refresh();
        }

        void OnCardClicked(NodeCard card)
        {
            var n = card.Node;
            var sa = game.CurrentAction as SkillAction;
            if (sa != null && sa.Node == n)
            {
                game.ActiveClick();
                Ui.Pulse(card.Root, "pulse");
                card.Hit();
                return;
            }
            string reason;
            if (!game.StartSkill(skill.Id, n.Id, out reason)) toasts.Show(reason, "toast-danger");
        }

        sealed class NodeCard
        {
            public readonly NodeDef Node;
            public readonly VisualElement Root;
            readonly SkillPanel panel;
            readonly Label meta;
            readonly Label inputs;
            readonly Label masteryText;
            readonly Bar masteryBar;
            readonly Bar progress;
            readonly Label status;
            readonly Label lockText;
            readonly VisualElement sprite;
            readonly StringBuilder sb = new StringBuilder();

            public NodeCard(SkillPanel panel, NodeDef node)
            {
                this.panel = panel;
                Node = node;
                var color = Theme.Skill(node.SkillId);
                Root = Ui.Div("card", "node-card");
                Root.RegisterCallback<ClickEvent>(e => panel.OnCardClicked(this));

                var art = Ui.Div("node-art");
                art.style.borderBottomColor = color;
                sprite = Art.Sprite(Art.Node(node), Art.Px3, node.Name, "node-sprite");
                art.Add(sprite);
                status = Ui.Text("", "node-status");
                art.Add(status);
                Root.Add(art);

                var body = Ui.Div("node-body");
                body.Add(Ui.Text(node.Name, "node-title"));
                meta = Ui.Text("", "dim", "small");
                body.Add(meta);

                var gives = new StringBuilder("Gives ");
                for (int i = 0; i < node.Outputs.Count; i++)
                {
                    var d = node.Outputs[i];
                    if (i > 0) gives.Append(", ");
                    gives.Append(panel.game.Content.ItemName(d.ItemId));
                    if (d.Chance < 1) gives.Append(" (rare)");
                }
                body.Add(Ui.Text(gives.ToString(), "node-gives"));
                inputs = Ui.Text("", "node-needs");
                Ui.Show(inputs, node.Inputs.Count > 0);
                body.Add(inputs);

                var mrow = Ui.Div("row", "mastery-row");
                masteryText = Ui.Text("", "mastery-text");
                mrow.Add(masteryText);
                body.Add(mrow);
                masteryBar = new Bar("bar-thin", "bar-mastery");
                body.Add(masteryBar);
                Root.Add(body);

                progress = new Bar("bar-progress");
                progress.SetColor(color);
                Root.Add(progress);

                lockText = Ui.Text("Requires level " + node.LevelRequired, "lock-text");
                Root.Add(lockText);
            }

            /// <summary>Chop/strike wobble, on every completed action and click.</summary>
            public void Hit() { Ui.Pulse(sprite, "chop", 0.09f); }

            public void Refresh(SkillState ss)
            {
                var game = panel.game;
                bool locked = ss.Level < Node.LevelRequired;
                var sa = game.CurrentAction as SkillAction;
                bool active = sa != null && sa.Node == Node;
                bool canAfford = game.State.Bank.HasAll(Node.Inputs);

                Root.EnableInClassList("locked", locked);
                Root.EnableInClassList("active", active);
                Root.EnableInClassList("short", !locked && !canAfford);
                Ui.Show(lockText, locked);
                Ui.Show(progress, active);
                if (active) progress.Set(sa.Progress01);
                Ui.SetText(status, active ? "WORKING" : (!locked && !canAfford ? "NO MATERIALS" : ""));

                int m = ss.MasteryLevel(Node.Id);
                double secs = panel.game.ActionSeconds(Node);
                Ui.SetText(meta, Format.Seconds(secs) + "  ·  " + Format.Whole(Node.Xp) + " xp  ·  Lv " + Node.LevelRequired);
                Ui.SetText(masteryText, "Mastery " + m + (m >= XpTable.MaxLevel ? " (max)" : ""));
                masteryBar.Set(XpTable.ProgressToNext(ss.GetMasteryXp(Node.Id)));

                if (Node.Inputs.Count > 0)
                {
                    sb.Length = 0;
                    sb.Append("Needs ");
                    for (int i = 0; i < Node.Inputs.Count; i++)
                    {
                        var input = Node.Inputs[i];
                        if (i > 0) sb.Append(", ");
                        sb.Append(input.Count).Append(' ').Append(game.Content.ItemName(input.ItemId))
                          .Append(" (").Append(Format.Compact(game.State.Bank.Count(input.ItemId))).Append(')');
                    }
                    Ui.SetText(inputs, sb.ToString());
                }
            }
        }
    }
}
