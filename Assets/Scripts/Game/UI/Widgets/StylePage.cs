using System.Collections.Generic;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The body of a combat style's skill page (Melee, Archery, Sorcery): one full-width card with Abilities / Skill tree
    /// tabs (<see cref="AbilitiesCard"/>, <see cref="SkillTreeView"/>). A style without abilities shows only its tree.
    /// The open tab is remembered per style for the session. Hitpoints (no abilities): only its Survival tree, with a
    /// Vitals button at the head's left that opens <see cref="VitalsCard"/> in a popup.
    /// </summary>
    public sealed class StylePage
    {
        public readonly VisualElement Root;
        readonly Game game;
        readonly SkillDef skill;
        readonly AbilitiesCard abilities;
        readonly SkillTreeView tree;
        readonly Button abTab, treeTab;
        readonly Label abNote, treeNote;
        VitalsCard vitals;
        static readonly Dictionary<string, bool> treeOpen = new Dictionary<string, bool>();

        public StylePage(Game game, SkillDef skill, System.Action cancelScroll)
        {
            this.game = game;
            this.skill = skill;
            Root = Banner.Card("card", "style-page");
            System.Func<VisualElement> lead = null;
            if (skill.Id == SkillIds.Hitpoints)
                lead = () =>
                {
                    Button b = null;
                    b = Ui.IconBtn("icon_graph", () => vitals = VitalsCard.Open(game, b), "Vitals: " + VitalsCard.Subtitle.ToLowerInvariant(), "tree-vitals-btn");
                    return b;
                };
            tree = new SkillTreeView(game, skill, lead);
            if (game.Content.AbilitiesFor(skill.Id).Count > 0)
            {
                abilities = new AbilitiesCard(game, skill, cancelScroll);
                var tabs = Ui.Div("row", "style-page-tabs");
                abTab = Tab("Abilities", out abNote, false);
                treeTab = Tab("Skill tree", out treeNote, true);
                tabs.Add(abTab);
                tabs.Add(treeTab);
                Ui.MarkEnds(tabs);
                Root.Add(tabs);
                Root.Add(abilities.Root);
            }
            else
            {
                // No tabs (Hitpoints): an invisible copy of the tab row keeps the tree exactly where the style trees sit.
                var spacer = Ui.Div("row", "style-page-tabs", "style-page-tabs-spacer");
                spacer.pickingMode = PickingMode.Ignore;
                Label unused;
                var ghost = Tab("Skill tree", out unused, true);
                ghost.pickingMode = PickingMode.Ignore;
                ghost.focusable = false;
                spacer.Add(ghost);
                Root.Add(spacer);
            }
            Root.Add(tree.Root);
            bool t;
            Show(abilities == null || (treeOpen.TryGetValue(skill.Id, out t) && t));
        }

        Button Tab(string title, out Label note, bool isTree)
        {
            var b = Ui.Btn("", () => Show(isTree), "tab", "style-page-tab");
            b.Add(Ui.Text(title.ToUpperInvariant(), "style-page-tab-title"));
            note = Ui.Text("", "style-page-tab-note");
            b.Add(note);
            return b;
        }

        void Show(bool isTree)
        {
            if (abilities != null)
            {
                treeOpen[skill.Id] = isTree;
                abTab.EnableInClassList("selected", !isTree);
                treeTab.EnableInClassList("selected", isTree);
                Ui.Show(abilities.Root, !isTree);
            }
            Ui.Show(tree.Root, isTree);
        }

        /// <summary>Per frame from the skill panel: the abilities tab and the tabs' counts.</summary>
        public void Refresh()
        {
            if (vitals != null)
            {
                if (vitals.Root.panel == null) vitals = null; // the popup closed
                else vitals.Refresh();
            }
            if (abilities == null) return;
            abilities.Refresh();
            var c = game.Content;
            var st = game.State;
            Ui.SetText(abNote, Abilities.Rotation(c, st, skill.Id).Count + " / " + Abilities.Slots(st, skill.Id) + " in rotation");
            int free = Talents.PointsFree(c, st, skill.Id);
            Ui.SetText(treeNote, free > 0 ? free + (free == 1 ? " point to spend" : " points to spend") : "all points spent");
            treeTab.EnableInClassList("has-points", free > 0);
        }

        /// <summary>After a level-up, a weapon change or points spent elsewhere.</summary>
        public void RedrawTree() { tree.Redraw(); }

        public void Unbind() { if (abilities != null) abilities.Unbind(); }
    }
}
