using System;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using UnityEngine;
using UnityEngine.UIElements;

namespace Rovlem.Unity.UI
{
    /// <summary>The shapes and motion of each <see cref="FxKind"/>, drawn in a box in the host's local space.</summary>
    static class FxDraw
    {
        static readonly List<Vector2> pts = new List<Vector2>();
        static readonly List<float> cum = new List<float>();
        static readonly Vector2[] cornerCentres = new Vector2[4];
        static readonly float[] CornerStart = { -90f, 0f, 90f, 180f };

        /// <summary>Draw <paramref name="kind"/> in <paramref name="box"/> (local space) with corner radius
        /// <paramref name="r"/>, border width <paramref name="bw"/> and colours a, b, c.</summary>
        internal static void Paint(Painter2D p, FxKind kind, Rect box, float r, float bw, Color a, Color b, Color c, float t,
            bool clipped = false)
        {
            switch (kind)
            {
                case FxKind.Trail: Comet(p, box, r, bw, t * 0.33f, a, b); break;
                case FxKind.Comets:
                    Comet(p, box, r, bw, t * 0.42f, a, a);
                    Comet(p, box, r, bw, t * 0.42f + 0.5f, b, b);
                    break;
                case FxKind.Prism: Prism(p, box, r, bw, t); break;
                case FxKind.Glow: Glow(p, box, r, a, 0.6f + 0.4f * Mathf.Sin(t * 2.4f), clipped); break;
                case FxKind.Flicker:
                {
                    float f = FlickerLevel(t);
                    Ring(p, box, r, bw * 0.5f, Theme.With(a, f), 2f);
                    Glow(p, box, r, a, f, clipped);
                    break;
                }
                case FxKind.Corners: Corners(p, box, a, 3f + 2f * Mathf.Sin(t * 2.6f)); break;
                case FxKind.Marquee: Marquee(p, box, r, bw, t, a); break;
                case FxKind.Ripple:
                    for (int k = 0; k < 2; k++)
                    {
                        float ph = (t / 2.2f + k * 0.5f) % 1f;
                        Ring(p, box, r, 2f + ph * 12f, Theme.With(a, (1f - ph) * 0.8f), 2f);
                    }
                    break;
                case FxKind.Sheen: Sheen(p, box, a, t); break;
                case FxKind.Tube:
                {
                    float hum = 0.85f + 0.15f * Mathf.Sin(t * 7f);
                    Ring(p, box, r, bw + 4f, Theme.With(b, hum), 2f);
                    Ring(p, box, r, bw + 4f, Theme.With(b, 0.25f * hum), 6f);
                    Ring(p, box, r, bw + 1.5f, Theme.With(a, 0.35f * hum), 3f);
                    Glow(p, box, r, a, 0.5f * hum, clipped);
                    break;
                }
                case FxKind.Aurora: Aurora(p, box, r, t, clipped); break;
                case FxKind.Embers: Embers(p, box, t, a, b, c); break;
                case FxKind.Stars: Stars(p, box, t, a, b); break;
                case FxKind.Grid: Grid(p, box, t, a, b); break;
                case FxKind.HexSweep: Sweep(p, box, t, a); break;
                case FxKind.Rain: Rain(p, box, t, a, b); break;
            }
        }

        /// <summary>A rounded rectangle <paramref name="inset"/> inside the box, as a closed polyline from the top-left.</summary>
        static void Outline(Rect box, float radius, float inset)
        {
            pts.Clear();
            cum.Clear();
            float x0 = box.x + inset, y0 = box.y + inset, x1 = box.x + box.width - inset, y1 = box.y + box.height - inset;
            float rr = Mathf.Max(0f, Mathf.Min(radius - inset, Mathf.Min(x1 - x0, y1 - y0) / 2f));
            const int arc = 5;
            // Corner centres clockwise from top-right, each with its start angle (0 = +x, y grows down).
            var cs = cornerCentres;
            cs[0] = new Vector2(x1 - rr, y0 + rr); cs[1] = new Vector2(x1 - rr, y1 - rr); cs[2] = new Vector2(x0 + rr, y1 - rr); cs[3] = new Vector2(x0 + rr, y0 + rr);
            var start = CornerStart;
            pts.Add(new Vector2(x0 + rr, y0));
            for (int k = 0; k < 4; k++)
                for (int i = 0; i <= arc; i++)
                {
                    float ang = (start[k] + 90f * i / arc) * Mathf.Deg2Rad;
                    pts.Add(new Vector2(cs[k].x + Mathf.Cos(ang) * rr, cs[k].y + Mathf.Sin(ang) * rr));
                }
            pts.Add(pts[0]);
            cum.Add(0f);
            for (int i = 1; i < pts.Count; i++) cum.Add(cum[i - 1] + Dist(pts[i - 1], pts[i]));
        }

        static float Length { get { return cum.Count > 0 ? cum[cum.Count - 1] : 0f; } }

        /// <summary>Point at arc length s (wraps).</summary>
        static Vector2 At(float s)
        {
            float total = Length;
            s %= total;
            if (s < 0) s += total;
            for (int i = 1; i < pts.Count; i++)
                if (cum[i] >= s)
                {
                    float seg = cum[i] - cum[i - 1];
                    float k = seg > 0 ? (s - cum[i - 1]) / seg : 0f;
                    return new Vector2(Mathf.Lerp(pts[i - 1].x, pts[i].x, k), Mathf.Lerp(pts[i - 1].y, pts[i].y, k));
                }
            return pts[0];
        }

        /// <summary>Stroke the outline from arc length s0 to s1 (may wrap), through its corners.</summary>
        static void StrokeRange(Painter2D p, float s0, float s1, Color col, float width)
        {
            float total = Length;
            if (total <= 0 || s1 <= s0) return;
            p.strokeColor = col;
            p.lineWidth = width;
            p.lineJoin = LineJoin.Round;
            p.BeginPath();
            p.MoveTo(At(s0));
            float off = Mathf.Floor(s0 / total) * total;
            for (int lap = 0; lap < 3; lap++, off += total)
                for (int i = 1; i < pts.Count; i++)
                {
                    float s = cum[i] + off;
                    if (s <= s0) continue;
                    if (s >= s1) { p.LineTo(At(s1)); p.Stroke(); return; }
                    p.LineTo(pts[i]);
                }
            p.Stroke();
        }

        static void Ring(Painter2D p, Rect box, float radius, float inset, Color col, float width)
        {
            Outline(box, radius, inset);
            StrokeRange(p, 0f, Length, col, width);
        }

        /// <summary>A comet: a bright head at <paramref name="phase"/> (laps) and a fading tail a third of the way round.</summary>
        static void Comet(Painter2D p, Rect box, float radius, float bw, float phase, Color tail, Color head)
        {
            Outline(box, radius, bw * 0.5f);
            float total = Length, h = (phase % 1f) * total, len = total * 0.3f;
            const int n = 14;
            for (int i = 0; i < n; i++)
            {
                float k0 = (float)i / n, k1 = (float)(i + 1) / n;
                float s0 = h - len + len * k0, s1 = h - len + len * k1 + 0.5f;
                float alpha = k1 * k1;
                StrokeRange(p, s0 + total, s1 + total, Theme.With(tail, alpha * 0.3f), 7f);
                StrokeRange(p, s0 + total, s1 + total, Theme.With(Color.Lerp(tail, head, k1), alpha), 2.5f);
            }
        }

        static void Prism(Painter2D p, Rect box, float radius, float bw, float t)
        {
            Outline(box, radius, bw * 0.5f);
            float total = Length;
            const int n = 36;
            for (int i = 0; i < n; i++)
            {
                var col = Hue((float)i / n + t * 0.12f);
                float s0 = total * i / n, s1 = total * (i + 1) / n + 0.5f;
                StrokeRange(p, s0, s1, Theme.With(col, 0.25f), 7f);
                StrokeRange(p, s0, s1, col, 2.5f);
            }
        }

        /// <summary>Soft light along the edge: rings fading inward, plus outward. On a <paramref name="clipped"/> host the
        /// outward half would be cut off, so it goes inward too (a deeper inner glow).</summary>
        static void Glow(Painter2D p, Rect box, float radius, Color col, float level, bool clipped)
        {
            for (int k = 0; k < 4; k++)
            {
                Ring(p, box, radius, 1f + k * 2f, Theme.With(col, 0.32f * level * (1f - k / 4f)), 2.5f);
                Ring(p, box, radius, clipped ? 9f + k * 2.5f : -2f - k * 2.5f, Theme.With(col, 0.3f * level * (1f - k / 4f)), 3f);
            }
        }

        static float FlickerLevel(float t)
        {
            float x = t % 3.5f;
            if ((x > 0.70f && x < 0.77f) || (x > 0.81f && x < 0.84f) || (x > 2.10f && x < 2.24f)) return 0.25f;
            return 0.9f + 0.1f * Mathf.Sin(t * 50f);
        }

        static void Corners(Painter2D p, Rect box, Color col, float inset)
        {
            float len = Mathf.Min(18f, Mathf.Min(box.width, box.height) / 3f);
            float x0 = box.x + inset, y0 = box.y + inset, x1 = box.x + box.width - inset, y1 = box.y + box.height - inset;
            // Four corners, three points each, in one reused array (this runs per card, about 20 times a second).
            var c = CornerPoints;
            c[0] = new Vector2(x0, y0 + len); c[1] = new Vector2(x0, y0); c[2] = new Vector2(x0 + len, y0);
            c[3] = new Vector2(x1 - len, y0); c[4] = new Vector2(x1, y0); c[5] = new Vector2(x1, y0 + len);
            c[6] = new Vector2(x1, y1 - len); c[7] = new Vector2(x1, y1); c[8] = new Vector2(x1 - len, y1);
            c[9] = new Vector2(x0 + len, y1); c[10] = new Vector2(x0, y1); c[11] = new Vector2(x0, y1 - len);
            for (int pass = 0; pass < 2; pass++)
            {
                // A wide soft stroke, then the thin bright one over it.
                p.strokeColor = pass == 0 ? Theme.With(col, 0.3f) : col;
                p.lineWidth = pass == 0 ? 6f : 2f;
                p.lineJoin = LineJoin.Miter;
                for (int i = 0; i < c.Length; i += 3)
                {
                    p.BeginPath();
                    p.MoveTo(c[i]);
                    p.LineTo(c[i + 1]);
                    p.LineTo(c[i + 2]);
                    p.Stroke();
                }
            }
        }
        static readonly Vector2[] CornerPoints = new Vector2[12];

        static void Marquee(Painter2D p, Rect box, float radius, float bw, float t, Color col)
        {
            Outline(box, radius, bw * 0.5f + 1f);
            float total = Length, step = 18f, dash = 10f, shift = (t * 40f) % step;
            for (float s = shift - step; s < total; s += step)
            {
                StrokeRange(p, s + total, s + dash + total, Theme.With(col, 0.3f), 6f);
                StrokeRange(p, s + total, s + dash + total, col, 2.5f);
            }
        }

        /// <summary>A soft diagonal band crossing the box every 3.2 s (clipped to the box).</summary>
        static void Sheen(Painter2D p, Rect box, Color col, float t)
        {
            float ph = (t % 3.2f) / 3.2f;
            if (ph > 0.55f) return;
            float w = Mathf.Max(24f, box.width * 0.35f), skew = box.height * 0.35f;
            float cx = box.x - w + (box.width + 2f * w) * (ph / 0.55f);
            const int n = 7;
            for (int i = 0; i < n; i++)
            {
                float k = (i + 0.5f) / n;
                float alpha = col.a * (1f - Mathf.Abs(k * 2f - 1f)) * 0.5f;
                float xa = cx - w / 2f + w * i / n, xb = xa + w / n;
                Quad(p, box, xa + skew, xb + skew, xa - skew, xb - skew, Theme.With(col, alpha));
            }
        }

        /// <summary>Fill a parallelogram from x at the top (ta..tb) to x at the bottom (ba..bb), clipped to the box sides.</summary>
        static void Quad(Painter2D p, Rect box, float ta, float tb, float ba, float bb, Color col)
        {
            float l = box.x, r = box.x + box.width;
            float y0 = box.y, y1 = box.y + box.height;
            if (Mathf.Max(ta, ba) < l || Mathf.Min(tb, bb) > r) return;
            p.fillColor = col;
            p.BeginPath();
            p.MoveTo(new Vector2(Mathf.Clamp(ta, l, r), y0));
            p.LineTo(new Vector2(Mathf.Clamp(tb, l, r), y0));
            p.LineTo(new Vector2(Mathf.Clamp(bb, l, r), y1));
            p.LineTo(new Vector2(Mathf.Clamp(ba, l, r), y1));
            p.ClosePath();
            p.Fill();
        }

        static void Aurora(Painter2D p, Rect box, float radius, float t, bool clipped)
        {
            for (int ring = 0; ring < 3; ring++)
            {
                Outline(box, radius, ring < 2 ? 2f + ring * 3f : clipped ? 11f : -4f);
                float total = Length;
                const int n = 24;
                for (int i = 0; i < n; i++)
                {
                    var col = Hue(0.45f + 0.5f * Mathf.Sin((float)i / n * Mathf.PI * 2f + t * 0.6f) * 0.5f + t * 0.03f);
                    StrokeRange(p, total * i / n, total * (i + 1) / n + 0.5f, Theme.With(col, ring == 1 ? 0.22f : 0.35f), ring == 1 ? 5f : 3f);
                }
            }
        }

        // ---------------------------------------------------------------- backgrounds

        static void Embers(Painter2D p, Rect box, float t, Color a, Color b, Color c)
        {
            // Warm light along the bottom, in steps (pixel bands).
            for (int i = 0; i < 6; i++)
            {
                float top = Mathf.Max(box.y, box.y + box.height - (i + 1) * 14f), h = box.y + box.height - i * 14f - top;
                if (h > 0) Rect(p, box.x, top, box.width, h, Theme.With(b, 0.06f * (6 - i) / 6f));
            }
            int n = Mathf.Clamp((int)(box.width * box.height / 9000f), 12, 120);
            for (int i = 0; i < n; i++)
            {
                float speed = 18f + H(i, 1) * 30f;
                float y = box.y + box.height - ((t * speed + H(i, 2) * box.height) % (box.height + 10f));
                float x = box.x + H(i, 3) * box.width + Mathf.Sin(t * (0.6f + H(i, 4)) + i) * 8f;
                float life = Mathf.Clamp01((y - box.y) / box.height);
                var col = i % 3 == 0 ? c : i % 3 == 1 ? a : b;
                float size = H(i, 5) > 0.7f ? 3f : 2f;
                if (x < box.x || y < box.y || x + size > box.xMax || y + size > box.yMax) continue;
                Square(p, x, y, size, Theme.With(col, life * 0.9f));
            }
        }

        static void Stars(Painter2D p, Rect box, float t, Color a, Color b)
        {
            int n = Mathf.Clamp((int)(box.width * box.height / 7000f), 10, 160);
            for (int i = 0; i < n; i++)
            {
                float tw = 0.5f + 0.5f * Mathf.Sin(t * (0.8f + H(i, 6) * 2f) + H(i, 7) * 6.28f);
                var col = H(i, 8) > 0.6f ? b : a;
                float size = H(i, 9) > 0.85f ? 3f : 2f;
                Square(p, box.x + H(i, 10) * (box.width - size), box.y + H(i, 11) * (box.height - size), size, Theme.With(col, 0.25f + 0.75f * tw));
            }
        }

        /// <summary>Synthwave: a glowing horizon at 45% and a perspective grid rolling toward the viewer.</summary>
        static void Grid(Painter2D p, Rect box, float t, Color line, Color sun)
        {
            float hz = box.y + box.height * 0.45f, bottom = box.y + box.height, mid = box.x + box.width / 2f;
            Rect(p, box.x, hz, box.width, bottom - hz, Theme.With(sun, 0.6f));
            for (int i = 0; i < 4; i++) Rect(p, box.x, hz - (i + 1) * 4f, box.width, 4f, Theme.With(line, 0.12f * (4 - i) / 4f));
            p.lineWidth = 1.5f;
            // Horizontal lines: depth z from far to near, moving toward the viewer.
            float phase = (t * 0.8f) % 1f, depth = bottom - hz;
            for (int k = 1; k < 24; k++)
            {
                float z = k - phase;
                if (z < 0.15f) continue;
                float y = hz + depth * 0.6f / z;
                if (y > bottom) continue;
                p.strokeColor = Theme.With(line, Mathf.Clamp01(0.9f / z) * 0.7f);
                p.BeginPath(); p.MoveTo(new Vector2(box.x, y)); p.LineTo(new Vector2(box.x + box.width, y)); p.Stroke();
            }
            // Lines to the vanishing point.
            float spread = box.width * 0.12f;
            int m = (int)(box.width / spread) + 6;
            p.strokeColor = Theme.With(line, 0.45f);
            for (int i = -m; i <= m; i++)
            {
                // Stop each line where it leaves the box (the outer ones run off the sides).
                float xa = mid + i * spread * 0.08f, xb = mid + i * spread, u = 1f;
                if (xb < box.x) u = (box.x - xa) / (xb - xa);
                else if (xb > box.xMax) u = (box.xMax - xa) / (xb - xa);
                if (u <= 0f) continue;
                p.BeginPath();
                p.MoveTo(new Vector2(xa, hz));
                p.LineTo(new Vector2(xa + (xb - xa) * u, hz + (bottom - hz) * u));
                p.Stroke();
            }
            Rect(p, box.x, hz - 1f, box.width, 2f, Theme.With(line, 0.9f));
        }

        static void Sweep(Painter2D p, Rect box, float t, Color col)
        {
            float ph = (t % 6f) / 6f;
            float w = Mathf.Max(120f, box.width * 0.3f);
            float cx = box.x - w + (box.width + 2f * w) * ph;
            const int n = 8;
            for (int i = 0; i < n; i++)
            {
                float k = (i + 0.5f) / n;
                float x = cx - w / 2f + w * i / n;
                Quad(p, box, x, x + w / n, x, x + w / n, Theme.With(col, 0.1f * (1f - Mathf.Abs(k * 2f - 1f))));
            }
        }

        static void Rain(Painter2D p, Rect box, float t, Color a, Color b)
        {
            int n = Mathf.Clamp((int)(box.width / 14f), 8, 200);
            p.lineWidth = 1.5f;
            for (int i = 0; i < n; i++)
            {
                float speed = 380f + H(i, 12) * 320f, len = 26f + H(i, 13) * 34f;
                float y = box.y + ((t * speed + H(i, 14) * box.height) % (box.height + len)) - len;
                float x = box.x + (i + H(i, 15)) * box.width / n;
                var col = H(i, 16) > 0.7f ? b : a;
                // Brighter at the leading (lower) end.
                VLine(p, box, x, y, y + len * 0.6f, Theme.With(col, 0.15f));
                VLine(p, box, x, y + len * 0.6f, y + len, Theme.With(col, 0.6f));
            }
        }

        // ---------------------------------------------------------------- helpers

        /// <summary>A vertical stroke from y0 to y1, cut to the box (rain enters from above it).</summary>
        static void VLine(Painter2D p, Rect box, float x, float y0, float y1, Color col)
        {
            y0 = Mathf.Max(y0, box.y);
            y1 = Mathf.Min(y1, box.yMax);
            if (y1 <= y0) return;
            p.strokeColor = col;
            p.BeginPath(); p.MoveTo(new Vector2(x, y0)); p.LineTo(new Vector2(x, y1)); p.Stroke();
        }

        static void Rect(Painter2D p, float x, float y, float w, float h, Color col)
        {
            p.fillColor = col;
            p.BeginPath();
            p.MoveTo(new Vector2(x, y));
            p.LineTo(new Vector2(x + w, y));
            p.LineTo(new Vector2(x + w, y + h));
            p.LineTo(new Vector2(x, y + h));
            p.ClosePath();
            p.Fill();
        }

        static void Square(Painter2D p, float x, float y, float s, Color col) { Rect(p, Mathf.Round(x), Mathf.Round(y), s, s, col); }

        static float Dist(Vector2 a, Vector2 b) { float dx = a.x - b.x, dy = a.y - b.y; return Mathf.Sqrt(dx * dx + dy * dy); }

        /// <summary>Full-saturation colour at hue h (0..1, wraps).</summary>
        static Color Hue(float h)
        {
            h = (h % 1f + 1f) % 1f * 6f;
            float x = 1f - Mathf.Abs(h % 2f - 1f);
            if (h < 1) return new Color(1, x, 0, 1);
            if (h < 2) return new Color(x, 1, 0, 1);
            if (h < 3) return new Color(0, 1, x, 1);
            if (h < 4) return new Color(0, x, 1, 1);
            if (h < 5) return new Color(x, 0, 1, 1);
            return new Color(1, 0, x, 1);
        }

        /// <summary>Stable pseudo-random 0..1 per particle, so particles keep their place from frame to frame.</summary>
        static float H(int i, int salt)
        {
            unchecked
            {
                uint x = (uint)i * 374761393u + (uint)salt * 668265263u;
                x = (x ^ (x >> 13)) * 1274126177u;
                x ^= x >> 16;
                return (x & 0xFFFFFF) / 16777216f;
            }
        }
    }
}
