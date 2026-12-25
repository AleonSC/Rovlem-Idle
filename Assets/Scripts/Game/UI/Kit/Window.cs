using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// A centred pop-up window over the game (daily tasks, loadouts): dimmed backdrop, a banner card (Banner kit) with
    /// the panels' plank head (Banner.Head: framed icon, "◆ TITLE ◆" plank, the pixel close box at the right, dim subtitle under it), and a <see cref="Body"/> to fill. Clicking the backdrop closes it.
    /// <see cref="Refresh"/> runs every frame while it's open.
    /// </summary>
    public abstract class Window : Panel
    {
        protected readonly VisualElement Body;
        protected readonly Label Subtitle;
        /// <summary>The card itself (Body sits inside it), for windows that restyle or decorate it.</summary>
        public readonly VisualElement Card;
        public bool IsOpen { get; private set; }

        protected Window(string iconId, string title, string extraClass) : this(Art.Skill(iconId), title, extraClass) { }

        protected Window(Texture2D icon, string title, string extraClass) : base("window-layer")
        {
            var card = Card = Banner.Card("card", "window", extraClass);
            card.RegisterCallback<ClickEvent>(e => e.StopPropagation());
            Root.RegisterCallback<ClickEvent>(e => Close());

            Subtitle = Ui.Text("", "dim", "small");
            // The panels' head (Banner.Head): the icon, "◆ TITLE ◆" on a plank, the close box at the right, the
            // subtitle centred under it.
            VisualElement right, col;
            card.Add(Banner.Head(Art.Sprite(icon, 0, title), title, out right, out col, "window-plank-head"));
            right.Add(Ui.CloseBtn(Close, "Close", "window-close"));
            col.Add(Subtitle);

            // The body scrolls once the card reaches its max-height (e.g. a long list on a short portrait screen).
            var scroll = new Carousel("window-scroll") { FitContent = true };
            Body = scroll.Content;
            Body.AddToClassList("window-body");
            card.Add(scroll);
            Root.Add(card);
            Ui.Show(Root, false);
        }

        public void Toggle() { if (IsOpen) Close(); else Open(); }

        public void Open()
        {
            if (!IsOpen) Popup.AnimateIn(Root);
            IsOpen = true;
            Ui.Show(Root, true);
            Root.BringToFront();
            OnShow();
        }

        /// <summary>Shrinks and fades out (see <see cref="Popup.Dismiss"/>), then hides; reopening meanwhile wins.</summary>
        public void Close()
        {
            if (!IsOpen) return;
            IsOpen = false;
            Root.RemoveFromClassList("ui-open");
            Root.AddToClassList("ui-closing");
            UiSound.Play(UiSounds.Close);
            UiRoot.After(Popup.AnimSeconds, () => { if (!IsOpen) Ui.Show(Root, false); });
        }

        /// <summary>Hidden at once, with no motion or sound: for when nobody is looking (the app goes to the background).</summary>
        public void CloseNow()
        {
            if (!IsOpen) return;
            IsOpen = false;
            Root.RemoveFromClassList("ui-open");
            Root.AddToClassList("ui-closing");
            Ui.Show(Root, false);
        }
    }
}
