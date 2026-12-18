using System;
using System.Collections.Generic;
using Lemrov.Util;

namespace Lemrov.Save
{
    // The tutorial's progress and the tips seen (Tutorial.cs).
    public static partial class SaveSerializer
    {
        /// <summary>The tutorial's step order: bump it when a step goes in before shipped ones, and remap older saves'
        /// step indices in <see cref="ReadTutorial"/>. 2: the "pen" step went in at index 6, before the farewell. 3: the
        /// "sword" step went in at index 4, before the fight.</summary>
        const int TutorialOrder = 3;

        static void WriteTutorial(GameState s, Dictionary<string, object> d)
        {
            var t = s.Tutorial;
            var e = new Dictionary<string, object>
            {
                { "step", (long)t.Step }, { "done", t.Done }, { "skipped", t.Skipped }, { "accepted", t.Accepted },
                { "seen", (long)Math.Min(t.Seen, int.MaxValue) }, { "order", (long)TutorialOrder },
            };
            var baselines = new List<object>();
            foreach (var b in t.Baselines) baselines.Add(b);
            e["baselines"] = baselines;
            var revealed = new List<object>(t.Revealed);
            revealed.Sort((a, b) => string.CompareOrdinal((string)a, (string)b));
            e["revealed"] = revealed;
            var tips = new List<object>(t.TipsSeen);
            tips.Sort((a, b) => string.CompareOrdinal((string)a, (string)b));
            e["tips"] = tips;
            d["tutorial"] = e;
        }

        /// <summary>Additive: a save without it is a profile from before the tutorial, so it loads finished, with every
        /// tip already seen (an old hand needs no tips about pets they found long ago).</summary>
        static void ReadTutorial(Dictionary<string, object> d, GameState s)
        {
            var t = s.Tutorial;
            var e = Json.GetObject(d, "tutorial");
            if (e == null)
            {
                t.Done = true;
                t.Seen = int.MaxValue;
                foreach (var tip in Tips.All) t.TipsSeen.Add(tip.Id);
                return;
            }
            t.Step = Math.Max(0, Json.GetInt(e, "step"));
            t.Done = Json.GetBool(e, "done", true);
            t.Skipped = Json.GetBool(e, "skipped");
            t.Accepted = Json.GetBool(e, "accepted", true); // saves from before the offer were already under way
            t.Seen = (int)Math.Max(-1, Math.Min(int.MaxValue, Json.GetLong(e, "seen", int.MaxValue)));
            if (Json.GetInt(e, "order", 1) < 2)
            {
                // Order 1 had no "pen" step: its farewell (index 6) is now index 7.
                if (t.Step >= 6) t.Step++;
                if (t.Seen >= 6 && t.Seen < int.MaxValue) t.Seen++;
            }
            if (Json.GetInt(e, "order", 1) < 3)
            {
                // Order 2 had no "sword" step: the fight (index 4) and everything after it moved up one.
                if (t.Step >= 4) t.Step++;
                if (t.Seen >= 4 && t.Seen < int.MaxValue) t.Seen++;
            }
            var baselines = Json.GetArray(e, "baselines");
            if (baselines != null) foreach (var b in baselines) t.Baselines.Add(Num(b));
            var revealed = Json.GetArray(e, "revealed");
            if (revealed != null) foreach (var k in revealed) if (k is string) t.Revealed.Add((string)k);
            var tips = Json.GetArray(e, "tips");
            if (tips != null) foreach (var k in tips) if (k is string) t.TipsSeen.Add((string)k);
        }
    }
}
