using System.Collections.Generic;
using UnityEngine;

namespace Rovlem.Unity
{
    /// <summary>
    /// Plays the generated sounds (Resources/Audio, made by Tools/SoundGen/soundgen.py) for game events and
    /// loops ambient music: the skills track normally and the combat track while fighting, cross-faded.
    /// Volumes and mute come from <see cref="Settings"/>. Silent during offline catch-up, and each effect is
    /// rate-limited so fast actions don't machine-gun. Spawned by <see cref="GameBootstrap"/>.
    /// </summary>
    public sealed class AudioManager : MonoBehaviour
    {
        public static AudioManager Instance { get; private set; }

        const int Voices = 6;
        const float MinGap = 0.06f;
        const float FadeSeconds = 1.5f;

        static readonly Dictionary<string, string> SkillSound = new Dictionary<string, string>
        {
            { "woodcutting", "chop" }, { "mining", "mine" }, { "fishing", "fish" },
            { "smithing", "smith" }, { "cooking", "cook" }, { "thieving", "pickpocket" },
        };

        readonly Dictionary<string, AudioClip> clips = new Dictionary<string, AudioClip>();
        readonly Dictionary<string, float> lastPlayed = new Dictionary<string, float>();
        readonly AudioSource[] voices = new AudioSource[Voices];
        AudioSource musicA, musicB;
        int nextVoice;
        float musicMix; // 0 = skills track, 1 = combat track
        Game game;

        void Awake()
        {
            if (Instance != null && Instance != this) { Destroy(this); return; }
            Instance = this;
            // Sound needs a listener; scenes without a camera have none.
            if (FindAnyObjectByType<AudioListener>() == null) gameObject.AddComponent<AudioListener>();
            for (int i = 0; i < Voices; i++) voices[i] = gameObject.AddComponent<AudioSource>();
            musicA = MusicSource("music_skills");
            musicB = MusicSource("music_combat");
            Settings.Changed += ApplyVolumes;
            ApplyVolumes();
        }

        void Start()
        {
            var runner = GameRunner.Instance;
            if (runner == null) return;
            runner.GameLoaded += Bind;
            runner.GameUnloaded += () => Bind(null);
            if (runner.Game != null) Bind(runner.Game);
        }

        void OnDestroy()
        {
            if (Instance == this) Instance = null;
            Settings.Changed -= ApplyVolumes;
            Bind(null);
        }

        AudioSource MusicSource(string name)
        {
            var s = gameObject.AddComponent<AudioSource>();
            s.clip = Clip("Music/" + name);
            s.loop = true;
            s.volume = 0;
            if (s.clip != null) s.Play();
            return s;
        }

        AudioClip Clip(string path)
        {
            AudioClip c;
            if (!clips.TryGetValue(path, out c))
            {
                c = Resources.Load<AudioClip>("Audio/" + path);
                if (c == null) Debug.LogWarning("[Audio] missing Audio/" + path);
                clips[path] = c;
            }
            return c;
        }

        void Bind(Game g)
        {
            if (game != null)
            {
                game.ActionCompleted -= OnCompleted;
                game.LevelUp -= OnLevelUp;
                game.CombatHit -= OnHit;
                game.PetFound -= OnPet;
                game.UpgradeBought -= OnBought;
                game.AchievementUnlocked -= OnAchievement;
                game.State.Bank.Changed -= OnBank;
            }
            game = g;
            if (game != null)
            {
                game.ActionCompleted += OnCompleted;
                game.LevelUp += OnLevelUp;
                game.CombatHit += OnHit;
                game.PetFound += OnPet;
                game.UpgradeBought += OnBought;
                game.AchievementUnlocked += OnAchievement;
                game.State.Bank.Changed += OnBank;
            }
        }

        bool Quiet { get { return game != null && game.IsSimulating; } }

        // ---------------- events ----------------

        void OnCompleted(ActionCompletedInfo info)
        {
            if (Quiet) return;
            if (info.Failed) { Play("caught"); return; }
            string s;
            if (SkillSound.TryGetValue(info.SkillId, out s)) Play(s, 0.7f, 0.08f);
            if (info.Doubled) Play("gem", 0.5f);
        }

        void OnLevelUp(string skillId, int level) { if (!Quiet) Play("levelup"); }
        void OnPet(PetDef pet) { if (!Quiet) Play("pet"); }
        void OnBought(UpgradeDef u) { if (!Quiet) Play("buy"); }
        void OnAchievement(AchievementDef a) { if (!Quiet) Play("achievement"); }

        void OnHit(CombatHitInfo h)
        {
            if (Quiet) return;
            Play(h.Hit ? "hit" : "miss", h.ByPlayer ? 0.7f : 0.5f, 0.1f);
        }

        void OnBank(string itemId, long delta)
        {
            if (Quiet) return;
            if (itemId == ItemIds.Coins && delta > 0) Play("coin", 0.6f);
            else if (delta == -1 && game.State.FoodItemId == itemId && game.CurrentAction is CombatAction) Play("eat", 0.7f);
        }

        // ---------------- playback ----------------

        /// <summary>Play a sound effect by name (also used by the UI for button clicks).</summary>
        public void Play(string name, float volume = 1f, float pitchJitter = 0.03f)
        {
            if (Settings.Muted) return;
            float now = Time.unscaledTime;
            float last;
            if (lastPlayed.TryGetValue(name, out last) && now - last < MinGap) return;
            var clip = Clip("Sfx/" + name);
            if (clip == null) return;
            lastPlayed[name] = now;
            var v = voices[nextVoice];
            nextVoice = (nextVoice + 1) % Voices;
            v.pitch = 1f + Random.Range(-pitchJitter, pitchJitter);
            v.PlayOneShot(clip, volume * Settings.MasterVolume * Settings.SfxVolume);
        }

        void ApplyVolumes() { UpdateMusic(0); }

        void Update() { UpdateMusic(Time.unscaledDeltaTime); }

        void UpdateMusic(float dt)
        {
            bool fighting = game != null && game.CurrentAction is CombatAction;
            float target = fighting ? 1f : 0f;
            musicMix = Mathf.MoveTowards(musicMix, target, dt / FadeSeconds);
            float vol = Settings.Muted ? 0f : Settings.MasterVolume * Settings.MusicVolume * 0.6f;
            musicA.volume = vol * (1f - musicMix);
            musicB.volume = vol * musicMix;
        }
    }
}
