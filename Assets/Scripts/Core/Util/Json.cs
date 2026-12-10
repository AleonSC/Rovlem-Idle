using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.Text;

namespace Rovlem.Util
{
    /// <summary>
    /// Minimal JSON reader/writer with no Unity or package dependency, so saves can be
    /// written and tested in plain C#. Objects are Dictionary&lt;string, object&gt;, arrays
    /// are List&lt;object&gt;, numbers are long (integers) or double, plus string/bool/null.
    /// </summary>
    public static class Json
    {
        // ---------- Writing ----------

        public static string Write(object value, bool pretty = true) { return Write(value, pretty, null); }

        /// <summary>
        /// JSON has no NaN or infinity, so they are written as 0 (a save must never fail). Their paths
        /// ("skills.mining.xp") are added to <paramref name="nonFinite"/> when given, so a rules bug that made one
        /// shows up instead of being quietly reset.
        /// </summary>
        public static string Write(object value, bool pretty, List<string> nonFinite)
        {
            var sb = new StringBuilder();
            WriteValue(sb, value, pretty, 0, "", nonFinite);
            return sb.ToString();
        }

        static void WriteValue(StringBuilder sb, object v, bool pretty, int indent, string path, List<string> nonFinite)
        {
            if (v == null) { sb.Append("null"); return; }
            var s = v as string;
            if (s != null) { WriteString(sb, s); return; }
            if (v is bool) { sb.Append((bool)v ? "true" : "false"); return; }
            if (v is double || v is float || v is decimal)
            {
                double d = Convert.ToDouble(v, CultureInfo.InvariantCulture);
                if (double.IsNaN(d) || double.IsInfinity(d))
                {
                    if (nonFinite != null) nonFinite.Add(path);
                    d = 0;
                }
                sb.Append(d.ToString("R", CultureInfo.InvariantCulture));
                return;
            }
            if (v is int || v is long || v is short || v is byte || v is uint)
            {
                sb.Append(Convert.ToInt64(v, CultureInfo.InvariantCulture).ToString(CultureInfo.InvariantCulture));
                return;
            }
            var dict = v as IDictionary<string, object>;
            if (dict != null) { WriteObject(sb, dict, pretty, indent, path, nonFinite); return; }
            var list = v as IList;
            if (list != null) { WriteArray(sb, list, pretty, indent, path, nonFinite); return; }
            throw new ArgumentException("Json: unsupported type " + v.GetType().Name);
        }

        static void WriteObject(StringBuilder sb, IDictionary<string, object> dict, bool pretty, int indent, string path, List<string> nonFinite)
        {
            if (dict.Count == 0) { sb.Append("{}"); return; }
            sb.Append('{');
            bool first = true;
            foreach (var kv in dict)
            {
                if (!first) sb.Append(',');
                first = false;
                NewLine(sb, pretty, indent + 1);
                WriteString(sb, kv.Key);
                sb.Append(pretty ? ": " : ":");
                WriteValue(sb, kv.Value, pretty, indent + 1, path.Length == 0 ? kv.Key : path + "." + kv.Key, nonFinite);
            }
            NewLine(sb, pretty, indent);
            sb.Append('}');
        }

        static void WriteArray(StringBuilder sb, IList list, bool pretty, int indent, string path, List<string> nonFinite)
        {
            if (list.Count == 0) { sb.Append("[]"); return; }
            // Short rows of plain values (history samples, id lists) stay on one line.
            bool flat = true;
            foreach (var o in list) if (o is IDictionary || (o is IList && !(o is string))) { flat = false; break; }
            if (flat)
            {
                sb.Append('[');
                for (int i = 0; i < list.Count; i++)
                {
                    if (i > 0) sb.Append(pretty ? ", " : ",");
                    WriteValue(sb, list[i], pretty, indent + 1, path + "[" + i + "]", nonFinite);
                }
                sb.Append(']');
                return;
            }
            sb.Append('[');
            for (int i = 0; i < list.Count; i++)
            {
                if (i > 0) sb.Append(',');
                NewLine(sb, pretty, indent + 1);
                WriteValue(sb, list[i], pretty, indent + 1, path + "[" + i + "]", nonFinite);
            }
            NewLine(sb, pretty, indent);
            sb.Append(']');
        }

        static void NewLine(StringBuilder sb, bool pretty, int indent)
        {
            if (!pretty) return;
            sb.Append('\n');
            sb.Append(' ', indent * 2);
        }

        static void WriteString(StringBuilder sb, string s)
        {
            sb.Append('"');
            foreach (char c in s)
            {
                switch (c)
                {
                    case '"': sb.Append("\\\""); break;
                    case '\\': sb.Append("\\\\"); break;
                    case '\n': sb.Append("\\n"); break;
                    case '\r': sb.Append("\\r"); break;
                    case '\t': sb.Append("\\t"); break;
                    case '\b': sb.Append("\\b"); break;
                    case '\f': sb.Append("\\f"); break;
                    default:
                        if (c < 0x20) sb.Append("\\u").Append(((int)c).ToString("x4"));
                        else sb.Append(c);
                        break;
                }
            }
            sb.Append('"');
        }

        // ---------- Reading ----------

        public static object Parse(string text)
        {
            if (text == null) throw new FormatException("Json: null input");
            int i = 0;
            object v = ParseValue(text, ref i, 0);
            SkipWs(text, ref i);
            if (i != text.Length) throw new FormatException("Json: trailing characters at " + i);
            return v;
        }

        public static Dictionary<string, object> ParseObject(string text)
        {
            var obj = Parse(text) as Dictionary<string, object>;
            if (obj == null) throw new FormatException("Json: root is not an object");
            return obj;
        }

        /// <summary>Deeper nesting is refused: a pasted save code can't overflow the stack (which can't be caught).</summary>
        public const int MaxDepth = 64;

        static object ParseValue(string t, ref int i, int depth)
        {
            if (depth > MaxDepth) throw new FormatException("Json: nested too deeply at " + i);
            SkipWs(t, ref i);
            if (i >= t.Length) throw new FormatException("Json: unexpected end");
            char c = t[i];
            if (c == '{') return ParseObj(t, ref i, depth + 1);
            if (c == '[') return ParseArr(t, ref i, depth + 1);
            if (c == '"') return ParseStr(t, ref i);
            if (c == 't' && Match(t, ref i, "true")) return true;
            if (c == 'f' && Match(t, ref i, "false")) return false;
            if (c == 'n' && Match(t, ref i, "null")) return null;
            if (c == '-' || (c >= '0' && c <= '9')) return ParseNum(t, ref i);
            throw new FormatException("Json: unexpected '" + c + "' at " + i);
        }

        static bool Match(string t, ref int i, string word)
        {
            if (string.CompareOrdinal(t, i, word, 0, word.Length) != 0)
                throw new FormatException("Json: bad literal at " + i);
            i += word.Length;
            return true;
        }

        static Dictionary<string, object> ParseObj(string t, ref int i, int depth)
        {
            var d = new Dictionary<string, object>();
            i++; // {
            SkipWs(t, ref i);
            if (i < t.Length && t[i] == '}') { i++; return d; }
            while (true)
            {
                SkipWs(t, ref i);
                if (i >= t.Length || t[i] != '"') throw new FormatException("Json: expected key at " + i);
                string key = ParseStr(t, ref i);
                SkipWs(t, ref i);
                if (i >= t.Length || t[i] != ':') throw new FormatException("Json: expected ':' at " + i);
                i++;
                d[key] = ParseValue(t, ref i, depth);
                SkipWs(t, ref i);
                if (i >= t.Length) throw new FormatException("Json: unterminated object");
                if (t[i] == ',') { i++; continue; }
                if (t[i] == '}') { i++; return d; }
                throw new FormatException("Json: expected ',' or '}' at " + i);
            }
        }

        static List<object> ParseArr(string t, ref int i, int depth)
        {
            var list = new List<object>();
            i++; // [
            SkipWs(t, ref i);
            if (i < t.Length && t[i] == ']') { i++; return list; }
            while (true)
            {
                list.Add(ParseValue(t, ref i, depth));
                SkipWs(t, ref i);
                if (i >= t.Length) throw new FormatException("Json: unterminated array");
                if (t[i] == ',') { i++; continue; }
                if (t[i] == ']') { i++; return list; }
                throw new FormatException("Json: expected ',' or ']' at " + i);
            }
        }

        static string ParseStr(string t, ref int i)
        {
            var sb = new StringBuilder();
            i++; // opening quote
            while (i < t.Length)
            {
                char c = t[i++];
                if (c == '"') return sb.ToString();
                if (c != '\\') { sb.Append(c); continue; }
                if (i >= t.Length) break;
                char e = t[i++];
                switch (e)
                {
                    case '"': sb.Append('"'); break;
                    case '\\': sb.Append('\\'); break;
                    case '/': sb.Append('/'); break;
                    case 'n': sb.Append('\n'); break;
                    case 'r': sb.Append('\r'); break;
                    case 't': sb.Append('\t'); break;
                    case 'b': sb.Append('\b'); break;
                    case 'f': sb.Append('\f'); break;
                    case 'u':
                        if (i + 4 > t.Length) throw new FormatException("Json: bad \\u escape");
                        sb.Append((char)int.Parse(t.Substring(i, 4), NumberStyles.HexNumber, CultureInfo.InvariantCulture));
                        i += 4;
                        break;
                    default: throw new FormatException("Json: bad escape \\" + e);
                }
            }
            throw new FormatException("Json: unterminated string");
        }

        static object ParseNum(string t, ref int i)
        {
            int start = i;
            bool isFloat = false;
            if (t[i] == '-') i++;
            while (i < t.Length)
            {
                char c = t[i];
                if (c >= '0' && c <= '9') { i++; continue; }
                if (c == '.' || c == 'e' || c == 'E' || c == '+' || c == '-') { isFloat = true; i++; continue; }
                break;
            }
            string s = t.Substring(start, i - start);
            long l;
            if (!isFloat && long.TryParse(s, NumberStyles.Integer, CultureInfo.InvariantCulture, out l)) return l;
            return double.Parse(s, NumberStyles.Float, CultureInfo.InvariantCulture);
        }

        static void SkipWs(string t, ref int i)
        {
            while (i < t.Length && char.IsWhiteSpace(t[i])) i++;
        }

        // ---------- Typed getters for parsed objects ----------

        public static string GetString(Dictionary<string, object> d, string key, string fallback = null)
        {
            object v;
            return d != null && d.TryGetValue(key, out v) && v is string ? (string)v : fallback;
        }

        public static double GetDouble(Dictionary<string, object> d, string key, double fallback = 0)
        {
            object v;
            if (d == null || !d.TryGetValue(key, out v) || v == null) return fallback;
            if (v is long) return (long)v;
            if (v is double) return (double)v;
            return fallback;
        }

        public static long GetLong(Dictionary<string, object> d, string key, long fallback = 0)
        {
            object v;
            if (d == null || !d.TryGetValue(key, out v) || v == null) return fallback;
            if (v is long) return (long)v;
            if (v is double)
            {
                // Out-of-range doubles would wrap when cast; clamp them instead.
                double x = Math.Round((double)v);
                if (double.IsNaN(x)) return fallback;
                if (x >= long.MaxValue) return long.MaxValue;
                if (x <= long.MinValue) return long.MinValue;
                return (long)x;
            }
            return fallback;
        }

        /// <summary>Clamped to int range, so a huge number can't wrap round to a small one.</summary>
        public static int GetInt(Dictionary<string, object> d, string key, int fallback = 0)
        {
            return (int)Math.Max(int.MinValue, Math.Min(int.MaxValue, GetLong(d, key, fallback)));
        }

        public static bool GetBool(Dictionary<string, object> d, string key, bool fallback = false)
        {
            object v;
            return d != null && d.TryGetValue(key, out v) && v is bool ? (bool)v : fallback;
        }

        public static Dictionary<string, object> GetObject(Dictionary<string, object> d, string key)
        {
            object v;
            return d != null && d.TryGetValue(key, out v) ? v as Dictionary<string, object> : null;
        }

        public static List<object> GetArray(Dictionary<string, object> d, string key)
        {
            object v;
            return d != null && d.TryGetValue(key, out v) ? v as List<object> : null;
        }
    }
}
