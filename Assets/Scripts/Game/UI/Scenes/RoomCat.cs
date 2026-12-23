using System;
using System.Collections.Generic;
using System.Globalization;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// A cat going its round over a skill's backdrop (<see cref="CraftingCat"/>, <see cref="BarnCat"/>): each gives its art and
    /// its round, a list of steps. The clips are one grid, Art/&lt;folder&gt;/cat, listed in cat.txt, drawn facing right and mirrored
    /// here. The walk's frame goes by the distance covered (a scene px each), so its paws hold the floor.
    /// It is on its own <see cref="Layer"/> over the backdrop, in two parts: its shape filled in the page's colour
    /// (cat_solid), and the cat over that, faded like the scene (skills.uss ".room-cat"). UI Toolkit fades each element on
    /// its own, so without the filled shape the room would show through it. In the hour's light: cat.txt's "light" line (a
    /// colour per look), or <see cref="DayLight.Tint"/>. With a z in its folder it snores while it sleeps.
    /// Display only, on UI time.
    /// </summary>
    public abstract class RoomCat
    {
        const float SceneW = 432f, SceneH = 150f, ZSize = 4f; // backdrop_kit W, H
        const int Zs = 3;
        const float WalkSpeed = 14f; // scene px a second

        /// <summary>A clip's place in the grid (cat.txt).</summary>
        struct Span { public int First, Count; }

        /// <summary>One step of the routine: a clip for some seconds, moving from one spot to another (a jump arcs
        /// <see cref="Hop"/> px above the straight line). Fps over 0 loops it; 0 plays it once over the step (backwards
        /// with Back); Walk picks frames by distance. Face 1 right, -1 left, 0 keeps (a move faces its way).</summary>
        protected struct Step
        {
            public string Clip;
            public float Seconds, X0, Y0, X1, Y1, Hop, Fps;
            public int Face;
            public bool Back, Walk;
        }

        /// <summary>Writes a round step by step, starting with its nap.</summary>
        protected sealed class Round
        {
            readonly List<Step> steps = new List<Step>();

            /// <summary>A clip played over and over for some seconds, facing right (1), left (-1) or as it was (0).</summary>
            public Round Loop(string clip, float seconds, float fps, Vector2 at, int face = 0)
            {
                steps.Add(new Step { Clip = clip, Seconds = seconds, Fps = fps, X0 = at.x, Y0 = at.y, X1 = at.x, Y1 = at.y, Face = face });
                return this;
            }

            /// <summary>A clip played once over the seconds, backwards with back.</summary>
            public Round Once(string clip, float seconds, Vector2 at, bool back = false, int face = 0)
            {
                steps.Add(new Step { Clip = clip, Seconds = seconds, X0 = at.x, Y0 = at.y, X1 = at.x, Y1 = at.y, Back = back, Face = face });
                return this;
            }

            public Round Walk(Vector2 a, Vector2 b)
            {
                steps.Add(new Step { Clip = "walk", Seconds = Mathf.Abs(b.x - a.x) / WalkSpeed, X0 = a.x, Y0 = a.y, X1 = b.x, Y1 = b.y, Walk = true });
                return this;
            }

            /// <summary>Crouches, leaps ("up" or "down", hop px above the straight line) and lands.</summary>
            public Round Jump(string clip, float seconds, Vector2 a, Vector2 b, float hop)
            {
                Once("ready", 0.9f, a, false, b.x > a.x ? 1 : -1);
                steps.Add(new Step { Clip = clip, Seconds = seconds, X0 = a.x, Y0 = a.y, X1 = b.x, Y1 = b.y, Hop = hop });
                return Once("land", 0.45f, b);
            }

            public Step[] Done() { return steps.ToArray(); }
        }

        readonly Step[] routine;
        readonly float loop;

        /// <summary>What it is drawn on: the size of the backdrop, laid over it (and over the living loop).</summary>
        public readonly VisualElement Layer;
        readonly AnimSprite solid, coat;
        readonly VisualElement[] zs = new VisualElement[Zs];
        readonly float[] zAlpha = { -1f, -1f, -1f }, zX = new float[Zs], zY = new float[Zs], zS = new float[Zs], zScale = new float[Zs];
        readonly Clip solidClip, coatClip;
        readonly Dictionary<string, Span> clips = new Dictionary<string, Span>();
        Color[] light = DayLight.Tint; // per look, DayLight.Night .. Dusk
        int catW, catH, anchorX, anchorY, count, cols;
        float time;
        bool bright;
        int shownFace;
        float shownX = float.NaN, shownY, shownScale;
        float scale = -1f, offX, offY;

        /// <summary>folder: Art/&lt;folder&gt; with its cat (and z). cls: its USS class, for how strong it shows.</summary>
        protected RoomCat(string folder, string cls, Step[] routine)
        {
            this.routine = routine;
            foreach (var s in routine) loop += s.Seconds;
            Layer = Ui.Div("node-backdrop", "room-cat", cls);
            Layer.pickingMode = PickingMode.Ignore;
            LoadSpec(folder);
            solid = Part("room-cat-solid");
            coat = Part("room-cat-coat");
            if (count > 0)
            {
                solidClip = Clip.LoadGrid(folder, "cat_solid", count, cols);
                coatClip = Clip.LoadGrid(folder, "cat", count, cols);
            }
            var tex = Art.Load(folder, "z");
            for (int i = 0; i < Zs && tex != null; i++)
            {
                zs[i] = Ui.Div("backdrop-fx");
                zs[i].pickingMode = PickingMode.Ignore;
                zs[i].style.backgroundImage = new StyleBackground(tex);
                Ui.Show(zs[i], false);
                Layer.Add(zs[i]);
            }
            time = (float)new System.Random().NextDouble() * 0.75f * routine[0].Seconds; // somewhere in its first nap
        }

        /// <summary>The room behind it shows brighter (living light), so the cat does too.</summary>
        public bool Bright
        {
            set
            {
                bright = value;
                Layer.EnableInClassList("bright", value);
            }
        }

        AnimSprite Part(string cls)
        {
            var e = new AnimSprite(1, "backdrop-fx", cls); // sized in Place
            Layer.Add(e);
            return e;
        }

        void LoadSpec(string folder)
        {
            var spec = Resources.Load<TextAsset>("Art/" + folder + "/cat");
            if (spec == null) return;
            foreach (var raw in spec.text.Split('\n'))
            {
                var f = raw.Trim().Split(' ');
                if (f.Length == 7 && f[0] == "sheet")
                {
                    catW = Num(f[1]); catH = Num(f[2]); anchorX = Num(f[3]); anchorY = Num(f[4]); count = Num(f[5]); cols = Num(f[6]);
                }
                else if (f.Length == 5 && f[0] == "light")
                {
                    light = new Color[4];
                    for (int i = 0; i < 4; i++) if (!ColorUtility.TryParseHtmlString(f[1 + i], out light[i])) light[i] = Color.white;
                }
                else if (f.Length == 4 && f[0] == "clip") clips[f[1]] = new Span { First = Num(f[2]), Count = Num(f[3]) };
            }
        }

        static int Num(string s) { return int.Parse(s, CultureInfo.InvariantCulture); }

        public void Tick(float delta)
        {
            if (coatClip == null || solidClip == null) return;
            time = (time + Mathf.Min(delta, 0.1f)) % loop;
            if (!SceneKit.Fit(Layer, SceneW, SceneH, out scale, out offX, out offY)) return;
            // Where in the routine it is.
            float t = time;
            int face = -1;
            Step step = routine[0];
            foreach (var s in routine)
            {
                if (s.Face != 0) face = s.Face;
                else if (s.X1 != s.X0) face = s.X1 > s.X0 ? 1 : -1;
                step = s;
                if (t < s.Seconds) break;
                t -= s.Seconds;
            }
            float u = Mathf.Clamp01(t / step.Seconds);
            float x = Mathf.Round(Mathf.Lerp(step.X0, step.X1, u));
            float y = Mathf.Round(Mathf.Lerp(step.Y0, step.Y1, u) - step.Hop * 4f * u * (1f - u));
            Span span;
            if (!clips.TryGetValue(step.Clip, out span)) return;
            int frame;
            if (step.Walk) frame = Mathf.RoundToInt(Mathf.Abs(x - step.X0)) % span.Count;
            else if (step.Fps > 0f) frame = Mathf.FloorToInt(t * step.Fps) % span.Count;
            else
            {
                frame = Mathf.Min(span.Count - 1, Mathf.FloorToInt(u * span.Count));
                if (step.Back) frame = span.Count - 1 - frame;
            }
            solid.Show(solidClip, span.First + frame);
            coat.Show(coatClip, span.First + frame);
            Turn(face);
            Stand(x, y);
            Tint();
            Snore(step.Clip == "sleep", x, y, face);
        }

        /// <summary>Faces right as drawn, or left mirrored round its feet (the frame's middle).</summary>
        void Turn(int face)
        {
            if (face == shownFace) return;
            shownFace = face;
            var s = new Scale(new Vector2(face > 0 ? 1f : -1f, 1f));
            solid.style.scale = s;
            coat.style.scale = s;
        }

        /// <summary>Its feet at (x, y), whole scene px (change-only).</summary>
        void Stand(float x, float y)
        {
            if (x == shownX && y == shownY && scale == shownScale) return;
            shownX = x; shownY = y; shownScale = scale;
            Place(solid, x - anchorX, y - anchorY, catW, catH);
            Place(coat, x - anchorX, y - anchorY, catW, catH);
        }

        void Place(VisualElement e, float x, float y, float w, float h)
        {
            SceneKit.Move(e, offX + x * scale, offY + y * scale);
            SceneKit.Size(e, w * scale, h * scale);
        }

        /// <summary>The hour's light on its fur (noon while day and night are off).</summary>
        void Tint()
        {
            int a, b;
            float t;
            DayLight.LookNow(out a, out b, out t);
            SceneKit.Tint(coat, Color.Lerp(light[a], light[b], Mathf.Round(t * 32f) / 32f));
        }

        /// <summary>Z's rising off its head while it sleeps, one after another, drifting, growing and fading (change-only).</summary>
        void Snore(bool asleep, float x, float y, int face)
        {
            for (int i = 0; i < Zs && zs[i] != null; i++)
            {
                var e = zs[i];
                float p = (time * 0.4f + i / (float)Zs) % 1f;
                float a = asleep ? Mathf.Round(Mathf.Sin(Mathf.PI * p) * 16f) / 16f * (bright ? 0.55f : 0.3f) : 0f; // as faint as the cat (.room-cat-coat)
                if (a != zAlpha[i])
                {
                    zAlpha[i] = a;
                    e.style.opacity = a;
                    Ui.Show(e, a > 0f);
                }
                if (a <= 0f) continue;
                float size = p < 0.5f ? ZSize : ZSize * 2f;
                float zx = Mathf.Round(x + face * (8f + p * 6f) + Mathf.Sin(p * 6f + i) * 1.5f - size / 2f);
                float zy = Mathf.Round(y - 13f - p * 16f - size / 2f);
                if (zx == zX[i] && zy == zY[i] && size == zS[i] && scale == zScale[i]) continue;
                zX[i] = zx; zY[i] = zy; zS[i] = size; zScale[i] = scale;
                Place(e, zx, zy, size, size);
            }
        }
    }
}
