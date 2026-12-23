using System;
using System.Collections.Generic;
using Lemrov.Util;

namespace Lemrov
{
    /// <summary>Selling, searching, and the bank's custom tabs and slot order.</summary>
    public sealed partial class Game
    {
        /// <summary>Why an item can't be searched from the bank right now, or null if it can.</summary>
        public string CanSearchItem(string itemId)
        {
            var it = Content.Item(itemId);
            if (it == null || it.Contents == null) return "Nothing to search";
            if (!State.Bank.Has(itemId)) return "Not in your bank";
            return null;
        }

        /// <summary>
        /// Search up to count of an item with <see cref="ItemDef.Contents"/> (bird nests): each one is used up and
        /// rolls its contents into the bank. What came out is added to <paramref name="gained"/> (one entry per item).
        /// Returns how many were searched. No skill or level needed, and it takes no time.
        /// </summary>
        public long SearchItem(string itemId, long count, List<ItemStack> gained = null)
        {
            if (CanSearchItem(itemId) != null || count <= 0) return 0;
            count = Math.Min(count, State.Bank.Count(itemId));
            if (count <= 0 || State.Bank.Take(itemId, count) != count) return 0;
            var contents = Content.Item(itemId).Contents;
            // Roll every one, but bank (and announce) each item once with its total: searching a million nests
            // mustn't raise a million gain events.
            var totals = new Dictionary<string, long>();
            var order = new List<string>();
            for (long i = 0; i < count; i++)
                for (int k = 0; k < contents.Count; k++)
                {
                    var d = contents[k];
                    if (d.Chance < 1 && Rng.NextDouble() >= d.Chance) continue;
                    long n = Rng.Range(d.Min, d.Max);
                    if (n <= 0) continue;
                    long had;
                    if (!totals.TryGetValue(d.ItemId, out had)) order.Add(d.ItemId);
                    totals[d.ItemId] = had + n;
                }
            var rolled = new List<ItemStack>();
            foreach (var id in order)
            {
                GainItem(id, totals[id]);
                rolled.Add(new ItemStack(id, totals[id]));
            }
            State.Stats.Add(Stat.ItemSearched(itemId), count);
            if (gained != null)
                foreach (var st in rolled)
                {
                    int at = gained.FindIndex(g => g.ItemId == st.ItemId);
                    if (at >= 0) gained[at] = new ItemStack(st.ItemId, gained[at].Count + st.Count);
                    else gained.Add(st);
                }
            return count;
        }

        /// <summary>Coins the shop pays for this many of an item: its SellValue, plus the patron's Coins blessing
        /// (Aurel's), rounded down. Every shop sale and "Sell all" value goes through here.</summary>
        public long SellPrice(string itemId, long count)
        {
            var item = Content.Item(itemId);
            if (item == null || count <= 0) return 0;
            long baseCoins = count * item.SellValue;
            double bonus = Devotion.Bonus(Content, State, BlessingKind.Coins, null);
            return bonus <= 0 ? baseCoins : (long)Math.Floor(baseCoins * (1 + bonus) + 1e-6);
        }

        /// <summary>Sell up to count of an item for <see cref="SellPrice"/> in coins. Returns coins gained.</summary>
        public long SellItem(string itemId, long count)
        {
            var item = Content.Item(itemId);
            if (item == null || item.Category == ItemCategory.Currency || count <= 0 || State.LockedItems.Contains(itemId)) return 0;
            count = Math.Min(count, State.Bank.Count(itemId));
            if (count <= 0 || State.Bank.Take(itemId, count) != count) return 0;
            long coins = SellPrice(itemId, count);
            GainItem(ItemIds.Coins, coins);
            State.Stats.Add(Stat.ItemSold(itemId), count);
            State.Stats.Add(Stat.CoinsFromSales, coins);
            if (State.FoodItemId == itemId && State.Bank.Count(itemId) <= 0) State.FoodItemId = null;
            if (State.TeaItemId == itemId && State.Bank.Count(itemId) <= 0) State.TeaItemId = null;
            return coins;
        }

        /// <summary>What everything sellable in the bank is worth (locked items and food included, coins not).</summary>
        public long BankValue()
        {
            long v = 0;
            foreach (var st in State.Bank.Items)
            {
                var item = Content.Item(st.ItemId);
                if (item != null && item.Category != ItemCategory.Currency && st.Count > 0) v += item.SellValue * st.Count;
            }
            return v;
        }

        /// <summary>Can be sold (in the bank, has a price, not coins): what the shop's Sell tab lists.</summary>
        public bool Sellable(string itemId)
        {
            var item = Content.Item(itemId);
            return item != null && item.Category != ItemCategory.Currency && item.SellValue > 0 && State.Bank.Count(itemId) > 0;
        }

        /// <summary>A sellable item not yet looked at in the Sell tab.</summary>
        public bool IsNewToSell(string itemId) { return Sellable(itemId) && !State.SellSeen.Contains(itemId); }

        public int NewToSellCount()
        {
            int n = 0;
            foreach (var st in State.Bank.Items) if (IsNewToSell(st.ItemId)) n++;
            return n;
        }

        public void MarkSellSeen(string itemId) { if (Content.Item(itemId) != null) State.SellSeen.Add(itemId); }

        /// <summary>In the bank but not yet looked at there.</summary>
        public bool IsNewInBank(string itemId) { return State.Bank.Count(itemId) > 0 && !State.BankSeen.Contains(itemId); }

        public void MarkBankSeen(string itemId) { if (Content.Item(itemId) != null) State.BankSeen.Add(itemId); }

        public void SetLocked(string itemId, bool locked)
        {
            if (locked) State.LockedItems.Add(itemId);
            else State.LockedItems.Remove(itemId);
        }

        /// <summary>
        /// What "Sell all unlocked" would sell: every unlocked item except coins, one-of-a-kind finds (wish orbs, stealth
        /// gear, relics, tier 0 weapons: <see cref="ItemDef.Unique"/>), your combat food, your thieving tea and belt potions.
        /// </summary>
        public bool SellsWithAll(string itemId)
        {
            var item = Content.Item(itemId);
            return item != null && item.Category != ItemCategory.Currency && item.SellValue > 0 && item.Stealth == 0 // stealth gear: rare, one of each
                && !item.Unique // wish orbs, relics, tier 0 weapons: one of each, never coming back
                && !State.LockedItems.Contains(itemId) && itemId != State.FoodItemId && itemId != State.TeaItemId
                && !OnBelt(itemId) // the potion belt drinks from the bank
                && !IsBaitInUse(itemId); // and a ticked beast's bait comes from it
        }

        /// <summary>True for a potion picked in a belt slot (Sell all keeps it).</summary>
        public bool OnBelt(string itemId)
        {
            foreach (var p in State.Potions.Values) if (p.ItemId == itemId) return true;
            return false;
        }

        /// <summary>Used by something: a recipe input (ores, raw food) or a shop upgrade's cost (bars).</summary>
        public bool IsMaterial(string itemId) { return Content.IsMaterial(itemId); }

        /// <summary>Coins <see cref="SellAllUnlocked"/> would earn; <paramref name="category"/> limits it to one category (a bank tab).</summary>
        public long ValueOfSellAll(ItemCategory? category = null)
        {
            long v = 0;
            foreach (var st in State.Bank.Items) if (SellsWithAll(st.ItemId, category)) v += SellPrice(st.ItemId, st.Count);
            return v;
        }

        /// <summary>Sell everything <see cref="SellsWithAll"/> allows, optionally only in one category; returns coins earned.</summary>
        public long SellAllUnlocked(ItemCategory? category = null)
        {
            var ids = new List<string>();
            foreach (var st in State.Bank.Items) if (SellsWithAll(st.ItemId, category)) ids.Add(st.ItemId);
            long coins = 0;
            foreach (var id in ids) coins += SellItem(id, State.Bank.Count(id));
            return coins;
        }

        bool SellsWithAll(string itemId, ItemCategory? category)
        {
            if (!SellsWithAll(itemId)) return false;
            return category == null || Content.Item(itemId).Category == category.Value;
        }

        // ---------------- Custom bank tabs ----------------

        public const int MaxBankTabs = 10;
        public const int MaxBankTabName = 16;

        /// <summary>Trimmed, at most <see cref="MaxBankTabName"/> characters. Blank stays blank when the tab has an
        /// icon (icon-only tab); otherwise it becomes "Tab N".</summary>
        public static string CleanBankTabName(string name, int number, bool hasIcon)
        {
            name = (Format.PlayerText(name) ?? "").Trim();
            if (name.Length > MaxBankTabName) name = name.Substring(0, MaxBankTabName).TrimEnd();
            return name.Length == 0 && !hasIcon ? "Tab " + number : name;
        }

        /// <summary>The name to show in text for tab <paramref name="index"/>: its name, or "Tab N" for an icon-only tab.</summary>
        public string BankTabLabel(int index)
        {
            if (index < 0 || index >= State.BankTabs.Count) return "";
            var n = State.BankTabs[index].Name;
            return string.IsNullOrEmpty(n) ? "Tab " + (index + 1) : n;
        }

        /// <summary>Add a tab; returns its index, or -1 when there are already <see cref="MaxBankTabs"/>.</summary>
        public int AddBankTab(string name, string iconId)
        {
            if (State.BankTabs.Count >= MaxBankTabs) return -1;
            string icon = Content.Item(iconId) != null ? iconId : null;
            State.BankTabs.Add(new BankTab { Name = CleanBankTabName(name, State.BankTabs.Count + 1, icon != null), IconId = icon });
            return State.BankTabs.Count - 1;
        }

        public bool EditBankTab(int index, string name, string iconId)
        {
            if (index < 0 || index >= State.BankTabs.Count) return false;
            var t = State.BankTabs[index];
            t.IconId = Content.Item(iconId) != null ? iconId : null;
            t.Name = CleanBankTabName(name, index + 1, t.IconId != null);
            return true;
        }

        /// <summary>Delete a tab; its items (and placeholders) go to the end of the untabbed slots.</summary>
        public bool RemoveBankTab(int index)
        {
            if (index < 0 || index >= State.BankTabs.Count) return false;
            State.BankOrder.AddRange(State.BankTabs[index].Items);
            State.BankTabs.RemoveAt(index);
            return true;
        }

        /// <summary>Move a tab from one place to another (drag and drop).</summary>
        public bool MoveBankTabTo(int from, int to)
        {
            var list = State.BankTabs;
            if (from < 0 || from >= list.Count || to < 0 || to >= list.Count) return false;
            if (from == to) return true;
            var t = list[from];
            list.RemoveAt(from);
            list.Insert(to, t);
            return true;
        }

        /// <summary>Swap a tab with its neighbour (<paramref name="dir"/> -1 = left, 1 = right).</summary>
        public bool MoveBankTab(int index, int dir)
        {
            int j = index + dir;
            if (index < 0 || index >= State.BankTabs.Count || j < 0 || j >= State.BankTabs.Count) return false;
            var t = State.BankTabs[index];
            State.BankTabs[index] = State.BankTabs[j];
            State.BankTabs[j] = t;
            return true;
        }

        /// <summary>The custom tab an item is filed in, or -1.</summary>
        public int BankTabOf(string itemId)
        {
            for (int i = 0; i < State.BankTabs.Count; i++) if (State.BankTabs[i].Items.Contains(itemId)) return i;
            return -1;
        }

        /// <summary>File an item at the end of a tab, or -1 for the untabbed slots.</summary>
        public void SetItemBankTab(string itemId, int index) { MoveBankItem(itemId, index, -1); }

        /// <summary>The slot list of a custom tab, or of the untabbed items for -1 (read <see cref="BankSlots"/> instead).</summary>
        List<string> SlotList(int tab)
        {
            return tab >= 0 && tab < State.BankTabs.Count ? State.BankTabs[tab].Items : State.BankOrder;
        }

        /// <summary>
        /// Put an item in a tab's slots (-1 = untabbed) before position <paramref name="index"/> of that list as it
        /// is now (-1 or past the end = last). Takes it out of wherever it was. Drag and drop in the bank uses this.
        /// </summary>
        public void MoveBankItem(string itemId, int tab, int index)
        {
            if (Content.Item(itemId) == null) return;
            NormalizeBank();
            var target = SlotList(tab);
            int old = target.IndexOf(itemId);
            foreach (var t in State.BankTabs) t.Items.Remove(itemId);
            State.BankOrder.Remove(itemId);
            if (old >= 0 && index > old) index--;
            if (index < 0 || index > target.Count) index = target.Count;
            target.Insert(index, itemId);
        }

        /// <summary>Drop an item onto another item's slot: it takes that slot, in that item's tab, and the rest shift along.</summary>
        public void MoveBankItemOnto(string itemId, string ontoId)
        {
            int tab = BankTabOf(ontoId);
            var slots = BankSlots(tab);
            // From an earlier slot (of this tab, or of a tab before it in the All list) the slot is just after that item,
            // which has moved up one.
            var all = BankAllSlots();
            int at = slots.IndexOf(ontoId), from = all.IndexOf(itemId);
            MoveBankItem(itemId, tab, from >= 0 && from < all.IndexOf(ontoId) ? at + 1 : at);
        }

        /// <summary>
        /// Bring the slot lists in line with the bank: every item you have gets a slot (new ones at the end of the
        /// untabbed slots); a slot whose item ran out stays as a placeholder if the item is in
        /// <see cref="GameState.BankPlaceholderItems"/>, else it goes; duplicates and unknown items are dropped.
        /// </summary>
        public void NormalizeBank()
        {
            var seen = new HashSet<string>();
            var lists = new List<List<string>>();
            foreach (var t in State.BankTabs) lists.Add(t.Items);
            lists.Add(State.BankOrder);
            foreach (var list in lists)
                for (int i = 0; i < list.Count; i++)
                {
                    var id = list[i];
                    bool keep = id != null && Content.Item(id) != null && !seen.Contains(id)
                        && (State.Bank.Count(id) > 0 || State.BankPlaceholderItems.Contains(id));
                    if (keep) seen.Add(id);
                    else list.RemoveAt(i--);
                }
            foreach (var st in State.Bank.Items)
                if (st.Count > 0 && !seen.Contains(st.ItemId) && Content.Item(st.ItemId) != null)
                {
                    seen.Add(st.ItemId);
                    State.BankOrder.Add(st.ItemId);
                }
        }

        /// <summary>A tab's slots in order (-1 = untabbed), placeholders included (count 0).</summary>
        public List<string> BankSlots(int tab)
        {
            NormalizeBank();
            return new List<string>(SlotList(tab));
        }

        /// <summary>The bank's Skilling filter: gear and finds that help a skill (outfits, skill gloves, held tools, skilling
        /// jewellery, Thieving stealth items, Devotion relics).</summary>
        public bool IsSkillingItem(string itemId)
        {
            var it = Content.Item(itemId);
            return it != null && (it.Outfit != null || it.Glove != null || it.HeldTool != null || it.Jewel != null || it.Stealth > 0 || Content.GodOfRelic(itemId) != null);
        }

        /// <summary>The All view: every custom tab's slots in tab order, then the untabbed ones.</summary>
        public List<string> BankAllSlots()
        {
            NormalizeBank();
            var all = new List<string>();
            foreach (var t in State.BankTabs) all.AddRange(t.Items);
            all.AddRange(State.BankOrder);
            return all;
        }

        public bool IsBankPlaceholder(string itemId)
        {
            return State.Bank.Count(itemId) <= 0 && (BankTabOf(itemId) >= 0 || State.BankOrder.Contains(itemId));
        }

        /// <summary>Whether this item keeps a ghost slot when it runs out.</summary>
        public bool HasBankPlaceholder(string itemId)
        {
            return itemId != null && State.BankPlaceholderItems.Contains(itemId);
        }

        /// <summary>Placeholder on or off for one item; turning it off clears its ghost slot if it has run out.</summary>
        public void SetBankPlaceholder(string itemId, bool on)
        {
            if (itemId == null || Content.Item(itemId) == null) return;
            if (on) State.BankPlaceholderItems.Add(itemId);
            else State.BankPlaceholderItems.Remove(itemId);
            NormalizeBank();
        }

        /// <summary>Clear a placeholder's slot (and its setting). Returns false if the item isn't a placeholder.</summary>
        public bool RemoveBankPlaceholder(string itemId)
        {
            if (!IsBankPlaceholder(itemId)) return false;
            SetBankPlaceholder(itemId, false);
            return true;
        }

        /// <summary>Coins <see cref="SellAllInBankTab"/> would earn.</summary>
        public long ValueOfSellAllInBankTab(int index)
        {
            long v = 0;
            if (index < 0 || index >= State.BankTabs.Count) return 0;
            foreach (var id in State.BankTabs[index].Items) if (SellsWithAll(id)) v += SellPrice(id, State.Bank.Count(id));
            return v;
        }

        /// <summary>"Sell all" on a custom tab: everything in it that <see cref="SellsWithAll"/> allows.</summary>
        public long SellAllInBankTab(int index)
        {
            if (index < 0 || index >= State.BankTabs.Count) return 0;
            long coins = 0;
            foreach (var id in new List<string>(State.BankTabs[index].Items))
                if (SellsWithAll(id)) coins += SellItem(id, State.Bank.Count(id));
            return coins;
        }
    }
}
