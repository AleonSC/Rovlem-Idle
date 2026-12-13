using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Rows kept in step with a keyed list (bank items, sellable items) without rebuilding: call <see cref="Begin"/>,
    /// <see cref="Get"/> each id still listed, in the order to show (new ones are made and added to the parent), then
    /// <see cref="End"/> removes the rows that weren't asked for and puts the rest in that order.
    /// </summary>
    public sealed class KeyedRows<T> where T : class
    {
        readonly VisualElement parent;
        readonly Func<string, T> make;
        readonly Func<T, VisualElement> rootOf;
        readonly Dictionary<string, T> rows = new Dictionary<string, T>();
        readonly HashSet<string> seen = new HashSet<string>();
        readonly List<string> gone = new List<string>();
        readonly List<VisualElement> order = new List<VisualElement>();

        public KeyedRows(VisualElement parent, Func<string, T> make, Func<T, VisualElement> rootOf)
        {
            this.parent = parent;
            this.make = make;
            this.rootOf = rootOf;
        }

        /// <summary>Rows asked for since <see cref="Begin"/>.</summary>
        public int Count { get { return seen.Count; } }

        /// <summary>The roots of the rows asked for since <see cref="Begin"/>, in the order asked.</summary>
        public List<VisualElement> Order { get { return order; } }

        public void Begin() { seen.Clear(); order.Clear(); }

        /// <summary>The row for an id kept since the last <see cref="End"/>, without asking for it.</summary>
        public bool TryGet(string id, out T row) { return rows.TryGetValue(id, out row); }

        public T Get(string id)
        {
            T row;
            if (!rows.TryGetValue(id, out row)) { row = make(id); rows[id] = row; parent.Add(rootOf(row)); }
            if (seen.Add(id)) order.Add(rootOf(row));
            return row;
        }

        public void End()
        {
            gone.Clear();
            foreach (var kv in rows) if (!seen.Contains(kv.Key)) gone.Add(kv.Key);
            foreach (var id in gone) { rootOf(rows[id]).RemoveFromHierarchy(); rows.Remove(id); }
            // Reorder only if needed (moving elements resets hover).
            bool inOrder = parent.childCount == order.Count;
            for (int i = 0; inOrder && i < order.Count; i++) inOrder = parent[i] == order[i];
            if (!inOrder) foreach (var e in order) e.BringToFront();
        }
    }
}
