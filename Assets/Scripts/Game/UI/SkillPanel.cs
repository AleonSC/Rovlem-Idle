using System;
using System.Collections.Generic;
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
        readonly List<NodeGroup> groups = new List<NodeGroup>();
        readonly WorkScene scene;
        readonly Label boostText;
        // Thieving: HP and food, since getting caught hurts.
        readonly bool hasTheft;
        readonly Bar hpBar;
        readonly Label hpText;
        long headStamp, hpStamp;
        readonly System.Action<ActionCompletedInfo> onCompleted;

        public SkillPanel(Game game, SkillDef skill, Toasts toasts) : base("panel", "skill-panel")
        {
            this.game = game;
            this.skill = skill;
            this.toasts = toasts;
            var color = Theme.Skill(skill.Id);

            var header = Ui.Div("panel-header");
            header.Add(HoverCard.Attach(Art.Badge(Art.Skill(skill.Id), skill.Name, color), WikiKind.Skill, skill.Id));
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
            boostText = Ui.Text("", "boost-pill", "hidden");
            boostText.tooltip = "Speed from the shop: workers, tools and know-how";
            if (game.Content.UpgradesForSkill(skill.Id).Count > 0) header.Add(boostText);
            Root.Add(header);

            scene = new WorkScene(game, skill);
            if (scene.Available) Root.Add(scene.Root);

            foreach (var n in skill.Nodes) if (n.Theft != null) hasTheft = true;
            if (hasTheft)
            {
                var hp = Ui.Div("card", "theft-hp");
                var hpRow = Ui.Div("row");
                hpRow.Add(Ui.Text("Hitpoints", "card-title"));
                hpText = Ui.Text("", "theft-hp-text");
                hpRow.Add(hpText);
                hp.Add(hpRow);
                hpBar = new Bar("bar-hp", "tone-good");
                hp.Add(hpBar);
                Root.Add(hp);
            }

            Root.Add(Ui.Text(hasTheft
                ? "Higher level and mastery = better odds (max " + Format.Percent(GameRules.TheftMaxChance) + "). Getting caught hurts and stuns you; you eat your combat food. Knocked out at 0 HP."
                : skill.Kind == SkillKind.Processing
                ? "Uses materials from your bank. Click the active recipe to work faster."
                : "Click the active node to work faster.", "hint"));

            var scroll = new Carousel("panel-scroll");
            // Nodes with a Group (smithing: the metal) go under a header per group that folds; the rest share one grid.
            VisualElement grid = null;
            foreach (var n in skill.Nodes)
            {
                var card = new NodeCard(this, n);
                cards.Add(card);
                if (n.Group == null)
                {
                    if (grid == null) { grid = Ui.Div("card-grid"); scroll.Add(grid); }
                    grid.Add(card.Root);
                    continue;
                }
                NodeGroup g = null;
                foreach (var x in groups) if (x.Name == n.Group) g = x;
                if (g == null) { g = new NodeGroup(this, n); groups.Add(g); scroll.Add(g.Root); }
                g.Add(card);
            }
            Root.Add(scroll);

            onCompleted = info =>
            {
                if (game.IsSimulating || info.SkillId != skill.Id || Root.panel == null) return;
                foreach (var c in cards) if (c.Node.Id == info.NodeId) { if (info.Failed) c.Caught(info.Damage); else c.Hit(); }
            };
            game.ActionCompleted += onCompleted;
        }

        public override void Unbind()
        {
            game.ActionCompleted -= onCompleted;
            scene.Unbind();
        }

        public override void Refresh()
        {
            var st = game.State;
            var ss = st.Skill(skill.Id);
            int lvl = ss.Level;
            xpBar.Set(XpTable.ProgressToNext(ss.Xp));
            // Upgrades and levels change the speed shown on every card, so they redo the cards' text too.
            bool headChanged = new Stamp().Add(Math.Floor(ss.Xp)).Add(st.Upgrades.Count).Add(UpgradeLevels()).Changed(ref headStamp);
            if (headChanged)
            {
                Ui.SetText(levelText, "Lv " + lvl);
                Ui.SetText(xpText, lvl >= XpTable.MaxLevel
                    ? Format.Whole(ss.Xp) + " xp · max level"
                    : Format.Whole(ss.Xp) + " / " + Format.Whole(XpTable.XpForLevel(lvl + 1)) + " xp");
                string boost = ShopPanel.BoostSummary(game.Boosts(skill.Id));
                Ui.SetText(boostText, boost);
                Ui.Show(boostText, boost.Length > 0);
            }
            if (hasTheft)
            {
                double max = PlayerHealth.Max(st);
                double hp = PlayerHealth.Current(st);
                hpBar.Set(hp / max);
                hpBar.EnableInClassList("low", PlayerHealth.IsLow(st));
                if (new Stamp().Add(Math.Floor(hp)).Add(max).Add(st.FoodItemId).Add(st.Bank.Count(st.FoodItemId)).Changed(ref hpStamp))
                    Ui.SetText(hpText, Format.Whole(hp) + " / " + Format.Whole(max) + "  ·  food: " + (Ui.FoodText(game) ?? "none (pick one in the bank)"));
            }
            foreach (var c in cards) c.Refresh(ss, headChanged);
            foreach (var g in groups) g.Refresh(ss, headChanged);
            scene.Refresh();
        }

        long UpgradeLevels()
        {
            long sum = 0;
            foreach (var u in game.Content.UpgradesForSkill(skill.Id)) sum = sum * 31 + game.State.UpgradeLevel(u.Id);
            return sum;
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

        /// <summary>A folding header ("[bar] Bronze · 6 recipes ▸") over the cards of one NodeDef.Group.</summary>
        sealed class NodeGroup
        {
            public readonly string Name;
            public readonly VisualElement Root;
            readonly VisualElement grid;
            readonly Label info;
            readonly List<NodeCard> cards = new List<NodeCard>();
            readonly Game game;
            /// <summary>Groups the player folded, as "skill/group" (open by default). Kept across panel rebuilds.</summary>
            static readonly HashSet<string> folded = new HashSet<string>();

            public NodeGroup(SkillPanel panel, NodeDef first)
            {
                Name = first.Group;
                game = panel.game;
                Root = Ui.Div("node-group");
                var head = Ui.Div("row", "node-group-head");
                head.Add(Ui.Text("▸", "loot-caret", "node-group-caret"));
                // The icon is what the group's first node makes: for a metal, its bar.
                if (first.Outputs.Count > 0)
                {
                    string id = first.Outputs[0].ItemId;
                    head.Add(ItemIcon.Plain(panel.game.Content.Item(id), id, "icon-small"));
                }
                head.Add(Ui.Text(Name, "node-group-title"));
                info = Ui.Text("", "node-group-info");
                head.Add(info);
                Root.Add(head);
                grid = Ui.Div("card-grid", "node-group-grid");
                Root.Add(grid);
                string key = first.SkillId + "/" + Name;
                Root.EnableInClassList("open", !folded.Contains(key));
                head.RegisterCallback<ClickEvent>(e =>
                {
                    bool open = folded.Remove(key);
                    if (!open) folded.Add(key);
                    Root.EnableInClassList("open", open);
                });
            }

            public void Add(NodeCard card) { cards.Add(card); grid.Add(card.Root); }

            public void Refresh(SkillState ss, bool statsChanged)
            {
                // Lit while the current action is one of its cards, so a folded group still shows where the work is.
                var sa = game.CurrentAction as SkillAction;
                bool active = false;
                foreach (var c in cards) if (sa != null && sa.Node == c.Node) active = true;
                Root.EnableInClassList("active", active);
                if (!statsChanged) return;
                int unlocked = 0, lowest = int.MaxValue;
                foreach (var c in cards)
                {
                    if (ss.Level >= c.Node.LevelRequired) unlocked++;
                    lowest = Math.Min(lowest, c.Node.LevelRequired);
                }
                Root.EnableInClassList("locked", unlocked == 0);
                Ui.SetText(info, unlocked == 0 ? "from level " + lowest
                    : unlocked == cards.Count ? cards.Count + " recipes"
                    : unlocked + " / " + cards.Count + " unlocked");
            }
        }

        sealed class NodeCard
        {
            public readonly NodeDef Node;
            public readonly VisualElement Root;
            readonly SkillPanel panel;
            readonly List<Label> haveLabels = new List<Label>();
            readonly Label masteryText;
            readonly Bar masteryBar;
            readonly ActionTimer timer;
            readonly Label status;
            readonly Label odds; // thieving only
            /// <summary>Needs boxes the player folded, by node id (open by default). Kept across panel rebuilds.</summary>
            static readonly HashSet<string> foldedNeeds = new HashSet<string>();
            readonly Label lockText;
            readonly VisualElement sprite;
            long masteryStamp, haveStamp;

            public NodeCard(SkillPanel panel, NodeDef node)
            {
                this.panel = panel;
                Node = node;
                var color = Theme.Skill(node.SkillId);
                Root = Ui.Div("card", "node-card");
                Root.RegisterCallback<ClickEvent>(e => panel.OnCardClicked(this));

                var art = Ui.Div("node-art");
                art.style.borderBottomColor = color;
                sprite = HoverCard.Attach(Art.Sprite(Art.Node(node), Art.Px3, node.Name, "node-sprite"), WikiKind.Node, node.Id);
                art.Add(sprite);
                art.Add(Ui.LevelBadge(node.LevelRequired));
                status = Ui.Text("", "node-status");
                art.Add(status);
                Root.Add(art);

                var body = Ui.Div("node-body");
                var titleRow = Ui.Div("row", "node-title-row");
                titleRow.Add(HoverCard.Attach(Ui.Text(node.Name, "node-title"), WikiKind.Node, node.Id));
                var qBtn = Ui.Btn("+ Queue", null, "btn-ghost", "btn-small", "queue-add");
                qBtn.RegisterCallback<ClickEvent>(e =>
                {
                    e.StopPropagation();
                    panel.toasts.Enqueue(panel.game, QueueEntry.DefaultFor(node));
                });
                art.Add(qBtn);
                timer = new ActionTimer("action-timer-inline");
                timer.SetColor(color);
                titleRow.Add(timer);
                body.Add(titleRow);
                if (node.Theft != null)
                {
                    // Thieving: "[tick] 60% success / [heart] hits 10" box under the time / xp box.
                    var theft = Ui.Div("row", "theft-stats");
                    var ok = Ui.Div("theft-stat");
                    ok.Add(Art.Sprite(Art.Load("Ui", "icon_success"), 0, "Success", "theft-icon"));
                    odds = Ui.Text("", "theft-success");
                    ok.Add(odds);
                    theft.Add(ok);
                    theft.Add(Ui.Text("/", "theft-sep"));
                    var hit = Ui.Div("theft-stat");
                    hit.Add(Art.Sprite(Art.Load("Ui", "icon_hit"), 0, "Hit", "theft-icon"));
                    hit.Add(Ui.Text("hits " + node.Theft.MinHit + "–" + node.Theft.MaxHit, "theft-hit"));
                    theft.Add(hit);
                    body.Add(theft);
                }

                if (node.Inputs.Count > 0)
                {
                    // Needs box: a "Needs ▾" header (click to fold, open by default) over one line per input,
                    // "[icon] 1 × Raw Shrimp (79)"; names link to the wiki and the bank count goes green or red live.
                    var needs = Ui.Div("node-needs");
                    var head = Ui.Div("row", "loot-head", "node-needs-head");
                    head.Add(Ui.Text("Needs", "loot-title"));
                    head.Add(Ui.Text("▸", "loot-caret"));
                    needs.Add(head);
                    var needList = Ui.Div("node-needs-list");
                    needs.Add(needList);
                    string key = node.Id;
                    needs.EnableInClassList("open", !foldedNeeds.Contains(key));
                    head.RegisterCallback<ClickEvent>(e =>
                    {
                        e.StopPropagation(); // a click on the header shouldn't start/stop the card's action
                        bool open = foldedNeeds.Remove(key);
                        if (!open) foldedNeeds.Add(key);
                        needs.EnableInClassList("open", open);
                    });
                    needList.RegisterCallback<ClickEvent>(e => e.StopPropagation());
                    foreach (var input in node.Inputs)
                    {
                        var line = Ui.Div("row", "node-need");
                        line.Add(ItemIcon.Make(panel.game.Content.Item(input.ItemId), input.ItemId, "icon-small"));
                        line.Add(Ui.Text(input.Count + " ×", "node-need-count"));
                        line.Add(WikiLinks.Item(panel.game.Content, input.ItemId, "node-need-name"));
                        var have = Ui.Text("", "node-need-have");
                        haveLabels.Add(have);
                        line.Add(have);
                        needList.Add(line);
                    }
                    body.Add(needs);
                }
                if (node.Outputs.Count > 0)
                    body.Add(LootTable.Make(panel.game.Content, "node:" + node.Id, node.Outputs));

                // Mastery bar with "Mastery 51 [tree]" centred on it.
                masteryBar = new Bar("bar-mastery", "mastery-bar");
                var mrow = Ui.Div("row", "mastery-row");
                masteryText = Ui.Text("", "mastery-text");
                mrow.Add(masteryText);
                var treeBtn = Art.Sprite(Art.Load("Ui", "icon_mastery"), 0, "M", "mastery-tree-btn");
                treeBtn.tooltip = "Mastery bonuses";
                // The whole bar opens the mastery tree, not just the icon.
                masteryBar.RegisterCallback<ClickEvent>(e =>
                {
                    e.StopPropagation();
                    MasteryTree.Open(treeBtn, panel.game, node);
                });
                mrow.Add(treeBtn);
                masteryBar.Add(mrow);
                body.Add(masteryBar);
                Root.Add(body);

                lockText = Ui.Text("Requires level " + node.LevelRequired, "lock-text");
                Root.Add(lockText);
            }

            /// <summary>Chop/strike wobble, on every completed action and click.</summary>
            public void Hit() { Ui.Pulse(sprite, "chop", 0.09f); }

            /// <summary>Thieving fail: red flash and a "-N" that floats up from the card.</summary>
            public void Caught(int damage)
            {
                Ui.Pulse(Root, "caught", 0.35f);
                Ui.FloatUp(Root, Ui.Text("Caught! −" + damage, "caught-pop"), "caught-pop-rise", 1.1f);
            }

            /// <param name="statsChanged">Level, XP or upgrades changed: rebuild the speed/odds line.</param>
            public void Refresh(SkillState ss, bool statsChanged)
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
                timer.Set(active ? sa.Progress01 : 0);
                bool stunned = active && sa.StunLeft > 0;
                Root.EnableInClassList("stunned", stunned);
                if (stunned) Ui.SetText(status, "STUNNED " + sa.StunLeft.ToString("0.0") + "s");
                else Ui.SetText(status, active ? "WORKING" : "");

                int m = ss.MasteryLevel(Node.Id);
                if (new Stamp().Add(m).Changed(ref masteryStamp) | statsChanged)
                {
                    timer.SetStats(game.ActionSeconds(Node), Node.Xp);
                    if (Node.Theft != null)
                        Ui.SetText(odds, Math.Round(TheftDef.Chance(Node, ss.Level, m) * 100) + "% success");
                    Ui.SetText(masteryText, "Mastery " + m + (m >= XpTable.MaxLevel ? " (max)" : ""));
                }
                masteryBar.Set(XpTable.ProgressToNext(ss.GetMasteryXp(Node.Id)));

                if (haveLabels.Count > 0)
                {
                    var have = new Stamp();
                    for (int i = 0; i < haveLabels.Count; i++) have = have.Add(game.State.Bank.Count(Node.Inputs[i].ItemId));
                    if (have.Changed(ref haveStamp))
                        for (int i = 0; i < haveLabels.Count; i++)
                        {
                            long n = game.State.Bank.Count(Node.Inputs[i].ItemId);
                            Ui.SetText(haveLabels[i], "(" + Format.Compact(n) + ")");
                            haveLabels[i].EnableInClassList("short", n < Node.Inputs[i].Count);
                        }
                }
            }
        }
    }
}
