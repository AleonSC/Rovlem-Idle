using System;
using System.Collections.Generic;
using System.Globalization;
using Lemrov.Util;

namespace Lemrov
{
    /// <summary>
    /// In-game wiki, built from the content, so new content shows up with no extra work. Search is
    /// forgiving (any word order, plurals, small typos); pages mix the rules (sources, uses, levels,
    /// prices) with the player's own numbers (owned, gathered, kills, proficiency).
    /// </summary>
    public sealed partial class Wiki
    {
        public const int ToneGood = 1, ToneBad = -1;
        public readonly List<WikiEntry> Entries = new List<WikiEntry>();
        readonly GameContent c;
        readonly Dictionary<string, WikiEntry> byKey = new Dictionary<string, WikiEntry>();

        public Wiki(GameContent content)
        {
            c = content;
            foreach (var it in c.ItemList)
            {
                var kw = it.Category + " item " + (it.Heal > 0 ? "food heal " : "") + (it.Stature > 0 ? "tea stature thieving " : "");
                foreach (var src in Completion.Sources(c, it.Id, n => !n.Hidden)) kw += " " + src;
                foreach (var s in c.SkillList)
                    foreach (var n in s.Nodes)
                        foreach (var i in n.Inputs)
                            if (i.ItemId == it.Id || UsesMaterial(n, it.Id)) { kw += " " + s.Name + " " + n.Name; break; }
                foreach (var s in c.SkillList) foreach (var n in s.Nodes) if (n.Seed == it.Id) kw += " seed plant " + s.Name + " " + n.Name;
                foreach (var sp in c.SpellList) foreach (var gl in sp.Glyphs) if (gl.ItemId == it.Id) kw += " magic sorcery spell " + sp.Name;
                if (it.Arrow != null) kw += " ranged archery ammo arrow bow";
                Add(WikiKind.Item, it.Id, it.Name, it.Category.ToString(), PrimarySkill(it.Id), kw);
            }
            foreach (var s in c.SkillList)
            {
                var skw = "skill " + s.Kind;
                if (s.Id == SkillIds.Magic) foreach (var sp in c.SpellList) skw += " spell " + sp.Name;
                if (s.Id == SkillIds.Ranged) foreach (var a in c.ArrowList) skw += " ammo " + a.Name;
                Add(WikiKind.Skill, s.Id, s.Name, s.Kind + " skill", s.Id, skw);
                foreach (var n in s.Nodes)
                {
                    var kw = s.Name + " node " + (s.Kind == SkillKind.Processing ? "recipe " : "");
                    foreach (var o in n.Outputs) kw += " " + ItemName(o.ItemId);
                    if (n.Forage != null) kw += " " + ItemName(n.Forage.JunkItemId) + " junk";
                    foreach (var i in n.Inputs) kw += " " + ItemName(i.ItemId);
                    foreach (var mo in n.Materials) kw += " " + ItemName(mo.ItemId);
                    if (n.Seed != null) kw += " " + ItemName(n.Seed) + " seed";
                    Add(WikiKind.Node, n.Id, n.Name, s.Name + (s.Kind == SkillKind.Processing ? " recipe" : "") + " · level " + n.LevelRequired, s.Id, kw);
                }
            }
            foreach (var m in c.MonsterList)
            {
                var kw = "monster enemy combat";
                if (c.DungeonOf(m.Id) != null) kw += " dungeon " + c.DungeonOf(m.Id).Name;
                foreach (var d in m.Drops) kw += " " + ItemName(d.ItemId);
                Add(WikiKind.Monster, m.Id, m.Name, "Monster · " + m.Hitpoints + " HP", null, kw);
            }
            foreach (var p in c.PetList)
            {
                var sk = c.Skill(p.SkillId);
                Add(WikiKind.Pet, p.Id, p.Name, "Pet · " + (sk != null ? sk.Name : p.SkillId), p.SkillId, "pet " + (sk != null ? sk.Name : ""));
            }
            foreach (var q in c.QuestList)
            {
                var a = c.Area(q.AreaId);
                var giver = c.Npc(q.Giver);
                Add(WikiKind.Quest, q.Id, q.Name, "Quest · " + (a != null ? a.Name : q.AreaId), SkillIds.Questing,
                    "quest story questing " + (giver != null ? giver.Name : "") + " " + (a != null ? a.Name : ""));
            }
            foreach (var t in Topics)
                Add(WikiKind.Topic, t[0], t[1], "Topic · how " + t[0] + " works", TopicSkill(c, t[0]), "topic guide help " + t[2]);
            foreach (var u in c.UpgradeList)
            {
                var sk = c.Skill(u.SkillId);
                Add(WikiKind.Upgrade, u.Id, u.Name, "Shop upgrade · " + (sk != null ? sk.Name : u.SkillId), u.SkillId,
                    "shop upgrade buy " + u.Kind + " " + (u.Material ?? "") + " " + (sk != null ? sk.Name : "") + " " + u.Description);
            }
        }

        void Add(WikiKind kind, string id, string name, string subtitle, string skillId, string keywords)
        {
            var e = new WikiEntry
            {
                Kind = kind, Id = id, Name = name, Subtitle = subtitle, SkillId = skillId,
                Keywords = (keywords ?? "").ToLowerInvariant(), NameLower = name.ToLowerInvariant(),
            };
            e.NameWords = e.NameLower.Split(new[] { ' ', '-', '\'' }, StringSplitOptions.RemoveEmptyEntries);
            Entries.Add(e);
            byKey[kind + ":" + id] = e;
        }

        public WikiEntry Find(WikiKind kind, string id)
        {
            WikiEntry e;
            return id != null && byKey.TryGetValue(kind + ":" + id, out e) ? e : null;
        }

        /// <summary>The item is one of the node's material options (NodeDef.Materials).</summary>
        static bool UsesMaterial(NodeDef n, string itemId)
        {
            foreach (var m in n.Materials) if (m.ItemId == itemId) return true;
            return false;
        }

        string ItemName(string id) { var it = c.Item(id); return it != null ? it.Name : id; }

        /// <summary>The skill that makes an item (for colours), or null.</summary>
        string PrimarySkill(string itemId)
        {
            foreach (var s in c.SkillList)
                foreach (var n in s.Nodes)
                    foreach (var o in n.Outputs)
                        if (o.ItemId == itemId) return s.Id;
            return null;
        }

        // ---------------- Search ----------------

        /// <summary>
        /// Best matches first. Every word of the query must match the name or keywords (a trailing "s"
        /// is dropped if that helps, and names forgive one or two typos). Empty query: everything.
        /// <paramref name="kind"/>: only entries of that kind (the wiki's filter chips). <paramref name="seen"/>: leave out
        /// hidden nodes this player hasn't found (<see cref="Shown"/>).
        /// </summary>
        public List<WikiEntry> Search(string query, int max = 50, WikiKind? kind = null, GameState seen = null)
        {
            var words = (query ?? "").ToLowerInvariant().Split(new[] { ' ', ',', '-' }, StringSplitOptions.RemoveEmptyEntries);
            var scored = new List<KeyValuePair<int, WikiEntry>>();
            for (int i = 0; i < Entries.Count; i++)
            {
                var e = Entries[i];
                if (kind.HasValue && e.Kind != kind.Value) continue;
                if (seen != null && !Shown(e, seen)) continue;
                int total = 0;
                bool all = true;
                foreach (var w in words)
                {
                    int s = Score(e, w);
                    if (s == 0 && w.Length > 3 && w.EndsWith("s")) s = Score(e, w.Substring(0, w.Length - 1));
                    if (s == 0) { all = false; break; }
                    total += s;
                }
                if (!all) continue;
                if (words.Length > 0 && e.NameLower == string.Join(" ", words)) total += 200;
                total += KindBonus(e.Kind);
                scored.Add(new KeyValuePair<int, WikiEntry>(total * 1000 - i, e)); // stable: content order breaks ties
            }
            scored.Sort((a, b) => b.Key.CompareTo(a.Key));
            var result = new List<WikiEntry>();
            for (int i = 0; i < scored.Count && result.Count < max; i++) result.Add(scored[i].Value);
            return result;
        }

        /// <summary>How many entries there are of one kind, or of all (the filter chips' counts); with <paramref name="seen"/>,
        /// only those this player may see (<see cref="Shown"/>).</summary>
        public int Count(WikiKind? kind, GameState seen = null)
        {
            int n = 0;
            foreach (var e in Entries) if ((!kind.HasValue || e.Kind == kind.Value) && (seen == null || Shown(e, seen))) n++;
            return n;
        }

        /// <summary>False for a hidden node this player hasn't found yet (<see cref="Cartography.Known"/>): the wiki doesn't list it.</summary>
        public bool Shown(WikiEntry e, GameState s)
        {
            return e.Kind != WikiKind.Node || c.HiddenNodes.Find(n => n.Id == e.Id && !Cartography.Known(s, n)) == null;
        }

        static int KindBonus(WikiKind k) { return k == WikiKind.Topic ? 4 : k == WikiKind.Item ? 3 : k == WikiKind.Skill ? 2 : k == WikiKind.Node ? 1 : 0; }

        static int Score(WikiEntry e, string w)
        {
            if (e.NameLower.StartsWith(w)) return 100;
            foreach (var nw in e.NameWords) if (nw.StartsWith(w)) return 80;
            if (e.NameLower.Contains(w)) return 60;
            if (e.Id.Contains(w)) return 40;
            if (e.Keywords.Contains(w)) return 20;
            if (w.Length >= 4)
                foreach (var nw in e.NameWords)
                    if (Math.Abs(nw.Length - w.Length) <= 2 && Distance(nw, w) <= (w.Length >= 7 ? 2 : 1)) return 30;
            return 0;
        }

        /// <summary>Levenshtein distance (short words only).</summary>
        static int Distance(string a, string b)
        {
            var prev = new int[b.Length + 1];
            var cur = new int[b.Length + 1];
            for (int j = 0; j <= b.Length; j++) prev[j] = j;
            for (int i = 1; i <= a.Length; i++)
            {
                cur[0] = i;
                for (int j = 1; j <= b.Length; j++)
                    cur[j] = Math.Min(Math.Min(cur[j - 1] + 1, prev[j] + 1), prev[j - 1] + (a[i - 1] == b[j - 1] ? 0 : 1));
                var t = prev; prev = cur; cur = t;
            }
            return prev[b.Length];
        }

        // ---------------- Pages ----------------

        public WikiPage Page(WikiEntry e, Game game)
        {
            var p = new WikiPage { Entry = e };
            switch (e.Kind)
            {
                case WikiKind.Item: ItemPage(p, c.Item(e.Id), game); break;
                case WikiKind.Skill: SkillPage(p, c.Skill(e.Id), game); break;
                case WikiKind.Node: NodePage(p, FindNode(e.Id), game); break;
                case WikiKind.Monster: MonsterPage(p, c.Monster(e.Id), game); break;
                case WikiKind.Pet: PetPage(p, c.Pet(e.Id), game); break;
                case WikiKind.Upgrade: UpgradePage(p, c.Upgrade(e.Id), game); break;
                case WikiKind.Quest: QuestPage(p, c.Quest(e.Id), game); break;
                case WikiKind.Topic: TopicPage(p, e.Id, game); break;
            }
            return p;
        }

        /// <summary>Where an entry's picture is set: its skill (the skill's backdrop) or its combat area. Both null: no place.</summary>
        public void Place(WikiEntry e, out string skillId, out string areaId)
        {
            skillId = e.Kind == WikiKind.Quest ? null : e.Kind == WikiKind.Topic ? TopicSkill(c, e.Id) : e.SkillId;
            if (skillId == SkillIds.Questing) skillId = null; // its hall has no still backdrop
            areaId = null;
            if (skillId == SkillIds.Slayer) // nor has its board: the first dungeon
            {
                skillId = null;
                if (c.DungeonList.Count > 0) areaId = c.DungeonList[0].Id;
                return;
            }
            if (e.Kind == WikiKind.Quest) areaId = c.Quest(e.Id).AreaId;
            else if (e.Kind == WikiKind.Monster) areaId = Lair(e.Id);
            else if (e.Kind == WikiKind.Item && skillId == null)
            {
                // Not made by a skill: the shop it's sold in, else where the first monster that drops it lives.
                skillId = c.Item(e.Id).ShopSkill;
                if (skillId != null) return;
                foreach (var m in c.MonsterList)
                    foreach (var d in m.Drops)
                    {
                        areaId = d.ItemId == e.Id ? Lair(m.Id) : null;
                        if (areaId != null) return;
                    }
                foreach (var d in c.DungeonList) // from its chest; the charm from the Slayer page, set there too
                    if (d.Chest.Exists(x => x.ItemId == e.Id) || e.Id == Slayer.Charm) { areaId = d.Id; return; }
            }
        }

        /// <summary>Where a monster lives: its combat area's id, or its dungeon's (null for neither).</summary>
        string Lair(string monsterId)
        {
            var a = c.AreaOf(monsterId);
            var d = a == null ? c.DungeonOf(monsterId) : null;
            return a != null ? a.Id : d != null ? d.Id : null;
        }

        /// <summary>Topic pages: id, title, extra words search matches on. Skill-type topics use the SkillKind name.</summary>
        static readonly string[][] Topics =
        {
            new[] { "gathering", "Gathering", "gather gatherer resources nodes" },
            new[] { "processing", "Processing", "process processor recipe craft make inputs" },
            new[] { "combat", "Combat", "fight fighting monster style weakness weak melee ranged archery magic sorcery food gear hitpoints death reaper toll mark" },
            new[] { "proficiency", "Proficiency", "master node recipe double output keep materials faster action time milestone" },
        };
        public const string ProficiencyTopic = "proficiency";

        /// <summary>The skill whose colour and icon stand for a skill-type topic, or null (Proficiency has its own icon).</summary>
        public static string TopicSkill(GameContent c, string topicId)
        {
            if (topicId == "combat" && c.Skill(SkillIds.Melee) != null) return SkillIds.Melee;
            foreach (var s in c.SkillList) if (s.Kind.ToString().ToLowerInvariant() == topicId) return s.Id;
            return null;
        }

    }
}
