// Balance report: plays the real Core with simple bots and prints the numbers behind the gameplay loop.
//   Tools/Balance/run.sh [hours]
// Sections: per-node rates, item sinks (what each item is for), and hour-by-hour bot playthroughs
// (an all-rounder, three specialists and a fighter).
using System;
using System.Collections.Generic;
using System.Linq;
using Lemrov;
using Lemrov.Util;

static class Balance
{
    static GameContent c;

    static int Main(string[] args)
    {
        double hours = args.Length > 0 ? double.Parse(args[0], System.Globalization.CultureInfo.InvariantCulture) : 12;
        c = ContentDb.CreateDefault();
        Rates();
        Sinks();
        Upgrades();
        Combat();
        Styles();
        Bot("All-rounder: trains its lowest skill on its best node; every 30 min sells what isn't food, gear or its 1000-a-piece stock of materials and buys any upgrade it can", hours, Rounder, null, 1800);
        Bot("Thief: only thieving, best NPC, drinks the best tea brewable at its Thieving level (handed out, cost shown below); sells every 10 min; buys thieving upgrades", hours, Thief, "thieving", 600);
        Bot("Woodcutter: only woodcutting, best tree; sells its logs every 10 min; buys woodcutting upgrades", hours, g => Only(g, "woodcutting"), "woodcutting", 600);
        Bot("Miner-smith: mines for its best bar, smelts it, sells the bars every 10 min; buys mining and smithing upgrades", hours, MinerSmith, "mining,smithing", 600);
        Bot("Fighter: fights the toughest open monster at or under its best style level, wears the best gear it finds, fishes and cooks when short of food; buys melee upgrades", hours, Fighter, "melee,hitpoints", 1800);
        return 0;
    }

    static double Value(IList<Drop> drops)
    {
        double v = 0;
        foreach (var d in drops) v += d.Chance * (d.Min + d.Max) / 2.0 * c.Item(d.ItemId).SellValue;
        return v;
    }

    static void Rates()
    {
        Console.WriteLine("== Node rates (base speed, no upgrades, at the level required) ==");
        Console.WriteLine("{0,-22} {1,4} {2,6} {3,8} {4,9} {5,10}", "node", "lvl", "sec", "xp/h", "gp/h", "h to unlock");
        foreach (var s in c.SkillList)
            foreach (var n in s.Nodes)
            {
                double per = 3600 / n.ActionSeconds;
                double gp = Value(n.Outputs);
                foreach (var i in n.Inputs) gp -= i.Count * c.Item(i.ItemId).SellValue;
                double xp = n.Xp;
                if (n.Theft != null)
                {
                    double ch = TheftDef.Chance(n, n.LevelRequired + 1); // stealth: the level, proficiency 1, no items
                    gp *= ch; xp *= ch;
                }
                if (n.Forage != null) // a new plant: some picks are junk
                    gp = gp * n.Forage.Clean(1) + n.Forage.JunkChance * c.Item(n.Forage.JunkItemId).SellValue;
                // hours to get from level 1 to this node's level on the skill's best earlier node
                double prevXp = 0; string via = "";
                foreach (var m in s.Nodes) if (m.LevelRequired < n.LevelRequired && m.Xp / m.ActionSeconds > prevXp) { prevXp = m.Xp / m.ActionSeconds; via = m.Id; }
                string unlock = n.LevelRequired <= 1 ? "-" : (XpTable.XpForLevel(n.LevelRequired) / prevXp / 3600).ToString("0.0");
                Console.WriteLine("{0,-22} {1,4} {2,6:0.0} {3,8:0} {4,9:0} {5,10}", s.Id.Substring(0, 4) + ":" + n.Id, n.LevelRequired, n.ActionSeconds, xp * per, gp * per, unlock);
            }
        Console.WriteLine("XP for level 10/30/50/99: {0:0} / {1:0} / {2:0} / {3:0}", XpTable.XpForLevel(10), XpTable.XpForLevel(30), XpTable.XpForLevel(50), XpTable.XpForLevel(99));
        Console.WriteLine();
    }

    static void Sinks()
    {
        Console.WriteLine("== Item sinks (what each item is for besides selling) ==");
        foreach (var it in c.ItemList)
        {
            var uses = new List<string>();
            foreach (var s in c.SkillList)
                foreach (var n in s.Nodes)
                    if (n.Inputs.Exists(i => i.ItemId == it.Id) || n.Materials.Exists(m => m.ItemId == it.Id)) uses.Add(n.Id);
            if (it.Heal > 0) uses.Add("food");
            if (it.Id == ItemIds.Coins) uses.Add("shop");
            if (it.Equip != null) uses.Add("gear (" + it.Equip.Slot + ")");
            foreach (var u in c.UpgradeList) foreach (var m in u.Materials) if (m.ItemId == it.Id && !uses.Contains("tools")) uses.Add("tools");
            foreach (var sp in c.SpellList) foreach (var g in sp.Glyphs) if (g.ItemId == it.Id) uses.Add("spell " + sp.Id);
            if (it.Arrow != null) uses.Add("arrow (Archery " + it.Arrow.Level + ")");
            if (it.Totem != null) uses.Add("totem (+" + Format.Percent(it.Totem.XpBonus) + (it.Totem.Kind == TotemKind.Combat ? " combat" : " skilling") + " xp)");
            Console.WriteLine("{0,-12} {1,5}g  {2}", it.Id, it.SellValue, uses.Count == 0 ? "SELL ONLY" : string.Join(", ", uses.ToArray()));
        }
        Console.WriteLine();
    }

    static void Upgrades()
    {
        Console.WriteLine("== Upgrade prices (per skill) ==");
        foreach (var u in c.UpgradeList.Where(x => x.SkillId == "woodcutting"))
            Console.WriteLine("{0,-28} lvl {1,2}  {2,8}g{3}", u.Id, u.LevelRequired, u.BaseCost, u.Repeatable ? "  (x" + u.CostGrowth + " per level, max " + u.MaxLevel + ")" : "");
        Console.WriteLine();
    }

    /// <summary>The three combat styles side by side: 1h per monster at its level with the style's weapon for that
    /// level, the smithed and crafted armour of the level (Equip best picks the style's own), and optionally 1 skill point per 3 levels spent down the first column.</summary>
    static void Styles()
    {
        Console.WriteLine("== Styles: 1h per monster, weapon + armour of the level; 'tree' = skill points spent down the first column ==");
        Console.WriteLine("{0,-12} {1,4} {2,-7} {3,-5} {4,-16} {5,5} {6,6} {7,6} {8,7} {9,5} {10,6}", "monster", "lvl", "style", "tree", "weapon", "hit%", "maxhit", "kills", "xp/h", "food", "deaths");
        var setups = new[] {
            new { M = "chicken", L = 1 }, new { M = "bandit", L = 12 }, new { M = "skeleton", L = 25 }, new { M = "troll", L = 40 },
            new { M = "stone_golem", L = 60 }, new { M = "frost_giant", L = 80 }, new { M = "elder_drake", L = 90 } };
        foreach (var su in setups)
            foreach (var style in CombatStyle.Skills)
                foreach (bool tree in new[] { false, true })
                {
                    var g = new Game(c, GameState.CreateNew("bot", "Bot", new DateTime(2026, 1, 1)), new SystemRng(3)); g.DevOpenAllAreas();
                    foreach (var sk in new[] { style, SkillIds.Hitpoints }) g.State.Skill(sk).Xp = XpTable.XpForLevel(su.L);
                    foreach (var it in c.ItemList)
                    {
                        if (it.Equip == null || it.Equip.Level > su.L) continue;
                        if (it.Equip.Slot == EquipSlot.Weapon ? it.Equip.SkillId != style
                            : c.Node("smithing", "smith_" + it.Id) == null && c.Node("crafting", "craft_" + it.Id) == null) continue;
                        g.State.Bank.Add(it.Id, 1);
                    }
                    // Archery and Sorcery need ammo: plenty of every arrow and glyph (they fire the best the level allows).
                    foreach (var it in c.ItemList) if (it.Arrow != null || it.Id.StartsWith("glyph_")) g.State.Bank.Add(it.Id, 1000000);
                    // The style's best weapon first: Equip best keeps to the style of the weapon in hand.
                    g.State.CombatStyle = style;
                    ItemDef best = null;
                    foreach (var it in c.ItemList)
                        if (it.Equip != null && it.Equip.Slot == EquipSlot.Weapon && !it.Equip.NoAmmo && g.State.Bank.Count(it.Id) > 0
                            && (best == null || it.Equip.Strength > best.Equip.Strength)) best = it;
                    string cant;
                    if (best == null || !g.Equip(best.Id, out cant)) throw new Exception(style + " has no weapon at level " + su.L);
                    g.EquipBest();
                    g.AmmoProblem(); // picks the best spell the level allows
                    var weapon = c.Item(Gear.Worn(g.State, EquipSlot.Weapon));
                    if (tree) foreach (var t in c.TalentsFor(style)) while (g.LearnTalent(t.Id)) { }
                    string food = su.L >= 80 ? "moonray" : su.L >= 70 ? "sturgeon" : su.L >= 60 ? "glimmerfin" : su.L >= 55 ? "catfish" : su.L >= 50 ? "sea_bass" : su.L >= 45 ? "pike" : su.L >= 40 ? "salmon" : su.L >= 30 ? "mackerel" : su.L >= 20 ? "trout" : su.L >= 10 ? "perch" : "shrimp";
                    g.State.Bank.Add(food, 1000000);
                    g.SetFood(food);
                    var m = c.Monster(su.M);
                    double hit = CombatFormulas.PlayerHitChance(c, g.State, m);
                    int maxHit = CombatFormulas.PlayerMaxHit(c, g.State);
                    double xp0 = 0; foreach (var sk in g.State.Skills.Values) xp0 += sk.Xp;
                    string why;
                    for (int t = 0; t < 3600; t++) { if (g.IsIdle) { SettleReaper(g); g.StartCombat(su.M, out why); } g.Tick(1); }
                    double xp = -xp0; foreach (var sk in g.State.Skills.Values) xp += sk.Xp;
                    Console.WriteLine("{0,-12} {1,4} {2,-7} {3,-5} {4,-16} {5,5:0} {6,6} {7,6} {8,7:0} {9,5} {10,6}", su.M, su.L, style, tree ? "yes" : "no",
                        weapon != null ? weapon.Id : "none", hit * 100, maxHit, g.State.Stats.Get(Stat.Kills(su.M)), xp, g.State.Stats.Get(Stat.FoodEaten), g.State.Stats.Get(Stat.Deaths));
                }
        Console.WriteLine();
    }

    /// <summary>One hour against each monster at a fitting level (all combat skills) and gear, eating shrimp.</summary>
    static void Combat()
    {
        Console.WriteLine("== Combat: 1h per monster (all combat levels = lvl; gear worn; best fish for the level as food) ==");
        Console.WriteLine("{0,-10} {1,4} {2,-34} {3,5} {4,5} {5,6} {6,7} {7,7} {8,5} {9,6}", "monster", "lvl", "gear", "hit%", "hurt%", "kills", "xp/h", "gp/h", "food", "deaths");
        var setups = new[] {
            new { M = "straw_dummy", L = 1, Gear = "" },
            new { M = "armoured_dummy", L = 1, Gear = "" },
            new { M = "chicken", L = 1, Gear = "" },
            new { M = "field_cow", L = 3, Gear = "copper" },
            new { M = "goblin", L = 5, Gear = "bronze" },
            new { M = "bandit", L = 12, Gear = "iron" },
            new { M = "wild_ox", L = 14, Gear = "bronze" },
            new { M = "skeleton", L = 25, Gear = "steel" },
            new { M = "barrow_viper", L = 25, Gear = "steel" },
            new { M = "troll", L = 40, Gear = "duskite" },
            new { M = "giant_spider", L = 40, Gear = "duskite" },
            new { M = "wyvern", L = 55, Gear = "duskite+drops" },
            new { M = "snow_wolf", L = 55, Gear = "duskite+drops" },
            new { M = "harpy", L = 55, Gear = "duskite+drops" },
            new { M = "stone_golem", L = 60, Gear = "starsteel" },
            new { M = "gem_moth", L = 65, Gear = "starsteel" },
            new { M = "wraith", L = 70, Gear = "starsteel+late" },
            new { M = "will_o_wisp", L = 72, Gear = "starsteel+late" },
            new { M = "frost_giant", L = 80, Gear = "starsteel+late" },
            new { M = "elder_drake", L = 90, Gear = "starsteel+late" },
            new { M = "phoenix", L = 90, Gear = "aurorite+late" },
            new { M = "rift_stalker", L = 93, Gear = "aurorite+late" },
            new { M = "rift_stalker", L = 93, Gear = "astralite+late" },
            new { M = "astral_titan", L = 98, Gear = "astralite+late" },
        };
        foreach (var su in setups)
        {
            foreach (var gearMetal in su.Gear == "" ? new[] { "" } : new[] { "", su.Gear })
            {
                var g = new Game(c, GameState.CreateNew("bot", "Bot", new DateTime(2026, 1, 1)), new SystemRng(3)); g.DevOpenAllAreas();
                foreach (var sk in new[] { SkillIds.Melee, SkillIds.Hitpoints })
                    g.State.Skill(sk).Xp = XpTable.XpForLevel(Math.Max(sk == SkillIds.Hitpoints ? 10 : 1, su.L));
                if (gearMetal != "")
                {
                    string metal = gearMetal.Split('+')[0];
                    foreach (var piece in new[] { "sword", "gauntlets", "helmet", "boots", "shield", "platelegs", "platebody" }) g.State.Bank.Add(metal + "_" + piece, 1);
                    if (gearMetal.Contains("+drops")) foreach (var id in new[] { "bone_helmet", "troll_club", "wyvern_shield" }) g.State.Bank.Add(id, 1);
                    if (gearMetal.Contains("+late")) foreach (var id in LateDrops) g.State.Bank.Add(id, 1);
                    g.EquipBest();
                }
                foreach (var a in c.AchievementList) g.State.Achievements[a.Id] = new DateTime(2026, 1, 1); // gp/h = drops only
                string food = su.L >= 80 ? "moonray" : su.L >= 70 ? "sturgeon" : su.L >= 60 ? "glimmerfin" : su.L >= 55 ? "catfish" : su.L >= 50 ? "sea_bass" : su.L >= 45 ? "pike" : su.L >= 40 ? "salmon" : su.L >= 30 ? "mackerel" : su.L >= 20 ? "trout" : su.L >= 10 ? "perch" : "shrimp";
                g.State.Bank.Add(food, 1000000);
                g.SetFood(food);
                var m = c.Monster(su.M);
                string worn = string.Join(",", Gear.Slots.Select(sl => Gear.Worn(g.State, sl)).Where(x => x != null).Select(x => x.Split('_')[0]).Distinct().ToArray());
                double hit = CombatFormulas.PlayerHitChance(c, g.State, m), hurt = CombatFormulas.MonsterHitChance(c, g.State, m);
                double xp0 = 0; foreach (var sk in g.State.Skills.Values) xp0 += sk.Xp;
                string why;
                for (int t = 0; t < 3600; t++) { if (g.IsIdle) { SettleReaper(g); g.StartCombat(su.M, out why); } g.Tick(1); }
                double xp = -xp0; foreach (var sk in g.State.Skills.Values) xp += sk.Xp;
                long gp = 0;
                foreach (var st in g.State.Bank.Items) if (st.ItemId != food) gp += st.Count * c.Item(st.ItemId).SellValue;
                Console.WriteLine("{0,-10} {1,4} {2,-34} {3,5:0} {4,5:0} {5,6} {6,7:0} {7,7:0} {8,5} {9,6}", su.M, su.L, worn == "" ? "none" : worn,
                    hit * 100, hurt * 100, g.State.Stats.Get(Stat.Kills(su.M)), xp, gp - LeftoverGear(g, gearMetal), g.State.Stats.Get(Stat.FoodEaten), g.State.Stats.Get(Stat.Deaths));
            }
        }
        Console.WriteLine("gp/h = drops at sell value (achievements marked done first, so their coins don't count).");
        Console.WriteLine();
    }

    /// <summary>Rare late drops worn from the wraith up (whatever the levels allow).</summary>
    static readonly string[] LateDrops = { "golem_helm", "wyvern_shield", "wraith_blade", "frostplate", "drakefang" };

    /// <summary>Value of the starting gear still in the bank (EquipBest leaves pieces it couldn't wear).</summary>
    static long LeftoverGear(Game g, string gearMetal)
    {
        if (gearMetal == "") return 0;
        long v = 0;
        string metal = gearMetal.Split('+')[0];
        foreach (var piece in new[] { "sword", "gauntlets", "helmet", "boots", "shield", "platelegs", "platebody" })
            v += Math.Min(1, g.State.Bank.Count(metal + "_" + piece)) * c.Item(metal + "_" + piece).SellValue;
        if (gearMetal.Contains("+drops")) foreach (var id in new[] { "bone_helmet", "troll_club", "wyvern_shield" }) v += Math.Min(1, g.State.Bank.Count(id)) * c.Item(id).SellValue;
        if (gearMetal.Contains("+late")) foreach (var id in LateDrops) v += Math.Min(1, g.State.Bank.Count(id)) * c.Item(id).SellValue;
        return v;
    }

    // ---------------- bots ----------------

    static void Rounder(Game g)
    {
        // Train the lowest non-combat skill that can run right now. A processing skill short of materials
        // sends the bot to gather what its best recipe is missing (tin for bronze, raw shrimp for cooking).
        var order = c.SkillList.Where(s => s.Kind != SkillKind.Combat).OrderBy(s => g.State.Level(s.Id));
        foreach (var s in order)
        {
            if (s.Kind == SkillKind.Processing && s.Nodes.All(n => g.CanStartSkill(s.Id, n.Id) != null))
            {
                // Best recipe whose inputs all come from a gathering node (bones and gems don't).
                var recipe = s.Nodes.Where(n => g.State.Level(s.Id) >= n.LevelRequired && n.Inputs.All(i => Gatherable(i.ItemId)))
                    .OrderByDescending(n => n.LevelRequired).FirstOrDefault();
                if (recipe != null)
                    foreach (var need in recipe.Inputs.Where(i => g.State.Bank.Count(i.ItemId) < i.Count))
                        foreach (var gs in c.SkillList.Where(x => x.Kind == SkillKind.Gathering))
                            foreach (var n in gs.Nodes)
                            {
                                string w;
                                if (n.Outputs.Count > 0 && n.Outputs[0].ItemId == need.ItemId && g.StartSkill(gs.Id, n.Id, out w)) return;
                            }
            }
            var best = s.Nodes.Where(n => g.CanStartSkill(s.Id, n.Id) == null).OrderByDescending(n => n.Xp / n.ActionSeconds).FirstOrDefault();
            string why;
            if (best != null && g.StartSkill(s.Id, best.Id, out why)) return;
        }
    }

    static bool Gatherable(string itemId)
    {
        return c.SkillList.Any(s => s.Kind == SkillKind.Gathering && s.Nodes.Any(n => n.Theft == null && n.Outputs.Any(o => o.ItemId == itemId && o.Chance >= 1)));
    }

    /// <summary>One skill, its highest node that can start.</summary>
    static void Only(Game g, string skillId)
    {
        var s = c.Skill(skillId);
        var best = s.Nodes.Where(n => g.CanStartSkill(s.Id, n.Id) == null).OrderByDescending(n => n.LevelRequired).FirstOrDefault();
        string why;
        if (best != null) g.StartSkill(s.Id, best.Id, out why);
    }

    /// <summary>Teas handed to the Thief (itemId -> count), so the summary can show what it drank and their worth.</summary>
    static readonly Dictionary<string, long> teaGiven = new Dictionary<string, long>();

    /// <summary>
    /// Thieves at its best NPC with the best tea whose brew level is at or under its Thieving level (one tea per tier
    /// of marks). Brewing it is left to other skills: the tea is handed out, like the combat table's food.
    /// </summary>
    static void Thief(Game g)
    {
        var cooking = c.Skill("cooking");
        int lvl = g.State.Level("thieving");
        var tea = c.ItemList.Where(it => it.Stature > 0)
            .Where(it => { var n = cooking.Nodes.FirstOrDefault(k => k.Id == "brew_" + it.Id); return n != null && n.LevelRequired <= lvl; })
            .OrderByDescending(it => it.Stature).FirstOrDefault();
        if (tea != null)
        {
            const long Stock = 1000;
            long have = g.State.Bank.Count(tea.Id);
            if (have < Stock)
            {
                g.State.Bank.Add(tea.Id, Stock - have);
                long n; teaGiven.TryGetValue(tea.Id, out n); teaGiven[tea.Id] = n + Stock - have;
            }
            g.SetTea(tea.Id);
        }
        Only(g, "thieving");
    }

    /// <summary>Smelts its best bar while it has the ores for 200 of them, else mines whichever ore it is shortest of.</summary>
    static void MinerSmith(Game g)
    {
        var smith = c.Skill("smithing");
        var bar = smith.Nodes.Where(n => n.Id.StartsWith("smelt_") && g.State.Level("smithing") >= n.LevelRequired
            && n.Inputs.All(i => OreNode(i.ItemId) != null && g.State.Level("mining") >= OreNode(i.ItemId).LevelRequired))
            .OrderByDescending(n => n.LevelRequired).First();
        string why;
        var shortOf = bar.Inputs.OrderBy(i => (double)g.State.Bank.Count(i.ItemId) / i.Count).First();
        if (g.State.Bank.Count(shortOf.ItemId) >= shortOf.Count * 200) g.StartSkill("smithing", bar.Id, out why);
        else g.StartSkill("mining", OreNode(shortOf.ItemId).Id, out why);
    }

    static NodeDef OreNode(string itemId)
    {
        return c.Skill("mining").Nodes.FirstOrDefault(n => n.Outputs.Count > 0 && n.Outputs[0].ItemId == itemId);
    }

    /// <summary>After a death: give the Reaper the cheapest piece he'll take, then buy everything back that it can afford.</summary>
    static void SettleReaper(Game g)
    {
        if (Reaper.Awaits(g.State))
        {
            var pick = g.ReaperChoices().OrderBy(id => Reaper.Toll(c.Item(id))).FirstOrDefault();
            if (pick != null) g.GiveToReaper(pick); else g.AcceptReaperMark();
        }
        foreach (var id in g.State.Reaper.Keep.Keys.ToList()) while (g.ReclaimFromReaper(id) == null) { }
    }

    /// <summary>Fights when it has 60+ food (the best it owns); otherwise cooks its best raw fish, or fishes for some.</summary>
    static void Fighter(Game g)
    {
        SettleReaper(g);
        g.EquipBest();
        var food = g.FoodChoices().OrderByDescending(f => f.Heal).FirstOrDefault(f => g.State.Bank.Count(f.Id) >= 60);
        string why;
        if (food != null)
        {
            g.SetFood(food.Id);
            int melee = CombatStyle.Skills.Max(k => g.State.Level(k)); // the style it ended up using (a dropped bow switches it)
            var foe = c.MonsterList.Where(m => m.AttackLevel <= melee && Areas.Locked(c, g.State, m) == null && !c.IsQuestBoss(m)).OrderByDescending(m => m.Hitpoints).FirstOrDefault() ?? c.MonsterList[0];
            g.StartCombat(foe.Id, out why);
            return;
        }
        var cook = c.Skill("cooking").Nodes.Where(n => c.Item(n.Outputs[0].ItemId).Heal > 0 && g.State.Level("cooking") >= n.LevelRequired && n.Inputs.All(i => g.State.Bank.Count(i.ItemId) >= i.Count * 60))
            .OrderByDescending(n => n.LevelRequired).FirstOrDefault();
        if (cook != null) { g.StartSkill("cooking", cook.Id, out why); return; }
        // The best fish it can both catch and cook.
        var spot = c.Skill("fishing").Nodes.Where(n => g.State.Level("fishing") >= n.LevelRequired
            && c.Skill("cooking").Nodes.Any(k => g.State.Level("cooking") >= k.LevelRequired && k.Inputs.Any(i => i.ItemId == n.Outputs[0].ItemId)))
            .OrderByDescending(n => n.LevelRequired).First();
        g.StartSkill("fishing", spot.Id, out why);
    }

    /// <param name="buys">Comma-separated skills whose upgrades it buys; null = all.</param>
    const long KeepStock = 1000;

    static void Bot(string title, double hours, Action<Game> pick, string buys, double decideEvery)
    {
        Console.WriteLine("== Bot: " + title + " ==");
        var g = new Game(c, GameState.CreateNew("bot", "Bot", new DateTime(2026, 1, 1)), new SystemRng(1));
        var buySkills = buys == null ? null : buys.Split(',');
        bool specialist = buySkills != null;
        // "Sell all" sells everything unlocked. Everyone keeps food and gear; the all-rounder and the fighter also
        // keep materials (they use them), while single-skill bots sell what they make.
        foreach (var it in c.ItemList)
            if (it.Heal > 0 || it.Stature > 0 || it.Equip != null || ((pick == Rounder || pick == Fighter) && g.IsMaterial(it.Id))
                || (pick == MinerSmith && OreNode(it.Id) != null)) g.SetLocked(it.Id, true);
        Console.WriteLine("{0,4} {1,6} {2,9} {3,9} {4,4}  {5}", "hour", "total", "earned", "coins", "upg", "levels");
        long earned = 0;
        var firsts = new SortedDictionary<double, string>();
        double t = 0, nextDecision = 0;
        int step = 0;
        var bought = new HashSet<string>();
        while (t < hours * 3600)
        {
            if (t >= nextDecision || g.IsIdle)
            {
                earned += g.SellAllUnlocked();
                // Kept materials: sell what is over a working stock, as a player would.
                foreach (var it in c.ItemList)
                    if (it.Heal <= 0 && it.Stature <= 0 && it.Equip == null && g.State.LockedItems.Contains(it.Id) && g.State.Bank.Count(it.Id) > KeepStock)
                    {
                        g.SetLocked(it.Id, false);
                        earned += g.SellItem(it.Id, g.State.Bank.Count(it.Id) - KeepStock);
                        g.SetLocked(it.Id, true);
                    }
                // Claim ranks as soon as the level allows. The workplace is handed over (its few materials stand in for
                // a side trip to Crafting or Smithing); the Master's guild fee is paid from real coins.
                foreach (var sk in c.SkillList)
                {
                    var next = Ranks.Next(c, g.State, sk.Id);
                    if (next == null || g.State.Level(sk.Id) < next.Level) continue;
                    if (next.WorkplaceId != null && g.State.Bank.Count(next.WorkplaceId) == 0) g.DevGive(next.WorkplaceId, 1);
                    string rw;
                    g.ClaimRank(sk.Id, out rw);
                }
                foreach (var u in c.UpgradeList.OrderBy(x => x.CostAt(g.State.UpgradeLevel(x.Id))))
                {
                    if (specialist && Array.IndexOf(buySkills, u.SkillId) < 0) continue;
                    string why;
                    if (g.CanBuy(u.Id) == null && g.Buy(u.Id, out why) && !bought.Contains(u.Id))
                    {
                        bought.Add(u.Id);
                        if (!u.Repeatable || g.State.UpgradeLevel(u.Id) == 1) firsts[t / 3600 + bought.Count * 1e-9] = u.Name;
                    }
                }
                // Held tools (Cartography's spyglass) are gear bought in the shop: the bots buy them like tool tiers.
                foreach (var it in c.ItemList)
                {
                    if (it.HeldTool == null || (specialist && Array.IndexOf(buySkills, it.HeldTool.SkillId) < 0)) continue;
                    string why;
                    if (g.CanBuyHeldToolNow(it.Id) && g.BuyHeldTool(it.Id, out why)) firsts[t / 3600 + (bought.Count + 1) * 1e-9] = it.Name;
                }
                g.StopAction();
                pick(g);
                nextDecision = t + decideEvery;
            }
            g.Tick(1);
            t += 1;
            if (++step % 3600 == 0)
            {
                var lv = string.Join(" ", c.SkillList.Select(s => s.Id.Substring(0, 2) + g.State.Level(s.Id)).ToArray());
                int ups = 0; foreach (var kv in g.State.Upgrades) ups += kv.Value;
                Console.WriteLine("{0,4} {1,6} {2,9} {3,9} {4,4}  {5}", step / 3600, g.State.TotalLevel(c), Format.Compact(earned), Format.Compact(g.State.Bank.Count(ItemIds.Coins)), ups, lv);
            }
        }
        Console.WriteLine("first purchases: " + string.Join(", ", firsts.Take(12).Select(kv => kv.Value + " @" + kv.Key.ToString("0.0") + "h").ToArray()));
        Console.WriteLine("workers hired: " + string.Join(", ", firsts.Where(kv => kv.Value.StartsWith("Hire")).Select(kv => kv.Value.Substring(7) + " @" + kv.Key.ToString("0") + "h").ToArray()));
        double kills = g.State.Stats.SumPrefix("combat.kills.");
        Console.WriteLine("achievements: {0}/{1}, knocked out: {2}, caught: {3}, kills: {4}, deaths: {5}", g.State.Achievements.Count, c.AchievementList.Count,
            g.State.Stats.Get(Stat.KnockedOut), g.State.Stats.Get(Stat.SkillFails("thieving")), kills, g.State.Stats.Get(Stat.Deaths));
        if (pick == Thief)
        {
            long value = 0;
            var drunk = new List<string>();
            foreach (var kv in teaGiven)
            {
                long used = kv.Value - g.State.Bank.Count(kv.Key);
                value += used * c.Item(kv.Key).SellValue;
                drunk.Add(c.Item(kv.Key).Name + " x" + used);
            }
            Console.WriteLine("tea drunk: {0} ({1}), worth {2} at sell value (not taken off 'earned')", g.State.Stats.Get(Stat.TeaDrunk),
                drunk.Count == 0 ? "none" : string.Join(", ", drunk.ToArray()), Format.Compact(value));
        }
        Console.WriteLine();
    }
}
