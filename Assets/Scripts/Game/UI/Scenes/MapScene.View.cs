using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The map's camera, fog and minimap. The world (WorldMap, 60x45) is bigger than the card: drag to move, the wheel
    /// or a pinch to zoom (around the pointer), + / - and a button that brings Homeland back in view. It opens fitted to
    /// Homeland. Fog (a soft texture over the canvas, from Cartography.Revealed) hides what the player hasn't reached;
    /// tile overlays are made only for revealed tiles, as the fog lifts. The minimap (bottom right) shows the world, the
    /// fog and the view; a click on it centres the view there. Past the map's edges lies the rim (WorldEdge: the ice wall
    /// and the firmament, Art/Ui/world_rim, <see cref="WorldEdge.Rim"/> tiles a side): the camera can look out over it,
    /// and the fog covers it too until the map's border is charted (MapScene.Edge.cs). Zoomed right out, a card of another
    /// shape than the world shows more: the firmament (Art/Ui/world_sky, repeated) and the fog run on to its edges.
    /// </summary>
    public sealed partial class MapScene
    {
        const int FogPx = 8; // fog texture pixels per tile (bilinear: soft edges)
        const float MaxScale = 8f; // 80 px a tile
        const int SkyStep = 4, MaxSky = 40; // tiles of sky past the rim: grown in steps, up to this a side
        const float DragSlop = 6f; // px a press may move and still be a click

        VisualElement sky, fog, zoom, mini, miniFog, miniView;
        Texture2D fogTex, skyArt;
        int skyX, skyY; // tiles of sky and fog past the rim, left and right, top and bottom (GrowSky)
        bool[] revealed;
        long revealStamp;
        float scale = 1f, panX, panY;
        bool viewSet, dragged;
        readonly Dictionary<int, Vector2> pointers = new Dictionary<int, Vector2>();
        Vector2 pressAt;
        float pinchFrom;
        static float[] fogNoise;
        static int noiseX, noiseY; // the skyX, skyY fogNoise was made for

        void BuildView()
        {
            sky = Ui.Div("map-sky");
            skyArt = Art.Load("Ui", "world_sky");
            if (skyArt != null) sky.style.backgroundImage = new StyleBackground(skyArt);
            Ui.NoPicking(sky);
            view.Insert(0, sky); // behind the map and its rim
            fog = Ui.Div("map-fog");
            Ui.NoPicking(fog);
            OverRim(fog); // the fog covers the rim too (and the sky past it: GrowSky)
            canvas.Add(fog);
            view.RegisterCallback<PointerDownEvent>(OnDown, TrickleDown.TrickleDown);
            view.RegisterCallback<PointerMoveEvent>(OnMove, TrickleDown.TrickleDown);
            view.RegisterCallback<PointerUpEvent>(OnUp, TrickleDown.TrickleDown);
            view.RegisterCallback<PointerLeaveEvent>(e => pointers.Clear());
            view.RegisterCallback<WheelEvent>(e =>
            {
                ZoomAt(e.delta.y > 0 ? 1 / 1.25f : 1.25f, e.localMousePosition);
                e.StopPropagation();
            });

            // Three alike, one under the other (the constructor puts them at the right of the top row).
            zoom = Ui.Div("map-zoom");
            zoom.Add(Ui.IconBtn("icon_plus", () => ZoomAt(1.5f, ViewCentre()), "Closer", "map-zoom-btn"));
            zoom.Add(Ui.IconBtn("icon_minus", () => ZoomAt(1 / 1.5f, ViewCentre()), "Further out", "map-zoom-btn"));
            zoom.Add(Ui.IconBtn(Art.Skill(Cartography.SkillId), FitHome, "Back to Homeland", "map-zoom-btn", "map-zoom-art"));

            mini = Ui.Div("map-mini");
            var miniMap = Ui.Div("map-mini-map");
            miniMap.style.backgroundImage = canvas.style.backgroundImage;
            mini.Add(miniMap);
            miniFog = Ui.Div("map-mini-fog");
            OverRim(miniFog); // its texture runs over the rim; the minimap shows the map alone
            mini.Add(miniFog);
            miniView = Ui.Div("map-mini-view");
            mini.Add(miniView);
            foreach (var el in new[] { miniMap, miniFog, miniView }) Ui.NoPicking(el);
            HoverCard.Hint(mini, "The whole world. Click to look there");
            mini.RegisterCallback<PointerDownEvent>(e =>
            {
                float w = mini.layout.width, h = mini.layout.height;
                if (w <= 0 || h <= 0) return;
                CentreOn(e.localPosition.x / w * WorldW, e.localPosition.y / h * WorldH);
                e.StopPropagation();
            });
            Root.Add(mini);
        }

        static float WorldW { get { return WorldMap.Cols * TilePx; } }
        static float WorldH { get { return WorldMap.Rows * TilePx; } }
        /// <summary>The map and its rim (the camera's bounds), and the rim's width, in map pixels.</summary>
        static float ExtW { get { return (WorldMap.Cols + 2 * WorldEdge.Rim) * TilePx; } }
        static float ExtH { get { return (WorldMap.Rows + 2 * WorldEdge.Rim) * TilePx; } }
        static float RimPx { get { return WorldEdge.Rim * TilePx; } }

        /// <summary>Sizes a child of the canvas (or the minimap) to cover the map and its rim.</summary>
        static void OverRim(VisualElement el) { Over(el, WorldEdge.Rim, WorldEdge.Rim); }

        /// <summary>Sizes a child of the canvas (or the minimap) to cover the map and this many tiles past its sides.</summary>
        static void Over(VisualElement el, int past, int pastY)
        {
            el.style.left = Length.Percent(-100f * past / WorldMap.Cols);
            el.style.top = Length.Percent(-100f * pastY / WorldMap.Rows);
            el.style.width = Length.Percent(100f * (WorldMap.Cols + 2 * past) / WorldMap.Cols);
            el.style.height = Length.Percent(100f * (WorldMap.Rows + 2 * pastY) / WorldMap.Rows);
        }

        /// <summary>Makes the sky and the fog reach the view's edges when zoomed right out. Only ever grows, so opening
        /// the drawer or resizing seldom repaints the fog.</summary>
        void GrowSky()
        {
            float min = MinScale();
            int x = Mathf.Max(skyX, SkyTiles(ViewW / min - ExtW)), y = Mathf.Max(skyY, SkyTiles(ViewH / min - ExtH));
            if (x == skyX && y == skyY) return;
            skyX = x;
            skyY = y;
            if (revealed != null) PaintFog(); // else RefreshFog paints it
        }

        /// <summary>Tiles of sky each side needs to fill this gap (map pixels, both sides together).</summary>
        static int SkyTiles(float gap)
        {
            return gap < 1 ? 0 : Mathf.Min(MaxSky, Mathf.CeilToInt((gap / 2 / TilePx + 0.5f) / SkyStep) * SkyStep);
        }

        float ViewW { get { return view.resolvedStyle.width; } }
        float ViewH { get { return view.resolvedStyle.height; } }
        Vector2 ViewCentre() { return new Vector2(ViewW / 2, ViewH / 2); }

        /// <summary>The whole world and its rim fit the view at this scale (the furthest out you can zoom).</summary>
        float MinScale()
        {
            float w = ViewW, h = ViewH;
            if (float.IsNaN(w) || w <= 0 || float.IsNaN(h) || h <= 0) return 0.5f;
            return Mathf.Min(w / ExtW, h / ExtH);
        }

        /// <summary>Homeland fills the view, as the map did before the world grew.</summary>
        void FitHome()
        {
            float w = ViewW, h = ViewH;
            if (float.IsNaN(w) || w <= 0 || float.IsNaN(h) || h <= 0) return;
            float hw = WorldMap.HomeCols * TilePx, hh = WorldMap.HomeRows * TilePx;
            scale = Mathf.Min(w / hw, h / hh);
            if (scale >= 3) scale = Mathf.Floor(scale);
            CentreOn((WorldMap.HomeCol + WorldMap.HomeCols / 2f) * TilePx, (WorldMap.HomeRow + WorldMap.HomeRows / 2f) * TilePx);
            viewSet = true;
        }

        /// <summary>Put this world point (map pixels) in the middle of the view.</summary>
        void CentreOn(float x, float y)
        {
            panX = ViewW / 2 - x * scale;
            panY = ViewH / 2 - y * scale;
            ApplyView();
        }

        void ZoomAt(float factor, Vector2 at)
        {
            float to = Mathf.Clamp(scale * factor, MinScale(), MaxScale);
            if (System.Math.Abs(to - scale) < 0.0001f) return;
            float wx = (at.x - panX) / scale, wy = (at.y - panY) / scale;
            scale = to;
            panX = at.x - wx * scale;
            panY = at.y - wy * scale;
            ApplyView();
        }

        /// <summary>Sizes and places the canvas (the map; the rim hangs off its edges): the world and its rim never
        /// leave a gap at an edge (centred when they're smaller than the view), and the minimap's box follows.</summary>
        void ApplyView()
        {
            float w = ViewW, h = ViewH;
            if (float.IsNaN(w) || w <= 0 || float.IsNaN(h) || h <= 0) return;
            GrowSky();
            scale = Mathf.Clamp(scale, MinScale(), MaxScale);
            float cw = WorldW * scale, ch = WorldH * scale, ew = ExtW * scale, eh = ExtH * scale, rim = RimPx * scale;
            panX = (ew <= w ? (w - ew) / 2 : Mathf.Clamp(panX - rim, w - ew, 0)) + rim;
            panY = (eh <= h ? (h - eh) / 2 : Mathf.Clamp(panY - rim, h - eh, 0)) + rim;
            canvas.style.left = Mathf.Round(panX);
            canvas.style.top = Mathf.Round(panY);
            canvas.style.width = Mathf.Round(cw);
            canvas.style.height = Mathf.Round(ch);
            float skyW = skyX * TilePx * scale, skyH = skyY * TilePx * scale;
            sky.style.left = Mathf.Round(panX - rim - skyW);
            sky.style.top = Mathf.Round(panY - rim - skyH);
            sky.style.width = Mathf.Round(ew + 2 * skyW);
            sky.style.height = Mathf.Round(eh + 2 * skyH);
            if (skyArt != null) sky.style.backgroundSize = new BackgroundSize(skyArt.width * scale, skyArt.height * scale);
            Ui.Show(areaNames, scale * TilePx >= MinNameTile);
            marker.style.width = 12 * Mathf.Max(1, scale);
            marker.style.height = 16 * Mathf.Max(1, scale);
            miniView.style.left = Length.Percent(100f * Mathf.Max(0, -panX) / cw);
            miniView.style.top = Length.Percent(100f * Mathf.Max(0, -panY) / ch);
            miniView.style.width = Length.Percent(100f * Mathf.Min(1, w / cw));
            miniView.style.height = Length.Percent(100f * Mathf.Min(1, h / ch));
        }

        // ---------------- Drag and pinch ----------------

        void OnDown(PointerDownEvent e)
        {
            if (e.button != 0 && e.pointerType == UnityEngine.UIElements.PointerType.mouse) return;
            pointers[e.pointerId] = e.localPosition;
            if (pointers.Count == 1) { dragged = false; pressAt = e.localPosition; }
            if (pointers.Count == 2) pinchFrom = PinchSpan();
        }

        void OnMove(PointerMoveEvent e)
        {
            Vector2 last;
            if (!pointers.TryGetValue(e.pointerId, out last)) return;
            Vector2 now = e.localPosition;
            pointers[e.pointerId] = now;
            if (pointers.Count >= 2)
            {
                float span = PinchSpan();
                if (pinchFrom > 1 && span > 1) ZoomAt(span / pinchFrom, PinchMid());
                pinchFrom = span;
                dragged = true;
                return;
            }
            if (!dragged && (now - pressAt).magnitude < DragSlop) return;
            dragged = true;
            panX += now.x - last.x;
            panY += now.y - last.y;
            ApplyView();
        }

        void OnUp(PointerUpEvent e) { pointers.Remove(e.pointerId); }

        float PinchSpan()
        {
            Vector2 a = Vector2.zero, b = Vector2.zero;
            int i = 0;
            foreach (var p in pointers.Values) { if (i == 0) a = p; else if (i == 1) b = p; i++; }
            return (a - b).magnitude;
        }

        Vector2 PinchMid()
        {
            Vector2 sum = Vector2.zero;
            int i = 0;
            foreach (var p in pointers.Values) { if (i < 2) sum += p; i++; }
            return sum / 2;
        }

        // ---------------- Fog ----------------

        /// <summary>Lifts the fog where the player has charted (land or sea): makes the overlays of newly revealed tiles
        /// and repaints the fog texture. Cheap to call: only works when the charted counts move.</summary>
        void RefreshFog()
        {
            var st = game.State;
            if (!new Stamp().Add(st.MapCharted.Count).Add(st.SeaCharted.Count).Changed(ref revealStamp) && revealed != null) return;
            revealed = Cartography.Revealed(st);
            for (int t = 0; t < WorldMap.Tiles; t++) if (revealed[t] && tiles[t] == null) MakeTile(t);
            PaintFog();
            mapStamp = 0;
            queueStamp = 0;
        }

        /// <summary>The fog texture covers the map, its rim and the sky past it (<see cref="GrowSky"/>): out there it
        /// clears where the map's border next to it is revealed.</summary>
        void PaintFog()
        {
            int past = WorldEdge.Rim + skyX, pastY = WorldEdge.Rim + skyY;
            int w = (WorldMap.Cols + 2 * past) * FogPx, h = (WorldMap.Rows + 2 * pastY) * FogPx;
            if (fogTex == null || fogTex.width != w || fogTex.height != h)
            {
                if (fogTex != null) Object.Destroy(fogTex);
                fogTex = new Texture2D(w, h, TextureFormat.RGBA32, false) { filterMode = FilterMode.Bilinear, wrapMode = TextureWrapMode.Clamp };
                fog.style.backgroundImage = new StyleBackground(fogTex);
                miniFog.style.backgroundImage = new StyleBackground(fogTex);
                Over(fog, past, pastY);
                Over(miniFog, past, pastY);
            }
            if (fogNoise == null || noiseX != skyX || noiseY != skyY)
            {
                noiseX = skyX;
                noiseY = skyY;
                fogNoise = Noise(w, h, skyX * FogPx, skyY * FogPx);
            }
            var px = new Color32[w * h];
            for (int y = 0; y < h; y++)
                for (int x = 0; x < w; x++)
                {
                    // Bilinear between tile centres (1 = fog), then broken up by cloud noise so the edge reads as mist.
                    float tx = (x + 0.5f) / FogPx - 0.5f, ty = (y + 0.5f) / FogPx - 0.5f;
                    int c0 = Mathf.FloorToInt(tx), r0 = Mathf.FloorToInt(ty);
                    float fx = tx - c0, fy = ty - r0;
                    float a = Mathf.Lerp(Mathf.Lerp(Fog(c0, r0), Fog(c0 + 1, r0), fx), Mathf.Lerp(Fog(c0, r0 + 1), Fog(c0 + 1, r0 + 1), fx), fy);
                    float n = fogNoise[y * w + x];
                    a = Mathf.Clamp01((a - 0.5f + (n - 0.5f) * 0.55f) * 2.2f + 0.5f);
                    byte shade = (byte)(18 + n * 22);
                    // Texture rows run bottom up.
                    px[(h - 1 - y) * w + x] = new Color32((byte)(shade + 6), (byte)(shade + 3), shade, (byte)(a * 236));
                }
            fogTex.SetPixels32(px);
            fogTex.Apply(false);
        }

        /// <summary>1 for fog at a tile of the fog texture (its columns and rows start past the rim, at the sky's corner);
        /// the rim and the sky take the map's nearest border tile.</summary>
        float Fog(int c, int r)
        {
            return revealed[WorldEdge.BorderTile(c - WorldEdge.Rim - skyX, r - WorldEdge.Rim - skyY)] ? 0 : 1;
        }

        /// <summary>Cloud noise, starting (ox, oy) px before the rim's corner so the clouds stay put as the sky grows.</summary>
        static float[] Noise(int w, int h, int ox, int oy)
        {
            var n = new float[w * h];
            for (int y = 0; y < h; y++)
                for (int x = 0; x < w; x++)
                    n[y * w + x] = Value(x - ox, y - oy, FogPx * 1.6f) * 0.6f + Value(x - ox, y - oy, FogPx * 0.5f) * 0.4f;
            return n;
        }

        static float Value(int x, int y, float cell)
        {
            float gx = x / cell, gy = y / cell;
            int x0 = Mathf.FloorToInt(gx), y0 = Mathf.FloorToInt(gy);
            float fx = gx - x0, fy = gy - y0;
            fx = fx * fx * (3 - 2 * fx);
            fy = fy * fy * (3 - 2 * fy);
            return Mathf.Lerp(Mathf.Lerp(Hash(x0, y0), Hash(x0 + 1, y0), fx), Mathf.Lerp(Hash(x0, y0 + 1), Hash(x0 + 1, y0 + 1), fx), fy);
        }

        static float Hash(int x, int y)
        {
            uint h = unchecked((uint)(x * 374761393 + y * 668265263));
            h = unchecked((h ^ (h >> 13)) * 1274126177u);
            return (h ^ (h >> 16)) / (float)uint.MaxValue;
        }
    }
}
