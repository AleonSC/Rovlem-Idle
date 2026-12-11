using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Rovlem.Util;

namespace Rovlem.Unity.UI
{
    /// <summary>
    /// Rows kept in step with a keyed list (bank items, sellable items) without rebuilding: call <see cref="Begin"/>,
    /// <see cref="Get"/> each id still listed (new ones are made and added to the parent), then <see cref="End"/>
    /// removes the rows that weren't asked for.
    /// </summary>
    public sealed class KeyedRows<T> where T : class
    {
        readonly VisualElement parent;
        readonly Func<string, T> make;
        readonly Func<T, VisualElement> rootOf;
        readonly Dictionary<string, T> rows = new Dictionary<string, T>();
        readonly HashSet<string> seen = new HashSet<string>();
        readonly List<string> gone = new List<string>();

        public KeyedRows(VisualElement parent, Func<string, T> make, Func<T, VisualElement> rootOf)
        {
            this.parent = parent;
            this.make = make;
            this.rootOf = rootOf;
        }

        /// <summary>Rows asked for since <see cref="Begin"/>.</summary>
        public int Count { get { return seen.Count; } }

        public void Begin() { seen.Clear(); }

        public T Get(string id)
        {
            T row;
            if (!rows.TryGetValue(id, out row)) { row = make(id); rows[id] = row; parent.Add(rootOf(row)); }
            seen.Add(id);
            return row;
        }

        public void End()
        {
            gone.Clear();
            foreach (var kv in rows) if (!seen.Contains(kv.Key)) gone.Add(kv.Key);
            foreach (var id in gone) { rootOf(rows[id]).RemoveFromHierarchy(); rows.Remove(id); }
        }
    }
}
