using System;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>What a cosmetic's <see cref="FxPaint"/> draws. Static USS does the rest of its look.</summary>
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
    /// <see cref="FxKind"/> gets an <see cref="FxPaint"/> (Painter2D) on every element it styles: frames on each
    /// <c>.card</c>, buttons on each <c>.btn</c>, backgrounds on <c>.content</c>. Colours come from USS
    /// (<c>.fx-&lt;id&gt;</c> in Lemrov.uss), shapes and motion from here. Appearance previews pin one cosmetic
    /// with <see cref="Pin"/>. Purely visual: reads the equipped ids, never Game rules.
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

        /// <summary>Painters on screen (they add and remove themselves as their host attaches to and leaves the panel).</summary>
        internal static readonly List<FxPaint> Live = new List<FxPaint>();

        internal static void AddLive(FxPaint f)
        {
            if (f.LiveIndex >= 0 && f.LiveIndex < Live.Count && Live[f.LiveIndex] == f) return;
            f.LiveIndex = Live.Count;
            Live.Add(f);
        }

        /// <summary>Out of <see cref="Live"/> in O(1): the last painter takes its place (the order doesn't matter).</summary>
        internal static void RemoveLive(FxPaint f)
        {
            int i = f.LiveIndex;
            f.LiveIndex = -1;
            if (i < 0 || i >= Live.Count || Live[i] != f) return;
            var last = Live[Live.Count - 1];
            Live[i] = last;
            last.LiveIndex = i;
            Live.RemoveAt(Live.Count - 1);
        }

        /// <summary>Cosmetic id -> hidden ".fx-probe.fx-&lt;id&gt;" in the app that <see cref="FxPaint"/> reads its colours
        /// from (inside the app so themes reach them).</summary>
        internal static readonly Dictionary<string, VisualElement> Probes = new Dictionary<string, VisualElement>();

        /// <summary>Static state survives play mode when domain reload is off: start each run clean.</summary>
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetLive() { Live.Clear(); Probes.Clear(); }

        /// <summary>New cards and buttons are looked for this often for a moment after a click or a screen change
        /// (when they're built), and every <see cref="IdleScanEvery"/> otherwise (a card a level-up adds).</summary>
        const float ScanEvery = 0.2f, IdleScanEvery = 1f, BusyFor = 0.6f;
        /// <summary>Decorative motion repaints at most this often (about 20 fps), not every frame.</summary>
        const float RepaintEvery = 0.05f;
        static readonly CosmeticSlot[] FxSlots = { CosmeticSlot.Frame, CosmeticSlot.Button, CosmeticSlot.Background };
        readonly VisualElement app;
        readonly Dictionary<CosmeticSlot, string> equipped = new Dictionary<CosmeticSlot, string>();
        float nextScan, nextRepaint, busyUntil;
        bool glitchOn;

        /// <summary>One class of elements that follows a slot. The query and the callback are built once.</summary>
        sealed class ScanTarget
        {
            public CosmeticSlot Slot;
            public UQueryState<VisualElement> Query;
            public Action<VisualElement> Add;
        }
        readonly ScanTarget[] scans;

        ScanTarget Target(CosmeticSlot slot, string className)
        {
            return new ScanTarget
            {
                Slot = slot,
                Query = app.Query(className: className).Build(),
                Add = host => { if (FxPaint.Of(host, slot) == null) new FxPaint(host, slot).SetCosmetic(equipped[slot]); },
            };
        }

        public CosmeticFx(VisualElement app)
        {
            this.app = app;
            // Clicks (tabs, nav, opening a window) and resizes are what build new cards: look again soon after.
            app.RegisterCallback<ClickEvent>(e => Rescan(), TrickleDown.TrickleDown);
            app.RegisterCallback<GeometryChangedEvent>(e => Rescan());
            scans = new[] { Target(CosmeticSlot.Frame, "card"), Target(CosmeticSlot.Button, "btn"), Target(CosmeticSlot.Background, "content") };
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

        /// <summary>A preview: <paramref name="host"/> always draws <paramref name="cosmeticId"/>, whatever is equipped.</summary>
        public static void Pin(VisualElement host, string cosmeticId)
        {
            if (KindOf(cosmeticId) == FxKind.None) return;
            new FxPaint(host, null).SetCosmetic(cosmeticId);
        }

        /// <summary>Look for new cards and buttons on the next tick, and often for a moment (a screen was switched).</summary>
        public void Rescan()
        {
            nextScan = 0;
            busyUntil = Now + BusyFor;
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
                nextScan = Now + (Now < busyUntil ? ScanEvery : IdleScanEvery);
                foreach (var t in scans) Scan(t);
            }

            bool glitch = KindOf(equipped[CosmeticSlot.Button]) == FxKind.Glitch;
            bool repaint = Now >= nextRepaint;
            if (repaint) nextRepaint = Now + (Application.isMobilePlatform ? RepaintEvery * 2 : RepaintEvery); // 10 Hz on phones
            for (int i = Live.Count - 1; i >= 0; i--)
            {
                var fx = Live[i];
                if (fx.Slot != null) fx.SetCosmetic(equipped[fx.Slot.Value]);
                if (fx.Kind == FxKind.Glitch) glitch = true;
                if (repaint && fx.Animated && fx.HostVisible()) fx.Repaint();
            }
            // Glitch: two short jolts every 3 s.
            float g = Now % 3f;
            bool on = glitch && (g < 0.08f || (g > 0.16f && g < 0.22f));
            if (on != glitchOn) { glitchOn = on; app.EnableInClassList("fx-glitch", on); }
        }

        /// <summary>Give each element of a class a painter following the slot (only while the equipped one moves).</summary>
        void Scan(ScanTarget t)
        {
            var kind = KindOf(equipped[t.Slot]);
            if (kind == FxKind.None || kind == FxKind.Glitch) return;
            t.Query.ForEach(t.Add);
        }

        /// <summary>How long a painter trusts its last visibility check (walking every ancestor is the costly part).</summary>
        internal const float VisibleCheckEvery = ScanEvery;
    }
}
