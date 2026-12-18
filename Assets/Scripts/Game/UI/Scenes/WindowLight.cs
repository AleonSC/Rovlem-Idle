using System.Collections.Generic;
using UnityEngine;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Day and night by windows alone (Inscription's library and scriptorium: mockups/inscription-magic): a scene drawn
    /// every half hour of the day (&lt;prefix&gt;_00 .. _47; Tools/ArtGen art/library.py) whose windows' sky, sun or moon
    /// crossing them and the light rays they cast change. The caller shows <see cref="Under"/> and, over it,
    /// <see cref="Over"/> at <see cref="OverOpacity"/>: the two frames the hour falls between, so the sun moves smoothly.
    /// Clock from <see cref="Settings.DayNight"/> (<see cref="DayLight.HourNow"/>); off: the noon frame. Display only, UI time.
    /// </summary>
    public sealed class WindowLight
    {
        const float Steps = 32f; // the fade between frames moves in 1/32 steps, so it isn't restyled every frame

        readonly List<Texture2D> frames = new List<Texture2D>();
        int shownA = -1, shownB = -1;
        float shownT = -1f;

        public Texture2D Under { get { return frames[shownA]; } }
        public Texture2D Over { get { return frames[shownB]; } }
        public float OverOpacity { get { return shownT; } }

        /// <summary>The frames <paramref name="folder"/>/&lt;prefix&gt;_00, _01, ... (as many as there are), or null when there are none.</summary>
        public static WindowLight Load(string folder, string prefix)
        {
            var w = new WindowLight();
            for (int i = 0; i < 100; i++)
            {
                var t = Art.Load(folder, prefix + "_" + i.ToString("00"));
                if (t == null) break;
                w.frames.Add(t);
            }
            return w.frames.Count > 1 ? w : null;
        }

        /// <summary>Forget what was shown: the next <see cref="Tick"/> reports a change (the caller's layers were reset).</summary>
        public void Reset() { shownA = shownB = -1; shownT = -1f; }

        /// <summary>Moves to the hour now; true when the frames or the fade changed (show them again).</summary>
        public bool Tick()
        {
            int n = frames.Count, a = n / 2, b = a;
            float t = 0f;
            int mode = Settings.DayNight;
            if (mode != Settings.DayNightOff)
            {
                float pos = (float)(DayLight.HourNow(mode) / 24.0 * n);
                a = Mathf.FloorToInt(pos) % n;
                b = (a + 1) % n;
                t = Mathf.Round((pos - Mathf.Floor(pos)) * Steps) / Steps;
                if (t >= 1f) { a = b; b = (a + 1) % n; t = 0f; }
            }
            if (a == shownA && b == shownB && t == shownT) return false;
            shownA = a;
            shownB = b;
            shownT = t;
            return true;
        }
    }
}
