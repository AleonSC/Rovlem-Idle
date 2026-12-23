// The right page's texts for the built album, from the game's own Core (Wiki.LogWays, LogFacts), as built.js reads them.
// From the repo root: mcs -out:dump.exe $(find Assets/Scripts/Core -name '*.cs') mockups/completion-rework/built-dump.cs
// then: mono dump.exe [all] > mockups/completion-rework/built-data.js
using System;
using System.Collections.Generic;
using System.Text;
using Lemrov;

static class Dump
{
    static string Q(string s) { return s == null ? "null" : "\"" + s.Replace("\\", "\\\\").Replace("\"", "\\\"") + "\""; }

    /// <summary>The sprite Art.ForWiki shows for a link: a recipe without art of its own shows what it makes.</summary>
    static string Pic(GameContent c, WikiEntry e)
    {
        if (e == null) return null;
        if (e.Kind == WikiKind.Node && !System.IO.File.Exists("Assets/Resources/Art/Nodes/" + e.Id + ".png"))
            foreach (var sk in c.SkillList) foreach (var n in sk.Nodes) if (n.Id == e.Id && n.Outputs.Count > 0) return "Items/" + n.Outputs[0].ItemId;
        return e.Kind + "s/" + e.Id;
    }

    static void Main(string[] args)
    {
        var o = new System.IO.StreamWriter(Console.OpenStandardOutput(), new UTF8Encoding(false));
        var c = ContentDb.CreateDefault();
        var g = new Game(c, GameState.CreateNew("p1", "Rovlem", new DateTime(2026, 9, 23, 0, 0, 0, DateTimeKind.Utc)));
        var w = new Wiki(c);
        // Example numbers, the longest a facts row has to hold among them.
        g.GainItem("sapphire", 214); g.SellItem("sapphire", 183);
        g.GainItem("bones", 1234567);
        g.State.Stats.Add(Stat.Kills("goblin"), 1284);
        foreach (var p in c.PetList) g.State.Pets[p.Id] = new PetRecord { FoundUtc = new DateTime(2026, 12, 23, 0, 0, 0, DateTimeKind.Utc), SkillSeconds = 3600 * 131.6 };
        var list = new List<KeyValuePair<WikiKind, string>>();
        foreach (var it in c.ItemList) list.Add(new KeyValuePair<WikiKind, string>(WikiKind.Item, it.Id));
        foreach (var p in c.PetList) list.Add(new KeyValuePair<WikiKind, string>(WikiKind.Pet, p.Id));
        foreach (var m in c.MonsterList) list.Add(new KeyValuePair<WikiKind, string>(WikiKind.Monster, m.Id));
        var few = new HashSet<string> { "sapphire", "ruby", "goblin", "astral_titan", "pet_mining", "wish_orb_3", "golden_hen", "coins", "bones", "reapers_scythe" };
        var chapters = new List<string>();
        for (int i = 0; i < LogChapters.Count; i++) chapters.Add(Q(LogChapters.Name((LogChapter)i)) + ":" + Q(LogChapters.Title((LogChapter)i)));
        o.Write("const TITLES={" + string.Join(",", chapters.ToArray()) + "},PAGES={\n");
        foreach (var e in list)
        {
            if (args.Length == 0 && !few.Contains(e.Value)) continue;
            var it = e.Key == WikiKind.Item ? c.Item(e.Value) : null;
            string text = it != null ? it.Description : e.Key == WikiKind.Pet ? c.Pet(e.Value).Flavour : c.Monster(e.Value).Description;
            var facts = new List<string>(); foreach (var f in w.LogFacts(e.Key, e.Value, g)) facts.Add("[" + Q(f.Value) + "," + Q(f.Label) + "]");
            var ways = new List<string>(); foreach (var x in w.LogWays(e.Key, e.Value, g)) ways.Add("[" + Q(x.Name) + "," + Q(x.Note) + "," + Q(Pic(c, x.Link)) + "]");
            var drops = new List<string>(); if (e.Key == WikiKind.Monster) foreach (var d in c.Monster(e.Value).Drops) if (!drops.Contains(Q(d.ItemId))) drops.Add(Q(d.ItemId));
            o.Write(Q(e.Value) + ":{kind:" + Q(e.Key.ToString()) + ",name:" + Q(w.Find(e.Key, e.Value).Name) + ",text:" + Q(text) + ",facts:[" + string.Join(",", facts.ToArray()) + "],ways:[" + string.Join(",", ways.ToArray()) + "],drops:[" + string.Join(",", drops.ToArray()) + "]},\n");
        }
        o.Write("};\n");
        o.Flush();
    }
}
