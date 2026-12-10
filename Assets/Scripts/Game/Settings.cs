using System;
using UnityEngine;
using Rovlem.Util;

namespace Rovlem.Unity
{
    /// <summary>
    /// Device settings (not per profile), kept in PlayerPrefs. Change them through the setters so
    /// <see cref="Changed"/> fires (the audio listens; number formatting follows <see cref="Format.Version"/>).
    /// </summary>
    public static class Settings
    {
        public static event Action Changed;

        // Read from PlayerPrefs once (Load) and kept in memory: audio and UI read these every frame.
        static bool fullNumbers, confirmSellAll, levelToasts, queueToasts, lootPopups, seeThroughPopups, muted, lockPortrait;
        static float masterVolume, musicVolume, sfxVolume;
        static string menuBackground;
        static int gainPopupCorner;

        public static bool FullNumbers { get { return fullNumbers; } set { fullNumbers = value; Format.FullNumbers = value; Set("fullNumbers", value); } }
        public static bool ConfirmSellAll { get { return confirmSellAll; } set { confirmSellAll = value; Set("confirmSellAll", value); } }
        public static bool LevelToasts { get { return levelToasts; } set { levelToasts = value; Set("levelToasts", value); } }
        public static bool QueueToasts { get { return queueToasts; } set { queueToasts = value; Set("queueToasts", value); } }
        /// <summary>Toasts are faded and click-through instead of tap/swipe-to-dismiss.</summary>
        public static bool SeeThroughPopups { get { return seeThroughPopups; } set { seeThroughPopups = value; Set("seeThroughPopups", value); } }
        public static bool LootPopups { get { return lootPopups; } set { lootPopups = value; Set("lootPopups", value); } }
        /// <summary>Corner for item pop-ups (default 1): 0 bottom left, 1 bottom right, 2 top left, 3 top right.</summary>
        public static int GainPopupCorner { get { return gainPopupCorner; } set { gainPopupCorner = Mathf.Clamp(value, 0, GainPopupCorners.Length - 1); PlayerPrefs.SetInt(Key("gainPopupPos"), gainPopupCorner); PlayerPrefs.Save(); if (Changed != null) Changed(); } }
        public static readonly string[] GainPopupCorners = { "Bottom left", "Bottom right", "Top left", "Top right", "Right side" };
        /// <summary>The default: bottom of the right-hand column (in the shop, the lane under the Buy card).</summary>
        public const int GainRightSide = 4;
        /// <summary>Phones only: keep the game in portrait (on by default).</summary>
        public static bool LockPortrait { get { return lockPortrait; } set { lockPortrait = value; Set("lockPortrait", value); } }
        public static bool Muted { get { return muted; } set { muted = value; Set("muted", value); } }
        /// <summary>0..1</summary>
        public static float MasterVolume { get { return masterVolume; } set { masterVolume = Mathf.Clamp01(value); SetF("masterVolume", masterVolume); } }
        public static float MusicVolume { get { return musicVolume; } set { musicVolume = Mathf.Clamp01(value); SetF("musicVolume", musicVolume); } }
        public static float SfxVolume { get { return sfxVolume; } set { sfxVolume = Mathf.Clamp01(value); SetF("sfxVolume", sfxVolume); } }

        /// <summary>
        /// Folding sections (skill node groups, About and Needs boxes), by a stable key such as "fold.smithing/Bronze".
        /// <paramref name="defaultOpen"/> until the player toggles one; their choice is kept from then on.
        /// </summary>
        public static bool IsOpen(string key, bool defaultOpen = false) { return Get(key, defaultOpen); }
        public static void SetOpen(string key, bool open) { PlayerPrefs.SetInt(Key(key), open ? 1 : 0); PlayerPrefs.Save(); }

        /// <summary>Background cosmetic id shown behind the title screen (any background, owned or not).</summary>
        public static string MenuBackground { get { return menuBackground; } set { menuBackground = value ?? DefaultMenuBackground; SetS("menuBackground", menuBackground); } }
        public const string DefaultMenuBackground = Rovlem.Unity.UI.ProfileScreen.SceneBackground;

        static readonly string[] Keys = { "fullNumbers", "confirmSellAll", "levelToasts", "queueToasts", "lootPopups", "seeThroughPopups", "gainPopupPos", "muted", "lockPortrait", "masterVolume", "musicVolume", "sfxVolume", "menuBackground" };

        /// <summary>Read saved settings (startup and after a reset).</summary>
        public static void Load()
        {
            fullNumbers = Get("fullNumbers", false);
            confirmSellAll = Get("confirmSellAll", true);
            levelToasts = Get("levelToasts", true);
            queueToasts = Get("queueToasts", true);
            lootPopups = Get("lootPopups", true);
            seeThroughPopups = Get("seeThroughPopups", false);
            // "gainPopupPos" replaced "gainPopupCorner" so every player moves to the Right side default once.
            PlayerPrefs.DeleteKey(Key("gainPopupCorner"));
            gainPopupCorner = Mathf.Clamp(PlayerPrefs.GetInt(Key("gainPopupPos"), GainRightSide), 0, GainPopupCorners.Length - 1);
            muted = Get("muted", false);
            lockPortrait = Get("lockPortrait", true);
            masterVolume = GetF("masterVolume", 0.8f);
            musicVolume = GetF("musicVolume", 0.5f);
            sfxVolume = GetF("sfxVolume", 0.8f);
            menuBackground = PlayerPrefs.GetString(Key("menuBackground"), DefaultMenuBackground);
            Format.FullNumbers = fullNumbers;
        }

        public static void ResetAll()
        {
            foreach (var k in Keys) PlayerPrefs.DeleteKey(Key(k));
            PlayerPrefs.Save();
            Load();
            if (Changed != null) Changed();
        }

        static string Key(string k) { return "rovlem." + k; }
        static bool Get(string k, bool def) { return PlayerPrefs.GetInt(Key(k), def ? 1 : 0) == 1; }
        static float GetF(string k, float def) { return Mathf.Clamp01(PlayerPrefs.GetFloat(Key(k), def)); }
        static void Set(string k, bool v) { PlayerPrefs.SetInt(Key(k), v ? 1 : 0); PlayerPrefs.Save(); if (Changed != null) Changed(); }
        static void SetS(string k, string v) { PlayerPrefs.SetString(Key(k), v); PlayerPrefs.Save(); if (Changed != null) Changed(); }
        static void SetF(string k, float v) { PlayerPrefs.SetFloat(Key(k), v); PlayerPrefs.Save(); if (Changed != null) Changed(); }
    }
}
