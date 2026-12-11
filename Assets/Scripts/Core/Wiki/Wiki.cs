using System;
using System.Collections.Generic;
using System.Globalization;
using Rovlem.Util;

namespace Rovlem
{
    public enum WikiKind { Item, Skill, Node, Monster, Pet, Upgrade, Quest, Topic }

    /// <summary>One searchable thing: an item, skill, node/recipe, monster, pet or shop upgrade.</summary>
    public sealed class WikiEntry
    {
        public WikiKind Kind;
        public string Id;
        public string Name;
        /// <summary>Short line under the name in results ("Resource · Mining", "Smithing recipe").</summary>
        public string Subtitle;
        /// <summary>Skill for colouring, or null.</summary>
        public string SkillId;
        /// <summary>Extra lower-case words search matches on (category, skills, monsters, uses).</summary>
        public string Keywords;
        internal string NameLower;
        internal string[] NameWords;
    }

    /// <summary>One row on a page; Link makes it open another entry.</summary>
    public sealed class WikiLine
    {
        public string Label;
        public string Value;
        public WikiEntry Link;
        /// <summary>Highlight (good = owned/found, bad = locked/missing), for the UI's colours.</summary>
        public int Tone;
        /// <summary>The same stat with no bonuses (level, mastery or shop), shown under a "Current …" row for comparison; or null.</summary>
        public string Base;
        public WikiLine(string label, string value, WikiEntry link = null, int tone = 0) { Label = label; Value = value; Link = link; Tone = tone; }
    }

    /// <summary>A small icon and number beside a hover card's name: sell price, bank count, mastery, kills, cost, reward.
    /// <see cref="Icon"/> is one of the <see cref="WikiIcons"/> names; the UI picks the sprite.</summary>
    public sealed class WikiChip
    {
        public string Icon;
        public string Text;
        public int Tone;
        /// <summary>Opens that page when clicked (wiki pages only); with no <see cref="Icon"/>, its sprite is the chip's icon.</summary>
        public WikiEntry Link;
        public WikiChip(string icon, string text, int tone = 0, WikiEntry link = null) { Icon = icon; Text = text; Tone = tone; Link = link; }
    }

    public static class WikiIcons
    {
        public const string Coins = "coins", Bank = "bank", Mastery = "mastery", Kills = "kills", Xp = "xp";
    }

    /// <summary>A boxed number on a hover card with a short label under it ("+4" / "defence").</summary>
    public sealed class WikiStat
    {
        public string Value;
        public string Label;
        public int Tone;
        public WikiStat(string value, string label, int tone = 0) { Value = value; Label = label; Tone = tone; }
    }

    /// <summary>A progress bar on a hover card (an achievement's progress).</summary>
    public sealed class WikiProgress
    {
        public string Label;
        public double Current, Target;
        public WikiProgress(string label, double current, double target) { Label = label; Current = current; Target = target; }
        public double Fraction { get { return Target <= 0 ? 1 : Math.Max(0, Math.Min(1, Current / Target)); } }
    }

    public sealed class WikiSection
    {
        public string Title;
        public readonly List<WikiLine> Lines = new List<WikiLine>();
        /// <summary>Hover cards: numbers shown as boxes above the section's lines.</summary>
        public readonly List<WikiStat> Stats = new List<WikiStat>();
        public WikiSection(string title) { Title = title; }
        public WikiSection Add(string label, string value, WikiEntry link = null, int tone = 0) { Lines.Add(new WikiLine(label, value, link, tone)); return this; }
    }

    public sealed class WikiPage
    {
        public WikiEntry Entry;
        /// <summary>One or two sentences describing it.</summary>
        public string Summary;
        /// <summary>Line under the name; null = the entry's subtitle. Item hover cards set just the category.</summary>
        public string Subtitle;
        public readonly List<WikiSection> Sections = new List<WikiSection>();
        /// <summary>Hover cards: chips beside the name. Node pages: a row of chips under the name (skill, level, xp, mastery xp).</summary>
        public readonly List<WikiChip> Chips = new List<WikiChip>();
        /// <summary>Hover cards: one boxed line under the stats (a requirement, found / owned, a rank), or null.
        /// Label on the left, Value (may be empty) on the right; Tone colours it.</summary>
        public WikiLine Notice;
        /// <summary>Hover cards: a progress bar, or null.</summary>
        public WikiProgress Progress;

        internal WikiSection NewSection(string title)
        {
            var s = new WikiSection(title);
            Sections.Add(s);
            return s;
        }
    }

    /// <summary>
    /// In-game wiki, built from the content, so new content shows up with no extra work. Search is
    /// forgiving (any word order, plurals, small typos); pages mix the rules (sources, uses, levels,
    /// prices) with the player's own numbers (owned, gathered, kills, mastery).
    /// </summary>
    public sealed class Wiki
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
                foreach (var src in Completion.Sources(c, it.Id)) kw += " " + src;
                foreach (var s in c.SkillList)
                    foreach (var n in s.Nodes)
                        foreach (var i in n.Inputs)
                            if (i.ItemId == it.Id || UsesMaterial(n, it.Id)) { kw += " " + s.Name + " " + n.Name; break; }
                foreach (var sp in c.SpellList) foreach (var gl in sp.Glyphs) if (gl.ItemId == it.Id) kw += " magic spell " + sp.Name;
                if (it.Arrow != null) kw += " ranged ammo arrow bow";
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
                    Add(WikiKind.Node, n.Id, n.Name, s.Name + (s.Kind == SkillKind.Processing ? " recipe" : "") + " · level " + n.LevelRequired, s.Id, kw);
                }
            }
            foreach (var m in c.MonsterList)
            {
                var kw = "monster enemy combat";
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
        /// </summary>
        public List<WikiEntry> Search(string query, int max = 50)
        {
            var words = (query ?? "").ToLowerInvariant().Split(new[] { ' ', ',', '-' }, StringSplitOptions.RemoveEmptyEntries);
            var scored = new List<KeyValuePair<int, WikiEntry>>();
            for (int i = 0; i < Entries.Count; i++)
            {
                var e = Entries[i];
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

        // Overview rows a hover card keeps as plain lines, per kind (the rest become chips, stat boxes or the notice).
        static readonly Dictionary<WikiKind, string[]> TipRows = new Dictionary<WikiKind, string[]>
        {
            { WikiKind.Item, new[] { "Totem" } },
            { WikiKind.Node, new string[0] },
            { WikiKind.Monster, new string[0] },
            { WikiKind.Pet, new string[0] },
            { WikiKind.Skill, new string[0] },
            { WikiKind.Upgrade, new string[0] },
        };

        // Rows of a list section a card never shows: the page's sums and how-tos, and uses that only repeat what the
        // item is (combat gear is worn, combat food is eaten).
        static readonly string[] TipSkip = { "Selling it all", "Per action", "Combat gear", "Combat food" };

        /// <summary>
        /// The short version of a page for hover cards. Key numbers become <see cref="WikiPage.Chips"/> (sell price,
        /// bank count, mastery, kills, cost) and <see cref="WikiSection.Stats"/> boxes (bonuses, heals, action time,
        /// xp, monster stats, pickpocket odds); requirements, found / owned and rank become the one-line
        /// <see cref="WikiPage.Notice"/>. Lists (sources, uses, needs, gives, drops, nodes) keep at most
        /// <paramref name="perSection"/> rows as bare names (the hover card scrolls them), with a "+N more" row past
        /// that. Subtitle: category (and slot) / skill and role / "Monster" / "Pet · skill" / upgrade type + skill. No
        /// summary except upgrades, whose description is what they do. Null for an unknown entry or a kind without cards.
        /// </summary>
        public WikiPage Tip(WikiKind kind, string id, Game game, int perSection = int.MaxValue)
        {
            string[] rows;
            if (!TipRows.TryGetValue(kind, out rows)) return null;
            var e = Find(kind, id);
            if (e == null) return null;
            var st = game.State;
            var full = Page(e, game);
            var it = kind == WikiKind.Item ? c.Item(id) : null;
            var node = kind == WikiKind.Node ? FindNode(id) : null;
            var mon = kind == WikiKind.Monster ? c.Monster(id) : null;
            var pet = kind == WikiKind.Pet ? c.Pet(id) : null;
            var upgrade = kind == WikiKind.Upgrade ? c.Upgrade(id) : null;
            var skill = kind == WikiKind.Skill ? c.Skill(id) : null;
            var tip = new WikiPage
            {
                Entry = e,
                Summary = upgrade != null ? full.Summary
                    : it != null ? it.Description
                    : node != null ? node.Description
                    : mon != null ? mon.Description
                    : pet != null ? pet.Flavour
                    : null,
            };
            var top = new WikiSection(kind == WikiKind.Monster ? "Stats" : "Overview");
            tip.Sections.Add(top);
            foreach (var sec in full.Sections)
                if (sec.Title == "Overview" || sec.Title == "Stats")
                    foreach (var l in sec.Lines)
                        if (Array.IndexOf(rows, l.Label) >= 0) top.Lines.Add(Short(l));

            if (it != null) ItemTip(tip, top, it, game);
            if (node != null) NodeTip(tip, top, node, game);
            if (mon != null)
            {
                tip.Subtitle = "Monster";
                tip.Chips.Add(new WikiChip(WikiIcons.Kills, Format.Compact(st.Stats.Get(Stat.Kills(mon.Id)))));
                top.Stats.Add(new WikiStat(Format.Whole(mon.Hitpoints), "hitpoints"));
                top.Stats.Add(new WikiStat(Format.Whole(mon.MaxHit), "max hit", ToneBad));
                top.Stats.Add(new WikiStat(Format.Seconds(mon.AttackSeconds), "per attack"));
                string lockedWhy = Areas.Locked(c, st, mon);
                if (lockedWhy != null) tip.Notice = new WikiLine(lockedWhy, "", null, ToneBad);
            }
            if (pet != null)
            {
                var ps = c.Skill(pet.SkillId);
                string sn = ps != null ? ps.Name : pet.SkillId;
                tip.Subtitle = "Pet · " + sn;
                top.Stats.Add(new WikiStat("+" + Pct(pet.XpBonus), sn + " xp", ToneGood));
                top.Stats.Add(new WikiStat("~" + GameRules.PetAverageHours + "h", sn + " per drop"));
                PetRecord rec;
                tip.Notice = st.Pets.TryGetValue(pet.Id, out rec)
                    ? new WikiLine("Found " + rec.FoundUtc.ToString("d MMM yyyy", CultureInfo.InvariantCulture), "", null, ToneGood)
                    : new WikiLine("Not found yet", "", null, ToneBad);
            }
            if (skill != null)
            {
                var ss = st.Skill(skill.Id);
                tip.Subtitle = skill.Kind + " skill";
                top.Stats.Add(new WikiStat(ss.Level.ToString(), "level"));
                top.Stats.Add(ss.Level < XpTable.MaxLevel
                    ? new WikiStat(Format.Compact(XpTable.XpForLevel(ss.Level + 1) - ss.Xp), "xp to next")
                    : new WikiStat(Format.Compact(ss.Xp), "xp"));
                top.Stats.Add(new WikiStat(Format.Duration(st.Stats.Get(Stat.SkillSeconds(skill.Id))), "trained"));
                if (skill.HasRanks)
                {
                    var next = Ranks.Next(c, st, skill.Id);
                    tip.Notice = new WikiLine("Rank: " + Ranks.Current(c, st, skill.Id).Name, next != null ? "next: " + next.Name : "");
                }
            }
            if (upgrade != null) UpgradeTip(tip, upgrade, game);

            foreach (var sec in full.Sections)
            {
                if (sec.Title == "Overview" || sec.Title == "Stats" || sec.Title.StartsWith("Ranks", StringComparison.Ordinal)) continue;
                var keep = new WikiSection(sec.Title.StartsWith("Loot", StringComparison.Ordinal) ? "Loot" : sec.Title);
                if (node != null && (sec.Title == "Pickpocketing" || sec.Title == "Picking"))
                {
                    NodeOdds(keep, node, game);
                    tip.Sections.Add(keep);
                    continue;
                }
                var lines = new List<WikiLine>();
                if (node != null && sec.Title == "Needs")
                    foreach (var i in node.Inputs)
                        lines.Add(new WikiLine(i.Count + " × " + ItemName(i.ItemId), "", Find(WikiKind.Item, i.ItemId),
                            st.Bank.Count(i.ItemId) >= i.Count ? 0 : ToneBad));
                else
                    foreach (var l in sec.Lines)
                        if (Array.IndexOf(TipSkip, l.Label) < 0) lines.Add(new WikiLine(l.Label, "", l.Link, l.Tone));
                for (int i = 0; i < lines.Count && i < perSection; i++) keep.Lines.Add(lines[i]);
                if (lines.Count > perSection) keep.Add("+" + (lines.Count - perSection) + " more", "");
                tip.Sections.Add(keep);
            }
            tip.Sections.RemoveAll(x => x.Lines.Count == 0 && x.Stats.Count == 0);
            return tip;
        }

        void ItemTip(WikiPage tip, WikiSection top, ItemDef it, Game game)
        {
            var st = game.State;
            tip.Subtitle = it.Category.ToString();
            if (it.Category != ItemCategory.Currency) tip.Chips.Add(new WikiChip(WikiIcons.Coins, Format.Compact(it.SellValue) + "g"));
            tip.Chips.Add(new WikiChip(WikiIcons.Bank, Format.Compact(st.Bank.Count(it.Id))));
            var eq = it.Outfit == null && it.Glove == null ? it.Equip : null;
            if (eq != null)
            {
                tip.Subtitle += " · " + Gear.SlotName(eq.Slot);
                if (eq.Accuracy != 0) top.Stats.Add(new WikiStat("+" + eq.Accuracy, "accuracy", ToneGood));
                if (eq.Strength != 0) top.Stats.Add(new WikiStat("+" + eq.Strength, "max hit", ToneGood));
                if (eq.Defence != 0) top.Stats.Add(new WikiStat("+" + eq.Defence, "defence", ToneGood));
                tip.Notice = new WikiLine("Requires " + Gear.Requirement(c, eq), "", null, Gear.CanWear(c, st, it.Id) == null ? ToneGood : ToneBad);
                if (Gear.Worn(st, eq.Slot) == it.Id) top.Add("Wearing it", "", null, ToneGood);
            }
            if (it.Heal > 0) top.Stats.Add(new WikiStat("+" + Format.Whole(it.Heal), "HP healed when eaten", ToneGood));
            if (it.Stature > 0) top.Stats.Add(new WikiStat("+" + Format.Whole(it.Stature), "Stature when drunk", ToneGood));
            if (st.LockedItems.Contains(it.Id)) top.Add("Locked", "won't be sold", null, ToneGood);
            if (st.FoodItemId == it.Id) top.Add("Combat food", "equipped", null, ToneGood);
            if (st.TeaItemId == it.Id) top.Add("Thieving tea", "equipped", null, ToneGood);
        }

        void NodeTip(WikiPage tip, WikiSection top, NodeDef n, Game game)
        {
            var st = game.State;
            var s = c.Skill(n.SkillId);
            tip.Subtitle = (s != null ? s.Name : n.SkillId) + " · " + (n.Theft != null ? "pickpocket" : n.Plot ? "plot" : n.Inputs.Count > 0 ? "recipe" : "gathering");
            tip.Chips.Add(new WikiChip(WikiIcons.Mastery, st.Skill(n.SkillId).MasteryLevel(n.Id).ToString()));
            top.Stats.Add(new WikiStat(n.Plot ? Format.Duration(game.ActionSeconds(n)) : Format.Seconds(game.ActionSeconds(n)), n.Plot ? "to grow" : "per action", ToneGood));
            top.Stats.Add(new WikiStat("+" + Format.Whole(n.Xp), "xp", ToneGood));
            top.Stats.Add(new WikiStat("+" + Format.Whole(n.MasteryXpPerAction), "mastery xp", ToneGood));
            var rank = Ranks.Needed(c, n);
            tip.Notice = new WikiLine("Requires " + (s != null ? s.Name : n.SkillId) + " " + n.LevelRequired + (rank != null ? " · " + rank.Name + " rank" : ""), "", null,
                Ranks.NodeLock(c, st, n) == null ? ToneGood : ToneBad);
        }

        /// <summary>A pickpocket's or a forage node's odds as stat boxes.</summary>
        void NodeOdds(WikiSection keep, NodeDef n, Game game)
        {
            var st = game.State;
            var ss = st.Skill(n.SkillId);
            int m = ss.MasteryLevel(n.Id);
            if (n.Theft != null)
            {
                keep.Stats.Add(new WikiStat(Pct(TheftDef.Chance(n, ss.Level, m)), "success", ToneGood));
                keep.Stats.Add(new WikiStat(n.Theft.MinHit + "–" + n.Theft.MaxHit, "Stature if caught", ToneBad));
                keep.Stats.Add(new WikiStat(Format.Compact(st.Stats.Get(Stat.SkillFails(n.SkillId))), "times caught"));
            }
            else if (n.Forage != null)
            {
                keep.Stats.Add(new WikiStat(Pct(n.Forage.Clean(m)), "success", ToneGood));
                keep.Stats.Add(new WikiStat(Pct(n.Forage.Junk(m)), "junk chance", ToneBad));
            }
        }

        void UpgradeTip(WikiPage tip, UpgradeDef u, Game game)
        {
            var st = game.State;
            var s = c.Skill(u.SkillId);
            int lvl = st.UpgradeLevel(u.Id);
            tip.Subtitle = UpgradeDef.KindName(u.Kind) + (s != null ? " · " + s.Name : "");
            if (lvl >= u.MaxLevel)
            {
                tip.Notice = new WikiLine(u.MaxLevel == 1 ? "Owned" : "Maxed", "", null, ToneGood);
                return;
            }
            long cost = u.CostAt(lvl);
            tip.Chips.Add(new WikiChip(WikiIcons.Coins, Format.Compact(cost) + "g", st.Coins >= cost ? 0 : ToneBad));
            var need = new List<string>();
            bool met = true;
            if (s != null) { need.Add(s.Name + " " + u.LevelRequired); met &= st.Level(s.Id) >= u.LevelRequired; }
            var master = Ranks.Top(s);
            if (master != null && (u.Kind == UpgradeKind.Worker || u.Kind == UpgradeKind.Foreman))
            {
                need.Add(master.Name + " rank");
                met &= Ranks.Of(st, s.Id) >= master.Index;
            }
            var req = u.Requires != null ? c.Upgrade(u.Requires) : null;
            if (req != null) { need.Add(req.Name); met &= st.UpgradeLevel(req.Id) > 0; }
            tip.Notice = new WikiLine("Requires " + string.Join(" · ", need.ToArray()), u.MaxLevel > 1 ? "owned " + lvl + " / " + u.MaxLevel : "", null, met ? ToneGood : ToneBad);
            if (u.Materials.Count > 0)
            {
                var also = new WikiSection("Also costs");
                foreach (var m in u.Materials)
                    also.Add(Format.Whole(m.Count) + " × " + ItemName(m.ItemId), "", Find(WikiKind.Item, m.ItemId), st.Bank.Count(m.ItemId) >= m.Count ? 0 : ToneBad);
                tip.Sections.Add(also);
            }
        }

        /// <summary>
        /// Hover card for an achievement (achievements aren't wiki entries): the category as subtitle, the
        /// description as summary (it says what to do), the reward as a coin chip, then a progress bar, or the
        /// unlock date as the notice. Null for an unknown id.
        /// </summary>
        public WikiPage AchievementTip(string id, Game game)
        {
            var a = c.Achievement(id);
            if (a == null) return null;
            var st = game.State;
            var tip = new WikiPage { Entry = new WikiEntry { Id = a.Id, Name = a.Name, SkillId = a.SkillId }, Subtitle = a.Category + " achievement", Summary = a.Description };
            if (a.RewardCoins > 0) tip.Chips.Add(new WikiChip(WikiIcons.Coins, Format.Compact(a.RewardCoins) + "g"));
            DateTime when;
            if (st.Achievements.TryGetValue(a.Id, out when))
                tip.Notice = new WikiLine("Unlocked " + when.ToString("d MMM yyyy", CultureInfo.InvariantCulture), "", null, ToneGood);
            else
                tip.Progress = new WikiProgress("Progress", Math.Min(a.Value(st), a.Target), a.Target);
            return tip;
        }

        /// <summary>
        /// Hover card for a cosmetic (cosmetics aren't wiki entries): the slot as subtitle, the description as
        /// summary, then whether you have it (equipped / owned) as the notice, or its price as a coin chip (red while
        /// you can't afford it). Null for an unknown id.
        /// </summary>
        public WikiPage CosmeticTip(string id, Game game)
        {
            var cos = c.Cosmetic(id);
            if (cos == null) return null;
            var tip = new WikiPage { Entry = new WikiEntry { Id = cos.Id, Name = cos.Name }, Subtitle = cos.Slot.ToString(), Summary = cos.Description };
            if (game.EquippedCosmetic(cos.Slot) == cos) tip.Notice = new WikiLine("Equipped", "", null, ToneGood);
            else if (game.OwnsCosmetic(cos.Id)) tip.Notice = new WikiLine("Owned", "", null, ToneGood);
            else if (cos.Cost > 0)
            {
                bool afford = game.State.Coins >= cos.Cost;
                tip.Chips.Add(new WikiChip(WikiIcons.Coins, Format.Compact(cos.Cost) + "g", afford ? 0 : ToneBad));
                if (!afford) tip.Notice = new WikiLine("You can't afford it yet", "", null, ToneBad);
            }
            else tip.Notice = new WikiLine("Unlocked elsewhere", "");
            return tip;
        }

        /// <summary>Hover card for an item (see <see cref="Tip"/>).</summary>
        public WikiPage ItemTip(string itemId, Game game, int perSection = int.MaxValue) { return Tip(WikiKind.Item, itemId, game, perSection); }

        const int TipValueMax = 44;

        static WikiLine Short(WikiLine l)
        {
            if (l.Value == null || l.Value.Length <= TipValueMax) return l;
            int cut = l.Value.IndexOf(" (", StringComparison.Ordinal);
            if (cut <= 0) return l;
            return new WikiLine(l.Label, l.Value.Substring(0, cut).TrimEnd(), l.Link, l.Tone);
        }

        NodeDef FindNode(string id)
        {
            foreach (var s in c.SkillList) { var n = s.Node(id); if (n != null) return n; }
            return null;
        }

        static string Pct(double f) { return Format.Percent(f); }

        /// <summary>A "Current …" row (yours, with level, mastery and shop) with the base value under it.</summary>
        static void AddCurrent(WikiSection sec, string label, string current, string baseValue)
        {
            sec.Add(label, current);
            sec.Lines[sec.Lines.Count - 1].Base = baseValue;
        }

        /// <summary>"×2–4  ·  30% chance  ·  Common", or "×3  ·  always".</summary>
        static string DropText(Drop d)
        {
            var r = Rarity.Of(d);
            return Format.Qty(d) + (r == DropRarity.Always ? "  ·  always" : "  ·  " + Pct(d.Chance) + " chance  ·  " + Rarity.Name(r));
        }

        void ItemPage(WikiPage p, ItemDef it, Game g)
        {
            var st = g.State;
            p.Summary = it.Id == ItemIds.Coins
                ? "The currency. Earned by selling items and spent in the shop."
                : it.Outfit != null ? it.Name + " is a skilling outfit from the " + c.Skill(it.Outfit.SkillId).Name + " shop: one item that fills your head, body and legs slots."
                : it.Glove != null ? it.Name + " are skill gloves from the " + c.Skill(it.Glove.SkillId).Name + " shop, sold once you reach level " + Gloves.Level + " " + c.Skill(it.Glove.SkillId).Name + "."
                : it.Equip != null ? it.Name + " is gear you can wear in combat (" + Gear.SlotName(it.Equip.Slot).ToLowerInvariant() + " slot)."
                : it.Name + " is " + Article(it.Category.ToString().ToLowerInvariant()) + " item" + (it.Heal > 0 ? " you can eat in combat." : it.Stature > 0 ? ": a tea you drink while thieving to restore Stature." : ".");

            var o = p.NewSection("Overview");
            o.Add("Category", it.Category.ToString());
            if (it.Category != ItemCategory.Currency) o.Add("Sells for", it.SellValue + "g each");
            if (it.Heal > 0) o.Add("Heals", it.Heal + " HP when eaten in combat");
            if (it.Stature > 0) o.Add("Restores", it.Stature + " Stature when drunk while thieving");
            if (it.Totem != null)
            {
                var pi = Totems.PocketOf(st, it.Id);
                var pk = pi != null ? Totems.Stack(st, pi.Value) : null;
                bool on = pk != null && Totems.ActiveSlot(g.Content, st, it.Totem.Kind) == pi;
                o.Add("Totem", Totems.Describe(it.Totem) + (pk != null ? "  ·  " + Format.Whole(pk.Count) + " in " + Totems.PocketName(pi.Value).ToLowerInvariant()
                    + (on ? ", active, " + Format.Whole(pk.Charges) + " left" : ", waiting") : ""), null, on ? ToneGood : 0);
            }
            if (it.Arrow != null)
            {
                bool firing = Arrows.Firing(g.Content, st) == it;
                o.Add("Arrow", Arrows.Describe(it.Arrow) + "  ·  Ranged Lv " + it.Arrow.Level + (firing ? "  ·  your bow is firing these" : ""), null,
                    firing ? ToneGood : st.Level(SkillIds.Ranged) >= it.Arrow.Level ? 0 : ToneBad);
            }
            if (it.Outfit != null)
            {
                bool on = Gear.Worn(st, EquipSlot.Body) == it.Id;
                o.Add("Outfit", Outfits.Describe(c, it.Outfit) + (on ? "  ·  you're wearing it" : ""), Find(WikiKind.Skill, it.Outfit.SkillId), on ? ToneGood : 0);
                o.Add("Price", Format.Compact(it.Outfit.Cost) + "g in the shop");
            }
            else if (it.Glove != null)
            {
                bool on = Gear.Worn(st, EquipSlot.Gloves) == it.Id;
                o.Add("Perk", Gloves.Describe(it.Glove) + "  ·  " + c.Skill(it.Glove.SkillId).Name + (on ? "  ·  you're wearing them" : ""), Find(WikiKind.Skill, it.Glove.SkillId), on ? ToneGood : 0);
                o.Add("Price", Format.Compact(it.Glove.Cost) + "g in the shop at level " + Gloves.Level, null, st.Level(it.Glove.SkillId) >= Gloves.Level ? 0 : ToneBad);
            }
            else if (it.Equip != null)
            {
                var e = it.Equip;
                o.Add("Worn on", Gear.SlotName(e.Slot) + (Gear.Worn(st, e.Slot) == it.Id ? "  ·  you're wearing it" : ""), null, Gear.Worn(st, e.Slot) == it.Id ? ToneGood : 0);
                o.Add("Bonuses", Gear.Describe(e));
                string armourStyle = Gear.ArmourStyle(e);
                if (armourStyle != null) o.Add("Made for", (c.Skill(armourStyle) != null ? c.Skill(armourStyle).Name : armourStyle) + ": its accuracy and max hit only count with that style; its defence always does", Find(WikiKind.Skill, armourStyle));
                if (e.Slot == EquipSlot.Weapon && c.Skill(e.SkillId) != null)
                    o.Add("Combat style", c.Skill(e.SkillId).Name + ": " + Format.Seconds(CombatStyle.AttackSeconds(e.SkillId)) + " attacks, ×"
                        + CombatStyle.DamageMultiplier(e.SkillId).ToString("0.##", CultureInfo.InvariantCulture) + " max hit", Find(WikiKind.Skill, e.SkillId));
                o.Add("Requires", Gear.Requirement(c, e), e.SkillId != null ? Find(WikiKind.Skill, e.SkillId) : null, Gear.CanWear(c, st, it.Id) == null ? 0 : ToneBad);
            }
            long owned = st.Bank.Count(it.Id);
            o.Add("In your bank", Format.Whole(owned) + (owned > 0 && it.SellValue > 0 && it.Category != ItemCategory.Currency ? "  (worth " + Format.Compact(owned * it.SellValue) + "g)" : ""), null, owned > 0 ? ToneGood : 0);
            o.Add("Obtained in total", Format.Whole(st.Stats.Get(Stat.ItemGained(it.Id))));
            double sold = st.Stats.Get(Stat.ItemSold(it.Id));
            if (sold > 0) o.Add("Sold in total", Format.Whole(sold));
            double searched = st.Stats.Get(Stat.ItemSearched(it.Id));
            if (searched > 0) o.Add("Searched in total", Format.Whole(searched));
            bool found = Completion.HasItem(st, it.Id);
            o.Add("Completion log", found ? "Found" : "Not found yet", null, found ? ToneGood : ToneBad);

            var from = new WikiSection("Where to get it");
            if (it.Outfit != null) from.Add("Shop: " + c.Skill(it.Outfit.SkillId).Name, Format.Compact(it.Outfit.Cost) + "g", Find(WikiKind.Skill, it.Outfit.SkillId));
            if (it.Glove != null) from.Add("Shop: " + c.Skill(it.Glove.SkillId).Name, Format.Compact(it.Glove.Cost) + "g at level " + Gloves.Level, Find(WikiKind.Skill, it.Glove.SkillId));
            foreach (var s in c.SkillList)
                foreach (var n in s.Nodes)
                    // Foraging chances include the junk at your mastery (ForageDef.Loot).
                    foreach (var d in ForageDef.Loot(n, st.Skill(s.Id).MasteryLevel(n.Id)))
                        if (d.ItemId == it.Id && d.Label == null) // a labelled random drop ("Random fish") isn't a source of its icon item
                            from.Add(s.Name + ": " + n.Name, "Lv " + n.LevelRequired + "  ·  " + DropText(d) + (n.Forage != null ? " for you" : "") + "  ·  " + Format.Seconds(n.ActionSeconds),
                                Find(WikiKind.Node, n.Id), st.Level(s.Id) >= n.LevelRequired ? 0 : ToneBad);
            foreach (var m in c.MonsterList)
                foreach (var d in m.Drops)
                    if (d.ItemId == it.Id) from.Add("Dropped by " + m.Name, DropText(d), Find(WikiKind.Monster, m.Id));
            foreach (var box in c.ItemList)
                if (box.Contents != null)
                    foreach (var d in box.Contents)
                        if (d.ItemId == it.Id) from.Add("Searching a " + box.Name, DropText(d) + "  ·  from the bank", Find(WikiKind.Item, box.Id));
            foreach (var q in c.QuestList)
            {
                var ql = Find(WikiKind.Quest, q.Id);
                int qTone = Quests.IsDone(st, q.Id) ? ToneGood : 0;
                foreach (var i in q.Reward.Items)
                    if (i.ItemId == it.Id) from.Add("Quest: " + q.Name, Format.Whole(i.Count) + "x  ·  reward for finishing it", ql, qTone);
                var qp = Quests.Progress(st, q.Id);
                foreach (var step in q.Steps)
                {
                    foreach (var ch in step.Choices)
                        foreach (var i in ch.Reward.Items)
                            if (i.ItemId == it.Id)
                                from.Add("Quest: " + q.Name, Format.Whole(i.Count) + "x  ·  only if you choose \"" + ch.Label + "\"", ql,
                                    qp != null && qp.Choice != null ? (qp.Choice == ch.Id ? ToneGood : ToneBad) : 0);
                    if (step.Boss != null)
                        foreach (var d in step.Boss.Drops)
                            if (d.ItemId == it.Id) from.Add("Quest: " + q.Name, "dropped by " + step.Boss.Name + "  ·  " + DropText(d), ql, qTone);
                    if (step.Node != null)
                        foreach (var qo in step.Node.Outputs)
                            if (qo.ItemId == it.Id) from.Add("Quest: " + q.Name, step.Node.Name + "  ·  " + DropText(qo), ql, qTone);
                }
            }
            if (it.Id == ItemIds.Coins) from.Add("Selling items", "Shop → Sell, or from the bank");
            if (from.Lines.Count > 0) p.Sections.Add(from);

            var uses = new WikiSection("Used for");
            foreach (var s in c.SkillList)
                foreach (var n in s.Nodes)
                {
                    foreach (var i in n.Inputs)
                        if (i.ItemId == it.Id && !UsesMaterial(n, it.Id))
                            uses.Add(s.Name + ": " + n.Name, "needs " + i.Count + " per action  ·  Lv " + n.LevelRequired, Find(WikiKind.Node, n.Id));
                    foreach (var mo in n.Materials)
                        if (mo.ItemId == it.Id)
                            uses.Add(s.Name + ": " + n.Name, n.Inputs[0].Count + " per action, makes " + mo.Yield + "x  ·  Lv " + n.LevelRequired, Find(WikiKind.Node, n.Id));
                }
            foreach (var u in c.UpgradeList)
                foreach (var m in u.Materials)
                    if (m.ItemId == it.Id)
                        uses.Add("Shop: " + u.Name, m.Count + " needed  ·  " + c.Skill(u.SkillId).Name + " Lv " + u.LevelRequired,
                            Find(WikiKind.Upgrade, u.Id), st.UpgradeLevel(u.Id) > 0 ? ToneGood : 0);
            foreach (var sp in c.SpellList)
                foreach (var gl in sp.Glyphs)
                    if (gl.ItemId == it.Id)
                        uses.Add("Magic: " + sp.Name, gl.Count + " per cast  ·  Magic Lv " + sp.Level, Find(WikiKind.Skill, SkillIds.Magic),
                            st.Level(SkillIds.Magic) >= sp.Level ? 0 : ToneBad);
            foreach (var s in c.SkillList)
                foreach (var r in s.Ranks)
                    if (r.WorkplaceId == it.Id)
                        uses.Add(s.Name + ": become " + r.Name, "used up to claim the rank  ·  " + s.Name + " Lv " + r.Level, Find(WikiKind.Skill, s.Id),
                            Ranks.Of(st, s.Id) >= r.Index ? ToneGood : 0);
            foreach (var q in c.QuestList)
                foreach (var step in q.Steps)
                {
                    var ql = Find(WikiKind.Quest, q.Id);
                    int qTone = Quests.IsDone(st, q.Id) ? ToneGood : 0;
                    foreach (var i in step.Items)
                        if (i.ItemId == it.Id) uses.Add("Quest: " + q.Name, "hand in " + Format.Whole(i.Count) + "  ·  " + step.Objective, ql, qTone);
                    if (step.Node != null)
                        foreach (var i in step.Node.Inputs)
                            if (i.ItemId == it.Id) uses.Add("Quest: " + q.Name, "needs " + i.Count + " per action at " + step.Node.Name + "  ·  " + step.Count + " actions", ql, qTone);
                }
            if (it.Arrow != null) uses.Add("Ranged: ammo", "a bow fires the best arrow you have, one per shot  ·  Ranged Lv " + it.Arrow.Level, Find(WikiKind.Skill, SkillIds.Ranged),
                st.Level(SkillIds.Ranged) >= it.Arrow.Level ? 0 : ToneBad);
            if (it.Totem != null) uses.Add("XP boost", "wear the stack in a gear pocket (Gear window or bank): " + Totems.Describe(it.Totem));
            if (it.Outfit != null) uses.Add("Skilling outfit", Outfits.Describe(c, it.Outfit) + "  ·  wear it in your " + c.Skill(it.Outfit.SkillId).Name + " gear set (Gear window or bank)", Find(WikiKind.Skill, it.Outfit.SkillId));
            else if (it.Glove != null) uses.Add("Skill gloves", Gloves.Describe(it.Glove) + "  ·  wear them in your " + c.Skill(it.Glove.SkillId).Name + " gear set (Gear window or bank)", Find(WikiKind.Skill, it.Glove.SkillId));
            else if (it.Equip != null) uses.Add("Combat gear", Gear.Describe(it.Equip) + "  ·  Bank or Combat → Equipment");
            if (it.Stature > 0) uses.Add("Thieving tea", "restores " + it.Stature + " Stature" + (st.TeaItemId == it.Id ? "  ·  your current tea" : "  ·  drunk below " + (int)(GameRules.TeaThreshold * 100) + "% Stature"),
                Find(WikiKind.Skill, "thieving"), st.TeaItemId == it.Id ? ToneGood : 0);
            if (it.Heal > 0) uses.Add("Combat food", "heals " + it.Heal + " HP" + (st.FoodItemId == it.Id ? "  ·  your current food" : ""), null, st.FoodItemId == it.Id ? ToneGood : 0);
            if (it.Id == ItemIds.Coins)
                uses.Add("Shop upgrades", c.UpgradeList.Count + " upgrades: workers, tools and know-how");
            if (it.Contents != null) uses.Add("Search it", "from the bank: no skill or level needed, each one is used up");
            if (uses.Lines.Count > 0) p.Sections.Add(uses);

            if (it.Contents != null)
            {
                var inside = new WikiSection("Searching one gives");
                foreach (var d in it.Contents) inside.Add(ItemName(d.ItemId), DropText(d), Find(WikiKind.Item, d.ItemId));
                p.Sections.Add(inside);
            }
        }

        // ---------------- Topics ----------------

        /// <summary>Topic pages: id, title, extra words search matches on. Skill-type topics use the SkillKind name.</summary>
        static readonly string[][] Topics =
        {
            new[] { "gathering", "Gathering", "gather gatherer resources nodes" },
            new[] { "processing", "Processing", "process processor recipe craft make inputs" },
            new[] { "combat", "Combat", "fight fighting monster style melee ranged magic food gear hitpoints death reaper toll mark" },
            new[] { "mastery", "Mastery", "master node recipe double output keep materials faster action time milestone" },
        };
        public const string MasteryTopic = "mastery";

        /// <summary>The skill whose colour and icon stand for a skill-type topic, or null (Mastery has its own icon).</summary>
        public static string TopicSkill(GameContent c, string topicId)
        {
            if (topicId == "combat" && c.Skill(SkillIds.Melee) != null) return SkillIds.Melee;
            foreach (var s in c.SkillList) if (s.Kind.ToString().ToLowerInvariant() == topicId) return s.Id;
            return null;
        }

        void TopicPage(WikiPage p, string id, Game g)
        {
            if (id == MasteryTopic) { MasteryTopicPage(p, g); return; }
            SkillKind kind;
            try { kind = (SkillKind)Enum.Parse(typeof(SkillKind), id, true); }
            catch (ArgumentException) { return; }
            var st = g.State;
            var how = p.NewSection("How it works");
            switch (kind)
            {
                case SkillKind.Gathering:
                    p.Summary = "Gathering skills take resources from nodes (trees, rocks, fishing spots) without using anything up. Everything goes to the bank.";
                    how.Add("Nodes", "pick one on the skill's page; it repeats until you stop it");
                    how.Add("Levels", "higher-level nodes give rarer resources and more XP");
                    how.Add("Mastery", "each node has its own mastery: faster actions and a chance of double output", Find(WikiKind.Topic, MasteryTopic));
                    how.Add("Used for", "processing skills turn what you gather into bars, food and gear");
                    break;
                case SkillKind.Processing:
                    p.Summary = "Processing skills turn items from your bank into new items (bars, food, gear). Each recipe uses up its inputs every action.";
                    how.Add("Recipes", "each one lists its inputs; it stops when the bank runs out");
                    how.Add("Inputs", "come from gathering, combat drops, or other recipes");
                    how.Add("Mastery", "faster actions, double output, and from mastery 50 a chance to keep the inputs", Find(WikiKind.Topic, MasteryTopic));
                    break;
                case SkillKind.Combat:
                    p.Summary = "Combat is idle: you and a monster attack on your own timers until one falls. Kills train your combat style and Hitpoints and drop loot into the bank.";
                    how.Add("Style", "your weapon picks the style: Melee, Ranged or Magic");
                    how.Add("Gear", "accuracy and defence change your hit and dodge odds; strength raises your max hit");
                    how.Add("Food", "eaten automatically below " + (int)(GameRules.AutoEatThreshold * 100) + "% HP");
                    how.Add("Defeat", "the fight stops and your HP refills. Then the Reaper comes");
                    how.Add("The Reaper", "dressed for battle: give him one piece you wore (no fighting until you do); buy it back for "
                        + (int)(GameRules.ReaperTollShare * 100) + "% of its value");
                    how.Add("Reaper's Mark", "wearing nothing: −" + (int)(GameRules.ReaperMarkXpCut * 100) + "% combat xp for your next "
                        + (int)(GameRules.ReaperMarkSeconds / 60) + " minutes of fighting");
                    how.Add("Areas", "start in town; each new area opens after enough kills in the one before");
                    how.Add("Skill trees", "each style earns 1 skill point every " + GameRules.LevelsPerSkillPoint + " levels");
                    break;
                default:
                    p.Summary = kind + " skills.";
                    break;
            }
            var sk = p.NewSection(kind + " skills");
            foreach (var s in c.SkillList)
                if (s.Kind == kind)
                    sk.Add(s.Name, "Lv " + st.Level(s.Id), Find(WikiKind.Skill, s.Id));
            if (kind == SkillKind.Combat)
            {
                var ar = p.NewSection("Areas");
                foreach (var a in c.AreaList)
                {
                    var names = new List<string>();
                    foreach (var m in a.MonsterIds) { var md = c.Monster(m); names.Add(md != null ? md.Name : m); }
                    bool open = Areas.IsOpen(st, a);
                    ar.Add(a.Name, string.Join(", ", names.ToArray()) + (open ? "" : "  ·  locked"), null, open ? 0 : ToneBad);
                }
            }
        }

        void MasteryTopicPage(WikiPage p, Game g)
        {
            var st = g.State;
            p.Summary = "Every node and recipe has its own mastery level (1 to 99). Each action there gives mastery XP, and higher mastery makes that node better.";
            var how = p.NewSection("How it works");
            how.Add("Earning", "every action on a node gives mastery XP for that node only");
            how.Add("Double output", "+" + Pct(Mastery.DoubleChance(1)) + " per level  (" + Pct(Mastery.DoubleChance(99)) + " at 99)");
            how.Add("Action time", "−5% at mastery 25, 50 and 75; −20% at 99");
            how.Add("Keep materials", "recipes only: from mastery 50, up to " + Pct(Mastery.PreserveChance(99)) + " at 99");
            how.Add("Foraging", "the junk chance shrinks to nothing at mastery " + GameRules.ForageCleanMastery);
            how.Add("Pickpocketing", "+" + Pct(GameRules.TheftChancePerMastery) + " success per level");
            how.Add("Mastery tree", "the medal next to a node's mastery shows every step");
            var ms = p.NewSection("Milestones");
            foreach (int m in Mastery.Milestones)
                ms.Add("Mastery " + m, Mastery.Benefits(m, true));
            var best = new List<KeyValuePair<int, NodeDef>>();
            foreach (var s in c.SkillList)
                foreach (var n in s.Nodes)
                {
                    int lv = st.Skill(s.Id).MasteryLevel(n.Id);
                    if (lv > 1) best.Add(new KeyValuePair<int, NodeDef>(lv, n));
                }
            best.Sort((a, b) => b.Key.CompareTo(a.Key));
            var yours = p.NewSection("Your highest mastery");
            if (best.Count == 0) yours.Add("Nothing yet", "train any node to start");
            for (int i = 0; i < best.Count && i < 10; i++)
            {
                var n = best[i].Value;
                var sk = c.Skill(n.SkillId);
                yours.Add((sk != null ? sk.Name + ": " : "") + n.Name, "mastery " + best[i].Key + "  ·  " + Mastery.Benefits(best[i].Key, n.Inputs.Count > 0),
                    Find(WikiKind.Node, n.Id), best[i].Key >= 99 ? ToneGood : 0);
            }
        }

        void SkillPage(WikiPage p, SkillDef s, Game g)
        {
            var st = g.State;
            var ss = st.Skill(s.Id);
            p.Summary = s.Kind == SkillKind.Processing ? s.Name + " turns materials from your bank into new items."
                : s.Kind == SkillKind.Combat ? s.Name + " trains by fighting."
                : s.Kind == SkillKind.Quest ? s.Name + " trains by doing quest steps. It has no nodes of its own."
                : s.Name + " gathers resources from nodes.";
            var o = p.NewSection("Overview");
            o.Add("Type", s.Kind.ToString(), Find(WikiKind.Topic, s.Kind.ToString().ToLowerInvariant()));
            o.Add("Your level", ss.Level + " / " + XpTable.MaxLevel);
            o.Add("XP", Format.Whole(ss.Xp) + (ss.Level < XpTable.MaxLevel ? "  ·  " + Format.Whole(XpTable.XpForLevel(ss.Level + 1) - ss.Xp) + " to next level" : ""));
            o.Add("Actions done", Format.Whole(st.Stats.Get(Stat.SkillActions(s.Id))));
            o.Add("Time trained", Format.Duration(st.Stats.Get(Stat.SkillSeconds(s.Id))));
            if (c.UpgradesForSkill(s.Id).Count > 0) o.Add("Shop speed", "×" + g.Boosts(s.Id).SpeedMultiplier.ToString("0.##", CultureInfo.InvariantCulture));
            var pet = c.PetForSkill(s.Id);
            if (pet != null) o.Add("Pet", pet.Name + (st.Pets.ContainsKey(pet.Id) ? "  ·  found" : "  ·  not found yet"), Find(WikiKind.Pet, pet.Id), st.Pets.ContainsKey(pet.Id) ? ToneGood : 0);

            if (CombatStyle.IsStyle(s.Id))
            {
                p.Summary = s.Name + " is a combat style: wear a " + s.Name + " weapon to fight with it. It trains by fighting.";
                o.Add("Attacks every", Format.Seconds(CombatStyle.AttackSeconds(s.Id)) + "  ·  ×" + CombatStyle.DamageMultiplier(s.Id).ToString("0.##", CultureInfo.InvariantCulture) + " max hit");
                o.Add("Skill points", Talents.PointsFree(c, st, s.Id) + " to spend  ·  " + Talents.PointsSpent(c, st, s.Id) + " spent  ·  1 every "
                    + GameRules.LevelsPerSkillPoint + " levels", null, Talents.PointsFree(c, st, s.Id) > 0 ? ToneGood : 0);
                var ws = p.NewSection("Weapons");
                foreach (var it in c.ItemList)
                    if (it.Equip != null && it.Equip.Slot == EquipSlot.Weapon && it.Equip.SkillId == s.Id)
                        ws.Add(it.Name, "Lv " + it.Equip.Level + "  ·  " + Gear.Describe(it.Equip), Find(WikiKind.Item, it.Id), ss.Level >= it.Equip.Level ? 0 : ToneBad);
                var ts = p.NewSection("Skill tree (Combat → Skill trees)");
                foreach (var t in c.TalentsFor(s.Id))
                {
                    int rank = Talents.Rank(st, t.Id);
                    var req = c.Talent(t.Requires);
                    ts.Add(t.Name + "  " + rank + "/" + t.MaxRank, t.Describe(1) + " per rank" + (req != null ? "  ·  needs " + req.Name + " " + t.RequiresRank : ""), null, rank > 0 ? ToneGood : 0);
                }
                if (s.Id == SkillIds.Ranged && c.ArrowList.Count > 0)
                {
                    var firing = Arrows.Firing(c, st);
                    var ars = p.NewSection("Arrows (made in Fletching; a bow fires the best you have, no arrows, no Ranged)");
                    foreach (var a in c.ArrowList)
                        ars.Add(a.Name + (a == firing ? "  (firing)" : ""), "Lv " + a.Arrow.Level + "  ·  " + Arrows.Describe(a.Arrow) + "  ·  " + Format.Whole(st.Bank.Count(a.Id)) + " in the bank",
                            Find(WikiKind.Item, a.Id), ss.Level >= a.Arrow.Level ? (a == firing ? ToneGood : 0) : ToneBad);
                }
                if (s.Id == SkillIds.Magic && c.SpellList.Count > 0)
                {
                    var picked = Spells.Picked(c, st);
                    var sps = p.NewSection("Spells (Combat → Spell, uses glyphs from Inscription; no glyphs, no Magic)");
                    foreach (var sp in c.SpellList)
                    {
                        bool ok = ss.Level >= sp.Level;
                        sps.Add(sp.Name + (sp == picked ? "  (picked)" : ""), "Lv " + sp.Level + "  ·  " + Spells.Describe(c, sp), null, ok ? (sp == picked ? ToneGood : 0) : ToneBad);
                    }
                }
            }

            if (s.Kind == SkillKind.Quest && c.QuestList.Count > 0)
            {
                var qs = p.NewSection("Quests");
                foreach (var q in c.QuestList)
                    qs.Add(q.Name, Format.Whole(q.TotalXp) + " xp  ·  " + Quests.Status(c, st, q), Find(WikiKind.Quest, q.Id), Quests.IsDone(st, q.Id) ? ToneGood : 0);
            }
            if (s.HasRanks)
            {
                // Careers (Ranks.cs): apprentice, practitioner, master (or the skill's own names). Claimed on the skill page with a workplace.
                int at = Ranks.Of(st, s.Id);
                var rs = p.NewSection("Ranks (claim the next on the skill page)");
                foreach (var r in s.Ranks)
                    rs.Add(r.Name + (r.Index == at ? "  (you)" : ""),
                        (r.Index == 0 ? "where everyone starts" : "Lv " + r.Level + (r.WorkplaceId != null ? "  ·  needs a " + ItemName(r.WorkplaceId) : "")
                            + (r.Fee > 0 ? "  ·  " + Format.Whole(r.Fee) + "g guild fee" : "")) + "  ·  " + r.About,
                        r.WorkplaceId != null ? Find(WikiKind.Item, r.WorkplaceId) : null, r.Index <= at ? ToneGood : 0);
            }
            if (s.Nodes.Count > 0)
            {
                var ns = p.NewSection(s.Kind == SkillKind.Processing ? "Recipes" : "Nodes");
                foreach (var n in s.Nodes)
                {
                    bool ok = Ranks.NodeLock(c, st, n) == null;
                    var rank = Ranks.Needed(c, n);
                    ns.Add(n.Name, "Lv " + n.LevelRequired + (rank != null ? " " + rank.Name : "") + "  ·  " + Format.Seconds(n.ActionSeconds) + "  ·  " + Format.Whole(n.Xp) + " xp", Find(WikiKind.Node, n.Id), ok ? 0 : ToneBad);
                }
            }
            if (c.UpgradesForSkill(s.Id).Count > 0)
            {
                var us = p.NewSection("Shop upgrades");
                foreach (var u in c.UpgradesForSkill(s.Id))
                {
                    int lvl = st.UpgradeLevel(u.Id);
                    us.Add(u.Name, lvl >= u.MaxLevel ? (u.MaxLevel == 1 ? "owned" : "maxed") : u.CostAt(lvl) + "g  ·  Lv " + u.LevelRequired, Find(WikiKind.Upgrade, u.Id), lvl > 0 ? ToneGood : 0);
                }
            }
        }

        void NodePage(WikiPage p, NodeDef n, Game g)
        {
            var st = g.State;
            var s = c.Skill(n.SkillId);
            var ss = st.Skill(n.SkillId);
            int m = ss.MasteryLevel(n.Id);
            p.Summary = (n.Inputs.Count > 0 ? "A " + s.Name + " recipe." : "A " + s.Name + " node.") + " Every action gives XP and mastery for this " + (n.Inputs.Count > 0 ? "recipe." : "node.");
            // Skill, level needed and xp per action sit in a row of chips under the name, not in Overview.
            bool ok = ss.Level >= n.LevelRequired;
            p.Chips.Add(new WikiChip(null, s.Name, 0, Find(WikiKind.Skill, s.Id)));
            p.Chips.Add(new WikiChip(null, "Lv " + n.LevelRequired, ok ? ToneGood : ToneBad));
            p.Chips.Add(new WikiChip(WikiIcons.Xp, Format.Whole(n.Xp) + " xp"));
            p.Chips.Add(new WikiChip(WikiIcons.Mastery, Format.Whole(n.MasteryXpPerAction) + " xp"));
            var o = p.NewSection("Overview");
            // "Current" rows are yours (level, mastery, shop); Base is the same with none of that, for comparison.
            if (n.Plot) AddCurrent(o, "Current grow time", Format.Duration(g.ActionSeconds(n)), Format.Duration(n.ActionSeconds));
            else AddCurrent(o, "Current harvest speed", Format.Seconds(g.ActionSeconds(n)), Format.Seconds(n.ActionSeconds));
            var needRank = Ranks.Needed(c, n);
            if (needRank != null)
            {
                bool have = Ranks.Of(st, s.Id) >= needRank.Index;
                o.Add("Rank needed", needRank.Name + (have ? "" : "  ·  you are " + Ranks.Current(c, st, s.Id).Name), Find(WikiKind.Skill, s.Id), have ? ToneGood : ToneBad);
            }
            AddCurrent(o, "Current double output chance", Pct(g.DoubleChance(n)), Pct(Mastery.DoubleChance(1)));
            if (n.Inputs.Count > 0) AddCurrent(o, "Current keep materials chance", Pct(g.KeepChance(n)), Pct(Mastery.PreserveChance(1)));
            o.Add("Times done", Format.Whole(st.Stats.Get(Stat.NodeActions(n.Id))));
            if (n.Theft != null)
            {
                p.Summary = "A pickpocket target for " + s.Name + ". Success gives loot and XP; getting caught gives a quarter of the XP but costs Stature and stuns you. At 0 Stature you're knocked out for " + Format.Seconds(GameRules.KnockoutStunSeconds) + "; tea restores it.";
                var t = p.NewSection("Pickpocketing");
                AddCurrent(t, "Current success chance", Pct(TheftDef.Chance(n, ss.Level, m)), Pct(TheftDef.Chance(n, n.LevelRequired, 1)));
                t.Add("When caught", n.Theft.MinHit + "–" + n.Theft.MaxHit + " Stature (about " + Format.Whole(n.Theft.AverageHit(m)) + " for you; lower with mastery) and stunned for " + Format.Seconds(n.Theft.StunSeconds));
                t.Add("Times caught", Format.Whole(st.Stats.Get(Stat.SkillFails(s.Id))) + " (all " + s.Name + ")");
            }
            if (n.Forage != null)
            {
                var f = p.NewSection("Picking");
                AddCurrent(f, "Current success chance", Pct(n.Forage.Clean(m)), Pct(n.Forage.Clean(1)));
                f.Add("Junk chance", Pct(n.Forage.Junk(m)) + " for you: " + ItemName(n.Forage.JunkItemId) + " instead of the plant",
                    Find(WikiKind.Item, n.Forage.JunkItemId));
                f.Add("Junk so far", Format.Whole(st.Stats.Get(Stat.SkillJunk(s.Id))) + " (all " + s.Name + "); every pick gives XP and mastery");
            }

            if (n.Inputs.Count > 0)
            {
                var ins = p.NewSection("Needs");
                if (n.Materials.Count > 0)
                {
                    // Any one of the options (picked on the recipe's card); better ones make more per action.
                    var picked = g.Material(n);
                    foreach (var mo in n.Materials)
                        ins.Add(ItemName(mo.ItemId), n.Inputs[0].Count + " per action, makes " + mo.Yield + "x" + (mo == picked ? "  ·  in use" : ""),
                            Find(WikiKind.Item, mo.ItemId), st.Bank.Count(mo.ItemId) >= n.Inputs[0].Count ? ToneGood : ToneBad);
                }
                for (int k = n.Materials.Count > 0 ? 1 : 0; k < n.Inputs.Count; k++)
                {
                    var i = n.Inputs[k];
                    ins.Add(ItemName(i.ItemId), i.Count + " per action", Find(WikiKind.Item, i.ItemId), st.Bank.Count(i.ItemId) >= i.Count ? ToneGood : ToneBad);
                }
            }
            // Each output as "amount × name" with its chance per action (foraging: at your mastery, junk included).
            var outs = p.NewSection(n.Theft != null ? "Loot (per successful pickpocket)" : "Gives");
            foreach (var d in ForageDef.Loot(n, m))
            {
                string chance = d.Chance >= 1 ? "100%" : Pct(d.Chance);
                string qty = Format.Qty(d).Substring(1) + " × ";
                if (d.Label != null) { outs.Add(qty + d.Label, chance); continue; }
                outs.Add(qty + ItemName(d.ItemId), chance, Find(WikiKind.Item, d.ItemId));
            }
            if (n.Materials.Count > 0) outs.Add("Per action", g.Yield(n) + "x with " + ItemName(g.Material(n).ItemId) + " (pick the material on the recipe's card)");
        }

        void MonsterPage(WikiPage p, MonsterDef m, Game g)
        {
            var st = g.State;
            var area = c.AreaOf(m.Id);
            p.Summary = m.Name + " is a monster you can fight in Combat" + (area != null ? ", in the " + area.Name + "." : ".");
            var o = p.NewSection("Stats");
            if (area != null)
            {
                string lockedWhy = Areas.Locked(c, st, m);
                o.Add("Area", area.Name + (area.Leagues > 0 ? " (" + area.Leagues + " league" + (area.Leagues == 1 ? "" : "s") + " from town)" : " (in town)"),
                    null, lockedWhy == null ? 0 : ToneBad);
                if (lockedWhy != null) o.Add("Locked", lockedWhy.Substring(lockedWhy.IndexOf(':') + 2), null, ToneBad);
            }
            var match = CombatFormulas.MatchupOf(st, m);
            o.Add("Combat level", m.CombatLevel + " (yours: " + CombatStyle.Level(st) + ")", null,
                match == Matchup.Within ? ToneGood : match == Matchup.Beyond ? ToneBad : 0);
            o.Add("Hitpoints", m.Hitpoints.ToString());
            o.Add("Max hit", m.MaxHit.ToString());
            o.Add("Attacks every", Format.Seconds(m.AttackSeconds));
            o.Add("Attack level", m.AttackLevel.ToString());
            o.Add("Defence level", m.DefenceLevel.ToString());
            var style = c.Skill(CombatStyle.Of(c, st));
            o.Add("You hit it", Pct(CombatFormulas.PlayerHitChance(c, st, m)) + " of attacks, up to " + CombatFormulas.PlayerMaxHit(c, st)
                + (style != null ? " with " + style.Name : ""));
            o.Add("It hits you", Pct(CombatFormulas.MonsterHitChance(c, st, m)) + " of swings");
            o.Add("Time per kill", "about " + Format.Seconds(CombatFormulas.SecondsPerKill(c, st, m)) + " at your levels and gear");
            double kills = st.Stats.Get(Stat.Kills(m.Id));
            o.Add("Your kills", Format.Whole(kills), null, kills > 0 ? ToneGood : 0);
            var dr = p.NewSection("Drops");
            foreach (var d in m.Drops) dr.Add(ItemName(d.ItemId), DropText(d), Find(WikiKind.Item, d.ItemId));
        }

        /// <summary>Requirements, what each step asks (no story spoilers) and the rewards.</summary>
        void QuestPage(WikiPage p, QuestDef q, Game g)
        {
            var st = g.State;
            var giver = c.Npc(q.Giver);
            var area = c.Area(q.AreaId);
            p.Summary = q.Summary;
            var o = p.NewSection("Overview");
            o.Add("Given by", giver != null ? giver.Name + (giver.Title != null ? ", " + giver.Title : "") : q.Giver);
            o.Add("Where", area != null ? area.Name : q.AreaId);
            var status = Quests.Status(c, st, q);
            o.Add("Status", status == QuestStatus.Done ? "Done" : status == QuestStatus.InProgress ? "In progress" : status == QuestStatus.Ready ? "Ready to start" : "Locked",
                null, status == QuestStatus.Locked ? ToneBad : status == QuestStatus.Done ? ToneGood : 0);
            o.Add("Questing XP", Format.Whole(q.TotalXp));
            var req = p.NewSection("Requirements");
            foreach (var r in q.Requires)
            {
                string have = r.Have(st);
                WikiEntry link = r.Kind == RequirementKind.Skill ? Find(WikiKind.Skill, r.Id) : r.Kind == RequirementKind.Quest ? Find(WikiKind.Quest, r.Id) : null;
                req.Add(r.Describe(c), r.Met(c, st) ? "met" : have != null ? "you have " + have : "not yet", link, r.Met(c, st) ? ToneGood : ToneBad);
            }
            var steps = p.NewSection("Steps");
            for (int i = 0; i < q.Steps.Count; i++)
            {
                var s = q.Steps[i];
                string what = s.Kind == QuestStepKind.Node ? Format.Whole(s.Count) + " × " + s.Node.Name + " (" + Format.Duration(s.Count * s.Node.ActionSeconds) + "+)"
                    : s.Kind == QuestStepKind.Boss ? "Defeat " + s.Boss.Name
                    : s.Kind == QuestStepKind.Bring ? "Hand in items"
                    : s.Kind == QuestStepKind.Choice ? "Make a choice" : "Talk";
                var pr = Quests.Progress(st, q.Id);
                bool done = pr != null && (pr.Done || pr.Step > i);
                steps.Add((i + 1) + ". " + s.Objective, what, null, done ? ToneGood : 0);
            }
            var rw = p.NewSection("Rewards");
            foreach (var line in q.Reward.Describe(c)) rw.Add(line, "");
            foreach (var s in q.Steps)
                foreach (var ch in s.Choices)
                    foreach (var line in ch.Reward.Describe(c)) rw.Add(line, "if you " + ch.Label.ToLowerInvariant());
        }

        void PetPage(WikiPage p, PetDef pet, Game g)
        {
            var st = g.State;
            var s = c.Skill(pet.SkillId);
            p.Summary = pet.Flavour;
            var o = p.NewSection("Overview");
            o.Add("Skill", s != null ? s.Name : pet.SkillId, Find(WikiKind.Skill, pet.SkillId));
            o.Add("Bonus", "+" + Pct(pet.XpBonus) + " " + (s != null ? s.Name : "") + " XP");
            o.Add("Drop rate", "about 1 per " + GameRules.PetAverageHours + "h of training " + (s != null ? s.Name : "") + " (rolled every action, also offline)");
            PetRecord rec;
            if (st.Pets.TryGetValue(pet.Id, out rec))
                o.Add("Found", rec.FoundUtc.ToString("d MMM yyyy", CultureInfo.InvariantCulture) + " after " + Format.Duration(rec.SkillSeconds) + " of training" + (rec.FoundOffline ? " (offline)" : ""), null, ToneGood);
            else
                o.Add("Found", "Not yet  ·  " + Format.Duration(st.Stats.Get(Stat.SkillSeconds(pet.SkillId))) + " trained so far", null, ToneBad);
        }

        void UpgradePage(WikiPage p, UpgradeDef u, Game g)
        {
            var st = g.State;
            var s = c.Skill(u.SkillId);
            int lvl = st.UpgradeLevel(u.Id);
            p.Summary = u.Description + ".";
            var o = p.NewSection("Overview");
            o.Add("Skill", s.Name, Find(WikiKind.Skill, s.Id));
            o.Add("Type", UpgradeDef.KindName(u.Kind) + (u.Kind == UpgradeKind.Tool ? " (every tier you own stacks)" : u.Repeatable ? " (repeatable)" : ""));
            o.Add("Level needed", s.Name + " " + u.LevelRequired, null, st.Level(s.Id) >= u.LevelRequired ? ToneGood : ToneBad);
            var master = Ranks.Top(s);
            if (master != null && (u.Kind == UpgradeKind.Worker || u.Kind == UpgradeKind.Foreman))
                o.Add("Rank needed", master.Name + ": only a master hires", Find(WikiKind.Skill, s.Id),
                    Ranks.Of(st, s.Id) >= master.Index ? ToneGood : ToneBad);
            if (u.Requires != null)
            {
                var req = c.Upgrade(u.Requires);
                o.Add("Requires", req.Name, Find(WikiKind.Upgrade, req.Id), st.UpgradeLevel(req.Id) > 0 ? ToneGood : ToneBad);
            }
            o.Add("Owned", u.MaxLevel == 1 ? (lvl > 0 ? "Yes" : "No") : lvl + " / " + u.MaxLevel, null, lvl > 0 ? ToneGood : 0);
            if (lvl < u.MaxLevel) o.Add(u.MaxLevel > 1 ? "Next level costs" : "Costs", Format.Whole(u.CostAt(lvl)) + "g");
            foreach (var m in u.Materials)
            {
                long own = st.Bank.Count(m.ItemId);
                o.Add("Also costs", Format.Whole(m.Count) + " " + Format.Plural(ItemName(m.ItemId), m.Count),
                    Find(WikiKind.Item, m.ItemId), lvl > 0 ? 0 : own >= m.Count ? ToneGood : ToneBad);
            }
            if (u.MaxLevel > 1)
            {
                long all = 0;
                for (int i = lvl; i < u.MaxLevel; i++) all += u.CostAt(i);
                o.Add("Cost to max", Format.Whole(all) + "g");
            }
            var b = g.Boosts(s.Id);
            if (u.Kind == UpgradeKind.Thrift) o.Add("Your shop keep chance", Pct(b.KeepChance));
            else if (u.Kind == UpgradeKind.Surplus) o.Add("Your shop double chance", Pct(b.DoubleChance));
            else if (u.Kind == UpgradeKind.Foreman)
            {
                var node = g.ForemanNode(s.Id);
                o.Add("Your " + s.ForemanWord, g.ForemanStatus(s.Id), node == null ? null : Find(WikiKind.Node, node.Id), g.ForemanWorking(s.Id) ? ToneGood : 0);
                if (node != null && g.ForemanWorking(s.Id))
                    o.Add("Trip time", Format.Seconds(g.ForemanSeconds(node)));
            }
            else o.Add("Your " + s.Name + " speed", "×" + b.SpeedMultiplier.ToString("0.##", CultureInfo.InvariantCulture));
        }

        static string Article(string word)
        {
            return ("aeiou".IndexOf(word[0]) >= 0 ? "an " : "a ") + word;
        }
    }
}
