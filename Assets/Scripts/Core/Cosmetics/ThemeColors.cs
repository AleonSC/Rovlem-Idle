using System;
using System.Collections.Generic;
using System.Globalization;
using System.Text;

namespace Lemrov
{
    /// <summary>A group of palette variables the player colours with one wheel (Appearance → Colours).</summary>
    public enum ThemePart
    {
        /// <summary>Backgrounds, panels, borders, wells, scrims.</summary>
        Background,
        /// <summary>Body and dim text.</summary>
        Text,
        /// <summary>The accent ("gold"): highlights, main buttons, selected tabs, titles.</summary>
        Accent,
        /// <summary>Card and button edges, button hover and the selected row. Unset, they follow <see cref="Background"/>.</summary>
        Borders,
    }

    /// <summary>
    /// One cell of a colour wheel: <see cref="Hue"/> (0..<see cref="ThemeColors.Hues"/>-1, the angle) and
    /// <see cref="Ring"/> (0 = the grey centre .. <see cref="ThemeColors.Rings"/>, the saturation).
    /// </summary>
    public struct ThemePick
    {
        public readonly int Hue, Ring;
        public ThemePick(int hue, int ring) { Ring = ring; Hue = ring == 0 ? 0 : hue; }
        public bool Equals(ThemePick o) { return Hue == o.Hue && Ring == o.Ring; }
    }

    /// <summary>A named starting point: a pick per part (the old paid themes, now free).</summary>
    public sealed class ThemePreset
    {
        public readonly string Id, Name;
        public readonly ThemePick Background, Text, Accent, Borders;
        public ThemePreset(string id, string name, ThemePick bg, ThemePick borders, ThemePick text, ThemePick accent)
        { Id = id; Name = name; Background = bg; Borders = borders; Text = text; Accent = accent; }
        public ThemePick Of(ThemePart part)
        {
            switch (part)
            {
                case ThemePart.Background: return Background;
                case ThemePart.Borders: return Borders;
                case ThemePart.Text: return Text;
                default: return Accent;
            }
        }
    }

    /// <summary>
    /// The player's own colour scheme: free, picked on a wheel per <see cref="ThemePart"/>. UI Toolkit can't set USS
    /// variables at runtime, so the wheel is a grid (<see cref="Hues"/> × <see cref="Rings"/> + grey) and every cell
    /// is a generated USS class (Styles/theme-colors.uss, written by <c>Tools/CoreTests/run.sh --update-theme</c>; a core
    /// test checks it is current). Unpicked parts keep the default theme's colours (palette.uss). Each variable keeps
    /// the default theme's brightness: its lightness is solved so the luminance matches, whatever the hue.
    /// Background also sets the border variables, and Borders' classes come after it in the file, so an unset Borders
    /// follows the background.
    /// </summary>
    public static class ThemeColors
    {
        public const int Hues = 24, Rings = 4;
        public const string UssFile = "Assets/Resources/UI/Styles/theme-colors.uss";

        /// <summary>In wheel and USS order (Borders after Background, so it overrides the borders Background sets).</summary>
        public static readonly ThemePart[] Parts = { ThemePart.Background, ThemePart.Borders, ThemePart.Text, ThemePart.Accent };

        public static readonly ThemePreset[] Presets =
        {
            new ThemePreset("ember", "Emberforge", new ThemePick(1, 2), new ThemePick(1, 3), new ThemePick(2, 2), new ThemePick(1, 4)),
            new ThemePreset("frost", "Frostvale", new ThemePick(14, 2), new ThemePick(14, 2), new ThemePick(14, 1), new ThemePick(13, 3)),
            new ThemePreset("grove", "Elder Grove", new ThemePick(6, 2), new ThemePick(6, 2), new ThemePick(4, 2), new ThemePick(5, 3)),
            new ThemePreset("dusk", "Duskveil", new ThemePick(18, 2), new ThemePick(19, 3), new ThemePick(18, 1), new ThemePick(20, 3)),
        };

        public static ThemePreset Preset(string id)
        {
            foreach (var p in Presets) if (p.Id == id) return p;
            return null;
        }

        public static string PartName(ThemePart part)
        {
            switch (part)
            {
                case ThemePart.Background: return "Background";
                case ThemePart.Text: return "Text";
                case ThemePart.Borders: return "Borders";
                default: return "Accent";
            }
        }

        public static bool Valid(ThemePick p) { return p.Ring >= 0 && p.Ring <= Rings && p.Hue >= 0 && p.Hue < Hues; }

        /// <summary>"h05r3": how a pick is saved.</summary>
        public static string Encode(ThemePick p) { return "h" + p.Hue.ToString("00", CultureInfo.InvariantCulture) + "r" + p.Ring.ToString(CultureInfo.InvariantCulture); }

        public static bool TryDecode(string s, out ThemePick p)
        {
            p = new ThemePick(0, 0);
            if (s == null || s.Length < 4 || s[0] != 'h') return false;
            int r = s.IndexOf('r');
            int hue, ring;
            if (r < 2 || !int.TryParse(s.Substring(1, r - 1), NumberStyles.None, CultureInfo.InvariantCulture, out hue)
                || !int.TryParse(s.Substring(r + 1), NumberStyles.None, CultureInfo.InvariantCulture, out ring)) return false;
            p = new ThemePick(hue, ring);
            return Valid(p);
        }

        /// <summary>The USS class that applies a pick ("tc-accent-h05r3").</summary>
        public static string ClassFor(ThemePart part, ThemePick p) { return "tc-" + part.ToString().ToLowerInvariant() + "-" + Encode(p); }

        /// <summary>Hue in degrees and saturation (0..1) of a wheel cell.</summary>
        public static double HueDegrees(ThemePick p) { return p.Hue * 360.0 / Hues; }
        public static double RingFraction(ThemePick p) { return (double)p.Ring / Rings; }

        /// <summary>A cell's colour as drawn on the wheel (mid lightness, so every cell reads), 0..1 each.</summary>
        public static void WheelColor(ThemePick p, out float r, out float g, out float b)
        {
            double R, G, B;
            Hsl(HueDegrees(p), 0.85 * RingFraction(p), 0.55, out R, out G, out B);
            r = (float)R; g = (float)G; b = (float)B;
        }

        /// <summary>A palette variable a part sets: the default theme's lightness, how much of the ring's saturation it
        /// takes, its alpha, and (for translucent copies) the variable it copies the colour of.</summary>
        sealed class Var
        {
            public readonly string Name; public readonly double L, Sat, Alpha;
            public Var(string name, double l, double sat, double alpha = 1) { Name = name; L = l; Sat = sat; Alpha = alpha; }
        }

        // Lightness of each variable in the default theme (palette.uss :root), and its share of the part's saturation.
        static readonly Var[] background =
        {
            new Var("--bg", .064, 1), new Var("--bg-deep", .045, 1), new Var("--panel", .096, 1), new Var("--panel-2", .128, 1),
            new Var("--panel-3", .163, 1), new Var("--panel-hover", .148, 1), new Var("--panel-active", .151, 1.3),
            new Var("--well", .084, 1), new Var("--border", .206, 1), new Var("--border-dark", .14, 1),
            new Var("--border-light", .294, 1), new Var("--btn-hover", .198, 1), new Var("--silhouette", .027, 1, .92),
            new Var("--scrim", .016, 1, .75), new Var("--scrim-panel", .063, 1, .7), new Var("--tooltip-bg", .08, 1, .97),
            new Var("--scene-sky", .18, 1), new Var("--hero-wall-tint", .21, .6),
            // See-through cards over a skill backdrop (".themed" in skills.uss).
            new Var("--panel-glass", .128, 1, .55), new Var("--panel-glass-hover", .148, 1, .7), new Var("--panel-glass-active", .151, 1.3, .72),
            new Var("--well-glass", .084, 1, .35), new Var("--well-glass-strong", .084, 1, .8),
        };
        static readonly Var[] borders =
        {
            new Var("--border", .206, 1), new Var("--border-dark", .14, 1), new Var("--border-light", .294, 1),
            new Var("--btn-hover", .198, 1), new Var("--panel-active", .151, 1),
        };
        static readonly Var[] text =
        {
            new Var("--text", .87, 1), new Var("--text-dim", .58, .5),
            new Var("--text-faint", .87, 1, .6), new Var("--text-ghost", .87, 1, .3),
        };
        static readonly Var[] accent =
        {
            new Var("--gold", .59, .85), new Var("--gold-bright", .71, 1), new Var("--gold-dark", .36, .65),
            new Var("--gold-pale", .88, 1), new Var("--on-gold", .07, .6), new Var("--on-gold-dark", .94, .6),
            new Var("--on-tone", .06, .6, .85), new Var("--brand-shadow", .22, .65),
            new Var("--hero-glow", .59, .85, .18), new Var("--chart-cross", .71, 1, .55), new Var("--shine", .88, 1, .18),
        };

        /// <summary>The most saturation a part reaches on the outer ring.</summary>
        static double MaxSat(ThemePart part)
        {
            switch (part)
            {
                case ThemePart.Background: return .45;
                case ThemePart.Borders: return .6;
                case ThemePart.Text: return .7;
                default: return .9;
            }
        }

        static Var[] VarsOf(ThemePart part)
        {
            switch (part)
            {
                case ThemePart.Background: return background;
                case ThemePart.Borders: return borders;
                case ThemePart.Text: return text;
                default: return accent;
            }
        }

        /// <summary>Every variable a pick sets, as USS values ("#rrggbb" or "rgba(r, g, b, a)").</summary>
        public static List<KeyValuePair<string, string>> Variables(ThemePart part, ThemePick p)
        {
            var list = new List<KeyValuePair<string, string>>();
            foreach (var v in VarsOf(part))
            {
                double r, g, b;
                Solve(HueDegrees(p), Math.Min(1, MaxSat(part) * RingFraction(p) * v.Sat), v.L, out r, out g, out b);
                list.Add(new KeyValuePair<string, string>(v.Name, Css(r, g, b, v.Alpha)));
            }
            return list;
        }

        /// <summary>A part's main colour for a pick (--panel-2, --border-light, --text, --gold), 0..1 each.</summary>
        public static void MainColor(ThemePart part, ThemePick p, out float r, out float g, out float b)
        {
            var v = VarsOf(part)[part == ThemePart.Background ? 3 : part == ThemePart.Borders ? 2 : 0];
            double R, G, B;
            Solve(HueDegrees(p), Math.Min(1, MaxSat(part) * RingFraction(p) * v.Sat), v.L, out R, out G, out B);
            r = (float)R; g = (float)G; b = (float)B;
        }

        /// <summary>The whole generated style file: a class per part and cell.</summary>
        public static string Uss()
        {
            var sb = new StringBuilder();
            sb.Append("/* GENERATED by Tools/CoreTests/run.sh --update-theme from Core/Cosmetics/ThemeColors.cs: don't edit.\n");
            sb.Append("   The player's own colours (Appearance → Colours): one class per wheel cell, put on .app by Skin.cs. */\n");
            foreach (var part in Parts)
                for (int ring = 0; ring <= Rings; ring++)
                    for (int hue = 0; hue < (ring == 0 ? 1 : Hues); hue++)
                    {
                        var p = new ThemePick(hue, ring);
                        sb.Append('.').Append(ClassFor(part, p)).Append(" {");
                        foreach (var kv in Variables(part, p)) sb.Append(' ').Append(kv.Key).Append(": ").Append(kv.Value).Append(';');
                        sb.Append(" }\n");
                    }
            return sb.ToString();
        }

        // ---------------- Colour maths ----------------

        /// <summary>The colour of this hue and saturation whose luminance equals a grey of lightness
        /// <paramref name="l"/>, so a blue accent is as bright as the default gold.</summary>
        static void Solve(double hue, double sat, double l, out double r, out double g, out double b)
        {
            double target = Luminance(l, l, l), lo = 0, hi = 1;
            for (int i = 0; i < 30; i++)
            {
                double mid = (lo + hi) / 2;
                Hsl(hue, sat, mid, out r, out g, out b);
                if (Luminance(r, g, b) < target) lo = mid; else hi = mid;
            }
            Hsl(hue, sat, (lo + hi) / 2, out r, out g, out b);
        }

        static double Linear(double c) { return c <= 0.04045 ? c / 12.92 : Math.Pow((c + 0.055) / 1.055, 2.4); }
        static double Luminance(double r, double g, double b) { return 0.2126 * Linear(r) + 0.7152 * Linear(g) + 0.0722 * Linear(b); }

        static void Hsl(double h, double s, double l, out double r, out double g, out double b)
        {
            double c = (1 - Math.Abs(2 * l - 1)) * s;
            double hp = (h % 360) / 60.0;
            double x = c * (1 - Math.Abs(hp % 2 - 1));
            double r1 = 0, g1 = 0, b1 = 0;
            if (hp < 1) { r1 = c; g1 = x; }
            else if (hp < 2) { r1 = x; g1 = c; }
            else if (hp < 3) { g1 = c; b1 = x; }
            else if (hp < 4) { g1 = x; b1 = c; }
            else if (hp < 5) { r1 = x; b1 = c; }
            else { r1 = c; b1 = x; }
            double m = l - c / 2;
            r = r1 + m; g = g1 + m; b = b1 + m;
        }

        static int Byte(double c) { return (int)Math.Round(Math.Max(0, Math.Min(1, c)) * 255); }

        static string Css(double r, double g, double b, double alpha)
        {
            var ci = CultureInfo.InvariantCulture;
            if (alpha >= 1) return "#" + Byte(r).ToString("x2", ci) + Byte(g).ToString("x2", ci) + Byte(b).ToString("x2", ci);
            return "rgba(" + Byte(r).ToString(ci) + ", " + Byte(g).ToString(ci) + ", " + Byte(b).ToString(ci) + ", " + alpha.ToString("0.##", ci) + ")";
        }
    }
}
