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
