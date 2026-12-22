using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The backdrop of Farming's plot strip (<see cref="FarmScene"/>; Tools/ArtGen art/farm_strip.py) and of its chores
    /// and of Woodcutting, Fishing, Foraging, Thieving, Crafting, Smithing, Fletching, Sailing and Devotion (<see cref="WorkScene"/>, each at its own place, Crafting's and Fletching's all in one workshop, Smithing's in one forge, Devotion's a shrine per god: art/farm_chores.py, wood_strip.py, fish_strip.py, forage_strip.py, thief_strip.py, craft_strip.py, fletch_strip.py, forge_strip.py, sail_strip.py, shrine_strip.py,
    /// <see cref="ShowLand"/>): the sky at the two
    /// looks the hour falls between, stars, the sun and moon on their arcs, clouds drifting across for ever, and the
    /// lit land over them (<see cref="LivingLooks"/> "farmstrip": sails, wheat and chimney smoke moving). It follows
    /// <see cref="DayLight"/> like every scene; day and night off: noon. Scene px are the plots' own (2x), 960x72, centred.
    /// Display only, on UI time.
    /// </summary>
    public sealed class FarmStripSky
    {
        const int SceneW = 960, SceneH = 72, Horizon = 30, SunPx = 11, SunHaloPx = 72, MoonPx = 9, MoonHaloPx = 44;
        const float CloudSpeed = 1.6f; // scene px a second
        static readonly string[] Looks = { "night", "dawn", "day", "dusk" }; // DayLight.Night .. Dusk
        // Per look: the clouds' lit part and undersides, and the light on the plots, the farmhands and you.
        static readonly Color[] CloudLight = { Rgb(74, 90, 136), Rgb(255, 226, 210), Rgb(255, 255, 250), Rgb(255, 190, 150) };
        static readonly Color[] CloudShade = { Rgb(44, 56, 98), Rgb(222, 160, 176), Rgb(196, 222, 236), Rgb(176, 84, 134) };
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

        /// <summary>Per look, how far a fire lights up what's round it (<see cref="FireGlow"/>).</summary>
        static readonly float[] Fires = { 1f, 0.5f, 0.3f, 0.7f };

        readonly VisualElement host;
        readonly VisualElement[] sky = new VisualElement[2], stars = new VisualElement[2], light = new VisualElement[2], shade = new VisualElement[2];
        readonly VisualElement sun, sunHalo, moon, moonHalo;
        readonly VisualElement ground;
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

        /// <summary>Null when the strip's art is missing.</summary>
        public static FarmStripSky For(VisualElement host)
        {
            return Art.Load("FarmStrip", "sky_day") != null ? new FarmStripSky(host) : null;
        }

        FarmStripSky(VisualElement host)
        {
            this.host = host;
            Tint = Color.white;
            for (int i = 0; i < 2; i++) sky[i] = Add(null);
            for (int i = 0; i < 2; i++) stars[i] = Add(Art.Load("FarmStrip", "stars_" + i));
            sunHalo = Add(DayNight.Halo());
            sun = Add(DayNight.Disc());
            moonHalo = Add(DayNight.Halo());
            moon = Add(DayNight.Crescent());
            SceneKit.Tint(sunHalo, new Color(1f, 0.92f, 0.7f, 0.6f));
            SceneKit.Tint(sun, new Color(1f, 0.98f, 0.87f, 1f));
            SceneKit.Tint(moonHalo, new Color(0.78f, 0.84f, 1f, 0.3f));
            SceneKit.Tint(moon, new Color(0.9f, 0.91f, 0.95f, 1f));
            for (int i = 0; i < 2; i++) // two copies end to end, so the strip wraps
            {
                shade[i] = Add(Art.Load("FarmStrip", "clouds_shade"));
                light[i] = Add(Art.Load("FarmStrip", "clouds_light"));
            }
            ground = Ui.Div("living-look");
            ground.pickingMode = PickingMode.Ignore;
            host.Add(ground);
            ShowLand("farmstrip");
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
                lands[id] = next = new KeyValuePair<VisualElement, LivingLooks>(e, LivingLooks.For(e, id));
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
            float s, ox, oy;
            if (!SceneKit.Fit(host, SceneW, SceneH, out s, out ox, out oy)) return;
            time += Mathf.Min(dt, 0.25f);
            int a, b;
            float t, hour = DayLight.LookNow(out a, out b, out t);
            t = Mathf.Round(t * 32f) / 32f;
            for (int i = 0; i < 2; i++)
            {
                int look = i == 0 ? a : b;
                if (skyLook[i] != look)
                {
                    skyLook[i] = look;
                    sky[i].style.backgroundImage = new StyleBackground(Art.Load("FarmStrip", "sky_" + Looks[look]));
                }
                Place(sky[i], ox, oy, SceneW * s, SceneH * s);
                float night = Mathf.Lerp(DayLight.Stars[a], DayLight.Stars[b], t);
                SceneKit.Opacity(stars[i], night * (0.7f + 0.3f * Mathf.Sin(time * 1.3f + i * 3f)));
                Place(stars[i], ox, oy, SceneW * s, SceneH * s);
            }
            SceneKit.Opacity(sky[1], a == b ? 0f : t); // the next look fades in over this one
            var tints = landId == Workshop || landId == Fletchery || landId == Kitchen ? IndoorTints : landId == Forge ? ForgeTints : landId == Library ? LibraryTints : Tints;
            Tint = Color.Lerp(tints[a], tints[b], t);
            FireGlow = Mathf.Lerp(Fires[a], Fires[b], t);

            // The arcs span what the strip shows, so a phone sees them too.
            float shownW = Mathf.Min(SceneW, host.resolvedStyle.width / s), left = ox + (SceneW - shownW) / 2f * s;
            Arc(sun, sunHalo, hour, DayLight.SunUp, DayLight.SunDown, SunPx, SunHaloPx, shownW, left, oy, s);
            Arc(moon, moonHalo, hour, DayLight.SunDown, DayLight.SunUp + 24f, MoonPx, MoonHaloPx, shownW, left, oy, s);

            var lit = Color.Lerp(CloudLight[a], CloudLight[b], t);
            var dark = Color.Lerp(CloudShade[a], CloudShade[b], t);
            float drift = Mathf.Floor(time * CloudSpeed * s) % (SceneW * s);
            for (int i = 0; i < 2; i++)
            {
                float x = ox - drift + i * SceneW * s;
                SceneKit.Tint(light[i], lit);
                SceneKit.Tint(shade[i], dark);
                Place(light[i], x, oy, SceneW * s, SceneH * s);
                Place(shade[i], x, oy, SceneW * s, SceneH * s);
            }
            if (land == null) return;
            land.Sailed = sailed;
            land.Tick(dt);
        }

        static void Place(VisualElement e, float x, float y, float w, float h)
        {
            SceneKit.Size(e, w, h);
            SceneKit.Move(e, x, y);
        }

        static void Arc(VisualElement disc, VisualElement halo, float hour, float up, float down, int px, int haloPx,
            float shownW, float left, float top, float s)
        {
            float x, y;
            bool visible = DayLight.OrbAt(hour, up, down, shownW, Horizon, out x, out y);
            SceneKit.Opacity(disc, visible ? 1f : 0f);
            SceneKit.Opacity(halo, visible ? 1f : 0f);
            if (!visible) return;
            y -= 4f; // OrbAt peaks 18 px down; the strip's sky is only 30 tall
            Place(disc, left + (x - px / 2) * s, top + (y - px / 2) * s, px * s, px * s);
            Place(halo, left + (x - haloPx / 2f) * s, top + (y - haloPx / 2f) * s, haloPx * s, haloPx * s);
        }
    }
}
