using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Popup from Combat → Style → Skill tree: one combat style's talents drawn as a tree, the same
    /// <see cref="SkillTreeView"/> as the style page's Skill tree tab (click a talent, + Rank spends a point).
    /// </summary>
    public static class SkillTree
    {
        public static void Open(VisualElement from, Game game, string skillId)
        {
            var skill = game.Content.Skill(skillId);
            if (skill == null) return;
            var view = new SkillTreeView(game, skill);
            var layer = Popup.Open(from, Art.Skill(skill.Id), skill.Name + " skill tree", null, view.Root, "skilltree-popup");
            // Redraws while open when a level brings a point, points are spent or refunded, or you switch style.
            Popup.Live(layer, view.Root, () => Key(game, skill.Id), b => view.Redraw());
        }

        /// <summary>What the tree shows, in short: the level, points free and spent, and whether its style is the one you fight with.</summary>
        static long Key(Game game, string skillId)
        {
            var c = game.Content;
            var st = game.State;
            bool active = !CombatStyle.IsStyle(skillId) || CombatStyle.Of(c, st) == skillId;
            return st.Level(skillId) * 10000000L + Talents.PointsFree(c, st, skillId) * 10000L + Talents.PointsSpent(c, st, skillId) * 10L + (active ? 1 : 0);
        }
    }
}
