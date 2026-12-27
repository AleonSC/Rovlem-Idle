using System;
using System.Collections.Generic;
using UnityEngine;
using Lemrov.Util;

namespace Lemrov.Unity
{
    /// <summary>
    /// Device settings (not per profile), kept in PlayerPrefs. Change them through the setters so
    /// <see cref="Changed"/> fires (the audio listens; number formatting follows <see cref="Format.Version"/>).
    /// </summary>
    public static class Settings
    {
        public static event Action Changed;

        // Read from PlayerPrefs once (Load) and kept in memory: audio and UI read these every frame.
        static bool tips, fullNumbers, confirmSellAll, levelToasts, queueToasts, lootPopups, xpPopups, screenShake, rareMoments, sceneParticles, levelTiers, skillBackdrops, livingBackdrops, seeThroughPopups, muted, allowPortrait, gainTrayDocked, gainTrayMin, showFeedback, proficiencyToasts, dailyToasts, areaToasts, reduceMotion, batterySaver;
        static float gainTrayX, gainTrayY;
        static float magnifierX, magnifierY, magnifierW, magnifierH, magnifierZoom;
        static float masterVolume, musicVolume, sfxVolume;
        static int gainPopupCorner, dayNight, textSize, skillBar;

        public static bool FullNumbers { get { return fullNumbers; } set { fullNumbers = value; Format.FullNumbers = value; Set("fullNumbers", value); } }
        public static bool ConfirmSellAll { get { return confirmSellAll; } set { confirmSellAll = value; Set("confirmSellAll", value); } }
        /// <summary>One-time tips the first time a system shows up (Tips.cs; on by default).</summary>
        public static bool Tips { get { return tips; } set { tips = value; Set("tips", value); } }
        public static bool LevelToasts { get { return levelToasts; } set { levelToasts = value; Set("levelToasts", value); } }
        public static bool QueueToasts { get { return queueToasts; } set { queueToasts = value; Set("queueToasts", value); } }
        /// <summary>Proficiency level-ups (toasts, and the milestone banner over the scene). New abilities always show.</summary>
        public static bool ProficiencyToasts { get { return proficiencyToasts; } set { proficiencyToasts = value; Set("proficiencyToasts", value); } }
        /// <summary>New daily tasks, and one being done (the badge shows them either way).</summary>
        public static bool DailyToasts { get { return dailyToasts; } set { dailyToasts = value; Set("dailyToasts", value); } }
        /// <summary>A combat area opening.</summary>
        public static bool AreaToasts { get { return areaToasts; } set { areaToasts = value; Set("areaToasts", value); } }
        /// <summary>Toasts are faded and click-through instead of tap/swipe-to-dismiss.</summary>
        public static bool SeeThroughPopups { get { return seeThroughPopups; } set { seeThroughPopups = value; Set("seeThroughPopups", value); } }
        /// <summary>The Feedback button by Settings (only in builds with a webhook, <see cref="Feedback.Available"/>; on by default).</summary>
        public static bool ShowFeedback { get { return showFeedback; } set { showFeedback = value; Set("showFeedback", value); } }
        public static bool LootPopups { get { return lootPopups; } set { lootPopups = value; Set("lootPopups", value); } }
        /// <summary>"+7 xp" rising over a skill's scene on each action (on by default).</summary>
        public static bool XpPopups { get { return xpPopups; } set { xpPopups = value; Set("xpPopups", value); } }
        /// <summary>The player's Screen shake switch (on by default). Scenes ask <see cref="ScreenShake"/>.</summary>
        public static bool ShakeChoice { get { return screenShake; } set { screenShake = value; Set("screenShake", value); } }
        /// <summary>Critical hits shake the combat scene and freeze it for a moment: on, and not held off by <see cref="ReduceMotion"/>.</summary>
        public static bool ScreenShake { get { return screenShake && !reduceMotion; } }
        /// <summary>No shake, no living light, and things that slide (the keep doors, folds, Sailing's scenes, the title's
        /// drift) change in place (off by default).</summary>
        public static bool ReduceMotion { get { return reduceMotion; } set { reduceMotion = value; Set("reduceMotion", value); } }
        /// <summary>Phones: 30 frames a second instead of 60 (<see cref="Device.ApplyFrameRate"/>; off by default).</summary>
        public static bool BatterySaver { get { return batterySaver; } set { batterySaver = value; Set("batterySaver", value); } }
        /// <summary>An index into <see cref="UiScale.Names"/>: Small, Normal (default), Large.</summary>
        public static int TextSize { get { return textSize; } set { textSize = Mathf.Clamp(value, 0, UiScale.Names.Length - 1); PlayerPrefs.SetInt(Key("textSize"), textSize); PlayerPrefs.Save(); if (Changed != null) Changed(); } }
        /// <summary>Landscape: the side the skill bar sits on, an index into <see cref="SkillBarSides"/> (GameScreen.Bar follows it).</summary>
        public static int SkillBar { get { return skillBar; } set { skillBar = Mathf.Clamp(value, 0, SkillBarSides.Length - 1); PlayerPrefs.SetInt(Key("skillBar"), skillBar); PlayerPrefs.Save(); if (Changed != null) Changed(); } }
        public const int BarLeft = 0, BarRight = 1, BarBottom = 2;
        public static readonly string[] SkillBarSides = { "Left", "Right", "Bottom" };
        /// <summary>Pets and wish orbs found live stop the screen (RareFindFx); off: a toast (on by default).</summary>
        public static bool RareMoments { get { return rareMoments; } set { rareMoments = value; Set("rareMoments", value); } }
        /// <summary>Chips, sparks, droplets and dust in skill scenes (SceneParticles; on by default).</summary>
        public static bool SceneParticles { get { return sceneParticles; } set { sceneParticles = value; Set("sceneParticles", value); } }
        /// <summary>Skill pages dress up by level (LevelTier: iron, bronze at 40, gold at 80; on by default). Off: always plain.</summary>
        public static bool LevelTiers { get { return levelTiers; } set { levelTiers = value; Set("levelTiers", value); } }
        /// <summary>A themed scene behind each skill's node list, with see-through cards (on by default). Off: a plain panel.</summary>
        public static bool SkillBackdrops { get { return skillBackdrops; } set { skillBackdrops = value; Set("skillBackdrops", value); } }
        /// <summary>The player's Living light switch (off by default). Scenes ask <see cref="LivingBackdrops"/>.</summary>
        public static bool LivingChoice { get { return livingBackdrops; } set { livingBackdrops = value; Set("livingBackdrops", value); } }
        /// <summary>"Living light" backdrops: the whole scene lit and moving (SkillPanel, Art/LivingBackdrops) instead of the
        /// usual still one. Part of the backdrops, so off with <see cref="SkillBackdrops"/>, and with <see cref="ReduceMotion"/>.</summary>
        public static bool LivingBackdrops { get { return livingBackdrops && skillBackdrops && !reduceMotion; } }

        public static readonly string[] Presets = { "Low", "Normal", "Full" };
        /// <summary>The scene preset (<see cref="Presets"/>) the switches match now, or -1 for a mix of the player's own.
        /// Low: no scenes. Normal: the defaults. Full: living light too. Setting one flips the switches; Real clock or
        /// Game cycle is kept.</summary>
        public static int Preset
        {
            get
            {
                bool day = dayNight != DayNightOff;
                if (!skillBackdrops && !livingBackdrops && !sceneParticles && !day) return 0;
                if (skillBackdrops && sceneParticles && day) return livingBackdrops ? 2 : 1;
                return -1;
            }
            set
            {
                bool scenes = value > 0;
                SkillBackdrops = scenes;
                LivingChoice = value == 2;
                SceneParticles = scenes;
                if (!scenes) DayNight = DayNightOff;
                else if (dayNight == DayNightOff) DayNight = DayNightRealClock;
            }
        }
        /// <summary>Portrait only (landscape uses the Gains tray). Corner for item pop-ups (default 4): 0 bottom left, 1 bottom right, 2 top left, 3 top right.</summary>
        public static int GainPopupCorner { get { return gainPopupCorner; } set { gainPopupCorner = Mathf.Clamp(value, 0, GainPopupCorners.Length - 1); PlayerPrefs.SetInt(Key("gainPopupPos"), gainPopupCorner); PlayerPrefs.Save(); if (Changed != null) Changed(); } }
        /// <summary>Day and night on the work scenes (DayNight): 0 the device's clock (default), 1 a game day of 24 minutes, 2 off (always as drawn).</summary>
        public static int DayNight { get { return dayNight; } set { dayNight = Mathf.Clamp(value, 0, DayNightModes.Length - 1); PlayerPrefs.SetInt(Key("dayNight"), dayNight); PlayerPrefs.Save(); if (Changed != null) Changed(); } }
        public const int DayNightRealClock = 0, DayNightGameCycle = 1, DayNightOff = 2;
        public static readonly string[] DayNightModes = { "Real clock", "Game cycle", "Off" };
        public static readonly string[] GainPopupCorners = { "Bottom left", "Bottom right", "Top left", "Top right" };
        /// <summary>The default: bottom of the right-hand column (in the shop, the lane under the Buy card).</summary>
        /// <summary>Landscape: the item pop-ups' Gains tray sits in the skill bar (on by default). Off: it floats
        /// where the player dragged it (<see cref="GainTrayX"/>, <see cref="GainTrayY"/>) and the bar's list gets the room.</summary>
        public static bool GainTrayDocked { get { return gainTrayDocked; } set { gainTrayDocked = value; Set("gainTrayDocked", value); } }
        /// <summary>The Gains tray shows only the newest pop-up.</summary>
        public static bool GainTrayMin { get { return gainTrayMin; } set { gainTrayMin = value; Set("gainTrayMin", value); } }
        /// <summary>Where the floating Gains tray sits, 0..1 of the free room across and down (so it stays on screen).</summary>
        public static float GainTrayX { get { return gainTrayX; } set { gainTrayX = Mathf.Clamp01(value); SetF("gainTrayX", gainTrayX); } }
        public static float GainTrayY { get { return gainTrayY; } set { gainTrayY = Mathf.Clamp01(value); SetF("gainTrayY", gainTrayY); } }
        /// <summary>The magnifier box (phones): where it sits, 0..1 of the free room across and down, and its size as a
        /// share of the screen (0 = the default size).</summary>
        public static float MagnifierX { get { return magnifierX; } set { magnifierX = Mathf.Clamp01(value); SetF("magnifierX", magnifierX); } }
        public static float MagnifierY { get { return magnifierY; } set { magnifierY = Mathf.Clamp01(value); SetF("magnifierY", magnifierY); } }
        public static float MagnifierW { get { return magnifierW; } set { magnifierW = Mathf.Clamp01(value); SetF("magnifierW", magnifierW); } }
        public static float MagnifierH { get { return magnifierH; } set { magnifierH = Mathf.Clamp01(value); SetF("magnifierH", magnifierH); } }
        /// <summary>The magnifier's zoom step, 0..1 from the lowest to the highest.</summary>
        public static float MagnifierZoom { get { return magnifierZoom; } set { magnifierZoom = Mathf.Clamp01(value); SetF("magnifierZoom", magnifierZoom); } }
        /// <summary>Phones only: off (default) keeps the game in landscape; on lets it turn to portrait with the phone.</summary>
        public static bool AllowPortrait { get { return allowPortrait; } set { allowPortrait = value; Set("allowPortrait", value); } }
        public static bool Muted { get { return muted; } set { muted = value; Set("muted", value); } }
        /// <summary>0..1</summary>
        public static float MasterVolume { get { return masterVolume; } set { masterVolume = Mathf.Clamp01(value); SetF("masterVolume", masterVolume); } }
        public static float MusicVolume { get { return musicVolume; } set { musicVolume = Mathf.Clamp01(value); SetF("musicVolume", musicVolume); } }
        public static float SfxVolume { get { return sfxVolume; } set { sfxVolume = Mathf.Clamp01(value); SetF("sfxVolume", sfxVolume); } }

        /// <summary>
        /// Folding sections (node cards, About and Needs boxes, the farm field), by a stable key.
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
            SetOpenUnsaved(key, open);
            PlayerPrefs.Save();
        }

        /// <summary><see cref="SetOpen"/> without writing to disk: for folding many at once, then <see cref="SaveFolds"/>.</summary>
        public static void SetOpenUnsaved(string key, bool open)
        {
            PlayerPrefs.SetInt(Key(foldProfile == null ? key : foldProfile + "/" + key), open ? 1 : 0);
        }

        /// <summary>Writes fold states set with <see cref="SetOpenUnsaved"/>.</summary>
        public static void SaveFolds() { PlayerPrefs.Save(); }

        /// <summary>The group of nodes left open on a skill's page (SkillPanel.Groups.cs), per profile: "" for none, null before
        /// the player has picked one.</summary>
        public static string OpenGroup(string skillId)
        {
            string key = OpenGroupKey(skillId);
            return PlayerPrefs.HasKey(key) ? PlayerPrefs.GetString(key, "") : null;
        }
        public static void SetOpenGroup(string skillId, string group)
        {
            PlayerPrefs.SetString(OpenGroupKey(skillId), group);
            PlayerPrefs.Save();
        }
        static string OpenGroupKey(string skillId) { return Key((foldProfile == null ? "" : foldProfile + "/") + "openGroup." + skillId); }

        /// <summary>Skills whose node list the eye hid to show the scene. Never saved: every list is back after a restart or
        /// on entering a profile (<see cref="UseProfile"/>), so nobody comes back to an empty page.</summary>
        static readonly HashSet<string> hiddenNodeLists = new HashSet<string>();
        public static bool NodeListHidden(string skillId) { return hiddenNodeLists.Contains(skillId); }
        public static void SetNodeListHidden(string skillId, bool hidden)
        {
            if (hidden) hiddenNodeLists.Add(skillId);
            else hiddenNodeLists.Remove(skillId);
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
            hiddenNodeLists.Clear();
        }
        public static void ForgetProfile(string profileId) { PlayerPrefs.DeleteKey(FreshKey(profileId)); PlayerPrefs.Save(); }

        static readonly string[] Keys = { "tips", "fullNumbers", "confirmSellAll", "levelToasts", "queueToasts", "lootPopups", "xpPopups", "screenShake", "rareMoments", "sceneParticles", "levelTiers", "skillBackdrops", "livingBackdrops", "dayNight", "seeThroughPopups", "gainPopupPos", "gainTrayDocked", "gainTrayMin", "gainTrayX", "gainTrayY", "magnifierX", "magnifierY", "magnifierW", "magnifierH", "magnifierZoom", "muted", "allowPortrait", "showFeedback", "proficiencyToasts", "dailyToasts", "areaToasts", "reduceMotion", "batterySaver", "textSize", "skillBar", "masterVolume", "musicVolume", "sfxVolume" };

        /// <summary>Read saved settings (startup and after a reset).</summary>
        public static void Load()
        {
            fullNumbers = Get("fullNumbers", false);
            confirmSellAll = Get("confirmSellAll", true);
            levelToasts = Get("levelToasts", true);
            queueToasts = Get("queueToasts", true);
            proficiencyToasts = Get("proficiencyToasts", true);
            dailyToasts = Get("dailyToasts", true);
            areaToasts = Get("areaToasts", true);
            reduceMotion = Get("reduceMotion", false);
            batterySaver = Get("batterySaver", false);
            textSize = Mathf.Clamp(PlayerPrefs.GetInt(Key("textSize"), UiScale.Normal), 0, UiScale.Names.Length - 1);
            skillBar = Mathf.Clamp(PlayerPrefs.GetInt(Key("skillBar"), BarLeft), 0, SkillBarSides.Length - 1);
            xpPopups = Get("xpPopups", true);
            screenShake = Get("screenShake", true);
            rareMoments = Get("rareMoments", true);
            tips = Get("tips", true);
            sceneParticles = Get("sceneParticles", true);
            levelTiers = Get("levelTiers", true);
            skillBackdrops = Get("skillBackdrops", true);
            livingBackdrops = Get("livingBackdrops", false);
            dayNight = Mathf.Clamp(PlayerPrefs.GetInt(Key("dayNight"), DayNightRealClock), 0, DayNightModes.Length - 1);
            lootPopups = Get("lootPopups", true);
            seeThroughPopups = Get("seeThroughPopups", false);
            PlayerPrefs.DeleteKey(Key("gainPopupCorner")); // old key
            int pos = PlayerPrefs.GetInt(Key("gainPopupPos"), 1);
            gainPopupCorner = pos < 0 || pos >= GainPopupCorners.Length ? 1 : pos; // the removed "Right side" (4) → Bottom right
            gainTrayDocked = Get("gainTrayDocked", true);
            gainTrayMin = Get("gainTrayMin", false);
            gainTrayX = GetF("gainTrayX", 0.2f);
            magnifierX = GetF("magnifierX", 0.5f);
            magnifierY = GetF("magnifierY", 0.3f);
            magnifierW = GetF("magnifierW", 0f);
            magnifierH = GetF("magnifierH", 0f);
            magnifierZoom = GetF("magnifierZoom", 1f / 3f);
            gainTrayY = GetF("gainTrayY", 1f);
            muted = Get("muted", false);
            allowPortrait = Get("allowPortrait", false);
            showFeedback = Get("showFeedback", true);
            PlayerPrefs.DeleteKey(Key("lockPortrait")); // replaced by allowPortrait (landscape is now the default)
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

        // Storage key from the game's old name (Rovlem); kept so existing device settings survive the rename.
        static string Key(string k) { return "rovlem." + k; }
        static bool Get(string k, bool def) { return PlayerPrefs.GetInt(Key(k), def ? 1 : 0) == 1; }
        static float GetF(string k, float def) { return Mathf.Clamp01(PlayerPrefs.GetFloat(Key(k), def)); }
        static void Set(string k, bool v) { PlayerPrefs.SetInt(Key(k), v ? 1 : 0); PlayerPrefs.Save(); if (Changed != null) Changed(); }
        static void SetF(string k, float v) { PlayerPrefs.SetFloat(Key(k), v); PlayerPrefs.Save(); if (Changed != null) Changed(); }
    }
}
