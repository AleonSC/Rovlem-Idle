using System;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// A colour wheel for one <see cref="ThemePart"/>: <see cref="ThemeColors.Hues"/> slices round, a grey centre and
    /// <see cref="ThemeColors.Rings"/> rings out (more saturated). Press or drag to pick; <see cref="Picked"/> fires per
    /// new cell. Cell colours are data (ThemeColors.WheelColor); the marker takes the element's USS `color`.
    /// </summary>
    public sealed class ColorWheel : VisualElement
    {
        /// <summary>Called with each new cell the pointer picks.</summary>
        public Action<ThemePick> Picked;
        bool hasPick;
        ThemePick pick;
        int pointer = -1;

        public ColorWheel(params string[] classes)
        {
            AddToClassList("color-wheel");
            foreach (var c in classes) AddToClassList(c);
            generateVisualContent += Draw;
            RegisterCallback<PointerDownEvent>(e =>
            {
                pointer = e.pointerId;
                this.CapturePointer(e.pointerId);
                PickAt(new Vector2(e.localPosition.x, e.localPosition.y), true);
                e.StopPropagation();
            });
            RegisterCallback<PointerMoveEvent>(e =>
            {
                if (e.pointerId != pointer || !this.HasPointerCapture(e.pointerId)) return;
                PickAt(new Vector2(e.localPosition.x, e.localPosition.y), false);
                e.StopPropagation();
            });
            RegisterCallback<PointerUpEvent>(e => { if (e.pointerId == pointer) { this.ReleasePointer(pointer); pointer = -1; } });
            RegisterCallback<PointerCaptureOutEvent>(e => pointer = -1);
        }

        /// <summary>Show a pick (or none: the part keeps its default colours). Redraws only on change.</summary>
        public void Show(bool has, ThemePick p)
        {
            if (has == hasPick && (!has || p.Equals(pick))) return;
            hasPick = has;
            pick = p;
            MarkDirtyRepaint();
        }

        float Radius { get { return Mathf.Min(contentRect.width, contentRect.height) / 2f; } }
        Vector2 Centre { get { return new Vector2(contentRect.width / 2f, contentRect.height / 2f); } }
        float RingWidth { get { return Radius / (ThemeColors.Rings + 1); } }

        /// <summary>The cell under a point. Pressing outside the disc does nothing; dragging out keeps the outer ring.</summary>
        void PickAt(Vector2 local, bool press)
        {
            float rad = Radius;
            if (rad < 4) return;
            var d = local - Centre;
            float dist = d.magnitude;
            if (press && dist > rad) return;
            int ring = Mathf.Clamp((int)(dist / RingWidth), 0, ThemeColors.Rings);
            // Angle 0 at the top, clockwise (y grows down).
            float deg = Mathf.Atan2(d.x, -d.y) * Mathf.Rad2Deg;
            if (deg < 0) deg += 360f;
            int hue = Mathf.RoundToInt(deg / (360f / ThemeColors.Hues)) % ThemeColors.Hues;
            var p = new ThemePick(hue, ring);
            if (hasPick && p.Equals(pick)) return;
            Show(true, p);
            if (Picked != null) Picked(p);
        }

        static Color Cell(ThemePick p)
        {
            float r, g, b;
            ThemeColors.WheelColor(p, out r, out g, out b);
            return new Color(r, g, b, 1f);
        }

        /// <summary>A point at a radius and an angle (degrees from the top, clockwise).</summary>
        Vector2 At(float radius, float deg)
        {
            float a = deg * Mathf.Deg2Rad;
            var c = Centre;
            return new Vector2(c.x + Mathf.Sin(a) * radius, c.y - Mathf.Cos(a) * radius);
        }

        void Draw(MeshGenerationContext ctx)
        {
            float rad = Radius;
            if (rad < 4) return;
            var p = ctx.painter2D;
            float rw = RingWidth, step = 360f / ThemeColors.Hues;
            const int Seg = 4; // arc points per slice edge

            // Centre: the grey cell.
            p.fillColor = Cell(new ThemePick(0, 0));
            p.BeginPath();
            for (int i = 0; i <= 32; i++) { var v = At(rw, i * 360f / 32); if (i == 0) p.MoveTo(v); else p.LineTo(v); }
            p.ClosePath();
            p.Fill();

            for (int ring = 1; ring <= ThemeColors.Rings; ring++)
                for (int hue = 0; hue < ThemeColors.Hues; hue++)
                {
                    float a0 = (hue - 0.5f) * step, a1 = (hue + 0.5f) * step, r0 = ring * rw, r1 = (ring + 1) * rw;
                    p.fillColor = Cell(new ThemePick(hue, ring));
                    p.BeginPath();
                    p.MoveTo(At(r0, a0));
                    for (int i = 0; i <= Seg; i++) p.LineTo(At(r1, a0 + (a1 - a0) * i / Seg));
                    for (int i = Seg; i >= 0; i--) p.LineTo(At(r0, a0 + (a1 - a0) * i / Seg));
                    p.ClosePath();
                    p.Fill();
                }

            if (!hasPick) return;
            // Marker: a ring round the picked cell's middle, in the element's text colour with a dark edge under it.
            Vector2 m = pick.Ring == 0 ? Centre : At((pick.Ring + 0.5f) * rw, pick.Hue * step);
            float mr = Mathf.Max(3f, rw * 0.42f);
            var ink = resolvedStyle.color;
            for (int pass = 0; pass < 2; pass++)
            {
                p.lineWidth = pass == 0 ? 4f : 2f;
                p.strokeColor = pass == 0 ? new Color(0f, 0f, 0f, 0.7f) : ink;
                p.BeginPath();
                for (int i = 0; i <= 20; i++)
                {
                    float a = i * Mathf.PI * 2f / 20;
                    var v = new Vector2(m.x + Mathf.Sin(a) * mr, m.y - Mathf.Cos(a) * mr);
                    if (i == 0) p.MoveTo(v); else p.LineTo(v);
                }
                p.ClosePath();
                p.Stroke();
            }
        }
    }
}
