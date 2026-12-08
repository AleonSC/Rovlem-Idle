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

        void Awake()
        {
            if (Instance != null && Instance != this) { Destroy(gameObject); return; }
            Instance = this;
            DontDestroyOnLoad(gameObject);
            Settings.Load();

            Content = ContentDb.CreateDefault();
            foreach (var e in Content.Validate()) Debug.LogError("[Content] " + e);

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
            LoadProfile(state.ProfileId);
        }

        public void LoadProfile(string profileId)
        {
            UnloadProfile();
            var state = Profiles.Load(profileId);
            Game = new Game(Content, state);
            CatchUpOffline();
            GameLoaded?.Invoke(Game);
        }

        /// <summary>Saves and returns to the profile picker.</summary>
        public void UnloadProfile()
        {
            if (Game == null) return;
            Save();
            Game = null;
            PendingOfflineReport = null;
            GameUnloaded?.Invoke();
        }

        public void DeleteProfile(string profileId)
        {
            if (Game != null && Game.State.ProfileId == profileId) { Game = null; GameUnloaded?.Invoke(); }
            Profiles.Delete(profileId);
        }

        public void Save()
        {
            if (Game == null) return;
            Game.SyncState();
            Profiles.Save(Game.State);
            autosaveTimer = 0;
        }

        /// <summary>Runs the time since the last save, then saves so it can't be counted twice.</summary>
        void CatchUpOffline()
        {
            CatchUpOffline(OfflineProgress.SecondsAway(Game.State, clock.UtcNow));
        }

        void CatchUpOffline(double away)
        {
            var report = OfflineProgress.Apply(Game, away);
            if (report.SecondsAway >= GameRules.OfflineReportMinSeconds && report.HasAnything)
                PendingOfflineReport = report;
            Save();
            skipNextFrame = true; // the frame after a long pause can carry the paused time in deltaTime
        }

        // ---------------- Unity loop ----------------

        void Update()
        {
            if (Game == null) return;
            if (skipNextFrame) { skipNextFrame = false; return; }
            double dt = Time.unscaledDeltaTime;
            // unscaledDeltaTime isn't clamped: after a sleep or long hitch it can hold hours.
            if (dt > GameRules.MaxLiveTickSeconds) { CatchUpOffline(dt); return; }
            Game.Tick(dt);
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
