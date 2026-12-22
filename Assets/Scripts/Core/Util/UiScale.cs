using System;

namespace Lemrov.Util
{
    /// <summary>
    /// The size of the UI's logical canvas for a screen and a text size (Settings → General → Text size). Font sizes are
    /// fixed in the styles, so a bigger text size is a smaller canvas stretched over the same screen: text, buttons and
    /// art all grow together. Pure math, so it is tested; UiRoot applies it.
    /// </summary>
    public static class UiScale
    {
        public static readonly string[] Names = { "Small", "Normal", "Large" };
        static readonly double[] Scales = { 0.9, 1.0, 1.1 };
        public const int Normal = 1;

        /// <summary>Landscape's canvas height and portrait's canvas width at the normal size.</summary>
        public const int Height = 900, PortraitWidth = 480;
        /// <summary>Large never makes a landscape canvas narrower than this (a 4:3 tablet grows a little less).</summary>
        public const int MinWidth = 1100;
        /// <summary>A landscape canvas under this width slims the top bar; a portrait one under this height is squeezed.</summary>
        const double NarrowWidth = 1500, ShortHeight = 760;

        public struct Canvas
        {
            public bool Portrait;
            /// <summary>The canvas height in landscape, its width in portrait (the other side follows the screen).</summary>
            public int Side;
            public bool Narrow, Short;
        }

        public static Canvas For(int screenW, int screenH, int textSize)
        {
            double scale = Scales[Math.Max(0, Math.Min(Scales.Length - 1, textSize))];
            var c = new Canvas { Portrait = screenH > screenW };
            if (screenW <= 0 || screenH <= 0) { c.Side = c.Portrait ? PortraitWidth : Height; return c; }
            if (c.Portrait)
            {
                c.Side = (int)Math.Round(PortraitWidth / scale);
                c.Short = (double)screenH * c.Side / screenW < ShortHeight;
                return c;
            }
            double aspect = (double)screenW / screenH, h = Height / scale;
            if (scale > 1 && h * aspect < MinWidth) h = Math.Min(Height, MinWidth / aspect);
            c.Side = (int)Math.Round(h);
            c.Narrow = c.Side * aspect < NarrowWidth;
            return c;
        }
    }
}
