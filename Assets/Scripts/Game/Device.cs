using UnityEngine;

namespace Rovlem.Unity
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

        /// <summary>Phones stay upright unless the player turns off <see cref="Settings.LockPortrait"/>. Call at
        /// startup and when settings change.</summary>
        public static void ApplyOrientation()
        {
            if (!IsPhone) return;
            bool lockIt = Settings.LockPortrait;
            if (applied == lockIt) return;
            applied = lockIt;
            if (lockIt) { Screen.orientation = ScreenOrientation.Portrait; return; }
            Screen.autorotateToPortrait = true;
            Screen.autorotateToPortraitUpsideDown = false;
            Screen.autorotateToLandscapeLeft = true;
            Screen.autorotateToLandscapeRight = true;
            Screen.orientation = ScreenOrientation.AutoRotation;
        }
    }
}
