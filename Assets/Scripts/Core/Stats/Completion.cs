using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>Found/total for one part of the completion log.</summary>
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
        readonly CompletionPart[] chapters = new CompletionPart[LogChapters.Count];

        /// <summary>One chapter of the log (<see cref="LogChapters"/>). The chapters add up to <see cref="Overall"/>.</summary>
        public CompletionPart Chapter(LogChapter ch) { return chapters[(int)ch]; }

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

        /// <summary>
        /// The log now. Achievements and several panels ask for it every second or frame, so the answer is kept on the
        /// state and worked out again only once something it reads has changed: a statistic becoming positive (an item
        /// obtained, a kill; <see cref="Statistics.KeysVersion"/>), a pet found, or a quest answer picked. The instance
        /// returned is shared until then: read it, don't change it.
        /// </summary>
        public static Completion Of(GameContent c, GameState s)
        {
            var memo = s.CompletionMemo;
            if (memo != null && memo.Fresh(c, s)) return memo.Result;
            if (memo == null) s.CompletionMemo = memo = new Memo();
            memo.Result = Compute(c, s);
            memo.Stamp(c, s);
            return memo.Result;
        }

        static Completion Compute(GameContent c, GameState s)
        {
            var r = new Completion();
            // Only items a quest answer gives need the slower Missed check.
            var choiceItems = ChoiceRewardItems(c);
            for (int ch = 0; ch < LogChapters.Count; ch++)
            {
                var part = new CompletionPart();
                foreach (var it in LogChapters.Items(c, (LogChapter)ch))
                {
                    if (choiceItems.Contains(it.Id) && Missed(c, s, it.Id)) continue; // the other answer was picked: can't be had
                    part.Total++;
                    if (HasItem(s, it.Id)) part.Found++;
                }
                r.chapters[ch] = part;
                r.Items.Total += part.Total;
                r.Items.Found += part.Found;
            }
            foreach (var p in c.PetList) { r.Pets.Total++; if (HasPet(s, p.Id)) r.Pets.Found++; }
            foreach (var m in c.MonsterList) { r.Monsters.Total++; if (HasKilled(s, m.Id)) r.Monsters.Found++; }
            r.chapters[(int)LogChapter.Pets] = r.Pets;
            r.chapters[(int)LogChapter.Monsters] = r.Monsters;
            return r;
        }

        /// <summary><see cref="Of"/>'s last answer for one state, and what it was worked out from.</summary>
        internal sealed class Memo
        {
            public Completion Result;
            GameContent content;
            int items, pets, monsters, statKeys, petsFound;
            string[] choices = new string[0];

            public bool Fresh(GameContent c, GameState s)
            {
                if (c != content || c.ItemList.Count != items || c.PetList.Count != pets || c.MonsterList.Count != monsters
                    || s.Stats.KeysVersion != statKeys || s.Pets.Count != petsFound) return false;
                var givers = ChoiceGivers(c);
                if (givers.Count != choices.Length) return false;
                for (int i = 0; i < givers.Count; i++) if (ChoiceOf(s, givers[i]) != choices[i]) return false;
                return true;
            }

            public void Stamp(GameContent c, GameState s)
            {
                content = c;
                items = c.ItemList.Count;
                pets = c.PetList.Count;
                monsters = c.MonsterList.Count;
                statKeys = s.Stats.KeysVersion;
                petsFound = s.Pets.Count;
                var givers = ChoiceGivers(c);
                if (choices.Length != givers.Count) choices = new string[givers.Count];
                for (int i = 0; i < givers.Count; i++) choices[i] = ChoiceOf(s, givers[i]);
            }

            static string ChoiceOf(GameState s, QuestDef q)
            {
                var p = Quests.Progress(s, q.Id);
                return p != null ? p.Choice : null;
            }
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

        /// <summary>Items some quest answer gives. Worked out once per content and shared: don't change it.</summary>
        public static HashSet<string> ChoiceRewardItems(GameContent c)
        {
            BuildChoiceItems(c);
            return c.ChoiceItems;
        }

        /// <summary>Quests with an answer that gives an item (their answers decide <see cref="Missed"/>).</summary>
        static List<QuestDef> ChoiceGivers(GameContent c)
        {
            BuildChoiceItems(c);
            return c.ChoiceGiverQuests;
        }

        static void BuildChoiceItems(GameContent c)
        {
            if (c.ChoiceItemsFor == c.QuestList.Count) return;
            var set = new HashSet<string>();
            var givers = new List<QuestDef>();
            foreach (var q in c.QuestList)
            {
                bool gives = false;
                foreach (var st in q.Steps)
                    foreach (var ch in st.Choices)
                        foreach (var i in ch.Reward.Items) { set.Add(i.ItemId); gives = true; }
                if (gives) givers.Add(q);
            }
            c.ChoiceItems = set;
            c.ChoiceGiverQuests = givers;
            c.ChoiceItemsFor = c.QuestList.Count;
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
            foreach (var dn in c.DungeonList)
            {
                foreach (var d in dn.Chest) if (d.ItemId == itemId) return true;
                foreach (var d in dn.SmallChest) if (d.ItemId == itemId) return true;
            }
            foreach (var it in c.ItemList) if (it.Contents != null) foreach (var d in it.Contents) if (d.ItemId == itemId) return true;
            foreach (var q in c.QuestList)
            {
                foreach (var i in q.Reward.Items) if (i.ItemId == itemId) return true;
                foreach (var b in q.Steps) if (b.Boss != null) foreach (var d in b.Boss.Drops) if (d.ItemId == itemId) return true;
            }
            var outfit = c.Item(itemId);
            if (Outfits.SkillOf(outfit) != null) return true; // the shop (outfits, skill gloves, held tools)
            if (outfit != null && outfit.ShopPrice > 0) return true; // the shop's supplies (vials)
            return itemId == ItemIds.Coins;
        }

        /// <summary>Where an item comes from, for the log's hint on items not found yet. <paramref name="known"/>: only nodes it
        /// says yes to (what the player may see leaves out hidden nodes not found, Cartography.Known); null for every node.</summary>
        public static List<string> Sources(GameContent c, string itemId, System.Predicate<NodeDef> known = null)
        {
            var list = new List<string>();
            foreach (var s in c.SkillList)
                foreach (var n in s.Nodes)
                {
                    if (known != null && !known(n)) continue;
                    foreach (var o in n.Outputs)
                        if (o.ItemId == itemId && !list.Contains(s.Name + ": " + n.Name)) list.Add(s.Name + ": " + n.Name);
                    if (n.Forage != null && n.Forage.JunkItemId == itemId && !list.Contains(s.Name + ": " + n.Name)) list.Add(s.Name + ": " + n.Name + " (junk)");
                }
            // Cooking: every dish can burn (Burning.cs): one line, not one per recipe.
            if (itemId == Burning.ItemId)
                foreach (var s in c.SkillList)
                {
                    bool burns = false;
                    foreach (var n in s.Nodes) if (n.Burns) burns = true;
                    if (burns) list.Add(s.Name + ": any dish (burnt)");
                }
            // Farming's compost bin (Composting.cs).
            if (itemId == Composting.ItemId && c.Skill("farming") != null)
            {
                var parts = new List<string>();
                foreach (var r in Composting.Recipes) if (c.Item(r.ItemId) != null) parts.Add(r.Count + " " + c.ItemName(r.ItemId));
                list.Add("Farming: compost bin (" + string.Join(" or ", parts.ToArray()) + ")");
            }
            foreach (var m in c.MonsterList)
                foreach (var d in m.Drops)
                    if (d.ItemId == itemId && !list.Contains("Combat: " + m.Name)) list.Add("Combat: " + m.Name);
            // Dungeon chests, and the charm Slayer points buy.
            foreach (var dn in c.DungeonList)
                if (dn.Chest.Exists(d => d.ItemId == itemId) || dn.SmallChest.Exists(d => d.ItemId == itemId)) list.Add("Dungeon: " + dn.Name + " chest");
            if (itemId == Slayer.Charm && c.Item(itemId) != null) list.Add("Slayer: " + GameRules.SlayerCharmPoints + " points on the Slayer page");
            // The Reaper's Hall: relics bought with souls (ReaperHall.Offers).
            foreach (var o in ReaperHall.Offers)
                if (o.Gives == itemId && c.Item(itemId) != null) list.Add("The Reaper's Hall: " + Util.Format.Whole(o.Price) + " souls");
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
            // Husbandry: an animal's stock is also born in the breeding pen (a rare only there).
            foreach (var s in c.SkillList)
                foreach (var n in s.Nodes)
                    if (n.Animal && n.Stock == itemId)
                        list.Add(s.Name + ": breeding pen (" + (n.RareOf != null ? "rare, from a pair of " + s.Node(n.RareOf).Name + "s" : "a pair of " + n.Name + "s") + ")");
            var item = c.Item(itemId);
            if (item != null && c.WishOrbList.Contains(item)) list.Add("Any action (very rare, one at a time)");
            if (item != null && item.Outfit != null) list.Add("Shop: " + c.Skill(item.Outfit.SkillId).Name);
            if (item != null && item.ShopPrice > 0 && c.Skill(item.ShopSkill) != null) list.Add("Shop: " + c.Skill(item.ShopSkill).Name + " (" + item.ShopPrice + "g each)");
            var god = c.GodOfRelic(itemId);
            if (god != null) list.Add("Devotion: any pyre with " + god.Name + " as patron (rare)");
            if (item != null && item.Glove != null) list.Add("Shop: " + c.Skill(item.Glove.SkillId).Name + " (level " + Gloves.Level + ")");
            if (item != null && item.HeldTool != null) list.Add("Shop: " + c.Skill(item.HeldTool.SkillId).Name + " (level " + item.Equip.Level + ")");
            return list;
        }
    }
}
