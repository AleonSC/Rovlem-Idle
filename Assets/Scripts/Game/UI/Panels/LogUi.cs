using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>The Pets panel's head.</summary>
    static class LogUi
    {
        /// <summary>A banner panel head (Banner.Head) with a square bar and a subtitle under the title.</summary>
        /// <param name="tone">USS tone class for the bar ("tone-good").</param>
        public static VisualElement Header(string iconId, string title, string tone, out Label sub, out Bar bar)
        {
            VisualElement titleRow, col;
            var header = Banner.Head(Art.Sprite(Art.Skill(iconId), 0, title), title, out titleRow, out col);
            bar = new Bar("bar-xp", tone);
            col.Add(bar);
            sub = Ui.Text("", "dim", "small");
            col.Add(sub);
            return header;
        }
    }
}
