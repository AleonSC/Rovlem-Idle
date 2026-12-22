using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// A clip = one PNG strip of square frames in Resources/Art/Anim (made by Tools/ArtGen/anim.py).
    /// Frames are cut into Sprites once and cached.
    /// </summary>
    public sealed class Clip
    {
        public readonly string Name;
        public readonly Sprite[] Frames;
        public int Count { get { return Frames.Length; } }
        /// <summary>Frame size in px (frames are square): 48 for most clips.</summary>
        public readonly int Size;

        Clip(string name, Sprite[] frames, int size) { Name = name; Frames = frames; Size = size; }

        static readonly Dictionary<string, Clip> cache = new Dictionary<string, Clip>();

        /// <summary>Static caches survive play mode when domain reload is off: start each run clean.</summary>
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetCache() { cache.Clear(); }

        /// <summary>Null if the strip doesn't exist (callers hide the animation then).</summary>
        public static Clip Load(string name) { return Load("Anim", name); }

        /// <summary>A strip from another Art folder (e.g. BackdropFx).</summary>
        public static Clip Load(string folder, string name)
        {
            Clip clip;
            string key = folder == "Anim" ? name : folder + "/" + name;
            // Frames made by Sprite.Create die when play mode stops; without a domain reload this cache
            // outlives them and the element would show nothing. Rebuild if so.
            if (cache.TryGetValue(key, out clip) && (clip == null || clip.Frames[0] != null)) return clip;
            var tex = Art.Load(folder, name);
            if (tex != null)
            {
                int size = tex.height, n = Math.Max(1, tex.width / size);
                var frames = new Sprite[n];
                for (int i = 0; i < n; i++)
                    frames[i] = Sprite.Create(tex, new Rect(i * size, 0, size, size), new Vector2(0.5f, 0.5f), 100f, 0, SpriteMeshType.FullRect);
                clip = new Clip(name, frames, size);
            }
            cache[key] = clip;
            return clip;
        }

        /// <summary>A strip of <paramref name="n"/> frames of any size laid in rows of <paramref name="cols"/>, left to right
        /// then down (BackdropFx loops, Tools/ArtGen backdrop_fx.py _grid). Size is the frame height.</summary>
        public static Clip LoadGrid(string folder, string name, int n, int cols)
        {
            Clip clip;
            string key = folder + "/" + name + "#" + n + "x" + cols;
            if (cache.TryGetValue(key, out clip) && (clip == null || clip.Frames[0] != null)) return clip;
            var tex = Art.Load(folder, name);
            if (tex != null && n > 0 && cols > 0)
            {
                int rows = (n + cols - 1) / cols, w = tex.width / cols, h = tex.height / rows;
                var frames = new Sprite[n];
                for (int i = 0; i < n; i++) // texture rects count up from the bottom row
                    frames[i] = Sprite.Create(tex, new Rect(i % cols * w, tex.height - (i / cols + 1) * h, w, h), new Vector2(0.5f, 0.5f), 100f, 0, SpriteMeshType.FullRect);
                clip = new Clip(name, frames, h);
            }
            cache[key] = clip;
            return clip;
        }

        /// <summary>Takes a grid clip and its sheet out of memory (LoopSheets, once nothing shows it). A sheet under
        /// <paramref name="minPixels"/> stays. The next LoadGrid loads it again.</summary>
        public static void Unload(string folder, string name, int n, int cols, int minPixels)
        {
            Clip clip;
            string key = folder + "/" + name + "#" + n + "x" + cols;
            if (!cache.TryGetValue(key, out clip) || clip == null) return;
            var tex = Art.Load(folder, name);
            if (tex == null || tex.width * tex.height < minPixels) return;
            cache.Remove(key);
            foreach (var f in clip.Frames) UnityEngine.Object.Destroy(f);
            Art.Unload(folder, name);
        }
    }

    /// <summary>
    /// Plays clips on a UI element. Time comes from Tick(dt) (called by the owning panel's Refresh),
    /// or a caller can pick frames itself with Show() (e.g. the player's swing follows action progress).
    /// </summary>
    public sealed class AnimSprite : VisualElement
    {
        Clip clip;
        float time, fps;
        bool loop;
        Action onDone;
        Sprite shown;
        const int FadeRows = 8;
        /// <summary><see cref="FadeTop"/>: hidden above this height (element px), then fading in over this many; 0: off.</summary>
        float fadeCut, fadeOver;

        public Clip Current { get { return clip; } }

        public AnimSprite(int px, params string[] classes)
        {
            AddToClassList("sprite");
            AddToClassList("anim-sprite");
            foreach (var c in classes) AddToClassList(c);
            style.width = px;
            style.height = px;
            pickingMode = PickingMode.Ignore;
        }

        public void Play(Clip c, float framesPerSecond, bool looping, Action whenDone = null)
        {
            clip = c;
            fps = framesPerSecond;
            loop = looping;
            onDone = whenDone;
            time = 0;
            Show(c, 0);
        }

        /// <summary>Lets go of the clip and shows nothing, so its sheet can be unloaded.</summary>
        public void Drop()
        {
            clip = null;
            shown = null;
            if (fadeOver > 0f) MarkDirtyRepaint();
            onDone = null;
            fps = 0;
            style.backgroundImage = new StyleBackground(StyleKeyword.None);
        }

        /// <summary>Show one frame and stop clip playback.</summary>
        public void Show(Clip c, int frame)
        {
            if (c == null || c.Count == 0) return;
            if (c != clip) { clip = c; fps = 0; onDone = null; }
            ShowFrame(Math.Max(0, Math.Min(c.Count - 1, frame)));
        }

        /// <summary>Jumps playback to this many seconds in (a looping clip wraps), so loops can share a clock.</summary>
        public void Seek(float seconds)
        {
            if (clip == null || fps <= 0) return;
            time = 0;
            Tick(seconds);
        }

        public void Tick(float dt)
        {
            if (clip == null || fps <= 0) return;
            time += dt;
            int i = (int)(time * fps);
            if (i >= clip.Count)
            {
                if (loop)
                {
                    // Wrap the clock too: a loop left running for days would otherwise grow it until float steps
                    // were coarser than a frame and the timing stuttered.
                    time %= clip.Count / fps;
                    i = Math.Min(clip.Count - 1, (int)(time * fps));
                }
                else
                {
                    var done = onDone;
                    onDone = null;
                    fps = 0;
                    ShowFrame(clip.Count - 1);
                    if (done != null) done();
                    return;
                }
            }
            ShowFrame(i);
        }

        /// <summary>Hides the frame above <paramref name="cut"/> (element px from its top) and fades it in over the next
        /// <paramref name="over"/> px; 0 or less: no fade. For a scene whose host crops its top. A background image can't
        /// fade along an edge, so while on, the frame is drawn as a mesh with see-through corners.</summary>
        public void FadeTop(float cut, float over)
        {
            if (over < 1f) cut = over = 0f;
            if (cut == fadeCut && over == fadeOver) return;
            bool was = fadeOver > 0f, on = over > 0f;
            fadeCut = cut;
            fadeOver = over;
            if (on != was)
            {
                if (on) generateVisualContent += DrawFaded; else generateVisualContent -= DrawFaded;
                style.backgroundImage = on || shown == null ? new StyleBackground(StyleKeyword.None) : new StyleBackground(shown);
            }
            MarkDirtyRepaint();
        }

        void DrawFaded(MeshGenerationContext ctx)
        {
            float w = contentRect.width, h = contentRect.height;
            if (shown == null || float.IsNaN(w) || float.IsNaN(h) || w <= 0f || h <= 0f || fadeCut >= h) return;
            var tex = shown.texture;
            var r = shown.rect;
            var mesh = ctx.Allocate((FadeRows + 2) * 2, (FadeRows + 1) * 6, tex);
            var uv = mesh.uvRegion;
            for (int i = 0; i <= FadeRows + 1; i++) // rows down the fade, then the foot
            {
                float t = Mathf.Min(1f, (float)i / FadeRows);
                float y = i > FadeRows ? h : Mathf.Clamp(fadeCut + fadeOver * t, 0f, h);
                float v = uv.y + (r.yMax - r.height * y / h) / tex.height * uv.height; // textures count up from the bottom
                var tint = new Color32(255, 255, 255, (byte)Mathf.RoundToInt(255f * t * t * (3f - 2f * t)));
                mesh.SetNextVertex(new Vertex { position = new Vector3(0f, y, Vertex.nearZ), tint = tint, uv = new Vector2(uv.x + r.xMin / tex.width * uv.width, v) });
                mesh.SetNextVertex(new Vertex { position = new Vector3(w, y, Vertex.nearZ), tint = tint, uv = new Vector2(uv.x + r.xMax / tex.width * uv.width, v) });
            }
            for (int i = 0; i <= FadeRows; i++)
            {
                int a = i * 2; // the row's left corner; its right one, then the next row's two, follow (clockwise)
                mesh.SetNextIndex((ushort)a); mesh.SetNextIndex((ushort)(a + 1)); mesh.SetNextIndex((ushort)(a + 3));
                mesh.SetNextIndex((ushort)a); mesh.SetNextIndex((ushort)(a + 3)); mesh.SetNextIndex((ushort)(a + 2));
            }
        }

        void ShowFrame(int i)
        {
            var s = clip.Frames[i];
            if (s == shown) return;
            shown = s;
            if (fadeOver > 0f) { MarkDirtyRepaint(); return; }
            style.backgroundImage = new StyleBackground(s);
        }
    }
}
