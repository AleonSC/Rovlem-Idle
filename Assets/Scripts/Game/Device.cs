using UnityEngine;

namespace Lemrov.Unity
{
    /// <summary>What kind of device the game runs on, and the phone orientation lock.</summary>
    public static class Device
    {
        /// <summary>Phone or tablet: no mouse pointer, so cursor cosmetics are hidden.</summary>
        public static bool TouchOnly { get { return SystemInfo.deviceType == DeviceType.Handheld; } }

        /// <summary>A handheld whose short side is under 4 inches (tablets are bigger). Unknown dpi counts as a phone.</summary>
        public static bool IsPhone
        {
            get
            {
                if (!TouchOnly) return false;
                if (Screen.dpi <= 0) return true;
                return Mathf.Min(Screen.width, Screen.height) / Screen.dpi < 4f;
            }
        }

        static bool? applied;

        /// <summary>Phones play in landscape (either way round). With <see cref="Settings.AllowPortrait"/> on they also
        /// turn upright when the phone does. Call at startup and when settings change.</summary>
        public static void ApplyOrientation()
        {
            if (!IsPhone) return;
            bool allow = Settings.AllowPortrait;
            if (applied == allow) return;
            applied = allow;
            Screen.autorotateToPortrait = allow;
            Screen.autorotateToPortraitUpsideDown = false;
            Screen.autorotateToLandscapeLeft = true;
            Screen.autorotateToLandscapeRight = true;
            // Leave portrait at once when it is no longer allowed; auto-rotation then follows the phone.
            if (!allow && Screen.width < Screen.height) Screen.orientation = ScreenOrientation.LandscapeLeft;
            Screen.orientation = ScreenOrientation.AutoRotation;
        }
    }
}
