using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>Found/total for one completion-log section.</summary>
    public struct CompletionPart
    {
        public int Found;
        public int Total;
        public double Fraction { get { return Total == 0 ? 1 : (double)Found / Total; } }
    }

    /// <summary>
    /// Completion log, derived from the profile's statistics and pets (nothing extra is saved):
    /// an item counts once it has been obtained at least once, a monster once it has been killed,
    /// a pet once it has been found.
    /// </summary>
    public sealed class Completion
    {
        public CompletionPart Items, Pets, Monsters;

        public CompletionPart Overall
        {
            get
            {
                return new CompletionPart
                {
                    Found = Items.Found + Pets.Found + Monsters.Found,
                    Total = Items.Total + Pets.Total + Monsters.Total,
                };
            }
        }

        public static bool HasItem(GameState s, string itemId) { return s.Stats.Get(Stat.ItemGained(itemId)) > 0; }
        public static bool HasKilled(GameState s, string monsterId) { return s.Stats.Get(Stat.Kills(monsterId)) > 0; }
        public static bool HasPet(GameState s, string petId) { return s.Pets.ContainsKey(petId); }

        public static Completion Of(GameContent c, GameState s)
        {
            var r = new Completion();
            // Achievements read this every second: only items a quest answer gives need the slower Missed check.
            var choiceItems = ChoiceRewardItems(c);
            foreach (var it in c.ItemList)
            {
                if (choiceItems.Contains(it.Id) && Missed(c, s, it.Id)) continue; // the other answer was picked: can't be had
                r.Items.Total++;
                if (HasItem(s, it.Id)) r.Items.Found++;
            }
            foreach (var p in c.PetList) { r.Pets.Total++; if (HasPet(s, p.Id)) r.Pets.Found++; }
            foreach (var m in c.MonsterList) { r.Monsters.Total++; if (HasKilled(s, m.Id)) r.Monsters.Found++; }
            return r;
        }

        /// <summary>
        /// True for an item only a quest answer gives when the player picked a different answer (and never got it):
        /// it can no longer be obtained, so the completion log leaves it out instead of being unfinishable.
        /// </summary>
        public static bool Missed(GameContent c, GameState s, string itemId)
        {
            if (HasItem(s, itemId)) return false;
            var givers = new List<KeyValuePair<QuestDef, QuestChoice>>();
            foreach (var q in c.QuestList)
                foreach (var st in q.Steps)
                    foreach (var ch in st.Choices)
                        foreach (var i in ch.Reward.Items)
                            if (i.ItemId == itemId) givers.Add(new KeyValuePair<QuestDef, QuestChoice>(q, ch));
            if (givers.Count == 0) return false;
            foreach (var g in givers)
            {
                var p = Quests.Progress(s, g.Key.Id);
                if (p == null || p.Choice == null || p.Choice == g.Value.Id) return false; // still to choose, or chose it
            }
            return !HasOtherSource(c, itemId); // the slow check last: only once every answer that gives it was passed up
        }

        /// <summary>Items some quest answer gives.</summary>
        public static HashSet<string> ChoiceRewardItems(GameContent c)
        {
            var set = new HashSet<string>();
            foreach (var q in c.QuestList)
                foreach (var st in q.Steps)
                    foreach (var ch in st.Choices)
                        foreach (var i in ch.Reward.Items) set.Add(i.ItemId);
            return set;
        }

        /// <summary>Any source but a quest answer: a node, a drop, a searched item, a quest's own reward or boss.</summary>
        static bool HasOtherSource(GameContent c, string itemId)
        {
            foreach (var s in c.SkillList)
                foreach (var n in s.Nodes)
                {
                    foreach (var o in n.Outputs) if (o.ItemId == itemId) return true;
                    if (n.Forage != null && n.Forage.JunkItemId == itemId) return true;
                }
            foreach (var m in c.MonsterList) foreach (var d in m.Drops) if (d.ItemId == itemId) return true;
            foreach (var it in c.ItemList) if (it.Contents != null) foreach (var d in it.Contents) if (d.ItemId == itemId) return true;
            foreach (var q in c.QuestList)
            {
                foreach (var i in q.Reward.Items) if (i.ItemId == itemId) return true;
                foreach (var b in q.Steps) if (b.Boss != null) foreach (var d in b.Boss.Drops) if (d.ItemId == itemId) return true;
            }
            var outfit = c.Item(itemId);
            if (Outfits.SkillOf(outfit) != null) return true; // the shop (outfits, skill gloves)
            return itemId == ItemIds.Coins;
        }

        /// <summary>Where an item comes from, for the log's hint on items not found yet.</summary>
        public static List<string> Sources(GameContent c, string itemId)
        {
            var list = new List<string>();
            foreach (var s in c.SkillList)
                foreach (var n in s.Nodes)
                {
                    foreach (var o in n.Outputs)
                        if (o.ItemId == itemId && !list.Contains(s.Name + ": " + n.Name)) list.Add(s.Name + ": " + n.Name);
                    if (n.Forage != null && n.Forage.JunkItemId == itemId && !list.Contains(s.Name + ": " + n.Name)) list.Add(s.Name + ": " + n.Name + " (junk)");
                }
            foreach (var m in c.MonsterList)
                foreach (var d in m.Drops)
                    if (d.ItemId == itemId && !list.Contains("Combat: " + m.Name)) list.Add("Combat: " + m.Name);
            foreach (var it in c.ItemList)
                if (it.Contents != null)
                    foreach (var d in it.Contents)
                        if (d.ItemId == itemId && !list.Contains("Searching: " + it.Name)) list.Add("Searching: " + it.Name);
            foreach (var q in c.QuestList)
            {
                bool gives = false;
                foreach (var i in q.Reward.Items) if (i.ItemId == itemId) gives = true;
                foreach (var st in q.Steps)
                    foreach (var ch in st.Choices)
                        foreach (var i in ch.Reward.Items) if (i.ItemId == itemId) gives = true;
                foreach (var b in q.Steps) if (b.Boss != null) foreach (var d in b.Boss.Drops) if (d.ItemId == itemId) gives = true;
                if (gives) list.Add("Quest: " + q.Name);
            }
            if (itemId == ItemIds.Coins) list.Add("Selling items");
            var item = c.Item(itemId);
            if (item != null && c.WishOrbList.Contains(item)) list.Add("Any action (very rare, one at a time)");
            if (item != null && item.Outfit != null) list.Add("Shop: " + c.Skill(item.Outfit.SkillId).Name);
            if (item != null && item.Glove != null) list.Add("Shop: " + c.Skill(item.Glove.SkillId).Name + " (level " + Gloves.Level + ")");
            return list;
        }
    }
}
