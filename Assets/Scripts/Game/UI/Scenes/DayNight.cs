using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Day and night on a skill's work scene (so far woodcutting: mockups/day-night). The backdrop's few colours are
    /// swapped for the time of day (night, dawn, day, dusk, blended between key hours) and split into a sky layer and a
    /// land layer, so a sun and a crescent moon rise and set behind the treeline. Stars twinkle and fireflies drift at
    /// night; the worker, tree and pet get a light tint (<see cref="Tint"/>). The clock is <see cref="Settings.DayNight"/>:
    /// the player's real time, or a game day of 24 minutes (one hour a minute). Display only, on UI time.
    /// Needs the backdrop readable (PixelArtImporter: Anim/bg_*); unreadable, the scene is shown as drawn.
    /// </summary>
    public sealed class DayNight
    {
        const int Scale = 3, Rows = 48, Horizon = 30, TileW = 128, MaxW = 128 * 6;
        const int Night = 0, Dawn = 1, Day = 2, Dusk = 3;
        const float SunUp = 5.5f, SunDown = 19.5f;
        /// <summary>Colours are recomputed when the hour moves by this much (a game minute, about a real second in the game cycle).</summary>
        const double HourStep = 1.0 / 60.0;

        /// <summary>The colours the backdrop is drawn in (Tools/ArtGen anim.py background_woodcutting); the first
        /// <see cref="SkyColours"/> are the sky bands.</summary>
        static readonly string[] Drawn = { "#232b38", "#28323f", "#2e3946", "#35404b", "#1f2e29", "#2a3a34", "#57803d", "#3b5a2c", "#e8d47a", "#33261b" };
        const int SkyColours = 4;

        sealed class Look { public Color32[] C; public Color Tint; public float Stars, Flies; }

        static Look L(float r, float g, float b, float stars, float flies, params string[] c)
        {
            var l = new Look { C = new Color32[c.Length], Tint = new Color(r, g, b, 1f), Stars = stars, Flies = flies };
            for (int i = 0; i < c.Length; i++) l.C[i] = Hex(c[i]);
            return l;
        }

        static readonly Look[] Looks =
        {
            L(0.50f, 0.55f, 0.72f, 1f, 1f, "#0c1020", "#10152a", "#151b33", "#1b223c", "#121c1c", "#18241f", "#2e4a33", "#213726", "#6a6a5a", "#1c1612"),
            L(0.95f, 0.82f, 0.80f, 0.15f, 0f, "#3b3f78", "#7a5c92", "#d0848a", "#f2b27a", "#2c3348", "#3d4450", "#6f8a55", "#4e6640", "#e8c890", "#4a3428"),
            L(1f, 1f, 1f, 0f, 0f, "#4f86c6", "#6a9fd6", "#8fbbe2", "#bcd8ec", "#3f6e58", "#50805e", "#6ea84a", "#4c7c36", "#f2dc78", "#6a4a2e"),
            L(1f, 0.76f, 0.64f, 0.1f, 0.3f, "#2a2858", "#6b3a6e", "#c25a5a", "#f09050", "#2a2232", "#382a34", "#5e6a40", "#44482e", "#d8a868", "#3e2a20"),
        };
        /// <summary>Hour of day and the look it has; blended between neighbours.</summary>
        static readonly float[] KeyHours = { 0f, 4.5f, 6f, 8f, 17f, 18.75f, 20.5f, 24f };
        static readonly int[] KeyLooks = { Night, Night, Dawn, Day, Day, Dusk, Night, Night };
        static readonly DateTime Epoch = new DateTime(2025, 1, 1, 0, 0, 0, DateTimeKind.Utc);

        /// <summary>The hour shown now (0..24) for a <see cref="Settings.DayNight"/> mode.</summary>
        public static double HourNow(int mode)
        {
            if (mode == Settings.DayNightGameCycle) return (DateTime.UtcNow - Epoch).TotalMinutes % 24.0;
            return DateTime.Now.TimeOfDay.TotalHours;
        }

        /// <summary>The scene's day/night layers, or null when the skill has none or its backdrop can't be read.</summary>
        public static DayNight For(string skillId, Texture2D bg)
        {
            if (skillId != "woodcutting" || bg == null || !bg.isReadable || bg.width != TileW || bg.height != Rows) return null;
            return new DayNight(bg);
        }

        // Backdrop: each pixel's colour index in Drawn (-1: another colour, kept as is).
        readonly Color32[] src;
        readonly int[] index;
        readonly Color32[] skyPx, landPx;
        public readonly Texture2D Sky, Land;
        readonly Color32[] shownC = new Color32[Drawn.Length];

        readonly VisualElement back, landStrip, front, sun, sunHalo, moon, moonHalo;
        readonly List<VisualElement> landTiles = new List<VisualElement>();
        sealed class Dot { public VisualElement El; public float X, Y, Phase, Speed; public bool Big; public float Shown = -1; }
        readonly List<Dot> stars = new List<Dot>(), flies = new List<Dot>();

        double hourShown = -1;
        float time, starsK, fliesK;
        public Color Tint = Color.white;

        DayNight(Texture2D bg)
        {
            src = bg.GetPixels32();
            index = new int[src.Length];
            var keys = new Dictionary<int, int>();
            for (int i = 0; i < Drawn.Length; i++) { var c = Hex(Drawn[i]); keys[Pack(c)] = i; }
            for (int i = 0; i < src.Length; i++)
            {
                int k;
                index[i] = src[i].a == 255 && keys.TryGetValue(Pack(src[i]), out k) ? k : -1;
            }
            skyPx = new Color32[src.Length];
            landPx = new Color32[src.Length];
            Sky = NewTex(TileW, Rows);
            Land = NewTex(TileW, Rows);

            // Behind the land: stars, then the halos and discs of the sun and moon.
            back = Ui.Div("scene-daynight");
            back.pickingMode = PickingMode.Ignore;
            var rand = new System.Random(7);
            for (int i = 0; i < 90; i++)
            {
                var d = new Dot { X = (float)rand.NextDouble() * MaxW, Y = (float)rand.NextDouble() * 17f, Phase = (float)rand.NextDouble() * 6f, Big = rand.NextDouble() < 0.15 };
                d.El = Pixel(d.Big ? (Func<Texture2D>)Plus : null, d.Big ? 3 : 1, d.Big ? "scene-star-big" : "scene-star");
                Place(d.El, Mathf.Floor(d.X) - (d.Big ? 1 : 0), Mathf.Floor(d.Y) - (d.Big ? 1 : 0));
                back.Add(d.El);
                stars.Add(d);
            }
            sunHalo = Pixel(Halo, 28, "scene-halo"); sun = Pixel(Disc, 9, "scene-sun");
            moonHalo = Pixel(Halo, 20, "scene-halo"); moon = Pixel(Crescent, 7, "scene-moon");
            back.Add(sunHalo); back.Add(sun); back.Add(moonHalo); back.Add(moon);

            landStrip = SceneKit.BgStrip(landTiles);
            landStrip.pickingMode = PickingMode.Ignore;
            SceneKit.SetTiles(landTiles, Land);

            // In front of everyone: fireflies.
            front = Ui.Div("scene-daynight");
            front.pickingMode = PickingMode.Ignore;
            for (int i = 0; i < 9; i++)
            {
                var d = new Dot { X = (float)rand.NextDouble(), Y = 27f + (float)rand.NextDouble() * 11f, Phase = (float)rand.NextDouble() * 6f, Speed = 0.5f + (float)rand.NextDouble() };
                d.El = Pixel(Firefly, 3, "scene-firefly");
                front.Add(d.El);
                flies.Add(d);
            }
        }

        /// <summary>Puts the sky effects and the land strip just above <paramref name="bgStrip"/> (which then shows <see cref="Sky"/>).</summary>
        public void AddBack(VisualElement root, VisualElement bgStrip)
        {
            int at = root.IndexOf(bgStrip) + 1;
            root.Insert(at, back);
            root.Insert(at + 1, landStrip);
        }

        /// <summary>Puts the fireflies over <paramref name="root"/>'s current children.</summary>
        public void AddFront(VisualElement root) { root.Add(front); }

        public void Show(bool on)
        {
            Ui.Show(back, on);
            Ui.Show(landStrip, on);
            Ui.Show(front, on);
            if (!on) Tint = Color.white;
            hourShown = -1;
        }

        /// <summary>Moves the cycle on. <paramref name="width"/> is the scene's width in screen px. True when <see cref="Tint"/> changed.</summary>
        public bool Tick(float dt, float width, int mode)
        {
            time += dt;
            double hour = HourNow(mode);
            bool tinted = false;
            if (hourShown < 0 || Math.Abs(hour - hourShown) >= HourStep)
            {
                hourShown = hour;
                tinted = Recolour((float)hour);
            }
            float w = float.IsNaN(width) || width <= 0 ? TileW * 3 : width / Scale;
            Arc(sun, sunHalo, (float)hour, SunUp, SunDown, w, true);
            Arc(moon, moonHalo, (float)hour, SunDown, SunUp + 24f, w, false);
            Twinkle();
            Drift(w);
            return tinted;
        }

        bool Recolour(float hour)
        {
            int k = 0;
            while (k < KeyHours.Length - 2 && KeyHours[k + 1] <= hour) k++;
            float t = Mathf.Clamp01((hour - KeyHours[k]) / (KeyHours[k + 1] - KeyHours[k]));
            Look a = Looks[KeyLooks[k]], b = Looks[KeyLooks[k + 1]];
            starsK = Mathf.Lerp(a.Stars, b.Stars, t);
            fliesK = Mathf.Lerp(a.Flies, b.Flies, t);
            var tint = Color.Lerp(a.Tint, b.Tint, t);
            bool tintChanged = tint != Tint;
            Tint = tint;

            bool changed = false;
            for (int i = 0; i < shownC.Length; i++)
            {
                var c = Color32.Lerp(a.C[i], b.C[i], t);
                if (c.r != shownC[i].r || c.g != shownC[i].g || c.b != shownC[i].b || shownC[i].a == 0) changed = true;
                shownC[i] = c;
            }
            if (!changed) return tintChanged;
            var clear = new Color32(0, 0, 0, 0);
            for (int i = 0; i < src.Length; i++)
            {
                int c = index[i];
                var px = c >= 0 ? shownC[c] : src[i];
                bool isSky = c >= 0 && c < SkyColours;
                skyPx[i] = isSky ? px : clear;
                landPx[i] = isSky ? clear : px;
            }
            Sky.SetPixels32(skyPx); Sky.Apply(false);
            Land.SetPixels32(landPx); Land.Apply(false);
            return tintChanged;
        }

        /// <summary>The sun or moon on its arc from left to right, behind the treeline; hidden below the horizon.</summary>
        void Arc(VisualElement disc, VisualElement halo, float hour, float up, float down, float w, bool isSun)
        {
            float h = hour < up ? hour + 24f : hour;
            float t = (h - up) / (down - up);
            bool visible = t >= 0f && t <= 1f;
            Ui.Show(disc, visible);
            Ui.Show(halo, visible);
            if (!visible) return;
            float high = Mathf.Sin(Mathf.PI * t);
            float x = Mathf.Round(Mathf.Lerp(80f, w - 16f, t)), y = Mathf.Round(Horizon + 2 - high * 26f);
            int r = isSun ? 4 : 3, hr = isSun ? 14 : 10;
            Place(disc, x - r, y - r);
            Place(halo, x - hr, y - hr);
            if (isSun)
            {
                float low = 1f - Mathf.Min(1f, high * 2.2f);
                Colour(disc, new Color(1f, Mathf.Lerp(238f, 150f, low) / 255f, Mathf.Lerp(170f, 80f, low) / 255f, 1f));
                Colour(halo, new Color(1f, Mathf.Lerp(240f, 170f, low) / 255f, 120f / 255f, 0.45f));
            }
            else
            {
                Colour(disc, new Color(0.9f, 0.91f, 0.95f, 1f));
                Colour(halo, new Color(0.78f, 0.84f, 1f, 0.25f));
            }
        }

        void Twinkle()
        {
            foreach (var s in stars)
            {
                float a = starsK * (0.55f + 0.45f * Mathf.Sin(time * 2f + s.Phase));
                Opacity(s, a);
            }
        }

        void Drift(float w)
        {
            foreach (var f in flies)
            {
                float a = fliesK * Mathf.Max(0f, Mathf.Sin(time * 1.7f * f.Speed + f.Phase));
                Opacity(f, a);
                if (f.Shown <= 0) continue;
                float x = 60f + f.X * (w - 70f) + Mathf.Sin(time * 0.6f * f.Speed + f.Phase) * 6f;
                float y = f.Y + Mathf.Sin(time * 0.9f * f.Speed + f.Phase * 2f) * 3f;
                Place(f.El, Mathf.Round(x) - 1, Mathf.Round(y) - 1);
            }
        }

        /// <summary>Opacity in 1/16 steps, restyled only when it changes.</summary>
        static void Opacity(Dot d, float a)
        {
            a = Mathf.Round(Mathf.Clamp01(a) * 16f) / 16f;
            if (a == d.Shown) return;
            d.Shown = a;
            d.El.style.opacity = a;
            Ui.Show(d.El, a > 0);
        }

        static void Place(VisualElement e, float artX, float artY)
        {
            e.style.left = artX * Scale;
            e.style.top = artY * Scale;
        }

        static void Colour(VisualElement e, Color c)
        {
            var old = e.userData is Color ? (Color)e.userData : Color.clear;
            if (old == c) return;
            e.userData = c;
            e.style.unityBackgroundImageTintColor = c;
        }

        /// <summary>An absolutely placed square of <paramref name="artPx"/> art pixels showing <paramref name="tex"/> (white if null).</summary>
        static VisualElement Pixel(Func<Texture2D> tex, int artPx, string cls)
        {
            var e = Ui.Div("scene-dot", cls);
            e.pickingMode = PickingMode.Ignore;
            e.style.width = artPx * Scale;
            e.style.height = artPx * Scale;
            if (tex != null) e.style.backgroundImage = new StyleBackground(tex());
            return e;
        }

        // ---------------- Small textures, drawn once ----------------

        static Texture2D disc, crescent, halo, plus, firefly;
        static Texture2D Disc() { return disc ?? (disc = Draw(9, (x, y) => In(x, y, 4, 4, 4) ? 1f : 0f)); }
        static Texture2D Crescent() { return crescent ?? (crescent = Draw(7, (x, y) => In(x, y, 3, 3, 3) && !In(x, y, 5, 2, 3) ? 1f : 0f)); }
        static Texture2D Plus() { return plus ?? (plus = Draw(3, (x, y) => x == 1 && y == 1 ? 1f : x == 1 || y == 1 ? 0.4f : 0f)); }
        static Texture2D Firefly()
        {
            return firefly ?? (firefly = Draw(3, (x, y) => x == 1 && y == 1 ? 1f : x == 1 || y == 1 ? 0.35f : 0f, new Color32(250, 255, 190, 255), new Color32(220, 240, 120, 255)));
        }
        static Texture2D Halo()
        {
            if (halo != null) return halo;
            const int n = 32;
            halo = Draw(n, (x, y) =>
            {
                float d = Mathf.Sqrt((x + 0.5f - n / 2f) * (x + 0.5f - n / 2f) + (y + 0.5f - n / 2f) * (y + 0.5f - n / 2f)) / (n / 2f);
                return Mathf.Clamp01(1f - d);
            });
            halo.filterMode = FilterMode.Bilinear; // a soft glow, not pixels
            return halo;
        }

        static bool In(int x, int y, int cx, int cy, int r) { int dx = x - cx, dy = y - cy; return dx * dx + dy * dy <= r * r + r * 0.6f; }

        /// <summary>A white square texture, alpha from <paramref name="alpha"/> (y down). Optional: the centre and arm colours.</summary>
        static Texture2D Draw(int n, Func<int, int, float> alpha, Color32? centre = null, Color32? arms = null)
        {
            var t = NewTex(n, n);
            var px = new Color32[n * n];
            for (int y = 0; y < n; y++)
                for (int x = 0; x < n; x++)
                {
                    float a = alpha(x, y);
                    Color32 c = centre.HasValue && x == n / 2 && y == n / 2 ? centre.Value : arms.HasValue ? arms.Value : new Color32(255, 255, 255, 255);
                    c.a = (byte)Mathf.RoundToInt(a * 255f);
                    px[(n - 1 - y) * n + x] = c; // textures start at the bottom row
                }
            t.SetPixels32(px);
            t.Apply(false);
            return t;
        }

        static Texture2D NewTex(int w, int h)
        {
            var t = new Texture2D(w, h, TextureFormat.RGBA32, false);
            t.filterMode = FilterMode.Point;
            t.wrapMode = TextureWrapMode.Clamp;
            return t;
        }

        static Color32 Hex(string h)
        {
            return new Color32(Convert.ToByte(h.Substring(1, 2), 16), Convert.ToByte(h.Substring(3, 2), 16), Convert.ToByte(h.Substring(5, 2), 16), 255);
        }
        static int Pack(Color32 c) { return (c.r << 16) | (c.g << 8) | c.b; }
    }
}
