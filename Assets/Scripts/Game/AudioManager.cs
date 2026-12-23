using System.Collections.Generic;
using UnityEngine;

namespace Lemrov.Unity
{
    /// <summary>
    /// Plays the generated sounds (Resources/Audio, made by Tools/SoundGen/soundgen.py) for game events and
    /// loops music: the slot from <see cref="MusicTracks"/> (menu, gameplay, combat, skill_&lt;id&gt;), cross-faded.
    /// Each slot's clip comes from the optional <see cref="MusicLibrary"/> asset, else Resources/Audio/Music/&lt;slot&gt;.
    /// Volumes and mute come from <see cref="Settings"/>. Silent during offline catch-up, and each effect is
    /// rate-limited so fast actions don't machine-gun. Spawned by <see cref="GameBootstrap"/>.
    /// </summary>
    public sealed class AudioManager : MonoBehaviour
    {
        public static AudioManager Instance { get; private set; }

        const int Voices = 16;
        const float MinGap = 0.06f;
        const float FadeSeconds = 1.5f;
        /// <summary>Music level while a ducking jingle plays, and how fast it dips and comes back.</summary>
        const float DuckLevel = 0.3f, DuckAttack = 0.12f, DuckRelease = 0.6f;
        /// <summary>Clips that dip the music while they play (fanfares that clash with it).</summary>
        static readonly HashSet<string> Ducks = new HashSet<string> { "levelup", "death" };
        /// <summary>Sounds that take turns between clips: each play uses the next one (the owner's two pickaxe
        /// cracks for "pickaxe"). Rate limit, trim and pitch go by the sound's name.</summary>
        static readonly Dictionary<string, string[]> Alternates = new Dictionary<string, string[]>
        {
            { "pickaxe", new[] { "pickaxe", "pickaxe2" } },
        };
        readonly Dictionary<string, int> nextAlternate = new Dictionary<string, int>();


        readonly Dictionary<string, AudioClip> clips = new Dictionary<string, AudioClip>();
        readonly Dictionary<string, float> lastPlayed = new Dictionary<string, float>();
        readonly AudioSource[] voices = new AudioSource[Voices];
        AudioSource musicOn, musicOff; // playing track, and the one fading out
        float musicOnFade, musicOffFade;
        float duck = 1f, duckUntil;
        MusicLibrary library;
        GameAction musicFor;
        bool musicResolved;
        int nextVoice;
        Game game;

        void Awake()
        {
            if (Instance != null && Instance != this) { Destroy(this); return; }
            Instance = this;
            // Sound needs a listener; scenes without a camera have none.
            if (FindAnyObjectByType<AudioListener>() == null) gameObject.AddComponent<AudioListener>();
            for (int i = 0; i < Voices; i++) voices[i] = gameObject.AddComponent<AudioSource>();
            musicOn = MusicSource();
            musicOff = MusicSource();
            library = Resources.Load<MusicLibrary>("Audio/MusicLibrary");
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

        AudioSource MusicSource()
        {
            var s = gameObject.AddComponent<AudioSource>();
            s.loop = true;
            s.volume = 0;
            return s;
        }

        AudioClip Clip(string path, bool warn = true)
        {
            AudioClip c;
            if (!clips.TryGetValue(path, out c))
            {
                c = Resources.Load<AudioClip>("Audio/" + path);
                if (c == null && warn) Debug.LogWarning("[Audio] missing Audio/" + path);
                clips[path] = c;
            }
            return c;
        }

        /// <summary>First slot in <see cref="MusicTracks.For"/> that has a clip (library first, then file).</summary>
        AudioClip MusicClip()
        {
            foreach (var key in MusicTracks.For(game))
            {
                var c = library != null ? library.For(key) : null;
                if (c == null) c = Clip("Music/" + key, false);
                if (c != null) return c;
            }
            return null;
        }

        void Bind(Game g)
        {
            if (game != null)
            {
                game.ActionCompleted -= OnCompleted;
                game.LevelUp -= OnLevelUp;
                game.CombatHit -= OnHit;
                game.PetFound -= OnPet;
                game.OmenCharged -= OnOmenCharged;
                game.OmenCameTrue -= OnOmenTrue;
                game.WishOrbFound -= OnWishOrb;
                game.UpgradeBought -= OnBought;
                game.AchievementUnlocked -= OnAchievement;
                game.FoodEaten -= OnEat;
                game.ProficiencyLevelUp -= OnProficiency;
                game.QuestCompleted -= OnQuest;
                game.QuestStepDone -= OnQuestStep;
                game.RankClaimed -= OnRank;
                game.AreaOpened -= OnArea;
                game.ActionChanged -= OnStopped;
                game.DailyRolled -= OnDailyRolled;
                game.DailyTaskDone -= OnDailyDone;
                game.MonsterKilled -= OnKill;
                game.EquipmentChanged -= OnEquip;
                game.ReaperCame -= OnReaper;
                game.State.Bank.Changed -= OnBank;
            }
            game = g;
            musicResolved = false;
            if (game != null)
            {
                game.ActionCompleted += OnCompleted;
                game.LevelUp += OnLevelUp;
                game.CombatHit += OnHit;
                game.PetFound += OnPet;
                game.OmenCharged += OnOmenCharged;
                game.OmenCameTrue += OnOmenTrue;
                game.WishOrbFound += OnWishOrb;
                game.UpgradeBought += OnBought;
                game.AchievementUnlocked += OnAchievement;
                game.FoodEaten += OnEat;
                game.ProficiencyLevelUp += OnProficiency;
                game.QuestCompleted += OnQuest;
                game.QuestStepDone += OnQuestStep;
                game.RankClaimed += OnRank;
                game.AreaOpened += OnArea;
                game.ActionChanged += OnStopped;
                game.DailyRolled += OnDailyRolled;
                game.DailyTaskDone += OnDailyDone;
                game.MonsterKilled += OnKill;
                game.EquipmentChanged += OnEquip;
                game.ReaperCame += OnReaper;
                game.State.Bank.Changed += OnBank;
            }
        }

        bool Quiet { get { return game != null && game.IsSimulating; } }

        // ---------------- events ----------------

        int penFrame = -1;

        void OnCompleted(ActionCompletedInfo info)
        {
            if (Quiet) return;
            if (info.Failed) { Play("caught"); return; }
            if (info.Mirrored) { Play("double", 0.35f); return; } // on top of your own action's sound
            // A pen harvest completes every animal at once: one sound for the lot.
            if (info.Pen >= 0) { if (Time.frameCount == penFrame) return; penFrame = Time.frameCount; }
            var skill = game.Content.Skill(info.SkillId);
            if (skill != null && skill.Sound != null) Play(skill.Sound, 0.7f, 0.08f);
            if (info.Doubled) Play("double", 0.5f);
        }

        void OnLevelUp(string skillId, int level) { if (!Quiet) Play("levelup", 0.5f); }
        void OnPet(PetDef pet) { if (!Quiet) Play("pet"); }
        void OnWishOrb(ItemDef orb) { if (!Quiet) Play("pet"); }
        void OnBought(UpgradeDef u) { if (!Quiet) Play("coin"); } // the owner's coin clip (it replaced the "buy" chime)
        void OnAchievement(AchievementDef a) { if (!Quiet) Play("achievement"); }

        void OnHit(CombatHitInfo h)
        {
            if (Quiet) return;
            if (h.Fell) return; // part of the blow that brought it down
            if (h.Hit && h.Crit) { Play("crit", 0.8f, 0.05f); return; }
            Play(h.Hit ? "hit" : "miss", h.ByPlayer ? 0.7f : 0.5f, 0.1f);
        }

        void OnBank(string itemId, long delta)
        {
            if (Quiet) return;
            if (itemId == ItemIds.Coins && delta > 0) Play("coin", 0.6f);
        }

        /// <summary>Food or tea: FoodEaten fires for both (tea restores Stature, never HP).</summary>
        void OnEat(ItemDef food) { if (!Quiet) Play(food.Stature > 0 ? "drink" : "eat", 0.7f); }

        void OnProficiency(string skillId, string nodeId, int level) { if (!Quiet && Proficiency.WorthAnnouncing(level)) Play("proficiency", 0.7f); }
        void OnQuest(QuestDef q) { if (!Quiet) Play("quest"); }
        /// <summary>Same steps as the toast: idle ones (node, boss) that aren't the last.</summary>
        void OnQuestStep(QuestDef q, QuestStep step)
        {
            if (Quiet || Quests.IsDone(game.State, q.Id)) return;
            if (step.Kind == QuestStepKind.Node || step.Kind == QuestStepKind.Boss) Play("notify", 0.7f);
        }
        void OnRank(string skillId, RankDef rank) { if (!Quiet) Play("claim"); }
        void OnArea(AreaDef area) { if (!Quiet) Play("area", 0.8f); }
        /// <summary>An action stopped with a reason (out of inputs, ammo, food...).</summary>
        void OnStopped(string stopReason) { if (!Quiet && stopReason != null) Play("deny", 0.6f); }
        void OnOmenCharged(NodeDef omen) { if (!Quiet) Play("proficiency", 0.7f); }
        void OnOmenTrue(NodeDef omen, string did) { if (!Quiet) Play("pet", 0.7f); }
        void OnDailyRolled(long paid) { if (!Quiet) Play("notify", 0.7f); }
        void OnDailyDone(DailyTask t) { if (!Quiet) Play("notify", 0.7f); }
        void OnKill(string monsterId) { if (!Quiet) Play("kill", 0.7f, 0.08f); }
        void OnEquip() { if (!Quiet) Play("equip", 0.6f, 0.08f); }
        /// <summary>A combat death (the Reaper comes with every one): the owner's death jingle.</summary>
        void OnReaper(ReaperVisit visit) { if (!Quiet) Play("death", 0.5f, 0f); }

        // ---------------- playback ----------------

        /// <summary>Play a sound if the audio is up (claims, reveals). Same rate limit and mute as events. The menus' own
        /// sounds go through <see cref="UI.UiSound"/>.</summary>
        public static void Sfx(string name, float volume = 1f)
        {
            if (Instance != null) Instance.Play(name, volume);
        }

        /// <summary>
        /// Per-clip volume trim for the owner's own clips, which aren't normalized like soundgen.py's. 1 = as is.
        /// </summary>
        static readonly Dictionary<string, float> Trim = new Dictionary<string, float>
        {
            { "chop", 0.4f },
            { "pickaxe", 0.4f },
            { "coin", 0.5f },
            { "levelup", 0.7f },
        };

        /// <summary>Per-clip pitch for the owner's own clips (below 1 = lower and a little slower). 1 = as is.</summary>
        static readonly Dictionary<string, float> Pitch = new Dictionary<string, float>
        {
            { "coin", 0.8f },
        };

        /// <summary>A dialogue blip ("talk") while a line types (<see cref="UI.Typewriter"/>): lower for NPCs, higher for
        /// you, on a random step of a small scale so it sounds like speech.</summary>
        public static void Talk(bool you)
        {
            if (Instance == null) return;
            int step = TalkSteps[Random.Range(0, TalkSteps.Length)];
            Instance.Play("talk", 0.35f, 0f, (you ? 1.58f : 1f) * Mathf.Pow(2f, step / 12f));
        }
        static readonly int[] TalkSteps = { 0, 2, 4, 2, -1, 0, 3 };

        /// <summary>Play a sound effect by name (the menus': <see cref="UI.UiSound"/>). <paramref name="pitch"/> 0 =
        /// the clip's own (<see cref="Pitch"/>).</summary>
        public void Play(string name, float volume = 1f, float pitchJitter = 0.03f, float pitch = 0f)
        {
            if (Settings.Muted) return;
            float now = Time.unscaledTime;
            float last;
            if (lastPlayed.TryGetValue(name, out last) && now - last < MinGap) return;
            var clip = Clip("Sfx/" + ClipName(name));
            if (clip == null) return;
            lastPlayed[name] = now;
            // Pitch belongs to the AudioSource, so a voice still playing a long clip (a jingle, a pickaxe crack) must
            // not be reused: the new pitch would bend that clip's tail out of tune. Take a free one; only if all are
            // busy, the next in turn.
            var v = voices[nextVoice];
            for (int i = 0; i < Voices; i++)
            {
                int k = (nextVoice + i) % Voices;
                if (!voices[k].isPlaying) { v = voices[k]; nextVoice = k; break; }
            }
            nextVoice = (nextVoice + 1) % Voices;
            if (pitch <= 0 && !Pitch.TryGetValue(name, out pitch)) pitch = 1f;
            v.pitch = pitch + Random.Range(-pitchJitter, pitchJitter);
            float trim;
            if (!Trim.TryGetValue(name, out trim)) trim = 1f;
            v.PlayOneShot(clip, volume * trim * Settings.MasterVolume * Settings.SfxVolume);
            if (Ducks.Contains(name)) duckUntil = Mathf.Max(duckUntil, now + clip.length / Mathf.Max(0.1f, v.pitch));
        }

        /// <summary>The clip to play for a sound: its own, or the next of its <see cref="Alternates"/>.</summary>
        string ClipName(string name)
        {
            string[] alts;
            if (!Alternates.TryGetValue(name, out alts)) return name;
            int i;
            nextAlternate.TryGetValue(name, out i);
            nextAlternate[name] = (i + 1) % alts.Length;
            return alts[i];
        }

        void ApplyVolumes() { UpdateMusic(0); }

        void Update() { UpdateMusic(Time.unscaledDeltaTime); }

        void UpdateMusic(float dt)
        {
            var action = game != null ? game.CurrentAction : null;
            if (!musicResolved || action != musicFor)
            {
                musicResolved = true;
                musicFor = action;
                var clip = MusicClip();
                if (clip != musicOn.clip)
                {
                    // Swap: the playing track fades out, the new one starts from the top and fades in.
                    var t = musicOff; musicOff = musicOn; musicOn = t;
                    musicOffFade = musicOnFade;
                    musicOnFade = 0;
                    musicOn.Stop();
                    musicOn.clip = clip;
                    if (clip != null) musicOn.Play();
                }
            }
            musicOnFade = Mathf.MoveTowards(musicOnFade, 1f, dt / FadeSeconds);
            musicOffFade = Mathf.MoveTowards(musicOffFade, 0f, dt / FadeSeconds);
            if (musicOffFade <= 0 && musicOff.clip != null) { musicOff.Stop(); musicOff.clip = null; }
            bool ducking = Time.unscaledTime < duckUntil;
            duck = Mathf.MoveTowards(duck, ducking ? DuckLevel : 1f,
                dt * (1f - DuckLevel) / (ducking ? DuckAttack : DuckRelease));
            float vol = Settings.Muted ? 0f : Settings.MasterVolume * Settings.MusicVolume * 0.6f * duck;
            musicOn.volume = vol * musicOnFade;
            musicOff.volume = vol * musicOffFade;
        }
    }
}
