using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Farming's scene behind the node list (mockups/farm-day-night): a living farm that follows the time of day
    /// (<see cref="DayLight"/>). The sky is drawn at the four looks and the two the hour falls between are blended; the
    /// land takes the hour's tint. The sun and moon cross the sky behind drifting clouds, the windmill turns, gusts roll
    /// through the wheat, the scarecrow's coat flutters, chimney smoke curls. By day hens potter about, a flock flies
    /// over, now and then a crow lands on the scarecrow's shoulder and sits a while, and a cow ambles in to graze by the
    /// fence. Mist lies on the fields at dawn. After dark the windows and the gate lantern light up, an owl sits on the
    /// scarecrow's arm, fireflies blink and a star falls now and then. Layers and where they sit: Art/Farm (Tools/ArtGen
    /// art/farm_backdrop.py, farm.txt). Built inside SkillPanel's backdrop element, so its opacity and cropping apply.
    /// Display only, on UI time.
    /// </summary>
    public sealed partial class FarmBackdrop
    {
        // Sizes and places in scene px (farm_backdrop.py: W, H, HZ, SX, COW_Y, HEN_Y, CHIMNEY, SHOOT_AT).
        const int SceneW = 432, SceneH = 150, Horizon = 96;
        const float SunUp = 5.5f, SunDown = 19.5f; // as DayNight
        const int SailFrames = 12, WheatFrames = 32, ScareFrames = 12;
        const float SailTurn = 0.9f, WheatLoop = 8f, ScareLoop = 6f; // radians a second; loop seconds
        const float PerchX = 235f, PerchY = 101f, CowY = 127f, HenY = 116f, ChimneyX = 406f, ChimneyY = 74f;
        const float ShootX = 150f, ShootY = 14f, ShootEvery = 13f, ShootSeconds = 0.6f;
        // The crow: flies in from the left, sits on the scarecrow's shoulder, flies off to the right, gone a while.
        const float CrowIn = 3f, CrowSit = 8f, CrowOff = 2.4f;
        // The cow: ambles in from the left, grazes by the fence, ambles back out, gone a while.
        const float CowFrom = -16f, CowAt = 150f, CowWalk = 14f, CowGraze = 25f;
        const float CloudSpan = SceneW + 160f;
        static readonly string[] Looks = { "night", "dawn", "day", "dusk" }; // DayLight.Night .. Dusk
        /// <summary>How lit the windows and lantern are at each look (as the other scenes' lamps).</summary>
        static readonly float[] Lamps = { 1f, 0.35f, 0f, 0.6f };
        static readonly float[] HenX = { 318f, 332f, 292f }, HenPhase = { 0f, 1.7f, 3.1f };
        const int FireflyCount = 22, PuffCount = 7;

        /// <summary>One layer: its element, the texture it shows and where it was last put (change-only).</summary>
        sealed class Sprite
        {
            public VisualElement El;
            public string Tex;
            public float X = float.NaN, Y, W, H, S;
        }

        sealed class Cloud { public Sprite[] Parts; public float X0, Y, Speed, W; }

        /// <summary>Sprite names picked every frame, made once (no string building per frame).</summary>
        static readonly string[] HenTex = { "chicken_l_stand", "chicken_l_peck", "chicken_r_stand", "chicken_r_peck" };
        static readonly string[] CrowTex = { "crow_l_preen", "crow_l_blink", "crow_l_sit", "crow_r_preen", "crow_r_blink", "crow_r_sit" };

        sealed class Fly { public Sprite S; public float X, Y, Phase; }

        readonly VisualElement host;
        readonly Dictionary<string, int[]> places = new Dictionary<string, int[]>();
        readonly Sprite[] sky = new Sprite[2], stars = new Sprite[2], mist = new Sprite[2], hens = new Sprite[3];
        readonly Sprite shooting, sun, sunHalo, moon, moonHalo, birds, land, sails, vane, wheat, scarecrow, owl, crow,
            pumpkins, cow, front, windows, lantern, vignette;
        readonly Sprite[] puffs = new Sprite[PuffCount];
        readonly List<Fly> flies = new List<Fly>();
        readonly List<Cloud> clouds = new List<Cloud>();
        readonly List<Sprite> tinted = new List<Sprite>();
        /// <summary>Each look's cloud colours (farm.txt): lit top, body, shaded base; and its smoke.</summary>
        readonly Color[,] cloudColours = new Color[4, 3];
        readonly Color[] smokeColours = new Color[4];
        readonly Color[] cloudShown = new Color[3];
        Color smokeShown = new Color(0f, 0f, 0f, 0f), tintShown = new Color(0f, 0f, 0f, 0f);
        readonly System.Random rand = new System.Random();
        float time, dt;
        int lookA = -1, lookB = -1;
        float lookT, lamps, starsW, nightW, dayW, mistW;
        Color tint = Color.white;
        float scale = -1f, offX, offY;
        // The visitors: time into a visit (NaN: away) and how long until the next may come.
        float crowT = float.NaN, crowWait = 6f, cowT = float.NaN, cowWait = 10f;

        /// <summary>The time of day's tint (DayLight.Tint) for the cards' blurs.</summary>
        public Color Tint { get { return tint; } }

        public FarmBackdrop(VisualElement backdrop)
        {
            host = backdrop;
            host.style.backgroundImage = new StyleBackground(StyleKeyword.None); // the layers draw the scene
            LoadSpec();
            sky[0] = Add(null); sky[1] = Add(null);
            stars[0] = Add("stars_0"); stars[1] = Add("stars_1");
            shooting = Add("shooting");
            sunHalo = Add(null); sun = Add(null); moonHalo = Add(null); moon = Add(null);
            sunHalo.El.style.backgroundImage = new StyleBackground(DayNight.Halo());
            moonHalo.El.style.backgroundImage = new StyleBackground(DayNight.Halo());
            sun.El.style.backgroundImage = new StyleBackground(DayNight.Disc());
            moon.El.style.backgroundImage = new StyleBackground(DayNight.Crescent());
            sunHalo.El.style.unityBackgroundImageTintColor = new Color(1f, 0.92f, 0.7f, 0.5f);
            moonHalo.El.style.unityBackgroundImageTintColor = new Color(0.78f, 0.84f, 1f, 0.3f);
            sun.El.style.unityBackgroundImageTintColor = new Color(1f, 0.96f, 0.82f, 1f);
            moon.El.style.unityBackgroundImageTintColor = new Color(0.9f, 0.91f, 0.95f, 1f);
            LoadClouds();
            birds = Add("birds_0", true);
            land = Add("land", true);
            sails = Add("sail_00", true);
            vane = Add("vane_4", true);
            for (int i = 0; i < hens.Length; i++) hens[i] = Add("chicken_r_stand", true);
            wheat = Add("wheat_00", true);
            scarecrow = Add("scarecrow_00", true);
            owl = Add("owl_0", true);
            crow = Add("crow_r_sit", true);
            pumpkins = Add("pumpkins", true);
            cow = Add("cow_r_0", true);
            AddLivingUnder(); // the living light's cloud shadows and the wheat's gust of light, under the fence
            front = Add("front", true);
            for (int i = 0; i < puffs.Length; i++) puffs[i] = Add("puff");
            windows = Add("windows");
            lantern = Add("lantern");
            AddLivingOver(); // its sun rays, lamplight pools, pollen and butterflies
            var r = new System.Random(11);
            for (int i = 0; i < FireflyCount; i++)
                flies.Add(new Fly { S = Add("firefly"), X = r.Next(10, SceneW - 10), Y = r.Next(100, 133), Phase = (float)r.NextDouble() * 6.28f });
            mist[0] = Add("mist_0"); mist[1] = Add("mist_1");
            vignette = Add("vignette");
            // The layers at full strength under one veil, not each faded by the backdrop's opacity (.backdrop-veil).
            host.style.opacity = 1f;
            var veil = Ui.Div("backdrop-veil");
            veil.pickingMode = PickingMode.Ignore;
            host.Add(veil);
        }

        void LoadSpec()
        {
            var spec = Resources.Load<TextAsset>("Art/Farm/farm");
            if (spec == null) return;
            foreach (var raw in spec.text.Split('\n'))
            {
                var f = raw.Trim().Split(' ');
                if (f.Length == 6 && f[0] == "place")
                    places[f[1]] = new[] { (int)Num(f[2]), (int)Num(f[3]), (int)Num(f[4]), (int)Num(f[5]) };
                else if (f.Length == 5 && f[0] == "colour")
                {
                    int look = System.Array.IndexOf(Looks, f[1]);
                    if (look >= 0) for (int k = 0; k < 3; k++) cloudColours[look, k] = Hex(f[2 + k]);
                }
                else if (f.Length == 3 && f[0] == "smoke")
                {
                    int look = System.Array.IndexOf(Looks, f[1]);
                    if (look >= 0) smokeColours[look] = Hex(f[2]);
                }
            }
        }

        void LoadClouds()
        {
            var spec = Resources.Load<TextAsset>("Art/Farm/farm");
            if (spec == null) return;
            string[] parts = { "hi", "body", "shade" };
            foreach (var raw in spec.text.Split('\n'))
            {
                var f = raw.Trim().Split(' ');
                if (f.Length != 7 || f[0] != "cloud") continue;
                var c = new Cloud { X0 = Num(f[2]), Y = Num(f[3]), Speed = Num(f[4]), W = Num(f[5]), Parts = new Sprite[3] };
                float h = Num(f[6]);
                for (int k = 0; k < 3; k++)
                {
                    c.Parts[k] = Add("cloud_" + f[1] + "_" + parts[k]);
                    c.Parts[k].W = c.W;
                    c.Parts[k].H = h;
                }
                clouds.Add(c);
            }
        }

        static float Num(string s)
        {
            float v;
            return float.TryParse(s, System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out v) ? v : 0f;
        }

        static Color Hex(string s)
        {
            int v = System.Convert.ToInt32(s, 16);
            return new Color(((v >> 16) & 255) / 255f, ((v >> 8) & 255) / 255f, (v & 255) / 255f, 1f);
        }

        /// <summary>A new layer over the others showing <paramref name="tex"/> (Art/Farm); tinted: it takes the hour's light.</summary>
        Sprite Add(string tex, bool tint = false)
        {
            var e = Ui.Div("backdrop-fx");
            e.pickingMode = PickingMode.Ignore;
            host.Add(e);
            var s = new Sprite { El = e };
            if (tex != null) Show(s, tex);
            if (tint) tinted.Add(s);
            return s;
        }

        /// <summary>Shows a texture of Art/Farm (change-only).</summary>
        static void Show(Sprite s, string tex)
        {
            if (tex == s.Tex) return;
            s.Tex = tex;
            var t = Art.Load("Farm", tex);
            s.El.style.backgroundImage = t != null ? new StyleBackground(t) : new StyleBackground(StyleKeyword.None);
        }

        public void Tick(float delta)
        {
            dt = Mathf.Min(delta, 0.1f);
            time += dt;
            Hour();
            if (!Layout()) return;
            Sky();
            Land();
            Visitors();
            Lights();
            Living();
        }

        /// <summary>The two looks the hour falls between (Day only while day and night are off), the tint, the lamps,
        /// how much of night and day it is, and the dawn mist.</summary>
        void Hour()
        {
            int mode = Settings.DayNight, a = DayLight.Day, b = DayLight.Day;
            float t = 0f, hour = 12f;
            if (mode != Settings.DayNightOff)
            {
                hour = (float)DayLight.HourNow(mode);
                DayLight.Blend(hour, out a, out b, out t);
            }
            t = Mathf.Round(t * 32f) / 32f;
            tint = Color.Lerp(DayLight.Tint[a], DayLight.Tint[b], t);
            lamps = Mathf.Lerp(Lamps[a], Lamps[b], t);
            starsW = Mathf.Lerp(DayLight.Stars[a], DayLight.Stars[b], t);
            nightW = Weight(DayLight.Night, a, b, t);
            dayW = Weight(DayLight.Day, a, b, t);
            mistW = Mathf.Clamp01(1f - Mathf.Abs(hour - 6.6f) / 1.6f);
            if (a != lookA || b != lookB)
            {
                lookA = a; lookB = b;
                Show(sky[0], "sky_" + Looks[a]);
                Show(sky[1], "sky_" + Looks[b]);
            }
            lookT = t;
        }

        static float Weight(int look, int a, int b, float t)
        {
            return (a == look ? 1f - t : 0f) + (b == look ? t : 0f);
        }

        /// <summary>The scene's scale and offset as the backdrop draws it (USS cover, centred, bottom-aligned); false
        /// until it has a size. Places the full-scene layers when it changes.</summary>
        bool Layout()
        {
            float w = host.resolvedStyle.width, h = host.resolvedStyle.height;
            if (float.IsNaN(w) || float.IsNaN(h) || w <= 0 || h <= 0) return false;
            float s = Mathf.Max(w / SceneW, h / SceneH), ox = (w - SceneW * s) / 2f, oy = h - SceneH * s;
            if (s == scale && ox == offX && oy == offY) return true;
            scale = s; offX = ox; offY = oy;
            foreach (var l in new[] { sky[0], sky[1], stars[0], stars[1], vignette }) Place(l.El, 0, 0, SceneW, SceneH);
            foreach (var l in new[] { land, sails, vane, wheat, scarecrow, owl, pumpkins, front, windows, lantern }) Put(l, 0f, 0f);
            return true;
        }

        void Place(VisualElement e, float x, float y, float w, float h)
        {
            e.style.left = offX + x * scale;
            e.style.top = offY + y * scale;
            e.style.width = w * scale;
            e.style.height = h * scale;
        }

        /// <summary>Puts a sprite with its anchor at (x, y), as farm.txt places its texture (change-only, whole px).</summary>
        void Put(Sprite s, float x, float y)
        {
            int[] p;
            if (s.Tex == null || !places.TryGetValue(s.Tex, out p)) return;
            x = Mathf.Round(x); y = Mathf.Round(y);
            if (x == s.X && y == s.Y && scale == s.S) return;
            s.X = x; s.Y = y; s.S = scale;
            Place(s.El, x + p[0], y + p[1], p[2], p[3]);
        }

        /// <summary>A sprite of a size of its own (clouds, smoke puffs) with its top left at (x, y) (change-only).</summary>
        void PutSized(Sprite s, float x, float y, float w, float h)
        {
            x = Mathf.Round(x); y = Mathf.Round(y);
            if (x == s.X && y == s.Y && w == s.W && h == s.H && scale == s.S) return;
            s.X = x; s.Y = y; s.W = w; s.H = h; s.S = scale;
            Place(s.El, x, y, w, h);
        }

        static void Opacity(Sprite s, float a) { SceneKit.Opacity(s.El, a); }

        static float Ease(float t) { t = Mathf.Clamp01(t); return t * t * (3f - 2f * t); }

        /// <summary>Fades a sprite out as it nears the scene's sides (they're feathered into the panel).</summary>
        static float Edge(float x) { return Ease((Mathf.Min(x, SceneW - x) + 10f) / 40f); }

        int Frame(float loopSeconds, int frames)
        {
            return Mathf.FloorToInt(time / loopSeconds * frames) % frames;
        }

        void Sky()
        {
            Opacity(sky[0], 1f);
            Opacity(sky[1], lookA == lookB ? 0f : lookT);
            // The stars, twinkling in two halves out of step; now and then one falls.
            Opacity(stars[0], starsW * (0.75f + 0.25f * Mathf.Sin(time * 1.7f)));
            Opacity(stars[1], starsW * (0.75f - 0.25f * Mathf.Sin(time * 1.3f)));
            float st = time % ShootEvery;
            bool falling = starsW > 0.6f && st < ShootSeconds;
            if (falling)
            {
                float k = st / ShootSeconds;
                Put(shooting, ShootX + k * 70f, ShootY + k * 18f);
                Opacity(shooting, (1f - k) * starsW);
            }
            else Opacity(shooting, 0f);
            Orbs();
            Clouds();
            // A flock crossing from right to left by day, now and then.
            float p = (time * 0.07f) % 1.4f - 0.2f, bx = SceneW * (1f - p);
            Show(birds, SceneKit.FrameName("birds_", Mathf.FloorToInt(time * 6f) % 2));
            Put(birds, bx, 40f + Mathf.Sin(time * 0.8f) * 3f);
            Opacity(birds, Mathf.Clamp01((dayW - 0.2f) * 3f) * Edge(bx + 9f));
        }

        /// <summary>The sun and moon on their arcs, behind the hills (Day only while off: noon).</summary>
        void Orbs()
        {
            int mode = Settings.DayNight;
            float hour = mode == Settings.DayNightOff ? 12f : (float)DayLight.HourNow(mode);
            Arc(sun, sunHalo, hour, SunUp, SunDown, 13, 56);
            Arc(moon, moonHalo, hour, SunDown, SunUp + 24f, 11, 40);
        }

        void Arc(Sprite disc, Sprite halo, float hour, float up, float down, int size, int haloSize)
        {
            float h = hour < up ? hour + 24f : hour;
            float t = (h - up) / (down - up);
            bool visible = t >= 0f && t <= 1f;
            if (disc == sun) sunUp = visible;
            Opacity(disc, visible ? 1f : 0f);
            Opacity(halo, visible ? 1f : 0f);
            if (!visible) return;
            float x = Mathf.Round(Mathf.Lerp(SceneW - 40f, 40f, t)); // rises on the right, sets on the left
            float y = Mathf.Round(Horizon + 4 - Mathf.Sin(Mathf.PI * t) * (Horizon - 14));
            PutSized(disc, x - size / 2f, y - size / 2f, size, size);
            if (disc == sun) { sunX = x; sunY = y; }
            PutSized(halo, x - haloSize / 2f, y - haloSize / 2f, haloSize, haloSize);
        }

        /// <summary>The clouds drifting left at their own speeds, in the hour's colours, wrapping round off the sides.</summary>
        void Clouds()
        {
            for (int k = 0; k < 3; k++)
            {
                var c = Color.Lerp(cloudColours[lookA, k], cloudColours[lookB, k], lookT);
                if (c == cloudShown[k]) continue;
                cloudShown[k] = c;
                foreach (var cl in clouds) cl.Parts[k].El.style.unityBackgroundImageTintColor = c;
            }
            foreach (var cl in clouds)
            {
                float x = ((cl.X0 - cl.Speed * time) % CloudSpan + CloudSpan) % CloudSpan - 80f;
                float a = Edge(x + cl.W / 2f);
                foreach (var part in cl.Parts)
                {
                    Opacity(part, a);
                    if (a > 0f) PutSized(part, x, cl.Y, part.W, part.H);
                }
            }
        }

        /// <summary>The farm's own motion: sails, weathervane, wheat, scarecrow, hens, the owl and the smoke.</summary>
        void Land()
        {
            if (tint != tintShown)
            {
                tintShown = tint;
                foreach (var s in tinted) s.El.style.unityBackgroundImageTintColor = tint;
            }
            int sf = Mathf.FloorToInt(time * SailTurn / (Mathf.PI / 2f) * SailFrames) % SailFrames;
            Show(sails, SceneKit.FrameName("sail_", sf, true));
            float swing = Mathf.Sin(time * 0.4f) * 0.8f + Mathf.Sin(time * 1.3f) * 0.2f; // the gusts swing it
            Show(vane, SceneKit.FrameName("vane_", Mathf.Clamp(Mathf.RoundToInt(5f * Mathf.Cos(swing * 0.9f)), 3, 5)));
            Show(wheat, SceneKit.FrameName("wheat_", Frame(WheatLoop, WheatFrames), true));
            Show(scarecrow, SceneKit.FrameName("scarecrow_", Frame(ScareLoop, ScareFrames), true));
            Show(owl, Mathf.Sin(time * 0.8f) > 0.95f ? "owl_1" : "owl_0");
            Opacity(owl, (nightW - 0.4f) * 4f);
            float henA = Mathf.Clamp01((dayW - 0.2f) * 3f);
            for (int i = 0; i < hens.Length; i++)
            {
                float ph = HenPhase[i];
                bool right = Mathf.Cos(time * 0.5f + ph) > 0f, peck = Mathf.Sin(time * 3f + ph * 2f) > 0.7f;
                Show(hens[i], HenTex[(right ? 2 : 0) + (peck ? 1 : 0)]);
                Put(hens[i], HenX[i] + Mathf.Sin(time * 0.5f + ph) * 8f, HenY);
                Opacity(hens[i], henA);
            }
            // Chimney smoke curling up and away on the breeze, bluer by night.
            var smoke = Color.Lerp(smokeColours[lookA], smokeColours[lookB], lookT);
            if (smoke != smokeShown)
            {
                smokeShown = smoke;
                foreach (var pf in puffs) pf.El.style.unityBackgroundImageTintColor = smoke;
            }
            for (int i = 0; i < puffs.Length; i++)
            {
                float age = (time * 0.35f + i / (float)PuffCount) % 1f, r = Mathf.Round(1.5f + age * 6f);
                float x = ChimneyX - age * 26f + Mathf.Sin(age * 6f + time) * 2f, y = ChimneyY - age * 40f;
                PutSized(puffs[i], x - r, y - r, r * 2f, r * 2f);
                Opacity(puffs[i], 110f / 255f * (1f - age) * (0.8f + 0.4f * dayW));
            }
        }

        /// <summary>The crow and the cow: each comes by day now and then, stays a while and goes.</summary>
        void Visitors()
        {
            float crowTotal = CrowIn + CrowSit + CrowOff, cowTotal = CowWalk * 2f + CowGraze;
            if (float.IsNaN(crowT))
            {
                crowWait -= dt;
                if (crowWait <= 0f && dayW > 0.6f) crowT = 0f;
            }
            else if ((crowT += dt) >= crowTotal) { crowT = float.NaN; crowWait = 12f + (float)rand.NextDouble() * 20f; }
            if (float.IsNaN(cowT))
            {
                cowWait -= dt;
                if (cowWait <= 0f && dayW > 0.6f) cowT = 0f;
            }
            else if ((cowT += dt) >= cowTotal) { cowT = float.NaN; cowWait = 20f + (float)rand.NextDouble() * 30f; }
            float shown = Mathf.Clamp01(dayW * 2f); // fades with the daylight if it stays into the evening
            Opacity(crow, float.IsNaN(crowT) ? 0f : shown * Crow());
            Opacity(cow, float.IsNaN(cowT) ? 0f : shown * Cow());
        }

        /// <summary>Places the crow for its visit; returns its opacity (fading in and out at the scene's sides).</summary>
        float Crow()
        {
            float x, y;
            if (crowT < CrowIn) // gliding down from the upper left onto the shoulder
            {
                float k = crowT / CrowIn, e = 1f - (1f - k) * (1f - k);
                x = Mathf.Lerp(-20f, PerchX, e);
                y = Mathf.Lerp(40f, PerchY, e) - Mathf.Sin(k * Mathf.PI) * 8f;
                Show(crow, k > 0.85f ? "crow_fly_low" : Wings());
            }
            else if (crowT < CrowIn + CrowSit) // sitting: settles, looks about, preens, blinks
            {
                float k = crowT - CrowIn, kp = k % 4f;
                bool right = Mathf.Sin(k * 1.7f) > -0.3f;
                int pose = kp > 1.6f && kp < 2.2f ? 0 : Mathf.Sin(k * 5.3f) >= 0.9f ? 1 : 2; // preen, blink, sit
                Show(crow, CrowTex[(right ? 3 : 0) + pose]);
                x = PerchX;
                y = PerchY - (k < 0.15f ? 1f : 0f);
            }
            else // off over the field to the upper right
            {
                float k = (crowT - CrowIn - CrowSit) / CrowOff, e = Mathf.Pow(k, 1.6f);
                x = Mathf.Lerp(PerchX, SceneW + 20f, e);
                y = Mathf.Lerp(PerchY, 20f, e) - Mathf.Sin(k * Mathf.PI) * 4f;
                Show(crow, k < 0.15f ? "crow_fly_low" : Wings());
            }
            Put(crow, x, y);
            return Edge(x);
        }

        string Wings() { return (time * 14f) % 2f < 1f ? "crow_fly_up" : "crow_fly_down"; }

        /// <summary>Places the cow for its visit; returns its opacity (fading in and out at the scene's side).</summary>
        float Cow()
        {
            float x;
            int step = Mathf.FloorToInt(time * 2f) % 2;
            if (cowT < CowWalk)
            {
                x = Mathf.Lerp(CowFrom, CowAt, cowT / CowWalk);
                Show(cow, SceneKit.FrameName("cow_r_", step));
            }
            else if (cowT < CowWalk + CowGraze)
            {
                x = CowAt;
                float k = (cowT - CowWalk) % 6f; // head down in the grass, up now and then to chew and look about
                Show(cow, k > 3f && k < 4.5f ? "cow_look" : SceneKit.FrameName("cow_graze_", Mathf.FloorToInt(time * 3f) % 2));
            }
            else
            {
                x = Mathf.Lerp(CowAt, CowFrom, (cowT - CowWalk - CowGraze) / CowWalk);
                Show(cow, SceneKit.FrameName("cow_l_", step));
            }
            Put(cow, x, CowY);
            return Edge(x);
        }

        /// <summary>The windows and lantern lit after dark, fireflies over the fields, the dawn mist.</summary>
        void Lights()
        {
            Opacity(windows, lamps);
            Opacity(lantern, lamps * Flicker());
            foreach (var f in flies)
            {
                float blink = Mathf.Clamp01(Mathf.Sin(time * 2.2f + f.Phase * 5f) * 1.5f);
                Opacity(f.S, blink * nightW);
                if (nightW <= 0f) continue;
                Put(f.S, f.X + Mathf.Sin(time * 0.7f + f.Phase) * 10f, f.Y + Mathf.Sin(time * 1.1f + f.Phase * 2f) * 4f);
            }
            float m = 0.5f + 0.5f * Mathf.Sin(time * 0.15f);
            Opacity(mist[0], mistW * m);
            Opacity(mist[1], mistW * (1f - m));
            if (mistW > 0f)
            {
                PutSized(mist[0], Mathf.Sin(time * 0.1f) * 6f, 0f, SceneW, SceneH);
                PutSized(mist[1], -Mathf.Sin(time * 0.08f) * 6f, 0f, SceneW, SceneH);
            }
        }

        /// <summary>The lantern flickering like a flame: a few uneven waves, mostly bright, now and then dipping.</summary>
        float Flicker()
        {
            float f = 0.84f + 0.08f * Mathf.Sin(time * 7.3f) + 0.05f * Mathf.Sin(time * 13.1f + 1f) + 0.04f * Mathf.Sin(time * 23.7f + 2f);
            return Mathf.Clamp01(f);
        }
    }
}
