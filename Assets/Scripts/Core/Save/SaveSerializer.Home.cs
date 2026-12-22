using System;
using System.Collections.Generic;
using Lemrov.Util;

namespace Lemrov.Save
{
    // The house (Home.cs): room id → pieces { id, col, row, flip, ribbons }. Additive: saves without it load an empty house,
    // and pieces without a row (before rooms had depth) get their kind's usual one (Home.Normalize).
    // shackRepairs: the Abandoned Shack's repairs done (Shack.cs), 0 when absent.
    // Ids are checked against content when the game starts (Home.Normalize).
    public static partial class SaveSerializer
    {
        static void WriteHome(GameState s, Dictionary<string, object> d)
        {
            WriteDecor(s, d);
            if (s.ShackRepairs > 0) d["shackRepairs"] = (long)s.ShackRepairs;
            if (s.Home.Rooms.Count == 0) return;
            var rooms = new Dictionary<string, object>();
            foreach (var kv in s.Home.Rooms)
            {
                var list = new List<object>();
                foreach (var p in kv.Value)
                {
                    var e = new Dictionary<string, object> { { "id", p.ItemId }, { "col", (long)p.Col }, { "row", (long)p.Row } };
                    if (p.Flip) e["flip"] = true;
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

        // Decor (Decor.cs): { owned: [ids], walls: { room: id }, floors: { room: id } }. Additive. Unknown ids, rooms
        // and decor not owned are dropped on load.
        static void WriteDecor(GameState s, Dictionary<string, object> d)
        {
            var hd = s.HomeDecor;
            if (hd.Owned.Count == 0) return;
            var owned = new List<object>();
            foreach (var id in hd.Owned) owned.Add(id);
            var walls = new Dictionary<string, object>();
            foreach (var kv in hd.Walls) walls[kv.Key] = kv.Value;
            var floors = new Dictionary<string, object>();
            foreach (var kv in hd.Floors) floors[kv.Key] = kv.Value;
            d["homeDecor"] = new Dictionary<string, object> { { "owned", owned }, { "walls", walls }, { "floors", floors } };
        }

        static void ReadDecor(Dictionary<string, object> d, GameState s)
        {
            var e = Json.GetObject(d, "homeDecor");
            if (e == null) return;
            var owned = Json.GetArray(e, "owned");
            if (owned != null)
                foreach (var o in owned)
                {
                    var def = Decor.Get(o as string);
                    if (def != null) s.HomeDecor.Owned.Add(def.Id);
                }
            ReadDecorRooms(Json.GetObject(e, "walls"), s, DecorKind.Wall);
            ReadDecorRooms(Json.GetObject(e, "floors"), s, DecorKind.Floor);
        }

        static void ReadDecorRooms(Dictionary<string, object> rooms, GameState s, DecorKind kind)
        {
            if (rooms == null) return;
            foreach (var kv in rooms)
            {
                var def = Decor.Get(kv.Value as string);
                if (Home.Room(kv.Key) != null && def != null && def.Kind == kind && s.HomeDecor.Owned.Contains(def.Id))
                    s.HomeDecor.Of(kind)[kv.Key] = def.Id;
            }
        }

        static void ReadHome(Dictionary<string, object> d, GameState s)
        {
            ReadDecor(d, s);
            s.ShackRepairs = (int)Math.Max(0, Math.Min(Shack.RepairCount, Json.GetLong(d, "shackRepairs")));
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
                    var p = new PlacedPiece { ItemId = id, Col = (int)Math.Max(-1, Math.Min(Home.Columns, Json.GetLong(e, "col"))),
                        Row = (int)Math.Max(-1, Math.Min(Home.Rows, Json.GetLong(e, "row", -1))), Flip = Json.GetBool(e, "flip") };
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
