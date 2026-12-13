using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The Cursor cosmetic. Sets the hardware cursor from <c>Art/Cursors/&lt;id&gt;</c> (ArtGen <c>cursors()</c>),
    /// plays its extra frames (<c>&lt;id&gt;_f1</c>, <c>_f2</c>, ...), swaps to <c>&lt;id&gt;_hover</c> over buttons when
    /// it has one, and draws its trail or click effect in a top overlay (colours from <c>.cursor-fx-&lt;id&gt;</c> in USS).
    /// Hovering an element with class <c>cursor-try</c> and a cosmetic id in userData shows that cursor (previews).
    /// Purely visual: reads the equipped id, never Game rules.
    /// </summary>
    public sealed class CursorSkin
    {
        public enum Effect { None, Trail, InkBlot, Ring, Sparks }

        sealed class Look
        {
            public Vector2 Hotspot; public float Fps; public Effect Fx;
            public Look(float x, float y, float fps, Effect fx) { Hotspot = new Vector2(x, y); Fps = fps; Fx = fx; }
        }

        /// <summary>Cursor id -> hotspot (pixels in the 32x32 sprite), frames per second, effect.</summary>
        static readonly Dictionary<string, Look> looks = new Dictionary<string, Look>
        {
            { "cursor_gilded_arrow", new Look(0, 0, 0, Effect.None) },
            { "cursor_gauntlet", new Look(9, 1, 0, Effect.None) },
            { "cursor_sword", new Look(0, 0, 0, Effect.None) },
            { "cursor_quill", new Look(0, 0, 0, Effect.InkBlot) },
            { "cursor_wand", new Look(4, 4, 5, Effect.Sparks) },
            { "cursor_pickaxe", new Look(2, 2, 0, Effect.None) },
            { "cursor_torch", new Look(2, 1, 8, Effect.None) },
            { "cursor_glove", new Look(9, 1, 0, Effect.None) },
            { "cursor_neon_arrow", new Look(0, 0, 0, Effect.None) },
            { "cursor_crosshair", new Look(15, 15, 0, Effect.Ring) },
            { "cursor_comet", new Look(0, 0, 0, Effect.Trail) },
            { "cursor_rune_ring", new Look(16, 16, 8, Effect.None) },
        };

        static readonly Dictionary<string, Texture2D[]> frames = new Dictionary<string, Texture2D[]>();

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetCache() { frames.Clear(); }

        static Texture2D[] Frames(string id)
        {
            Texture2D[] f;
            if (frames.TryGetValue(id, out f)) return f;
            var list = new List<Texture2D>();
            var first = Art.Load("Cursors", id);
            if (first != null)
            {
                list.Add(first);
                for (int i = 1; i < 32; i++)
                {
                    var t = Art.Load("Cursors", id + "_f" + i);
                    if (t == null) break;
                    list.Add(t);
                }
            }
            f = list.ToArray();
            frames[id] = f;
            return f;
        }

        /// <summary>Clickable things that aren't Buttons (cards, tiles, tabs...): the hover sprite shows over these too.</summary>
        static readonly string[] clickable =
        {
            "chip", "style-tile", "stance-chip", "nav-item", "node-card", "item-tile", "log-tile", "combat-monster", "action-box", "top-icon",
            "legend-chip", "loot-head", "switch", "set-row", "set-mute", "volume-seg", "mastery-tree-btn", "wiki-name", "wiki-result", "wiki-link",
            "work-scene", "carousel-chevron", "stats-fold-head",
        };

        static bool IsClickable(VisualElement ve)
        {
            if (!ve.enabledInHierarchy) return false; // a disabled button (e.g. an unaffordable Buy) isn't clickable
            if (ve is Button) return true;
            foreach (var c in clickable) if (ve.ClassListContains(c)) return true;
            return false;
        }

        readonly CursorFx overlay;
        string equippedId, tryId, shownId;
        Texture2D shown;
        bool overButton, focused = true, hasPointer;
        Vector2 pointer;

        /// <param name="root">Panel root: the overlay goes here, above everything (tooltips included).</param>
        /// <param name="app">The themed ".app" element: the effect colours are read inside it so themes reach them.</param>
        public CursorSkin(VisualElement root, VisualElement app)
        {
            overlay = new CursorFx(app);
            root.Add(overlay);
            root.RegisterCallback<PointerMoveEvent>(e =>
            {
                pointer = overlay.Pointer = new Vector2(e.position.x, e.position.y);
                hasPointer = true;
            }, TrickleDown.TrickleDown);
            // Off the window: nothing is hovered (else a tried cursor or the hover sprite sticks until the next move).
            root.RegisterCallback<PointerLeaveEvent>(e => hasPointer = false);
            root.RegisterCallback<PointerDownEvent>(e => overlay.Click(new Vector2(e.position.x, e.position.y)), TrickleDown.TrickleDown);
        }

        string hoverOf, hoverId;

        /// <summary>Every frame from UiRoot. <paramref name="game"/> null = the default (system pointer).</summary>
        public void Tick(Game game)
        {
            // No hover on touch screens, and the per-frame pick walks the whole tree: skip it on phones.
            if (!Application.isMobilePlatform) UpdateHover();
            // Some platforms put the system pointer back while the window is unfocused: set ours again on return.
            bool nowFocused = Application.isFocused;
            if (nowFocused && !focused) shown = null;
            focused = nowFocused;
            var def = game != null ? game.EquippedCosmetic(CosmeticSlot.Cursor) : null;
            equippedId = def != null ? def.Id : null;
            string id = Device.TouchOnly ? null : tryId ?? equippedId; // no pointer (or its effects) on touch screens
            Look look;
            if (id == null || !looks.TryGetValue(id, out look)) { Show(null, null, Vector2.zero, Effect.None); overlay.Tick(); return; }

            var f = Frames(id);
            Texture2D tex = null;
            if (overButton)
            {
                if (hoverOf != id) { hoverOf = id; hoverId = id + "_hover"; } // built once per cursor, not every frame
                var hover = Frames(hoverId);
                if (hover.Length > 0) tex = hover[0];
            }
            if (tex == null && f.Length > 0) tex = f[look.Fps > 0 ? (int)(Time.unscaledTime * look.Fps) % f.Length : 0];
            Show(id, tex, look.Hotspot, look.Fx);
            overlay.Tick();
        }

        /// <summary>What's under the pointer, picked every frame rather than on pointer moves, so a card or button
        /// that appears, disappears or gets disabled under a still pointer updates the cursor too.</summary>
        void UpdateHover()
        {
            overButton = false;
            tryId = null;
            var picked = hasPointer && overlay.panel != null ? overlay.panel.Pick(pointer) : null;
            for (var ve = picked; ve != null; ve = ve.parent)
            {
                if (!overButton && IsClickable(ve)) overButton = true;
                if (tryId == null && ve.ClassListContains("cursor-try")) tryId = ve.userData as string;
            }
        }

        void Show(string id, Texture2D tex, Vector2 hotspot, Effect fx)
        {
            if (id != shownId)
            {
                if (shownId != null) overlay.Colors.RemoveFromClassList("cursor-fx-" + shownId);
                if (id != null) overlay.Colors.AddToClassList("cursor-fx-" + id);
                shownId = id;
                overlay.Fx = fx;
            }
            if (tex == shown) return;
            shown = tex;
            UnityEngine.Cursor.SetCursor(tex, hotspot, CursorMode.Auto);
        }
    }

    /// <summary>Top overlay for cursor effects: a comet trail behind the pointer, or a puff where you click.</summary>
    public sealed class CursorFx : VisualElement
    {
        public CursorSkin.Effect Fx;
        public Vector2 Pointer;
        /// <summary>Invisible element inside the themed ".app" that carries the <c>.cursor-fx-&lt;id&gt;</c> class: its
        /// resolved colours are the effect colours (the overlay itself sits outside .app, where theme variables don't apply).</summary>
        public readonly VisualElement Colors;
        bool drewLast;
        readonly List<Vector2> trail = new List<Vector2>();
        readonly List<KeyValuePair<Vector2, float>> clicks = new List<KeyValuePair<Vector2, float>>();
        const int TrailLength = 10;
        const float ClickLife = 0.6f;

        public CursorFx(VisualElement app)
        {
            AddToClassList("cursor-fx");
            pickingMode = PickingMode.Ignore;
            generateVisualContent += Draw;
            Colors = Ui.Div("cursor-fx-colors");
            Colors.pickingMode = PickingMode.Ignore;
            app.Add(Colors);
        }

        public void Click(Vector2 at)
        {
            if (Fx == CursorSkin.Effect.None || Fx == CursorSkin.Effect.Trail) return;
            clicks.Add(new KeyValuePair<Vector2, float>(at, Time.unscaledTime));
        }

        public void Tick()
        {
            if (Fx == CursorSkin.Effect.Trail)
            {
                // Grows while the pointer moves; shrinks away once it stops, so an idle cursor costs nothing.
                if (trail.Count == 0 || Mathf.Abs(trail[0].x - Pointer.x) + Mathf.Abs(trail[0].y - Pointer.y) > 0.5f) trail.Insert(0, Pointer);
                else trail.RemoveAt(trail.Count - 1);
                if (trail.Count > TrailLength) trail.RemoveAt(trail.Count - 1);
            }
            else trail.Clear();
            float now = Time.unscaledTime;
            for (int i = clicks.Count - 1; i >= 0; i--) if (now - clicks[i].Value > ClickLife) clicks.RemoveAt(i);
            // Repaint only while something shows, plus one more frame to clear the last of it.
            bool drawing = trail.Count > 1 || clicks.Count > 0;
            if (drawing || drewLast) MarkDirtyRepaint();
            drewLast = drawing;
            if (parent != null && parent.IndexOf(this) != parent.childCount - 1) BringToFront();
        }

        void Draw(MeshGenerationContext ctx)
        {
            var p = ctx.painter2D;
            Color a = Colors.resolvedStyle.color, b = Colors.resolvedStyle.borderLeftColor;
            // Trail: dots shrinking and fading behind the pointer (skipping where it hasn't moved).
            for (int i = 1; i < trail.Count; i++)
            {
                float k = 1f - (float)i / TrailLength;
                float s = 2f + 4f * k;
                Box(p, trail[i].x - s / 2f, trail[i].y - s / 2f, s, Theme.With(i % 2 == 0 ? a : b, 0.7f * k));
            }
            float now = Time.unscaledTime;
            foreach (var c in clicks)
            {
                float t = Mathf.Clamp01((now - c.Value) / ClickLife);
                switch (Fx)
                {
                    case CursorSkin.Effect.Ring:
                        p.strokeColor = Theme.With(a, 1f - t);
                        p.lineWidth = 2f;
                        Circle(p, c.Key, 4f + t * 18f);
                        break;
                    case CursorSkin.Effect.InkBlot:
                        // A light rim under the dark ink (all rims first), so the blot shows on dark backgrounds too.
                        for (int pass = 0; pass < 2; pass++)
                            for (int i = 0; i < 5; i++)
                            {
                                float ang = i * 1.7f, r = i == 0 ? 0f : 3f + i;
                                float s = i == 0 ? 5f : 2f;
                                float bx = c.Key.x + Mathf.Cos(ang) * r - s / 2f, by = c.Key.y + Mathf.Sin(ang) * r - s / 2f;
                                if (pass == 0) Box(p, bx - 1f, by - 1f, s + 2f, Theme.With(b, 0.8f * (1f - t)));
                                else Box(p, bx, by, s, Theme.With(a, 1f - t));
                            }
                        break;
                    case CursorSkin.Effect.Sparks:
                        for (int i = 0; i < 6; i++)
                        {
                            float ang = i * Mathf.PI / 3f + 0.3f, r = 4f + t * 16f;
                            Box(p, c.Key.x + Mathf.Cos(ang) * r - 1.5f, c.Key.y + Mathf.Sin(ang) * r - 1.5f, 3f, Theme.With(i % 2 == 0 ? a : b, 1f - t));
                        }
                        break;
                }
            }
        }

        static void Box(Painter2D p, float x, float y, float s, Color c)
        {
            x = Mathf.Round(x); y = Mathf.Round(y);
            p.fillColor = c;
            p.BeginPath();
            p.MoveTo(new Vector2(x, y));
            p.LineTo(new Vector2(x + s, y));
            p.LineTo(new Vector2(x + s, y + s));
            p.LineTo(new Vector2(x, y + s));
            p.ClosePath();
            p.Fill();
        }

        static void Circle(Painter2D p, Vector2 c, float r)
        {
            p.BeginPath();
            for (int i = 0; i <= 24; i++)
            {
                float ang = i / 24f * Mathf.PI * 2f;
                var pt = new Vector2(c.x + Mathf.Cos(ang) * r, c.y + Mathf.Sin(ang) * r);
                if (i == 0) p.MoveTo(pt); else p.LineTo(pt);
            }
            p.Stroke();
        }
    }
}
