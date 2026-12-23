using System;
using System.Collections.Generic;
using Lemrov.Util;

namespace Lemrov.Save
{
    // The Trading Post (TradingPost.cs): the restock of the last purchase and what was bought in it. Additive: saves
    // without it, or from before restocks rotated (a "day" instead of a "window"), load with full stock.
    public static partial class SaveSerializer
    {
        static void WriteTrading(GameState s, Dictionary<string, object> d)
        {
            var t = s.Trade;
            var bought = new Dictionary<string, object>();
            foreach (var kv in t.Bought) if (kv.Value > 0) bought[kv.Key] = kv.Value;
            d["trading"] = new Dictionary<string, object> { { "window", (long)t.Window }, { "bought", bought } };
        }

        // wells: Arcana's stores (Wells.cs), store id -> amount. Additive: absent = all empty. Amounts are capped by
        // the content when a well next fills or drains.
        static void WriteWells(GameState s, Dictionary<string, object> d)
        {
            var w = new Dictionary<string, object>();
            foreach (var kv in s.Wells) if (kv.Value > 0) w[kv.Key] = kv.Value;
            if (w.Count > 0) d["wells"] = w;
        }

        static void ReadWells(Dictionary<string, object> d, GameState s)
        {
            var w = Json.GetObject(d, "wells");
            if (w == null) return;
            foreach (var kv in w)
            {
                double v = Json.GetDouble(w, kv.Key);
                if (v > 0 && !double.IsNaN(v) && !double.IsInfinity(v)) s.Wells[kv.Key] = v;
            }
        }

        // divination: the surge and the omens (Omens.cs). Additive: absent = the first energy's turn, no omens. Checked against
        // the content by Omens.Normalize when the Game is made.
        static void WriteDivination(GameState s, Dictionary<string, object> d)
        {
            var o = new Dictionary<string, object> { { "surge", s.SurgeEnergy }, { "left", s.SurgeLeft } };
            if (s.FollowSurge) o["follow"] = true;
            if (s.OmenReadings.Count > 0) o["readings"] = Counts(s.OmenReadings);
            if (s.OmenLeft.Count > 0) o["waiting"] = Counts(s.OmenLeft);
            if (s.OmensHeld.Count > 0) o["held"] = new List<object>(s.OmensHeld);
            d["divination"] = o;
        }

        static Dictionary<string, object> Counts(Dictionary<string, int> from)
        {
            var to = new Dictionary<string, object>();
            foreach (var kv in from) to[kv.Key] = (long)kv.Value;
            return to;
        }

        static void ReadDivination(Dictionary<string, object> d, GameState s)
        {
            var o = Json.GetObject(d, "divination");
            if (o == null) return;
            s.SurgeEnergy = Json.GetString(o, "surge");
            s.SurgeLeft = Json.GetDouble(o, "left");
            s.FollowSurge = Json.GetBool(o, "follow");
            var readings = Json.GetObject(o, "readings");
            if (readings != null) foreach (var kv in readings) s.OmenReadings[kv.Key] = Json.GetInt(readings, kv.Key);
            var waiting = Json.GetObject(o, "waiting");
            if (waiting != null) foreach (var kv in waiting) s.OmenLeft[kv.Key] = Json.GetInt(waiting, kv.Key);
            var held = Json.GetArray(o, "held");
            if (held != null) foreach (var h in held) if (h is string) s.OmensHeld.Add((string)h);
        }

        static void ReadTrading(Dictionary<string, object> d, GameState s)
        {
            var e = Json.GetObject(d, "trading");
            if (e == null) return;
            var t = s.Trade;
            t.Window = (int)Math.Max(-1, Math.Min(int.MaxValue, Json.GetLong(e, "window", -1)));
            if (t.Window < 0) return;
            var bought = Json.GetObject(e, "bought");
            if (bought != null)
                foreach (var kv in bought)
                {
                    long n = Json.GetLong(bought, kv.Key);
                    if (n > 0) t.Bought[kv.Key] = n;
                }
        }
    }
}
