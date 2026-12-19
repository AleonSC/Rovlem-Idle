using System;
using System.Collections.Generic;
using System.IO;
using System.Text;

namespace Lemrov
{
    /// <summary>
    /// Writes the item web's data (Tools/ItemWeb/index.html reads it): every item, the hubs that aren't items
    /// (skills, monsters, quests, shop upgrades, spells, gods, the shop) and one edge per link, from what goes in to
    /// what comes out. Edge kinds: craft, gather, drop, contains, reward, buy, use.
    /// </summary>
    static class ItemWeb
    {
        static readonly List<string> edges = new List<string>();
        static readonly List<string> recipes = new List<string>();
        static readonly HashSet<string> sourced = new HashSet<string>();
        static readonly List<string> hubRows = new List<string>();
        static readonly HashSet<string> hubs = new HashSet<string>();

        static string Q(string s)
        {
            if (s == null) return "null";
            var b = new StringBuilder("\"");
            foreach (var ch in s)
            {
                if (ch == '"' || ch == '\\') b.Append('\\').Append(ch);
                else if (ch < 32) b.Append(' ');
                else b.Append(ch);
            }
            return b.Append('"').ToString();
        }

        static void Hub(string id, string name, string kind, string info)
        {
            if (hubs.Add(id)) hubRows.Add("{\"id\":" + Q(id) + ",\"name\":" + Q(name) + ",\"kind\":" + Q(kind) + ",\"info\":" + Q(info) + "}");
        }

        /// <summary>One link. recipe: index into recipes (-1 none); count: how many of from it takes (0 unknown);
        /// skill/level: what you need to follow it (null: nothing).</summary>
        static void Edge(string from, string to, string kind, string label, int recipe = -1, long count = 0, string skill = null, int level = 0)
        {
            if (from == null || to == null) return;
            sourced.Add(to);
            edges.Add("[" + Q(from) + "," + Q(to) + "," + Q(kind) + "," + Q(label) + "," + recipe + "," + count + "," + Q(skill) + "," + level + "]");
        }

        // [id, count, extra]: extra 1 = not a per-action cost (another material option, a stock animal, feed, an optional supply).
        static string Stacks(IEnumerable<KeyValuePair<string, long>> list, HashSet<string> extra)
        {
            var parts = new List<string>();
            foreach (var kv in list) parts.Add("[" + Q(kv.Key) + "," + kv.Value + "," + (extra.Contains(kv.Key) ? 1 : 0) + "]");
            return "[" + string.Join(",", parts) + "]";
        }

        // An item with a use of its own (worn, eaten, drunk, lit, placed, searched...), so nothing has to consume it.
        static bool SelfUse(ItemDef it)
        {
            return it.Equip != null || it.Heal > 0 || it.Stature > 0 || it.Potion != null || it.Totem != null || it.Arrow != null
                || it.Outfit != null || it.Glove != null || it.Jewel != null || it.Stealth > 0 || it.Incense != null
                || it.Dedication != null || it.Furniture != null || it.RibbonOf != null || it.Contents != null || it.Unique
                || it.Id == ItemIds.Coins;
        }

        static IEnumerable<string> Ids(Drop d)
        {
            if (d.OneOf != null) foreach (var x in d.OneOf) yield return x;
            else if (d.ItemId != null) yield return d.ItemId;
        }

        static void Node(GameContent c, SkillDef s, NodeDef n, string prefix)
        {
            string label = prefix + s.Name + ": " + n.Name + " (Lv " + n.LevelRequired + ")";
            var ins = new List<KeyValuePair<string, long>>();
            Action<string, long> add = (id, count) =>
            {
                if (id == null) return;
                foreach (var kv in ins) if (kv.Key == id) return;
                ins.Add(new KeyValuePair<string, long>(id, count));
            };
            foreach (var i in n.Inputs) add(i.ItemId, i.Count);
            int before = ins.Count;
            foreach (var m in n.Materials) add(m.ItemId, n.Inputs.Count > 0 ? n.Inputs[0].Count : 1);
            add(n.Seed, 1);
            var extra = new HashSet<string>();
            for (int k = before; k < ins.Count; k++) if (ins[k].Key != n.Seed || n.Perennial) extra.Add(ins[k].Key); // a fruit tree's seed is planted once
            foreach (var x in new[] { n.Stock, n.Feed, n.Supply }) if (x != null && !extra.Contains(x)) { bool had = false; foreach (var kv in ins) if (kv.Key == x) had = true; if (!had) extra.Add(x); add(x, 1); }
            var outs = new List<string>();
            var outRows = new List<string>();
            foreach (var d in n.Outputs)
            {
                var ids = new List<string>(Ids(d));
                foreach (var x in ids)
                {
                    if (outs.Contains(x)) continue;
                    outs.Add(x);
                    outRows.Add("[" + Q(x) + "," + d.Min + "," + d.Max + "," + (d.Chance / ids.Count).ToString(System.Globalization.CultureInfo.InvariantCulture) + "]");
                }
            }
            if (n.Burns && !outs.Contains(Burning.ItemId)) outs.Add(Burning.ItemId);
            int r = recipes.Count;
            recipes.Add("{\"skill\":" + Q(s.Id) + ",\"name\":" + Q(prefix + n.Name) + ",\"lv\":" + n.LevelRequired + ",\"sec\":"
                + n.ActionSeconds.ToString(System.Globalization.CultureInfo.InvariantCulture) + ",\"ins\":" + Stacks(ins, extra) + ",\"outs\":[" + string.Join(",", outRows) + "]}");
            if (n.SiftsSeeds)
                foreach (var crop in Sifting.Crops(c))
                    if (crop.Seed != null) { SkillHub(s); Edge("skill:" + s.Id, crop.Seed, "gather", label, r, 0, s.Id, n.LevelRequired); }
            if (ins.Count == extra.Count) // nothing used up every action: gathered (an optional supply still links in)
            {
                SkillHub(s);
                foreach (var o in outs) Edge("skill:" + s.Id, o, "gather", label, r, 0, s.Id, n.LevelRequired);
            }
            foreach (var a in ins) foreach (var o in outs) Edge(a.Key, o, "craft", label, r, a.Value, s.Id, n.LevelRequired);
        }

        static void SkillHub(SkillDef s) { Hub("skill:" + s.Id, s.Name, "skill", s.Kind + " skill"); }

        static void Main(string[] args)
        {
            var c = ContentDb.CreateDefault();
            var items = new List<string>();
            foreach (var it in c.ItemList)
                items.Add("{\"id\":" + Q(it.Id) + ",\"name\":" + Q(it.Name) + ",\"cat\":" + Q(it.Category.ToString())
                    + ",\"sell\":" + it.SellValue + ",\"desc\":" + Q(it.Description) + ",\"self\":" + (SelfUse(it) ? "true" : "false") + "}");
            var skills = new List<string>();
            foreach (var s in c.SkillList) skills.Add("{\"id\":" + Q(s.Id) + ",\"name\":" + Q(s.Name) + ",\"color\":" + Q(s.Color) + "}");

            foreach (var s in c.SkillList)
            {
                foreach (var n in s.Nodes) Node(c, s, n, "");
                foreach (var n in s.QuestNodes) Node(c, s, n, "Quest · ");
            }
            foreach (var s in c.SkillList)
                foreach (var n in s.Nodes)
                {
                    if (n.Rare == null || n.Stock == null) continue;
                    NodeDef rare = null;
                    foreach (var x in s.Nodes) if (x.Id == n.Rare) rare = x;
                    if (rare != null && rare.Stock != null)
                        Edge(n.Stock, rare.Stock, "craft", s.Name + ": a pair in the breeding pen may have one (not used up)", -1, 0, s.Id, rare.LevelRequired);
                }
            foreach (var m in c.MonsterList)
            {
                Hub("mon:" + m.Id, m.Name, "monster", "Combat Lv " + m.CombatLevel + " · " + m.Hitpoints + " HP");
                foreach (var d in m.Drops)
                    foreach (var x in Ids(d)) Edge("mon:" + m.Id, x, "drop", "Dropped by " + m.Name + " (" + Math.Round(d.Chance * 100, 2) + "%)", -1, 0, "combat", m.CombatLevel);
            }
            foreach (var box in c.ItemList)
                if (box.Contents != null)
                    foreach (var d in box.Contents) foreach (var x in Ids(d)) Edge(box.Id, x, "contains", "Searching " + box.Name);
            foreach (var u in c.UpgradeList)
            {
                if (u.Materials.Count == 0) continue;
                Hub("up:" + u.Id, u.Name, "upgrade", c.Skill(u.SkillId).Name + " Lv " + u.LevelRequired);
                foreach (var m in u.Materials) Edge(m.ItemId, "up:" + u.Id, "use", m.Count + " for shop upgrade", -1, m.Count);
            }
            foreach (var sp in c.SpellList)
            {
                if (sp.Glyphs.Count == 0) continue;
                Hub("spell:" + sp.Id, sp.Name, "spell", "Magic Lv " + sp.Level);
                foreach (var g in sp.Glyphs) Edge(g.ItemId, "spell:" + sp.Id, "use", g.Count + " per cast", -1, g.Count, "magic", sp.Level);
            }
            foreach (var god in c.GodList)
            {
                Hub("god:" + god.Id, god.Name, "god", "Devotion Lv " + god.Level);
                foreach (var o in god.Offerings) Edge(o.ItemId, "god:" + god.Id, "use", "Offering, +" + o.Favor + " favor", -1, 1);
                Edge("god:" + god.Id, god.RelicId, "drop", "Rare find while burning for " + god.Name, -1, 0, Devotion.SkillId, god.Level);
            }
            foreach (var q in c.QuestList)
            {
                string qid = "quest:" + q.Id;
                Hub(qid, q.Name, "quest", q.Summary);
                foreach (var i in q.Reward.Items) Edge(qid, i.ItemId, "reward", "Quest reward");
                foreach (var st in q.Steps)
                {
                    foreach (var i in st.Items) Edge(i.ItemId, qid, "use", "Hand in " + i.Count, -1, i.Count);
                    foreach (var ch in st.Choices) foreach (var i in ch.Reward.Items) Edge(qid, i.ItemId, "reward", "Choice: " + ch.Label);
                    if (st.Boss != null)
                        foreach (var d in st.Boss.Drops) foreach (var x in Ids(d)) Edge(qid, x, "drop", "Boss " + st.Boss.Name);
                }
            }
            foreach (var it in c.ItemList)
            {
                long cost = it.Outfit != null ? it.Outfit.Cost : it.Glove != null ? it.Glove.Cost : it.ShopPrice;
                if (cost <= 0) continue;
                Hub("hub:shop", "Shop", "shop", "Bought with coins");
                Edge("hub:shop", it.Id, "buy", "Shop: " + cost + "g");
            }
            foreach (var it in c.WishOrbList)
            {
                Hub("hub:any", "Any action", "skill", "A very rare find on any action");
                Edge("hub:any", it.Id, "drop", "Very rare find on any action");
            }
            foreach (var o in ReaperHall.Offers)
                if (o.Gives != null && c.Item(o.Gives) != null)
                {
                    Hub("hub:hall", "Reaper's Hall", "shop", "Bought with souls");
                    Edge("hub:hall", o.Gives, "buy", "Reaper's Hall: " + o.Price + " souls");
                }
            foreach (var cr in Composting.Recipes) Edge(cr.ItemId, Composting.ItemId, "craft", "Compost bin (" + cr.Count + " → 1)", -1, cr.Count);

            File.WriteAllText(args[0], "{\"items\":[" + string.Join(",", items) + "],\"skills\":[" + string.Join(",", skills)
                + "],\"hubs\":[" + string.Join(",", hubRows) + "],\"recipes\":[" + string.Join(",", recipes)
                + "],\"edges\":[" + string.Join(",", edges) + "]}");
            Console.WriteLine(c.ItemList.Count + " items, " + hubRows.Count + " hubs, " + recipes.Count + " recipes, " + edges.Count + " edges -> " + args[0]);

            // --check: every item must come from somewhere the web knows about (CI runs this).
            if (Array.IndexOf(args, "--check") < 0) return;
            var orphans = new List<string>();
            foreach (var it in c.ItemList) if (!sourced.Contains(it.Id)) orphans.Add(it.Id);
            if (orphans.Count == 0) { Console.WriteLine("ITEM SOURCES OK"); return; }
            Console.WriteLine("Items with no source (no recipe, drop, reward, shop or container gives them): " + string.Join(", ", orphans));
            Console.WriteLine("Give each one a source, or, if it comes from a system the item web doesn't read yet, add that to Tools/ItemWeb/ItemWeb.cs.");
            Environment.Exit(1);
        }
    }
}
