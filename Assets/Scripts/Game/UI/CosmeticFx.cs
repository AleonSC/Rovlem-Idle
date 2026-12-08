using System;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using UnityEngine;
using UnityEngine.UIElements;

namespace Rovlem.Unity.UI
{
    /// <summary>What a cosmetic's <see cref="FxLayer"/> draws. Static USS does the rest of its look.</summary>
    public enum FxKind
    {
        None,
        // Edges (frames and buttons)
        Trail, Comets, Prism, Glow, Flicker, Corners, Marquee, Ripple, Sheen, Tube, Aurora,
        // Text jitter: no drawing, CosmeticFx toggles ".fx-glitch" on the app
        Glitch,
        // Backgrounds (fill the content area, behind the panels)
        Embers, Stars, Grid, HexSweep, Rain,
    }

    /// <summary>
    /// The moving parts of cosmetics. USS can't animate or draw glows, so an equipped cosmetic with an
    /// <see cref="FxKind"/> gets an <see cref="FxLayer"/> (Painter2D, no picking) in every element it styles:
    /// frames in each <c>.card</c>, buttons in each <c>.btn</c>, backgrounds behind <c>.content</c>. Colours come
    /// from USS (<c>.fx-&lt;id&gt;</c> in Rovlem.uss), shapes and motion from here. Appearance previews pin a
    /// layer to one cosmetic with <see cref="Pin"/>. Purely visual: reads the equipped ids, never Game rules.
    /// </summary>
    public sealed class CosmeticFx
    {
        /// <summary>Cosmetic id -> what its layer draws. Cosmetics not listed are USS only.</summary>
        static readonly Dictionary<string, FxKind> kinds = new Dictionary<string, FxKind>
        {
            { "frame_neon_trail", FxKind.Trail }, { "frame_back_glow", FxKind.Glow }, { "frame_twin_comets", FxKind.Comets },
            { "frame_prism", FxKind.Prism }, { "frame_flicker", FxKind.Flicker }, { "frame_circuit", FxKind.Corners },
            { "frame_marquee", FxKind.Marquee }, { "frame_pulse_ring", FxKind.Ripple }, { "frame_scanline", FxKind.Sheen },
            { "frame_double_tube", FxKind.Tube }, { "frame_aurora", FxKind.Aurora }, { "frame_gilded_trail", FxKind.Trail },
            { "button_rune", FxKind.Glow }, { "button_neon_fill", FxKind.Glow },
            { "button_neon_trail", FxKind.Trail }, { "button_glitch", FxKind.Glitch },
            { "button_shine", FxKind.Sheen },
            { "bg_embers", FxKind.Embers }, { "bg_night_sky", FxKind.Stars }, { "bg_synthwave", FxKind.Grid },
            { "bg_hex", FxKind.HexSweep }, { "bg_neon_rain", FxKind.Rain },
        };

        public static FxKind KindOf(string cosmeticId)
        {
            FxKind k;
            return cosmeticId != null && kinds.TryGetValue(cosmeticId, out k) ? k : FxKind.None;
        }

        /// <summary>Seconds for every layer's motion (unscaled: keeps moving while the game is paused).</summary>
        public static float Now { get; private set; }

        /// <summary>Layers on screen (they add and remove themselves as they attach to and leave the panel).</summary>
        internal static readonly List<IFx> Live = new List<IFx>();

        /// <summary>Cosmetic id -> hidden ".fx-probe.fx-&lt;id&gt;" in the app that <see cref="FxText"/> reads its colours
        /// from (inside the app so themes reach them).</summary>
        internal static readonly Dictionary<string, VisualElement> Probes = new Dictionary<string, VisualElement>();

        /// <summary>Static state survives play mode when domain reload is off: start each run clean.</summary>
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetLive() { Live.Clear(); Probes.Clear(); }

        const float ScanEvery = 0.2f;
        /// <summary>Decorative motion repaints at most this often (about 20 fps), not every frame.</summary>
        const float RepaintEvery = 0.05f;
        static readonly CosmeticSlot[] FxSlots = { CosmeticSlot.Frame, CosmeticSlot.Button, CosmeticSlot.Background };
        readonly VisualElement app;
        readonly Dictionary<CosmeticSlot, string> equipped = new Dictionary<CosmeticSlot, string>();
        float nextScan, nextRepaint;
        bool glitchOn;

        public CosmeticFx(VisualElement app)
        {
            this.app = app;
            Probes.Clear();
            foreach (var kv in kinds)
            {
                var probe = new VisualElement { pickingMode = PickingMode.Ignore };
                probe.AddToClassList("fx-probe");
                probe.AddToClassList("fx-" + kv.Key);
                app.Add(probe);
                Probes[kv.Key] = probe;
            }
        }

        /// <summary>A preview: a layer that always draws <paramref name="cosmeticId"/>, whatever is equipped.</summary>
        public static void Pin(VisualElement host, string cosmeticId, bool fill)
        {
            if (KindOf(cosmeticId) == FxKind.None) return;
            if (host is TextElement) { new FxText((TextElement)host, null).SetCosmetic(cosmeticId); return; }
            var layer = new FxLayer(null, fill);
            layer.SetCosmetic(cosmeticId);
            if (fill) host.Insert(0, layer); else host.Add(layer);
        }

        /// <summary>Every frame from UiRoot, after Skin. <paramref name="game"/> null = defaults (profile screen).</summary>
        public void Tick(Game game)
        {
            Now = Time.unscaledTime;
            bool changed = false;
            foreach (var slot in FxSlots)
            {
                var def = game != null ? game.EquippedCosmetic(slot) : null;
                string id = def != null ? def.Id : null;
                string old;
                // Always store the key, even for null (no game yet), so the lookups below can't throw.
                if (!equipped.TryGetValue(slot, out old) || old != id) { equipped[slot] = id; changed = true; }
            }

            if (changed || Now >= nextScan)
            {
                nextScan = Now + ScanEvery;
                Scan(CosmeticSlot.Frame, "card", false);
                Scan(CosmeticSlot.Button, "btn", false);
                Scan(CosmeticSlot.Background, "content", true);
            }

            bool glitch = KindOf(equipped[CosmeticSlot.Button]) == FxKind.Glitch;
            bool repaint = Now >= nextRepaint;
            if (repaint) nextRepaint = Now + RepaintEvery;
            for (int i = Live.Count - 1; i >= 0; i--)
            {
                var layer = Live[i];
                if (layer.Slot != null) layer.SetCosmetic(equipped[layer.Slot.Value]);
                if (layer.Kind == FxKind.Glitch) glitch = true;
                if (repaint && layer.Animated && layer.HostVisible()) layer.MarkDirtyRepaint();
            }
            // Glitch: two short jolts every 3 s.
            float g = Now % 3f;
            bool on = glitch && (g < 0.08f || (g > 0.16f && g < 0.22f));
            if (on != glitchOn) { glitchOn = on; app.EnableInClassList("fx-glitch", on); }
        }

        /// <summary>Give each element of a class a layer following the slot (only while the equipped one moves).</summary>
        void Scan(CosmeticSlot slot, string className, bool fill)
        {
            var kind = KindOf(equipped[slot]);
            if (kind == FxKind.None || kind == FxKind.Glitch) return;
            app.Query(className: className).ForEach(host =>
            {
                var text = host as TextElement;
                if (text != null)
                {
                    if (FxText.Of(text) == null) new FxText(text, slot).SetCosmetic(equipped[slot]);
                    return;
                }
                FxLayer mine = null;
                foreach (var child in host.Children())
                {
                    var l = child as FxLayer;
                    if (l != null && l.Slot == slot) { mine = l; break; }
                }
                if (mine == null)
                {
                    mine = new FxLayer(slot, fill);
                    mine.SetCosmetic(equipped[slot]);
                    if (fill) host.Insert(0, mine); else host.Add(mine);
                }
                else if (fill && host.IndexOf(mine) != 0) { mine.SendToBack(); }
                else if (!fill && host.IndexOf(mine) != host.childCount - 1) mine.BringToFront();
            });
        }
    }

    /// <summary>Something on screen drawing a cosmetic's motion: an <see cref="FxLayer"/> or an <see cref="FxText"/>.</summary>
    public interface IFx
    {
        /// <summary>The slot it follows, or null when pinned to one cosmetic (a preview).</summary>
        CosmeticSlot? Slot { get; }
        FxKind Kind { get; }
        bool Animated { get; }
        void SetCosmetic(string id);
        void MarkDirtyRepaint();
        /// <summary>False when nobody can see it, so its repaint can be skipped.</summary>
        bool HostVisible();
    }

    /// <summary>
    /// A cosmetic's moving drawing on a text element (a button or label), painted from the element's own
    /// generateVisualContent, over its text like a layer would be. It can't be an <see cref="FxLayer"/> child:
    /// UI Toolkit stops measuring a text element's text once it has children, so the element shrinks to its
    /// padding and the text wraps a letter per line. Colours come from <see cref="CosmeticFx.Probes"/>.
    /// </summary>
    public sealed class FxText : IFx
    {
        static readonly ConditionalWeakTable<TextElement, FxText> on = new ConditionalWeakTable<TextElement, FxText>();
        readonly TextElement host;
        string cosmeticId;
        public CosmeticSlot? Slot { get; private set; }
        public FxKind Kind { get; private set; }
        public bool Animated { get { return Kind != FxKind.None && Kind != FxKind.Glitch; } }

        public static FxText Of(TextElement host)
        {
            FxText f;
            return on.TryGetValue(host, out f) ? f : null;
        }

        public FxText(TextElement host, CosmeticSlot? slot)
        {
            this.host = host;
            Slot = slot;
            on.Add(host, this);
            host.generateVisualContent += Draw;
            host.RegisterCallback<AttachToPanelEvent>(e => { if (!CosmeticFx.Live.Contains(this)) CosmeticFx.Live.Add(this); });
            host.RegisterCallback<DetachFromPanelEvent>(e => CosmeticFx.Live.Remove(this));
            if (host.panel != null && !CosmeticFx.Live.Contains(this)) CosmeticFx.Live.Add(this);
        }

        public void SetCosmetic(string id)
        {
            if (id == cosmeticId) return;
            cosmeticId = id;
            Kind = CosmeticFx.KindOf(id);
            host.MarkDirtyRepaint();
        }

        public void MarkDirtyRepaint() { host.MarkDirtyRepaint(); }
        public bool HostVisible() { return FxLayer.Visible(host); }

        void Draw(MeshGenerationContext ctx)
        {
            VisualElement probe;
            if (!Animated || !CosmeticFx.Probes.TryGetValue(cosmeticId, out probe) || probe.panel == null) return;
            var box = new Rect(0f, 0f, host.layout.width, host.layout.height);
            if (box.width < 4 || box.height < 4) return;
            var c = probe.resolvedStyle;
            FxLayer.Paint(ctx.painter2D, Kind, box, host.resolvedStyle.borderTopLeftRadius,
                Mathf.Max(1f, host.resolvedStyle.borderLeftWidth), c.color, c.borderLeftColor, c.borderRightColor, CosmeticFx.Now);
        }
    }

    /// <summary>
    /// One cosmetic's moving drawing over (edges) or behind (backgrounds) its host. Draws in the host's box, read
    /// from world bounds, so it lines up whatever the host's border and padding. Not for text elements: see
    /// <see cref="FxText"/>.
    /// </summary>
    public sealed class FxLayer : VisualElement, IFx
    {
        /// <summary>The slot it follows, or null when pinned to one cosmetic (a preview).</summary>
        public CosmeticSlot? Slot { get; private set; }
        public FxKind Kind { get; private set; }
        public bool Animated { get { return Kind != FxKind.None && Kind != FxKind.Glitch; } }
        string cosmeticId;
        static readonly List<Vector2> pts = new List<Vector2>();
        static readonly List<float> cum = new List<float>();
        static readonly Vector2[] cornerCentres = new Vector2[4];
        static readonly float[] CornerStart = { -90f, 0f, 90f, 180f };

        public FxLayer(CosmeticSlot? slot, bool fill)
        {
            Slot = slot;
            pickingMode = PickingMode.Ignore;
            AddToClassList("fx-layer");
            if (fill) AddToClassList("fx-fill");
            generateVisualContent += Draw;
            RegisterCallback<AttachToPanelEvent>(e => { if (!CosmeticFx.Live.Contains(this)) CosmeticFx.Live.Add(this); });
            RegisterCallback<DetachFromPanelEvent>(e => CosmeticFx.Live.Remove(this));
        }

        /// <summary>
        /// False when nobody can see the host: detached, hidden (display none, itself or an ancestor), too small to
        /// draw in, or scrolled out of a carousel / off the panel. Such layers skip their repaint.
        /// </summary>
        public bool HostVisible() { return panel != null && Visible(parent); }

        /// <summary>Whether <paramref name="host"/> is on a panel, shown, big enough, and not clipped away.</summary>
        public static bool Visible(VisualElement host)
        {
            if (host == null || host.panel == null) return false;
            var b = host.worldBound;
            if (float.IsNaN(b.width) || float.IsNaN(b.height) || b.width < 4 || b.height < 4) return false;
            float x0 = b.x, y0 = b.y, x1 = b.x + b.width, y1 = b.y + b.height;
            for (var e = host; e != null; e = e.parent)
            {
                if (e.resolvedStyle.display == DisplayStyle.None) return false;
                if (e is Carousel || e.parent == null)
                {
                    // A carousel clips its list; the root is the panel's visible area.
                    var clip = e.worldBound;
                    x0 = Mathf.Max(x0, clip.x);
                    y0 = Mathf.Max(y0, clip.y);
                    x1 = Mathf.Min(x1, clip.x + clip.width);
                    y1 = Mathf.Min(y1, clip.y + clip.height);
                    if (x1 <= x0 || y1 <= y0) return false;
                }
            }
            return true;
        }

        public void SetCosmetic(string id)
        {
            if (id == cosmeticId) return;
            if (cosmeticId != null) RemoveFromClassList("fx-" + cosmeticId);
            cosmeticId = id;
            if (id != null) AddToClassList("fx-" + id);
            Kind = CosmeticFx.KindOf(id);
            MarkDirtyRepaint();
        }

        // ---------------------------------------------------------------- drawing

        void Draw(MeshGenerationContext ctx)
        {
            if (Kind == FxKind.None || Kind == FxKind.Glitch || parent == null) return;
            var p = ctx.painter2D;
            float t = CosmeticFx.Now;
            Color a = resolvedStyle.color, b = resolvedStyle.borderLeftColor, c = resolvedStyle.borderRightColor;
            var hb = parent.worldBound;
            var lb = worldBound;
            var box = new Rect(hb.x - lb.x, hb.y - lb.y, hb.width, hb.height);
            if (box.width < 4 || box.height < 4) return;
            Paint(p, Kind, box, parent.resolvedStyle.borderTopLeftRadius, Mathf.Max(1f, parent.resolvedStyle.borderLeftWidth), a, b, c, t);
        }

        /// <summary>Draw <paramref name="kind"/> in <paramref name="box"/> (local space) with corner radius
        /// <paramref name="r"/>, border width <paramref name="bw"/> and colours a, b, c.</summary>
        internal static void Paint(Painter2D p, FxKind kind, Rect box, float r, float bw, Color a, Color b, Color c, float t)
        {
            switch (kind)
            {
                case FxKind.Trail: Comet(p, box, r, bw, t * 0.33f, a, b); break;
                case FxKind.Comets:
                    Comet(p, box, r, bw, t * 0.42f, a, a);
                    Comet(p, box, r, bw, t * 0.42f + 0.5f, b, b);
                    break;
                case FxKind.Prism: Prism(p, box, r, bw, t); break;
                case FxKind.Glow: Glow(p, box, r, a, 0.6f + 0.4f * Mathf.Sin(t * 2.4f)); break;
                case FxKind.Flicker:
                {
                    float f = FlickerLevel(t);
                    Ring(p, box, r, bw * 0.5f, Theme.With(a, f), 2f);
                    Glow(p, box, r, a, f);
                    break;
                }
                case FxKind.Corners: Corners(p, box, a, 3f + 2f * Mathf.Sin(t * 2.6f)); break;
                case FxKind.Marquee: Marquee(p, box, r, bw, t, a); break;
                case FxKind.Ripple:
                    for (int k = 0; k < 2; k++)
                    {
                        float ph = (t / 2.2f + k * 0.5f) % 1f;
                        Ring(p, box, r, 2f + ph * 12f, Theme.With(a, (1f - ph) * 0.8f), 2f);
                    }
                    break;
                case FxKind.Sheen: Sheen(p, box, a, t); break;
                case FxKind.Tube:
                {
                    float hum = 0.85f + 0.15f * Mathf.Sin(t * 7f);
                    Ring(p, box, r, bw + 4f, Theme.With(b, hum), 2f);
                    Ring(p, box, r, bw + 4f, Theme.With(b, 0.25f * hum), 6f);
                    Ring(p, box, r, bw + 1.5f, Theme.With(a, 0.35f * hum), 3f);
                    Glow(p, box, r, a, 0.5f * hum);
                    break;
                }
                case FxKind.Aurora: Aurora(p, box, r, t); break;
                case FxKind.Embers: Embers(p, box, t, a, b, c); break;
                case FxKind.Stars: Stars(p, box, t, a, b); break;
                case FxKind.Grid: Grid(p, box, t, a, b); break;
                case FxKind.HexSweep: Sweep(p, box, t, a); break;
                case FxKind.Rain: Rain(p, box, t, a, b); break;
            }
        }

        /// <summary>A rounded rectangle <paramref name="inset"/> inside the box, as a closed polyline from the top-left.</summary>
        static void Outline(Rect box, float radius, float inset)
        {
            pts.Clear();
            cum.Clear();
            float x0 = box.x + inset, y0 = box.y + inset, x1 = box.x + box.width - inset, y1 = box.y + box.height - inset;
            float rr = Mathf.Max(0f, Mathf.Min(radius - inset, Mathf.Min(x1 - x0, y1 - y0) / 2f));
            const int arc = 5;
            // Corner centres clockwise from top-right, each with its start angle (0 = +x, y grows down).
            var cs = cornerCentres;
            cs[0] = new Vector2(x1 - rr, y0 + rr); cs[1] = new Vector2(x1 - rr, y1 - rr); cs[2] = new Vector2(x0 + rr, y1 - rr); cs[3] = new Vector2(x0 + rr, y0 + rr);
            var start = CornerStart;
            pts.Add(new Vector2(x0 + rr, y0));
            for (int k = 0; k < 4; k++)
                for (int i = 0; i <= arc; i++)
                {
                    float ang = (start[k] + 90f * i / arc) * Mathf.Deg2Rad;
                    pts.Add(new Vector2(cs[k].x + Mathf.Cos(ang) * rr, cs[k].y + Mathf.Sin(ang) * rr));
                }
            pts.Add(pts[0]);
            cum.Add(0f);
            for (int i = 1; i < pts.Count; i++) cum.Add(cum[i - 1] + Dist(pts[i - 1], pts[i]));
        }

        static float Length { get { return cum.Count > 0 ? cum[cum.Count - 1] : 0f; } }

        /// <summary>Point at arc length s (wraps).</summary>
        static Vector2 At(float s)
        {
            float total = Length;
            s %= total;
            if (s < 0) s += total;
            for (int i = 1; i < pts.Count; i++)
                if (cum[i] >= s)
                {
                    float seg = cum[i] - cum[i - 1];
                    float k = seg > 0 ? (s - cum[i - 1]) / seg : 0f;
                    return new Vector2(Mathf.Lerp(pts[i - 1].x, pts[i].x, k), Mathf.Lerp(pts[i - 1].y, pts[i].y, k));
                }
            return pts[0];
        }

        /// <summary>Stroke the outline from arc length s0 to s1 (may wrap), through its corners.</summary>
        static void StrokeRange(Painter2D p, float s0, float s1, Color col, float width)
        {
            float total = Length;
            if (total <= 0 || s1 <= s0) return;
            p.strokeColor = col;
            p.lineWidth = width;
            p.lineJoin = LineJoin.Round;
            p.BeginPath();
            p.MoveTo(At(s0));
            float off = Mathf.Floor(s0 / total) * total;
            for (int lap = 0; lap < 3; lap++, off += total)
                for (int i = 1; i < pts.Count; i++)
                {
                    float s = cum[i] + off;
                    if (s <= s0) continue;
                    if (s >= s1) { p.LineTo(At(s1)); p.Stroke(); return; }
                    p.LineTo(pts[i]);
                }
            p.Stroke();
        }

        static void Ring(Painter2D p, Rect box, float radius, float inset, Color col, float width)
        {
            Outline(box, radius, inset);
            StrokeRange(p, 0f, Length, col, width);
        }

        /// <summary>A comet: a bright head at <paramref name="phase"/> (laps) and a fading tail a third of the way round.</summary>
        static void Comet(Painter2D p, Rect box, float radius, float bw, float phase, Color tail, Color head)
        {
            Outline(box, radius, bw * 0.5f);
            float total = Length, h = (phase % 1f) * total, len = total * 0.3f;
            const int n = 14;
            for (int i = 0; i < n; i++)
            {
                float k0 = (float)i / n, k1 = (float)(i + 1) / n;
                float s0 = h - len + len * k0, s1 = h - len + len * k1 + 0.5f;
                float alpha = k1 * k1;
                StrokeRange(p, s0 + total, s1 + total, Theme.With(tail, alpha * 0.3f), 7f);
                StrokeRange(p, s0 + total, s1 + total, Theme.With(Color.Lerp(tail, head, k1), alpha), 2.5f);
            }
        }

        static void Prism(Painter2D p, Rect box, float radius, float bw, float t)
        {
            Outline(box, radius, bw * 0.5f);
            float total = Length;
            const int n = 36;
            for (int i = 0; i < n; i++)
            {
                var col = Hue((float)i / n + t * 0.12f);
                float s0 = total * i / n, s1 = total * (i + 1) / n + 0.5f;
                StrokeRange(p, s0, s1, Theme.With(col, 0.25f), 7f);
                StrokeRange(p, s0, s1, col, 2.5f);
            }
        }

        /// <summary>Soft light along the edge: rings fading inward, plus outward (shown where the host doesn't clip).</summary>
        static void Glow(Painter2D p, Rect box, float radius, Color col, float level)
        {
            for (int k = 0; k < 4; k++)
            {
                Ring(p, box, radius, 1f + k * 2f, Theme.With(col, 0.32f * level * (1f - k / 4f)), 2.5f);
                Ring(p, box, radius, -2f - k * 2.5f, Theme.With(col, 0.3f * level * (1f - k / 4f)), 3f);
            }
        }

        static float FlickerLevel(float t)
        {
            float x = t % 3.5f;
            if ((x > 0.70f && x < 0.77f) || (x > 0.81f && x < 0.84f) || (x > 2.10f && x < 2.24f)) return 0.25f;
            return 0.9f + 0.1f * Mathf.Sin(t * 50f);
        }

        static void Corners(Painter2D p, Rect box, Color col, float inset)
        {
            float len = Mathf.Min(18f, Mathf.Min(box.width, box.height) / 3f);
            float x0 = box.x + inset, y0 = box.y + inset, x1 = box.x + box.width - inset, y1 = box.y + box.height - inset;
            var corners = new[]
            {
                new[] { new Vector2(x0, y0 + len), new Vector2(x0, y0), new Vector2(x0 + len, y0) },
                new[] { new Vector2(x1 - len, y0), new Vector2(x1, y0), new Vector2(x1, y0 + len) },
                new[] { new Vector2(x1, y1 - len), new Vector2(x1, y1), new Vector2(x1 - len, y1) },
                new[] { new Vector2(x0 + len, y1), new Vector2(x0, y1), new Vector2(x0, y1 - len) },
            };
            foreach (var width in new[] { 6f, 2f })
            {
                p.strokeColor = width > 2f ? Theme.With(col, 0.3f) : col;
                p.lineWidth = width;
                p.lineJoin = LineJoin.Miter;
                foreach (var l in corners)
                {
                    p.BeginPath();
                    p.MoveTo(l[0]);
                    p.LineTo(l[1]);
                    p.LineTo(l[2]);
                    p.Stroke();
                }
            }
        }

        static void Marquee(Painter2D p, Rect box, float radius, float bw, float t, Color col)
        {
            Outline(box, radius, bw * 0.5f + 1f);
            float total = Length, step = 18f, dash = 10f, shift = (t * 40f) % step;
            for (float s = shift - step; s < total; s += step)
            {
                StrokeRange(p, s + total, s + dash + total, Theme.With(col, 0.3f), 6f);
                StrokeRange(p, s + total, s + dash + total, col, 2.5f);
            }
        }

        /// <summary>A soft diagonal band crossing the box every 3.2 s (clipped to the box).</summary>
        static void Sheen(Painter2D p, Rect box, Color col, float t)
        {
            float ph = (t % 3.2f) / 3.2f;
            if (ph > 0.55f) return;
            float w = Mathf.Max(24f, box.width * 0.35f), skew = box.height * 0.35f;
            float cx = box.x - w + (box.width + 2f * w) * (ph / 0.55f);
            const int n = 7;
            for (int i = 0; i < n; i++)
            {
                float k = (i + 0.5f) / n;
                float alpha = col.a * (1f - Mathf.Abs(k * 2f - 1f)) * 0.5f;
                float xa = cx - w / 2f + w * i / n, xb = xa + w / n;
                Quad(p, box, xa + skew, xb + skew, xa - skew, xb - skew, Theme.With(col, alpha));
            }
        }

        /// <summary>Fill a parallelogram from x at the top (ta..tb) to x at the bottom (ba..bb), clipped to the box sides.</summary>
        static void Quad(Painter2D p, Rect box, float ta, float tb, float ba, float bb, Color col)
        {
            float l = box.x, r = box.x + box.width;
            float y0 = box.y, y1 = box.y + box.height;
            if (Mathf.Max(ta, ba) < l || Mathf.Min(tb, bb) > r) return;
            p.fillColor = col;
            p.BeginPath();
            p.MoveTo(new Vector2(Mathf.Clamp(ta, l, r), y0));
            p.LineTo(new Vector2(Mathf.Clamp(tb, l, r), y0));
            p.LineTo(new Vector2(Mathf.Clamp(bb, l, r), y1));
            p.LineTo(new Vector2(Mathf.Clamp(ba, l, r), y1));
            p.ClosePath();
            p.Fill();
        }

        static void Aurora(Painter2D p, Rect box, float radius, float t)
        {
            for (int ring = 0; ring < 3; ring++)
            {
                Outline(box, radius, ring < 2 ? 2f + ring * 3f : -4f);
                float total = Length;
                const int n = 24;
                for (int i = 0; i < n; i++)
                {
                    var col = Hue(0.45f + 0.5f * Mathf.Sin((float)i / n * Mathf.PI * 2f + t * 0.6f) * 0.5f + t * 0.03f);
                    StrokeRange(p, total * i / n, total * (i + 1) / n + 0.5f, Theme.With(col, ring == 1 ? 0.22f : 0.35f), ring == 1 ? 5f : 3f);
                }
            }
        }

        // ---------------------------------------------------------------- backgrounds

        static void Embers(Painter2D p, Rect box, float t, Color a, Color b, Color c)
        {
            // Warm light along the bottom, in steps (pixel bands).
            for (int i = 0; i < 6; i++)
                Rect(p, box.x, box.y + box.height - (i + 1) * 14f, box.width, 14f, Theme.With(b, 0.06f * (6 - i) / 6f));
            int n = Mathf.Clamp((int)(box.width * box.height / 9000f), 12, 120);
            for (int i = 0; i < n; i++)
            {
                float speed = 18f + H(i, 1) * 30f;
                float y = box.y + box.height - ((t * speed + H(i, 2) * box.height) % (box.height + 10f));
                float x = box.x + H(i, 3) * box.width + Mathf.Sin(t * (0.6f + H(i, 4)) + i) * 8f;
                float life = Mathf.Clamp01((y - box.y) / box.height);
                var col = i % 3 == 0 ? c : i % 3 == 1 ? a : b;
                Square(p, x, y, H(i, 5) > 0.7f ? 3f : 2f, Theme.With(col, life * 0.9f));
            }
        }

        static void Stars(Painter2D p, Rect box, float t, Color a, Color b)
        {
            int n = Mathf.Clamp((int)(box.width * box.height / 7000f), 10, 160);
            for (int i = 0; i < n; i++)
            {
                float tw = 0.5f + 0.5f * Mathf.Sin(t * (0.8f + H(i, 6) * 2f) + H(i, 7) * 6.28f);
                var col = H(i, 8) > 0.6f ? b : a;
                float size = H(i, 9) > 0.85f ? 3f : 2f;
                Square(p, box.x + H(i, 10) * box.width, box.y + H(i, 11) * box.height, size, Theme.With(col, 0.25f + 0.75f * tw));
            }
        }

        /// <summary>Synthwave: a glowing horizon at 45% and a perspective grid rolling toward the viewer.</summary>
        static void Grid(Painter2D p, Rect box, float t, Color line, Color sun)
        {
            float hz = box.y + box.height * 0.45f, bottom = box.y + box.height, mid = box.x + box.width / 2f;
            Rect(p, box.x, hz, box.width, bottom - hz, Theme.With(sun, 0.6f));
            for (int i = 0; i < 4; i++) Rect(p, box.x, hz - (i + 1) * 4f, box.width, 4f, Theme.With(line, 0.12f * (4 - i) / 4f));
            p.lineWidth = 1.5f;
            // Horizontal lines: depth z from far to near, moving toward the viewer.
            float phase = (t * 0.8f) % 1f, depth = bottom - hz;
            for (int k = 1; k < 24; k++)
            {
                float z = k - phase;
                if (z < 0.15f) continue;
                float y = hz + depth * 0.6f / z;
                if (y > bottom) continue;
                p.strokeColor = Theme.With(line, Mathf.Clamp01(0.9f / z) * 0.7f);
                p.BeginPath(); p.MoveTo(new Vector2(box.x, y)); p.LineTo(new Vector2(box.x + box.width, y)); p.Stroke();
            }
            // Lines to the vanishing point.
            float spread = box.width * 0.12f;
            int m = (int)(box.width / spread) + 6;
            p.strokeColor = Theme.With(line, 0.45f);
            for (int i = -m; i <= m; i++)
            {
                p.BeginPath();
                p.MoveTo(new Vector2(mid + i * spread * 0.08f, hz));
                p.LineTo(new Vector2(mid + i * spread, bottom));
                p.Stroke();
            }
            Rect(p, box.x, hz - 1f, box.width, 2f, Theme.With(line, 0.9f));
        }

        static void Sweep(Painter2D p, Rect box, float t, Color col)
        {
            float ph = (t % 6f) / 6f;
            float w = Mathf.Max(120f, box.width * 0.3f);
            float cx = box.x - w + (box.width + 2f * w) * ph;
            const int n = 8;
            for (int i = 0; i < n; i++)
            {
                float k = (i + 0.5f) / n;
                float x = cx - w / 2f + w * i / n;
                Quad(p, box, x, x + w / n, x, x + w / n, Theme.With(col, 0.1f * (1f - Mathf.Abs(k * 2f - 1f))));
            }
        }

        static void Rain(Painter2D p, Rect box, float t, Color a, Color b)
        {
            int n = Mathf.Clamp((int)(box.width / 14f), 8, 200);
            p.lineWidth = 1.5f;
            for (int i = 0; i < n; i++)
            {
                float speed = 380f + H(i, 12) * 320f, len = 26f + H(i, 13) * 34f;
                float y = box.y + ((t * speed + H(i, 14) * box.height) % (box.height + len)) - len;
                float x = box.x + (i + H(i, 15)) * box.width / n;
                var col = H(i, 16) > 0.7f ? b : a;
                // Brighter at the leading (lower) end.
                p.strokeColor = Theme.With(col, 0.15f);
                p.BeginPath(); p.MoveTo(new Vector2(x, y)); p.LineTo(new Vector2(x, y + len * 0.6f)); p.Stroke();
                p.strokeColor = Theme.With(col, 0.6f);
                p.BeginPath(); p.MoveTo(new Vector2(x, y + len * 0.6f)); p.LineTo(new Vector2(x, y + len)); p.Stroke();
            }
        }

        // ---------------------------------------------------------------- helpers

        static void Rect(Painter2D p, float x, float y, float w, float h, Color col)
        {
            p.fillColor = col;
            p.BeginPath();
            p.MoveTo(new Vector2(x, y));
            p.LineTo(new Vector2(x + w, y));
            p.LineTo(new Vector2(x + w, y + h));
            p.LineTo(new Vector2(x, y + h));
            p.ClosePath();
            p.Fill();
        }

        static void Square(Painter2D p, float x, float y, float s, Color col) { Rect(p, Mathf.Round(x), Mathf.Round(y), s, s, col); }

        static float Dist(Vector2 a, Vector2 b) { float dx = a.x - b.x, dy = a.y - b.y; return Mathf.Sqrt(dx * dx + dy * dy); }

        /// <summary>Full-saturation colour at hue h (0..1, wraps).</summary>
        static Color Hue(float h)
        {
            h = (h % 1f + 1f) % 1f * 6f;
            float x = 1f - Mathf.Abs(h % 2f - 1f);
            if (h < 1) return new Color(1, x, 0, 1);
            if (h < 2) return new Color(x, 1, 0, 1);
            if (h < 3) return new Color(0, 1, x, 1);
            if (h < 4) return new Color(0, x, 1, 1);
            if (h < 5) return new Color(x, 0, 1, 1);
            return new Color(1, 0, x, 1);
        }

        /// <summary>Stable pseudo-random 0..1 per particle, so particles keep their place from frame to frame.</summary>
        static float H(int i, int salt)
        {
            unchecked
            {
                uint x = (uint)i * 374761393u + (uint)salt * 668265263u;
                x = (x ^ (x >> 13)) * 1274126177u;
                x ^= x >> 16;
                return (x & 0xFFFFFF) / 16777216f;
            }
        }
    }
}
