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
        static bool fullNumbers, confirmSellAll, levelToasts, queueToasts, lootPopups, xpPopups, screenShake, rareMoments, sceneParticles, seeThroughPopups, muted, lockPortrait, gainTrayDocked, gainTrayMin;
        static float gainTrayX, gainTrayY;
        static float masterVolume, musicVolume, sfxVolume;
        static int gainPopupCorner;

        public static bool FullNumbers { get { return fullNumbers; } set { fullNumbers = value; Format.FullNumbers = value; Set("fullNumbers", value); } }
        public static bool ConfirmSellAll { get { return confirmSellAll; } set { confirmSellAll = value; Set("confirmSellAll", value); } }
        public static bool LevelToasts { get { return levelToasts; } set { levelToasts = value; Set("levelToasts", value); } }
        public static bool QueueToasts { get { return queueToasts; } set { queueToasts = value; Set("queueToasts", value); } }
        /// <summary>Toasts are faded and click-through instead of tap/swipe-to-dismiss.</summary>
        public static bool SeeThroughPopups { get { return seeThroughPopups; } set { seeThroughPopups = value; Set("seeThroughPopups", value); } }
        public static bool LootPopups { get { return lootPopups; } set { lootPopups = value; Set("lootPopups", value); } }
        /// <summary>"+7 xp" rising over a skill's scene on each action (on by default).</summary>
        public static bool XpPopups { get { return xpPopups; } set { xpPopups = value; Set("xpPopups", value); } }
        /// <summary>Critical hits shake the combat scene and freeze it for a moment (on by default).</summary>
        public static bool ScreenShake { get { return screenShake; } set { screenShake = value; Set("screenShake", value); } }
        /// <summary>Pets and wish orbs found live stop the screen (RareFindFx); off: a toast (on by default).</summary>
        public static bool RareMoments { get { return rareMoments; } set { rareMoments = value; Set("rareMoments", value); } }
        /// <summary>Chips, sparks, droplets and dust in skill scenes (SceneParticles; on by default).</summary>
        public static bool SceneParticles { get { return sceneParticles; } set { sceneParticles = value; Set("sceneParticles", value); } }
        /// <summary>Portrait only (landscape uses the Gains tray). Corner for item pop-ups (default 4): 0 bottom left, 1 bottom right, 2 top left, 3 top right.</summary>
        public static int GainPopupCorner { get { return gainPopupCorner; } set { gainPopupCorner = Mathf.Clamp(value, 0, GainPopupCorners.Length - 1); PlayerPrefs.SetInt(Key("gainPopupPos"), gainPopupCorner); PlayerPrefs.Save(); if (Changed != null) Changed(); } }
        public static readonly string[] GainPopupCorners = { "Bottom left", "Bottom right", "Top left", "Top right", "Right side" };
        /// <summary>The default: bottom of the right-hand column (in the shop, the lane under the Buy card).</summary>
        public const int GainRightSide = 4;
        /// <summary>Landscape: the item pop-ups' Gains tray sits at the bottom of the sidebar (on by default). Off: it floats
        /// where the player dragged it (<see cref="GainTrayX"/>, <see cref="GainTrayY"/>) and the sidebar is full height.</summary>
        public static bool GainTrayDocked { get { return gainTrayDocked; } set { gainTrayDocked = value; Set("gainTrayDocked", value); } }
        /// <summary>The Gains tray shows only the newest pop-up.</summary>
        public static bool GainTrayMin { get { return gainTrayMin; } set { gainTrayMin = value; Set("gainTrayMin", value); } }
        /// <summary>Where the floating Gains tray sits, 0..1 of the free room across and down (so it stays on screen).</summary>
        public static float GainTrayX { get { return gainTrayX; } set { gainTrayX = Mathf.Clamp01(value); SetF("gainTrayX", gainTrayX); } }
        public static float GainTrayY { get { return gainTrayY; } set { gainTrayY = Mathf.Clamp01(value); SetF("gainTrayY", gainTrayY); } }
        /// <summary>Phones only: keep the game in portrait (on by default).</summary>
        public static bool LockPortrait { get { return lockPortrait; } set { lockPortrait = value; Set("lockPortrait", value); } }
        public static bool Muted { get { return muted; } set { muted = value; Set("muted", value); } }
        /// <summary>0..1</summary>
        public static float MasterVolume { get { return masterVolume; } set { masterVolume = Mathf.Clamp01(value); SetF("masterVolume", masterVolume); } }
        public static float MusicVolume { get { return musicVolume; } set { musicVolume = Mathf.Clamp01(value); SetF("musicVolume", musicVolume); } }
        public static float SfxVolume { get { return sfxVolume; } set { sfxVolume = Mathf.Clamp01(value); SetF("sfxVolume", sfxVolume); } }

        /// <summary>
        /// Folding sections (skill node groups, About and Needs boxes), by a stable key such as "fold.smithing/Bronze".
        /// <paramref name="defaultOpen"/> until the player toggles one; their choice is kept from then on, per profile
        /// (see <see cref="UseProfile"/>), so a new profile starts with every section at its default.
        /// </summary>
        public static bool IsOpen(string key, bool defaultOpen = false)
        {
            if (foldProfile == null) return Get(key, defaultOpen);
            string scoped = foldProfile + "/" + key;
            if (PlayerPrefs.HasKey(Key(scoped))) return Get(scoped, defaultOpen);
            // Profiles from before folds were per profile keep the device-wide choices they had.
            return foldLegacy ? Get(key, defaultOpen) : defaultOpen;
        }
        public static void SetOpen(string key, bool open)
        {
            PlayerPrefs.SetInt(Key(foldProfile == null ? key : foldProfile + "/" + key), open ? 1 : 0);
            PlayerPrefs.Save();
        }

        static string foldProfile;
        static bool foldLegacy;
        static string FreshKey(string profileId) { return Key("foldsFresh." + profileId); }

        /// <summary>A newly created profile: its folds start at their defaults (no device-wide fallback).</summary>
        public static void MarkNewProfile(string profileId) { PlayerPrefs.SetInt(FreshKey(profileId), 1); PlayerPrefs.Save(); }
        /// <summary>Fold state is read and saved for this profile from now on.</summary>
        public static void UseProfile(string profileId)
        {
            foldProfile = "fold@" + profileId;
            foldLegacy = !PlayerPrefs.HasKey(FreshKey(profileId));
        }
        public static void ForgetProfile(string profileId) { PlayerPrefs.DeleteKey(FreshKey(profileId)); PlayerPrefs.Save(); }

        static readonly string[] Keys = { "fullNumbers", "confirmSellAll", "levelToasts", "queueToasts", "lootPopups", "xpPopups", "screenShake", "rareMoments", "sceneParticles", "seeThroughPopups", "gainPopupPos", "gainTrayDocked", "gainTrayMin", "gainTrayX", "gainTrayY", "muted", "lockPortrait", "masterVolume", "musicVolume", "sfxVolume" };

        /// <summary>Read saved settings (startup and after a reset).</summary>
        public static void Load()
        {
            fullNumbers = Get("fullNumbers", false);
            confirmSellAll = Get("confirmSellAll", true);
            levelToasts = Get("levelToasts", true);
            queueToasts = Get("queueToasts", true);
            xpPopups = Get("xpPopups", true);
            screenShake = Get("screenShake", true);
            rareMoments = Get("rareMoments", true);
            sceneParticles = Get("sceneParticles", true);
            lootPopups = Get("lootPopups", true);
            seeThroughPopups = Get("seeThroughPopups", false);
            // "gainPopupPos" replaced "gainPopupCorner" so every player moves to the Right side default once.
            PlayerPrefs.DeleteKey(Key("gainPopupCorner"));
            gainPopupCorner = Mathf.Clamp(PlayerPrefs.GetInt(Key("gainPopupPos"), GainRightSide), 0, GainPopupCorners.Length - 1);
            gainTrayDocked = Get("gainTrayDocked", true);
            gainTrayMin = Get("gainTrayMin", false);
            gainTrayX = GetF("gainTrayX", 0.2f);
            gainTrayY = GetF("gainTrayY", 1f);
            muted = Get("muted", false);
            lockPortrait = Get("lockPortrait", true);
            masterVolume = GetF("masterVolume", 0.8f);
            musicVolume = GetF("musicVolume", 0.5f);
            sfxVolume = GetF("sfxVolume", 0.8f);
            PlayerPrefs.DeleteKey(Key("menuBackground")); // the title-screen background picker is gone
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
        static void SetF(string k, float v) { PlayerPrefs.SetFloat(Key(k), v); PlayerPrefs.Save(); if (Changed != null) Changed(); }
    }
}
