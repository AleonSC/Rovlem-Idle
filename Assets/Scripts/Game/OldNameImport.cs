using System;
using System.IO;
using UnityEngine;

namespace Lemrov.Unity
{
    /// <summary>
    /// The game was called "Rovlem" by "DefaultCompany" before it became "Lemrov" by "Lemrov". On desktop,
    /// persistentDataPath is built from those names, so saves made before the rename sit in the old folder.
    /// Once, at startup, this copies them (saves and backups) into the new folder if it has no saves yet.
    /// The old folder is left as it is. Settings (PlayerPrefs) can't be carried over and start at defaults.
    /// </summary>
    public static class OldNameImport
    {
        const string OldCompany = "DefaultCompany", OldProduct = "Rovlem";
        const string Marker = "imported-from-rovlem.txt";
        static readonly string[] Folders = { "saves", "backups" };

        public static void Run()
        {
            if (Application.isMobilePlatform) return; // phones key the folder by bundle ID, which didn't change
            try
            {
                var newRoot = Application.persistentDataPath;
                if (string.IsNullOrEmpty(newRoot) || File.Exists(Path.Combine(newRoot, Marker))) return;
                var companyDir = Path.GetDirectoryName(newRoot);
                var baseDir = companyDir == null ? null : Path.GetDirectoryName(companyDir);
                if (baseDir == null) return;
                var oldRoot = Path.Combine(Path.Combine(baseDir, OldCompany), OldProduct);
                if (!Directory.Exists(Path.Combine(oldRoot, "saves"))) return;

                var newSaves = Path.Combine(newRoot, "saves");
                if (Directory.Exists(newSaves) && Directory.GetFiles(newSaves, "*", SearchOption.AllDirectories).Length > 0) return;

                foreach (var f in Folders) CopyDir(Path.Combine(oldRoot, f), Path.Combine(newRoot, f));
                Directory.CreateDirectory(newRoot);
                File.WriteAllText(Path.Combine(newRoot, Marker), "Copied from " + oldRoot + " on " + DateTime.UtcNow.ToString("u"));
                Debug.Log("[Save] Imported saves from the old folder " + oldRoot);
            }
            catch (Exception e) { Debug.LogError("[Save] Couldn't import saves from the old Rovlem folder: " + e.Message); }
        }

        static void CopyDir(string from, string to)
        {
            if (!Directory.Exists(from)) return;
            Directory.CreateDirectory(to);
            foreach (var file in Directory.GetFiles(from))
            {
                var dest = Path.Combine(to, Path.GetFileName(file));
                if (!File.Exists(dest)) File.Copy(file, dest);
            }
            foreach (var dir in Directory.GetDirectories(from)) CopyDir(dir, Path.Combine(to, Path.GetFileName(dir)));
        }
    }
}
