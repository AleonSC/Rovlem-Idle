using System;
using System.Collections.Generic;
using System.Globalization;
using Rovlem.Util;

namespace Rovlem.Save
{
    /// <summary>
    /// GameState &lt;-&gt; JSON. Every save carries "version"; older saves run through
    /// <see cref="Migrations"/> step by step before being read, so old profiles keep loading.
    /// To change the format: bump <see cref="CurrentVersion"/>, add a migration from the old number.
    /// </summary>
    public static class SaveSerializer
    {
        public const int CurrentVersion = 1;

        /// <summary>Key = version a save is at; the action upgrades it to key + 1 in place.</summary>
        static readonly Dictionary<int, Action<Dictionary<string, object>>> Migrations =
            new Dictionary<int, Action<Dictionary<string, object>>>
            {
                // Example for the first format change:
                // [1] = d => { d["newField"] = 0L; },
            };

        public static string ToJson(GameState s)
        {
            var d = new Dictionary<string, object>();
            d["version"] = (long)CurrentVersion;
            d["profileId"] = s.ProfileId;
            d["profileName"] = s.ProfileName;
            d["createdUtc"] = Time(s.CreatedUtc);
            d["lastSavedUtc"] = Time(s.LastSavedUtc);
            d["playTimeSeconds"] = s.PlayTimeSeconds;

            var bank = new List<object>();
            foreach (var it in s.Bank.Items)
                bank.Add(new Dictionary<string, object> { { "id", it.ItemId }, { "n", it.Count } });
            d["bank"] = bank;

            var skills = new Dictionary<string, object>();
            foreach (var kv in s.Skills)
            {
                var mastery = new Dictionary<string, object>();
                foreach (var m in kv.Value.MasteryXp) mastery[m.Key] = m.Value;
                skills[kv.Key] = new Dictionary<string, object> { { "xp", kv.Value.Xp }, { "mastery", mastery } };
            }
            d["skills"] = skills;

            if (s.CurrentAction != null)
            {
                var a = s.CurrentAction;
                d["action"] = new Dictionary<string, object>
                {
                    { "kind", a.Kind }, { "skill", a.SkillId }, { "node", a.NodeId },
                    { "monster", a.MonsterId }, { "timer", a.Timer }, { "monsterHp", a.MonsterHp },
                };
            }

            d["combat"] = new Dictionary<string, object>
            {
                { "style", s.CombatStyle.ToString() }, { "food", s.FoodItemId }, { "hp", s.PlayerHp },
            };
            return Json.Write(d);
        }

        /// <summary>Throws FormatException on unreadable or newer-than-supported saves.</summary>
        public static GameState FromJson(string json)
        {
            var d = Json.ParseObject(json);
            int version = Json.GetInt(d, "version", 0);
            if (version < 1) throw new FormatException("Save has no version");
            if (version > CurrentVersion) throw new FormatException("Save is from a newer game version (" + version + ")");
            while (version < CurrentVersion)
            {
                Action<Dictionary<string, object>> migrate;
                if (!Migrations.TryGetValue(version, out migrate)) throw new FormatException("No migration from save version " + version);
                migrate(d);
                version++;
            }

            var s = new GameState
            {
                ProfileId = Json.GetString(d, "profileId"),
                ProfileName = Json.GetString(d, "profileName", "Player"),
                CreatedUtc = ParseTime(Json.GetString(d, "createdUtc")),
                LastSavedUtc = ParseTime(Json.GetString(d, "lastSavedUtc")),
                PlayTimeSeconds = Json.GetDouble(d, "playTimeSeconds"),
            };
            if (string.IsNullOrEmpty(s.ProfileId)) throw new FormatException("Save has no profileId");

            var bank = Json.GetArray(d, "bank");
            if (bank != null)
                foreach (var o in bank)
                {
                    var e = o as Dictionary<string, object>;
                    s.Bank.Add(Json.GetString(e, "id"), Json.GetLong(e, "n"));
                }

            var skills = Json.GetObject(d, "skills");
            if (skills != null)
                foreach (var kv in skills)
                {
                    var e = kv.Value as Dictionary<string, object>;
                    var st = s.Skill(kv.Key);
                    st.Xp = Json.GetDouble(e, "xp");
                    var mastery = Json.GetObject(e, "mastery");
                    if (mastery != null)
                        foreach (var m in mastery)
                            st.MasteryXp[m.Key] = m.Value is long ? (long)m.Value : m.Value is double ? (double)m.Value : 0;
                }

            var a = Json.GetObject(d, "action");
            if (a != null)
                s.CurrentAction = new ActionSave
                {
                    Kind = Json.GetString(a, "kind"),
                    SkillId = Json.GetString(a, "skill"),
                    NodeId = Json.GetString(a, "node"),
                    MonsterId = Json.GetString(a, "monster"),
                    Timer = Json.GetDouble(a, "timer"),
                    MonsterHp = Json.GetDouble(a, "monsterHp", -1),
                };

            var c = Json.GetObject(d, "combat");
            if (c != null)
            {
                CombatStyle style;
                if (Enum.TryParse(Json.GetString(c, "style", "Attack"), out style)) s.CombatStyle = style;
                s.FoodItemId = Json.GetString(c, "food");
                s.PlayerHp = Json.GetDouble(c, "hp", -1);
            }
            return s;
        }

        static string Time(DateTime t) { return t.ToUniversalTime().ToString("o", CultureInfo.InvariantCulture); }

        static DateTime ParseTime(string s)
        {
            DateTime t;
            if (s != null && DateTime.TryParse(s, CultureInfo.InvariantCulture, DateTimeStyles.AdjustToUniversal | DateTimeStyles.AssumeUniversal, out t))
                return DateTime.SpecifyKind(t, DateTimeKind.Utc);
            return DateTime.UtcNow;
        }
    }
}
