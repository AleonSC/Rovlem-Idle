using System;
using System.Collections.Generic;
using Lemrov.Util;

namespace Lemrov.Save
{
    // The Reaper's Hall (ReaperHall.cs): souls, boons held, relics bought. Additive: saves without it load with none.
    public static partial class SaveSerializer
    {
        static void WriteHall(GameState s, Dictionary<string, object> d)
        {
            var h = s.Hall;
            var relics = new List<string>(h.Relics);
            relics.Sort(StringComparer.Ordinal);
            var e = new Dictionary<string, object>
            {
                { "souls", h.Souls }, { "hunger", h.HungerSeconds }, { "borrowed", (long)h.Borrowed }, { "ward", h.Ward },
                { "relics", new List<object>(relics) },
            };
            if (h.MarkKills > 0 && h.MarkMonster != null) { e["mark"] = h.MarkMonster; e["markKills"] = (long)h.MarkKills; }
            d["hall"] = e;
        }

        static void ReadHall(Dictionary<string, object> d, GameState s)
        {
            var e = Json.GetObject(d, "hall");
            if (e == null) return;
            var h = s.Hall;
            h.Souls = Math.Max(0, Json.GetLong(e, "souls"));
            double hunger = Json.GetDouble(e, "hunger");
            h.HungerSeconds = hunger > 0 && !double.IsNaN(hunger) ? hunger : 0;
            h.Borrowed = (int)Math.Max(0, Math.Min(GameRules.HallBorrowedMax, Json.GetLong(e, "borrowed")));
            h.Ward = Json.GetBool(e, "ward");
            var relics = Json.GetArray(e, "relics");
            if (relics != null) foreach (var o in relics) if (o is string && ReaperHall.Offer((string)o) != null) h.Relics.Add((string)o);
            h.MarkMonster = Json.GetString(e, "mark");
            h.MarkKills = h.MarkMonster != null ? (int)Math.Max(0, Math.Min(GameRules.HallMarkKills, Json.GetLong(e, "markKills"))) : 0;
            if (h.MarkKills == 0) h.MarkMonster = null;
        }
    }
}
