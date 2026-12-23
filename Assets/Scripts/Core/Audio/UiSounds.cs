using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>
    /// The menus' sounds: parchment (pages, scrolls, a pat on the desk) with a small bell on hover, the owner's pick from
    /// mockups/ui-nav-sounds. Each has a clip of the same name (Tools/SoundGen/soundgen.py), the volume it plays at (the
    /// clips are matched for loudness through these) and a rank: one press makes one sound, the highest ranked of those
    /// it set off (<see cref="PressSound"/>). The Unity layer plays them (UiSound).
    /// </summary>
    public static class UiSounds
    {
        /// <summary>An ordinary button.</summary>
        public const string Click = "click";
        /// <summary>The pointer moves onto something clickable.</summary>
        public const string Hover = "hover";
        /// <summary>A page opens (sidebar, bottom tabs, top icons), and one that isn't open to you yet.</summary>
        public const string Nav = "nav", Locked = "locked";
        /// <summary>A tab, a filter, or an entry in a book's list.</summary>
        public const string Tab = "tab";
        /// <summary>A section, card or list folds open or shut.</summary>
        public const string Unfold = "unfold", Fold = "fold";
        /// <summary>A window or popup.</summary>
        public const string Open = "open", Close = "close";
        /// <summary>A book's page turns.</summary>
        public const string Page = "page";
        /// <summary>A switch in Settings.</summary>
        public const string On = "switch_on", Off = "switch_off";

        struct Level
        {
            public readonly float Volume;
            public readonly int Rank;
            public Level(float volume, int rank) { Volume = volume; Rank = rank; }
        }

        /// <summary>Nothing beats a page, so its sound needn't wait for the rest of the press.</summary>
        public const int TopRank = 5;

        // A page beats the window or menu it closes on the way; opening beats closing the one before; any of them beats
        // the tab or button that was pressed.
        static readonly Dictionary<string, Level> Levels = new Dictionary<string, Level>
        {
            { Nav, new Level(0.39f, TopRank) },
            { Locked, new Level(0.74f, TopRank) },
            { Open, new Level(0.53f, 4) },
            { Page, new Level(0.37f, 3) },
            { Unfold, new Level(0.34f, 3) },
            { Fold, new Level(0.35f, 3) },
            { On, new Level(0.48f, 3) },
            { Off, new Level(0.67f, 3) },
            { Close, new Level(0.71f, 2) },
            { Tab, new Level(0.41f, 1) },
            { Click, new Level(0.5f, 0) },
            { Hover, new Level(0.16f, 0) },
        };

        public static IEnumerable<string> All { get { return Levels.Keys; } }
        public static float Volume(string name) { return Levels[name].Volume; }
        public static int Rank(string name) { return Levels[name].Rank; }
    }

    /// <summary>Collects the sounds one press sets off and keeps the highest ranked, so a tab that closes a menu and opens
    /// a page makes one sound, not four.</summary>
    public sealed class PressSound
    {
        string best;
        bool settled; // the top rank was offered and has played

        /// <summary>A press is being handled: sounds are offered to it until <see cref="End"/>.</summary>
        public bool Active { get; private set; }

        /// <summary>A press starts; <paramref name="own"/> is what the pressed control sounds like by itself (null: silent).</summary>
        public void Begin(string own)
        {
            Active = true;
            settled = false;
            best = own;
        }

        /// <summary>One more sound the press set off; the first of equals stays. True: play it now, it is the press's sound
        /// (<see cref="UiSounds.TopRank"/>: building a page can hold the frame up, and the sound shouldn't wait for it).</summary>
        public bool Offer(string name)
        {
            if (settled) return false;
            if (UiSounds.Rank(name) == UiSounds.TopRank)
            {
                settled = true;
                best = null;
                return true;
            }
            if (best == null || UiSounds.Rank(name) > UiSounds.Rank(best)) best = name;
            return false;
        }

        /// <summary>The press is over: the sound to play, or null (silent, or it has played).</summary>
        public string End()
        {
            string s = best;
            best = null;
            Active = false;
            return s;
        }
    }
}
