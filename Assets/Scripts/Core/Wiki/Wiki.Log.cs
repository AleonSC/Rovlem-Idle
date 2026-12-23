using System;
using System.Collections.Generic;
using System.Globalization;
using Lemrov.Util;

namespace Lemrov
{
    /// <summary>One way to get a completion-log entry: "Sapphire Rock" / "Mining Lv 40", and the page it opens (or null).</summary>
    public sealed class LogWay
    {
        public string Name;
        public string Note;
        public WikiEntry Link;
        /// <summary>The level it takes, which sorts the ways easiest first.</summary>
        internal int Level;
        internal LogWay(string name, string note, WikiEntry link, int level = 0) { Name = name; Note = note; Link = link; Level = level; }
    }

    /// <summary>What the completion log's page says about an entry, next to its picture and flavour.</summary>
    public sealed partial class Wiki
    {
        /// <summary>The ways to get an item, find a pet or meet a monster, easiest first, each place once.</summary>
        public List<LogWay> LogWays(WikiKind kind, string id, Game g)
        {
            var ways = new List<LogWay>();
            if (kind == WikiKind.Item) ItemWays(ways, id, g);
            else if (kind == WikiKind.Pet)
            {
                var pet = c.Pet(id);
                var s = c.Skill(pet.SkillId);
                if (s != null) ways.Add(new LogWay("Train " + s.Name, "about 1 per " + GameRules.PetAverageHours + "h", Find(WikiKind.Skill, s.Id)));
                foreach (var o in ReaperHall.Offers)
                    if (o.Gives == id) ways.Add(new LogWay("The Reaper's Hall", Format.Whole(o.Price) + " souls", null));
            }
            else if (kind == WikiKind.Monster)
            {
                var m = c.Monster(id);
                var area = c.AreaOf(id);
                if (area != null) ways.Add(new LogWay(area.Name, area.Leagues > 0 ? area.Leagues + " " + Format.Plural("league", area.Leagues) + " from town" : "in town", null));
                string locked = Areas.Locked(c, g.State, m);
                var d = c.DungeonOf(id);
                if (d != null)
                {
                    ways.Add(new LogWay(d.Name, id == d.BossId ? "the boss" : "a dungeon", null));
                    if (!Dungeons.IsOpen(g.State, d)) ways.Add(new LogWay("Explore it on the Cartography map", "to open it", Find(WikiKind.Skill, Cartography.SkillId)));
                    if (id == d.BossId && !Dungeons.BossOpen(g.State, d)) ways.Add(new LogWay("Slayer level " + d.BossSlayerLevel, "to face it", Find(WikiKind.Skill, SkillIds.Slayer)));
                }
                else if (locked != null) ways.Add(new LogWay(char.ToUpperInvariant(locked[locked.IndexOf(':') + 2]) + locked.Substring(locked.IndexOf(':') + 3), "to open it", null));
            }
            return ways;
        }

        void ItemWays(List<LogWay> ways, string id, Game g)
        {
            var page = Page(Find(WikiKind.Item, id), g);
            foreach (var sec in page.Sections)
                if (sec.Title == "Where to get it")
                    foreach (var l in sec.Lines)
                    {
                        if (l.Link != null && ways.Exists(w => w.Link == l.Link)) continue; // two drops from the same place
                        ways.Add(Way(l));
                    }
            // What the wiki page tells in its text instead (wish orbs, relics, stock, a skill's shop supplies).
            if (ways.Count == 0)
                foreach (var src in Completion.Sources(c, id, n => Cartography.Known(g.State, n))) ways.Add(new LogWay(src, null, SourceSkill(src, c.Item(id))));
            var order = new List<LogWay>(ways); // List.Sort isn't stable: equal levels keep the page's order
            ways.Sort((a, b) => a.Level != b.Level ? a.Level.CompareTo(b.Level) : order.IndexOf(a).CompareTo(order.IndexOf(b)));
        }

        /// <summary>A "Where to get it" line as the log shows it: the place's own name, then what it takes.</summary>
        LogWay Way(WikiLine l)
        {
            var link = l.Link;
            if (link == null) return new LogWay(l.Label, null, null);
            switch (link.Kind)
            {
                case WikiKind.Node:
                    int level = FindNode(link.Id).LevelRequired;
                    return new LogWay(link.Name, c.Skill(link.SkillId).Name + " Lv " + level, link, level);
                case WikiKind.Monster:
                    int combat = c.Monster(link.Id).CombatLevel;
                    return new LogWay(link.Name, "Combat Lv " + combat, link, combat);
                case WikiKind.Quest: return new LogWay(link.Name, "Quest", link, int.MaxValue);
                case WikiKind.Skill: return new LogWay(l.Label, l.Value != null && l.Value.Length <= 24 ? l.Value : null, link); // the shop: its price
                default:
                    bool searched = c.Item(link.Id) != null && c.Item(link.Id).Contents != null;
                    return searched ? new LogWay(link.Name, "Search it", link, XpTable.MaxLevel) : new LogWay(l.Label, null, link);
            }
        }

        /// <summary>The skill page behind a <see cref="Completion.Sources"/> line ("Devotion: any pyre ...", "Shop: Melee ..."), or null.</summary>
        WikiEntry SourceSkill(string source, ItemDef it)
        {
            string head = source.Substring(0, Math.Max(0, source.IndexOf(':')));
            if (head == "Shop") return Find(WikiKind.Skill, it.ShopSkill);
            foreach (var s in c.SkillList) if (s.Name == head) return Find(WikiKind.Skill, s.Id);
            return null;
        }

        /// <summary>Up to three numbers under an entry's name: how many you've found, killed or how long a pet took.</summary>
        public List<WikiStat> LogFacts(WikiKind kind, string id, Game g)
        {
            var st = g.State;
            var facts = new List<WikiStat>();
            if (kind == WikiKind.Item)
            {
                var it = c.Item(id);
                facts.Add(new WikiStat(Format.Compact(st.Stats.Get(Stat.ItemGained(id))), "found"));
                facts.Add(new WikiStat(Format.Compact(st.Bank.Count(id)), "in bank"));
                if (it.Category != ItemCategory.Currency) facts.Add(new WikiStat(Format.Compact(it.SellValue) + "g", "sells for"));
            }
            else if (kind == WikiKind.Monster)
            {
                var m = c.Monster(id);
                facts.Add(new WikiStat(Format.Compact(st.Stats.Get(Stat.Kills(id))), "killed"));
                facts.Add(new WikiStat(m.CombatLevel.ToString(CultureInfo.InvariantCulture), "combat level"));
                facts.Add(new WikiStat(Format.Compact(m.Hitpoints), "hitpoints"));
            }
            else if (kind == WikiKind.Pet)
            {
                var pet = c.Pet(id);
                PetRecord rec;
                bool has = st.Pets.TryGetValue(id, out rec);
                var s = c.Skill(pet.SkillId);
                facts.Add(new WikiStat("+" + Format.Percent(PetTraining.Bonus(pet, rec)), (s != null && !pet.AllCombat ? s.Name : "combat") + " xp"));
                if (has) facts.Add(new WikiStat(rec.FoundUtc.ToString("d MMM yyyy", CultureInfo.InvariantCulture), "found"));
                if (has && s != null) facts.Add(new WikiStat(Format.Duration(rec.SkillSeconds), "took"));
            }
            return facts;
        }
    }
}
