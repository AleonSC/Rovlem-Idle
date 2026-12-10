using System;
using System.Collections.Generic;
using System.IO;

namespace Rovlem.Save
{
    /// <summary>Where save text lives. Files on device today; cloud saves can implement this later.</summary>
    public interface ISaveStorage
    {
        bool Exists(string key);
        /// <summary>Null when missing.</summary>
        string Read(string key);
        /// <summary>The previous good copy kept by the last Write (null if none).</summary>
        string ReadBackup(string key);
        void Write(string key, string text);
        /// <summary>Moves the main copy aside (never rotated or deleted) so a bad save can't overwrite the backup.</summary>
        void Quarantine(string key);
        void Delete(string key);
        IEnumerable<string> Keys();
    }

    /// <summary>
    /// One .json file per key. Writes go to a temp file (flushed to disk) that atomically replaces
    /// the main file, keeping the old one as .bak. A key with only a .bak left still counts as
    /// existing, so a crash at any point never hides a profile.
    /// </summary>
    public sealed class FileSaveStorage : ISaveStorage
    {
        public readonly string Root;

        public FileSaveStorage(string root)
        {
            Root = root;
            Directory.CreateDirectory(root);
        }

        string PathOf(string key) { return Path.Combine(Root, key + ".json"); }

        public bool Exists(string key) { var p = PathOf(key); return File.Exists(p) || File.Exists(p + ".bak"); }

        public string Read(string key)
        {
            var p = PathOf(key);
            return File.Exists(p) ? File.ReadAllText(p) : null;
        }

        public string ReadBackup(string key)
        {
            var p = PathOf(key) + ".bak";
            return File.Exists(p) ? File.ReadAllText(p) : null;
        }

        public void Write(string key, string text)
        {
            string path = PathOf(key), tmp = path + ".tmp", bak = path + ".bak";
            var bytes = new System.Text.UTF8Encoding(false).GetBytes(text);
            using (var f = new FileStream(tmp, FileMode.Create, FileAccess.Write, FileShare.None))
            {
                f.Write(bytes, 0, bytes.Length);
                f.Flush(true);
            }
            // Replace swaps in one step and keeps the old file as .bak: there is never a moment with no main file.
            if (File.Exists(path)) File.Replace(tmp, path, bak);
            else File.Move(tmp, path);
        }

        public void Quarantine(string key)
        {
            var p = PathOf(key);
            if (File.Exists(p)) File.Move(p, p + ".corrupt-" + DateTime.UtcNow.Ticks);
        }

        public void Delete(string key)
        {
            var p = PathOf(key);
            foreach (var f in new[] { p, p + ".bak", p + ".tmp" })
                if (File.Exists(f)) File.Delete(f);
            // Damaged copies moved aside by Quarantine go too: a deleted profile leaves nothing behind.
            foreach (var f in Directory.GetFiles(Root, Path.GetFileName(p) + ".corrupt-*")) File.Delete(f);
        }

        public IEnumerable<string> Keys()
        {
            var seen = new HashSet<string>();
            foreach (var f in Directory.GetFiles(Root, "*.json"))
                if (seen.Add(Path.GetFileNameWithoutExtension(f))) yield return Path.GetFileNameWithoutExtension(f);
            // A profile whose main file was lost mid-write survives as .bak alone.
            foreach (var f in Directory.GetFiles(Root, "*.json.bak"))
            {
                var key = Path.GetFileNameWithoutExtension(Path.GetFileNameWithoutExtension(f));
                if (seen.Add(key)) yield return key;
            }
        }
    }

    /// <summary>In-memory storage for tests and editor tools.</summary>
    public sealed class MemorySaveStorage : ISaveStorage
    {
        public readonly Dictionary<string, string> Files = new Dictionary<string, string>();
        public readonly Dictionary<string, string> Backups = new Dictionary<string, string>();
        public readonly List<string> Quarantined = new List<string>();

        public bool Exists(string key) { return Files.ContainsKey(key) || Backups.ContainsKey(key); }
        public string Read(string key) { string v; return Files.TryGetValue(key, out v) ? v : null; }
        public string ReadBackup(string key) { string v; return Backups.TryGetValue(key, out v) ? v : null; }

        public void Write(string key, string text)
        {
            string old;
            if (Files.TryGetValue(key, out old)) Backups[key] = old;
            Files[key] = text;
        }

        public void Quarantine(string key)
        {
            string v;
            if (Files.TryGetValue(key, out v)) { Quarantined.Add(v); Files.Remove(key); }
        }

        public void Delete(string key) { Files.Remove(key); Backups.Remove(key); }
        public IEnumerable<string> Keys()
        {
            var keys = new List<string>(Files.Keys);
            foreach (var k in Backups.Keys) if (!Files.ContainsKey(k)) keys.Add(k);
            return keys;
        }
    }
}
