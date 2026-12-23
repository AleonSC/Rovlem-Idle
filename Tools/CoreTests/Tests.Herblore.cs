using System;
using System.Collections.Generic;
using Lemrov;
using Lemrov.Save;
using Lemrov.Util;

static partial class Tests
{
    static Game HerbloreGame(int level = 99, int seed = 1)
    {
        var g = NewGame(seed);
        g.State.Skill("herblore").Xp = XpTable.XpForLevel(level);
        return g;
    }

    /// <summary>Belt slots: use, refund, swap, clear, auto-drink, doses per action, Sell all, save.</summary>
    static void PotionBelt()
    {
        var g = HerbloreGame();
        string why;
        var sage = content.Item("sage_focus").Potion;
        Check(sage != null && sage.Kind == PotionKind.Skilling && sage.Effect == PotionEffect.Xp, "sage focus is a skilling xp potion");
        Check(!g.UsePotion("sage_focus", out why) && why == "None in your bank", "need one: " + why);
        Check(!g.UsePotion("log_normal", out why) && why == "Not a potion", "not a potion: " + why);
        int changes = 0;
        g.PotionsChanged += () => changes++;
        g.State.Bank.Add("sage_focus", 2);
        g.State.Bank.Add("ashen_draught", 1);
        Check(g.UsePotion("sage_focus", out why), "drink: " + why);
        var slot = Potions.Slot(g.State, PotionKind.Skilling);
        Check(slot.ItemId == "sage_focus" && slot.Doses == sage.Doses && g.State.Bank.Count("sage_focus") == 1 && changes == 1, "one drunk into the slot");
        Check(g.State.Stats.Get(Stat.PotionsDrunk) == 1, "drunk counted");
        Check(g.UsePotion("sage_focus", out why) && g.State.Bank.Count("sage_focus") == 1, "already open: none drunk");
        Check(!g.SellsWithAll("sage_focus") && g.SellsWithAll("ashen_draught"), "Sell all keeps the belt's potion");
        // An untouched potion goes back when replaced; Clear does the same.
        Check(g.UsePotion("ashen_draught", out why) && g.State.Bank.Count("sage_focus") == 2 && slot.ItemId == "ashen_draught", "swap: untouched one back");
        g.ClearPotion(PotionKind.Skilling);
        Check(Potions.Slot(g.State, PotionKind.Skilling).ItemId == null && Potions.Active(content, g.State, PotionKind.Skilling) == null
            && g.State.Bank.Count("ashen_draught") == 1, "clear: back to the bank");
        Check(Potions.Active(content, g.State, PotionKind.Combat) == null, "combat slot untouched");

        // XP: +5% woodcutting xp, one dose per chop; combat XP doesn't get it.
        g.UsePotion("sage_focus", out why);
        slot = Potions.Slot(g.State, PotionKind.Skilling);
        Check(Potions.SkillBonus(content, g.State, "woodcutting", PotionEffect.Xp) == sage.Value, "skilling bonus");
        Check(Potions.SkillBonus(content, g.State, SkillIds.Melee, PotionEffect.Xp) == 0, "no bonus in combat");
        g.StartSkill("woodcutting", "tree_normal", out why);
        double before = g.State.Skill("woodcutting").Xp;
        double secs = g.ActionSeconds(content.Node("woodcutting", "tree_normal"));
        g.Tick(secs * 10 + 0.01);
        double gained = g.State.Skill("woodcutting").Xp - before;
        Check(slot.Doses == sage.Doses - 10, "a dose per action: " + slot.Doses);
        Check(g.State.Stats.Get(Stat.PotionDoses) == 10 && g.State.Stats.Get(Stat.PotionXp) > 0, "doses and xp counted");
        Check(gained > 10 * content.Node("woodcutting", "tree_normal").Xp, "xp boosted: " + gained);
        // A started one is used up when swapped.
        Check(g.UsePotion("ashen_draught", out why) && g.State.Bank.Count("sage_focus") == 1, "started potion lost on swap");
        g.UsePotion("sage_focus", out why);
        slot = Potions.Slot(g.State, PotionKind.Skilling);

        // Auto-drink: the last one opens when the first runs out; with none left the bonus ends.
        g.State.Bank.Add("sage_focus", 1);
        slot.Doses = 1;
        g.Tick(secs + 0.01);
        Check(slot.Doses == sage.Doses && g.State.Bank.Count("sage_focus") == 0, "auto-drink opened the next");
        slot.Doses = 1;
        g.Tick(secs + 0.01);
        Check(slot.Doses == 0 && Potions.Active(content, g.State, PotionKind.Skilling) == null, "none left: empty");
        Check(slot.ItemId == "sage_focus", "the slot remembers its potion");
        g.State.Bank.Add("sage_focus", 1);
        g.Tick(secs + 0.01);
        Check(slot.Doses == sage.Doses - 1, "refilled from the bank before the next action: " + slot.Doses);
        // Auto off: it runs out and stays empty.
        g.SetPotionAuto(PotionKind.Skilling, false);
        g.State.Bank.Add("sage_focus", 1);
        slot.Doses = 1;
        g.Tick(2 * secs + 0.01);
        Check(slot.Doses == 0 && g.State.Bank.Count("sage_focus") == 1, "auto off: not refilled");

        // Auto-drink can be turned off on an empty slot: it holds for the next potion, and through a save.
        var e = HerbloreGame();
        e.State.Bank.Add("nettle_draught", 2);
        e.SetPotionAuto(PotionKind.Combat, false);
        Check(Potions.Slot(e.State, PotionKind.Combat) != null && !Potions.Slot(e.State, PotionKind.Combat).Auto, "off on an empty slot");
        e.SyncState();
        var es = SaveSerializer.FromJson(SaveSerializer.ToJson(e.State));
        var eg = new Game(content, es);
        var eslot = Potions.Slot(eg.State, PotionKind.Combat);
        Check(eslot != null && eslot.ItemId == null && !eslot.Auto && eslot.Doses == 0, "empty slot's choice saved");
        Check(eg.UsePotion("nettle_draught", out why) && !Potions.Slot(eg.State, PotionKind.Combat).Auto, "kept for the next potion");
        eg.ClearPotion(PotionKind.Combat);
        Check(!Potions.Slot(eg.State, PotionKind.Combat).Auto && eg.State.Bank.Count("nettle_draught") == 2, "clear keeps the choice");

        // Save round trip.
        g.SetPotionAuto(PotionKind.Skilling, true);
        g.State.Bank.Add("nettle_draught", 1);
        g.UsePotion("nettle_draught", out why);
        g.UsePotion("sage_focus", out why);
        g.SetPotionAuto(PotionKind.Combat, false);
        g.SyncState();
        var s = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        var c1 = Potions.Slot(s, PotionKind.Combat);
        var s1 = Potions.Slot(s, PotionKind.Skilling);
        Check(c1 != null && c1.ItemId == "nettle_draught" && c1.Doses == content.Item("nettle_draught").Potion.Doses && !c1.Auto, "combat slot saved");
        Check(s1 != null && s1.ItemId == "sage_focus" && s1.Auto, "skilling slot saved");
        // Normalize drops a slot whose item isn't a potion of that kind.
        s.Potions[PotionKind.Combat] = new PotionSlot { ItemId = "sage_focus", Doses = 5 };
        s.Potions[PotionKind.Skilling] = new PotionSlot { ItemId = "no_such_item", Doses = 5 };
        var g2 = new Game(content, s);
        Check(Potions.Slot(g2.State, PotionKind.Combat) == null && Potions.Slot(g2.State, PotionKind.Skilling) == null, "bad slots dropped on load");
    }

    /// <summary>Skilling effects (speed, keep, extra) and combat effects (accuracy, max hit, defence, regen), one dose per attack.</summary>
    static void PotionEffects()
    {
        var g = HerbloreGame();
        string why;
        var tree = content.Node("woodcutting", "tree_normal");
        var bars = content.Skill("smithing").Nodes[0];
        double baseSecs = g.ActionSeconds(tree), baseKeep = g.KeepChance(bars), baseExtra = g.ExtraChance(tree), baseTrip = g.ForemanSeconds(tree);
        g.State.Bank.Add("thyme_haste", 1);
        g.UsePotion("thyme_haste", out why);
        Check(Math.Abs(g.ActionSeconds(tree) - baseSecs / 1.08) < 1e-9, "haste: 8% faster: " + g.ActionSeconds(tree) + " vs " + baseSecs);
        Check(Math.Abs(g.ForemanSeconds(tree) - baseTrip) < 1e-9, "a foreman drinks no dose: the potion doesn't speed their trips");
        Check(SkillBonuses.Of(g, "woodcutting").Speed.Exists(p => p.Source == "Potion" && Math.Abs(p.Value - 0.08) < 1e-9), "the About window lists the potion's speed");
        g.State.Bank.Add("ashen_draught", 1);
        g.UsePotion("ashen_draught", out why);
        Check(Math.Abs(g.ActionSeconds(tree) - baseSecs) < 1e-9, "speed bonus gone with the swap");
        Check(g.KeepChance(bars) > baseKeep || baseKeep >= GameRules.PreserveCap, "keep chance up");
        g.State.Bank.Add("moonleaf_fortune", 1);
        g.UsePotion("moonleaf_fortune", out why);
        Check(Math.Abs(g.ExtraChance(tree) - baseExtra - 0.10) < 1e-9, "fortune: +10% extra");
        Check(Math.Abs(g.ExtraChance(tree, false) - baseExtra) < 1e-9, "a foreman's trips get no potion extra");
        Check(SkillBonuses.Of(g, "woodcutting").Extra.Exists(p => p.Source == "Potion"), "the About window lists the potion's extra");

        // Combat.
        var m = content.Monster("chicken");
        double hit = CombatFormulas.PlayerHitChance(content, g.State, m);
        int max = CombatFormulas.PlayerMaxHit(content, g.State);
        g.State.Bank.Add("starbloom_elixir", 1);
        g.UsePotion("starbloom_elixir", out why);
        Check(CombatFormulas.PlayerMaxHit(content, g.State) >= max, "elixir: max hit not lower");
        Check(CombatFormulas.PlayerHitChance(content, g.State, m) >= hit, "elixir: accuracy not lower");
        Check(Potions.Bonus(content, g.State, PotionEffect.Accuracy) == 0.07 && Potions.Bonus(content, g.State, PotionEffect.Defence) == 0.07
            && Potions.Bonus(content, g.State, PotionEffect.Regen) == 0, "all-combat counts for accuracy, max hit, defence");
        g.State.Bank.Add("glowcap_fury", 1);
        g.UsePotion("glowcap_fury", out why);
        Check(Potions.Bonus(content, g.State, PotionEffect.MaxHit) == 0.08 && Potions.Bonus(content, g.State, PotionEffect.Accuracy) == 0, "fury: max hit only");
        var slot = Potions.Slot(g.State, PotionKind.Combat);
        int doses = slot.Doses;
        Check(g.StartCombat("chicken", out why), "fight: " + why);
        g.Tick(20);
        Check(slot.Doses < doses, "a dose per attack: " + slot.Doses);
        Check(Potions.Slot(g.State, PotionKind.Skilling).Doses == content.Item("moonleaf_fortune").Potion.Doses, "skilling potion untouched by combat");
    }

    /// <summary>Brewing: vials come from the shop, each brew takes one; the Herbalist's gloves give some back.</summary>
    static void HerbloreBrewing()
    {
        var g = HerbloreGame();
        string why;
        var vial = content.Item("vial");
        Check(vial.ShopPrice == 5 && vial.ShopSkill == "herblore", "vials sold in the Herblore shop");
        Check(g.CanBuySupply("log_normal", 1) == "Not for sale", "logs aren't supplies");
        long coins = 1000;
        g.State.Bank.Add(ItemIds.Coins, coins);
        long had = g.State.Coins;
        Check(g.BuySupply("vial", 10, out why) && g.State.Bank.Count("vial") == 10 && g.State.Coins == had - 50, "bought 10 for 50g: " + why);
        Check(g.State.Stats.Get(Stat.CoinsSpent) >= 50, "coins spent counted");
        g.State.Bank.TryRemove(ItemIds.Coins, g.State.Coins);
        Check(!g.BuySupply("vial", 1, out why) && why.StartsWith("Need"), "no coins: " + why);

        var node = content.Node("herblore", "brew_nettle_draught");
        Check(node != null && node.SkillId == "herblore" && node.LevelRequired == 1, "nettle draught brews at level 1");
        bool takesVial = false;
        foreach (var i in node.Inputs) if (i.ItemId == "vial") takesVial = true;
        Check(takesVial, "each brew takes a vial");
        g.State.Bank.Add("weeds", 30);
        Check(g.StartSkill("herblore", node.Id, out why), "brew: " + why);
        g.Tick(g.ActionSeconds(node) * 3 + 0.01);
        Check(g.State.Bank.Count("nettle_draught") >= 3, "brewed: " + g.State.Bank.Count("nettle_draught"));
        Check(g.State.Bank.Count("vial") <= 7, "vials used: " + g.State.Bank.Count("vial"));
        // Every potion sells for more than its vial and herbs (a philter, than its potion and glyphs).
        foreach (var it in content.ItemList)
        {
            if (it.Potion == null) continue;
            var n = it.Potion.Philter ? content.Node(Wells.SkillId, "distill_" + it.Id) : content.Node("herblore", "brew_" + it.Id);
            Check(n != null, it.Id + " has a brew");
            if (n == null) continue;
            long cost = 0;
            foreach (var i in n.Inputs) cost += (i.ItemId == "vial" ? vial.ShopPrice : content.Item(i.ItemId).SellValue) * (long)i.Count;
            Check(it.SellValue > cost, it.Id + " sells above its inputs: " + it.SellValue + " vs " + cost);
        }

        // Gloves: Spare gives the vial back now and then.
        var gloves = Gloves.For(content, "herblore");
        Check(gloves != null && gloves.Glove.Perk == GlovePerk.Spare, "herbalist's gloves spare vials");
        var gl = GlovedGame("herblore", node.Id, new SystemRng(3));
        gl.State.Bank.Add("weeds", 3000);
        gl.State.Bank.Add("vial", 1000 - gl.State.Bank.Count("vial"));
        gl.Tick(gl.ActionSeconds(node) * 200 + 0.01);
        long brewed = gl.State.Bank.Count("nettle_draught");
        long used = 1000 - gl.State.Bank.Count("vial");
        Check(brewed > 0 && used < brewed * 0.9, "gloves save vials: used " + used + " for " + brewed);
    }
}
