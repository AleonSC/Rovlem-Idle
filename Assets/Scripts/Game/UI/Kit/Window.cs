using UnityEngine;
using UnityEngine.UIElements;

namespace Rovlem.Unity.UI
{
    /// <summary>
    /// A centred pop-up window over the game (daily tasks, stats graphs): dimmed backdrop, a card with an icon,
    /// title, subtitle and close button, and a <see cref="Body"/> to fill. Clicking the backdrop closes it.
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
            var card = Card = Ui.Div("card", "window", extraClass);
            card.RegisterCallback<ClickEvent>(e => e.StopPropagation());
            Root.RegisterCallback<ClickEvent>(e => Close());

            var head = Ui.Div("row", "window-head");
            head.Add(Art.Badge(icon, title, "tone-gold"));
            var col = Ui.Div("header-col");
            col.Add(Ui.Text(title, "h1"));
            Subtitle = Ui.Text("", "dim", "small");
            col.Add(Subtitle);
            head.Add(col);
            head.Add(Ui.CloseBtn(Close, "Close", "window-close"));
            card.Add(head);

            // The body scrolls once the card reaches its max-height (e.g. the graphs legend on a short portrait screen).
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
            AudioManager.Sfx("close", 0.4f);
            UiRoot.After(Popup.AnimSeconds, () => { if (!IsOpen) Ui.Show(Root, false); });
        }
    }
}
