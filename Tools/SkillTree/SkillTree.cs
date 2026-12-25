// Dumps where every item comes from and what uses it, straight from the game's content, as JSON for the
// skill tree page (page.html). Usage: Tools/SkillTree/run.sh
using System;
using System.Collections.Generic;
using System.IO;
using Lemrov;
using Lemrov.Util;

static class SkillTreeExport
{
    /// <summary>Monsters and dungeon chests aren't one skill's: they're listed under this.</summary>
    const string CombatId = "combat";

    static GameContent c;
    static readonly List<object> sources = new List<object>();
    static readonly List<object> uses = new List<object>();
    static readonly Dictionary<string, object> items = new Dictionary<string, object>();

    static int Main(string[] args)
    {
        if (args.Length != 1) { Console.Error.WriteLine("usage: SkillTreeExport <out.json>"); return 1; }
        c = ContentDb.CreateDefault();
        Nodes();
        Animals();
        Monsters();
        Dungeons();
        Quests();
        Sites();
        Relics();
        Compost();
        Contents(); // last: it needs to know who gives the containers
        Uses();

        var skills = new List<object>();
        foreach (var s in c.SkillList) skills.Add(Obj("id", s.Id, "name", s.Name, "color", s.Color ?? SkillDef.DefaultColor));
        skills.Add(Obj("id", CombatId, "name", "Monsters", "color", "#c4554d"));
        File.WriteAllText(args[0], Json.Write(Obj("skills", skills, "items", items, "sources", sources, "uses", uses), false));
        Console.WriteLine("SKILLTREE " + items.Count + " items, " + sources.Count + " sources, " + uses.Count + " uses");
        return 0;
    }

    static Dictionary<string, object> Obj(params object[] pairs)
    {
        var d = new Dictionary<string, object>();
        for (int i = 0; i < pairs.Length; i += 2) if (pairs[i + 1] != null) d[(string)pairs[i]] = pairs[i + 1];
        return d;
    }

    static bool Item(string id)
    {
        if (items.ContainsKey(id)) return true;
        var it = c.Item(id);
        if (it == null || id == ItemIds.Coins) return false; // coins aren't a material
        string type = it.Potion != null || it.Incense != null || it.Totem != null || it.Dedication != null || IsRelic(id) ? "boost"
            : it.Furniture != null || id.StartsWith(Home.RibbonPrefix) ? "home"
            : it.Arrow != null || it.Category == ItemCategory.Equipment ? "gear"
            : it.Category == ItemCategory.Food ? "food" : "material";
        items[id] = Obj("n", it.Name, "t", type, "shop", it.ShopPrice > 0 && it.Equip == null ? (object)true : null);
        return true;
    }

    static bool IsRelic(string id)
    {
        foreach (var g in c.GodList) if (g.RelicId == id) return true;
        return false;
    }

    /// <summary>One way to get an item. kind: node, monster, chest, search, quest, site, relic, bin, breed.
    /// lvl 0: no level. chance under 0: depends on the player.</summary>
    static void Source(string item, string skill, string kind, string from, int lvl, double chance, int min, int max, string note = null, bool once = false)
    {
        if (!Item(item)) return;
        sources.Add(Obj("i", item, "s", skill, "k", kind, "f", from, "l", lvl, "c", Math.Round(chance, 5), "a", min, "b", max,
            "note", note, "once", once ? (object)true : null));
    }

    static void Drops(IList<Drop> drops, string skill, string kind, string from, int lvl, string note = null, bool once = false)
    {
        foreach (var d in Drop.Listed(drops))
        {
            if (d.Label != null) // "Random fish": every one of the pool, at its share
            {
                foreach (var id in d.OneOf) Source(id, skill, kind, from, lvl, d.Chance / d.OneOf.Length, d.Min, d.Max, Join(note, d.Label), once);
                continue;
            }
            string grown = d.Harvests > 1 ? "once every " + d.Harvests + " harvests" : null;
            Source(d.ItemId, skill, kind, from, lvl, d.Chance, d.Min, d.Max, Join(note, grown), once);
        }
    }

    static string Join(string a, string b) { return a == null ? b : b == null ? a : a + " · " + b; }

    static void Nodes()
    {
        int burnLevel = 0; string burnSkill = null;
        foreach (var s in c.SkillList)
            foreach (var n in s.Nodes)
            {
                if (n.Burns && (burnSkill == null || n.LevelRequired < burnLevel)) { burnSkill = s.Id; burnLevel = n.LevelRequired; }
                string note = n.Hidden ? "hidden place" : n.RequiresQuest != null ? "needs a quest" : null;
                if (n.SiftsSeeds)
                {
                    foreach (var d in n.Outputs) Source(d.ItemId, s.Id, "node", n.Name, n.LevelRequired, -1, d.Min, d.Max, "share depends on your open crops");
                    continue;
                }
                if (n.Butchers != null) note = Join(note, "rare animal gives double");
                // Foraging at proficiency 1: the plant less often, and weeds the rest of the time.
                Drops(n.Forage != null ? ForageDef.Loot(n, 1) : (IList<Drop>)n.Outputs, s.Id, "node", n.Name, n.LevelRequired,
                    Join(note, n.Forage != null ? "at proficiency 1" : null));
            }
        if (burnSkill != null) Source(Burning.ItemId, burnSkill, "node", "Any dish that burns", burnLevel, -1, 1, 1, "shrinks with level and proficiency");
    }

    static void Animals()
    {
        foreach (var s in c.SkillList)
            foreach (var n in s.Nodes)
                if (n.Animal && n.Stock != null)
                    Source(n.Stock, s.Id, "breed", n.Name + " (breeding pen)", n.LevelRequired, -1, 1, 1,
                        n.RareOf != null ? "rare birth" : "needs a pair");
    }

    static void Monsters()
    {
        foreach (var m in c.MonsterList) Drops(m.Drops, CombatId, "monster", m.Name, m.CombatLevel);
    }

    static void Dungeons()
    {
        foreach (var d in c.DungeonList)
        {
            int lvl = 0;
            foreach (var id in d.MonsterIds) { var m = c.Monster(id); if (m != null) lvl = Math.Max(lvl, m.CombatLevel); }
            Drops(d.Chest, CombatId, "chest", d.Name + " chest", lvl, "run with the boss");
            Drops(d.SmallChest, CombatId, "chest", d.Name + " small chest", lvl, "run without the boss");
        }
    }

    static void Quests()
    {
        foreach (var q in c.QuestList)
        {
            int lvl = 0;
            foreach (var r in q.Requires) if (r.Kind == RequirementKind.Skill || r.Kind == RequirementKind.CombatLevel) lvl = Math.Max(lvl, r.Level);
            string from = "Quest: " + q.Name, skill = SkillIds.Questing;
            foreach (var i in q.Reward.Items) Source(i.ItemId, skill, "quest", from, lvl, 1, (int)i.Count, (int)i.Count, "reward", true);
            foreach (var step in q.Steps)
            {
                foreach (var ch in step.Choices)
                    foreach (var i in ch.Reward.Items) Source(i.ItemId, skill, "quest", from, lvl, 1, (int)i.Count, (int)i.Count, "if you choose \"" + ch.Label + "\"", true);
                if (step.Boss != null) Drops(step.Boss.Drops, skill, "quest", from, lvl, "dropped by " + step.Boss.Name, true);
                if (step.Node != null) Drops(step.Node.Outputs, skill, "quest", from, lvl, step.Node.Name, true);
            }
        }
    }

    static void Sites()
    {
        foreach (var p in c.PoiList) Drops(p.Reward, Cartography.SkillId, "site", p.Name, p.Level, "found on the map", true);
    }

    static void Relics()
    {
        foreach (var g in c.GodList)
            if (g.RelicId != null) Source(g.RelicId, Devotion.SkillId, "relic", "Burning for " + g.Name, g.Level, -1, 1, 1, "very rare, one only");
    }

    static void Compost()
    {
        foreach (var r in Composting.Recipes)
            Source(Composting.ItemId, "farming", "bin", "Compost bin: " + r.Count + " " + c.ItemName(r.ItemId), 0, 1, 1, 1);
    }

    /// <summary>What's inside searched items (bird nests): credited to whoever gives the container, at the lowest level.</summary>
    static void Contents()
    {
        var found = new List<Dictionary<string, object>>();
        foreach (var o in sources) found.Add((Dictionary<string, object>)o);
        foreach (var box in c.ItemList)
        {
            if (box.Contents == null) continue;
            var best = new Dictionary<string, Dictionary<string, object>>();
            foreach (var src in found)
            {
                if ((string)src["i"] != box.Id) continue;
                string skill = (string)src["s"];
                Dictionary<string, object> old;
                if (!best.TryGetValue(skill, out old) || (int)src["l"] < (int)old["l"]) best[skill] = src;
            }
            foreach (var kv in best)
                Drops(box.Contents, kv.Key, "search", box.Name + " (from " + (string)kv.Value["f"] + ")", (int)kv.Value["l"], "searched", kv.Value.ContainsKey("once"));
        }
    }

    static void Use(string item, string skill, string label, int lvl)
    {
        if (!Item(item)) return;
        uses.Add(Obj("i", item, "s", skill, "f", label, "l", lvl));
    }

    static void Uses()
    {
        foreach (var s in c.SkillList)
        {
            foreach (var n in s.Nodes)
            {
                var seen = new HashSet<string>();
                foreach (var i in n.Inputs) if (seen.Add(i.ItemId)) Use(i.ItemId, s.Id, n.Name, n.LevelRequired);
                foreach (var m in n.Materials) if (seen.Add(m.ItemId)) Use(m.ItemId, s.Id, n.Name, n.LevelRequired);
                if (n.Seed != null) Use(n.Seed, s.Id, "Plant " + n.Name, n.LevelRequired);
                if (n.Feed != null) Use(n.Feed, s.Id, "Feed " + n.Name, n.LevelRequired);
                if (n.Bait != null) Use(n.Bait, s.Id, "Bait for " + n.Name, n.LevelRequired);
                if (n.Supply != null) Use(n.Supply, s.Id, n.Name + " (optional)", n.LevelRequired);
            }
            foreach (var r in s.Ranks) if (r.WorkplaceId != null) Use(r.WorkplaceId, s.Id, "Rank: " + r.Name, r.Level);
        }
        foreach (var u in c.UpgradeList) foreach (var m in u.Materials) Use(m.ItemId, u.SkillId, "Shop: " + u.Name, u.LevelRequired);
        foreach (var sp in c.SpellList) foreach (var g in sp.Glyphs) Use(g.ItemId, SkillIds.Magic, "Cast " + sp.Name, sp.Level);
        foreach (var a in c.ArrowList) Use(a.Id, SkillIds.Ranged, "Fired by your bow", a.Arrow.Level);
        foreach (var g in c.GodList) foreach (var o in g.Offerings) Use(o.ItemId, Devotion.SkillId, "Offering to " + g.Name, g.Level);
        foreach (var r in Composting.Recipes) Use(r.ItemId, "farming", "Compost bin", 0);
        foreach (var it in c.ItemList)
        {
            if (it.Heal > 0) Use(it.Id, SkillIds.Hitpoints, "Eaten in a fight", 0);
            if (it.Stature > 0) Use(it.Id, "thieving", "Drunk to restore Stature", 0);
            // Used up or put to use outside a recipe ("" = not one skill's).
            if (it.Potion != null) Use(it.Id, "", "Potion belt", 0);
            if (it.Incense != null) Use(it.Id, Devotion.SkillId, "Lit in the censer", 0);
            if (it.Dedication != null) Use(it.Id, Devotion.SkillId, "Dedicated at the Altar", Devotion.AltarLevel);
            if (IsRelic(it.Id)) Use(it.Id, Devotion.SkillId, "Helps while you hold it", 0);
            if (it.Totem != null) Use(it.Id, "", "Worn in a pocket for extra XP", 0);
            if (it.Furniture != null) Use(it.Id, "", "Placed in your home", 0);
            if (it.Id.StartsWith(Home.RibbonPrefix)) Use(it.Id, "", "Hung on a ribbon board", 0);
            if (it.Equip != null && it.Arrow == null) Use(it.Id, "", "Worn", it.Equip.Level);
            if (it.Contents != null) Use(it.Id, "", "Searched from the bank", 0);
        }
        Use(Composting.ItemId, "farming", "Composted planting", 0);
        Use(ItemIds.ScoutingReport, CombatId, "Extra drop roll on a kill", 0);
        foreach (var q in c.QuestList)
            foreach (var step in q.Steps)
            {
                foreach (var i in step.Items) Use(i.ItemId, SkillIds.Questing, "Hand in: " + q.Name, 0);
                if (step.Node != null) foreach (var i in step.Node.Inputs) Use(i.ItemId, SkillIds.Questing, "Quest: " + q.Name, 0);
            }
    }
}
