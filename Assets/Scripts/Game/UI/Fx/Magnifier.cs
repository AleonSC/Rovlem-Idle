using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// A box the player drags anywhere that shows the screen enlarged, for easier reading and tapping. Phones: in
    /// both orientations, opened from the More sheet (portrait) or a top-bar icon (landscape). Desktop: in the portrait
    /// layout only (a tall window), from the More sheet; widening the window puts it away.
    ///
    /// How: while it is on, the game's panel draws into <see cref="rt"/> instead of the screen. A second panel on top
    /// (its own UIDocument) draws that texture full screen, plus the box showing part of it zoomed. Taps inside the
    /// box are mapped back to the spot they show (<see cref="ScreenToPanel"/>), so the enlarged buttons work. The box
    /// pans like a scrollbar: at a screen edge it shows that edge, never past it; a gold outline marks the area shown.
    /// Off, the game panel renders as before and the top panel is inactive.
    /// </summary>
    public sealed class Magnifier
    {
        /// <summary>The one built by <see cref="UiRoot"/> (null before).</summary>
        public static Magnifier Current { get; private set; }
        /// <summary>Phones and tablets: always. Desktop: only while the window is tall (the portrait layout).</summary>
        public static bool Available { get { return Application.isMobilePlatform || Screen.height > Screen.width; } }
        /// <summary>Phones and tablets: the top-bar icon that opens it in landscape.</summary>
        public static bool InLandscape { get { return Application.isMobilePlatform; } }
        public static bool IsOn { get { return Current != null && Current.on; } }
        public static void Toggle() { if (Current != null) Current.SetOn(!Current.on); }

        static readonly float[] Zooms = { 1.5f, 2f, 2.5f, 3f };
        const float BarHeight = 44f, Border = 2f, MinW = 180f, MinH = 90f;
        /// <summary>The texture is drawn a little larger than the screen so enlarged text stays sharp, up to this many pixels on its long side.</summary>
        const float MaxTexture = 3072f, MaxSuperSample = 1.5f;

        readonly PanelSettings main;
        readonly Transform parent;
        readonly StyleSheet sheet;
        PanelSettings overlay;
        GameObject overlayGo;
        VisualElement layer, screen, outline, box, view, zoomed;
        Label zoomText;
        RenderTexture rt;
        float superSample = 1f;
        /// <summary>The phone is short of memory: the texture is only as big as the screen from now on.</summary>
        bool lean;
        /// <summary>Textures let go of but not yet destroyed, with the frame they were let go. Freeing one the same
        /// frame a panel stops using it can crash the app on phones (the GPU may still be drawing it), so they wait.</summary>
        readonly List<KeyValuePair<int, RenderTexture>> retired = new List<KeyValuePair<int, RenderTexture>>();
        /// <summary>Stable is the longer, so a turned screen's new texture is made after the old one is freed: never two at once.</summary>
        const int RetireFrames = 4, StableFrames = 6;
        /// <summary>A new screen size (rotation) is only used once it has held for <see cref="StableFrames"/> frames.</summary>
        int pendingW, pendingH, pendingFrames;
        bool on, mapInstalled, waitForSize, mainClear;
        Color mainClearValue;

        // Box in panel units (the two panels share one scale): top-left of the bar, view size below it.
        float x, y, w, h;
        int zoom;
        bool placed, dirty;
        float rootW, rootH;
        // What the view shows, in panel units: its top-left and the zoom.
        float srcX, srcY, z = 2f;
        int dragId = -1;
        bool resizing;
        Vector2 dragStart;
        Rect dragFrom;

        public Magnifier(PanelSettings main, Transform parent, StyleSheet sheet)
        {
            this.main = main;
            this.parent = parent;
            this.sheet = sheet;
            mainClear = main.clearColor;
            mainClearValue = main.colorClearValue;
            Current = this;
        }

        public void SetOn(bool value)
        {
            if (value == on || (value && !Available)) return;
            on = value;
            if (on)
            {
                if (overlayGo == null) Build();
                zoom = Mathf.Clamp(Mathf.RoundToInt(Settings.MagnifierZoom * (Zooms.Length - 1)), 0, Zooms.Length - 1);
                placed = false;
                waitForSize = false; // turning it on: make the texture now
                LoopSheets.ReleaseIdle(); // it's a big one: make room
                SyncTexture();
                if (!on) return; // no memory for it
                if (!mapInstalled) { main.SetScreenToPanelSpaceFunction(ScreenToPanel); mapInstalled = true; }
                overlayGo.SetActive(true);
                Tick();
            }
            else
            {
                // The top panel stays active (Detach hides its layer): turning its UIDocument off can drop the panel
                // mid-click (its own close button) or while it still holds the texture about to be freed.
                Detach();
                dragId = -1;
            }
        }

        /// <summary>The app is going to the background: let go of the texture (a phone can lose it while away). It is
        /// made again once the screen size has held after coming back.</summary>
        public void Suspend()
        {
            if (!on || rt == null) return;
            Detach();
            waitForSize = true;
        }

        /// <summary>From <see cref="UiRoot"/> when the phone runs low: a smaller texture (SyncTexture swaps it).</summary>
        public void LowMemory() { lean = true; }

        /// <summary>Every frame from <see cref="UiRoot"/>: follows screen size and orientation, places the box.</summary>
        public void Tick()
        {
            FreeRetired();
            if (!on) return;
            // Whatever goes wrong, the game must not keep drawing into a texture nobody shows (a bare screen).
            try { TickOn(); }
            catch (Exception) { SetOn(false); main.targetTexture = null; throw; }
        }

        void TickOn()
        {
            if (!Available) { SetOn(false); return; } // a desktop window went wide
            if (overlay.referenceResolution != main.referenceResolution) overlay.referenceResolution = main.referenceResolution;
            if (overlay.match != main.match) overlay.match = main.match;
            SyncTexture();
            if (rt == null) return; // the screen is turning: the game draws straight to it until the size settles
            var r = layer.layout;
            if (float.IsNaN(r.width) || r.width <= 0) return;
            if (r.width != rootW || r.height != rootH) { rootW = r.width; rootH = r.height; placed = false; }
            if (!placed) Place();
            if (dirty) Layout();
        }

        void Build()
        {
            overlay = ScriptableObject.CreateInstance<PanelSettings>();
            overlay.themeStyleSheet = main.themeStyleSheet;
            overlay.scaleMode = main.scaleMode;
            overlay.screenMatchMode = main.screenMatchMode;
            overlay.sortingOrder = main.sortingOrder + 1;

            // UIDocument reads its PanelSettings on enable (as in UiRoot).
            overlayGo = new GameObject("Magnifier");
            overlayGo.SetActive(false);
            overlayGo.transform.SetParent(parent);
            var doc = overlayGo.AddComponent<UIDocument>();
            doc.panelSettings = overlay;
            overlayGo.SetActive(true);

            var root = doc.rootVisualElement;
            root.pickingMode = PickingMode.Ignore; // taps outside the box go to the game panel below
            if (sheet != null) root.styleSheets.Add(sheet);
            layer = Ui.Div("magnifier-layer");
            layer.pickingMode = PickingMode.Ignore;
            root.Add(layer);

            screen = Ui.Div("magnifier-screen");
            outline = Ui.Div("magnifier-outline");
            box = Ui.Div("magnifier-box");
            var bar = Ui.Div("magnifier-bar");
            var grip = Ui.Div("magnifier-grip");
            for (int i = 0; i < 3; i++) grip.Add(Ui.Div("magnifier-dot"));
            bar.Add(grip);
            bar.Add(Ui.Btn("-", () => SetZoom(zoom - 1), "btn-ghost", "magnifier-btn"));
            zoomText = Ui.Text("", "magnifier-zoom");
            bar.Add(zoomText);
            bar.Add(Ui.Btn("+", () => SetZoom(zoom + 1), "btn-ghost", "magnifier-btn"));
            // Off on the next frame, not inside this panel's own click.
            bar.Add(Ui.CloseBtn(() => UiRoot.After(0f, () => SetOn(false)), "Put the magnifier away", "magnifier-close"));
            view = Ui.Div("magnifier-view");
            zoomed = Ui.Div("magnifier-zoomed");
            view.Add(zoomed);
            var corner = Ui.Div("magnifier-resize");
            corner.Add(Ui.Div("magnifier-resize-line"));
            corner.Add(Ui.Div("magnifier-resize-line", "short"));
            view.Add(corner);
            box.Add(bar);
            box.Add(view);
            // Only the bar and the resize corner take taps. The box itself must not: it spans the view, and a tap
            // the top panel picks never reaches the game panel, whose mapping sends it to what the view shows.
            foreach (var e in new[] { screen, outline, box, view, zoomed }) e.pickingMode = PickingMode.Ignore;
            corner.pickingMode = PickingMode.Position;
            layer.Add(screen);
            layer.Add(outline);
            layer.Add(box);
            WireDrag(grip, false);
            WireDrag(corner, true);
        }

        /// <summary>
        /// (Re)makes the texture when the screen size changes and points both panels at it. On a size change (a
        /// rotation) the old texture is let go at once and the game draws straight to the screen until the new size
        /// has held a few frames: a phone reports several sizes while it turns, and each would be a big texture.
        /// </summary>
        void SyncTexture()
        {
            if (rt != null && !rt.IsCreated()) Detach(); // lost (the app was away): make a new one
            int sw = Screen.width, sh = Screen.height;
            if (sw <= 0 || sh <= 0) return;
            float k = Mathf.Clamp(MaxTexture / Mathf.Max(sw, sh), 1f, lean ? 1f : MaxSuperSample);
            int tw = Mathf.RoundToInt(sw * k), th = Mathf.RoundToInt(sh * k);
            if (rt != null && rt.width == tw && rt.height == th) { pendingFrames = 0; return; }
            if (tw != pendingW || th != pendingH) { pendingW = tw; pendingH = th; pendingFrames = 0; }
            if (rt != null) Detach(); // a new size: stop drawing into the old texture now
            if (++pendingFrames < StableFrames && waitForSize) return;
            pendingFrames = 0;
            var made = Make(tw, th);
            if (made == null && k > 1f) // no room: as big as the screen will do
            {
                lean = true;
                k = 1f;
                made = Make(sw, sh);
            }
            if (made == null) // drawing into a texture that isn't there would leave a black screen
            {
                SetOn(false);
                UiRoot.Report(new Exception("Not enough free memory for the magnifier"));
                return;
            }
            superSample = k;
            rt = made;
            main.clearColor = true;
            main.colorClearValue = Color.black;
            main.targetTexture = rt;
            var bg = new StyleBackground(Background.FromRenderTexture(rt));
            screen.style.backgroundImage = bg;
            zoomed.style.backgroundImage = bg;
            layer.style.display = DisplayStyle.Flex;
            waitForSize = true; // from now on (a rotation) a new size must settle first
        }

        /// <summary>The texture, or null when the device can't make it.</summary>
        static RenderTexture Make(int width, int height)
        {
            var t = new RenderTexture(width, height, 24, RenderTextureFormat.ARGB32);
            t.filterMode = FilterMode.Bilinear;
            if (t.Create()) return t;
            UnityEngine.Object.Destroy(t);
            return null;
        }

        /// <summary>The game draws straight to the screen again; the texture is freed a few frames later.</summary>
        void Detach()
        {
            if (rt == null) return;
            if (dragId >= 0) EndDrag();
            main.targetTexture = null;
            main.clearColor = mainClear;
            main.colorClearValue = mainClearValue;
            if (screen != null)
            {
                screen.style.backgroundImage = StyleKeyword.None;
                zoomed.style.backgroundImage = StyleKeyword.None;
                layer.style.display = DisplayStyle.None;
            }
            retired.Add(new KeyValuePair<int, RenderTexture>(Time.frameCount, rt));
            rt = null;
        }

        void FreeRetired()
        {
            for (int i = retired.Count - 1; i >= 0; i--)
            {
                if (Time.frameCount - retired[i].Key < RetireFrames) continue;
                var t = retired[i].Value;
                retired.RemoveAt(i);
                if (t != null) { t.Release(); UnityEngine.Object.Destroy(t); }
            }
        }

        /// <summary>Puts the box where it was last left (fractions in <see cref="Settings"/>), fitted to the screen.</summary>
        void Place()
        {
            w = Settings.MagnifierW > 0 ? Settings.MagnifierW * rootW : Mathf.Min(rootW * 0.86f, 560f);
            h = Settings.MagnifierH > 0 ? Settings.MagnifierH * rootH : Mathf.Min(rootH * 0.24f, 240f);
            Clamp();
            x = Settings.MagnifierX * (rootW - w);
            y = Settings.MagnifierY * (rootH - BarHeight - h);
            placed = true;
            dirty = true;
        }

        void Clamp()
        {
            w = Mathf.Clamp(w, Mathf.Min(MinW, rootW), rootW);
            h = Mathf.Clamp(h, Mathf.Min(MinH, rootH - BarHeight), Mathf.Max(MinH, rootH - BarHeight));
            x = Mathf.Clamp(x, 0f, Mathf.Max(0f, rootW - w));
            y = Mathf.Clamp(y, 0f, Mathf.Max(0f, rootH - BarHeight - h));
        }

        void Layout()
        {
            dirty = false;
            z = Zooms[zoom];
            Ui.SetText(zoomText, z.ToString("0.#") + "x");
            box.style.left = x;
            box.style.top = y;
            box.style.width = w;
            view.style.height = h;
            // Inside the border, the view shows (vw x vh) / z of the screen. Where depends on where the box is
            // within its free room, so at an edge it shows that edge.
            float vw = w - 2 * Border, vh = h - 2 * Border, sw = vw / z, sh = vh / z;
            float freeX = rootW - w, freeY = rootH - BarHeight - h;
            float tx = freeX > 0 ? Mathf.Clamp01(x / freeX) : 0.5f, ty = freeY > 0 ? Mathf.Clamp01(y / freeY) : 0.5f;
            srcX = tx * Mathf.Max(0f, rootW - sw);
            srcY = ty * Mathf.Max(0f, rootH - sh);
            zoomed.style.width = rootW * z;
            zoomed.style.height = rootH * z;
            zoomed.style.left = -srcX * z;
            zoomed.style.top = -srcY * z;
            outline.style.left = srcX;
            outline.style.top = srcY;
            outline.style.width = sw;
            outline.style.height = sh;
        }

        void SetZoom(int i)
        {
            zoom = Mathf.Clamp(i, 0, Zooms.Length - 1);
            Settings.MagnifierZoom = zoom / (float)(Zooms.Length - 1);
            dirty = true;
        }

        void WireDrag(VisualElement handle, bool resize)
        {
            handle.RegisterCallback<PointerDownEvent>(e =>
            {
                if (dragId >= 0) return;
                dragId = e.pointerId;
                resizing = resize;
                dragStart = e.position;
                dragFrom = new Rect(x, y, w, h);
                handle.CapturePointer(dragId);
                box.AddToClassList("magnifier-dragging");
                e.StopPropagation();
            });
            handle.RegisterCallback<PointerMoveEvent>(e =>
            {
                if (e.pointerId != dragId) return;
                float dx = e.position.x - dragStart.x, dy = e.position.y - dragStart.y;
                if (resizing) { w = dragFrom.width + dx; h = dragFrom.height + dy; }
                else { x = dragFrom.x + dx; y = dragFrom.y + dy; }
                Clamp();
                // A resize keeps the top-left corner (Clamp only moves it if the box would leave the screen).
                Layout();
            });
            handle.RegisterCallback<PointerUpEvent>(e =>
            {
                if (e.pointerId != dragId) return;
                int pid = dragId;
                EndDrag();
                handle.ReleasePointer(pid);
            });
            handle.RegisterCallback<PointerCaptureOutEvent>(e => { if (dragId >= 0) EndDrag(); });
        }

        /// <summary>Saves where the box was left, as fractions so it fits after a rotation.</summary>
        void EndDrag()
        {
            dragId = -1;
            box.RemoveFromClassList("magnifier-dragging");
            if (rootW <= 0 || rootH <= 0) return;
            Settings.MagnifierW = w / rootW;
            Settings.MagnifierH = h / rootH;
            float freeX = rootW - w, freeY = rootH - BarHeight - h;
            if (freeX > 0) Settings.MagnifierX = x / freeX;
            if (freeY > 0) Settings.MagnifierY = y / freeY;
        }

        /// <summary>
        /// The game panel's input mapping: screen pixels (top-left origin) to texture pixels. A tap inside the box goes
        /// to the spot it shows; anywhere else (and while off) maps straight through.
        /// </summary>
        Vector2 ScreenToPanel(Vector2 p)
        {
            if (!on || rt == null) return p;
            float u = Screen.width > 0 ? rootW / Screen.width : 0f; // panel units per screen pixel
            if (u > 0 && placed)
            {
                float px = p.x * u, py = p.y * u;
                float vx = x + Border, vy = y + BarHeight + Border, vw = w - 2 * Border, vh = h - 2 * Border;
                if (px >= vx && px < vx + vw && py >= vy && py < vy + vh)
                    p = new Vector2((srcX + (px - vx) / z) / u, (srcY + (py - vy) / z) / u);
            }
            return p * superSample;
        }
    }
}
