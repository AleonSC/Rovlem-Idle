using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Day and night on a skill's work scene (woodcutting, foraging, fishing and sailing: mockups/day-night*,
    /// mockups/sailing-voyage).
    /// The backdrop's drawn colours are swapped for the time of day (<see cref="DayLight"/>) and split into a sky layer
    /// and a land layer, so a sun and a crescent moon rise and set behind the far shore or treeline; on water they leave a
    /// shimmering path under them. Stars twinkle and fireflies drift at night; the worker, target and pet get a light
    /// tint (<see cref="Tint"/>). Display only, on UI time.
    /// Needs the backdrop readable (PixelArtImporter: Anim/bg_*); unreadable, the scene is shown as drawn.
    /// </summary>
    public sealed class DayNight
    {
        const int Scale = 3, Rows = 48, TileW = 128, MaxW = 128 * 6;
        const float SunUp = 5.5f, SunDown = 19.5f;
        /// <summary>Colours are recomputed when the hour moves by this much (a game minute, about a real second in the game cycle).</summary>
        const double HourStep = 1.0 / 60.0;
        // Pixel kinds: a sky band, a land colour with its own looks, graded land, graded water, see-through.
        const int KSky = 0, KLand = 1, KGraded = 2, KWater = 3, KClear = 4;

        /// <summary>The scene's day/night layers (by skill id, or by node id for a node's own backdrop: a tree), or null
        /// when it has none or its backdrop can't be read.</summary>
        public static DayNight For(string skillId, Texture2D bg)
        {
            var spec = DayLight.SpecFor(skillId);
            if (spec == null || bg == null || !bg.isReadable || bg.width != TileW || bg.height != Rows) return null;
            return new DayNight(spec, bg);
        }

        readonly DayLight.Spec spec;
        readonly Color32[] src;
        int[] kind, index;
        readonly Color32[] skyPx, landPx;
        public readonly Texture2D Sky, Land;
        readonly Color32[] skyC = new Color32[4];
        Color32[] landC;
        Vector3 landK, waterK;
        float reflect;

        readonly VisualElement back, landStrip, glints, front, sun, sunHalo, moon, moonHalo;
        readonly List<VisualElement> landTiles = new List<VisualElement>();
        readonly List<VisualElement> dashes = new List<VisualElement>();
        sealed class Dot { public VisualElement El; public float X, Y, Phase, Speed; public bool Big; public float Shown = -1; }
        readonly List<Dot> stars = new List<Dot>(), flies = new List<Dot>();

        double hourShown = -1;
        float time, starsK, fliesK, scrolled = float.NaN;
        public Color Tint = Color.white;

        DayNight(DayLight.Spec spec, Texture2D bg)
        {
            this.spec = spec;
            src = bg.GetPixels32();
            Classify();
            skyPx = new Color32[src.Length];
            landPx = new Color32[src.Length];
            if (spec.LandColours != null) landC = new Color32[spec.LandColours.Length];
            Sky = NewTex(TileW, Rows);
            Land = NewTex(TileW, Rows);

            // Behind the land: stars, then the halos and discs of the sun and moon.
            back = Ui.Div("scene-daynight");
            back.pickingMode = PickingMode.Ignore;
            var rand = new System.Random(7);
            for (int i = 0; i < 90; i++)
            {
                var d = new Dot { X = (float)rand.NextDouble() * MaxW, Y = (float)rand.NextDouble() * spec.StarRows, Phase = (float)rand.NextDouble() * 6f, Big = rand.NextDouble() < 0.15 };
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

            // On the water: the sun's or moon's path (short dashes, wider and fainter toward you).
            glints = Ui.Div("scene-daynight");
            glints.pickingMode = PickingMode.Ignore;
            for (int y = spec.GlintTop; spec.GlintTop > 0 && y < spec.GlintBottom; y += 2)
            {
                int i = dashes.Count;
                var e = Pixel(null, 1, "scene-glint");
                e.style.width = (3 + 2 * (i / 3)) * Scale;
                glints.Add(e);
                dashes.Add(e);
            }

            // In front of everyone: fireflies.
            front = Ui.Div("scene-daynight");
            front.pickingMode = PickingMode.Ignore;
            for (int i = 0; i < spec.FlyCount; i++)
            {
                var d = new Dot { X = (float)rand.NextDouble(), Y = spec.FlyTop + (float)rand.NextDouble() * (spec.FlyBottom - spec.FlyTop), Phase = (float)rand.NextDouble() * 6f, Speed = 0.5f + (float)rand.NextDouble() };
                d.El = Pixel(Firefly, 3, "scene-firefly");
                front.Add(d.El);
                flies.Add(d);
            }
        }

        /// <summary>Sorts the backdrop's pixels by what they are (Spec). The moon becomes its row's sky band and its path
        /// its row's main water colour, so neither is drawn twice.</summary>
        void Classify()
        {
            kind = new int[src.Length];
            index = new int[src.Length];
            var sky = Keys(spec.Sky); var land = Keys(spec.LandColours); var water = Keys(spec.WaterColours); var hide = Keys(spec.Hide);
            var rowSky = new int[Rows]; var rowWater = new Color32?[Rows];
            for (int y = 0; y < Rows; y++)
            {
                var skyCount = new int[spec.Sky.Length]; var waterCount = new Dictionary<int, int>();
                for (int x = 0; x < TileW; x++)
                {
                    var p = src[y * TileW + x]; int k = Pack(p), i;
                    if (p.a != 255) continue;
                    if (sky.TryGetValue(k, out i)) skyCount[i]++;
                    if (water.ContainsKey(k)) { int n; waterCount.TryGetValue(k, out n); waterCount[k] = n + 1; }
                }
                int best = 0; for (int i = 1; i < skyCount.Length; i++) if (skyCount[i] > skyCount[best]) best = i;
                rowSky[y] = best;
                int bk = -1, bn = 0; foreach (var kv in waterCount) if (kv.Value > bn) { bk = kv.Key; bn = kv.Value; }
                if (bk >= 0) rowWater[y] = new Color32((byte)(bk >> 16), (byte)(bk >> 8), (byte)bk, 255);
            }
            for (int i = 0; i < src.Length; i++)
            {
                var p = src[i]; int k = Pack(p), j, y = i / TileW;
                if (spec.PathToWater && p.a > 0 && p.a < 255 && rowWater[y].HasValue) { src[i] = p = rowWater[y].Value; k = Pack(p); }
                if (p.a == 0) kind[i] = KClear;
                else if (p.a == 255 && hide.ContainsKey(k)) { kind[i] = KSky; index[i] = rowSky[y]; }
                else if (p.a == 255 && sky.TryGetValue(k, out j)) { kind[i] = KSky; index[i] = j; }
                else if (land.TryGetValue(k, out j) && spec.LandLooks != null) { kind[i] = KLand; index[i] = j; }
                else if (water.ContainsKey(k)) kind[i] = KWater;
                else kind[i] = KGraded; // a colour the looks don't list (wildflowers, the pier): graded
            }
        }

        /// <summary>Puts the sky effects, the land strip and the water's glints just above <paramref name="bgStrip"/>
        /// (which then shows <see cref="Sky"/>).</summary>
        public void AddBack(VisualElement root, VisualElement bgStrip)
        {
            int at = root.IndexOf(bgStrip) + 1;
            root.Insert(at, back);
            root.Insert(at + 1, landStrip);
            root.Insert(at + 2, glints);
        }

        /// <summary>Puts the fireflies just over <paramref name="stage"/> (the workers and targets).</summary>
        public void AddFront(VisualElement root, VisualElement stage) { root.Insert(root.IndexOf(stage) + 1, front); }

        public void Show(bool on)
        {
            Ui.Show(back, on);
            Ui.Show(landStrip, on);
            Ui.Show(glints, on);
            Ui.Show(front, on);
            if (!on) Tint = Color.white;
            hourShown = -1;
        }

        /// <summary>The land scrolls with the backdrop (a boat under way); the sky and what's in it stay put.</summary>
        public void Scroll(float x)
        {
            if (x == scrolled) return;
            scrolled = x;
            landStrip.style.translate = new Translate(x, 0);
        }

        /// <summary>Moves the cycle on. <paramref name="width"/> is the scene's width in screen px. True when <see cref="Tint"/> changed.</summary>
        public bool Tick(float dt, float width, int mode)
        {
            time += dt;
            double hour = DayLight.HourNow(mode);
            bool tinted = false;
            if (hourShown < 0 || Math.Abs(hour - hourShown) >= HourStep)
            {
                hourShown = hour;
                tinted = Recolour((float)hour);
            }
            float w = float.IsNaN(width) || width <= 0 ? TileW * 3 : width / Scale;
            float sunX, moonX; Color sunC, moonC;
            bool sunUp = Arc(sun, sunHalo, (float)hour, SunUp, SunDown, w, true, out sunX, out sunC);
            bool moonUp = Arc(moon, moonHalo, (float)hour, SunDown, SunUp + 24f, w, false, out moonX, out moonC);
            if (sunUp) Glint(sunX, sunC, sunC.a); else if (moonUp) Glint(moonX, moonC, 0.55f); else Glint(0, Color.clear, 0);
            Twinkle();
            Drift(w);
            return tinted;
        }

        bool Recolour(float hour)
        {
            int a, b; float t;
            DayLight.Blend(hour, out a, out b, out t);
            starsK = Mathf.Lerp(DayLight.Stars[a], DayLight.Stars[b], t);
            fliesK = Mathf.Lerp(DayLight.Flies[a], DayLight.Flies[b], t);
            var tint = Color.Lerp(DayLight.Tint[a], DayLight.Tint[b], t);
            bool tintChanged = tint != Tint;
            Tint = tint;

            bool changed = false;
            changed |= LerpInto(skyC, DayLight.Sky[a], DayLight.Sky[b], t);
            if (landC != null) changed |= LerpInto(landC, spec.LandLooks[a], spec.LandLooks[b], t);
            var lk = spec.LandGrade != null ? Vector3.Lerp(spec.LandGrade[a], spec.LandGrade[b], t)
                : Vector3.Lerp(DayLight.Land[a] * Lift(a), DayLight.Land[b] * Lift(b), t);
            var wk = spec.WaterGrade != null ? Vector3.Lerp(spec.WaterGrade[a], spec.WaterGrade[b], t)
                : Vector3.Lerp(DayLight.Water[a], DayLight.Water[b], t);
            float rf = Mathf.Lerp(DayLight.Reflect[a], DayLight.Reflect[b], t);
            if (lk != landK || wk != waterK || rf != reflect) { landK = lk; waterK = wk; reflect = rf; changed = true; }
            if (!changed) return tintChanged;

            var clear = new Color32(0, 0, 0, 0);
            var low = skyC[2]; // the water mirrors the low sky
            for (int i = 0; i < src.Length; i++)
            {
                var p = src[i];
                Color32 c;
                switch (kind[i])
                {
                    case KSky: skyPx[i] = skyC[index[i]]; landPx[i] = clear; continue;
                    case KClear: skyPx[i] = clear; landPx[i] = clear; continue;
                    case KLand: c = landC[index[i]]; break;
                    case KGraded: c = Grade(p, landK, low, 0f); break;
                    case KWater: c = Grade(p, waterK, low, reflect); break;
                    default: c = p; break;
                }
                skyPx[i] = clear;
                landPx[i] = c;
            }
            Sky.SetPixels32(skyPx); Sky.Apply(false);
            Land.SetPixels32(landPx); Land.Apply(false);
            return tintChanged;
        }

        float Lift(int look) { return look == DayLight.Night ? 1f : spec.DayLift; }

        static Color32 Grade(Color32 p, Vector3 k, Color32 mirror, float reflect)
        {
            return new Color32(
                Ch(Mathf.Lerp(p.r * k.x, mirror.r, reflect)), Ch(Mathf.Lerp(p.g * k.y, mirror.g, reflect)), Ch(Mathf.Lerp(p.b * k.z, mirror.b, reflect)), p.a);
        }
        static byte Ch(float v) { return (byte)Mathf.Clamp(Mathf.RoundToInt(v), 0, 255); }

        static bool LerpInto(Color32[] into, string[] a, string[] b, float t)
        {
            bool changed = false;
            for (int i = 0; i < into.Length; i++)
            {
                var c = Color32.Lerp(DayLight.Hex(a[i]), DayLight.Hex(b[i]), t);
                if (c.r != into[i].r || c.g != into[i].g || c.b != into[i].b || into[i].a == 0) changed = true;
                into[i] = c;
            }
            return changed;
        }

        /// <summary>The sun or moon on its arc from left to right, behind the horizon; hidden below it. True while up.</summary>
        bool Arc(VisualElement disc, VisualElement halo, float hour, float up, float down, float w, bool isSun, out float x, out Color colour)
        {
            float h = hour < up ? hour + 24f : hour;
            float t = (h - up) / (down - up);
            bool visible = t >= 0f && t <= 1f;
            Ui.Show(disc, visible);
            Ui.Show(halo, visible);
            x = 0;
            colour = Color.clear;
            if (!visible) return false;
            float high = Mathf.Sin(Mathf.PI * t);
            x = Mathf.Round(Mathf.Lerp(80f, w - 16f, t));
            float y = Mathf.Round(spec.Horizon + 2 - high * spec.Rise);
            int r = isSun ? 4 : 3, hr = isSun ? 14 : 10;
            Place(disc, x - r, y - r);
            Place(halo, x - hr, y - hr);
            if (isSun)
            {
                float low = 1f - Mathf.Min(1f, high * 2.2f);
                colour = new Color(1f, Mathf.Lerp(238f, 150f, low) / 255f, Mathf.Lerp(170f, 80f, low) / 255f, Mathf.Lerp(0.5f, 0.75f, low));
                Colour(disc, new Color(colour.r, colour.g, colour.b, 1f));
                Colour(halo, new Color(1f, Mathf.Lerp(240f, 170f, low) / 255f, 120f / 255f, 0.45f));
            }
            else
            {
                colour = new Color(232f / 255f, 226f / 255f, 200f / 255f, 1f);
                Colour(disc, new Color(0.9f, 0.91f, 0.95f, 1f));
                Colour(halo, new Color(0.78f, 0.84f, 1f, 0.25f));
            }
            return true;
        }

        /// <summary>The path on the water under the sun or moon at art x <paramref name="x"/> (alpha 0: none).</summary>
        void Glint(float x, Color colour, float alpha)
        {
            for (int i = 0; i < dashes.Count; i++)
            {
                var e = dashes[i];
                bool show = alpha > 0;
                Ui.Show(e, show);
                if (!show) continue;
                int shimmer = Mathf.RoundToInt(Mathf.Sin(time * 3f + i));
                Place(e, x + (i % 2) * 2 - 2 + shimmer - 1 - i / 3, spec.GlintTop + i * 2);
                var c = new Color(colour.r, colour.g, colour.b, Mathf.Round(alpha * (1f - i * 0.09f) * 16f) / 16f);
                if (!(e.userData is Color) || (Color)e.userData != c) { e.userData = c; e.style.backgroundColor = c; }
            }
        }

        void Twinkle()
        {
            foreach (var s in stars) Opacity(s, starsK * (0.55f + 0.45f * Mathf.Sin(time * 2f + s.Phase)));
        }

        void Drift(float w)
        {
            foreach (var f in flies)
            {
                Opacity(f, fliesK * Mathf.Max(0f, Mathf.Sin(time * 1.7f * f.Speed + f.Phase)));
                if (f.Shown <= 0) continue;
                float x = 60f + f.X * (w - 70f) + Mathf.Sin(time * 0.6f * f.Speed + f.Phase) * 6f;
                float y = f.Y + Mathf.Sin(time * 0.9f * f.Speed + f.Phase * 2f) * spec.FlyBob;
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
            if (e.userData is Color && (Color)e.userData == c) return;
            e.userData = c;
            e.style.unityBackgroundImageTintColor = c;
        }

        /// <summary>An absolutely placed square of <paramref name="artPx"/> art pixels showing <paramref name="tex"/> (none if null).</summary>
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
        internal static Texture2D Disc() { return disc ?? (disc = Draw(9, (x, y) => In(x, y, 4, 4, 4) ? 1f : 0f)); }
        internal static Texture2D Crescent() { return crescent ?? (crescent = Draw(7, (x, y) => In(x, y, 3, 3, 3) && !In(x, y, 5, 2, 3) ? 1f : 0f)); }
        static Texture2D Plus() { return plus ?? (plus = Draw(3, (x, y) => x == 1 && y == 1 ? 1f : x == 1 || y == 1 ? 0.4f : 0f)); }
        static Texture2D Firefly()
        {
            return firefly ?? (firefly = Draw(3, (x, y) => x == 1 && y == 1 ? 1f : x == 1 || y == 1 ? 0.35f : 0f, new Color32(250, 255, 190, 255), new Color32(220, 240, 120, 255)));
        }
        internal static Texture2D Halo()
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

        static Texture2D fade;
        /// <summary>White, opaque at the top fading to nothing 70% of the way down (Fishing's light from the surface).</summary>
        public static Texture2D TopFade()
        {
            if (fade != null) return fade;
            fade = Draw(16, (x, y) => Mathf.Clamp01(1f - y / (16f * 0.7f)));
            fade.filterMode = FilterMode.Bilinear;
            return fade;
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
                    Color32 c = centre.HasValue && x == n / 2 && y == n / 2 ? centre.Value : arms.HasValue ? arms.Value : new Color32(255, 255, 255, 255);
                    c.a = (byte)Mathf.RoundToInt(alpha(x, y) * 255f);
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

        static Dictionary<int, int> Keys(string[] colours)
        {
            var d = new Dictionary<int, int>();
            if (colours != null) for (int i = 0; i < colours.Length; i++) d[Pack(DayLight.Hex(colours[i]))] = i;
            return d;
        }
        static int Pack(Color32 c) { return (c.r << 16) | (c.g << 8) | c.b; }
    }
}
