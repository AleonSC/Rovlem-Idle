using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Shared helpers for things moved by code every frame (particles, flyers, the hover card). Moving with
    /// <c>style.translate</c> instead of left/top changes only the element's transform, so no layout pass runs;
    /// <see cref="Dynamic"/> tells the renderer the transform changes often. Elements moved this way sit at
    /// left 0 / top 0 of their (absolute) box in USS. Easing curves live here too, so the fx share one copy.
    /// </summary>
    public static class Motion
    {
        /// <summary>Mark <paramref name="e"/> as moved every frame (cheap transform updates on the GPU).</summary>
        public static T Dynamic<T>(T e) where T : VisualElement
        {
            e.usageHints |= UsageHints.DynamicTransform;
            return e;
        }

        /// <summary>Put <paramref name="e"/> at (<paramref name="x"/>, <paramref name="y"/>) px from its left/top.</summary>
        public static void Move(VisualElement e, float x, float y) { e.style.translate = new Translate(x, y); }

        /// <summary>Cubic ease-out: fast start, gentle landing.</summary>
        public static float EaseOut(float k) { return 1 - (1 - k) * (1 - k) * (1 - k); }

        /// <summary>Smoothstep: slow start and end.</summary>
        public static float EaseInOut(float k) { return k * k * (3 - 2 * k); }

        /// <summary>Overshoots past 1 and settles back (a bounce in).</summary>
        public static float BackOut(float k)
        {
            if (k <= 0) return 0;
            const float c = 2.2f;
            float x = k - 1;
            return 1 + (c + 1) * x * x * x + c * x * x;
        }

        /// <summary>A point <paramref name="e"/> (0..1, already eased) along a quadratic arc from
        /// <paramref name="from"/> to <paramref name="to"/>, bowed <paramref name="lift"/> px above the higher end.</summary>
        public static Vector2 Arc(Vector2 from, Vector2 to, float lift, float e)
        {
            float mx = (from.x + to.x) * 0.5f, my = Mathf.Min(from.y, to.y) - lift;
            float u = 1 - e;
            return new Vector2(u * u * from.x + 2 * u * e * mx + e * e * to.x, u * u * from.y + 2 * u * e * my + e * e * to.y);
        }
    }
}
