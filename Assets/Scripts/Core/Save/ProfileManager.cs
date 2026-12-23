using System;
using System.Collections.Generic;
using Lemrov.Util;

namespace Lemrov.Save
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
        /// <summary>What the title screen's scene needs to match the skill panel's: the pen animal's care kind
        /// (<see cref="CareKind"/>) while tending one, else -1; the best tool's metal (null without one); everyone at work
        /// (you, hired and temp workers: a Captain voyage's ship shows that crew).</summary>
        public int ActivityCare = -1;
        public string ActivityTool;
        public int ActivityCrew = 1;
        /// <summary>Devotion: the patron (null: none), whose shrine the title screen shows, and what their pyre burns.</summary>
        public string ActivityGod, ActivityOffering;
        /// <summary>The activity skill's level: Construction's scene shows the house as far as it has got (<see cref="Home.BuildStage"/>).</summary>
        public int ActivityLevel = 1;
        /// <summary>Highest-levelled skills above their starting level, best first (at most <see cref="ProfileManager.TopSkillCount"/>).</summary>
        public List<SkillLevel> TopSkills = new List<SkillLevel>();
        /// <summary>The character's outfit, weapon and colours (the title screen draws each adventurer in them).</summary>
        public CharacterLook Look = new CharacterLook();
    }

    /// <summary>One automatic backup of a profile (see <see cref="ProfileManager.Snapshots"/>).</summary>
    public sealed class SnapshotInfo
    {
        public string Key;
        public string ProfileId;
        public DateTime TimeUtc;
        /// <summary><see cref="ProfileManager.SnapAuto"/>, <see cref="ProfileManager.SnapUpdate"/> or <see cref="ProfileManager.SnapRestore"/>.</summary>
        public string Tag;
    }

    /// <summary>The profile on disk was saved by another copy of the game after this one loaded it.</summary>
    public sealed class SaveConflictException : InvalidOperationException
    {
        public SaveConflictException() : base("this profile is open in another window or tab, which saved newer progress. Close this one") { }
    }

    /// <summary>When to nudge the player to keep a copy of their save off the device.</summary>
    public static class Backups
    {
        /// <summary>Play time before the first reminder: nothing worth backing up before that.</summary>
        public const double RemindAfterPlaySeconds = 2 * 3600;
        public static readonly TimeSpan RemindEvery = TimeSpan.FromDays(3);

        public static bool ShouldRemind(GameState s, DateTime nowUtc)
        {
            if (s.PlayTimeSeconds < RemindAfterPlaySeconds) return false;
            return s.LastExportUtc == DateTime.MinValue || nowUtc - s.LastExportUtc >= RemindEvery;
        }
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
            if (content != null) Lemrov.Tutorial.Begin(content, state); // a new profile starts with Foreman Hale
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
            // A save from an older version is about to be migrated and rewritten: keep it as it was, so a bad
            // migration can always be undone by restoring the copy (or by an older build reading it).
            if (state != null && SaveSerializer.PeekVersion(mainText) < SaveSerializer.CurrentVersion)
                TrySnapshot(id, mainText, SnapUpdate);
            if (state == null)
            {
                string backupText = null;
                try { backupText = storage.ReadBackup(key); } catch (Exception) { }
                try { state = TryParse(backupText); }
                catch (SaveTooNewException) { throw new InvalidOperationException(TooNewMessage); }
                if (state != null && (mainText != null || mainFailed))
                    LoadWarning = "Your latest save was damaged, so the previous save was loaded. A little progress may be lost.";
                if (state == null)
                {
                    // Main and backup both gone or damaged: the newest automatic backup that still reads.
                    var snap = NewestReadableSnapshot(id);
                    if (snap == null) throw new InvalidOperationException("Profile " + id + " could not be read");
                    state = snap.Value.Value;
                    LoadWarning = "Your save was damaged, so the automatic backup from " + Format.Ago(snap.Value.Key.TimeUtc, clock.UtcNow) + " was loaded.";
                }
                if (mainText != null) storage.Quarantine(key);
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
            string key = ProfilePrefix + state.ProfileId;
            // Another copy of the game (a second window) saved this profile after we loaded it: writing now would
            // throw its progress away. Refuse; the player closes one copy.
            long onDisk = 0;
            try { onDisk = SaveSerializer.PeekSerial(storage.Read(key)); } catch (Exception) { }
            if (onDisk > state.SaveSerial) throw new SaveConflictException();
            state.SaveSerial = onDisk + 1;
            var json = SaveSerializer.ToJson(state, LastSaveNonFinite);
            storage.Write(key, json);
            MaybeAutoSnapshot(state.ProfileId, json, now);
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
            state.SaveSerial++;
            storage.Write(ProfilePrefix + id, SaveSerializer.ToJson(state));
            var sum = Summarize(state);
            sum.LastSavedUtc = lastSaved;
            Upsert(sum);
            WriteIndex();
        }

        public void Delete(string id)
        {
            storage.Delete(ProfilePrefix + id);
            foreach (var snap in Snapshots(id)) storage.Delete(snap.Key);
            summaries.RemoveAll(s => s.Id == id);
            if (LastProfileId == id) LastProfileId = null;
            WriteIndex();
        }

        // ---------------- Export / import ----------------

        /// <summary>Prefix of an export code, so pasting anything else fails with a clear message.</summary>
        public const string ExportPrefix = "LEMROV2:";
        /// <summary>Same format as ExportPrefix, from before the game was renamed from Rovlem. Still imported.</summary>
        public const string OldNamePrefix = "ROVLEM2:";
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
            int prefix = code.StartsWith(OldNamePrefix, StringComparison.Ordinal) ? OldNamePrefix.Length : ExportPrefix.Length;
            var data = Convert.FromBase64String(code.Substring(prefix));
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
            // A raw save file (profile_*.json or an automatic backup copied off a computer) imports as well.
            bool rawJson = code.StartsWith("{", StringComparison.Ordinal);
            if (!rawJson && !code.StartsWith(ExportPrefix, StringComparison.Ordinal) && !code.StartsWith(OldNamePrefix, StringComparison.Ordinal) && !code.StartsWith(LegacyPrefix, StringComparison.Ordinal)) throw new InvalidOperationException("That isn't a Lemrov save code.");
            GameState state;
            try
            {
                state = SaveSerializer.FromJson(rawJson ? code : DecodeExport(code));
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

        // ---------------- Automatic backups (snapshots) ----------------

        // The single .bak is rewritten every autosave, so a rules bug or bad migration reaches it within a minute.
        // Snapshots are older copies kept on purpose: the newest few (at most one an hour), one per day for a week,
        // and the save as it was before each game update and each restore. Keys: snap_<profile id>_<ticks>_<tag>.
        const string SnapPrefix = "snap_";
        public const string SnapAuto = "auto", SnapUpdate = "update", SnapRestore = "restore";
        public const int RecentSnapshots = 5, DailySnapshots = 7, TaggedSnapshots = 3;
        public static readonly TimeSpan SnapshotEvery = TimeSpan.FromHours(1);

        /// <summary>A profile's automatic backups, newest first.</summary>
        public List<SnapshotInfo> Snapshots(string id)
        {
            var list = new List<SnapshotInfo>();
            string prefix = SnapPrefix + id + "_";
            List<string> keys;
            try { keys = new List<string>(storage.Keys()); } catch (Exception) { return list; }
            foreach (var key in keys)
            {
                if (!key.StartsWith(prefix, StringComparison.Ordinal)) continue;
                var parts = key.Substring(prefix.Length).Split('_');
                long ticks;
                // Exactly <ticks>_<tag>: "snap_a_1_..." belongs to profile "a_1", not "a".
                if (parts.Length != 2 || !long.TryParse(parts[0], out ticks) || ticks < DateTime.MinValue.Ticks || ticks > DateTime.MaxValue.Ticks) continue;
                list.Add(new SnapshotInfo { Key = key, ProfileId = id, TimeUtc = new DateTime(ticks, DateTimeKind.Utc), Tag = parts[1] });
            }
            list.Sort((a, b) => b.TimeUtc.CompareTo(a.TimeUtc));
            return list;
        }

        /// <summary>Reads a snapshot for showing it (level, play time). Null when it can't be read.</summary>
        public GameState PeekSnapshot(SnapshotInfo snap)
        {
            try { return TryParse(storage.Read(snap.Key)); } catch (Exception) { return null; }
        }

        /// <summary>
        /// Puts a snapshot back as the profile's save. What was there is kept first as a "restore" snapshot, so a
        /// restore can be undone. The restored save earns no offline time for the gap (its time starts now).
        /// The profile must not be open (the caller closes it without saving).
        /// </summary>
        public GameState Restore(string id, string snapKey)
        {
            GameState state;
            try { state = TryParse(storage.Read(snapKey)); }
            catch (SaveTooNewException) { throw new InvalidOperationException(TooNewMessage); }
            if (state == null) throw new InvalidOperationException("That backup can't be read.");
            string key = ProfilePrefix + id, current = null;
            try { current = storage.Read(key) ?? storage.ReadBackup(key); } catch (Exception) { }
            var now = clock.UtcNow;
            if (current != null) WriteSnapshot(id, current, SnapRestore, now);
            state.ProfileId = id;
            state.LastSavedUtc = now;
            if (now > state.ClockHighUtc) state.ClockHighUtc = now;
            state.SaveSerial = Math.Max(state.SaveSerial, SaveSerializer.PeekSerial(current)) + 1;
            storage.Write(key, SaveSerializer.ToJson(state));
            Upsert(Summarize(state));
            WriteIndex();
            return state;
        }

        void MaybeAutoSnapshot(string id, string json, DateTime now)
        {
            try
            {
                foreach (var s in Snapshots(id))
                {
                    if (s.Tag != SnapAuto) continue;
                    var age = now - s.TimeUtc;
                    // A snapshot "from the future" (the clock went back) doesn't block new ones.
                    if (age >= TimeSpan.Zero && age < SnapshotEvery) return;
                    break;
                }
                WriteSnapshot(id, json, SnapAuto, now);
            }
            catch (Exception) { } // a backup that can't be written never fails the save itself
        }

        void TrySnapshot(string id, string json, string tag)
        {
            try { WriteSnapshot(id, json, tag, clock.UtcNow); } catch (Exception) { }
        }

        void WriteSnapshot(string id, string json, string tag, DateTime now)
        {
            long ticks = now.Ticks;
            var existing = Snapshots(id);
            // Keys must be unique: two in the same tick (tests, a fast clock) move along by one.
            while (existing.Exists(x => x.TimeUtc.Ticks == ticks)) ticks++;
            storage.Write(SnapPrefix + id + "_" + ticks + "_" + tag, json);
            Prune(id);
        }

        /// <summary>Keeps the newest <see cref="RecentSnapshots"/> automatic ones, then the newest of each day for
        /// <see cref="DailySnapshots"/> more days, and the newest <see cref="TaggedSnapshots"/> of each other tag.</summary>
        void Prune(string id)
        {
            int recent = 0, daily = 0;
            var days = new HashSet<DateTime>();
            var tagged = new Dictionary<string, int>();
            foreach (var s in Snapshots(id))
            {
                bool keep;
                if (s.Tag == SnapAuto)
                {
                    if (recent < RecentSnapshots) { recent++; days.Add(s.TimeUtc.Date); keep = true; }
                    else if (daily < DailySnapshots && days.Add(s.TimeUtc.Date)) { daily++; keep = true; }
                    else keep = false;
                }
                else
                {
                    int n;
                    tagged.TryGetValue(s.Tag, out n);
                    tagged[s.Tag] = n + 1;
                    keep = n < TaggedSnapshots;
                }
                if (!keep) storage.Delete(s.Key);
            }
        }

        KeyValuePair<SnapshotInfo, GameState>? NewestReadableSnapshot(string id)
        {
            foreach (var s in Snapshots(id))
            {
                GameState st = null;
                try { st = TryParse(storage.Read(s.Key)); } catch (Exception) { }
                if (st != null) return new KeyValuePair<SnapshotInfo, GameState>(s, st);
            }
            return null;
        }

        // ---------------- Internals ----------------

        static string CleanName(string name)
        {
            name = (Format.PlayerText(name) ?? "").Trim();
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
            string activity = null, skillId = null, nodeId = null, tool = null, god = null, offering = null;
            int care = -1, crew = 1, level = 1;
            var a = s.CurrentAction;
            if (a != null && a.Kind == ActionSave.KindSkill)
            {
                var node = content.Node(a.SkillId, a.NodeId);
                var skill = content.Skill(a.SkillId);
                if (node != null)
                {
                    activity = skill.Name + ": " + node.Name; skillId = a.SkillId; nodeId = a.NodeId;
                    level = s.Level(a.SkillId);
                    if (a.PenSlot >= 0) care = a.Care;
                    var b = SkillBoosts.Of(content, s, a.SkillId);
                    tool = b.ToolMaterial;
                    crew = b.Crew;
                    var patron = a.SkillId == Devotion.SkillId ? Devotion.Patron(content, s) : null;
                    if (patron != null) { god = patron.Id; var o = Devotion.Offering(s, patron); offering = o != null ? o.ItemId : null; }
                }
            }
            else if (a != null && a.Kind == ActionSave.KindCombat)
            {
                var m = content.Monster(a.MonsterId);
                var dungeon = content.Dungeon(a.DungeonId);
                if (m != null) activity = "Combat: " + (dungeon != null ? dungeon.Name : m.Name);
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
                ActivityCare = care,
                ActivityTool = tool,
                ActivityCrew = crew,
                ActivityGod = god,
                ActivityOffering = offering,
                ActivityLevel = level,
                TopSkills = TopSkills(s, content),
                Look = s.Look.Clone(),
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
                    // Indexes from before looks were stored: same. And from before the scene's care, tool and crew were, Devotion's god, or Construction's level.
                    if (skills == null || (Json.GetString(e, "activity") != null && !e.ContainsKey("askill")) || !e.ContainsKey("look")
                        || (Json.GetString(e, "askill") != null && !e.ContainsKey("acrew"))
                        || (Json.GetString(e, "askill") == Devotion.SkillId && !e.ContainsKey("agod"))
                        || (Json.GetString(e, "askill") == Home.SkillId && !e.ContainsKey("alevel")))
                    { AddFromFile(ProfilePrefix + id); continue; }
                    var sum = new ProfileSummary
                    {
                        Id = id,
                        Name = Format.PlayerText(Json.GetString(e, "name", "Player")),
                        CreatedUtc = new DateTime(Json.GetLong(e, "created"), DateTimeKind.Utc),
                        LastSavedUtc = new DateTime(Json.GetLong(e, "saved"), DateTimeKind.Utc),
                        PlayTimeSeconds = Json.GetDouble(e, "play"),
                        TotalLevel = Json.GetInt(e, "total"),
                        Activity = Json.GetString(e, "activity"),
                        ActivitySkillId = Json.GetString(e, "askill"),
                        ActivityNodeId = Json.GetString(e, "anode"),
                        ActivityCare = Json.GetInt(e, "acare", -1),
                        ActivityTool = Json.GetString(e, "atool"),
                        ActivityCrew = Json.GetInt(e, "acrew", 1),
                        ActivityGod = Json.GetString(e, "agod"),
                        ActivityOffering = Json.GetString(e, "aoffer"),
                        ActivityLevel = Json.GetInt(e, "alevel", 1),
                        Look = CharacterLook.FromJson(Json.GetObject(e, "look")),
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
            try
            {
                state = TryParse(storage.Read(key)) ?? TryParse(storage.ReadBackup(key));
                if (state == null) { var snap = NewestReadableSnapshot(key.Substring(ProfilePrefix.Length)); if (snap != null) state = snap.Value.Value; }
            }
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
                    { "askill", s.ActivitySkillId }, { "anode", s.ActivityNodeId }, { "acare", (long)s.ActivityCare },
                    { "atool", s.ActivityTool }, { "acrew", (long)s.ActivityCrew },
                    { "agod", s.ActivityGod }, { "aoffer", s.ActivityOffering }, { "alevel", (long)s.ActivityLevel }, { "skills", skills },
                    { "look", s.Look.ToJson() },
                });
            }
            storage.Write(IndexKey, Json.Write(new Dictionary<string, object> { { "last", LastProfileId }, { "profiles", arr } }));
        }
    }
}
