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
        void Delete(string key);
        IEnumerable<string> Keys();
    }

    /// <summary>
    /// One .json file per key. Writes go to a temp file first, the old file becomes .bak,
    /// so a crash mid-write never leaves a profile with no readable save.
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

        public bool Exists(string key) { return File.Exists(PathOf(key)); }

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
            File.WriteAllText(tmp, text);
            if (File.Exists(path))
            {
                if (File.Exists(bak)) File.Delete(bak);
                File.Move(path, bak);
            }
            File.Move(tmp, path);
        }

        public void Delete(string key)
        {
            var p = PathOf(key);
            foreach (var f in new[] { p, p + ".bak", p + ".tmp" })
                if (File.Exists(f)) File.Delete(f);
        }

        public IEnumerable<string> Keys()
        {
            foreach (var f in Directory.GetFiles(Root, "*.json"))
                yield return Path.GetFileNameWithoutExtension(f);
        }
    }

    /// <summary>In-memory storage for tests and editor tools.</summary>
    public sealed class MemorySaveStorage : ISaveStorage
    {
        public readonly Dictionary<string, string> Files = new Dictionary<string, string>();
        public readonly Dictionary<string, string> Backups = new Dictionary<string, string>();

        public bool Exists(string key) { return Files.ContainsKey(key); }
        public string Read(string key) { string v; return Files.TryGetValue(key, out v) ? v : null; }
        public string ReadBackup(string key) { string v; return Backups.TryGetValue(key, out v) ? v : null; }

        public void Write(string key, string text)
        {
            string old;
            if (Files.TryGetValue(key, out old)) Backups[key] = old;
            Files[key] = text;
        }

        public void Delete(string key) { Files.Remove(key); Backups.Remove(key); }
        public IEnumerable<string> Keys() { return new List<string>(Files.Keys); }
    }
}
