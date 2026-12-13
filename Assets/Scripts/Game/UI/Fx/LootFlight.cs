using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// A rare find flies home: its icon arcs from where it dropped (a scene) into the sidebar's Bank or Pets entry
    /// (portrait: the Bank tab or the More tab), which flashes as it lands. Rare means <see cref="Rarity.IsRare"/> in the
    /// drop table it came from, plus every wish orb and pet. Several can be in the air at once. Scenes call
    /// <see cref="Fly"/>; <see cref="GameScreen"/> owns the layer and ticks it. Never blocks input.
    /// </summary>
    public sealed class LootFlight : Panel
    {
        /// <summary>The layer on screen (null before the game screen is built).</summary>
        public static LootFlight Current { get; private set; }

        const float Seconds = 0.8f, FlashSeconds = 0.5f, Arc = 110f;

        sealed class Flight
        {
            public VisualElement El;
            public Vector2 From, To;
            public VisualElement Target;
            public float T;
        }

        readonly List<Flight> flights = new List<Flight>();
        readonly Func<bool, VisualElement> target;

        /// <param name="target">The nav element to land in: true for the Pets entry, false for the Bank (null: fly off the top).</param>
        public LootFlight(Func<bool, VisualElement> target) : base("loot-flight")
        {
            this.target = target;
            Root.pickingMode = PickingMode.Ignore;
            Current = this;
        }

        /// <summary>Send <paramref name="icon"/> home from the centre of <paramref name="from"/> (a pet goes to Pets, the rest to the Bank).</summary>
        public static void Fly(Texture2D icon, VisualElement from, bool pet = false)
        {
            if (Current == null || icon == null || from == null || from.panel == null) return;
            Current.Launch(icon, from.worldBound.center, pet);
        }

        void Launch(Texture2D icon, Vector2 worldFrom, bool pet)
        {
            var origin = Root.worldBound;
            if (Root.panel == null || float.IsNaN(origin.x)) return;
            var f = new Flight { From = worldFrom - origin.position, Target = target != null ? target(pet) : null };
            if (f.Target != null && f.Target.panel != null)
            {
                var to = f.Target.worldBound;
                // The nav entry's icon sits at its left (padding 10 + half of 32): land there, kept on screen.
                f.To = new Vector2(to.x - origin.x + 26f, Mathf.Clamp(to.center.y - origin.y, 0f, origin.height));
            }
            else { f.Target = null; f.To = new Vector2(f.From.x, -60f); }
            f.El = Ui.Div("loot-flyer");
            f.El.Add(Art.Sprite(icon, 0, "", "loot-flyer-sprite"));
            Ui.NoPicking(f.El);
            Root.Add(f.El);
            flights.Add(f);
            Place(f, 0);
        }

        /// <summary>Per frame (GameScreen.Refresh).</summary>
        public override void Refresh()
        {
            float dt = Time.unscaledDeltaTime;
            for (int i = flights.Count - 1; i >= 0; i--)
            {
                var f = flights[i];
                f.T += dt;
                float k = Mathf.Clamp01(f.T / Seconds);
                Place(f, k);
                if (k < 1f) continue;
                f.El.RemoveFromHierarchy();
                flights.RemoveAt(i);
                if (f.Target != null && f.Target.panel != null) Ui.Pulse(f.Target, "nav-catch", FlashSeconds);
            }
        }

        /// <summary>Drop everything in the air (profile change).</summary>
        public void Clear()
        {
            foreach (var f in flights) f.El.RemoveFromHierarchy();
            flights.Clear();
        }

        /// <summary>A pop at the start (it bursts out bigger), then a quadratic arc bowed upwards that shrinks into the target.</summary>
        static void Place(Flight f, float k)
        {
            float e = k * k * (3 - 2 * k);
            var mid = new Vector2((f.From.x + f.To.x) * 0.5f, Mathf.Min(f.From.y, f.To.y) - Arc);
            float u = 1 - e;
            float x = u * u * f.From.x + 2 * u * e * mid.x + e * e * f.To.x;
            float y = u * u * f.From.y + 2 * u * e * mid.y + e * e * f.To.y;
            float pop = k < 0.15f ? 1f + 0.6f * Mathf.Sin(k / 0.15f * Mathf.PI * 0.5f) : 1.6f - 1.1f * Mathf.Clamp01((k - 0.15f) / 0.85f);
            f.El.style.left = x;
            f.El.style.top = y;
            f.El.style.scale = new Scale(Vector2.one * pop);
            f.El.style.opacity = k > 0.9f ? (1f - k) * 10f : 1f;
        }
    }
}
