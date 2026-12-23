using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Plays the menus' sounds (<see cref="UiSounds"/>), one per press: <see cref="UiRoot"/> reports every click
    /// (<see cref="Press"/>), whatever handles it says what happened (<see cref="Play"/>, <see cref="OnPress"/>), and at the
    /// end of the frame the most telling of those plays (<see cref="Flush"/>); a page's plays at once.
    /// </summary>
    public static class UiSound
    {
        static readonly PressSound press = new PressSound();

        /// <summary>A click anywhere, before its handlers run: a tab or filter ticks, any other control clicks, and the rest
        /// are silent unless their handler plays something.</summary>
        public static void Press(VisualElement target)
        {
            press.Begin(Clickables.IsTab(Clickables.Hoverable(target)) ? UiSounds.Tab
                : Clickables.Control(target) != null ? UiSounds.Click : null);
        }

        /// <summary>Something happened that sounds the same however it came about (a window opens by itself or by a click).</summary>
        public static void Play(string name)
        {
            if (press.Active) OnPress(name);
            else Now(name);
        }

        /// <summary>Only when a press did it: the game also opens pages by itself (loading a profile, the tour).</summary>
        public static void OnPress(string name) { if (press.Active && press.Offer(name)) Now(name); }

        /// <summary>A press folded a section or card open or shut.</summary>
        public static void Fold(bool open) { OnPress(open ? UiSounds.Unfold : UiSounds.Fold); }

        /// <summary>The pointer moved onto something clickable.</summary>
        public static void Hover() { Now(UiSounds.Hover); }

        /// <summary>Each frame, after the clicks: plays the press's sound.</summary>
        public static void Flush()
        {
            if (!press.Active) return;
            string name = press.End();
            if (name != null) Now(name);
        }

        /// <summary>Hover is a bell: random pitch would put it out of tune.</summary>
        static void Now(string name)
        {
            if (AudioManager.Instance != null)
                AudioManager.Instance.Play(name, UiSounds.Volume(name), name == UiSounds.Hover ? 0f : name == UiSounds.Click ? 0.05f : 0.03f);
        }
    }
}
