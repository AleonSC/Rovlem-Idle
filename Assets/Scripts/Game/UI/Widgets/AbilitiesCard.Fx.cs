using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The Abilities tab's drag-and-drop animation, run by code each frame from <see cref="Refresh"/> (no game rules
    /// here). An ability dropped into a slot slams in (scales down from big with a bounce) under a white flash, then a
    /// gold ring spreads and ten ◆ sparks burst out; one dragged off the strip leaves a puff of grey dust; a missed
    /// drop springs its tile back home; a locked ability's icon shakes. Everything flies in <c>fxLayer</c>, over the
    /// tab, so a rebuild of the tiles never cuts an animation short.
    /// </summary>
    public sealed partial class AbilitiesCard
    {
        sealed class Fx
        {
            public float T, Dur;
            public System.Action<float> Step;
            public System.Action Done;
        }

        const int Sparks = 10;
        readonly List<Fx> fxs = new List<Fx>();
        readonly VisualElement fxLayer;
        /// <summary>The ability just dropped into a slot: its new slot slams in on the next build.</summary>
        string burstId;
        /// <summary>That slot's well, waiting for its first layout to know where the sparks start.</summary>
        VisualElement burstWell;

        /// <summary>Runs <paramref name="step"/> with 0..1 over <paramref name="dur"/> seconds, then <paramref name="done"/>.</summary>
        void Play(float dur, System.Action<float> step, System.Action done = null)
        {
            fxs.Add(new Fx { Dur = dur, Step = step, Done = done });
            step(0);
        }

        void TickFx(float dt)
        {
            if (burstWell != null && burstWell.worldBound.width > 0)
            {
                Burst(Local(burstWell.worldBound.center), false);
                burstWell = null;
            }
            for (int i = fxs.Count - 1; i >= 0; i--)
            {
                if (i >= fxs.Count) continue;
                var f = fxs[i];
                f.T += dt;
                float k = Mathf.Min(1f, f.T / f.Dur);
                f.Step(k);
                if (k < 1f) continue;
                fxs.Remove(f);
                if (f.Done != null) f.Done();
            }
        }

        /// <summary>Ends every animation at once (the page closed).</summary>
        void ClearFx()
        {
            var all = new List<Fx>(fxs);
            fxs.Clear();
            foreach (var f in all) { f.Step(1f); if (f.Done != null) f.Done(); }
            burstWell = null;
        }

        /// <summary>A point in the panel, in <c>fxLayer</c>'s own pixels.</summary>
        Vector2 Local(Vector2 world)
        {
            var r = fxLayer.worldBound;
            return new Vector2(world.x - r.x, world.y - r.y);
        }

        /// <summary>The new slot's icon slams in under a flash; the sparks follow once the slot is laid out.</summary>
        void Slam(VisualElement well, VisualElement icon)
        {
            Motion.Dynamic(icon);
            Play(0.45f, k => icon.style.scale = new Scale(Vector2.one * (1.7f - 0.7f * Motion.BackOut(k))));
            var flash = Ui.Div("ability-slot-flash");
            flash.pickingMode = PickingMode.Ignore;
            well.Add(flash);
            Play(0.45f, k => flash.style.opacity = 1f - Motion.EaseOut(k), () => flash.RemoveFromHierarchy());
            burstWell = well;
        }

        /// <summary>◆ sparks flying out from <paramref name="at"/>: gold with a spreading ring, or grey dust.</summary>
        void Burst(Vector2 at, bool dust)
        {
            for (int i = 0; i < Sparks; i++)
            {
                var s = Motion.Dynamic(Ui.Div("ability-spark", dust ? "dust" : i % 2 == 0 ? "pale" : "gold"));
                s.pickingMode = PickingMode.Ignore;
                fxLayer.Add(s);
                float a = (i + (dust ? 0.5f : 0f)) * Mathf.PI * 2f / Sparks, dist = dust ? 34f : 58f;
                var dir = new Vector2(Mathf.Cos(a), Mathf.Sin(a));
                Play(dust ? 0.5f : 0.6f, k =>
                {
                    var p = at + dir * dist * Motion.EaseOut(k) + (dust ? new Vector2(0, -14f * k) : Vector2.zero);
                    Motion.Move(s, p.x - 4f, p.y - 4f);
                    s.style.scale = new Scale(Vector2.one * (1.2f - k));
                    s.style.opacity = 1f - k;
                }, () => s.RemoveFromHierarchy());
            }
            if (dust) return;
            var ring = Motion.Dynamic(Ui.Div("ability-burst-ring"));
            ring.pickingMode = PickingMode.Ignore;
            fxLayer.Add(ring);
            Play(0.5f, k =>
            {
                Motion.Move(ring, at.x - 30f, at.y - 30f);
                ring.style.scale = new Scale(Vector2.one * (0.6f + 1.3f * Motion.EaseOut(k)));
                ring.style.opacity = 1f - k;
            }, () => ring.RemoveFromHierarchy());
        }

        /// <summary>A missed drop: the lifted tile springs back to <paramref name="home"/> with a little overshoot.</summary>
        void SpringBack(VisualElement ghost, Vector2 from, Vector2 home, float fromTilt)
        {
            Play(0.3f, k =>
            {
                var p = Vector2.LerpUnclamped(from, home, Motion.BackOut(k));
                Motion.Move(ghost, p.x - GhostHalf, p.y - GhostHalf);
                ghost.style.rotate = new Rotate(Angle.Degrees(fromTilt * (1f - k)));
                ghost.style.scale = new Scale(Vector2.one * (1.08f - 0.08f * k));
                ghost.style.opacity = k < 0.8f ? 1f : (1f - k) * 5f;
            }, () => ghost.RemoveFromHierarchy());
        }

        /// <summary>The lifted tile shrinks and fades where it is (it went into a slot, or turned to dust).</summary>
        void Vanish(VisualElement ghost, float fromScale, float toScale)
        {
            Play(0.16f, k =>
            {
                ghost.style.scale = new Scale(Vector2.one * Mathf.Lerp(fromScale, toScale, k));
                ghost.style.opacity = 1f - k;
            }, () => ghost.RemoveFromHierarchy());
        }

        /// <summary>A locked ability's tile shakes no.</summary>
        void Shake(VisualElement tile)
        {
            Motion.Dynamic(tile);
            Play(0.35f, k => Motion.Move(tile, Mathf.Sin(k * Mathf.PI * 6f) * 5f * (1f - k), 0));
        }
    }
}
