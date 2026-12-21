using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Fishing: tap the water behind the node cards and bubbles come out (mockups/tap-bubbles). A tap (pointer up close
    /// to where it went down, not on a card, group header or button) lets out 4-6 pixel bubbles (Art/Bubbles, Tools/ArtGen
    /// underwater.py): the big one at once, the rest a moment later. They rise with a sideways wobble, speed up a little and
    /// pop at the surface in two frames of specks. Sized in scene pixels like <see cref="UnderwaterFish"/> (same cover
    /// layout), on their own layer over the scene and under the cards. Display only: no sound, nothing in the game.
    /// </summary>
    public sealed class TapBubbles
    {
        const int SceneW = 432, SceneH = 150, TopY = 10; // as UnderwaterFish
        const int Max = 60;                               // bubbles alive at once; taps past it let out nothing
        const float TapSlop = 6f;                         // px: as Carousel's drag threshold (moved more: a scroll)
        const float PopFrame = 0.08f;                     // seconds per pop frame

        sealed class Bubble
        {
            public VisualElement El;
            public float X, Y, Rise, Wobble, Phase, Age, Delay, Pop = -1;
            public int R, ShownR = -1, ShownX = int.MinValue, ShownY = int.MinValue;
        }

        readonly VisualElement area, layer;
        readonly Func<VisualElement, bool> isWater;
        readonly List<Bubble> live = new List<Bubble>();
        readonly Stack<VisualElement> pool = new Stack<VisualElement>();
        readonly System.Random rand = new System.Random();
        readonly Texture2D[] sprites = new Texture2D[5], pops = new Texture2D[2];
        Vector2 downAt;
        bool down;
        float scale = -1, offX, offY;
        bool zoomCapped; // portrait: the wide scene isn't drawn as is (see Layout)

        /// <summary>Listens for taps on <paramref name="nodeArea"/> and draws into <paramref name="bubbleLayer"/> (laid
        /// over the scene, under the node list). <paramref name="water"/> says whether a tapped element is open water.</summary>
        public TapBubbles(VisualElement nodeArea, VisualElement bubbleLayer, Func<VisualElement, bool> water)
        {
            area = nodeArea;
            layer = bubbleLayer;
            isWater = water;
            for (int r = 1; r <= 4; r++) sprites[r] = Art.Load("Bubbles", "bubble_" + r);
            for (int k = 0; k < 2; k++) pops[k] = Art.Load("Bubbles", "pop_" + k);
            // Trickle down: the node list (a Carousel) captures the pointer to drag, which would hide the up from us.
            area.RegisterCallback<PointerDownEvent>(e => { down = isWater(e.target as VisualElement); downAt = e.position; }, TrickleDown.TrickleDown);
            area.RegisterCallback<PointerUpEvent>(OnUp, TrickleDown.TrickleDown);
        }

        void OnUp(PointerUpEvent e)
        {
            if (!down) return;
            down = false;
            if (((Vector2)e.position - downAt).magnitude > TapSlop) return; // a drag (scrolling the list)
            Vector2 p = layer.WorldToLocal(e.position);
            if (scale <= 0) Layout(); // else Tick keeps it current (and re-places the bubbles when it changes)
            if (scale <= 0) return;
            Burst((p.x - offX) / scale, (p.y - offY) / scale);
        }

        /// <summary>The bubbles for one tap at a scene point.</summary>
        void Burst(float x, float y)
        {
            int n = rand.Next(4, 7);
            for (int i = 0; i < n && live.Count < Max; i++)
            {
                int r = i == 0 ? 4 : new[] { 2, 2, 3, 3, 4 }[rand.Next(5)];
                var b = new Bubble
                {
                    R = r, X = x + Rand(-3f, 3f) * (i == 0 ? 0 : 1), Y = y + Rand(-2f, 2f) * (i == 0 ? 0 : 1),
                    Rise = 10f + 5f * r + Rand(-3f, 3f), Wobble = Rand(0.6f, 1.6f), Phase = Rand(0f, 6.3f),
                    Delay = i == 0 ? 0f : Rand(0f, 0.4f),
                };
                b.El = pool.Count > 0 ? pool.Pop() : NewSprite();
                Ui.Show(b.El, false);
                layer.Add(b.El);
                live.Add(b);
            }
        }

        static VisualElement NewSprite()
        {
            var el = new VisualElement();
            el.AddToClassList("tap-bubble");
            el.pickingMode = PickingMode.Ignore;
            return el;
        }

        float Rand(float a, float b) { return a + (float)rand.NextDouble() * (b - a); }

        Color light = Color.white;
        /// <summary>Day and night: the water's tint now (SkillPanel.LightWater), as the fish take it.</summary>
        public void SetLight(Color tint)
        {
            if (tint == light) return;
            light = tint;
            foreach (var b in live) b.El.style.unityBackgroundImageTintColor = tint;
        }

        /// <summary>Called by SkillPanel.RefreshNodeScene while the backdrop shows.</summary>
        public void Tick(float dt)
        {
            if (live.Count == 0) return;
            dt = Math.Min(dt, 0.25f); // back from another panel: carry on, don't jump
            bool relaid = Layout();
            if (scale <= 0) return;
            // The surface as drawn; its top cropped off (or a portrait layer): the top of the layer.
            float top = -offY / scale + 2f, surface = zoomCapped ? top : Math.Max(TopY, top);
            for (int i = live.Count - 1; i >= 0; i--)
            {
                var b = live[i];
                if (b.Delay > 0) { b.Delay -= dt; continue; }
                b.Age += dt;
                int r, sx, sy;
                Texture2D tex;
                if (b.Pop < 0)
                {
                    b.Y -= (b.Rise + 8f * b.Age) * dt; // rises, speeding up a little
                    float x = b.X + Mathf.Sin(b.Age * 5f * b.Wobble + b.Phase) * (0.6f + 0.4f * b.R);
                    if (b.Y - b.R <= surface) { b.Pop = 0; b.Y = surface; b.X = x; }
                    r = b.Age < 0.08f ? Math.Max(1, b.R - 1) : b.R; // grows out of the tap
                    tex = sprites[r];
                    sx = Mathf.RoundToInt(x) - r;
                    sy = Mathf.RoundToInt(b.Y) - r;
                }
                else
                {
                    b.Pop += dt;
                    int k = (int)(b.Pop / PopFrame);
                    if (k > 1) { Release(i); continue; }
                    r = 10 + k; // a key for "shown" only (bubbles are 1..4): the pop is 9x9
                    tex = pops[k];
                    sx = Mathf.RoundToInt(b.X) - 4;
                    sy = Mathf.RoundToInt(b.Y) - 4;
                }
                if (!relaid && r == b.ShownR && sx == b.ShownX && sy == b.ShownY) continue;
                if (r != b.ShownR || relaid)
                {
                    b.El.style.backgroundImage = new StyleBackground(tex);
                    b.El.style.unityBackgroundImageTintColor = light;
                    b.El.style.width = tex != null ? tex.width * scale : 0;
                    b.El.style.height = tex != null ? tex.height * scale : 0;
                    b.ShownR = r;
                }
                b.ShownX = sx; b.ShownY = sy;
                SceneKit.Move(b.El, offX + sx * scale, offY + sy * scale); // by translate: no layout pass
                Ui.Show(b.El, true);
            }
        }

        void Release(int i)
        {
            var el = live[i].El;
            el.RemoveFromHierarchy();
            pool.Push(el);
            live.RemoveAt(i);
        }

        /// <summary>The scene's cover layout in the layer (USS: cover, centred, bottom-aligned), as UnderwaterFish. Portrait
        /// (taller than wide) would zoom the wide scene's pixels huge, so the scale stops at twice the width's (the
        /// bubbles then pop at the layer's top). True when it changed.</summary>
        bool Layout()
        {
            float w = layer.resolvedStyle.width, h = layer.resolvedStyle.height;
            if (float.IsNaN(w) || float.IsNaN(h) || w <= 0 || h <= 0) return false;
            float cover = Math.Max(w / SceneW, h / SceneH), cap = 2f * w / SceneW, s = Math.Min(cover, cap);
            zoomCapped = cover > cap;
            float ox = (w - SceneW * s) / 2f, oy = h - SceneH * s;
            if (s == scale && ox == offX && oy == offY) return false;
            scale = s; offX = ox; offY = oy;
            return true;
        }
    }
}
