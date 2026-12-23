using System;
using System.Collections.Generic;
using Lemrov.Util;

namespace Lemrov.Save
{
    // Slayer's board (Slayer.cs): the task, the posters, points, what was torn down. Additive: saves without it start with a
    // fresh board. The game drops targets it doesn't know (Slayer.Normalize).
    public static partial class SaveSerializer
    {
        static void WriteSlayer(GameState s, Dictionary<string, object> d)
        {
            var st = s.Slayer;
            var e = new Dictionary<string, object> { { "points", st.Points } };
            if (st.Current != null) e["task"] = TaskToJson(st.Current);
            var board = new List<object>();
            foreach (var t in st.Board) board.Add(TaskToJson(t));
            e["board"] = board;
            if (st.Picked != null) e["picked"] = st.Picked;
            if (st.Torn.Count > 0) { var torn = new List<object>(); foreach (var id in st.Torn) torn.Add(id); e["torn"] = torn; }
            d["slayer"] = e;
        }

        static Dictionary<string, object> TaskToJson(SlayerTask t)
        {
            var o = new Dictionary<string, object> { { t.IsDungeon ? "dungeon" : "monster", t.TargetId }, { "amount", (long)t.Amount }, { "done", (long)t.Done } };
            if (t.Why != null) o["why"] = t.Why;
            return o;
        }

        static SlayerTask TaskFromJson(Dictionary<string, object> o)
        {
            if (o == null) return null;
            return new SlayerTask { MonsterId = Json.GetString(o, "monster"), DungeonId = Json.GetString(o, "dungeon"), Amount = Json.GetInt(o, "amount"), Done = Json.GetInt(o, "done"), Why = Json.GetString(o, "why") };
        }

        static void ReadSlayer(Dictionary<string, object> d, GameState s)
        {
            var e = Json.GetObject(d, "slayer");
            if (e == null) return;
            var st = s.Slayer;
            st.Points = Math.Max(0, Json.GetLong(e, "points"));
            st.Current = TaskFromJson(Json.GetObject(e, "task"));
            var board = Json.GetArray(e, "board");
            if (board != null)
                foreach (var o in board)
                {
                    var t = TaskFromJson(o as Dictionary<string, object>);
                    if (t != null) st.Board.Add(t);
                }
            st.Picked = Json.GetString(e, "picked");
            var torn = Json.GetArray(e, "torn");
            if (torn != null) foreach (var o in torn) if (o is string && !st.Torn.Contains((string)o)) st.Torn.Add((string)o);
        }
    }
}
