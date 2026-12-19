using System;
using System.Collections.Generic;
using Lemrov.Util;

namespace Lemrov.Save
{
    // The Trading Post (TradingPost.cs): the day of the last purchase and what was bought that day. Additive: saves
    // without it load with full stock.
    public static partial class SaveSerializer
    {
        static void WriteTrading(GameState s, Dictionary<string, object> d)
        {
            var t = s.Trade;
            var bought = new Dictionary<string, object>();
            foreach (var kv in t.Bought) if (kv.Value > 0) bought[kv.Key] = kv.Value;
            d["trading"] = new Dictionary<string, object> { { "day", (long)t.Day }, { "bought", bought } };
        }

        static void ReadTrading(Dictionary<string, object> d, GameState s)
        {
            var e = Json.GetObject(d, "trading");
            if (e == null) return;
            var t = s.Trade;
            t.Day = (int)Math.Max(-1, Math.Min(int.MaxValue, Json.GetLong(e, "day", -1)));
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
