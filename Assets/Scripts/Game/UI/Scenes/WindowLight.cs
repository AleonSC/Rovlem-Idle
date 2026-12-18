using UnityEngine;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Day and night by windows alone (Inscription's library and scriptorium: mockups/inscription-magic): a scene drawn
    /// once per look (night, dawn, day, dusk; Tools/ArtGen art/library.py) whose windows' sky and light rays change. The
    /// caller shows <see cref="Under"/> and, over it, <see cref="Over"/> at <see cref="OverOpacity"/>: the two looks the
    /// hour falls between (<see cref="DayLight.Blend"/>). Day and night off: the day look alone. Display only, UI time.
    /// </summary>
    public sealed class WindowLight
    {
        /// <summary>File suffixes in the order of DayLight.Night, Dawn, Day, Dusk.</summary>
        static readonly string[] Looks = { "night", "dawn", "day", "dusk" };
        const float Steps = 32f; // the blend moves in 1/32 steps, so it isn't restyled every frame

        readonly Texture2D[] tex = new Texture2D[4];
        int shownA = -1, shownB = -1;
        float shownT = -1f;

        public Texture2D Under { get { return tex[shownA]; } }
        public Texture2D Over { get { return tex[shownB]; } }
        public float OverOpacity { get { return shownT; } }

        /// <summary>The looks <paramref name="folder"/>/&lt;prefix&gt;_&lt;look&gt;, or null when any is missing.</summary>
        public static WindowLight Load(string folder, string prefix)
        {
            var w = new WindowLight();
            for (int i = 0; i < Looks.Length; i++)
                if ((w.tex[i] = Art.Load(folder, prefix + "_" + Looks[i])) == null) return null;
            return w;
        }

        /// <summary>Forget what was shown: the next <see cref="Tick"/> reports a change (the caller's layers were reset).</summary>
        public void Reset() { shownA = shownB = -1; shownT = -1f; }

        /// <summary>Moves to the hour now; true when the looks or the blend changed (show them again).</summary>
        public bool Tick()
        {
            int a = DayLight.Day, b = DayLight.Day;
            float t = 0f;
            int mode = Settings.DayNight;
            if (mode != Settings.DayNightOff) DayLight.Blend((float)DayLight.HourNow(mode), out a, out b, out t);
            t = Mathf.Round(t * Steps) / Steps;
            if (t >= 1f) { a = b; t = 0f; }
            if (a == shownA && b == shownB && t == shownT) return false;
            shownA = a;
            shownB = b;
            shownT = t;
            return true;
        }
    }
}
