using System.Collections.Generic;
using Lemrov.Util;

namespace Lemrov.Save
{
    // Phone notification choices (Notifications.cs). Additive: saves without it haven't been asked yet.
    public static partial class SaveSerializer
    {
        static void WriteNotify(GameState s, Dictionary<string, object> d)
        {
            var n = s.Notify;
            var on = new List<object>();
            foreach (var k in NotifyPrefs.All) if (n.On(k)) on.Add(NotifyPrefs.Id(k));
            d["notify"] = new Dictionary<string, object> { { "asked", n.Asked }, { "on", on }, { "kinds", (long)NotifyPrefs.All.Length } };
        }

        static void ReadNotify(Dictionary<string, object> d, GameState s)
        {
            var e = Json.GetObject(d, "notify");
            if (e == null) return;
            var n = s.Notify;
            n.Asked = Json.GetBool(e, "asked");
            var on = Json.GetArray(e, "on");
            if (on == null) return;
            foreach (var k in NotifyPrefs.All) n.Set(k, on.Contains(NotifyPrefs.Id(k)));
            // Saves from before the animals' notice: whoever wants to hear of ripe crops hears of their animals too.
            if (!e.ContainsKey("kinds")) n.Set(NotifyKind.AnimalsCare, n.On(NotifyKind.CropsRipe));
        }
    }
}
