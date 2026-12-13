using System.IO;
using UnityEngine;

namespace Rovlem.Unity
{
    /// <summary>Getting a save off the device and back: the system clipboard, and save files written to a folder.</summary>
    public static class SaveFiles
    {
        public static void CopyText(string text) { GUIUtility.systemCopyBuffer = text; }
        public static string ReadClipboard() { return GUIUtility.systemCopyBuffer ?? ""; }

        /// <summary>Writes the file to a "backups" folder next to the saves and opens the folder on desktop. Returns the path.</summary>
        public static string Write(string fileName, string text)
        {
            var dir = Path.Combine(Application.persistentDataPath, "backups");
            Directory.CreateDirectory(dir);
            var path = Path.Combine(dir, fileName);
            File.WriteAllText(path, text);
            if (!Application.isMobilePlatform) Application.OpenURL("file://" + dir);
            return path;
        }
    }
}
