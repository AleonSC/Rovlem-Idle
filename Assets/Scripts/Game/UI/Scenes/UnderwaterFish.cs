using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Fishing's underwater backdrop: while you fish a spot, the scene behind the node list (SkillPanel's ".node-backdrop")
    /// becomes the water under it (Art/Underwater/&lt;node id&gt;, else &lt;its Group, lower case&gt;; Tools/ArtGen
    /// art/underwater.py) and the spot's catch swims about in it: its raw fish item sprites, near ones at 32 scene px and
    /// far ones at 16, darker. Each fish swims to a spot, idles a moment, then picks another (turning to face the way it
    /// goes). Display only: it reads which node is worked and runs on UI time, so offline catch-up never touches it.
    /// </summary>
    public sealed class UnderwaterFish
    {
        const int SceneW = 432, SceneH = 150; // Tools/ArtGen backdrop_kit W, H
        const int NearPx = 32, FarPx = 16;
        const int TopY = 10, FloorY = 132; // scene px: fish keep under the surface and over the bed
        static readonly Color FarTint = new Color(0.62f, 0.68f, 0.75f, 1f);
        /// <summary>Near fish, then far ones (far ones are added first so they draw behind).</summary>
        static readonly bool[] Far = { true, true, false, false };

        sealed class Fish
        {
            public VisualElement El;
            public int Px;
            public float X, Y, TargetX, TargetY, Speed, Wait, Phase;
            public bool Right, Far;
            public int ShownX = int.MinValue, ShownY = int.MinValue;
            public bool ShownRight;
        }

        readonly VisualElement host;
        readonly List<Fish> fish = new List<Fish>();
        readonly System.Random rand = new System.Random();
        float scale = -1, offX, offY, time;

        /// <summary>The water shown while you aren't fishing: Art/Underwater/empty (and its blur), nothing in it.</summary>
        public const string IdleWater = "empty";

        /// <summary>The underwater scene for a node, or null when it has none (then the skill's own backdrop shows).</summary>
        public static Texture2D Scene(NodeDef n) { return Pick("Underwater", n); }

        /// <summary>The blurred copy for the frosted cards (bilinear: a soft blur, not pixel art).</summary>
        public static Texture2D Blur(NodeDef n)
        {
            var t = Pick("UnderwaterBlur", n);
            if (t != null) t.filterMode = FilterMode.Bilinear;
            return t;
        }

        static Texture2D Pick(string folder, NodeDef n)
        {
            if (n == null) return null;
            return Art.Load(folder, n.Id) ?? (n.Group != null ? Art.Load(folder, n.Group.ToLowerInvariant()) : null);
        }

        /// <summary>The fish a node's water holds: its raw fish outputs that have a sprite, the main catch first.</summary>
        public static List<Texture2D> Catch(NodeDef n)
        {
            var list = new List<Texture2D>();
            foreach (var d in n.Outputs)
            {
                if (d.ItemId == null || !d.ItemId.StartsWith("raw_")) continue;
                var t = Art.Item(d.ItemId);
                if (t != null && !list.Contains(t)) list.Add(t);
            }
            return list;
        }

        public UnderwaterFish(VisualElement backdrop) { host = backdrop; }

        Color light = Color.white;
        /// <summary>Day and night: the water's tint now (SkillPanel.LightWater); far fish are darker on top of it.</summary>
        public void SetLight(Color tint)
        {
            if (tint == light) return;
            light = tint;
            foreach (var f in fish) Light(f);
        }

        void Light(Fish f)
        {
            var c = f.Far ? new Color(FarTint.r * light.r, FarTint.g * light.g, FarTint.b * light.b, 1f) : light;
            f.El.style.unityBackgroundImageTintColor = c;
        }

        /// <summary>Fills the water with a node's catch (null or no fish: empties it).</summary>
        public void SetNode(NodeDef n)
        {
            foreach (var f in fish) f.El.RemoveFromHierarchy();
            fish.Clear();
            var kinds = n != null ? Catch(n) : new List<Texture2D>();
            if (kinds.Count == 0) return;
            for (int i = 0; i < Far.Length; i++)
            {
                // Mostly the main catch; the last fish is the second kind when the spot has one.
                var tex = i == Far.Length - 1 && kinds.Count > 1 ? kinds[1] : kinds[0];
                var f = new Fish { Px = Far[i] ? FarPx : NearPx, Phase = (float)rand.NextDouble() * 6.28f };
                f.El = new VisualElement();
                f.El.AddToClassList("backdrop-fx");
                f.El.pickingMode = PickingMode.Ignore;
                f.El.style.backgroundImage = new StyleBackground(tex);
                f.Far = Far[i];
                Light(f);
                f.X = Rand(0, SceneW - f.Px);
                f.Y = Rand(TopY, FloorY - f.Px);
                f.Speed = Far[i] ? Rand(5f, 9f) : Rand(9f, 15f);
                NewTarget(f);
                host.Add(f.El);
                fish.Add(f);
            }
            scale = -1; // size the new sprites
        }

        float Rand(float a, float b) { return a + (float)rand.NextDouble() * (b - a); }

        void NewTarget(Fish f)
        {
            f.TargetX = Rand(-f.Px / 2f, SceneW - f.Px / 2f);
            f.TargetY = Mathf.Clamp(f.Y + Rand(-24f, 24f), TopY, FloorY - f.Px);
            f.Right = f.TargetX > f.X;
        }

        /// <summary>Called by SkillPanel.Refresh while the backdrop shows.</summary>
        public void Tick(float dt)
        {
            if (fish.Count == 0) return;
            dt = Math.Min(dt, 0.25f); // back from another panel: carry on, don't jump
            time += dt;
            bool relaid = Layout();
            if (scale <= 0) return; // not laid out yet
            foreach (var f in fish)
            {
                if (f.Wait > 0) f.Wait -= dt;
                else
                {
                    float dx = f.TargetX - f.X, step = f.Speed * dt;
                    if (Math.Abs(dx) <= step) { f.X = f.TargetX; f.Wait = Rand(0.4f, 2.5f); NewTarget(f); }
                    else f.X += Math.Sign(dx) * step;
                    f.Y += (f.TargetY - f.Y) * Math.Min(1f, dt * 0.6f);
                }
                // Whole scene pixels, with a slow bob, so the sprite moves in art-pixel steps.
                int x = Mathf.RoundToInt(f.X), y = Mathf.RoundToInt(f.Y + 1.5f * Mathf.Sin(time * 2f + f.Phase));
                if (!relaid && x == f.ShownX && y == f.ShownY && f.Right == f.ShownRight) continue;
                f.ShownX = x; f.ShownY = y;
                f.El.style.left = offX + x * scale;
                f.El.style.top = offY + y * scale;
                if (relaid || f.Right != f.ShownRight)
                {
                    f.ShownRight = f.Right;
                    // The item sprites face left: flip the ones swimming right.
                    f.El.style.scale = new Scale(new Vector2(f.Right ? -1f : 1f, 1f));
                }
            }
        }

        /// <summary>Sizes the sprites to the scene as the backdrop draws it (USS: background-size cover, centred,
        /// bottom-aligned), as BackdropFx does. True when it changed (every fish is placed again).</summary>
        bool Layout()
        {
            float w = host.resolvedStyle.width, h = host.resolvedStyle.height;
            if (float.IsNaN(w) || float.IsNaN(h) || w <= 0 || h <= 0) return false;
            float s = Math.Max(w / SceneW, h / SceneH), ox = (w - SceneW * s) / 2f, oy = h - SceneH * s;
            if (s == scale && ox == offX && oy == offY) return false;
            scale = s; offX = ox; offY = oy;
            foreach (var f in fish)
            {
                f.El.style.width = f.Px * s;
                f.El.style.height = f.Px * s;
            }
            return true;
        }
    }
}
