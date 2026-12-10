using System;
using System.Collections.Generic;

namespace Rovlem
{
    /// <summary>
    /// Shared storage every skill, monster and shop deposits into and withdraws from.
    /// Keeps first-seen order so the UI can show items in the order they were found.
    /// </summary>
    public sealed class Bank
    {
        readonly Dictionary<string, long> counts = new Dictionary<string, long>();
        readonly List<string> order = new List<string>();

        /// <summary>(itemId, delta). Fires on every change, including during offline simulation.</summary>
        public event Action<string, long> Changed;

        /// <summary>
        /// Dev tool ("infinite resources"): every check passes and spending takes nothing. Counts stay real; use
        /// <see cref="Take"/> to really remove. Not saved.
        /// </summary>
        public bool Infinite;

        public int DistinctItems { get { return counts.Count; } }

        public long Count(string itemId)
        {
            long n;
            return itemId != null && counts.TryGetValue(itemId, out n) ? n : 0;
        }

        public bool Has(string itemId, long amount = 1) { return Infinite || Count(itemId) >= amount; }

        public bool HasAll(IList<ItemStack> stacks)
        {
            if (stacks == null) return true;
            for (int i = 0; i < stacks.Count; i++)
                if (!Has(stacks[i].ItemId, stacks[i].Count)) return false;
            return true;
        }

        public void Add(string itemId, long amount)
        {
            if (string.IsNullOrEmpty(itemId) || amount <= 0) return;
            long n;
            if (!counts.TryGetValue(itemId, out n)) order.Add(itemId);
            counts[itemId] = n > long.MaxValue - amount ? long.MaxValue : n + amount; // saturate, never wrap negative
            if (Changed != null) Changed(itemId, amount);
        }

        public bool TryRemove(string itemId, long amount)
        {
            if (amount <= 0 || Infinite) return true;
            if (Count(itemId) < amount) return false;
            Take(itemId, amount);
            return true;
        }

        /// <summary>Removes up to amount, ignoring <see cref="Infinite"/> (moves, sales). Returns how many came out.</summary>
        public long Take(string itemId, long amount)
        {
            long n = Count(itemId);
            if (amount > n) amount = n;
            if (amount <= 0) return 0;
            if (n == amount) { counts.Remove(itemId); order.Remove(itemId); }
            else counts[itemId] = n - amount;
            if (Changed != null) Changed(itemId, -amount);
            return amount;
        }

        /// <summary>Removes all stacks, or nothing if any is short.</summary>
        public bool TryRemoveAll(IList<ItemStack> stacks)
        {
            if (!HasAll(stacks)) return false;
            if (stacks != null)
                for (int i = 0; i < stacks.Count; i++) TryRemove(stacks[i].ItemId, stacks[i].Count);
            return true;
        }

        /// <summary>Items in first-seen order.</summary>
        public IEnumerable<ItemStack> Items
        {
            get
            {
                for (int i = 0; i < order.Count; i++) yield return new ItemStack(order[i], counts[order[i]]);
            }
        }

        public Dictionary<string, long> Snapshot() { return new Dictionary<string, long>(counts); }

        public void Clear()
        {
            counts.Clear();
            order.Clear();
        }
    }
}
