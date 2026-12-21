using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Farming's "living light" (Settings.LivingBackdrops; Tools/ArtGen farm_light.py, mockups/farming-detailed): the
    /// farm stays exactly as it is, and while the setting is on these layers light it: the sun's glow and rays round
    /// the sun (tinted for the hour, strongest at dawn and dusk), cloud shadows sliding over the fields, a gust of light
    /// rolling through the wheat with the wind, pools of lamplight round the windows and lantern after dark, pollen
    /// drifting in the sun and two butterflies over the field by day. Off: they all hide (change-only).
    /// </summary>
    public sealed partial class FarmBackdrop
    {
        const int RaysFrames = 12, ShadeTile = 144, MoteCount = 26;
        const float RaysLoop = 4f, ShadeSpeed = 5f; // seconds a loop; px a second
        /// <summary>The sun's light by look (DayLight.Night .. Dusk): its colour and how strong its rays are.</summary>
        static readonly Color[] SunLight = { new Color(1f, 0.9f, 0.7f), new Color(1f, 0.74f, 0.52f), new Color(1f, 0.95f, 0.8f), new Color(1f, 0.62f, 0.36f) };
        static readonly float[] RaysStrength = { 0f, 0.75f, 0.45f, 0.85f };
        static readonly float[] ButterflyX = { 150f, 178f }, ButterflyY = { 104f, 110f };
        static readonly string[] ButterflyPrefix = { "butterfly_0_", "butterfly_1_" };

        Sprite rays, shadeStrip, wheatLight, pools;
        readonly Sprite[] motes = new Sprite[MoteCount], butterflies = new Sprite[2];
        readonly Vector3[] moteSeed = new Vector3[MoteCount];
        float sunX, sunY;
        bool sunUp, livingOn;
        Color lightShown = new Color(0f, 0f, 0f, 0f);

        void AddLivingUnder()
        {
            shadeStrip = Add("shade");
            wheatLight = Add("wheatlight_00");
        }

        void AddLivingOver()
        {
            pools = Add("pools");
            rays = Add("rays_00");
            var r = new System.Random(4);
            for (int i = 0; i < motes.Length; i++)
            {
                motes[i] = Add("mote");
                moteSeed[i] = new Vector3(r.Next(0, SceneW), r.Next(30, SceneH - 14), (float)r.NextDouble() * 6.28f);
            }
            for (int i = 0; i < butterflies.Length; i++) butterflies[i] = Add("butterfly_" + i + "_0");
            foreach (var s in AllLiving()) Opacity(s, 0f);
        }

        System.Collections.Generic.IEnumerable<Sprite> AllLiving()
        {
            yield return shadeStrip; yield return wheatLight; yield return pools; yield return rays;
            foreach (var m in motes) yield return m;
            foreach (var b in butterflies) yield return b;
        }

        /// <summary>Per tick, after the farm's own layers: shows, places and fades the light (nothing while off).</summary>
        void Living()
        {
            bool on = Settings.LivingBackdrops;
            if (on != livingOn)
            {
                livingOn = on;
                if (!on) foreach (var s in AllLiving()) Opacity(s, 0f);
            }
            if (!on) return;
            var c = Color.Lerp(SunLight[lookA], SunLight[lookB], lookT);
            if (c != lightShown)
            {
                lightShown = c;
                rays.El.style.unityBackgroundImageTintColor = c;
                wheatLight.El.style.unityBackgroundImageTintColor = c;
            }
            float strength = Mathf.Lerp(RaysStrength[lookA], RaysStrength[lookB], lookT);
            Show(rays, SceneKit.FrameName("rays_", Frame(RaysLoop, RaysFrames), true));
            if (sunUp) Put(rays, sunX, sunY);
            // Softer near the scene's sides, which fade into the panel (the glow would light the fade).
            Opacity(rays, sunUp ? strength * Ease((Mathf.Min(sunX, SceneW - sunX) - 20f) / 90f) * 0.85f + strength * 0.15f : 0f);
            float sunny = Mathf.Clamp01(dayW + strength * 0.5f);
            // Cloud shadows: the strip slides left a tile and starts again (it repeats every tile, so no jump shows).
            Put(shadeStrip, -((time * ShadeSpeed) % ShadeTile), 0f);
            Opacity(shadeStrip, dayW);
            Show(wheatLight, SceneKit.FrameName("wheatlight_", Frame(WheatLoop, WheatFrames), true));
            Put(wheatLight, 0f, 0f);
            Opacity(wheatLight, sunny * 0.8f);
            Put(pools, 0f, 0f);
            Opacity(pools, lamps * Flicker());
            float day = Mathf.Clamp01((dayW - 0.2f) * 3f);
            for (int i = 0; i < motes.Length; i++)
            {
                var m = moteSeed[i];
                float x = ((m.x + time * 9f * (1 + i % 2)) % SceneW + SceneW) % SceneW;
                float y = m.y + Mathf.Sin(time * (0.4f + (i % 3) * 0.15f) + m.z) * 4f;
                float tw = 0.5f + 0.5f * Mathf.Sin(time * 2.1f + m.z * 3f);
                Put(motes[i], x, y);
                Opacity(motes[i], day * Edge(x) * (tw > 0.45f ? tw : 0f));
            }
            for (int i = 0; i < butterflies.Length; i++)
            {
                float a = time * 1.57f + i * 2.1f;
                float x = ButterflyX[i] + 16f * Mathf.Sin(a), y = ButterflyY[i] + 5f * Mathf.Sin(a * 2f) + 2f * Mathf.Sin(time * 9.4f + i);
                Show(butterflies[i], SceneKit.FrameName(ButterflyPrefix[i], Mathf.FloorToInt(time * 12f + i) % 2));
                Put(butterflies[i], x, y);
                Opacity(butterflies[i], day);
            }
        }
    }
}
