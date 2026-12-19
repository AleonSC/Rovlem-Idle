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

        static void Edge(string from, string to, string kind, string label)
        {
            if (from == null || to == null) return;
            edges.Add("[" + Q(from) + "," + Q(to) + "," + Q(kind) + "," + Q(label) + "]");
        }

        static IEnumerable<string> Ids(Drop d)
        {
            if (d.OneOf != null) foreach (var x in d.OneOf) yield return x;
            else if (d.ItemId != null) yield return d.ItemId;
        }

        static void Node(GameContent c, SkillDef s, NodeDef n, string prefix)
        {
            string label = prefix + s.Name + ": " + n.Name + " (Lv " + n.LevelRequired + ")";
            var ins = new List<string>();
            foreach (var i in n.Inputs) ins.Add(i.ItemId);
            foreach (var m in n.Materials) ins.Add(m.ItemId);
            ins.Add(n.Seed); ins.Add(n.Stock); ins.Add(n.Feed); ins.Add(n.Supply);
            if (n.SiftsSeeds)
                foreach (var crop in Sifting.Crops(c))
                    if (crop.Seed != null) { Hub("skill:" + s.Id, s.Name, "skill", ""); Edge("skill:" + s.Id, crop.Seed, "gather", label); }
            var outs = new List<string>();
            foreach (var d in n.Outputs) foreach (var x in Ids(d)) if (!outs.Contains(x)) outs.Add(x);
            if (n.Burns) outs.Add(Burning.ItemId);
            var uniqueIns = new List<string>();
            foreach (var x in ins) if (x != null && !uniqueIns.Contains(x)) uniqueIns.Add(x);
            if (uniqueIns.Count == 0)
            {
                Hub("skill:" + s.Id, s.Name, "skill", "");
                foreach (var o in outs) Edge("skill:" + s.Id, o, "gather", label);
            }
            else
                foreach (var a in uniqueIns) foreach (var o in outs) Edge(a, o, "craft", label);
        }

        static void Main(string[] args)
        {
            var c = ContentDb.CreateDefault();
            var items = new List<string>();
            foreach (var it in c.ItemList)
                items.Add("{\"id\":" + Q(it.Id) + ",\"name\":" + Q(it.Name) + ",\"cat\":" + Q(it.Category.ToString())
                    + ",\"sell\":" + it.SellValue + ",\"desc\":" + Q(it.Description) + "}");

            foreach (var s in c.SkillList)
            {
                foreach (var n in s.Nodes) Node(c, s, n, "");
                foreach (var n in s.QuestNodes) Node(c, s, n, "Quest · ");
            }
            foreach (var m in c.MonsterList)
            {
                Hub("mon:" + m.Id, m.Name, "monster", "Combat Lv " + m.CombatLevel + " · " + m.Hitpoints + " HP");
                foreach (var d in m.Drops)
                    foreach (var x in Ids(d)) Edge("mon:" + m.Id, x, "drop", "Dropped by " + m.Name + " (" + Math.Round(d.Chance * 100, 2) + "%)");
            }
            foreach (var box in c.ItemList)
                if (box.Contents != null)
                    foreach (var d in box.Contents) foreach (var x in Ids(d)) Edge(box.Id, x, "contains", "Searching " + box.Name);
            foreach (var u in c.UpgradeList)
            {
                if (u.Materials.Count == 0) continue;
                Hub("up:" + u.Id, u.Name, "upgrade", c.Skill(u.SkillId).Name + " Lv " + u.LevelRequired);
                foreach (var m in u.Materials) Edge(m.ItemId, "up:" + u.Id, "use", m.Count + " for shop upgrade");
            }
            foreach (var sp in c.SpellList)
            {
                if (sp.Glyphs.Count == 0) continue;
                Hub("spell:" + sp.Id, sp.Name, "spell", "Magic Lv " + sp.Level);
                foreach (var g in sp.Glyphs) Edge(g.ItemId, "spell:" + sp.Id, "use", g.Count + " per cast");
            }
            foreach (var god in c.GodList)
            {
                Hub("god:" + god.Id, god.Name, "god", "Devotion Lv " + god.Level);
                foreach (var o in god.Offerings) Edge(o.ItemId, "god:" + god.Id, "use", "Offering, +" + o.Favor + " favor");
            }
            foreach (var q in c.QuestList)
            {
                string qid = "quest:" + q.Id;
                Hub(qid, q.Name, "quest", q.Summary);
                foreach (var i in q.Reward.Items) Edge(qid, i.ItemId, "reward", "Quest reward");
                foreach (var st in q.Steps)
                {
                    foreach (var i in st.Items) Edge(i.ItemId, qid, "use", "Hand in " + i.Count);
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
            foreach (var cr in Composting.Recipes) Edge(cr.ItemId, Composting.ItemId, "craft", "Compost bin (" + cr.Count + " → 1)");

            File.WriteAllText(args[0], "{\"items\":[" + string.Join(",", items) + "],\"hubs\":[" + string.Join(",", hubRows)
                + "],\"edges\":[" + string.Join(",", edges) + "]}");
            Console.WriteLine(c.ItemList.Count + " items, " + hubRows.Count + " hubs, " + edges.Count + " edges -> " + args[0]);
        }
    }
}
