using System;
using System.IO;
using UnityEngine;
#if UNITY_WEBGL && !UNITY_EDITOR
using System.Runtime.InteropServices;
#endif

namespace Rovlem.Unity
{
    /// <summary>
    /// Platform side of keeping saves safe (browser half: Plugins/WebGL/SyncFs.jslib). In the browser: writes saves
    /// through to IndexedDB right after each save, asks for persistent storage, saves when the page is hidden, lets
    /// only one tab write, and reaches the real clipboard and files (Unity's clipboard stays inside the page there).
    /// Elsewhere: the system clipboard, and save files written to a folder.
    /// </summary>
    public static class WebSaveSync
    {
        /// <summary>True in the browser build: files can be downloaded and picked.</summary>
        public static bool IsWeb
        {
#if UNITY_WEBGL && !UNITY_EDITOR
            get { return true; }
#else
            get { return false; }
#endif
        }

        /// <summary>Another tab already has the game open: this one must not save (its files are stale).</summary>
        public static bool OtherTabOpen { get; private set; }

        public const string OtherTabMessage = "Lemrov is already open in another tab or window. Close this one (or the other, then reload) so neither overwrites the other's progress.";

#if UNITY_WEBGL && !UNITY_EDITOR
        static Action onHidden;
        static Action<string> pending;

        delegate void VoidCallback();
        delegate void IntCallback(int value);
        delegate void TextCallback(string text);

        [DllImport("__Internal")] static extern void RovlemSyncFs();
        [DllImport("__Internal")] static extern void RovlemWebInit(VoidCallback onHidden, IntCallback onTab);
        [DllImport("__Internal")] static extern void RovlemCopyText(string text);
        [DllImport("__Internal")] static extern void RovlemDownloadText(string name, string text);
        [DllImport("__Internal")] static extern void RovlemPickTextFile(TextCallback cb);
        [DllImport("__Internal")] static extern void RovlemReadClipboard(TextCallback cb);

        [AOT.MonoPInvokeCallback(typeof(VoidCallback))]
        static void Hidden() { try { if (onHidden != null) onHidden(); } catch (Exception e) { Debug.LogException(e); } }

        [AOT.MonoPInvokeCallback(typeof(IntCallback))]
        static void Tab(int owner)
        {
            OtherTabOpen = owner == 0;
            if (OtherTabOpen) Debug.LogWarning("[Save] " + OtherTabMessage);
        }

        [AOT.MonoPInvokeCallback(typeof(TextCallback))]
        static void Text(string text)
        {
            var cb = pending;
            pending = null;
            try { if (cb != null) cb(text ?? ""); } catch (Exception e) { Debug.LogException(e); }
        }

        public static void Init(Action saveNow) { onHidden = saveNow; RovlemWebInit(Hidden, Tab); }
        public static void Flush() { RovlemSyncFs(); }
        public static void CopyText(string text) { RovlemCopyText(text); }
        public static string DownloadText(string fileName, string text) { RovlemDownloadText(fileName, text); return null; }
        public static void PickTextFile(Action<string> done) { pending = done; RovlemPickTextFile(Text); }
        public static void ReadClipboard(Action<string> done) { pending = done; RovlemReadClipboard(Text); }
#else
        /// <summary>Elsewhere OnApplicationPause/Focus/Quit already save, and one process owns its files.</summary>
        public static void Init(Action saveNow) { }
        public static void Flush() { }
        public static void CopyText(string text) { GUIUtility.systemCopyBuffer = text; }

        /// <summary>Writes the file to a "backups" folder next to the saves and opens the folder on desktop. Returns the path.</summary>
        public static string DownloadText(string fileName, string text)
        {
            var dir = Path.Combine(Application.persistentDataPath, "backups");
            Directory.CreateDirectory(dir);
            var path = Path.Combine(dir, fileName);
            File.WriteAllText(path, text);
            if (!Application.isMobilePlatform) Application.OpenURL("file://" + dir);
            return path;
        }

        /// <summary>Only in the browser (<see cref="IsWeb"/>).</summary>
        public static void PickTextFile(Action<string> done) { }
        public static void ReadClipboard(Action<string> done) { done(GUIUtility.systemCopyBuffer ?? ""); }
#endif
    }
}
