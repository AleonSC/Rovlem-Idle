using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The "LEMROV." wordmark, one element per 16 px glyph (Art/Ui/title_glyph_&lt;i&gt;, as in title_wordmark): a dark copy under
    /// each, and a pale one over it (hidden) for a glint. The title screen (<see cref="MenuFx"/>) and the launch screen
    /// (<see cref="Transitions"/>) move the letters. Sizes are in Styles/banner.uss ("Wordmark"); the sprites carry their own
    /// colours, so they don't follow the theme.
    /// </summary>
    public sealed class Wordmark
    {
        public const int Glyphs = 7; // L E M R O V and the seal

        public readonly VisualElement Root;
        public readonly VisualElement[] Letters = new VisualElement[Glyphs], Glints = new VisualElement[Glyphs];

        public Wordmark(params string[] classes)
        {
            Root = Ui.Div(classes);
            Root.AddToClassList("wordmark");
            Root.pickingMode = PickingMode.Ignore;
            for (int i = 0; i < Glyphs; i++)
            {
                var letter = Letters[i] = Motion.Dynamic(Ui.Div("wordmark-letter", "wm-" + i));
                letter.Add(Ui.Div("wordmark-shade", "wm-art-" + i));
                letter.Add(Ui.Div("wordmark-face", "wm-art-" + i));
                letter.Add(Glints[i] = Ui.Div("wordmark-glint", "wm-art-" + i));
                letter.pickingMode = PickingMode.Ignore;
                foreach (var c in letter.Children()) c.pickingMode = PickingMode.Ignore;
                Root.Add(letter);
            }
        }
    }
}
