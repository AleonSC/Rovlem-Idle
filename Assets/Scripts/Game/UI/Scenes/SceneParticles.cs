using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Little square particles for a skill scene (<see cref="WorkScene"/>): what flies off when the tool lands. Each
    /// skill picks a <see cref="Kit"/> by id (chips and a leaf for Woodcutting, flecks and sparks for Mining, droplets
    /// for Fishing...); a felled tree or emptied rock also puffs dust along the ground (<see cref="Dust"/>).
    /// Elements are pooled (at most <see cref="Max"/> on screen; the oldest is reused) and moved per frame by
    /// <see cref="Tick"/>. Positions are in the lane's popup layer, in pixels. Purely visual; off with
    /// <see cref="Settings.SceneParticles"/>, and never fed during offline catch-up (the scene ignores those events).
    /// </summary>
    public sealed class SceneParticles
    {
        const int Max = 48;

        /// <summary>One kind of particle a hit throws: how many, how fast, which way gravity pulls, what colours.</summary>
        sealed class Kind
        {
            public int Min, Extra;          // count: Min + 0..Extra
            public float Speed, Up, Spread; // px/s: sideways speed, upward speed, random spread
            public float Gravity;           // px/s² (negative rises: embers)
            public float Life;              // seconds
            public int Size;                // px (some come out half size)
            public bool Away;               // mostly thrown away from the worker (to the right)
            public bool Sway;               // drifts side to side as it falls (leaves)
            public float FromTop;           // 0 = impact point, else this many target units down from the top (a leaf off the canopy)
            public string[] Colors; // USS classes ("pt-*" in skills.uss)
        }

        static readonly string[] Wood = { "pt-wood", "pt-wood-dark", "pt-wood-pale" };
        static readonly string[] Leaf = { "pt-leaf", "pt-leaf-light" };
        static readonly string[] Stone = { "pt-stone", "pt-stone-dark", "pt-stone-pale" };
        static readonly string[] Spark = { "pt-spark", "pt-spark-gold", "pt-spark-pale" };
        static readonly string[] Water = { "pt-water", "pt-water-light", "pt-water-pale" };
        static readonly string[] Ember = { "pt-ember", "pt-spark" };
        static readonly string[] Dirt = { "pt-dirt", "pt-dirt-dark" };
        static readonly string[] Paper = { "pt-paper", "pt-paper-dark" };
        static readonly string[] Arcane = { "pt-arcane", "pt-arcane-light" };
        static readonly string[] Wisp = { "pt-wisp", "pt-wisp-pale" };
        static readonly string[] DustColors = { "pt-dust", "pt-dust-dark" };

        static Kind Chips(string[] c, int min = 5, int extra = 3) { return new Kind { Min = min, Extra = extra, Speed = 140, Up = 260, Spread = 120, Gravity = 1200, Life = 0.8f, Size = 8, Away = true, Colors = c }; }
        static Kind Sparks(string[] c) { return new Kind { Min = 4, Extra = 4, Speed = 220, Up = 300, Spread = 200, Gravity = 900, Life = 0.35f, Size = 4, Colors = c }; }
        static Kind Falling(string[] c, int n) { return new Kind { Min = n, Speed = 10, Up = 0, Spread = 20, Gravity = 60, Life = 1.8f, Size = 8, Sway = true, FromTop = 14, Colors = c }; }
        static Kind Splash(string[] c) { return new Kind { Min = 5, Extra = 3, Speed = 60, Up = 320, Spread = 140, Gravity = 1300, Life = 0.6f, Size = 4, Colors = c }; }
        static Kind Rising(string[] c) { return new Kind { Min = 2, Extra = 2, Speed = 10, Up = 40, Spread = 30, Gravity = -60, Life = 1.2f, Size = 4, FromTop = 20, Colors = c }; }
        static Kind Puff(string[] c) { return new Kind { Min = 3, Extra = 2, Speed = 40, Up = 60, Spread = 60, Gravity = 80, Life = 0.6f, Size = 4, Colors = c }; }

        /// <summary>What each skill's hit throws (skills not listed: a small puff of their own dust).</summary>
        static readonly Dictionary<string, Kind[]> Kits = new Dictionary<string, Kind[]>
        {
            { "woodcutting", new[] { Chips(Wood), Falling(Leaf, 1) } },
            { "mining", new[] { Chips(Stone, 4, 3), Sparks(Spark) } },
            { "smithing", new[] { Sparks(Spark), Sparks(Spark) } },
            { "fishing", new[] { Splash(Water) } },
            { "sailing", new[] { Splash(Water) } },
            { "cooking", new[] { Rising(Ember) } },
            { "foraging", new[] { Chips(Leaf, 3, 2) } },
            { "hunter", new[] { Chips(Dirt, 3, 2), Chips(Leaf, 2, 2) } }, // the trap snaps shut in the grass
            { "farming", new[] { Chips(Dirt, 3, 2), Falling(Leaf, 1) } },
            { "husbandry", new[] { Chips(Dirt, 2, 2), Puff(DustColors) } },
            { "crafting", new[] { Puff(Wood) } },
            { "fletching", new[] { Chips(Wood, 3, 2) } },
            { "inscription", new[] { Rising(Arcane), Sparks(Arcane) } }, // magic motes drifting up off the finished glyph
            { "cartography", new[] { Puff(Paper) } },
            { "devotion", new[] { Rising(Ember), Sparks(Spark) } },
            { "herblore", new[] { Rising(Leaf), Puff(Water) } },
            { "arcana", new[] { Rising(Arcane), Sparks(Arcane) } }, // the spell lands in a burst of violet motes
            { "divination", new[] { Rising(Wisp), Sparks(Wisp) } }, // a wisp's light, or a star of the sign, as it lets go
            { "construction", new[] { Chips(Wood, 4, 3), Puff(DustColors) } }, // wood chips and sawdust
        };
        static readonly Kind[] Default = { Puff(DustColors) };
        static readonly Kind DustKind = new Kind { Min = 12, Speed = 120, Up = 10, Spread = 60, Gravity = 0, Life = 0.9f, Size = 8, Colors = DustColors };

        sealed class P
        {
            public VisualElement El;
            public float X, Y, Vx, Vy, G, Age, Life, Ground, Phase, Grow;
            public bool Sway, Spin, Alive;
            public string Color;
        }

        readonly List<P> live = new List<P>();
        readonly System.Random rand = new System.Random();

        /// <summary>A hit lands at (<paramref name="x"/>, <paramref name="y"/>) in <paramref name="layer"/>; the
        /// target's frame starts at <paramref name="frameLeft"/>, is <paramref name="scale"/> px a unit, its ground at <paramref name="ground"/>.</summary>
        public void Hit(VisualElement layer, string skillId, float x, float y, float frameLeft, float ground, int scale)
        {
            if (!Settings.SceneParticles) return;
            Kind[] kit;
            if (!Kits.TryGetValue(skillId, out kit)) kit = Default;
            foreach (var k in kit)
            {
                int n = k.Min + (k.Extra > 0 ? rand.Next(k.Extra + 1) : 0);
                for (int i = 0; i < n; i++)
                {
                    float sx = x, sy = y;
                    if (k.FromTop > 0) { sx = frameLeft + (10 + (float)rand.NextDouble() * 28) * scale; sy = k.FromTop * scale; }
                    float dir = k.Away ? (rand.NextDouble() < 0.25 ? -1f : 1f) : (rand.NextDouble() < 0.5 ? -1f : 1f);
                    float vx = dir * (k.Speed * 0.3f + (float)rand.NextDouble() * k.Speed) + ((float)rand.NextDouble() - 0.5f) * k.Spread * 0.3f;
                    float vy = -(k.Up * 0.5f + (float)rand.NextDouble() * k.Up * 0.5f);
                    int size = rand.NextDouble() < 0.5 ? k.Size : System.Math.Max(4, k.Size / 2);
                    Spawn(layer, sx, sy, vx, vy, k.Gravity, k.Life * (0.8f + (float)rand.NextDouble() * 0.4f), size,
                        k.Colors[rand.Next(k.Colors.Length)], ground, k.Sway, !k.Sway && k.Size >= 8, 0);
                }
            }
        }

        /// <summary>The target fell or emptied: dust rolls out both ways along the ground from <paramref name="x"/>.</summary>
        public void Dust(VisualElement layer, float x, float ground)
        {
            if (!Settings.SceneParticles) return;
            var k = DustKind;
            for (int i = 0; i < k.Min; i++)
            {
                float dir = i % 2 == 0 ? 1f : -1f;
                float vx = dir * (k.Speed * 0.4f + (float)rand.NextDouble() * k.Speed);
                Spawn(layer, x, ground - 8, vx, -(float)rand.NextDouble() * 20f, 0, k.Life * (0.8f + (float)rand.NextDouble() * 0.4f), k.Size,
                    k.Colors[i % k.Colors.Length], ground, false, false, 8f);
            }
        }

        void Spawn(VisualElement layer, float x, float y, float vx, float vy, float g, float life, int size, string colorClass,
            float ground, bool sway, bool spin, float grow)
        {
            P p = null;
            foreach (var q in live) if (!q.Alive) { p = q; break; }
            if (p == null && live.Count < Max) { p = new P { El = Motion.Dynamic(Ui.Div("scene-particle")) }; p.El.pickingMode = PickingMode.Ignore; live.Add(p); }
            if (p == null) { p = live[0]; live.RemoveAt(0); live.Add(p); } // full: reuse the oldest
            if (p.El.parent != layer) layer.Add(p.El);
            p.X = x; p.Y = y; p.Vx = vx; p.Vy = vy; p.G = g; p.Age = 0; p.Life = life; p.Ground = ground;
            p.Sway = sway; p.Spin = spin; p.Grow = grow; p.Phase = (float)rand.NextDouble() * 6f; p.Alive = true;
            p.El.style.width = size;
            p.El.style.height = sway ? size / 2 : size;
            p.El.style.rotate = StyleKeyword.Null;
            p.El.style.scale = StyleKeyword.Null;
            if (p.Color != null) p.El.RemoveFromClassList(p.Color);
            p.Color = colorClass;
            p.El.AddToClassList(colorClass);
            Ui.Show(p.El, true);
            Place(p);
        }

        /// <summary>Per frame, from the scene's Refresh.</summary>
        public void Tick(float dt)
        {
            foreach (var p in live)
            {
                if (!p.Alive) continue;
                p.Age += dt;
                if (p.Age >= p.Life || p.El.panel == null) { p.Alive = false; Ui.Show(p.El, false); continue; }
                p.Vy += p.G * dt;
                p.X += p.Vx * dt;
                p.Y += p.Vy * dt;
                if (p.Sway) { p.Vx *= 0.98f; p.X += Mathf.Sin(p.Age * 4f + p.Phase) * 30f * dt; }
                if (p.Y > p.Ground - 4 && p.G > 0)
                {
                    // One small bounce, then it slides to a stop on the ground.
                    p.Y = p.Ground - 4;
                    p.Vy = p.Vy > 120 ? -p.Vy * 0.3f : 0;
                    p.Vx *= 0.6f;
                }
                Place(p);
            }
        }

        /// <summary>Everything off (the scene was rebuilt or hidden).</summary>
        public void Clear()
        {
            foreach (var p in live) { p.Alive = false; p.El.RemoveFromHierarchy(); }
            live.Clear();
        }

        void Place(P p)
        {
            float k = p.Age / p.Life;
            Motion.Move(p.El, p.X, p.Y);
            p.El.style.opacity = k < 0.6f ? 1f : (1f - k) / 0.4f;
            if (p.Grow > 0) p.El.style.scale = new Scale(Vector2.one * (1f + k * p.Grow * 0.25f));
            else if (p.Spin) p.El.style.rotate = new Rotate(Angle.Degrees(Mathf.Floor(p.Age / 0.06f) * 90f));
            else if (p.Sway) p.El.style.rotate = new Rotate(Angle.Degrees(Mathf.Sin(p.Age * 4f + p.Phase) * 35f));
        }
    }
}
