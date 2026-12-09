using System.Collections.Generic;

namespace Rovlem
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
            foreach (var it in c.ItemList) { r.Items.Total++; if (HasItem(s, it.Id)) r.Items.Found++; }
            foreach (var p in c.PetList) { r.Pets.Total++; if (HasPet(s, p.Id)) r.Pets.Found++; }
            foreach (var m in c.MonsterList) { r.Monsters.Total++; if (HasKilled(s, m.Id)) r.Monsters.Found++; }
            return r;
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
            return list;
        }
    }
}
