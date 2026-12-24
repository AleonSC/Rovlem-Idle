using System;
using System.Globalization;

namespace Lemrov.Util
{
    /// <summary>Player-facing number and time text, shared by every screen.</summary>
    public static class Format
    {
        static readonly CultureInfo Inv = CultureInfo.InvariantCulture;

        /// <summary>Text a player typed (profile and bank tab names), made safe to show: drops '&lt;' and '&gt;' so
        /// labels can't read it as rich-text tags (&lt;size=200&gt;). Every place that stores or loads such text calls this.</summary>
        public static string PlayerText(string text)
        {
            if (text == null) return null;
            if (text.IndexOf('<') < 0 && text.IndexOf('>') < 0) return text;
            return text.Replace("<", "").Replace(">", "");
        }

        /// <summary>Setting: show every number in full (12,345,678) instead of 12.3M.</summary>
        public static bool FullNumbers
        {
            get { return fullNumbers; }
            set { if (fullNumbers != value) { fullNumbers = value; Version++; } }
        }
        static bool fullNumbers;

        /// <summary>Goes up whenever a format setting changes, so UI text built with the old format can be rebuilt.</summary>
        public static int Version { get; private set; }

        /// <summary>"a Logging Camp", "an Iron Stove", "an item": <paramref name="word"/> with its indefinite article
        /// (by its first letter).</summary>
        public static string Article(string word)
        {
            if (string.IsNullOrEmpty(word)) return word;
            return ("aeiouAEIOU".IndexOf(word[0]) >= 0 ? "an " : "a ") + word;
        }

        /// <summary>9,999 / 12.3K / 4.56M / 7.89B (or the full number when <see cref="FullNumbers"/> is on).</summary>
        public static string Compact(double n)
        {
            if (FullNumbers) return (n < 0 ? "-" : "") + Whole(Math.Abs(n));
            double a = Math.Abs(n);
            string sign = n < 0 ? "-" : "";
            if (a < 10000) return sign + Math.Floor(a).ToString("N0", Inv);
            if (a < 1e6) return sign + Trim(a / 1e3) + "K";
            if (a < 1e9) return sign + Trim(a / 1e6) + "M";
            return sign + Trim(a / 1e9) + "B";
        }

        /// <summary>At most four characters for a tiny box (a buy card's price and bank count): 999 / 1.5K / 14K / 125K /
        /// 4.5M. Ignores <see cref="FullNumbers"/>: the box shows the full number on hover.</summary>
        public static string Short(double n)
        {
            double a = Math.Abs(n);
            string sign = n < 0 ? "-" : "";
            if (a < 1000) return sign + Math.Floor(a).ToString("0", Inv);
            if (a < 1e6) return sign + Brief(a / 1e3) + "K";
            if (a < 1e9) return sign + Brief(a / 1e6) + "M";
            return sign + Brief(a / 1e9) + "B";
        }

        /// <summary>One decimal under 10 (1.5), whole from 10 (14, 125); truncated.</summary>
        static string Brief(double v) { return v >= 10 ? Math.Floor(v).ToString("0", Inv) : (Math.Floor(v * 10) / 10).ToString("0.#", Inv); }

        static string Trim(double v)
        {
            // 3 significant digits, truncated so 999.99K never shows as 1000K.
            if (v >= 100) return Math.Floor(v).ToString("0", Inv);
            if (v >= 10) return (Math.Floor(v * 10) / 10).ToString("0.#", Inv);
            return (Math.Floor(v * 100) / 100).ToString("0.##", Inv);
        }

        public static string Whole(double n) { return Math.Floor(n).ToString("N0", Inv); }

        /// <summary>2d 3h / 3h 12m / 5m 3s / 12s</summary>
        public static string Duration(double seconds)
        {
            if (seconds < 0) seconds = 0;
            var t = TimeSpan.FromSeconds(seconds);
            if (t.TotalDays >= 1) return (int)t.TotalDays + "d " + t.Hours + "h";
            if (t.TotalHours >= 1) return (int)t.TotalHours + "h " + t.Minutes + "m";
            if (t.TotalMinutes >= 1) return t.Minutes + "m " + t.Seconds + "s";
            return t.Seconds + "s";
        }

        /// <summary>A planned time in whole minutes: "45m", "1h", "1h 30m", "24h".</summary>
        public static string Minutes(int minutes)
        {
            if (minutes < 60) return Math.Max(0, minutes) + "m";
            return minutes / 60 + "h" + (minutes % 60 > 0 ? " " + minutes % 60 + "m" : "");
        }

        /// <summary>just now / 5m ago / 3h ago / 2d ago</summary>
        public static string Ago(DateTime thenUtc, DateTime nowUtc)
        {
            double s = (nowUtc - thenUtc).TotalSeconds;
            if (s < 60) return "just now";
            if (s < 3600) return (int)(s / 60) + "m ago";
            if (s < 86400) return (int)(s / 3600) + "h ago";
            return (int)(s / 86400) + "d ago";
        }

        /// <summary>Seconds with one decimal: "2.7s".</summary>
        public static string Seconds(double s) { return s.ToString("0.0#", Inv) + "s"; }

        /// <summary>A countdown given in tenths of a second, always with its decimal so it doesn't jump about: "2.0s".</summary>
        public static string Tenths(int tenths) { return (tenths / 10.0).ToString("0.0", Inv) + "s"; }

        /// <summary>An item name for a count: "1 Bronze Bar", "10 Bronze Bars", "2 Potatoes" (names already ending in s stay).</summary>
        public static string Plural(string name, long n)
        {
            if (n == 1 || string.IsNullOrEmpty(name) || name.EndsWith("s", StringComparison.Ordinal)) return name;
            if (name.EndsWith("y", StringComparison.Ordinal) && name.Length > 1 && "aeiou".IndexOf(name[name.Length - 2]) < 0) return name.Substring(0, name.Length - 1) + "ies"; // harpies
            if (name.EndsWith("Wolf", StringComparison.OrdinalIgnoreCase)) return name.Substring(0, name.Length - 1) + "ves";
            foreach (var end in new[] { "o", "x", "sh", "ch" }) if (name.EndsWith(end, StringComparison.Ordinal)) return name + "es"; // phoenixes
            return name + "s";
        }

        /// <summary>A 0..1 chance as a percent: "30%", "2.5%", "0.25%".</summary>
        public static string Percent(double f) { return (f * 100).ToString(f < 0.01 ? "0.0#" : "0.#", Inv) + "%"; }

        /// <summary>Progress as a whole percent, rounded down so "100%" only shows when it's done: "99%".</summary>
        public static string PercentDone(double f) { return Math.Floor(f * 100).ToString(Inv) + "%"; }

        /// <summary>A drop's amount: "×3" or "×2–4".</summary>
        public static string Qty(Drop d) { return "×" + (d.Min == d.Max ? d.Min.ToString(Inv) : d.Min.ToString(Inv) + "–" + d.Max.ToString(Inv)); }
    }
}
