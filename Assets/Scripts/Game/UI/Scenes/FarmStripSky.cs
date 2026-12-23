using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The backdrop of Farming's plot strip (<see cref="FarmScene"/>; Tools/ArtGen art/farm_strip.py) and of its chores
    /// and of Woodcutting, Fishing, Foraging, Thieving, Crafting, Smithing, Fletching, Construction, Sailing and Devotion (<see cref="WorkScene"/>, each at its own place, Crafting's and Fletching's all in one workshop, Smithing's in one forge, Construction's in one yard, a land per stage of the house, Devotion's a shrine per god: art/farm_chores.py, wood_strip.py, fish_strip.py, forage_strip.py, thief_strip.py, craft_strip.py, fletch_strip.py, forge_strip.py, build_strip.py, sail_strip.py, shrine_strip.py; quest steps with a place of their own: quest_strip.py,
    /// <see cref="ShowLand"/>): the sky at the two
    /// looks the hour falls between, stars, the sun and moon on their arcs, clouds drifting across for ever, and the
    /// lit land over them (<see cref="LivingLooks"/> "farmstrip": sails, wheat and chimney smoke moving). It follows
    /// <see cref="DayLight"/> like every scene; day and night off: noon. Scene px are the plots' own (2x), 960x72, centred.
    /// The title and launch screens show it taller, with more sky on top (<see cref="View"/>). Display only, on UI time.
    /// </summary>
    public sealed class FarmStripSky
    {
        /// <summary>How the strip is framed. The usual one is just its 72 rows; a taller one has more sky (ArtGen
        /// "skytall_"), a second row of clouds, birds, and the land's own top (BackdropFx "top" lines).</summary>
        public sealed class View
        {
            /// <summary>The land's size (scene px), and which row of it the strip's sky starts at.</summary>
            public int LandW = SceneW, LandH = SceneH, SkyTop;
            /// <summary>At most this many rows show, counted from the bottom, so the picture reaches the top (more than any screen
            /// has: the width alone decides the scale, and the tall sky goes on above the land).</summary>
            public int Rows = SceneH;
            /// <summary>How many rows higher the sun and moon climb, and where in the view (0..1) they set.</summary>
            public int Climb;
            public float SetsAt;
            /// <summary>How many rows higher the two rows of clouds drift.</summary>
            public int Clouds = 2, HighClouds = 24;
            /// <summary>Rays from the sun (or moon) over the land, and a few birds crossing by day.</summary>
            public bool Rays, Birds;
            /// <summary>The land's set: "" or "_portrait".</summary>
            public string Suffix = "";
        }

        const int SceneW = 960, SceneH = 72, Horizon = 30, SunPx = 11, SunHaloPx = 72, MoonPx = 9, MoonHaloPx = 44;
        const float CloudSpeed = 1.6f; // scene px a second
        static readonly string[] Looks = { "night", "dawn", "day", "dusk" }; // DayLight.Night .. Dusk
        // Per look: the clouds' lit part and undersides, and the light on the plots, the farmhands and you.
        static readonly Color[] CloudLight = { Rgb(74, 90, 136), Rgb(255, 226, 210), Rgb(255, 255, 250), Rgb(255, 190, 150) };
        static readonly Color[] CloudShade = { Rgb(44, 56, 98), Rgb(222, 160, 176), Rgb(196, 222, 236), Rgb(176, 84, 134) };
        const int TallSky = 200; // farm_strip.py TALL: the rows "skytall_" has over the strip's
        // menu_scene.py: the birds' frames and the rays, whose sun is in the middle and RayUp rows down.
        const int BirdW = 40, BirdH = 14, BirdFrames = 8, RayW = 288, RayH = 120, RayUp = 14;
        const float BirdFps = 9f, BirdSpeed = 2.2f, HighCloudShare = 0.55f;
        static readonly Color[] RayTints = { Rgb(150, 170, 255), Rgb(255, 214, 170), Rgb(255, 248, 214), Rgb(255, 176, 96) };
        static readonly float[] RayStrength = { 0.45f, 0.9f, 0.7f, 1f };
        static readonly Color[] BirdTints = { Rgb(40, 50, 84), Rgb(106, 90, 128), Rgb(60, 106, 140), Rgb(58, 28, 76) };
        /// <summary>A tall sky's extra stars: each star sheet again, this far along and up (scene px).</summary>
        static readonly int[,] MoreStars = { { 40, 30 }, { -70, 34 }, { -30, 62 }, { 60, 88 } };
        static readonly Color[] Tints = { Rgb(168, 180, 220), Rgb(243, 220, 216), Color.white, Rgb(230, 184, 176) };

        /// <summary>Crafting's workshop, whatever is made in it: lamplight softens the hour (craft_strip.py LOOKS).</summary>
        public const string Workshop = "farmstrip_workshop";
        /// <summary>Fletching's, in the same light (fletch_strip.py LOOKS).</summary>
        public const string Fletchery = "farmstrip_fletchery";
        /// <summary>Cooking's kitchen, whatever is cooked: as the workshop (cook_strip.py).</summary>
        public const string Kitchen = "farmstrip_kitchen";
        static readonly Color[] IndoorTints = { Rgb(212, 200, 206), Rgb(246, 228, 220), Color.white, Rgb(238, 208, 192) };
        /// <summary>Smithing's forge, whatever is made in it: the lava keeps its smiths warm at any hour (forge_strip.py LOOKS).</summary>
        public const string Forge = "farmstrip_smithy";
        static readonly Color[] ForgeTints = { Rgb(214, 198, 200), Rgb(244, 224, 216), Color.white, Rgb(240, 208, 192) };

        /// <summary>Inscription's library, whatever is written in it (scribe_strip.py LOOKS).</summary>
        public const string Library = "farmstrip_library";
        static readonly Color[] LibraryTints = { Rgb(208, 200, 222), Rgb(246, 228, 226), Color.white, Rgb(238, 208, 198) };

        /// <summary>Quest steps at a place where it is always night (quest_strip.py), or has its own light at any hour: their land has a sky of its own over this one, and this is
        /// the light on who stands there at any hour.</summary>
        static readonly Dictionary<string, Color> Nights = new Dictionary<string, Color>
        {
            { "farmstrip_quest_wade_reeds", Rgb(196, 228, 214) }, { "farmstrip_quest_slip_past", Rgb(190, 220, 206) }, { "farmstrip_quest_stake_out", Rgb(206, 208, 236) },
            { "farmstrip_div_vents", Rgb(244, 208, 200) }, { "farmstrip_div_rift", Rgb(214, 210, 252) }, { "farmstrip_div_hill", Rgb(190, 204, 244) }, // Divination's (divine_strip.py)
        };

        /// <summary>Per look, how far a fire lights up what's round it (<see cref="FireGlow"/>).</summary>
        static readonly float[] Fires = { 1f, 0.5f, 0.3f, 0.7f };

        readonly VisualElement host;
        readonly VisualElement[] sky = new VisualElement[2], stars = new VisualElement[2], light = new VisualElement[2], shade = new VisualElement[2];
        readonly VisualElement sun, sunHalo, moon, moonHalo;
        readonly VisualElement ground;
        readonly View view; // null: the strip as drawn. Its owner may change its rows and heights (an upright screen).
        readonly VisualElement[] highLight = new VisualElement[2], highShade = new VisualElement[2], moreStars, rays = new VisualElement[2];
        readonly AnimSprite birds;
        readonly Dictionary<string, KeyValuePair<VisualElement, LivingLooks>> lands = new Dictionary<string, KeyValuePair<VisualElement, LivingLooks>>();
        string landId;
        LivingLooks land;
        readonly int[] skyLook = { -1, -1 };
        float time, sailed;
        const float SailWrap = BackdropFx.SlideSpan * 100f; // every slide's speed is in hundredths, so all are back where they began

        /// <summary>The hour's light, for the sprites standing in the strip.</summary>
        public Color Tint { get; private set; }
        /// <summary>How far a fire in the strip lights up what's round it now: 1 at night.</summary>
        public float FireGlow { get; private set; }

        static Color Rgb(int r, int g, int b) { return new Color(r / 255f, g / 255f, b / 255f, 1f); }

        /// <summary>The land shown covers the sky (a room, a deep wood): no birds up there, and no grass in front.</summary>
        public bool Roofed { get { return land != null && land.Roofed; } }
        /// <summary>After dark: more night than not.</summary>
        public bool Dark { get; private set; }
        /// <summary>px to a scene px, as last drawn (0 before the first <see cref="Tick"/>).</summary>
        public float Scale { get; private set; }

        /// <summary>Null when the strip's art is missing.</summary>
        public static FarmStripSky For(VisualElement host, View view = null)
        {
            return Art.Load("FarmStrip", view != null ? "skytall_day" : "sky_day") != null ? new FarmStripSky(host, view) : null;
        }

        FarmStripSky(VisualElement host, View view)
        {
            this.host = host;
            this.view = view;
            Tint = Color.white;
            for (int i = 0; i < 2; i++) sky[i] = Add(null);
            for (int i = 0; i < 2; i++) stars[i] = Add(Art.Load("FarmStrip", "stars_" + i));
            moreStars = new VisualElement[view != null ? MoreStars.GetLength(0) : 0];
            for (int i = 0; i < moreStars.Length; i++) moreStars[i] = Add(Art.Load("FarmStrip", "stars_" + i % 2));
            sunHalo = Add(DayNight.Halo());
            sun = Add(DayNight.Disc());
            moonHalo = Add(DayNight.Halo());
            moon = Add(DayNight.Crescent());
            SceneKit.Tint(sunHalo, new Color(1f, 0.92f, 0.7f, 0.6f));
            SceneKit.Tint(sun, new Color(1f, 0.98f, 0.87f, 1f));
            SceneKit.Tint(moonHalo, new Color(0.78f, 0.84f, 1f, 0.3f));
            SceneKit.Tint(moon, new Color(0.9f, 0.91f, 0.95f, 1f));
            if (view != null)
                for (int i = 0; i < 2; i++)
                {
                    highShade[i] = Add(Art.Load("FarmStrip", "clouds_shade"));
                    highLight[i] = Add(Art.Load("FarmStrip", "clouds_light"));
                }
            for (int i = 0; i < 2; i++) // two copies end to end, so the strip wraps
            {
                shade[i] = Add(Art.Load("FarmStrip", "clouds_shade"));
                light[i] = Add(Art.Load("FarmStrip", "clouds_light"));
            }
            if (view != null && view.Birds)
            {
                birds = new AnimSprite(0, "backdrop-fx");
                birds.Play(Clip.LoadGrid("MenuScene", "birds", BirdFrames, BirdFrames), BirdFps, true);
                host.Add(birds);
            }
            ground = Ui.Div("living-look");
            ground.pickingMode = PickingMode.Ignore;
            host.Add(ground);
            if (view != null && view.Rays) for (int i = 0; i < 2; i++) rays[i] = Add(Art.Load("MenuScene", "rays_" + i));
            if (view == null) ShowLand("farmstrip");
        }

        /// <summary>Whether a place has its land drawn.</summary>
        public static bool HasLand(string id) { return Resources.Load<TextAsset>("Art/BackdropFx/" + id + "_living_day") != null; }

        /// <summary>The place shown: "farmstrip" (your plots) or "farmstrip_&lt;chore or tree&gt;", made the first time it shows.
        /// One without art leaves the land as it is.</summary>
        public void ShowLand(string id)
        {
            if (id == landId) return;
            KeyValuePair<VisualElement, LivingLooks> next, old;
            if (!lands.TryGetValue(id, out next))
            {
                var e = Ui.Div("living-look");
                e.pickingMode = PickingMode.Ignore;
                lands[id] = next = new KeyValuePair<VisualElement, LivingLooks>(e, LivingLooks.For(e, id, view != null ? view.Suffix : "", view != null));
                if (next.Value != null) ground.Add(e);
            }
            if (next.Value == null) return;
            if (landId != null && lands.TryGetValue(landId, out old)) Ui.Show(old.Key, false);
            Ui.Show(next.Key, true);
            landId = id;
            land = next.Value;
        }

        /// <summary>A boat under way: the shore slides past by this many scene px more.</summary>
        public void Sail(float px) { sailed = (sailed + px) % SailWrap; }

        VisualElement Add(Texture2D tex)
        {
            var e = Ui.Div("backdrop-fx");
            e.pickingMode = PickingMode.Ignore;
            if (tex != null) e.style.backgroundImage = new StyleBackground(tex);
            host.Add(e);
            return e;
        }

        public void Tick(float dt)
        {
            if (view != null && Settings.ReduceMotion) dt = 0f; // clouds, birds and rays stand still; the hour still passes
            float s, ox, oy;
            if (view == null) { if (!SceneKit.Fit(host, SceneW, SceneH, out s, out ox, out oy)) return; }
            else if (!FitView(out s, out ox, out oy)) return;
            Scale = s;
            time += Mathf.Min(dt, 0.25f);
            int a, b;
            float t, hour = DayLight.LookNow(out a, out b, out t);
            t = Mathf.Round(t * 32f) / 32f;
            int over = view != null ? TallSky : 0; // rows of sky above the strip's
            for (int i = 0; i < 2; i++)
            {
                int look = i == 0 ? a : b;
                if (skyLook[i] != look)
                {
                    skyLook[i] = look;
                    sky[i].style.backgroundImage = new StyleBackground(Art.Load("FarmStrip", (view != null ? "skytall_" : "sky_") + Looks[look]));
                }
                Place(sky[i], ox, oy - over * s, SceneW * s, (SceneH + over) * s);
                SceneKit.Opacity(stars[i], Twinkle(a, b, t, i));
                Place(stars[i], ox, oy, SceneW * s, SceneH * s);
            }
            SceneKit.Opacity(sky[1], a == b ? 0f : t); // the next look fades in over this one
            for (int i = 0; i < moreStars.Length; i++)
            {
                SceneKit.Opacity(moreStars[i], Twinkle(a, b, t, i % 2));
                Place(moreStars[i], ox + MoreStars[i, 0] * s, oy - MoreStars[i, 1] * s, SceneW * s, SceneH * s);
            }
            var tints = landId == Workshop || landId == Fletchery || landId == Kitchen ? IndoorTints : landId == Forge ? ForgeTints : landId == Library ? LibraryTints : Tints;
            Tint = Color.Lerp(tints[a], tints[b], t);
            FireGlow = Mathf.Lerp(Fires[a], Fires[b], t);
            Dark = Mathf.Lerp(DayLight.Stars[a], DayLight.Stars[b], t) > 0.5f;
            Color night;
            if (landId != null && Nights.TryGetValue(landId, out night)) { Tint = night; FireGlow = 1f; Dark = true; }

            // The arcs span what the strip shows, so a phone sees them too.
            float shownW = Mathf.Min(SceneW, host.resolvedStyle.width / s), left = ox + (SceneW - shownW) / 2f * s;
            if (view != null) { left += shownW * view.SetsAt * s; shownW *= 1f - view.SetsAt; }
            Arc(sun, sunHalo, hour, DayLight.SunUp, DayLight.SunDown, SunPx, SunHaloPx, shownW, left, oy, s);
            Arc(moon, moonHalo, hour, DayLight.SunDown, DayLight.SunUp + 24f, MoonPx, MoonHaloPx, shownW, left, oy, s);
            if (rays[0] != null) ShineRays(a, b, t, s);
            if (birds != null) FlyBirds(dt, a, b, t, s, oy);

            var lit = Color.Lerp(CloudLight[a], CloudLight[b], t);
            var dark = Color.Lerp(CloudShade[a], CloudShade[b], t);
            float drift = Mathf.Floor(time * CloudSpeed * s) % (SceneW * s);
            float cloudY = oy - (view != null ? view.Clouds * s : 0f);
            for (int i = 0; i < 2; i++)
            {
                float x = ox - drift + i * SceneW * s;
                SceneKit.Tint(light[i], lit);
                SceneKit.Tint(shade[i], dark);
                Place(light[i], x, cloudY, SceneW * s, SceneH * s);
                Place(shade[i], x, cloudY, SceneW * s, SceneH * s);
            }
            if (view != null) HighClouds(lit, dark, s, ox, oy);
            if (land == null) return;
            land.Sailed = sailed;
            land.Tick(dt);
        }

        float Twinkle(int a, int b, float t, int sheet)
        {
            return Mathf.Lerp(DayLight.Stars[a], DayLight.Stars[b], t) * (0.7f + 0.3f * Mathf.Sin(time * 1.3f + sheet * 3f));
        }

        /// <summary>A taller view: at least its rows show, its width is covered, and the land lies along the bottom.
        /// offX and offY are where the strip's own 960x72 lies.</summary>
        bool FitView(out float s, out float ox, out float oy)
        {
            float w = host.resolvedStyle.width, h = host.resolvedStyle.height;
            s = ox = oy = 0f;
            if (float.IsNaN(w) || float.IsNaN(h) || w <= 0 || h <= 0) return false;
            s = Mathf.Max(w / view.LandW, h / view.Rows);
            ox = (w - SceneW * s) / 2f;
            oy = h - (view.LandH - view.SkyTop) * s;
            SceneKit.Size(ground, w, view.LandH * s); // its loops fit themselves to it, at this same scale
            SceneKit.Move(ground, 0f, h - view.LandH * s);
            return true;
        }

        /// <summary>The far clouds: the same sheets higher up, half a screen on, fainter and slower.</summary>
        void HighClouds(Color lit, Color dark, float s, float ox, float oy)
        {
            float drift = Mathf.Floor(time * CloudSpeed * 0.5f * s + SceneW * 0.45f * s) % (SceneW * s);
            for (int i = 0; i < 2; i++)
            {
                float x = ox - drift + i * SceneW * s, y = oy - view.HighClouds * s;
                SceneKit.Tint(highLight[i], lit);
                SceneKit.Tint(highShade[i], dark);
                SceneKit.Opacity(highLight[i], HighCloudShare);
                SceneKit.Opacity(highShade[i], HighCloudShare);
                Place(highLight[i], x, y, SceneW * s, SceneH * s);
                Place(highShade[i], x, y, SceneW * s, SceneH * s);
            }
        }

        /// <summary>Two fans of light from the sun or moon, each fading in as the other goes; none under a roof.</summary>
        void ShineRays(int a, int b, float t, float s)
        {
            var tint = Color.Lerp(RayTints[a], RayTints[b], t);
            float strong = Roofed ? 0f : Mathf.Lerp(RayStrength[a], RayStrength[b], t) * orbUp;
            float swing = 0.5f + 0.5f * Mathf.Sin(time * 0.35f);
            for (int i = 0; i < 2; i++)
            {
                SceneKit.Tint(rays[i], tint);
                SceneKit.Opacity(rays[i], strong * (0.25f + 0.75f * (i == 0 ? swing : 1f - swing)));
                Place(rays[i], orbX - RayW / 2f * s, orbY - RayUp * s, RayW * s, RayH * s);
            }
        }

        void FlyBirds(float dt, int a, int b, float t, float s, float oy)
        {
            bool flying = !Roofed && !Dark;
            Ui.Show(birds, flying);
            if (!flying) return;
            birds.Tick(dt);
            SceneKit.Tint(birds, Color.Lerp(BirdTints[a], BirdTints[b], t));
            float w = host.resolvedStyle.width / s + BirdW;
            Place(birds, (Mathf.Floor((w * 0.6f + time * BirdSpeed) % w) - BirdW) * s, oy - (view.Climb * 0.6f - 2f * Mathf.Round(Mathf.Sin(time * 0.3f))) * s, BirdW * s, BirdH * s);
        }

        static void Place(VisualElement e, float x, float y, float w, float h)
        {
            SceneKit.Size(e, w, h);
            SceneKit.Move(e, x, y);
        }

        // Where the sun or moon was last drawn, for its rays, which fade out as it nears the horizon (they take turns up there).
        float orbX, orbY, orbUp;

        void Arc(VisualElement disc, VisualElement halo, float hour, float up, float down, int px, int haloPx,
            float shownW, float left, float top, float s)
        {
            float x, y;
            int climb = view != null ? view.Climb : 0;
            bool visible = DayLight.OrbAt(hour, up, down, shownW, Horizon + climb, out x, out y, view != null ? shownW * 0.12f : 40f);
            y -= climb;
            SceneKit.Opacity(disc, visible ? 1f : 0f);
            SceneKit.Opacity(halo, visible ? 1f : 0f);
            if (!visible) return;
            y -= 4f; // OrbAt peaks 18 px down; the strip's sky is only 30 tall
            orbX = left + x * s;
            orbY = top + y * s;
            orbUp = Mathf.Clamp01((Horizon - y) / 10f);
            Place(disc, left + (x - px / 2) * s, top + (y - px / 2) * s, px * s, px * s);
            Place(halo, left + (x - haloPx / 2f) * s, top + (y - haloPx / 2f) * s, haloPx * s, haloPx * s);
        }
    }
}
