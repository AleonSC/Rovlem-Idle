#if UNITY_WEBGL && !UNITY_EDITOR
using System.Runtime.InteropServices;
#endif

namespace Rovlem.Unity
{
    /// <summary>
    /// In the browser build, writes the save files through to IndexedDB right after a save (Plugins/WebGL/SyncFs.jslib).
    /// Does nothing on other platforms.
    /// </summary>
    public static class WebSaveSync
    {
#if UNITY_WEBGL && !UNITY_EDITOR
        [DllImport("__Internal")] static extern void RovlemSyncFs();
        public static void Flush() { RovlemSyncFs(); }
#else
        public static void Flush() { }
#endif
    }
}
