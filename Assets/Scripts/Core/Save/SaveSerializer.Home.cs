using System;
using System.Collections.Generic;
using Lemrov.Util;

namespace Lemrov.Save
{
    // The house (Home.cs): room id → pieces { id, col, ribbons }. Additive: saves without it load an empty house.
    // Ids are checked against content when the game starts (Home.Normalize).
    public static partial class SaveSerializer
    {
        static void WriteHome(GameState s, Dictionary<string, object> d)
        {
            if (s.Home.Rooms.Count == 0) return;
            var rooms = new Dictionary<string, object>();
            foreach (var kv in s.Home.Rooms)
            {
                var list = new List<object>();
                foreach (var p in kv.Value)
                {
                    var e = new Dictionary<string, object> { { "id", p.ItemId }, { "col", (long)p.Col } };
                    if (p.Ribbons != null)
                    {
                        var pegs = new List<object>();
                        foreach (var r in p.Ribbons) pegs.Add(r ?? "");
                        e["ribbons"] = pegs;
                    }
                    list.Add(e);
                }
                if (list.Count > 0) rooms[kv.Key] = list;
            }
            if (rooms.Count > 0) d["home"] = rooms;
        }

        static void ReadHome(Dictionary<string, object> d, GameState s)
        {
            var rooms = Json.GetObject(d, "home");
            if (rooms == null) return;
            foreach (var kv in rooms)
            {
                var arr = kv.Value as List<object>;
                if (arr == null) continue;
                foreach (var o in arr)
                {
                    var e = o as Dictionary<string, object>;
                    var id = e != null ? Json.GetString(e, "id") : null;
                    if (string.IsNullOrEmpty(id)) continue;
                    var p = new PlacedPiece { ItemId = id, Col = (int)Math.Max(-1, Math.Min(Home.Columns, Json.GetLong(e, "col"))) };
                    var pegs = Json.GetArray(e, "ribbons");
                    if (pegs != null)
                    {
                        p.Ribbons = new string[Math.Min(pegs.Count, 32)];
                        for (int i = 0; i < p.Ribbons.Length; i++)
                        {
                            var r = pegs[i] as string;
                            p.Ribbons[i] = string.IsNullOrEmpty(r) ? null : r;
                        }
                    }
                    s.Home.Room(kv.Key).Add(p);
                }
            }
        }
    }
}
