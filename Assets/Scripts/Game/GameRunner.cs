using System;
using System.IO;
using Rovlem.Save;
using Rovlem.Util;
using UnityEngine;

namespace Rovlem.Unity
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
            // Phones default to 30 fps, which makes scrolling feel laggy. Desktop keeps vsync.
            if (Application.isMobilePlatform) { QualitySettings.vSyncCount = 0; Application.targetFrameRate = 60; }
            Settings.Load();
            Device.ApplyOrientation();
            Settings.Changed += Device.ApplyOrientation;

            Content = ContentDb.CreateDefault();
            foreach (var e in Content.Validate()) Debug.LogError("[Content] " + e);

            var savesDir = Path.Combine(Application.persistentDataPath, "saves");
            Profiles = new ProfileManager(new FileSaveStorage(savesDir), Content, clock);
            Debug.Log("[Save] Profiles in " + savesDir);
            WebSaveSync.Init(() => { if (Game != null) Save(); }); // browser: save when the page is hidden or closed
        }

        void OnDestroy()
        {
            if (Instance == this) Instance = null;
        }

        // ---------------- Profiles ----------------

        public void CreateProfile(string name)
        {
            RefuseIfOtherTab();
            var state = Profiles.Create(name);
            Settings.MarkNewProfile(state.ProfileId);
            LoadProfile(state.ProfileId);
        }

        public void LoadProfile(string profileId)
        {
            RefuseIfOtherTab();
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
            Game = null;
            PendingOfflineReport = null;
            GameUnloaded?.Invoke();
        }

        public void DeleteProfile(string profileId)
        {
            RefuseIfOtherTab();
            if (Game != null && Game.State.ProfileId == profileId) { Game = null; PendingOfflineReport = null; GameUnloaded?.Invoke(); }
            Profiles.Delete(profileId);
            Settings.ForgetProfile(profileId);
            WebSaveSync.Flush();
        }

        static void RefuseIfOtherTab()
        {
            if (WebSaveSync.OtherTabOpen) throw new InvalidOperationException(WebSaveSync.OtherTabMessage);
        }

        /// <summary>Adds a save code (or raw save file) as a new profile; see <see cref="ProfileManager.Import"/>.</summary>
        public Rovlem.GameState ImportCode(string code)
        {
            RefuseIfOtherTab();
            var state = Profiles.Import(code);
            WebSaveSync.Flush();
            return state;
        }

        /// <summary>The open profile as a save code, after saving it; records the export for the backup reminder.</summary>
        public string ExportCode()
        {
            if (Game == null) return null;
            Game.State.LastExportUtc = clock.UtcNow;
            Save();
            return ProfileManager.Export(Game.State);
        }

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
            RefuseIfOtherTab();
            var id = Game.State.ProfileId;
            Save();
            Game = null;
            PendingOfflineReport = null;
            GameUnloaded?.Invoke();
            try { Profiles.Restore(id, snapKey); }
            finally
            {
                WebSaveSync.Flush();
                LoadProfile(id);
            }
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
            if (WebSaveSync.OtherTabOpen) { SaveError = WebSaveSync.OtherTabMessage; return false; }
            Game.SyncState();
            try
            {
                Profiles.Save(Game.State, tickedFromUtc.AddSeconds(tickedSince));
                WebSaveSync.Flush();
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
            if (paused) Save();
            else CatchUpOffline(); // mobile: app came back from the background
        }

        void OnApplicationFocus(bool focused)
        {
            if (!focused) Save();
        }

        void OnApplicationQuit()
        {
            Save();
        }
    }

    /// <summary>Spawns the runner and the UI in any scene, so no scene setup is needed.</summary>
    public static class GameBootstrap
    {
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Boot()
        {
            if (GameRunner.Instance != null) return;
            var go = new GameObject("Rovlem");
            go.AddComponent<GameRunner>();
            go.AddComponent<AudioManager>();
            go.AddComponent<UI.UiRoot>();
        }
    }
}
