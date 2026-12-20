using System;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// A skill's slot icon, top right of its scene (the censer, the compost bin): a square button with a gold edge that
    /// opens the slot's window. <see cref="SetOn"/> (full colour, gold edge: something is in it), an optional bar along
    /// its bottom and a count badge, and <see cref="SetReady"/>: empty but you hold something for it, so it pulses gold
    /// with a "!" tag. <see cref="SetHint"/>: a bright gold edge and a gold arrow pointing at it from the left, bobbing
    /// (to teach the button). Call <see cref="Tick"/> every refresh so the pulse breathes. Look in skills.uss (.slot-btn).
    /// </summary>
    public sealed class SlotButton
    {
        public readonly Button Root;
        readonly Bar bar;
        readonly Label count, readyTag;
        readonly VisualElement arrow;
        bool ready, hint, pulseOn;
        /// <summary>Half a breath of the ready pulse, seconds (USS eases between the two looks).</summary>
        const float PulseSeconds = 0.9f;

        public SlotButton(UnityEngine.Texture2D icon, string name, Action onClick, params string[] classes)
        {
            Root = Ui.Btn("", onClick, "slot-btn");
            foreach (var c in classes) Root.AddToClassList(c);
            Root.Add(Art.Sprite(icon, 0, name, "slot-btn-icon"));
            bar = new Bar("slot-btn-bar");
            bar.pickingMode = PickingMode.Ignore;
            Root.Add(bar);
            count = Ui.Text("", "slot-btn-count");
            count.pickingMode = PickingMode.Ignore;
            Root.Add(count);
            readyTag = Ui.Text("!", "slot-btn-ready");
            readyTag.pickingMode = PickingMode.Ignore;
            Root.Add(readyTag);
            Ui.Show(bar, false);
            Ui.Show(count, false);
            Ui.Show(readyTag, false);
            arrow = Art.Sprite(Art.Load("Ui", "hint_arrow"), 0, "", "slot-btn-arrow");
            arrow.pickingMode = PickingMode.Ignore;
            Root.Add(arrow);
            Ui.Show(arrow, false);
        }

        /// <summary>Teach the button: a bright gold edge and a bobbing arrow pointing at it, until turned off.</summary>
        public void SetHint(bool on)
        {
            hint = on;
            Root.EnableInClassList("hint", on);
            Ui.Show(arrow, on);
        }

        /// <summary>Full colour and a gold edge while something is in the slot (grey when not).</summary>
        public void SetOn(bool on) { Root.EnableInClassList("on", on); }

        /// <summary>The bar along the bottom (0..1); a negative value hides it.</summary>
        public void SetBar(double fill)
        {
            Ui.Show(bar, fill >= 0);
            if (fill >= 0) bar.Set(fill);
        }

        /// <summary>The count badge bottom right; null hides it.</summary>
        public void SetCount(string text)
        {
            Ui.Show(count, text != null);
            if (text != null) Ui.SetText(count, text);
        }

        /// <summary>Empty, but you hold something for it: the pulse and the "!" tag.</summary>
        public void SetReady(bool on)
        {
            ready = on;
            Root.EnableInClassList("ready", on);
            Ui.Show(readyTag, on);
        }

        /// <summary>Breathes the ready pulse; off while the game simulates offline time.</summary>
        public void Tick(Game game)
        {
            bool on = (ready || hint) && !game.IsSimulating && ((int)(UnityEngine.Time.unscaledTime / PulseSeconds)) % 2 == 0;
            if (on == pulseOn) return;
            pulseOn = on;
            Root.EnableInClassList("pulse", on);
        }
    }
}
