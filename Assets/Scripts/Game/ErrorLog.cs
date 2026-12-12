using System;
using System.Collections.Generic;
using System.IO;
using System.Text;
using UnityEngine;

namespace Rovlem.Unity
{
    /// <summary>
    /// Collects errors, exceptions and failed asserts from Unity's log so players (who have no console) can copy
    /// them from Settings and send them in. Repeats of the same error bump a count instead of adding a row. The
    /// newest <see cref="Max"/> are kept, and written to a file so errors from a session that crashed are still
    /// there on the next launch.
    /// </summary>
    public static class ErrorLog
    {
        public const int Max = 50;
        const int MaxStackChars = 4000;

        public sealed class Entry
        {
            public DateTime Time;
            public string Type, Message, Stack;
            public int Count = 1;
        }

        static readonly List<Entry> entries = new List<Entry>();
        static readonly object gate = new object();
        static string path;
        static bool installed;

        /// <summary>Goes up whenever an entry is added, counted or cleared (lets the UI refresh only on change).</summary>
        public static int Version { get; private set; }

        public static int Count { get { lock (gate) return entries.Count; } }

        /// <summary>Starts listening. Call once, as early as possible.</summary>
        public static void Install()
        {
            if (installed) return;
            installed = true;
            try
            {
                path = Path.Combine(Application.persistentDataPath, "error-log.txt");
                if (File.Exists(path)) Load(File.ReadAllText(path));
            }
            catch (Exception) { path = null; } // no file access (e.g. some web builds): keep it in memory only
            Application.logMessageReceivedThreaded += OnLog;
        }

        /// <summary>A copy of the entries, newest first.</summary>
        public static List<Entry> Snapshot()
        {
            lock (gate)
            {
                var list = new List<Entry>(entries);
                list.Reverse();
                return list;
            }
        }

        public static void Clear()
        {
            lock (gate) { entries.Clear(); Version++; }
            Persist();
        }

        static void OnLog(string message, string stack, LogType type)
        {
            if (type != LogType.Error && type != LogType.Exception && type != LogType.Assert) return;
            message = message ?? "";
            stack = stack ?? "";
            if (stack.Length > MaxStackChars) stack = stack.Substring(0, MaxStackChars) + "\n…";
            lock (gate)
            {
                Entry same = null;
                foreach (var e in entries) if (e.Message == message && e.Stack == stack) { same = e; break; }
                if (same != null)
                {
                    same.Count++;
                    same.Time = DateTime.Now;
                    entries.Remove(same);
                    entries.Add(same); // move to newest
                }
                else
                {
                    entries.Add(new Entry { Time = DateTime.Now, Type = type.ToString(), Message = message, Stack = stack });
                    if (entries.Count > Max) entries.RemoveAt(0);
                }
                Version++;
            }
            Persist();
        }

        /// <summary>Plain text for the clipboard: device info, then every entry (newest first) with its stack.</summary>
        public static string Report()
        {
            var sb = new StringBuilder();
            sb.Append("Lemrov error log\n");
            sb.Append("Version: ").Append(Application.version).Append('\n');
            sb.Append("Platform: ").Append(Application.platform).Append(" / ").Append(SystemInfo.operatingSystem).Append('\n');
            sb.Append("Device: ").Append(SystemInfo.deviceModel).Append('\n');
            sb.Append("Copied: ").Append(DateTime.Now.ToString("yyyy-MM-dd HH:mm:ss")).Append('\n');
            var list = Snapshot();
            if (list.Count == 0) sb.Append("\nNo errors recorded.\n");
            foreach (var e in list)
            {
                sb.Append("\n[").Append(e.Time.ToString("yyyy-MM-dd HH:mm:ss")).Append("] ").Append(e.Type);
                if (e.Count > 1) sb.Append(" (x").Append(e.Count).Append(')');
                sb.Append('\n').Append(e.Message.TrimEnd()).Append('\n');
                if (e.Stack.Length > 0) sb.Append(e.Stack.TrimEnd()).Append('\n');
            }
            return sb.ToString();
        }

        // File format: one block per entry, "@@ ticks|type|count", then message, "@@stack", stack, "@@end".
        static void Persist()
        {
            if (path == null) return;
            string text;
            lock (gate)
            {
                var sb = new StringBuilder();
                foreach (var e in entries)
                {
                    sb.Append("@@ ").Append(e.Time.Ticks).Append('|').Append(e.Type).Append('|').Append(e.Count).Append('\n');
                    sb.Append(e.Message.Replace("\n@@", "\n @@")).Append("\n@@stack\n");
                    sb.Append(e.Stack.Replace("\n@@", "\n @@")).Append("\n@@end\n");
                }
                text = sb.ToString();
                try { File.WriteAllText(path, text); } catch (Exception) { path = null; } // inside the lock: logs can come from any thread
            }
        }

        static void Load(string text)
        {
            var lines = text.Split('\n');
            int i = 0;
            while (i < lines.Length)
            {
                if (!lines[i].StartsWith("@@ ")) { i++; continue; }
                var head = lines[i].Substring(3).Split('|');
                i++;
                long ticks; int count;
                if (head.Length != 3 || !long.TryParse(head[0], out ticks) || !int.TryParse(head[2], out count)) continue;
                var msg = new StringBuilder();
                while (i < lines.Length && lines[i] != "@@stack") msg.Append(lines[i++]).Append('\n');
                i++;
                var stack = new StringBuilder();
                while (i < lines.Length && lines[i] != "@@end") stack.Append(lines[i++]).Append('\n');
                i++;
                entries.Add(new Entry
                {
                    Time = new DateTime(ticks), Type = head[1], Count = Math.Max(1, count),
                    Message = msg.ToString().TrimEnd('\n'), Stack = stack.ToString().TrimEnd('\n'),
                });
            }
            while (entries.Count > Max) entries.RemoveAt(0);
            Version++;
        }
    }
}
