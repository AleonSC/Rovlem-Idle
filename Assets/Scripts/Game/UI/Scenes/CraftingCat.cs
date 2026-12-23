using System;
using System.Collections.Generic;
using System.Globalization;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The workshop cat on Crafting's backdrop: it naps on the floor by the barrel with z's drifting up, wakes, stretches,
    /// wanders off sniffing the bench leg and the rug, springs onto the bench, sniffs about, leaps to the window sill and
    /// sits watching outside, naps there a while, then goes back the way it came, sits looking at you and curls up again.
    /// Its clips are one grid, Art/Workshop/cat, listed in cat.txt (Tools/ArtGen art/workshop_cat.py), drawn facing right
    /// and mirrored here. The walk's frame goes by the distance covered (a scene px each), so its paws hold the floor.
    /// It is on its own <see cref="Layer"/> over the backdrop, in two parts: its shape filled in the page's colour
    /// (cat_solid), and the cat over that, faded like the scene (skills.uss ".craft-cat"). UI Toolkit fades each element on
    /// its own, so without the filled shape the room would show through it. Tinted for the hour (<see cref="DayLight.Tint"/>).
    /// Display only, on UI time.
    /// </summary>
    public sealed class CraftingCat
    {
        const float SceneW = 432f, SceneH = 150f, ZSize = 4f; // backdrop_kit W, H
        const int Zs = 3;
        const float WalkSpeed = 14f; // scene px a second

        /// <summary>A clip's place in the grid (cat.txt).</summary>
        struct Span { public int First, Count; }

        /// <summary>One step of the routine: a clip for some seconds, moving from one spot to another (a jump arcs
        /// <see cref="Hop"/> px above the straight line). Fps over 0 loops it; 0 plays it once over the step (backwards
        /// with Back); Walk picks frames by distance. Face 1 right, -1 left, 0 keeps (a move faces its way).</summary>
        struct Step
        {
            public string Clip;
            public float Seconds, X0, Y0, X1, Y1, Hop, Fps;
            public int Face;
            public bool Back, Walk;
        }

        // Where it goes (workshop.py: FLOOR 128, the bench top 88, the sill 72; living_crafting.py keeps to them).
        static readonly Vector2 Nap = new Vector2(338, 128), BenchLeg = new Vector2(300, 128), Rug = new Vector2(250, 128),
            Below = new Vector2(230, 128), Bench = new Vector2(206, 88), BenchEnd = new Vector2(160, 88), Sill = new Vector2(92, 72);

        static readonly Step[] Routine = Build();

        static Step[] Build()
        {
            var r = new List<Step>();
            Action<string, float, float, Vector2, int> loop = (clip, seconds, fps, at, face) =>
                r.Add(new Step { Clip = clip, Seconds = seconds, Fps = fps, X0 = at.x, Y0 = at.y, X1 = at.x, Y1 = at.y, Face = face });
            Action<string, float, Vector2, bool> once = (clip, seconds, at, back) =>
                r.Add(new Step { Clip = clip, Seconds = seconds, X0 = at.x, Y0 = at.y, X1 = at.x, Y1 = at.y, Back = back });
            Action<Vector2, Vector2> walk = (a, b) =>
                r.Add(new Step { Clip = "walk", Seconds = Mathf.Abs(b.x - a.x) / WalkSpeed, X0 = a.x, Y0 = a.y, X1 = b.x, Y1 = b.y, Walk = true });
            Action<string, float, Vector2, Vector2, float> jump = (clip, seconds, a, b, hop) =>
            {
                r.Add(new Step { Clip = "ready", Seconds = 0.9f, X0 = a.x, Y0 = a.y, X1 = a.x, Y1 = a.y, Face = b.x > a.x ? 1 : -1 });
                r.Add(new Step { Clip = clip, Seconds = seconds, X0 = a.x, Y0 = a.y, X1 = b.x, Y1 = b.y, Hop = hop });
                once("land", 0.45f, b, false);
            };
            loop("sleep", 40f, 4f, Nap, -1);
            once("curl", 0.9f, Nap, true); // wakes
            loop("sit", 2f, 8f, Nap, 0);
            once("rise", 0.6f, Nap, false);
            once("stretch", 2.6f, Nap, false);
            loop("stand", 0.75f, 8f, Nap, 0);
            walk(Nap, BenchLeg);
            once("sniff", 2.4f, BenchLeg, false);
            walk(BenchLeg, Rug);
            once("sniff", 2.4f, Rug, false);
            walk(Rug, Below);
            jump("up", 0.6f, Below, Bench, 15f);
            once("sniff", 2.4f, Bench, false);
            walk(Bench, BenchEnd);
            loop("stand", 1.5f, 8f, BenchEnd, 0);
            jump("up", 0.65f, BenchEnd, Sill, 14f);
            loop("stand", 0.75f, 8f, Sill, 0);
            loop("look", 15f, 8f, Sill, 0);
            once("rise", 0.5f, Sill, true); // sits
            loop("sit", 2f, 8f, Sill, 0);
            once("curl", 1.1f, Sill, false);
            loop("sleep", 28f, 4f, Sill, 0);
            once("curl", 0.9f, Sill, true);
            loop("sit", 1f, 8f, Sill, 0);
            once("rise", 0.6f, Sill, false);
            once("stretch", 2.6f, Sill, false);
            loop("front", 1f, 8f, Sill, 0); // turns round
            jump("down", 0.6f, Sill, BenchEnd, 13f);
            walk(BenchEnd, Bench);
            jump("down", 0.6f, Bench, Below, 14f);
            walk(Below, Nap);
            loop("front", 5f, 8f, Nap, 0); // sits looking at you
            loop("sit", 1f, 8f, Nap, -1);
            once("curl", 1.1f, Nap, false);
            return r.ToArray();
        }

        static readonly float Loop = Total();

        static float Total()
        {
            float t = 0f;
            foreach (var s in Routine) t += s.Seconds;
            return t;
        }

        /// <summary>What it is drawn on: the size of the backdrop, laid over it (and over the living loop).</summary>
        public readonly VisualElement Layer;
        readonly AnimSprite solid, coat;
        readonly VisualElement[] zs = new VisualElement[Zs];
        readonly float[] zAlpha = { -1f, -1f, -1f }, zX = new float[Zs], zY = new float[Zs], zS = new float[Zs], zScale = new float[Zs];
        readonly Clip solidClip, coatClip;
        readonly Dictionary<string, Span> clips = new Dictionary<string, Span>();
        int catW, catH, anchorX, anchorY, count, cols;
        float time;
        bool bright;
        int shownFace;
        float shownX = float.NaN, shownY, shownScale;
        float scale = -1f, offX, offY;

        public CraftingCat()
        {
            Layer = Ui.Div("node-backdrop", "craft-cat");
            Layer.pickingMode = PickingMode.Ignore;
            LoadSpec();
            solid = Part("craft-cat-solid");
            coat = Part("craft-cat-coat");
            if (count > 0)
            {
                solidClip = Clip.LoadGrid("Workshop", "cat_solid", count, cols);
                coatClip = Clip.LoadGrid("Workshop", "cat", count, cols);
            }
            var tex = Art.Load("Workshop", "z");
            for (int i = 0; i < Zs; i++)
            {
                zs[i] = Ui.Div("backdrop-fx");
                zs[i].pickingMode = PickingMode.Ignore;
                if (tex != null) zs[i].style.backgroundImage = new StyleBackground(tex);
                Ui.Show(zs[i], false);
                Layer.Add(zs[i]);
            }
            time = (float)new System.Random().NextDouble() * 30f; // somewhere in its first nap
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

        void LoadSpec()
        {
            var spec = Resources.Load<TextAsset>("Art/Workshop/cat");
            if (spec == null) return;
            foreach (var raw in spec.text.Split('\n'))
            {
                var f = raw.Trim().Split(' ');
                if (f.Length == 7 && f[0] == "sheet")
                {
                    catW = Num(f[1]); catH = Num(f[2]); anchorX = Num(f[3]); anchorY = Num(f[4]); count = Num(f[5]); cols = Num(f[6]);
                }
                else if (f.Length == 4 && f[0] == "clip") clips[f[1]] = new Span { First = Num(f[2]), Count = Num(f[3]) };
            }
        }

        static int Num(string s) { return int.Parse(s, CultureInfo.InvariantCulture); }

        public void Tick(float delta)
        {
            if (coatClip == null || solidClip == null) return;
            time = (time + Mathf.Min(delta, 0.1f)) % Loop;
            if (!SceneKit.Fit(Layer, SceneW, SceneH, out scale, out offX, out offY)) return;
            // Where in the routine it is.
            float t = time;
            int face = -1;
            Step step = Routine[0];
            foreach (var s in Routine)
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

        /// <summary>The hour's light on its fur (DayLight.Tint; noon while day and night are off).</summary>
        void Tint()
        {
            int a, b;
            float t;
            DayLight.LookNow(out a, out b, out t);
            SceneKit.Tint(coat, Color.Lerp(DayLight.Tint[a], DayLight.Tint[b], Mathf.Round(t * 32f) / 32f));
        }

        /// <summary>Z's rising off its head while it sleeps, one after another, drifting, growing and fading (change-only).</summary>
        void Snore(bool asleep, float x, float y, int face)
        {
            for (int i = 0; i < Zs; i++)
            {
                var e = zs[i];
                float p = (time * 0.4f + i / (float)Zs) % 1f;
                float a = asleep ? Mathf.Round(Mathf.Sin(Mathf.PI * p) * 16f) / 16f * (bright ? 0.55f : 0.3f) : 0f; // as faint as the cat (.craft-cat-coat)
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
