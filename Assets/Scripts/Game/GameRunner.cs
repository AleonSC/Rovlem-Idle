using System;
using System.IO;
using Lemrov.Save;
using Lemrov.Util;
using UnityEngine;

namespace Lemrov.Unity
{
    /// <summary>
    /// The one persistent object that owns the loaded profile: ticks the game every frame,
    /// autosaves, saves on pause/quit, and applies offline progress on load and on resume.
    /// Created automatically by <see cref="GameBootstrap"/>; views find it via <see cref="Instance"/>.
    /// </summary>
    public sealed class GameRunner : MonoBehaviour
    {
        public static GameRunner Instance { get; private set; }

        public GameContent Content { get; private set; }
        public ProfileManager Profiles { get; private set; }
        /// <summary>Null while on the profile picker.</summary>
        public Game Game { get; private set; }
        /// <summary>Set after a load or resume with something worth showing; UI clears it when dismissed.</summary>
        public OfflineReport PendingOfflineReport { get; set; }

        public event Action<Game> GameLoaded;
        public event Action GameUnloaded;

        readonly IClock clock = new SystemClock();
        double autosaveTimer;
        bool skipNextFrame;
        /// <summary>Wall time the game had ticked up to at the last catch-up, plus the seconds ticked since. Saves
        /// stamp that, not the clock, so time that never ran (a minimised window that stopped updating) is still
        /// owed at the next load instead of lost.</summary>
        DateTime tickedFromUtc;
        bool reportedNonFinite;
        double tickedSince;

        void Awake()
        {
            if (Instance != null && Instance != this) { Destroy(gameObject); return; }
            Instance = this;
            DontDestroyOnLoad(gameObject);
            ErrorLog.Install();
            Settings.Load();
            Device.ApplyFrameRate();
            Device.ApplyOrientation();
            Settings.Changed += Device.ApplyFrameRate;
            Settings.Changed += Device.ApplyOrientation;

            Content = ContentDb.CreateDefault();
            foreach (var e in Content.Validate()) Debug.LogError("[Content] " + e);

            OldNameImport.Run();
            var savesDir = Path.Combine(Application.persistentDataPath, "saves");
            Profiles = new ProfileManager(new FileSaveStorage(savesDir), Content, clock);
            Debug.Log("[Save] Profiles in " + savesDir);
        }

        void OnDestroy()
        {
            if (Instance == this) Instance = null;
        }

        // ---------------- Profiles ----------------

        public void CreateProfile(string name)
        {
            var state = Profiles.Create(name);
            Settings.MarkNewProfile(state.ProfileId);
            LoadProfile(state.ProfileId);
        }

        public void LoadProfile(string profileId)
        {
            UnloadProfile();
            if (Game != null) throw new InvalidOperationException("The open profile couldn't be saved: " + SaveError);
            var state = Profiles.Load(profileId);
            Settings.UseProfile(state.ProfileId);
            Game = new Game(Content, state);
            Game.Now = () => clock.UtcNow; // one clock for saves, offline time and the game's dates
            leaveUnsaved = false;
            try
            {
                CatchUpOffline();
                Notifier.CancelAll(); // the player is here: what was booked for an earlier absence is stale
                GameLoaded?.Invoke(Game);
            }
            catch
            {
                // Don't leave a half-loaded game ticking (and autosaving) behind the profile screen, which says it failed.
                Game = null;
                PendingOfflineReport = null;
                try { GameUnloaded?.Invoke(); } catch (Exception e) { Debug.LogException(e); }
                throw;
            }
        }

        /// <summary>
        /// Saves and returns to the profile picker. If the save fails the profile stays open (<see cref="SaveError"/>
        /// says why); asking again leaves anyway, so a full disk can't trap the player in a profile.
        /// </summary>
        public void UnloadProfile()
        {
            if (Game == null) return;
            if (!Save() && !leaveUnsaved) { leaveUnsaved = true; return; }
            leaveUnsaved = false;
            Notifier.Schedule(Game); // left for the profile picker: if the app closes there, this profile's still count
            Game = null;
            PendingOfflineReport = null;
            GameUnloaded?.Invoke();
        }

        public void DeleteProfile(string profileId)
        {
            if (Game != null && Game.State.ProfileId == profileId) { Game = null; PendingOfflineReport = null; GameUnloaded?.Invoke(); }
            Profiles.Delete(profileId);
            Settings.ForgetProfile(profileId);
        }

        /// <summary>Adds a save code (or raw save file) as a new profile; see <see cref="ProfileManager.Import"/>.</summary>
        public Lemrov.GameState ImportCode(string code) { return Profiles.Import(code); }

        /// <summary>The open profile as a save code, after saving it. Call <see cref="MarkExported"/> once the player has it.</summary>
        public string ExportCode()
        {
            if (Game == null) return null;
            Save();
            return ProfileManager.Export(Game.State);
        }

        /// <summary>The player has a copy of <paramref name="game"/> elsewhere: the backup reminder waits. Not called for a
        /// phone's save screen that was cancelled.</summary>
        public void MarkExported(Lemrov.Game game)
        {
            if (game == null) return;
            game.State.LastExportUtc = clock.UtcNow;
            if (game == Game) Save();
        }

        /// <summary>"3d ago", "never": when the open profile was last copied somewhere else.</summary>
        public string LastExport
        {
            get
            {
                if (Game == null || Game.State.LastExportUtc == DateTime.MinValue) return "never";
                return Lemrov.Util.Format.Ago(Game.State.LastExportUtc, clock.UtcNow);
            }
        }

        /// <summary>The phone's file screens answer here by name (<see cref="SaveFiles.Receiver"/>).</summary>
        [UnityEngine.Scripting.Preserve]
        public void OnFilePicker(string message) { SaveFiles.Answer(message); }

        /// <summary>A file name for a downloaded save: "Lemrov-Name-2026-12-13.txt".</summary>
        public string ExportFileName()
        {
            var sb = new System.Text.StringBuilder();
            foreach (char c in Game != null ? Game.State.ProfileName : "Player")
                if (char.IsLetterOrDigit(c) && c < 128) sb.Append(c);
            return "Lemrov-" + (sb.Length > 0 ? sb.ToString() : "Player") + "-" + clock.UtcNow.ToLocalTime().ToString("yyyy-MM-dd-HHmm") + ".txt";
        }

        /// <summary>
        /// Puts an automatic backup of the open profile back and reopens it. The progress being replaced is kept as
        /// a "before restore" backup, so this can be undone the same way.
        /// </summary>
        public void RestoreSnapshot(string snapKey)
        {
            if (Game == null) return;
            var id = Game.State.ProfileId;
            Save();
            Game = null;
            PendingOfflineReport = null;
            GameUnloaded?.Invoke();
            try { Profiles.Restore(id, snapKey); }
            finally { LoadProfile(id); }
        }

        /// <summary>Why the last save failed (disk full, file locked), or null when it worked.</summary>
        public string SaveError { get; private set; }
        /// <summary>Goes up after every offline catch-up, so the UI can skip "what changed" effects for it.</summary>
        public int CatchUps { get; private set; }
        bool leaveUnsaved;

        /// <summary>Writes the profile. False (and <see cref="SaveError"/> set) if it couldn't be written;
        /// the game keeps running and the next autosave tries again.</summary>
        public bool Save()
        {
            if (Game == null) return true;
            autosaveTimer = 0;
            Game.SyncState();
            try
            {
                Profiles.Save(Game.State, tickedFromUtc.AddSeconds(tickedSince));
                // A NaN or infinity was saved as 0: a rules bug. Say so once, loudly, rather than lose it quietly.
                if (Profiles.LastSaveNonFinite.Count > 0 && !reportedNonFinite)
                {
                    reportedNonFinite = true;
                    Debug.LogError("[Save] Not a number, saved as 0: " + string.Join(", ", Profiles.LastSaveNonFinite.ToArray()));
                }
                SaveError = null;
                leaveUnsaved = false;
                return true;
            }
            catch (Exception e)
            {
                if (SaveError == null) Debug.LogError("[Save] " + e);
                SaveError = e.Message;
                return false;
            }
        }

        /// <summary>Runs the time since the last save, then saves so it can't be counted twice.</summary>
        void CatchUpOffline()
        {
            var now = clock.UtcNow;
            CatchUpOffline(OfflineProgress.Claim(Game.State, now));
            // Caught up to now (time past the offline cap is dropped, as it always was).
            tickedFromUtc = now;
            tickedSince = 0;
            Save();
        }

        /// <summary>Runs <paramref name="away"/> seconds through the offline path; the caller saves.</summary>
        void CatchUpOffline(double away)
        {
            var report = OfflineProgress.Apply(Game, away);
            if (report.SecondsAway >= GameRules.OfflineReportMinSeconds && report.HasAnything)
                PendingOfflineReport = report;
            CatchUps++;
            skipNextFrame = true; // the frame after a long pause can carry the paused time in deltaTime
        }

        /// <summary>Dev tool: runs <paramref name="seconds"/> through the offline catch-up path, as if the player had
        /// been away that long (the 24h offline cap applies). Shows the "Welcome back" report if anything happened.</summary>
        public OfflineReport DevFastForward(double seconds)
        {
            if (Game == null || seconds <= 0) return null;
            var before = PendingOfflineReport;
            CatchUpOffline(seconds);
            Save();
            return PendingOfflineReport != before ? PendingOfflineReport : null;
        }

        // ---------------- Unity loop ----------------

        void Update()
        {
            if (Game == null) return;
            if (skipNextFrame) { skipNextFrame = false; return; }
            double dt = Time.unscaledDeltaTime;
            // unscaledDeltaTime isn't clamped: after a sleep or long hitch it can hold hours.
            if (dt > GameRules.MaxLiveTickSeconds) { CatchUpOffline(dt); tickedSince += dt; Save(); return; }
            Game.Tick(dt);
            tickedSince += dt;
            autosaveTimer += dt;
            if (autosaveTimer >= GameRules.AutosaveSeconds) Save();
        }

        void OnApplicationPause(bool paused)
        {
            if (Game == null) return;
            if (paused) { Save(); Notifier.Schedule(Game); }
            else { Notifier.CancelAll(); CatchUpOffline(); } // mobile: app came back from the background
        }

        void OnApplicationFocus(bool focused)
        {
            if (!focused) Save();
        }

        void OnApplicationQuit()
        {
            Save();
            Notifier.Schedule(Game);
        }
    }

    /// <summary>Spawns the runner and the UI in any scene, so no scene setup is needed.</summary>
    public static class GameBootstrap
    {
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Boot()
        {
            if (GameRunner.Instance != null) return;
            var go = new GameObject(SaveFiles.Receiver);
            go.AddComponent<GameRunner>();
            go.AddComponent<AudioManager>();
            go.AddComponent<UI.UiRoot>();
        }
    }
}
