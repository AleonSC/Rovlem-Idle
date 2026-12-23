using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The mine behind Mining's crew (<see cref="WorkScene"/>; Tools/ArtGen art/mine_strip.py, mockups/mining-strip), in
    /// layers: a still per rock with its ore in the wall, its glow breathing in and out if the ore shines
    /// ("&lt;rock&gt;_glow"), each lantern's light flickering over the wall, then what moves in every mine
    /// (<see cref="BackdropFx"/> "minestrip": lanterns, side tunnels, drips, dust, the ore cart) and the glints on this
    /// rock's ore ("minestrip_&lt;rock&gt;"). Underground: no day and night. Scene px are the miners' own (2x), 960x72,
    /// centred. Display only, on UI time.
    /// A quest step's rock can lie in the open instead (<see cref="Open"/>; quest_strip.py): its own still and loops, and none of the mine's.
    /// </summary>
    public sealed class MineStrip
    {
        const int SceneW = 960, SceneH = 72, LampY = 22, LampPx = 156; // mine_strip.py W, H, LAMP_Y + 5, 2 * LAMP_R
        const float BreathSeconds = 4f, FlickerMean = 0.16f;

        /// <summary>The light on the crew and their rocks: the mine's lanterns, or the place's own.</summary>
        public Color Tint { get { return open ? Open[rock] : Lanterns; } }
        static readonly Color Lanterns = new Color(246 / 255f, 228 / 255f, 210 / 255f, 1f);
        /// <summary>Rocks that don't lie in the mine, and the light where they do.</summary>
        static readonly Dictionary<string, Color> Open = new Dictionary<string, Color> { { "quest_mine_starstone", new Color(222 / 255f, 210 / 255f, 250 / 255f, 1f) } };

        /// <summary>At most this many rows show, from the floor up (the title screen's view is taller than the wall; its roof is
        /// "minestrip"'s own "roof" line, or the open rock's).</summary>
        public int Rows;
        /// <summary>px to a scene px, as last drawn (0 before the first <see cref="Tick"/>).</summary>
        public float Scale { get; private set; }
        readonly VisualElement outer, host, still, glow, under, works; // under: the lamps' light; works: what moves in the mine
        readonly VisualElement[] lamps;
        readonly BackdropFx moving;
        readonly Dictionary<string, KeyValuePair<VisualElement, BackdropFx>> glints = new Dictionary<string, KeyValuePair<VisualElement, BackdropFx>>();
        KeyValuePair<VisualElement, BackdropFx> shown;
        string rock;
        bool shines, open;
        /// <summary>The rock shown lies under the open sky.</summary>
        public bool Outdoors { get { return open; } }
        float time;

        /// <summary>Null when the strip's art is missing.</summary>
        public static MineStrip For(VisualElement host, int rows = SceneH)
        {
            return Art.Load("MineStrip", "lamp") != null ? new MineStrip(host, rows) : null;
        }

        /// <summary>Whether a rock has its wall drawn.</summary>
        public static bool Has(string rockId) { return Art.Load("MineStrip", rockId) != null; }

        MineStrip(VisualElement outer, int rows)
        {
            // Along the bottom of what's shown, 72 rows high: everything in it fits itself to that.
            host = Ui.Div("living-look");
            host.pickingMode = PickingMode.Ignore;
            outer.Add(host);
            this.outer = outer;
            Rows = rows;
            still = Add("backdrop-fx");
            glow = Add("backdrop-fx");
            under = Add("living-look");
            works = Add("living-look");
            moving = BackdropFx.For(works, "minestrip", rows > SceneH);
            lamps = new VisualElement[moving != null ? moving.Lamps.Count : 0];
            for (int i = 0; i < lamps.Length; i++)
            {
                lamps[i] = Ui.Div("mine-lamp");
                lamps[i].pickingMode = PickingMode.Ignore;
                lamps[i].style.backgroundImage = new StyleBackground(Art.Load("MineStrip", "lamp"));
                under.Add(lamps[i]);
            }
        }

        VisualElement Add(string cls)
        {
            var e = Ui.Div(cls);
            e.pickingMode = PickingMode.Ignore;
            host.Add(e);
            return e;
        }

        /// <summary>The rock being mined: its ore in the wall. One without art leaves the wall as it is.</summary>
        public void Show(string rockId)
        {
            if (rockId == rock) return;
            var tex = Art.Load("MineStrip", rockId);
            if (tex == null) return;
            rock = rockId;
            open = Open.ContainsKey(rockId);
            Ui.Show(under, !open);
            Ui.Show(works, !open);
            still.style.backgroundImage = new StyleBackground(tex);
            var bright = Art.Load("MineStrip", rockId + "_glow");
            shines = bright != null;
            glow.style.backgroundImage = shines ? new StyleBackground(bright) : new StyleBackground(StyleKeyword.None);
            if (shown.Key != null) Ui.Show(shown.Key, false);
            if (!glints.TryGetValue(rockId, out shown))
            {
                var e = Add("living-look");
                glints[rockId] = shown = new KeyValuePair<VisualElement, BackdropFx>(e, BackdropFx.For(e, "minestrip_" + rockId, open && Rows > SceneH));
            }
            Ui.Show(shown.Key, true);
        }

        public void Tick(float dt)
        {
            float s, ox, oy;
            if (!SceneKit.Fit(outer, SceneW, Rows, out s, out ox, out oy)) return;
            Scale = s;
            if (Rows > SceneH)
            {
                SceneKit.Size(host, outer.resolvedStyle.width, SceneH * s);
                SceneKit.Move(host, 0f, outer.resolvedStyle.height - SceneH * s);
                oy = 0f;
            }
            time += Mathf.Min(dt, 0.25f);
            Place(still, ox, oy, SceneW * s, SceneH * s);
            Place(glow, ox, oy, SceneW * s, SceneH * s);
            SceneKit.Opacity(glow, shines ? 0.5f - 0.5f * Mathf.Cos(time / BreathSeconds * 2f * Mathf.PI) : 0f);
            if (shown.Value != null) shown.Value.Tick(dt);
            if (open) return;
            for (int i = 0; i < lamps.Length; i++)
            {
                // Each lantern flickers on its own beat, in step with nothing else.
                float a = FlickerMean + 0.07f * Mathf.Sin(time * 6.3f + i * 2.3f) + 0.05f * Mathf.Sin(time * 15.1f + i * 4.1f);
                SceneKit.Opacity(lamps[i], a);
                Place(lamps[i], ox + (moving.Lamps[i] - LampPx / 2) * s, oy + (LampY - LampPx / 2) * s, LampPx * s, LampPx * s);
            }
            if (moving != null) moving.Tick(dt);
        }

        static void Place(VisualElement e, float x, float y, float w, float h)
        {
            SceneKit.Size(e, w, h);
            SceneKit.Move(e, x, y);
        }
    }
}
