using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The workshop cat on Crafting's backdrop (mockup "Crafting skill background mockup"): it naps on the floor by the
    /// barrel with z's drifting up, wakes, stretches, wanders off sniffing the bench leg and the rug, hops onto the
    /// bench, sniffs about, jumps to the window sill and sits watching outside, naps there a while, then goes back the
    /// way it came to its spot and curls up again. Poses: Art/Workshop (Tools/ArtGen art/workshop.py: cat_&lt;pose&gt;_&lt;l|r&gt;,
    /// feet at <see cref="AnchorX"/>, <see cref="AnchorY"/>), tinted for the hour (<see cref="DayLight.Tint"/>). Built
    /// inside SkillPanel's backdrop element, over the window light, so its opacity and cropping apply. Display only, on
    /// UI time.
    /// </summary>
    public sealed class CraftingCat
    {
        // Scene and sprite sizes in scene px (workshop.py: backdrop_kit W, H; CAT_W, CAT_H, CAT_AX, CAT_AY).
        const float SceneW = 432f, SceneH = 150f, CatW = 41f, CatH = 32f, AnchorX = 20f, AnchorY = 24f, ZSize = 4f;
        const int Zs = 3;

        enum Pose { Sleep, Sit, Stand, Stretch, Walk, Sniff, Jump, Look }

        /// <summary>One step of the routine: a pose for some seconds, moving from one spot to another (a jump arcs
        /// <see cref="Hop"/> px above the straight line); Face 1 right, -1 left, 0 keeps (a move faces its way).</summary>
        struct Step
        {
            public Pose Pose;
            public float Seconds, X0, Y0, X1, Y1, Hop;
            public int Face;
        }

        // Where it goes (workshop.py: FLOOR 128, the bench top 88, the sill 72).
        static readonly Vector2 Nap = new Vector2(338, 128), BenchLeg = new Vector2(300, 128), Rug = new Vector2(240, 128),
            Below = new Vector2(214, 128), Bench = new Vector2(204, 88), BenchEnd = new Vector2(160, 88), Sill = new Vector2(92, 72);
        const float WalkSpeed = 9f; // px a second

        static readonly Step[] Routine = Build();

        static Step[] Build()
        {
            var r = new System.Collections.Generic.List<Step>();
            System.Action<Pose, float, Vector2, Vector2, int, float> add = (p, s, a, b, f, h) =>
                r.Add(new Step { Pose = p, Seconds = s, X0 = a.x, Y0 = a.y, X1 = b.x, Y1 = b.y, Face = f, Hop = h });
            System.Action<Pose, float, Vector2, int> stay = (p, s, a, f) => add(p, s, a, a, f, 0f);
            System.Action<Vector2, Vector2> walk = (a, b) => add(Pose.Walk, Mathf.Sqrt((b.x - a.x) * (b.x - a.x) + (b.y - a.y) * (b.y - a.y)) / WalkSpeed, a, b, 0, 0f);
            stay(Pose.Sleep, 40f, Nap, -1);
            stay(Pose.Sit, 1.5f, Nap, 0);
            stay(Pose.Stand, 1.5f, Nap, 0);
            stay(Pose.Stretch, 2.5f, Nap, 0);
            walk(Nap, BenchLeg);
            stay(Pose.Sniff, 2.5f, BenchLeg, 0);
            walk(BenchLeg, Rug);
            stay(Pose.Sniff, 2.5f, Rug, 0);
            walk(Rug, Below);
            stay(Pose.Sit, 0.6f, Below, 0);
            add(Pose.Jump, 0.8f, Below, Bench, 0, 8f);
            stay(Pose.Sniff, 2.5f, Bench, 0);
            walk(Bench, BenchEnd);
            stay(Pose.Sit, 0.6f, BenchEnd, 0);
            add(Pose.Jump, 0.9f, BenchEnd, Sill, 0, 10f);
            stay(Pose.Stand, 1f, Sill, 0);
            stay(Pose.Look, 14f, Sill, 0);
            stay(Pose.Sit, 1f, Sill, 1);
            stay(Pose.Sleep, 30f, Sill, 1);
            stay(Pose.Stand, 1.5f, Sill, 0);
            stay(Pose.Stretch, 2f, Sill, 0);
            stay(Pose.Sit, 0.6f, Sill, 0);
            add(Pose.Jump, 0.9f, Sill, BenchEnd, 0, 6f);
            walk(BenchEnd, Bench);
            stay(Pose.Sit, 0.6f, Bench, 0);
            add(Pose.Jump, 0.8f, Bench, Below, 0, 6f);
            walk(Below, Nap);
            stay(Pose.Sit, 1.5f, Nap, -1);
            return r.ToArray();
        }

        static readonly float Loop = Total();

        static float Total()
        {
            float t = 0f;
            foreach (var s in Routine) t += s.Seconds;
            return t;
        }

        VisualElement host;
        readonly VisualElement cat;
        readonly VisualElement[] zs = new VisualElement[Zs];
        readonly float[] zAlpha = { -1f, -1f, -1f }, zX = new float[Zs], zY = new float[Zs], zS = new float[Zs], zScale = new float[Zs];
        float time;
        string shown;
        /// <summary>The sprite name for the pose, frame and facing it was made for (<see cref="Tick"/>).</summary>
        string texName;
        Pose texPose = (Pose)(-1);
        int texFrame = -1, texFace;
        static readonly int[] LookSwing = { 0, 1, 2, 3, 2, 1 };
        float shownX = float.NaN, shownY, shownScale;
        Color tintShown = new Color(0f, 0f, 0f, 0f);
        float scale = -1f, offX, offY;

        public CraftingCat(VisualElement backdrop)
        {
            host = backdrop;
            cat = Layer();
            for (int i = 0; i < Zs; i++)
            {
                zs[i] = Layer();
                var t = Art.Load("Workshop", "z");
                if (t != null) zs[i].style.backgroundImage = new StyleBackground(t);
            }
            time = (float)new System.Random().NextDouble() * 30f; // somewhere in its first nap
        }

        /// <summary>Moves the cat (and its snores) onto another layer of the same size: the living light loop while
        /// it shows over the hidden still (SkillPanel.Living), the still otherwise.</summary>
        public void MoveTo(VisualElement to)
        {
            if (to == null || to == host) return;
            host = to;
            to.Add(cat); // re-parents it, on top
            foreach (var z in zs) to.Add(z);
        }

        VisualElement Layer()
        {
            var e = Ui.Div("backdrop-fx");
            e.pickingMode = PickingMode.Ignore;
            host.Add(e);
            return e;
        }

        public void Tick(float delta)
        {
            time += Mathf.Min(delta, 0.1f);
            if (!Layout()) return;
            // Where in the routine it is.
            float t = time % Loop;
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
            float x = Mathf.Lerp(step.X0, step.X1, u), y = Mathf.Lerp(step.Y0, step.Y1, u) - step.Hop * 4f * u * (1f - u);
            // The sprite: picked by pose, frame and facing, its name made only when one of them changes (no strings
            // built per frame).
            int frame;
            switch (step.Pose)
            {
                case Pose.Sleep: frame = Mathf.FloorToInt(time / 1.6f) % 2; break;
                case Pose.Walk: frame = Mathf.FloorToInt(time * 6f) % 2; break;
                case Pose.Look: frame = LookSwing[Mathf.FloorToInt(time * 2.5f) % LookSwing.Length]; break;
                default: frame = 0; break;
            }
            if (step.Pose != texPose || frame != texFrame || face != texFace)
            {
                texPose = step.Pose; texFrame = frame; texFace = face;
                string dir = face > 0 ? "_r" : "_l";
                switch (step.Pose)
                {
                    case Pose.Sleep: texName = "cat_sleep_" + frame + dir; break;
                    case Pose.Walk: texName = "cat_walk_" + frame + dir; break;
                    case Pose.Look: texName = "cat_look_" + frame; break;
                    default: texName = "cat_" + step.Pose.ToString().ToLowerInvariant() + dir; break;
                }
            }
            string tex = texName;
            Show(tex, x, y);
            Tint();
            Snore(step.Pose == Pose.Sleep, x, y, face);
        }

        /// <summary>The scene's scale and offset as the backdrop draws it (USS cover, centred, bottom-aligned); false
        /// until it has a size.</summary>
        bool Layout()
        {
            return SceneKit.Fit(host, SceneW, SceneH, out scale, out offX, out offY);
        }

        void Place(VisualElement e, float x, float y, float w, float h)
        {
            SceneKit.Move(e, offX + x * scale, offY + y * scale);
            SceneKit.Size(e, w * scale, h * scale);
        }

        /// <summary>The pose's texture with its feet at (x, y), on whole scene px (change-only).</summary>
        void Show(string tex, float x, float y)
        {
            x = Mathf.Round(x); y = Mathf.Round(y);
            if (tex != shown)
            {
                shown = tex;
                var t = Art.Load("Workshop", tex);
                cat.style.backgroundImage = t != null ? new StyleBackground(t) : new StyleBackground(StyleKeyword.None);
            }
            if (x == shownX && y == shownY && scale == shownScale) return;
            shownX = x; shownY = y; shownScale = scale;
            Place(cat, x - AnchorX, y - AnchorY, CatW, CatH);
        }

        /// <summary>The hour's light on its fur (DayLight.Tint; noon while day and night are off).</summary>
        void Tint()
        {
            int a, b;
            float t;
            DayLight.LookNow(out a, out b, out t);
            var c = Color.Lerp(DayLight.Tint[a], DayLight.Tint[b], Mathf.Round(t * 32f) / 32f);
            if (c == tintShown) return;
            tintShown = c;
            cat.style.unityBackgroundImageTintColor = c;
        }

        /// <summary>Z's rising off its head while it sleeps, one after another, drifting, growing and fading (change-only).</summary>
        void Snore(bool asleep, float x, float y, int face)
        {
            for (int i = 0; i < Zs; i++)
            {
                var e = zs[i];
                float p = (time * 0.4f + i / (float)Zs) % 1f;
                float a = asleep ? Mathf.Round(Mathf.Sin(Mathf.PI * p) * 16f) / 16f : 0f;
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
