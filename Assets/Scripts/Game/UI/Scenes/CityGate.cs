using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The launch screen's backdrop: the city's gate from the road outside, at the hour. The game's own sky (<see cref="FarmStripSky"/>)
    /// goes on behind the towers and the castle; the gate over it, two burning braziers and two guards are drawn by ArtGen
    /// city_gate.py. One pixel grid for all of it: 5 px lying (the middle of a scene 480 wide), 3 px on an upright phone, which has a
    /// taller gate of its own. <see cref="Transitions"/> ticks it while the launch screen is up, then drops it.
    /// </summary>
    public sealed class CityGate
    {
        // Scene px from the middle and from the top, in step with city_gate.py PLACES (wide, upright).
        static readonly int[] W = { 480, 160 }, H = { 180, 290 }, Floor = { 150, 225 }, Brazier = { 80, 65 };
        /// <summary>Where the guards stand, and how far down the road from the gate's foot.</summary>
        static readonly int[] GuardAt = { 106, 40 }, GuardDown = { 9, 12 };
        const int Frame = 48, FrameFeet = 46; // a guard's frame, and the row their soles are on
        const int FlameUp = 32, GlowPx = 96;  // a flame's middle over the gate's foot, and its glow
        const float GuardFps = 1.6f;
        const int MaxSink = 40;               // on a short upright screen the road may go this far below the edge, so the arch stays in view

        readonly VisualElement root, scene;
        readonly VisualElement[] burning = new VisualElement[2], glows = new VisualElement[2];
        readonly BackdropFx[] fires = new BackdropFx[2];
        readonly AnimSprite[] guards = new AnimSprite[2];
        readonly FarmStripSky sky;
        readonly int tall; // 1: upright
        float time, sunk = -1f;

        /// <summary>For the layout as it is now: a turned screen needs a new one. The art missing: nothing shows but the root's colour.</summary>
        public CityGate(VisualElement root)
        {
            this.root = root;
            tall = UiRoot.Portrait ? 1 : 0;
            string suffix = tall == 1 ? "_portrait" : "";
            root.Clear();
            scene = Add("living-look");
            var land = Add("living-look");
            sky = FarmStripSky.For(land, tall == 1
                ? new FarmStripSky.View { LandW = 160, LandH = 290, Rows = 1000, SkyTop = 51, Climb = 60, SetsAt = 0.5f, Clouds = 16, HighClouds = 48, Suffix = suffix }
                : new FarmStripSky.View { LandW = 480, LandH = 180, Rows = 180, SkyTop = 36, Climb = 28, SetsAt = 0.6f, Clouds = 16, HighClouds = 36 });
            if (sky == null) return;
            sky.ShowLand("citygate");
            var guard = Clip.Load("npc_guard_idle");
            for (int i = 0; i < 2; i++)
            {
                glows[i] = Add("backdrop-fx");
                glows[i].AddToClassList("gate-glow");
                burning[i] = Add("backdrop-fx");
                fires[i] = BackdropFx.For(burning[i], "citygate_fire" + i + suffix);
                guards[i] = new AnimSprite(0, "backdrop-fx");
                if (guard != null) guards[i].Play(guard, GuardFps, true);
                guards[i].Tick(i * 0.4f / GuardFps); // not breathing as one
                if (i == 0) guards[i].style.scale = new Scale(new Vector2(-1f, 1f)); // they face the road between them
                scene.Add(guards[i]);
            }
        }

        VisualElement Add(string look)
        {
            var e = Ui.Div(look);
            e.pickingMode = PickingMode.Ignore;
            (scene ?? root).Add(e);
            return e;
        }

        /// <summary>Whether it was made for the way the screen is held.</summary>
        public bool Fits { get { return (tall == 1) == UiRoot.Portrait; } }

        public void Tick(float dt)
        {
            if (sky == null) return;
            if (Settings.ReduceMotion) dt = 0f; // a picture of the hour
            time += dt;
            sky.Tick(dt);
            float s = sky.Scale, w = scene.resolvedStyle.width, h = root.resolvedStyle.height;
            if (s <= 0f || float.IsNaN(w) || float.IsNaN(h)) return;
            float sink = tall == 1 ? Mathf.Round(Mathf.Clamp((H[tall] * s - h) / 2f, 0f, MaxSink * s)) : 0f;
            if (sink != sunk) scene.style.bottom = -(sunk = sink);
            float bottom = h + sink, left = (w - W[tall] * s) / 2f, foot = bottom - (H[tall] - Floor[tall]) * s;
            for (int i = 0; i < 2; i++)
            {
                int side = i == 0 ? -1 : 1;
                SceneKit.Size(burning[i], w, H[tall] * s); // its own scene, over the gate's
                SceneKit.Move(burning[i], 0f, bottom - H[tall] * s);
                if (fires[i] != null) fires[i].Tick(dt);
                float mid = left + (W[tall] / 2 + side * Brazier[tall]) * s;
                SceneKit.Size(glows[i], GlowPx * s, GlowPx * s);
                SceneKit.Move(glows[i], mid - GlowPx / 2f * s, foot - (FlameUp + GlowPx / 2f) * s);
                SceneKit.Opacity(glows[i], (0.35f + 0.5f * sky.FireGlow) * (0.86f + 0.14f * Mathf.Sin(time * 9f + i * 2f) * Mathf.Sin(time * 5.3f + i)));
                guards[i].Tick(dt);
                SceneKit.Tint(guards[i], sky.Tint);
                SceneKit.Size(guards[i], Frame * s, Frame * s);
                SceneKit.Move(guards[i], left + (W[tall] / 2 + side * GuardAt[tall] - Frame / 2) * s, foot + (GuardDown[tall] - FrameFeet) * s);
            }
        }
    }
}
