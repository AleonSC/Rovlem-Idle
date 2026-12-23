using System;
using System.IO;
using UnityEngine;
#if (UNITY_IOS || UNITY_STANDALONE_WIN) && !UNITY_EDITOR
using System.Runtime.InteropServices;
#endif

namespace Lemrov.Unity
{
    /// <summary>
    /// Getting a save off the device and back: the system clipboard, and save files. Desktop writes to a "backups"
    /// folder and opens it; phones hand the file to the system (Android's "save to" screen, iOS's share sheet), since
    /// the app's own folder goes when the app does. Opening a file uses the system's file screen: Android and iOS
    /// (Assets/Plugins), Windows, and the editor.
    /// </summary>
    public static class SaveFiles
    {
        public enum Outcome { Done, Cancelled, Failed }

        /// <summary>The object and method the phone plugins answer to (<see cref="GameRunner.OnFilePicker"/>).</summary>
        public const string Receiver = "Lemrov";
        /// <summary>Far more than any save.</summary>
        const long MaxBytes = 32L * 1024 * 1024;

        public static void CopyText(string text) { GUIUtility.systemCopyBuffer = text; }
        public static string ReadClipboard() { return GUIUtility.systemCopyBuffer ?? ""; }

        /// <summary>This build hands save files to the phone (else they go to the backups folder).</summary>
        public static bool ToPhone
        {
            get
            {
#if (UNITY_ANDROID || UNITY_IOS) && !UNITY_EDITOR
                return true;
#else
                return false;
#endif
            }
        }

        /// <summary>iOS: the share sheet, so the button says Share.</summary>
        public static bool Shares
        {
            get
            {
#if UNITY_IOS && !UNITY_EDITOR
                return true;
#else
                return false;
#endif
            }
        }

        /// <summary>This build can ask for a file (<see cref="Open"/>).</summary>
        public static bool CanOpen
        {
            get
            {
#if UNITY_EDITOR || UNITY_ANDROID || UNITY_IOS || UNITY_STANDALONE_WIN
                return true;
#else
                return false;
#endif
            }
        }

        static Action<Outcome, string> waiting;
        static string openPath;

        /// <summary>Saves <paramref name="text"/> as a file. <paramref name="done"/> gets the outcome and the path
        /// written (desktop) or why it failed.</summary>
        public static void Save(string fileName, string text, Action<Outcome, string> done)
        {
            try
            {
                if (!ToPhone) { done(Outcome.Done, Write(fileName, text)); return; }
                var path = Path.Combine(Application.temporaryCachePath, fileName);
                File.WriteAllText(path, text);
                openPath = null;
                waiting = done;
                PhoneSave(path, fileName);
            }
            catch (Exception e) { waiting = null; done(Outcome.Failed, e.Message); }
        }

        /// <summary>Asks for a file. <paramref name="done"/> gets its text, or why it failed.</summary>
        public static void Open(Action<Outcome, string> done)
        {
            try
            {
#if UNITY_EDITOR
                Read(UnityEditor.EditorUtility.OpenFilePanel("Choose a save file", BackupsFolder(), ""), done);
#elif UNITY_ANDROID || UNITY_IOS
                openPath = Path.Combine(Application.temporaryCachePath, "import.txt");
                if (File.Exists(openPath)) File.Delete(openPath);
                waiting = done;
                PhoneOpen(openPath);
#elif UNITY_STANDALONE_WIN
                Read(WindowsOpen(), done);
#else
                done(Outcome.Failed, "This device can't choose files. Paste a save code instead.");
#endif
            }
            catch (Exception e) { waiting = null; done(Outcome.Failed, e.Message); }
        }

        /// <summary>The phone's answer: "ok", "cancel" or "error: why".</summary>
        public static void Answer(string message)
        {
            var done = waiting;
            waiting = null;
            if (done == null) return;
            if (message == "cancel") { done(Outcome.Cancelled, null); return; }
            if (message != "ok") { done(Outcome.Failed, (message ?? "").Replace("error: ", "")); return; }
            if (openPath == null) { done(Outcome.Done, null); return; }
            try { Read(openPath, done); }
            catch (Exception e) { done(Outcome.Failed, e.Message); }
        }

        static void Read(string path, Action<Outcome, string> done)
        {
            if (string.IsNullOrEmpty(path)) { done(Outcome.Cancelled, null); return; }
            if (new FileInfo(path).Length > MaxBytes) { done(Outcome.Failed, "That file is too big to be a save."); return; }
            done(Outcome.Done, File.ReadAllText(path));
        }

        static string BackupsFolder()
        {
            var dir = Path.Combine(Application.persistentDataPath, "backups");
            Directory.CreateDirectory(dir);
            return dir;
        }

        /// <summary>Writes the file to a "backups" folder next to the saves and opens the folder. Returns the path.</summary>
        static string Write(string fileName, string text)
        {
            var dir = BackupsFolder();
            var path = Path.Combine(dir, fileName);
            File.WriteAllText(path, text);
            if (!Application.isMobilePlatform) Application.OpenURL("file://" + dir);
            return path;
        }

#if UNITY_ANDROID && !UNITY_EDITOR
        // Assets/Plugins/Android/SaveFilePicker.java
        static void PhoneSave(string path, string name) { Picker("save", path, name); }
        static void PhoneOpen(string path) { Picker("open", path); }

        static void Picker(string method, params object[] args)
        {
            using (var player = new AndroidJavaClass("com.unity3d.player.UnityPlayer"))
            using (var activity = player.GetStatic<AndroidJavaObject>("currentActivity"))
            using (var picker = new AndroidJavaClass("com.lemrov.files.SaveFilePicker"))
            {
                var all = new object[args.Length + 1];
                all[0] = activity;
                args.CopyTo(all, 1);
                picker.CallStatic(method, all);
            }
        }
#elif UNITY_IOS && !UNITY_EDITOR
        // Assets/Plugins/iOS/SaveFilePicker.mm
        [DllImport("__Internal")] static extern void LemrovShareFile(string path);
        [DllImport("__Internal")] static extern void LemrovOpenFile(string path);
        static void PhoneSave(string path, string name) { LemrovShareFile(path); }
        static void PhoneOpen(string path) { LemrovOpenFile(path); }
#else
        static void PhoneSave(string path, string name) { throw new NotSupportedException("Not a phone"); }
#endif

#if UNITY_STANDALONE_WIN && !UNITY_EDITOR
        /// <summary>Windows' OPENFILENAME (commdlg.h).</summary>
        [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Unicode)]
        sealed class OpenFileName
        {
            public int structSize;
            public IntPtr owner = IntPtr.Zero, instance = IntPtr.Zero;
            public string filter;
            public IntPtr customFilter = IntPtr.Zero;
            public int maxCustFilter, filterIndex;
            public IntPtr file = IntPtr.Zero;
            public int maxFile;
            public IntPtr fileTitle = IntPtr.Zero;
            public int maxFileTitle;
            public string initialDir, title;
            public int flags;
            public short fileOffset, fileExtension;
            public string defExt;
            public IntPtr custData = IntPtr.Zero, hook = IntPtr.Zero, templateName = IntPtr.Zero, reservedPtr = IntPtr.Zero;
            public int reservedInt, flagsEx;
        }

        [DllImport("comdlg32.dll", CharSet = CharSet.Unicode, EntryPoint = "GetOpenFileNameW")]
        static extern bool GetOpenFileName([In, Out] OpenFileName ofn);
        [DllImport("user32.dll")] static extern IntPtr GetActiveWindow();

        /// <summary>Windows' file dialog. The chosen path, or null if it was closed.</summary>
        static string WindowsOpen()
        {
            const int chars = 4096, mustExist = 0x1000 | 0x800, keepFolder = 0x8, explorer = 0x80000;
            var buffer = Marshal.AllocHGlobal(chars * 2);
            try
            {
                Marshal.WriteInt16(buffer, 0, 0); // no file suggested
                var ofn = new OpenFileName
                {
                    owner = GetActiveWindow(),
                    filter = "Save files (*.txt, *.json)\0*.txt;*.json\0All files\0*.*\0\0",
                    file = buffer,
                    maxFile = chars,
                    initialDir = BackupsFolder().Replace('/', '\\'),
                    title = "Choose a save file",
                    flags = mustExist | keepFolder | explorer
                };
                ofn.structSize = Marshal.SizeOf(ofn);
                return GetOpenFileName(ofn) ? Marshal.PtrToStringUni(buffer) : null;
            }
            finally { Marshal.FreeHGlobal(buffer); }
        }
#endif
    }
}
