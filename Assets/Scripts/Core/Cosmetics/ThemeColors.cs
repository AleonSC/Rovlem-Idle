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
    /// One colour of the scheme: <see cref="Hue"/> (0..<see cref="ThemeColors.Hues"/>-1, the wheel's angle) and
    /// <see cref="Sat"/> (0 = grey .. <see cref="ThemeColors.Sats"/>, the saturation bar's step). The wheel shows every
    /// <see cref="ThemeColors.Steps"/>th step as a ring; <see cref="Ring"/> is the ring a pick sits on.
    /// </summary>
    public struct ThemePick
    {
        public readonly int Hue, Sat;
        public ThemePick(int hue, int sat) { Sat = sat; Hue = sat == 0 ? 0 : hue; }
        /// <summary>The wheel ring nearest this pick (never the grey centre unless it is grey).</summary>
        public int Ring { get { return Sat == 0 ? 0 : Math.Max(1, (Sat + ThemeColors.Steps / 2) / ThemeColors.Steps); } }
        public bool Equals(ThemePick o) { return Hue == o.Hue && Sat == o.Sat; }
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
    /// is a generated USS class (each of <see cref="Sats"/> saturation steps, not just the rings) (Styles/theme-colors.uss, written by <c>Tools/CoreTests/run.sh --update-theme</c>; a core
    /// test checks it is current). Unpicked parts keep the default theme's colours (palette.uss). Each variable keeps
    /// the default theme's brightness: its lightness is solved so the luminance matches, whatever the hue.
    /// Background also sets the border variables, and Borders' classes come after it in the file, so an unset Borders
    /// follows the background.
    /// </summary>
    public static class ThemeColors
    {
        /// <summary>Wheel slices and rings; the saturation bar has <see cref="Steps"/> steps per ring.</summary>
        public const int Hues = 24, Rings = 4, Steps = 3, Sats = Rings * Steps;

        /// <summary>The pick at a wheel cell (ring 0 = grey).</summary>
        public static ThemePick OnRing(int hue, int ring) { return new ThemePick(hue, ring * Steps); }
        public const string UssFile = "Assets/Resources/UI/Styles/theme-colors.uss";

        /// <summary>In wheel and USS order (Borders after Background, so it overrides the borders Background sets).</summary>
        public static readonly ThemePart[] Parts = { ThemePart.Background, ThemePart.Borders, ThemePart.Text, ThemePart.Accent };

        public static readonly ThemePreset[] Presets =
        {
            new ThemePreset("ember", "Emberforge", OnRing(1, 2), OnRing(1, 3), OnRing(2, 2), OnRing(1, 4)),
            new ThemePreset("frost", "Frostvale", OnRing(14, 2), OnRing(14, 2), OnRing(14, 1), OnRing(13, 3)),
            new ThemePreset("grove", "Elder Grove", OnRing(6, 2), OnRing(6, 2), OnRing(4, 2), OnRing(5, 3)),
            new ThemePreset("dusk", "Duskveil", OnRing(18, 2), OnRing(19, 3), OnRing(18, 1), OnRing(20, 3)),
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

        public static bool Valid(ThemePick p) { return p.Sat >= 0 && p.Sat <= Sats && p.Hue >= 0 && p.Hue < Hues; }

        /// <summary>"h05s09": how a pick is saved. Older saves wrote the ring ("h05r3"); <see cref="TryDecode"/> reads both.</summary>
        public static string Encode(ThemePick p) { return "h" + p.Hue.ToString("00", CultureInfo.InvariantCulture) + "s" + p.Sat.ToString("00", CultureInfo.InvariantCulture); }

        public static bool TryDecode(string s, out ThemePick p)
        {
            p = new ThemePick(0, 0);
            if (s == null || s.Length < 4 || s[0] != 'h') return false;
            int r = s.IndexOf('r'), at = r >= 0 ? r : s.IndexOf('s');
            int hue, n;
            if (at < 2 || !int.TryParse(s.Substring(1, at - 1), NumberStyles.None, CultureInfo.InvariantCulture, out hue)
                || !int.TryParse(s.Substring(at + 1), NumberStyles.None, CultureInfo.InvariantCulture, out n)) return false;
            if (r >= 0 && n > Rings) return false; // an old ring past the outer one
            p = new ThemePick(hue, r >= 0 ? n * Steps : n);
            return Valid(p);
        }

        /// <summary>The USS class that applies a pick ("tc-accent-h05s09").</summary>
        public static string ClassFor(ThemePart part, ThemePick p) { return "tc-" + part.ToString().ToLowerInvariant() + "-" + Encode(p); }

        /// <summary>Hue in degrees and saturation (0..1) of a wheel cell.</summary>
        public static double HueDegrees(ThemePick p) { return p.Hue * 360.0 / Hues; }
        public static double SatFraction(ThemePick p) { return (double)p.Sat / Sats; }

        /// <summary>A cell's colour as drawn on the wheel (mid lightness, so every cell reads), 0..1 each.</summary>
        public static void WheelColor(ThemePick p, out float r, out float g, out float b)
        {
            double R, G, B;
            Hsl(HueDegrees(p), 0.85 * SatFraction(p), 0.55, out R, out G, out B);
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
            new Var("--scene-sky", .18, 1), new Var("--door-wall-tint", .40, .6),
            // A node card's art area over its blurred backdrop (".themed" in skills.uss).
            new Var("--well-glass", .084, 1, .35),
            // A card over a skill backdrop that should let it show through a little (the combat style pages).
            new Var("--panel-glass", .096, 1, .82),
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

        /// <summary>The most saturation a part reaches at the bar's last step (the outer ring).</summary>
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
                Solve(HueDegrees(p), Math.Min(1, MaxSat(part) * SatFraction(p) * v.Sat), v.L, out r, out g, out b);
                list.Add(new KeyValuePair<string, string>(v.Name, Css(r, g, b, v.Alpha)));
            }
            return list;
        }

        /// <summary>A part's main colour for a pick (--panel-2, --border-light, --text, --gold), 0..1 each.</summary>
        public static void MainColor(ThemePart part, ThemePick p, out float r, out float g, out float b)
        {
            var v = VarsOf(part)[part == ThemePart.Background ? 3 : part == ThemePart.Borders ? 2 : 0];
            double R, G, B;
            Solve(HueDegrees(p), Math.Min(1, MaxSat(part) * SatFraction(p) * v.Sat), v.L, out R, out G, out B);
            r = (float)R; g = (float)G; b = (float)B;
        }

        /// <summary>The whole generated style file: a class per part and cell.</summary>
        public static string Uss()
        {
            var sb = new StringBuilder();
            sb.Append("/* GENERATED by Tools/CoreTests/run.sh --update-theme from Core/Cosmetics/ThemeColors.cs: don't edit.\n");
            sb.Append("   The player's own colours (Appearance → Colours): one class per wheel cell, put on .app by Skin.cs. */\n");
            foreach (var part in Parts)
                for (int sat = 0; sat <= Sats; sat++)
                    for (int hue = 0; hue < (sat == 0 ? 1 : Hues); hue++)
                    {
                        var p = new ThemePick(hue, sat);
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
