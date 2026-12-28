using System;
using System.Collections.Generic;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    // The node groups (NodeDef.Group: smithing's metals): a row of tiles side by side, and the picked group's cards under
    // it. One is open at a time; its tile again closes it (the owner's pick, mockups/group-tabs A).
    public sealed partial class SkillPanel
    {
        /// <summary>The row of tiles in its box (as wide as the cards), over the groups' cards; null while the skill has no groups.</summary>
        VisualElement groupTabs;
        /// <summary>The group whose cards show, or null.</summary>
        NodeGroup openGroup;

        /// <summary>The group a node goes in, made (with its tile) the first time it's asked for.</summary>
        NodeGroup GroupFor(NodeDef n, VisualElement list)
        {
            foreach (var x in groups) if (x.Name == n.Group) return x;
            if (groupTabs == null)
            {
                groupTabs = Banner.Card("muted", "row", "group-tabs");
                list.Add(groupTabs);
            }
            var g = new NodeGroup(this, n);
            groups.Add(g);
            groupTabs.Add(g.Tab);
            list.Add(g.Root);
            return g;
        }

        /// <summary>Opens a group and shuts the one that was open; null shuts it.</summary>
        /// <param name="save">Whether the page comes back to it next time.</param>
        void OpenGroup(NodeGroup g, bool save)
        {
            if (save) Settings.SetOpenGroup(skill.Id, g != null ? g.Name : "");
            if (g == openGroup) return;
            var old = openGroup;
            openGroup = g;
            if (old != null) old.Tab.EnableInClassList("selected", false);
            if (g != null) g.Tab.EnableInClassList("selected", true);
            if (old == null) FoldMotion.Set(g.Root, g.Grid, true);
            else if (g == null) FoldMotion.Set(old.Root, old.Grid, false);
            else FoldMotion.Swap(old.Root, old.Grid, g.Root, g.Grid);
        }

        /// <summary>The group you're working in, or null.</summary>
        NodeGroup WorkedGroup()
        {
            var sa = game.CurrentAction as SkillAction;
            if (sa != null) foreach (var g in groups) if (g.Has(sa.Node)) return g;
            return null;
        }

        /// <summary>The page opens at the group you're working in, else the one left open (or none, if you shut it), else the
        /// first with something unlocked.</summary>
        void OpenFirstGroup()
        {
            if (groups.Count == 0) return;
            var worked = WorkedGroup();
            if (worked != null) { OpenGroup(worked, false); return; }
            if (openGroup != null) return;
            string kept = Settings.OpenGroup(skill.Id);
            if (kept == "") return;
            foreach (var g in groups) if (g.Name == kept) { OpenGroup(g, false); return; }
            foreach (var g in groups) if (g.AnyOpen()) { OpenGroup(g, false); return; }
            OpenGroup(groups[0], false);
        }

        /// <summary>The tiles' box goes while the tutorial hides every tile in it.</summary>
        void RefreshGroupTabs()
        {
            if (groupTabs == null) return;
            bool any = false;
            foreach (var g in groups) if (!g.Tab.ClassListContains("tutorial-hidden")) any = true;
            groupTabs.EnableInClassList("tutorial-hidden", !any);
        }

        /// <summary>One group (NodeDef.Group): its tile in the row, and its cards.</summary>
        sealed class NodeGroup
        {
            int unlockedCount = -1; // nodes open in the group (-1 before the first count)
            public readonly string Name;
            /// <summary>The cards' box, shown while it has "open".</summary>
            public readonly VisualElement Root;
            public readonly VisualElement Grid;
            /// <summary>The tile: picture, name, "4 / 8" (or "LV 80" with nothing unlocked) and a thin bar of the same.</summary>
            public readonly VisualElement Tab;
            readonly Label countText;
            readonly VisualElement countFill;
            readonly List<NodeCard> cards = new List<NodeCard>();
            readonly Game game;

            public NodeGroup(SkillPanel panel, NodeDef first)
            {
                Name = first.Group;
                game = panel.game;
                Root = Ui.Div("node-group");
                Grid = FillGrid(Ui.Div("card-grid", "node-group-grid"));
                Grid.AddToClassList("fold-motion");
                Root.Add(Grid);

                Tab = Ui.Div("group-tab");
                Tab.Add(Picture(first));
                Tab.Add(Ui.Text(Name, "group-tab-name"));
                countText = Ui.Text("", "group-tab-count");
                Tab.Add(countText);
                var bar = Ui.Div("group-tab-bar");
                countFill = Ui.Div("group-tab-fill");
                bar.Add(countFill);
                Tab.Add(bar);
                Tab.Add(Banner.Gem("group-tab-gem")); // on the top edge while open (USS)
                // The skill's icon in the corner while you're working in here (USS), whichever group is open.
                var work = Ui.Div("group-tab-work");
                work.Add(Art.Sprite(Art.Skill(first.SkillId), 0, "Working", "group-tab-work-icon"));
                Tab.Add(work);
                Ui.OnClick(Tab, e => panel.OpenGroup(panel.openGroup == this ? null : this, true));
            }

            /// <summary>What the group's first node makes: for a metal, its bar. Sailing's own boats show the boat, charted land a
            /// map, and nodes that make nothing or only coins their own picture, so no two tiles of a row look the same.</summary>
            static VisualElement Picture(NodeDef first)
            {
                string made = first.Outputs.Count > 0 ? first.Outputs[0].ItemId : null;
                var tex = first.Group == ContentDb.SkiffVoyages ? Art.Item("skiff")
                    : first.Group == ContentDb.ShipVoyages ? Art.Item("ship")
                    : first.Group == ContentDb.ChartedLand ? Art.Skill("cartography")
                    : made == null || made == "coins" ? Art.Node(first)
                    : Art.Item(made);
                return Art.Sprite(tex, 0, first.Group, "group-tab-icon");
            }

            public List<NodeCard> Cards { get { return cards; } }

            public void Add(NodeCard card) { cards.Add(card); Grid.Add(card.Root); }

            public bool Has(NodeDef n) { foreach (var c in cards) if (c.Node == n) return true; return false; }

            /// <summary>Has a node you know of and can do.</summary>
            public bool AnyOpen()
            {
                foreach (var c in cards) if (Cartography.Known(game.State, c.Node) && !game.NodeLocked(c.Node)) return true;
                return false;
            }

            public void Refresh(bool statsChanged, SkillAction sa)
            {
                Tab.EnableInClassList("working", sa != null && Has(sa.Node));
                bool anyShown = false; // the tutorial hides a few nodes (Tutorial.HidesNode), and hidden ones wait to be found: a group of only those hides too
                foreach (var c in cards) if (!Tutorial.HidesNode(game.Content, game.State, c.Node.Id) && Cartography.Known(game.State, c.Node)) anyShown = true;
                // The tutorial's node is in here and the group is shut: the guide points at the tile to open it.
                bool guided = false;
                if (!Root.ClassListContains("open")) foreach (var c in cards) if (Tutorial.Guides(game.Content, game.State, c.Node.Id, null)) guided = true;
                TutorialGuide.Mark(Tab, guided, guided ? "OPEN " + Name.ToUpperInvariant() : null);
                if (statsChanged || unlockedCount < 0) Count();
                bool hidden = (unlockedCount == 0 && Tutorial.Active(game.State)) || !anyShown; // nothing open yet
                Root.EnableInClassList("tutorial-hidden", hidden);
                Tab.EnableInClassList("tutorial-hidden", hidden);
            }

            void Count()
            {
                int unlocked = 0, known = 0, lowest = int.MaxValue;
                foreach (var c in cards)
                {
                    if (!Cartography.Known(game.State, c.Node)) continue; // not found yet: the count doesn't give it away
                    known++;
                    if (!game.NodeLocked(c.Node)) unlocked++;
                    lowest = Math.Min(lowest, c.Node.LevelRequired);
                }
                unlockedCount = unlocked;
                Tab.EnableInClassList("locked", unlocked == 0);
                Ui.SetText(countText, unlocked == 0 ? "LV " + lowest : unlocked + " / " + known);
                HoverCard.Hint(Tab, unlocked == 0 ? "Opens at level " + lowest : unlocked + " of " + known + " unlocked");
                countFill.style.width = Length.Percent(known == 0 ? 0 : 100f * unlocked / known);
            }
        }
    }
}
