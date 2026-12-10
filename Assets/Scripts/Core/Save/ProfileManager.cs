using System;
using System.Collections.Generic;
using Rovlem.Util;

namespace Rovlem.Save
{
    /// <summary>What the profile picker shows without loading the whole save.</summary>
    public sealed class ProfileSummary
    {
        public string Id;
        public string Name;
        public DateTime CreatedUtc;
        public DateTime LastSavedUtc;
        public double PlayTimeSeconds;
        public int TotalLevel;
        /// <summary>"Woodcutting: Oak Tree", or null when idle.</summary>
        public string Activity;
        /// <summary>The current skilling action's skill and node ids (for the title screen's scene), else null.</summary>
        public string ActivitySkillId, ActivityNodeId;
        /// <summary>Highest-levelled skills above their starting level, best first (at most <see cref="ProfileManager.TopSkillCount"/>).</summary>
        public List<SkillLevel> TopSkills = new List<SkillLevel>();
    }

    public struct SkillLevel
    {
        public string SkillId;
        public int Level;
        public SkillLevel(string skillId, int level) { SkillId = skillId; Level = level; }
    }

    /// <summary>
    /// Multi-profile saves: create, list, load, save, rename and delete profiles.
    /// Each profile is its own file ("profile_&lt;id&gt;"); an index file holds the summaries and the
    /// last-played id. The index is a cache: if it's missing or broken it's rebuilt from the profiles.
    /// </summary>
    public sealed class ProfileManager
    {
        const string IndexKey = "profiles";
        const string ProfilePrefix = "profile_";
        public const int TopSkillCount = 4;

        readonly ISaveStorage storage;
        readonly GameContent content;
        readonly IClock clock;
        readonly List<ProfileSummary> summaries = new List<ProfileSummary>();

        public readonly int MaxProfiles;
        public string LastProfileId { get; private set; }

        public ProfileManager(ISaveStorage storage, GameContent content, IClock clock, int maxProfiles = GameRules.MaxProfiles)
        {
            this.storage = storage;
            this.content = content;
            this.clock = clock;
            MaxProfiles = maxProfiles;
            LoadIndex();
        }

        /// <summary>Profiles, most recently played first.</summary>
        public List<ProfileSummary> List()
        {
            var list = new List<ProfileSummary>(summaries);
            list.Sort((a, b) => b.LastSavedUtc.CompareTo(a.LastSavedUtc));
            return list;
        }

        public bool CanCreate { get { return summaries.Count < MaxProfiles; } }

        public GameState Create(string name)
        {
            if (!CanCreate) throw new InvalidOperationException("All " + MaxProfiles + " profile slots are in use");
            name = CleanName(name);
            var state = GameState.CreateNew(Guid.NewGuid().ToString("N"), name, clock.UtcNow);
            Save(state);
            return state;
        }

        /// <summary>Set by <see cref="Load"/> when the main save was unreadable and the backup was used. UI shows it, then clears it.</summary>
        public string LoadWarning { get; set; }

        public const string TooNewMessage = "This save was made by a newer version of Lemrov. Update the game to load it.";

        /// <summary>
        /// Loads a profile, falling back to its backup if the main file is unreadable. The unreadable
        /// file is moved aside (not rotated away by later saves) and <see cref="LoadWarning"/> is set.
        /// A save from a newer game version is never replaced by its older backup: that throws instead.
        /// </summary>
        public GameState Load(string id)
        {
            var state = Read(id);
            LastProfileId = id;
            // Only remembers the last played profile: a failed write (disk full) mustn't stop a readable profile opening.
            try { WriteIndex(); } catch (Exception) { }
            return state;
        }

        /// <summary>Reads a profile (backup fallback and quarantine included) without marking it as last played.</summary>
        GameState Read(string id)
        {
            string key = ProfilePrefix + id;
            string mainText = null;
            bool mainFailed = false;
            try { mainText = storage.Read(key); }
            catch (Exception) { mainFailed = true; } // unreadable file (permissions, bad sector): try the backup
            GameState state = null;
            try { if (mainText != null) state = SaveSerializer.FromJson(mainText); }
            catch (SaveTooNewException) { throw new InvalidOperationException(TooNewMessage); }
            catch (Exception) { state = null; }
            if (state == null)
            {
                try { state = TryParse(storage.ReadBackup(key)); }
                catch (SaveTooNewException) { throw new InvalidOperationException(TooNewMessage); }
                if (state == null) throw new InvalidOperationException("Profile " + id + " could not be read");
                if (mainText != null || mainFailed)
                {
                    if (mainText != null) storage.Quarantine(key);
                    LoadWarning = "Your latest save was damaged, so the previous save was loaded. A little progress may be lost.";
                }
            }
            // The file name is the profile's id: a copy of another profile's file (a backup, a cloud-sync duplicate)
            // becomes a profile of its own instead of shadowing the original.
            state.ProfileId = id;
            return state;
        }

        /// <summary>
        /// Stamps LastSavedUtc (the offline-progress anchor) and writes the profile + index. simulatedTo is how far
        /// the game has actually ticked (default now): time after it, such as a minimised window that stopped
        /// updating, is still owed as offline time at the next load.
        /// </summary>
        public void Save(GameState state, DateTime? simulatedTo = null)
        {
            var now = clock.UtcNow;
            state.LastSavedUtc = simulatedTo.HasValue && simulatedTo.Value < now ? simulatedTo.Value : now;
            LastSaveNonFinite.Clear();
            if (state.LastSavedUtc > state.ClockHighUtc) state.ClockHighUtc = state.LastSavedUtc;
            storage.Write(ProfilePrefix + state.ProfileId, SaveSerializer.ToJson(state, LastSaveNonFinite));
            Upsert(Summarize(state));
            LastProfileId = state.ProfileId;
            WriteIndex();
        }

        /// <summary>Fields the last <see cref="Save"/> found NaN or infinite (a rules bug) and wrote as 0. Empty when fine.</summary>
        public readonly List<string> LastSaveNonFinite = new List<string>();

        public void Rename(string id, string newName)
        {
            var state = Read(id); // not Load: renaming a profile doesn't make it the last played one
            state.ProfileName = CleanName(newName);
            // Keep LastSavedUtc so renaming doesn't eat offline time.
            var lastSaved = state.LastSavedUtc;
            storage.Write(ProfilePrefix + id, SaveSerializer.ToJson(state));
            var sum = Summarize(state);
            sum.LastSavedUtc = lastSaved;
            Upsert(sum);
            WriteIndex();
        }

        public void Delete(string id)
        {
            storage.Delete(ProfilePrefix + id);
            summaries.RemoveAll(s => s.Id == id);
            if (LastProfileId == id) LastProfileId = null;
            WriteIndex();
        }

        // ---------------- Export / import ----------------

        /// <summary>Prefix of an export code, so pasting anything else fails with a clear message.</summary>
        public const string ExportPrefix = "ROVLEM2:";
        /// <summary>Older codes: base64 JSON without compression. Still imported.</summary>
        public const string LegacyPrefix = "ROVLEM1:";

        /// <summary>The whole save as one line of text (prefix + base64 gzipped JSON) to copy somewhere safe.</summary>
        public static string Export(GameState state)
        {
            var bytes = System.Text.Encoding.UTF8.GetBytes(SaveSerializer.ToJson(state, null, false)); // unindented: ~10% shorter code
            using (var mem = new System.IO.MemoryStream())
            {
                using (var gz = new System.IO.Compression.GZipStream(mem, System.IO.Compression.CompressionMode.Compress))
                    gz.Write(bytes, 0, bytes.Length);
                return ExportPrefix + Convert.ToBase64String(mem.ToArray());
            }
        }

        static string DecodeExport(string code)
        {
            // Pasting can add line breaks or spaces inside the code; base64 never has them.
            var sb = new System.Text.StringBuilder(code.Length);
            foreach (char ch in code) if (!char.IsWhiteSpace(ch)) sb.Append(ch);
            code = sb.ToString();
            if (code.StartsWith(LegacyPrefix, StringComparison.Ordinal))
                return System.Text.Encoding.UTF8.GetString(Convert.FromBase64String(code.Substring(LegacyPrefix.Length)));
            var data = Convert.FromBase64String(code.Substring(ExportPrefix.Length));
            using (var gz = new System.IO.Compression.GZipStream(new System.IO.MemoryStream(data), System.IO.Compression.CompressionMode.Decompress))
            using (var reader = new System.IO.StreamReader(gz, System.Text.Encoding.UTF8))
                return reader.ReadToEnd();
        }

        /// <summary>
        /// Adds an exported save as a new profile (new id, so it never overwrites one) and returns it.
        /// Throws with a player-facing message if the code is unreadable or every slot is taken.
        /// LastSavedUtc is kept, so the import earns offline time from when it was exported.
        /// </summary>
        public GameState Import(string code)
        {
            if (!CanCreate) throw new InvalidOperationException("All " + MaxProfiles + " profile slots are in use. Delete one first.");
            code = (code ?? "").Trim();
            if (!code.StartsWith(ExportPrefix, StringComparison.Ordinal) && !code.StartsWith(LegacyPrefix, StringComparison.Ordinal)) throw new InvalidOperationException("That isn't a Lemrov save code.");
            GameState state;
            try
            {
                state = SaveSerializer.FromJson(DecodeExport(code));
            }
            catch (SaveTooNewException) { throw new InvalidOperationException("This save code is from a newer version of Lemrov. Update the game to import it."); }
            catch (Exception) { state = null; }
            if (state == null) throw new InvalidOperationException("The save code is damaged or incomplete.");
            var lastSaved = state.LastSavedUtc;
            state.ProfileId = Guid.NewGuid().ToString("N");
            var baseName = CleanName(state.ProfileName);
            if (baseName.Length > 13) baseName = Cut(baseName, 13).Trim();
            state.ProfileName = baseName + " (imported)";
            storage.Write(ProfilePrefix + state.ProfileId, SaveSerializer.ToJson(state));
            var sum = Summarize(state);
            sum.LastSavedUtc = lastSaved;
            Upsert(sum);
            WriteIndex();
            return state;
        }

        // ---------------- Internals ----------------

        static string CleanName(string name)
        {
            name = (name ?? "").Trim();
            if (name.Length == 0) name = "Player";
            return name.Length > 24 ? Cut(name, 24) : name;
        }

        /// <summary>The first n chars, without splitting an emoji (a surrogate pair) in two.</summary>
        static string Cut(string s, int n)
        {
            if (s.Length <= n) return s;
            if (n > 0 && char.IsHighSurrogate(s[n - 1])) n--;
            return s.Substring(0, n);
        }

        static GameState TryParse(string json)
        {
            if (json == null) return null;
            // Any failure except "newer version" means "unreadable", so the caller can fall back to the backup.
            try { return SaveSerializer.FromJson(json); }
            catch (SaveTooNewException) { throw; }
            catch (Exception) { return null; }
        }

        ProfileSummary Summarize(GameState s)
        {
            string activity = null, skillId = null, nodeId = null;
            var a = s.CurrentAction;
            if (a != null && a.Kind == ActionSave.KindSkill)
            {
                var node = content.Node(a.SkillId, a.NodeId);
                var skill = content.Skill(a.SkillId);
                if (node != null) { activity = skill.Name + ": " + node.Name; skillId = a.SkillId; nodeId = a.NodeId; }
            }
            else if (a != null && a.Kind == ActionSave.KindCombat)
            {
                var m = content.Monster(a.MonsterId);
                if (m != null) activity = "Combat: " + m.Name;
            }
            return new ProfileSummary
            {
                Id = s.ProfileId,
                Name = s.ProfileName,
                CreatedUtc = s.CreatedUtc,
                LastSavedUtc = s.LastSavedUtc,
                PlayTimeSeconds = s.PlayTimeSeconds,
                TotalLevel = s.TotalLevel(content),
                Activity = activity,
                ActivitySkillId = skillId,
                ActivityNodeId = nodeId,
                TopSkills = TopSkills(s, content),
            };
        }

        /// <summary>The profile's best skills: levelled past 1, highest first, ties in content order.</summary>
        public static List<SkillLevel> TopSkills(GameState s, GameContent content)
        {
            var list = new List<SkillLevel>();
            foreach (var sk in content.SkillList)
            {
                int lvl = s.Level(sk.Id);
                if (lvl > 1) list.Add(new SkillLevel(sk.Id, lvl));
            }
            // Stable: List.Sort isn't, so sort on (level, content order).
            var order = new Dictionary<string, int>();
            for (int i = 0; i < content.SkillList.Count; i++) order[content.SkillList[i].Id] = i;
            list.Sort((a, b) => a.Level != b.Level ? b.Level.CompareTo(a.Level) : order[a.SkillId].CompareTo(order[b.SkillId]));
            if (list.Count > TopSkillCount) list.RemoveRange(TopSkillCount, list.Count - TopSkillCount);
            return list;
        }

        void Upsert(ProfileSummary sum)
        {
            summaries.RemoveAll(s => s.Id == sum.Id);
            summaries.Add(sum);
        }

        void LoadIndex()
        {
            summaries.Clear();
            try
            {
                var text = storage.Read(IndexKey);
                if (text == null) { RebuildIndex(); return; }
                var d = Json.ParseObject(text);
                LastProfileId = Json.GetString(d, "last");
                var arr = Json.GetArray(d, "profiles");
                if (arr == null) { RebuildIndex(); return; }
                foreach (var o in arr)
                {
                    var e = o as Dictionary<string, object>;
                    var id = Json.GetString(e, "id");
                    if (id == null || !storage.Exists(ProfilePrefix + id)) continue;
                    var skills = Json.GetArray(e, "skills");
                    // Indexes from before top skills were stored: read them from the profile once.
                    // Indexes from before activity ids were stored: same, when there is an activity to place.
                    if (skills == null || (Json.GetString(e, "activity") != null && !e.ContainsKey("askill"))) { AddFromFile(ProfilePrefix + id); continue; }
                    var sum = new ProfileSummary
                    {
                        Id = id,
                        Name = Json.GetString(e, "name", "Player"),
                        CreatedUtc = new DateTime(Json.GetLong(e, "created"), DateTimeKind.Utc),
                        LastSavedUtc = new DateTime(Json.GetLong(e, "saved"), DateTimeKind.Utc),
                        PlayTimeSeconds = Json.GetDouble(e, "play"),
                        TotalLevel = Json.GetInt(e, "total"),
                        Activity = Json.GetString(e, "activity"),
                        ActivitySkillId = Json.GetString(e, "askill"),
                        ActivityNodeId = Json.GetString(e, "anode"),
                    };
                    foreach (var so in skills)
                    {
                        var pair = so as List<object>;
                        if (pair == null || pair.Count < 2 || !(pair[0] is string)) continue;
                        sum.TopSkills.Add(new SkillLevel((string)pair[0], (int)Convert.ToInt64(pair[1])));
                    }
                    summaries.Add(sum);
                }
                // Pick up profile files the index doesn't know about (e.g. copied in by hand).
                foreach (var key in storage.Keys())
                    if (key.StartsWith(ProfilePrefix, StringComparison.Ordinal) && !summaries.Exists(s => ProfilePrefix + s.Id == key))
                        AddFromFile(key);
            }
            catch (Exception) { RebuildIndex(); }
        }

        void RebuildIndex()
        {
            summaries.Clear();
            foreach (var key in storage.Keys())
                if (key.StartsWith(ProfilePrefix, StringComparison.Ordinal)) AddFromFile(key);
            if (LastProfileId != null && !summaries.Exists(s => s.Id == LastProfileId)) LastProfileId = null;
            WriteIndex();
        }

        void AddFromFile(string key)
        {
            GameState state;
            try { state = TryParse(storage.Read(key)) ?? TryParse(storage.ReadBackup(key)); }
            catch (SaveTooNewException) { state = null; } // listed again once the index or game is updated
            catch (Exception) { state = null; } // unreadable file: skip it rather than fail the whole list
            if (state == null) return;
            state.ProfileId = key.Substring(ProfilePrefix.Length); // the file decides the id (see Read)
            Upsert(Summarize(state));
        }

        void WriteIndex()
        {
            var arr = new List<object>();
            foreach (var s in summaries)
            {
                var skills = new List<object>();
                foreach (var k in s.TopSkills) skills.Add(new List<object> { k.SkillId, (long)k.Level });
                arr.Add(new Dictionary<string, object>
                {
                    { "id", s.Id }, { "name", s.Name }, { "created", s.CreatedUtc.Ticks }, { "saved", s.LastSavedUtc.Ticks },
                    { "play", s.PlayTimeSeconds }, { "total", (long)s.TotalLevel }, { "activity", s.Activity },
                    { "askill", s.ActivitySkillId }, { "anode", s.ActivityNodeId }, { "skills", skills },
                });
            }
            storage.Write(IndexKey, Json.Write(new Dictionary<string, object> { { "last", LastProfileId }, { "profiles", arr } }));
        }
    }
}
