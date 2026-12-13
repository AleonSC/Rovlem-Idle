using System;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// A cosmetic's moving drawing, painted from its host's own generateVisualContent: after the host's background
    /// and border (and a button's text), before its children. It is never a child element, because:
    /// a text element stops measuring its text once it has children (its text wraps a letter per line);
    /// overflow: hidden clips children inside the border, which hid the edge effects on full-bleed cards;
    /// and Clear() on a rebuilt card would drop it. Colours come from <see cref="CosmeticFx.Probes"/>.
    /// </summary>
    public sealed class FxPaint
    {
        static readonly ConditionalWeakTable<VisualElement, List<FxPaint>> on = new ConditionalWeakTable<VisualElement, List<FxPaint>>();
        readonly VisualElement host;
        string cosmeticId;
        /// <summary>The slot it follows, or null when pinned to one cosmetic (a preview).</summary>
        public CosmeticSlot? Slot { get; private set; }
        public FxKind Kind { get; private set; }
        public bool Animated { get { return Kind != FxKind.None && Kind != FxKind.Glitch; } }
        /// <summary>Its place in <see cref="CosmeticFx.Live"/> (-1: not on screen), so joining and leaving cost no search.</summary>
        internal int LiveIndex = -1;

        public static FxPaint Of(VisualElement host, CosmeticSlot? slot)
        {
            List<FxPaint> list;
            if (!on.TryGetValue(host, out list)) return null;
            foreach (var f in list) if (f.Slot == slot) return f;
            return null;
        }

        public FxPaint(VisualElement host, CosmeticSlot? slot)
        {
            this.host = host;
            Slot = slot;
            on.GetOrCreateValue(host).Add(this);
            host.generateVisualContent += Draw;
            host.RegisterCallback<AttachToPanelEvent>(e => CosmeticFx.AddLive(this));
            host.RegisterCallback<DetachFromPanelEvent>(e => CosmeticFx.RemoveLive(this));
            if (host.panel != null) CosmeticFx.AddLive(this);
        }

        public void SetCosmetic(string id)
        {
            if (id == cosmeticId) return;
            cosmeticId = id;
            Kind = CosmeticFx.KindOf(id);
            host.MarkDirtyRepaint();
        }

        public void Repaint() { host.MarkDirtyRepaint(); }

        /// <summary>
        /// False when nobody can see the host: detached, hidden (display none, itself or an ancestor), too small to
        /// draw in, or scrolled out of a carousel / off the panel. Such painters skip their repaint.
        /// </summary>
        public bool HostVisible()
        {
            if (CosmeticFx.Now >= visibleCheckAt)
            {
                visibleCheckAt = CosmeticFx.Now + CosmeticFx.VisibleCheckEvery;
                visible = Visible(host);
            }
            return visible;
        }
        bool visible;
        float visibleCheckAt = -1;


        /// <summary>Whether <paramref name="host"/> is on a panel, shown, big enough, and not clipped away.</summary>
        public static bool Visible(VisualElement host)
        {
            if (host == null || host.panel == null) return false;
            var b = host.worldBound;
            if (float.IsNaN(b.width) || float.IsNaN(b.height) || b.width < 4 || b.height < 4) return false;
            float x0 = b.x, y0 = b.y, x1 = b.x + b.width, y1 = b.y + b.height;
            for (var e = host; e != null; e = e.parent)
            {
                if (e.resolvedStyle.display == DisplayStyle.None) return false;
                if (e is Carousel || e.parent == null)
                {
                    // A carousel clips its list; the root is the panel's visible area.
                    var clip = e.worldBound;
                    x0 = Mathf.Max(x0, clip.x);
                    y0 = Mathf.Max(y0, clip.y);
                    x1 = Mathf.Min(x1, clip.x + clip.width);
                    y1 = Mathf.Min(y1, clip.y + clip.height);
                    if (x1 <= x0 || y1 <= y0) return false;
                }
            }
            return true;
        }

        void Draw(MeshGenerationContext ctx)
        {
            VisualElement probe;
            if (!Animated || !CosmeticFx.Probes.TryGetValue(cosmeticId, out probe) || probe.panel == null) return;
            var box = new Rect(0f, 0f, host.layout.width, host.layout.height);
            if (box.width < 4 || box.height < 4) return;
            var c = probe.resolvedStyle;
            FxDraw.Paint(ctx.painter2D, Kind, box, host.resolvedStyle.borderTopLeftRadius,
                Mathf.Max(1f, host.resolvedStyle.borderLeftWidth), c.color, c.borderLeftColor, c.borderRightColor, CosmeticFx.Now,
                Clips(host));
        }

        /// <summary>Cards with <c>overflow: hidden</c> in Lemrov.uss (to round their art's corners): anything drawn
        /// outside them is cut off, so their glows go inward instead. Keep in step with the USS.</summary>
        static readonly string[] clippingCards = { "node-card", "monster-card", "pet-card", "char-card" };

        static bool Clips(VisualElement e)
        {
            foreach (var c in clippingCards) if (e.ClassListContains(c)) return true;
            return false;
        }
    }
}
