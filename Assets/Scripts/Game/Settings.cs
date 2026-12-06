using System;
using UnityEngine;
using Rovlem.Util;

namespace Rovlem.Unity
{
    /// <summary>
    /// Device settings (not per profile), kept in PlayerPrefs. Change them through the setters so
    /// <see cref="Changed"/> fires (the audio and number formatting listen).
    /// </summary>
    public static class Settings
    {
        public static event Action Changed;

        public static bool FullNumbers { get { return Get("fullNumbers", 0) == 1; } set { Set("fullNumbers", value ? 1 : 0); Format.FullNumbers = value; } }
        public static bool ConfirmSellAll { get { return Get("confirmSellAll", 1) == 1; } set { Set("confirmSellAll", value ? 1 : 0); } }
        public static bool LevelToasts { get { return Get("levelToasts", 1) == 1; } set { Set("levelToasts", value ? 1 : 0); } }
        public static bool QueueToasts { get { return Get("queueToasts", 1) == 1; } set { Set("queueToasts", value ? 1 : 0); } }
        public static bool Muted { get { return Get("muted", 0) == 1; } set { Set("muted", value ? 1 : 0); } }
        /// <summary>0..1</summary>
        public static float MasterVolume { get { return GetF("masterVolume", 0.8f); } set { SetF("masterVolume", value); } }
        public static float MusicVolume { get { return GetF("musicVolume", 0.5f); } set { SetF("musicVolume", value); } }
        public static float SfxVolume { get { return GetF("sfxVolume", 0.8f); } set { SetF("sfxVolume", value); } }

        /// <summary>Apply saved settings at startup.</summary>
        public static void Load() { Format.FullNumbers = FullNumbers; }

        public static void ResetAll()
        {
            foreach (var k in new[] { "fullNumbers", "confirmSellAll", "levelToasts", "queueToasts", "muted", "masterVolume", "musicVolume", "sfxVolume" })
                PlayerPrefs.DeleteKey(Key(k));
            PlayerPrefs.Save();
            Load();
            if (Changed != null) Changed();
        }

        static string Key(string k) { return "rovlem." + k; }
        static int Get(string k, int def) { return PlayerPrefs.GetInt(Key(k), def); }
        static float GetF(string k, float def) { return PlayerPrefs.GetFloat(Key(k), def); }
        static void Set(string k, int v) { PlayerPrefs.SetInt(Key(k), v); PlayerPrefs.Save(); if (Changed != null) Changed(); }
        static void SetF(string k, float v) { PlayerPrefs.SetFloat(Key(k), Mathf.Clamp01(v)); PlayerPrefs.Save(); if (Changed != null) Changed(); }
    }
}
