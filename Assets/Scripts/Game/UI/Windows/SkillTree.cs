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
            Popup.Open(from, Art.Skill(skill.Id), skill.Name + " skill tree", null, new SkillTreeView(game, skill).Root, "skilltree-popup");
        }
    }
}
