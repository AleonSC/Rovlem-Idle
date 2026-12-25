using System;
using System.Collections.Generic;
using System.Linq;
using System.IO;
using Lemrov;
using Lemrov.Save;
using Lemrov.Util;

static partial class Tests
{
    static void StyleArmourNeedsOwnStyle()
    {
        var g = NewGame();
        ItemDef robe = null, any = null;
        foreach (var it in content.ItemList)
        {
            if (it.Equip == null || it.Equip.Slot == EquipSlot.Weapon || it.Equip.Level < 20) continue;
            if (robe == null && it.Equip.SkillId == SkillIds.Magic) robe = it;
            if (any == null && it.Equip.SkillId == null && Outfits.SkillOf(it) == null) any = it;
        }
        Check(robe != null && any != null, "content has Sorcery armour and an any-style piece at level 20+");
        if (robe == null || any == null) return;
        g.DevSetLevel(SkillIds.Melee, 99);
        Check(Gear.CanWear(content, g.State, robe.Id) != null, "Melee 99 can't wear " + robe.Id + " (Sorcery " + robe.Equip.Level + ")");
        Check(Gear.Requirement(content, robe.Equip).StartsWith("Sorcery level"), "requirement names Sorcery: " + Gear.Requirement(content, robe.Equip));
        Check(Gear.CanWear(content, g.State, any.Id) == null, "Melee 99 wears any-style " + any.Id);
        g.DevSetLevel(SkillIds.Magic, robe.Equip.Level);
        Check(Gear.CanWear(content, g.State, robe.Id) == null, "Sorcery " + robe.Equip.Level + " wears " + robe.Id);

        // Gear already worn stays on when you no longer meet its level.
        g.State.Bank.Add(robe.Id, 1);
        string why;
        Check(g.Equip(robe.Id, out why), "equip " + robe.Id + ": " + why);
        g.DevSetLevel(SkillIds.Magic, 1);
        g.EquipBest();
        Check(Gear.Worn(g.State, robe.Equip.Slot) == robe.Id, "worn robe stays on");
    }

    static void GearPockets()
    {
        var c = ContentDb.CreateDefault();
        c.AddItem(new ItemDef { Id = "lucky_pebble", Name = "Lucky Pebble", Category = ItemCategory.Equipment, SellValue = 1,
            Equip = new EquipStats { Slot = EquipSlot.Pocket, Accuracy = 2 } });
        c.AddItem(new ItemDef { Id = "big_pebble", Name = "Big Pebble", Category = ItemCategory.Equipment, SellValue = 1,
            Equip = new EquipStats { Slot = EquipSlot.Pocket, Accuracy = 5 } });
        var g = new Game(c, GameState.CreateNew("p", "T", T0), new SystemRng(1));
        string why;
        g.State.Bank.Add("lucky_pebble", 2);
        Check(g.Equip("lucky_pebble", out why) && g.Equip("lucky_pebble", out why), "two pebbles: " + why);
        Check(Gear.Worn(g.State, EquipSlot.Pocket) == "lucky_pebble" && Gear.Worn(g.State, EquipSlot.Pocket2) == "lucky_pebble", "one in each pocket");
        Check(Gear.Totals(c, g.State).Accuracy == 4, "both pockets count");
        Check(!g.Equip("big_pebble", EquipSlot.Weapon, out why) && why == "Not in your bank", "bank checked first");
        g.State.Bank.Add("big_pebble", 1);
        Check(!g.Equip("big_pebble", EquipSlot.Weapon, out why) && why.StartsWith("Doesn't go"), "pockets only: " + why);
        Check(g.Equip("big_pebble", EquipSlot.Pocket2, out why) && g.State.Bank.Count("lucky_pebble") == 1, "chosen pocket swaps");
        Check(Gear.SlotName(EquipSlot.Pocket2) == "Pocket", "both called Pocket");
        g.Unequip(EquipSlot.Pocket);
        g.Unequip(EquipSlot.Pocket2);
        g.State.Bank.Add("big_pebble", 1);
        Check(g.EquipBest() == 2 && Gear.Worn(g.State, EquipSlot.Pocket) == "big_pebble" && Gear.Worn(g.State, EquipSlot.Pocket2) == "big_pebble", "equip best fills both");
        var back = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        Check(Gear.Worn(back, EquipSlot.Pocket2) == "big_pebble", "second pocket saved");
        c.AddItem(new ItemDef { Id = "bad_pebble", Name = "Bad", Category = ItemCategory.Equipment, SellValue = 1,
            Equip = new EquipStats { Slot = EquipSlot.Pocket2, Accuracy = 1 } });
        Check(string.Join("\n", c.Validate().ToArray()).Contains("bad_pebble: pocket items use"), "Pocket2 content caught");
    }

    static void GearEquip()
    {
        var g = NewGame();
        string why;
        Check(!g.Equip("copper_sword", out why) && why == "Not in your bank", "can't wear what you don't have: " + why);
        Check(!g.Equip("log_normal", out why) && why == "Can't be worn", "logs can't be worn");
        g.State.Bank.Add("copper_sword", 2);
        g.State.Bank.Add("bronze_sword", 1);
        int changes = 0;
        g.EquipmentChanged += () => changes++;
        Check(g.Equip("copper_sword", out why), "wear copper sword: " + why);
        Check(Gear.Worn(g.State, EquipSlot.Weapon) == "copper_sword" && g.State.Bank.Count("copper_sword") == 1, "sword leaves the bank");
        Check(!g.Equip("bronze_sword", out why) && why == "Requires Melee level 10", "bronze needs Melee 10: " + why);
        g.State.Skill(SkillIds.Melee).Xp = XpTable.XpForLevel(10);
        Check(g.Equip("bronze_sword", out why), "wear bronze sword");
        Check(g.State.Bank.Count("copper_sword") == 2 && !g.State.Bank.Has("bronze_sword"), "swap puts the old one back");
        Check(g.Unequip(EquipSlot.Weapon) && g.State.Bank.Count("bronze_sword") == 1 && Gear.Worn(g.State, EquipSlot.Weapon) == null, "unequip");
        Check(!g.Unequip(EquipSlot.Weapon), "empty slot");
        Check(changes == 3, "event per change: " + changes);
        // Worn gear can't be sold; equipping doesn't count as obtaining.
        g.Equip("bronze_sword");
        Check(g.SellItem("bronze_sword", 1) == 0, "worn gear isn't for sale");
        Check(g.State.Stats.Get(Stat.ItemGained("bronze_sword")) == 0, "no obtained stat from equipping");

        // Equip best: highest score you can wear, per slot.
        var b = NewGame();
        foreach (var id in new[] { "copper_helmet", "bronze_helmet", "iron_helmet", "copper_platebody", "copper_shield", "iron_sword" }) b.State.Bank.Add(id, 1);
        b.State.Skill(SkillIds.Melee).Xp = XpTable.XpForLevel(12);
        Check(b.EquipBest() == 3, "head, body, shield changed");
        Check(Gear.Worn(b.State, EquipSlot.Head) == "bronze_helmet", "best helmet you can wear: " + Gear.Worn(b.State, EquipSlot.Head));
        Check(Gear.Worn(b.State, EquipSlot.Weapon) == null, "iron sword needs Melee 20");
        Check(b.EquipBest() == 0, "nothing better left");
        var t = Gear.Totals(content, b.State);
        Check(t.Defence == content.Item("bronze_helmet").Equip.Defence + content.Item("copper_platebody").Equip.Defence + content.Item("copper_shield").Equip.Defence
            && t.Accuracy == content.Item("bronze_helmet").Equip.Accuracy + content.Item("copper_platebody").Equip.Accuracy, "totals add up (plate is Melee armour, and you punch with Melee)");
    }

    static void GearSetsHold()
    {
        var g = NewGame();
        string why;
        g.State.Bank.Add("copper_sword", 1);
        g.State.Bank.Add("copper_helmet", 2);
        g.State.Bank.Add("totem_normal", 1);
        g.Equip("copper_sword");
        g.Equip("totem_normal");
        Check(GearSets.Holds(g.State, SkillIds.Melee, EquipSlot.Weapon) == "copper_sword", "the worn set: what you wear");
        Check(GearSets.Holds(g.State, "woodcutting", EquipSlot.Weapon) == null, "a set with no gear yet: nothing");
        Check(GearSets.Holds(g.State, null, EquipSlot.Weapon) == null, "no set: nothing");
        g.StartSkill("woodcutting", "tree_normal", out why);
        g.Equip("copper_helmet");
        Check(GearSets.Holds(g.State, SkillIds.Melee, EquipSlot.Weapon) == "copper_sword" && GearSets.Holds(g.State, SkillIds.Melee, EquipSlot.Head) == null,
            "a set you don't wear: its active loadout");
        Check(GearSets.Holds(g.State, "woodcutting", EquipSlot.Head) == "copper_helmet", "the set you wear now");
        Check(GearSets.Holds(g.State, SkillIds.Melee, EquipSlot.Pocket) == "totem_normal", "pockets are shared");
        g.SetActiveLoadout(SkillIds.Melee, 1);
        Check(GearSets.Holds(g.State, SkillIds.Melee, EquipSlot.Weapon) == null, "another loadout picked: what that one has");
    }

    static void GearSetsPerSkill()
    {
        var g = NewGame();
        string why;
        Check(g.WornGearSet == SkillIds.Melee, "idle new game wears the combat set: " + g.WornGearSet);
        g.State.Bank.Add("copper_sword", 1);
        g.State.Bank.Add("copper_helmet", 2);
        g.State.Bank.Add("totem_normal", 2);
        g.State.Bank.Add("shrimp", 100);
        g.Equip("copper_sword");
        g.Equip("copper_helmet");
        g.Equip("totem_normal");
        // First time in a skill: its set starts empty (pockets stay).
        Check(g.StartSkill("woodcutting", "tree_normal", out why), "chop: " + why);
        Check(g.WornGearSet == "woodcutting" && Gear.Worn(g.State, EquipSlot.Weapon) == null && Gear.Worn(g.State, EquipSlot.Head) == null
            && g.State.Bank.Count("copper_sword") == 0, "new skill set starts empty");
        Check(g.GearSet(SkillIds.Melee).Presets[0][EquipSlot.Weapon] == "copper_sword" && g.HeldCount("copper_sword") == 1, "the combat loadout holds the sword, out of the bank");
        Check(Gear.Worn(g.State, EquipSlot.Pocket) == "totem_normal", "pockets kept");
        g.Equip("copper_helmet");
        // Combat brings its own loadout back, sword included.
        int sw = 0; g.GearSetWorn += (k, m) => sw++;
        Check(g.StartCombat("chicken", out why), "fight: " + why);
        Check(g.WornGearSet == SkillIds.Melee && Gear.Worn(g.State, EquipSlot.Weapon) == "copper_sword" && g.State.Bank.Count("copper_sword") == 0, "combat set on");
        Check(sw == 1, "one switch event");
        Check(Gear.Worn(g.State, EquipSlot.Pocket) == "totem_normal", "pockets stay whatever the set");
        // Back to woodcutting: no sword. Same skill again: nothing moves.
        g.StartSkill("woodcutting", "tree_normal", out why);
        Check(Gear.Worn(g.State, EquipSlot.Weapon) == null && Gear.Worn(g.State, EquipSlot.Head) == "copper_helmet", "woodcutting set on");
        g.StartSkill("woodcutting", "tree_normal", out why);
        Check(sw == 2, "no switch within a skill: " + sw);
        // Thieving gets its own (empty); combat still has the sword.
        g.StartSkill("thieving", content.Skill("thieving").Nodes[0].Id, out why);
        Check(g.WornGearSet == "thieving" && Gear.Worn(g.State, EquipSlot.Weapon) == null && Gear.Worn(g.State, EquipSlot.Head) == null, "thieving set: " + why);
        // A held piece isn't in the bank, so it can't be sold. One no longer in the game is dropped and reported.
        Check(g.SellItem("copper_sword", 1) == 0 && g.HeldCount("copper_sword") == 1, "a held sword can't be sold");
        g.GearSet(SkillIds.Melee).Presets[0][EquipSlot.Ring] = "no_such_ring";
        List<string> missing = null;
        g.GearSetWorn += (k, m) => missing = m;
        g.StartCombat("chicken", out why);
        Check(missing != null && missing.Contains("no_such_ring") && Gear.Worn(g.State, EquipSlot.Ring) == null, "gone item reported");
        Check(!g.GearSet(SkillIds.Melee).Presets[0].ContainsKey(EquipSlot.Ring) && Gear.Worn(g.State, EquipSlot.Weapon) == "copper_sword", "and dropped from the loadout");
        // Offline: the queue/time path is the same code, and items are never duplicated.
        long helmets = g.State.Bank.Count("copper_helmet") + g.HeldCount("copper_helmet");
        foreach (var kv in g.State.Equipment) if (kv.Value == "copper_helmet") helmets++;
        Check(helmets == 2, "two helmets in all: " + helmets);
    }

    static void GearSetsLoadouts()
    {
        var g = NewGame();
        string why;
        g.State.Bank.Add("copper_sword", 1);
        g.State.Bank.Add("copper_shield", 1);
        g.Equip("copper_sword");
        // Loadout 2 of combat: empty to start; switching to it while combat is worn changes gear now.
        var missing = g.SetActiveLoadout(SkillIds.Melee, 1);
        Check(missing.Count == 0 && Gear.Worn(g.State, EquipSlot.Weapon) == null && g.State.Bank.Count("copper_sword") == 0, "loadout 2 empty");
        Check(g.GearSet(SkillIds.Melee).Presets[0][EquipSlot.Weapon] == "copper_sword", "loadout 1 holds the sword");
        g.Equip("copper_shield");
        g.SetActiveLoadout(SkillIds.Melee, 0);
        Check(Gear.Worn(g.State, EquipSlot.Weapon) == "copper_sword" && Gear.Worn(g.State, EquipSlot.Shield) == null, "loadout 1 back");
        Check(g.GearSet(SkillIds.Melee).Presets[1][EquipSlot.Shield] == "copper_shield", "loadout 2 kept the shield");
        // Into a loadout you don't wear: from the bank, which it leaves; worn gear doesn't move.
        Check(!g.SetLoadoutItem("woodcutting", 2, EquipSlot.Weapon, "copper_sword", out why) && why == "Not in your bank", "a worn sword must come off first: " + why);
        g.State.Bank.Add("copper_sword", 1);
        Check(g.SetLoadoutItem("woodcutting", 2, EquipSlot.Weapon, "copper_sword", out why) && g.State.Bank.Count("copper_sword") == 0, "held, out of the bank: " + why);
        Check(!g.SetLoadoutItem("woodcutting", 2, EquipSlot.Head, "iron_helmet", out why) && why != null, "can't note what you lack: " + why);
        Check(!g.SetLoadoutItem("woodcutting", 2, EquipSlot.Head, "copper_sword", out why) && why.StartsWith("Doesn't go"), "slot must fit: " + why);
        Check(!g.SetLoadoutItem("woodcutting", 2, EquipSlot.Pocket, "copper_sword", out why), "pockets aren't in loadouts");
        Check(Gear.Worn(g.State, EquipSlot.Weapon) == "copper_sword", "the worn sword stays on");
        // The bank's Equip into a chosen set and loadout.
        g.State.Bank.Add("copper_helmet", 1);
        Check(g.EquipTo("mining", 1, "copper_helmet", out why) && g.GearSet("mining").Presets[1][EquipSlot.Head] == "copper_helmet", "bank saves to another set: " + why);
        Check(g.State.Bank.Count("copper_helmet") == 0 && Gear.Worn(g.State, EquipSlot.Head) == null, "held, not worn");
        Check(!g.EquipTo("mining", 1, "copper_helmet", out why) && why == "Already in this loadout", "no double save: " + why);
        Check(g.SetLoadoutItem("mining", 1, EquipSlot.Head, null, out why) && g.State.Bank.Count("copper_helmet") == 1
            && !g.GearSet("mining").Presets[1].ContainsKey(EquipSlot.Head), "remove sends it back to the bank");
        g.EquipTo("mining", 1, "copper_helmet", out why);
        g.State.Bank.Add("bone_helmet", 1);
        g.State.Skill(SkillIds.Melee).Xp = XpTable.XpForLevel(30);
        Check(g.EquipTo("mining", 1, "bone_helmet", out why) && g.State.Bank.Count("copper_helmet") == 1 && g.State.Bank.Count("bone_helmet") == 0,
            "a swap sends the old one back: " + why);
        // LastGearSet: the set an item last went into (the Gear window opens there); a removal leaves it.
        g.NoteGearSet("smithing");
        g.SetLoadoutItem("mining", 1, EquipSlot.Head, null, out why);
        Check(g.LastGearSet == "smithing", "removing isn't equipping");
        g.State.Bank.TryRemove("bone_helmet", 1);
        Check(g.EquipTo(g.WornGearSet, g.GearSet(g.WornGearSet).Active, "copper_helmet", out why) && Gear.Worn(g.State, EquipSlot.Head) == "copper_helmet", "worn loadout wears it: " + why);
        Check(g.LastGearSet == g.WornGearSet, "wearing names the worn set: " + g.LastGearSet);
        g.State.Bank.Add("bone_helmet", 1);
        g.EquipTo("fishing", 0, "bone_helmet", out why);
        Check(g.LastGearSet == "fishing", "holding names that set: " + g.LastGearSet);
        Check(SaveSerializer.FromJson(SaveSerializer.ToJson(g.State)).GearSetLast == "fishing", "last set saved");
        g.SetLoadoutItem("fishing", 0, EquipSlot.Head, null, out why);
        g.State.Bank.TryRemove("bone_helmet", 1);
        g.SetActiveLoadout("woodcutting", 2);
        Check(g.WornGearSet == SkillIds.Melee, "picking another set's loadout doesn't put it on");
        g.StartSkill("woodcutting", "tree_normal", out why);
        Check(g.WornGearSet == "woodcutting" && Gear.Worn(g.State, EquipSlot.Weapon) == "copper_sword", "woodcutting wears loadout 3");
        // Save round trip.
        var back = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        Check(back.GearSetWorn == "woodcutting" && back.GearSets["woodcutting"].Active == 2
            && back.GearSets[SkillIds.Melee].Presets[1][EquipSlot.Shield] == "copper_shield", "sets saved");
        var again = new Game(content, back, new SystemRng(1));
        again.StartCombat("chicken", out why);
        Check(Gear.Worn(again.State, EquipSlot.Weapon) == "copper_sword", "loaded combat set works: " + why);
        // While chopping: preview the combat set (UI odds), equip best into it, switch style into it; nothing worn moves.
        var w = NewGame();
        w.State.Bank.Add("copper_sword", 1);
        w.State.Bank.Add("copper_helmet", 1);
        w.State.Bank.Add("crude_bow", 1);
        w.StartSkill("woodcutting", "tree_normal", out why);
        Check(w.EquipBest(SkillIds.Melee) == 2 && Gear.Worn(w.State, EquipSlot.Weapon) == null && w.State.Bank.Count("copper_sword") == 0, "equip best puts into combat, wears nothing");
        int maxHit = 0;
        w.PreviewGearSet(SkillIds.Melee, () => maxHit = CombatFormulas.PlayerMaxHit(content, w.State));
        Check(maxHit > CombatFormulas.PlayerMaxHit(content, w.State) && Gear.Worn(w.State, EquipSlot.Weapon) == null, "preview shows the sword, then puts it back");
        Check(w.UseStyle(SkillIds.Ranged) == null && w.GearSet(SkillIds.Ranged).Presets[0][EquipSlot.Weapon] == "crude_bow" && w.State.Bank.Count("crude_bow") == 0
            && w.GearSet(SkillIds.Melee).Presets[0][EquipSlot.Weapon] == "copper_sword" && w.CombatSet == SkillIds.Ranged, "style picks into its own loadout; the sword stays in Melee's");
        // A save from before gear sets: what's worn becomes the current set.
        var old = GameState.CreateNew("p2", "Old", T0);
        old.Equipment[EquipSlot.Weapon] = "copper_sword";
        var og = new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(old).Replace("\"gearSets\"", "\"gearSetsGone\"")), new SystemRng(1));
        Check(og.WornGearSet == SkillIds.Melee && og.GearSet(SkillIds.Melee).Presets[0][EquipSlot.Weapon] == "copper_sword", "old save adopts worn gear");
        // v11 save: other loadouts only noted their items. They take them out of the bank; a missing one is dropped.
        var v11 = NewGame();
        v11.State.Bank.Add("copper_sword", 1);
        v11.State.Bank.Add("copper_helmet", 1);
        v11.Equip("copper_helmet");
        v11.State.Bank.Add("copper_helmet", 1);
        v11.GearSet("mining").Presets[0][EquipSlot.Weapon] = "copper_sword";
        v11.GearSet("mining").Presets[0][EquipSlot.Head] = "copper_helmet";
        v11.GearSet("fishing").Presets[2][EquipSlot.Weapon] = "copper_sword"; // one sword, noted twice
        string j11 = SaveSerializer.ToJson(v11.State).Replace("\"version\": " + SaveSerializer.CurrentVersion, "\"version\": 11");
        var m = new Game(content, SaveSerializer.FromJson(j11), new SystemRng(1));
        Check(m.State.Bank.Count("copper_sword") == 0 && m.HeldCount("copper_sword") == 1, "noted sword held once: " + m.HeldCount("copper_sword"));
        Check(m.State.Bank.Count("copper_helmet") == 0 && Gear.Worn(m.State, EquipSlot.Head) == "copper_helmet" && m.HeldCount("copper_helmet") == 1, "worn loadout untouched, spare helmet held");
        Check(m.GearSet("mining").Presets[0].Count + m.GearSet("fishing").Presets[2].Count == 2, "the second note of the sword dropped");
    }

    static void SkillingOutfits()
    {
        var g = NewGame();
        string why;
        const string O = "outfit_woodcutting";
        Check(Outfits.For(content, "woodcutting").Id == O, "one per skill");
        foreach (var sk in content.SkillList)
            Check((sk.Kind == SkillKind.Gathering || sk.Kind == SkillKind.Processing) == (Outfits.For(content, sk.Id) != null), "outfit for every trade: " + sk.Id);
        // Shop
        Check(!g.BuyOutfit(O, out why) && why.StartsWith("Need"), "costs coins: " + why);
        long cost = content.Item(O).Outfit.Cost;
        g.State.Bank.Add(ItemIds.Coins, cost);
        Check(g.BuyOutfit(O, out why) && g.State.Bank.Count(O) == 1 && g.State.Coins == 0, "bought into the bank");
        Check(Completion.HasItem(g.State, O), "counts as obtained");
        g.State.Bank.Add(ItemIds.Coins, cost);
        Check(!g.BuyOutfit(O, out why) && why == "You already have one" && g.State.Coins == cost, "only one: " + why);
        g.State.Bank.TryRemove(ItemIds.Coins, cost);
        // Buying only fills the bank: no loadout is touched, nothing is put on
        Check(!g.State.GearSets.ContainsKey("woodcutting"), "buying doesn't make or fill the woodcutting set");
        Check(Gear.Worn(g.State, EquipSlot.Body) == null, "buying doesn't put it on");
        // Only in its own skill's gear set
        Check(g.CanEquip(O, EquipSlot.Body) != null, "can't wear it in another set");
        Check(g.CanSetLoadoutItem("fishing", O, EquipSlot.Body) != null, "can't save it in another skill's set");
        Check(!g.SetLoadoutItem(SkillIds.Melee, 1, EquipSlot.Body, O, out why) && why.StartsWith("Only for"), "nor combat: " + why);
        Check(g.Equip(O, out why) && g.GearSet("woodcutting").Presets[0][EquipSlot.Legs] == O && Gear.Worn(g.State, EquipSlot.Body) == null,
            "equip from the bank saves it in its own set: " + why);
        g.StartSkill("woodcutting", "tree_normal", out why);
        foreach (var sl in Outfits.Slots) Check(Gear.Worn(g.State, sl) == O, "goes on when training: " + sl);
        // One item in three slots
        g.Unequip(EquipSlot.Body);
        g.State.Bank.Add("copper_helmet", 1);
        g.Equip("copper_helmet");
        Check(g.Equip(O, out why), "wear: " + why);
        foreach (var sl in Outfits.Slots) Check(Gear.Worn(g.State, sl) == O, "fills " + sl);
        Check(g.State.Bank.Count(O) == 0 && g.State.Bank.Count("copper_helmet") == 1, "helmet came off, outfit out of the bank");
        Check(Gear.Totals(content, g.State).Defence == 0, "no combat stats");
        Check(g.Unequip(EquipSlot.Legs) && g.State.Bank.Count(O) == 1, "taking off the legs returns the outfit");
        foreach (var sl in Outfits.Slots) Check(Gear.Worn(g.State, sl) == null, "all three slots empty: " + sl);
        g.Equip(O, EquipSlot.Head, out why);
        Check(Gear.Worn(g.State, EquipSlot.Legs) == O, "equipping in the head slot fills all three");
        g.Equip("copper_helmet");
        Check(Gear.Worn(g.State, EquipSlot.Body) == null && g.State.Bank.Count(O) == 1, "a helmet over it sends the whole outfit back");
        g.Unequip(EquipSlot.Head);
        // A save with an outfit in another skill's set: it's moved to its own on load
        var bad = NewGame();
        bad.WearGearSet("fishing", 0);
        bad.GearSet("fishing").Presets[1][EquipSlot.Body] = "outfit_mining";
        var fixedUp = new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(bad.State)), new SystemRng(1));
        Check(!fixedUp.GearSet("fishing").Presets[1].ContainsValue("outfit_mining"), "dropped from the fishing set");
        Check(!fixedUp.State.GearSets.ContainsKey("mining") && fixedUp.State.Bank.Count("outfit_mining") == 1, "left in the bank, not forced into the mining set");
        // Taking it out of its set sticks after a reload
        var off = NewGame();
        off.State.Bank.Add("outfit_mining", 1);
        off.StartSkill("mining", "rock_copper", out why);
        Check(off.Equip("outfit_mining") && Gear.Worn(off.State, EquipSlot.Body) == "outfit_mining", "worn for mining");
        off.Unequip(EquipSlot.Body);
        var offBack = new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(off.State)), new SystemRng(1));
        Check(Gear.Worn(offBack.State, EquipSlot.Body) == null && !offBack.GearSet("mining").Presets[0].ContainsValue("outfit_mining"), "a removed outfit stays off after loading");
        // XP bonus, only in its skill
        g.StartSkill("woodcutting", "tree_normal", out why);
        g.Equip(O);
        Check(g.BestFor(EquipSlot.Body) == null, "equip best leaves an outfit on");
        double before = g.State.Skill("woodcutting").Xp;
        g.AddXp("woodcutting", 100);
        double gained = g.State.Skill("woodcutting").Xp - before;
        Check(gained > 0 && Math.Abs(g.State.Stats.Get(Stat.OutfitXp) - gained * 0.05 / 1.05) < 1e-6, "+5% woodcutting XP: " + gained);
        double mb = g.State.Skill("mining").Xp;
        g.AddXp("mining", 100);
        Check(Math.Abs(g.State.Skill("mining").Xp - mb - 100 * g.PetXpMultiplier("mining")) < 1e-6, "no bonus elsewhere");
        // Gear sets: the outfit stays in the woodcutting set
        Check(g.WornGearSet == "woodcutting" && Gear.Worn(g.State, EquipSlot.Head) == O, "in the woodcutting set");
        g.StartCombat("chicken", out why);
        Check(Gear.Worn(g.State, EquipSlot.Body) == null && g.State.Bank.Count(O) == 0 && g.HeldCount(O) == 1, "combat set takes it off, woodcutting holds it");
        g.State.Bank.Add(ItemIds.Coins, cost);
        Check(!g.BuyOutfit(O, out why) && why == "You already have one", "a held outfit counts as owned");
        g.State.Bank.TryRemove(ItemIds.Coins, cost);
        g.StartSkill("woodcutting", "tree_normal", out why);
        foreach (var sl in Outfits.Slots) Check(Gear.Worn(g.State, sl) == O, "back on for woodcutting: " + sl);
        Check(g.State.Bank.Count(O) == 0, "only one outfit used");
        // Saving it into a loadout you don't wear, and clearing one slot clears all
        g.State.Bank.Add("outfit_mining", 1);
        Check(g.SetLoadoutItem("mining", 0, EquipSlot.Legs, "outfit_mining", out why), "note in mining: " + why);
        foreach (var sl in Outfits.Slots) Check(g.GearSet("mining").Presets[0][sl] == "outfit_mining", "noted in " + sl);
        g.SetLoadoutItem("mining", 0, EquipSlot.Head, null, out why);
        Check(g.GearSet("mining").Presets[0].Count == 0, "cleared whole");
        // Save round trip keeps it in three slots
        var back = new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(g.State)), new SystemRng(1));
        foreach (var sl in Outfits.Slots) Check(Gear.Worn(back.State, sl) == O, "saved in " + sl);
        Check(back.Unequip(EquipSlot.Body) && back.State.Bank.Count(O) == 1, "loaded outfit comes off whole");
    }

    /// <summary>A game at level 99 in a skill, wearing that skill's gloves (bought, then trained), with this rng.</summary>
    static Game GlovedGame(string skill, string node, IRng rng)
    {
        var g = new Game(content, GameState.CreateNew("p1", "Test", T0), rng);
        g.DevOpenAllAreas();
        AllMasters(g);
        g.State.Skill(skill).Xp = XpTable.XpForLevel(99);
        var gl = Gloves.For(content, skill);
        g.State.Bank.Add(ItemIds.Coins, gl.Glove.Cost);
        string why;
        Check(g.BuyGloves(gl.Id, out why), "buy " + gl.Id + ": " + why);
        Check(Gear.Worn(g.State, EquipSlot.Gloves) == null && !g.State.GearSets.ContainsKey(skill), "bought into the bank only: " + gl.Id);
        Check(g.Equip(gl.Id, out why), "equip " + gl.Id + " into its set: " + why);
        foreach (var i in g.Inputs(content.Node(skill, node))) g.State.Bank.Add(i.ItemId, i.Count * 5);
        Check(g.StartSkill(skill, node, out why), "train " + skill + ": " + why);
        Check(Gear.Worn(g.State, EquipSlot.Gloves) == gl.Id, gl.Id + " go on when training");
        return g;
    }

    static void SkillingJewellery()
    {
        string why;
        // Every trade is helped by exactly one gem; each gem has a silver and gold band and pendant, gold the stronger.
        var helped = new Dictionary<string, int>();
        foreach (var jg in ContentDb.JewelGems)
        {
            foreach (var sk in jg.Skills) helped[sk] = (helped.ContainsKey(sk) ? helped[sk] : 0) + 1;
            Check(jg.Silver < jg.Gold, jg.Gem + ": silver before gold");
            foreach (var m in new[] { "silver", "gold" })
                foreach (var k in new[] { "band", "pendant" })
                {
                    var it = content.Item(m + "_" + jg.Gem + "_" + k);
                    Check(it != null && it.Jewel != null, m + " " + jg.Gem + " " + k + " exists");
                    if (it == null || it.Jewel == null) continue;
                    Check(it.Equip.Slot == (k == "band" ? EquipSlot.Ring : EquipSlot.Amulet) && Gear.Score(it.Equip) == 0, it.Id + ": slot, no combat stats");
                    Check(it.Jewel.Kind == (k == "band" ? JewelKind.Speed : JewelKind.Xp), it.Id + ": bands speed, pendants XP");
                    Check(it.Jewel.Value == (m == "gold" ? ContentDb.GoldJewelBonus : ContentDb.SilverJewelBonus), it.Id + ": metal sets the bonus");
                    var node = content.Node("crafting", "craft_" + it.Id);
                    Check(node != null && node.LevelRequired == (m == "gold" ? jg.Gold : jg.Silver) && node.Inputs[0].ItemId == "bar_" + m && node.Inputs[1].ItemId == jg.Gem, it.Id + ": crafted from its metal and gem");
                }
        }
        foreach (var sk in content.SkillList)
            if (sk.Kind == SkillKind.Gathering || sk.Kind == SkillKind.Processing)
                Check(helped.ContainsKey(sk.Id) && helped[sk.Id] == 1, "one gem helps " + sk.Id);
        Check(Jewellery.Describe(content, content.Item("silver_amethyst_band").Jewel) == "+5% speed in Woodcutting, Fletching, Hunter and Devotion", "described");

        // Worn in a skill's set: the band speeds it up, the pendant adds XP, other skills untouched.
        var g = NewGame();
        var tree = content.Node("woodcutting", "tree_normal");
        double baseSecs = g.ActionSeconds(tree);
        Check(g.StartSkill("woodcutting", tree.Id, out why), "chop: " + why);
        g.State.Bank.Add("gold_amethyst_band", 1);
        g.State.Bank.Add("silver_amethyst_pendant", 1);
        g.State.Bank.Add("silver_ruby_band", 1);
        Check(g.Equip("gold_amethyst_band", out why) && Gear.Worn(g.State, EquipSlot.Ring) == "gold_amethyst_band", "band in the ring slot: " + why);
        Check(g.Equip("silver_amethyst_pendant", out why) && Gear.Worn(g.State, EquipSlot.Amulet) == "silver_amethyst_pendant", "pendant in the amulet slot: " + why);
        Check(Math.Abs(g.ActionSeconds(tree) - baseSecs / 1.10) < 1e-9, "gold band: +10% speed");
        double xp = g.State.Skill("woodcutting").Xp;
        g.AddXp("woodcutting", 100);
        Check(Math.Abs(g.State.Skill("woodcutting").Xp - xp - 100 * 1.05 * g.PetXpMultiplier("woodcutting")) < 1e-6, "silver pendant: +5% XP");
        Check(g.State.Stats.Get(Stat.JewelleryXp) > 0, "jewellery XP counted");
        double mining = g.State.Skill("mining").Xp;
        g.AddXp("mining", 100);
        Check(Math.Abs(g.State.Skill("mining").Xp - mining - 100 * g.PetXpMultiplier("mining")) < 1e-6, "no bonus for another gem's skills");
        Check(g.BestFor(EquipSlot.Ring) == null && g.BestFor(EquipSlot.Amulet) == null, "equip best leaves skilling jewellery on");
        Check(g.CanSetLoadoutItem("mining", "silver_ruby_band", EquipSlot.Ring) == null, "goes in any skill's set");
        Check(g.CanSetLoadoutItem(SkillIds.Melee, "silver_ruby_band", EquipSlot.Ring) == null, "even the combat set (it just does nothing there)");
        var back = new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(g.State)), new SystemRng(1));
        Check(Gear.Worn(back.State, EquipSlot.Ring) == "gold_amethyst_band", "saved");
        g.StartCombat("chicken", out why);
        Check(Gear.Worn(g.State, EquipSlot.Ring) != "gold_amethyst_band", "the combat set doesn't wear the woodcutting set's band");

        // Silver and gold: mined, smelted; gold also makes the gold ring combat rings are set in.
        Check(content.Node("mining", "rock_silver").LevelRequired < content.Node("mining", "rock_gold").LevelRequired, "silver rock before gold");
        Check(content.Node("smithing", "smelt_silver").Outputs[0].ItemId == "bar_silver" && content.Node("smithing", "smelt_gold").Outputs[0].ItemId == "bar_gold", "smelted");
        var ring = content.Node("crafting", "craft_gold_ring");
        Check(ring != null && ring.Inputs[0].ItemId == "bar_gold" && ring.Inputs[0].Count * content.Item("bar_gold").SellValue <= content.Item("gold_ring").SellValue * 1.0,
            "gold ring crafted from gold bars");
    }

    static void SkillGlovesRules()
    {
        string why;
        // One pair per trade, each with its own perk
        var perks = new HashSet<GlovePerk>();
        foreach (var sk in content.SkillList)
        {
            var it = Gloves.For(content, sk.Id);
            bool trade = sk.Kind == SkillKind.Gathering || sk.Kind == SkillKind.Processing;
            Check(trade == (it != null), "gloves for every trade: " + sk.Id);
            if (it == null) continue;
            Check(perks.Add(it.Glove.Perk), "own perk: " + it.Id);
            Check(it.Equip.Slot == EquipSlot.Gloves && Gear.Score(it.Equip) == 0, "gloves slot, no combat stats: " + it.Id);
            Check(!string.IsNullOrEmpty(Gloves.Describe(it.Glove)), "described: " + it.Id);
        }
        Check(perks.Count == Enum.GetValues(typeof(GlovePerk)).Length, "every perk used");

        // Shop: locked until level 99, then costs coins
        var g = NewGame();
        const string G = "gloves_smithing";
        long cost = content.Item(G).Glove.Cost;
        g.State.Bank.Add(ItemIds.Coins, cost);
        Check(!g.BuyGloves(G, out why) && why.StartsWith("Reach level 99"), "locked below 99: " + why);
        g.State.Skill("smithing").Xp = XpTable.XpForLevel(98);
        Check(g.CanBuyGloves(G) != null, "still locked at 98");
        g.State.Skill("smithing").Xp = XpTable.XpForLevel(99);
        g.State.Bank.TryRemove(ItemIds.Coins, 1);
        Check(!g.BuyGloves(G, out why) && why.StartsWith("Need"), "costs coins: " + why);
        g.State.Bank.Add(ItemIds.Coins, 1);
        Check(g.BuyGloves(G, out why) && g.State.Bank.Count(G) == 1 && g.State.Coins == 0, "bought into the bank: " + why);
        Check(Completion.HasItem(g.State, G), "counts as obtained");
        g.State.Bank.Add(ItemIds.Coins, cost);
        Check(g.CanBuyGloves(G) == "You already have a pair", "only one pair");
        g.State.Bank.TryRemove(ItemIds.Coins, cost);
        Check(!g.State.GearSets.ContainsKey("smithing") && Gear.Worn(g.State, EquipSlot.Gloves) == null, "buying doesn't touch any loadout");
        Check(g.Equip(G, out why) && g.GearSet("smithing").Presets[0][EquipSlot.Gloves] == G, "equip saves them in the smithing set: " + why);
        Check(g.CanSetLoadoutItem(SkillIds.Melee, G, EquipSlot.Gloves).StartsWith("Only for"), "not in the combat set");
        Check(g.State.Bank.Count(G) == 0 && g.HeldCount(G) == 1 && g.CanBuyGloves(G) == "You already have a pair", "held by smithing, still owned");
        Check(g.CanSetLoadoutItem("mining", G, EquipSlot.Gloves) != null, "nor another skill's");
        var smelt = content.Node("smithing", "smelt_bronze");
        double keep = g.KeepChance(smelt);
        g.State.Bank.Add("ore_copper", 10); g.State.Bank.Add("ore_tin", 10);
        Check(g.StartSkill("smithing", "smelt_bronze", out why) && Gear.Worn(g.State, EquipSlot.Gloves) == G, "on while smithing: " + why);
        Check(Math.Abs(g.KeepChance(smelt) - keep - 0.15) < 1e-9, "Keep: +15% to keep materials");
        Check(g.BestFor(EquipSlot.Gloves) == null, "equip best leaves skill gloves on");
        var back = new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(g.State)), new SystemRng(1));
        Check(Gear.Worn(back.State, EquipSlot.Gloves) == G, "saved");
        g.StartCombat("chicken", out why);
        Check(Gear.Worn(g.State, EquipSlot.Gloves) == null && g.State.Bank.Count(G) == 0 && g.HeldCount(G) == 1, "combat set takes them off, smithing holds them");
        // A save with gloves in another skill's set: moved to their own on load
        var bad = NewGame();
        bad.GearSet("fishing").Presets[1][EquipSlot.Gloves] = "gloves_mining";
        var fixedUp = new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(bad.State)), new SystemRng(1));
        Check(!fixedUp.GearSet("fishing").Presets[1].ContainsValue("gloves_mining") && fixedUp.State.Bank.Count("gloves_mining") == 1, "dropped from the fishing set, still in the bank");

        // Perks, one by one (FixedRng: every roll returns Value)
        var w = GlovedGame("woodcutting", "tree_normal", new FixedRng { Value = 0.04 }); // under the 5% nest, over the tree's own
        w.Tick(w.ActionSeconds(content.Node("woodcutting", "tree_normal")) + 0.01);
        Check(w.State.Bank.Count("bird_nest") == 1, "Nest: a bird nest with the log");
        var m = GlovedGame("mining", "rock_copper", new FixedRng { Value = 0.02 });
        m.Tick(m.ActionSeconds(content.Node("mining", "rock_copper")) + 0.01);
        Check(m.State.Bank.Count("sapphire") == 1, "Gem: a sapphire with the ore");
        var f = GlovedGame("fishing", "spot_shrimp", new FixedRng { Value = 0.1 });
        f.Tick(f.ActionSeconds(content.Node("fishing", "spot_shrimp")) + 0.01);
        Check(f.State.Bank.Count("shrimp") > 0 && f.State.Bank.Count("raw_shrimp") == 0, "Cooked: the catch comes out cooked");
        var fr = GlovedGame("foraging", "flax_patch", new FixedRng { Value = 0 }); // junk would always hit
        fr.Tick(fr.ActionSeconds(content.Node("foraging", "flax_patch")) * 3 + 0.01);
        Check(fr.State.Stats.Get(Stat.SkillJunk("foraging")) == 0 && fr.State.Bank.Count("flax") > 0, "NoJunk: no junk");
        Check(fr.ForageJunk(content.Node("foraging", "flax_patch")) == 0, "NoJunk: the wiki's junk chance is 0 too");
        var th = GlovedGame("thieving", "npc_farmer", new SystemRng(1));
        var farmer = content.Node("thieving", "npc_farmer");
        double plain = TheftDef.Chance(farmer, 99 + 1); // stealth: level 99, proficiency 1, no items
        Check(Math.Abs(((SkillAction)th.CurrentAction).SuccessChance - (1 - (1 - plain) * 0.5)) < 1e-9, "Slippery: caught half as often");
        Check(Math.Abs(th.TheftChanceWorn(farmer) - ((SkillAction)th.CurrentAction).SuccessChance) < 1e-9, "Slippery: the wiki's chance is the rolled one");
        var sail = content.Skill("sailing").Nodes[0];
        var plainSail = NewGame(); plainSail.State.Skill("sailing").Xp = XpTable.XpForLevel(99);
        var sa = GlovedGame("sailing", sail.Id, new SystemRng(1));
        Check(Math.Abs(plainSail.ActionSeconds(sail) / sa.ActionSeconds(sail) - 1.15) < 1e-9, "Swift: 15% faster");
        var cook = content.Node("cooking", "cook_shrimp");
        var plainCook = NewGame();
        var ck = GlovedGame("cooking", "cook_shrimp", new SystemRng(1));
        Check(Math.Abs(ck.ExtraChance(cook) - plainCook.ExtraChance(cook) - 0.15) < 1e-9, "Double: +15% double output");
        Check(Math.Abs(plainCook.ActionSeconds(cook) - ck.ActionSeconds(cook)) < 1e-9 && plainSail.KeepChance(cook) == ck.KeepChance(cook), "no other skill's perk");
        // Crafting: double proficiency XP; Fletching: clicks push twice as far
        var craftNode = content.Skill("crafting").Nodes[0];
        var cr = GlovedGame("crafting", craftNode.Id, new FixedRng { Value = 0.99 });
        cr.Tick(cr.ActionSeconds(craftNode) + 0.01);
        Check(Math.Abs(cr.State.Skill("crafting").GetProficiencyXp(craftNode.Id) - craftNode.ProficiencyXpPerAction * 2) < 1e-9, "Proficiency: double proficiency XP");
        var fl = GlovedGame("fletching", "fletch_crude_bow", new SystemRng(1));
        fl.ActiveClick();
        Check(Math.Abs(fl.CurrentAction.Progress01 - GameRules.ActiveClickFraction * 2) < 1e-9, "Nimble: a click pushes twice as far");
        // Inscription: coins worth a quarter of what you made
        NodeDef ins = null;
        foreach (var n in content.Skill("inscription").Nodes) if (ins == null || n.LevelRequired < ins.LevelRequired) ins = n;
        var sc = GlovedGame("inscription", ins.Id, new FixedRng { Value = 0.99 });
        long paid = 0; // from the action itself (achievement rewards also pay coins)
        sc.ActionCompleted += info => { foreach (var st in info.Gained) if (st.ItemId == ItemIds.Coins) paid += st.Count; };
        sc.Tick(sc.ActionSeconds(ins) + 0.01);
        var made = content.Item(ins.Outputs[0].ItemId);
        long expect = (long)Math.Round(made.SellValue * sc.State.Bank.Count(made.Id) * 0.25);
        Check(expect > 0 && paid == expect, "Stipend: " + paid + " coins, expected " + expect);
    }

    static void GearCombat()
    {
        var bare = NewGame();
        var geared = NewGame();
        foreach (var sk in new[] { SkillIds.Melee, SkillIds.Hitpoints })
        {
            bare.State.Skill(sk).Xp = XpTable.XpForLevel(25);
            geared.State.Skill(sk).Xp = XpTable.XpForLevel(25);
        }
        foreach (var p in new[] { "sword", "gauntlets", "helmet", "boots", "shield", "platelegs", "platebody" }) { geared.State.Bank.Add("iron_" + p, 1); }
        Check(geared.EquipBest() == 7, "full iron worn");
        var sk2 = content.Monster("skeleton");
        Check(CombatFormulas.PlayerMaxHit(content, geared.State) == CombatFormulas.PlayerMaxHit(content, bare.State) + content.Item("iron_sword").Equip.Strength
            + content.Item("iron_helmet").Equip.Strength + content.Item("iron_platelegs").Equip.Strength + content.Item("iron_platebody").Equip.Strength, "sword and plate add max hit");
        Check(CombatFormulas.PlayerHitChance(content, geared.State, sk2) > CombatFormulas.PlayerHitChance(content, bare.State, sk2), "accuracy helps");
        Check(CombatFormulas.MonsterHitChance(content, geared.State, sk2) < CombatFormulas.MonsterHitChance(content, bare.State, sk2) * 0.7, "armour helps a lot");
        Check(CombatFormulas.SecondsPerKill(content, geared.State, sk2) < CombatFormulas.SecondsPerKill(content, bare.State, sk2), "faster kills");
        // Played out: the same 30 minutes with the same rolls kill more with gear.
        string why;
        foreach (var g in new[] { bare, geared }) { g.State.Bank.Add("shrimp", 5000); g.SetFood("shrimp"); g.StartCombat("skeleton", out why); g.Tick(1800); }
        double kb = bare.State.Stats.Get(Stat.Kills("skeleton")), kg = geared.State.Stats.Get(Stat.Kills("skeleton"));
        Check(kg > kb * 1.3, "gear kills more: " + kg + " vs " + kb);
        Check(kg > 0, "iron kills skeletons");
        Check(bare.State.Stats.Get(Stat.Deaths) > 0 && geared.State.Stats.Get(Stat.Deaths) == 0, "no armour three tiers behind dies; iron lives");
    }

    static void GearContent()
    {
        // Every metal makes every piece, from its own bars, and the piece is better than the metal before it.
        foreach (var piece in new[] { "sword", "gauntlets", "helmet", "boots", "shield", "platelegs", "platebody" })
        {
            int prev = 0;
            foreach (var metal in GearMetals)
            {
                var it = content.Item(metal + "_" + piece);
                var n = content.Node("smithing", "smith_" + metal + "_" + piece);
                Check(it != null && it.Equip != null && n != null && n.Inputs[0].ItemId == "bar_" + metal && n.Outputs[0].ItemId == it.Id, metal + " " + piece + " is smithed from its bars");
                if (it == null || it.Equip == null) continue;
                Check(Gear.Score(it.Equip) > prev, it.Id + " beats the tier before");
                prev = Gear.Score(it.Equip);
                Check(it.SellValue > n.Inputs[0].Count * content.Item(n.Inputs[0].ItemId).SellValue, it.Id + " sells for more than its bars");
            }
        }
        // Monster-only gear: dropped, not smithed, and each higher monster is tougher than the one before.
        foreach (var id in new[] { "bone_helmet", "troll_club", "wyvern_shield" })
        {
            var src = Completion.Sources(content, id);
            Check(src.Count > 0, id + " has a source");
            foreach (var sk in content.SkillList) foreach (var n in sk.Nodes) foreach (var o in n.Outputs) Check(o.ItemId != id, id + " is monster-only");
        }
        MonsterDef last = null;
        foreach (var m in content.MonsterList)
        {
            if (content.DungeonOf(m.Id) != null) continue; // a dungeon's are met one after another, with a boss far above them
            if (last != null) Check(m.Hitpoints > last.Hitpoints && m.AttackLevel >= last.AttackLevel, m.Id + " is tougher than " + last.Id);
            last = m;
        }
        // Worn gear survives a save; bad slots and unknown items are dropped harmlessly.
        var g = NewGame();
        g.State.Bank.Add("copper_shield", 1);
        g.Equip("copper_shield");
        var back = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        Check(Gear.Worn(back, EquipSlot.Shield) == "copper_shield" && !back.Bank.Has("copper_shield"), "worn gear saved");
        var json = SaveSerializer.ToJson(g.State).Replace("\"Shield\"", "\"Tail\"");
        Check(SaveSerializer.FromJson(json).Equipment.Count == 0, "unknown slot ignored");
        back.Equipment[EquipSlot.Head] = "no_such_item";
        Check(Gear.Totals(content, back).Defence == content.Item("copper_shield").Equip.Defence, "unknown item adds nothing");
    }

    static readonly string[] Metals = { "bronze", "iron", "steel", "duskite", "starsteel" };
    /// <summary>Every smithed gear metal, one per armour tier (worn at 1, 10, 20 ... 90).</summary>
    static readonly string[] GearMetals = { "copper", "bronze", "iron", "steel", "titanium", "duskite", "starsteel", "starforged", "aurorite", "astralite" };

    /// <summary>Every style's tiered gear is worn on one ladder with the same bonus multiple at each level: plate and
    /// swords every 10 levels (1, 10 ... 90), leather and robes too, and bows and staves (a wood for each).
    /// Only the Astral Bow and Staff sit above it, at 95.</summary>
    static void GearLadder()
    {
        var c = content;
        var metalLadder = new[] { 1, 10, 20, 30, 40, 50, 60, 70, 80, 90 };
        var woods = new[] { "normal", "oak", "willow", "hickory", "maple", "mahogany", "yew", "ebony", "ironwood", "elderwood" };
        var swords = GearMetals.Select(m => m + "_sword").ToArray();
        var sets = new[] {
            new { N = "swords", Ids = swords, Levels = metalLadder },
            new { N = "plate", Ids = GearMetals.Select(m => m + "_platebody").ToArray(), Levels = metalLadder },
            new { N = "leather", Ids = new[] { "leather", "hardleather", "snakeskin", "pigskin", "crocskin", "frostfur", "stonehide", "shadowhide", "mammoth", "rifthide" }.Select(t => t + "_body").ToArray(), Levels = metalLadder },
            new { N = "robes", Ids = new[] { "linen", "cotton", "wool", "thistledown", "lotus", "seasilk", "mothsilk", "nightbloom", "emberweave", "astral" }.Select(t => t + "_robe_top").ToArray(), Levels = metalLadder },
            new { N = "bows", Ids = woods.Select(w => "bow_" + w).ToArray(), Levels = metalLadder },
            new { N = "staves", Ids = woods.Select(w => "staff_" + w).ToArray(), Levels = metalLadder } };
        var sword0 = c.Item(swords[0]).Equip;
        foreach (var set in sets)
        {
            Check(set.Ids.Length == set.Levels.Length, set.N + ": one piece per step");
            var first = c.Item(set.Ids[0]).Equip;
            for (int i = 0; i < set.Ids.Length; i++)
            {
                var e = c.Item(set.Ids[i]).Equip;
                Check(e.Level == set.Levels[i], set.Ids[i] + " is worn at " + set.Levels[i] + ": " + e.Level);
                // The same multiple of the first piece as the sword worn at that level (within rounding).
                var sword = c.Item(swords[Array.IndexOf(metalLadder, set.Levels[i])]).Equip;
                double want = (double)sword.Accuracy / sword0.Accuracy, got = (double)e.Accuracy / first.Accuracy;
                Check(Math.Abs(got - want) <= 0.5 / Math.Min(first.Accuracy, sword0.Accuracy) * want + 0.15, set.Ids[i] + ": bonus ×" + got.ToString("0.00") + " like the sword's ×" + want.ToString("0.00"));
            }
        }
        Check(c.Item("bow_astral").Equip.Level == 95 && c.Item("staff_astral").Equip.Level == 95, "Astral Bow and Staff worn at 95");
    }

    /// <summary>A basic set never waits on fighting, nor on skilling (owner, 2026-12-25): its material has a node of one gathering skill that opens by
    /// the set's Crafting level, by skill level alone, and the monsters listed drop it too, one of them around that level.</summary>
    static void TwoSources(string item, string skill, string node, string[] monsters, int craft)
    {
        var n = content.Node(skill, node);
        Check(n != null && n.Outputs[0].ItemId == item && n.Outputs[0].Chance >= 1, skill + "'s " + node + " gives " + item);
        Check(n.LevelRequired <= craft && n.RequiresQuest == null, item + " can be gathered by Crafting " + craft + ", by level alone: " + n.LevelRequired);
        foreach (var m in content.MonsterList)
            Check(m.Drops.Exists(d => d.ItemId == item) == (Array.IndexOf(monsters, m.Id) >= 0), m.Id + (Array.IndexOf(monsters, m.Id) >= 0 ? " drops " : " doesn't drop ") + item);
        Check(Array.Exists(monsters, m => content.Monster(m).CombatLevel <= craft + 6), item + " can be fought for around Crafting " + craft);
    }

    /// <summary>The owner's leather tiers: what each set is made from, the beast Hunter gets it from, and the monsters.</summary>
    static void LeatherTiersAndHides()
    {
        var tiers = new[] {
            new { Set = "leather", Hide = "hide_leather", Beast = "beast_hare", From = new[] { "field_cow", "goblin" } },
            new { Set = "hardleather", Hide = "hide_hard", Beast = "beast_badger", From = new[] { "wild_ox", "bandit" } },
            new { Set = "snakeskin", Hide = "hide_snake", Beast = "beast_adder", From = new[] { "barrow_viper" } },
            new { Set = "pigskin", Hide = "hide_pig", Beast = "beast_boar", From = new[] { "troll" } },
            new { Set = "crocskin", Hide = "hide_bog", Beast = "beast_crocodile", From = new[] { "cave_hound", "troll_digger", "old_mossback" } },
            new { Set = "frostfur", Hide = "hide_frost", Beast = "beast_snowfox", From = new[] { "snow_wolf" } },
            new { Set = "stonehide", Hide = "hide_stone", Beast = "beast_lizard", From = new[] { "stone_golem" } },
            new { Set = "shadowhide", Hide = "hide_shadow", Beast = "beast_panther", From = new[] { "wraith" } },
            new { Set = "mammoth", Hide = "hide_mammoth", Beast = "beast_mammoth", From = new[] { "frost_giant" } },
            new { Set = "rifthide", Hide = "hide_rift", Beast = "beast_bison", From = new[] { "rift_stalker" } } };
        int last = 0;
        for (int i = 0; i < tiers.Length; i++)
        {
            var t = tiers[i];
            for (int k = 0; k < 5; k++)
            {
                var id = t.Set + new[] { "_coif", "_chaps", "_body", "_gloves", "_boots" }[k];
                int hides = k < 3 ? k + 1 : 1;
                var e = content.Item(id).Equip;
                Check(e.ArmourTier == i + 1 && e.Level == Math.Max(1, i * 10), id + " is tier " + (i + 1) + ", worn at " + e.Level);
                var n = content.Node("crafting", "craft_" + id);
                Check(n.Inputs.Count == 2 && n.Inputs.Exists(x => x.ItemId == "thread" && x.Count == 1) && n.Inputs.Exists(x => x.ItemId == t.Hide && x.Count == hides),
                    id + ": " + hides + " " + t.Hide + " and one thread");
                Check(content.Item(id).SellValue > last || k > 0, id + " sells for more than the tier before's");
                if (k == 0) last = content.Item(id).SellValue;
            }
            TwoSources(t.Hide, "hunter", t.Beast, t.From, content.Node("crafting", "craft_" + t.Set + "_coif").LevelRequired);
        }
        foreach (var gone in new[] { "studded_body", "bogleather_body", "scaleleather_body", "hide_tanned", "trollhide_body", "wyvernhide_body", "drakehide_body", "hide_scale" })
            Check(content.Item(gone) == null, gone + " is gone");
        // The one hide left to Hunter alone, and only for its own gear.
        Check(!content.MonsterList.Exists(m => m.Drops.Exists(d => d.ItemId == "hide_fox")) && content.Skill("hunter").Nodes.Exists(n => n.Outputs.Exists(d => d.ItemId == "hide_fox")), "the Fox Pelt is Hunter's alone");
        // The hides one monster has, no set's any more: still dropped, for offerings and potions.
        foreach (var h in new[] { new[] { "hide_troll", "troll" }, new[] { "hide_wyvern", "wyvern" }, new[] { "hide_drake", "elder_drake" } })
            Check(content.Monster(h[1]).Drops.Exists(d => d.ItemId == h[0]) && !content.Skill("crafting").Nodes.Exists(n => n.Inputs.Exists(x => x.ItemId == h[0])), h[1] + " still drops " + h[0]);
        Check(content.Node("cooking", "butcher_pig").Outputs.Exists(d => d.ItemId == "hide_pig"), "pigs give pigskin");
    }

    /// <summary>The bow and staff tiers (owner, 2026-12-25): a wood for every ten levels, each felled by Woodcutting and dropped by a monster too,
    /// made at the level that fells it. At 30, 50 and 70 the bonuses are the horn weapons', which save ammo on top.</summary>
    static void WoodWeaponTiers()
    {
        var tiers = new[] {
            new { Wood = "normal", Fell = 1, From = new[] { "straw_dummy", "wooden_dummy" }, Horn = "" },
            new { Wood = "oak", Fell = 15, From = new[] { "bandit" }, Horn = "" },
            new { Wood = "willow", Fell = 24, From = new[] { "skeleton" }, Horn = "" },
            new { Wood = "hickory", Fell = 34, From = new[] { "troll" }, Horn = "horn" },
            new { Wood = "maple", Fell = 45, From = new[] { "wyvern" }, Horn = "" },
            new { Wood = "mahogany", Fell = 52, From = new[] { "harpy" }, Horn = "titanhorn" },
            new { Wood = "yew", Fell = 60, From = new[] { "wraith" }, Horn = "" },
            new { Wood = "ebony", Fell = 70, From = new[] { "will_o_wisp" }, Horn = "starhorn" },
            new { Wood = "ironwood", Fell = 75, From = new[] { "frost_giant", "phoenix" }, Horn = "" },
            new { Wood = "elderwood", Fell = 90, From = new[] { "elder_drake", "rift_stalker" }, Horn = "" } };
        int xp = 0, sells = 0;
        for (int i = 0; i < tiers.Length; i++)
        {
            var t = tiers[i];
            var log = "log_" + t.Wood;
            Check(content.Node("woodcutting", "tree_" + t.Wood).LevelRequired == t.Fell, t.Wood + " is felled at " + t.Fell);
            foreach (var k in new[] { new { Id = "bow_", Part = "unstrung_bow_", Extra = "feather" }, new { Id = "staff_", Part = "blank_staff_", Extra = "bones" } })
            {
                bool bow = k.Id == "bow_";
                var it = content.Item(k.Id + t.Wood);
                Check(it.Equip.Level == Math.Max(1, i * 10) && it.Equip.FreeAmmo == 0, it.Id + " is worn at " + it.Equip.Level + " and saves no ammo");
                var carve = content.Node("crafting", "craft_" + k.Part + t.Wood);
                Check(carve.Inputs.Count == 2 && carve.Inputs[0].ItemId == log && carve.Inputs[0].Count == 8 && carve.Inputs[1].ItemId == k.Extra, it.Id + ": 8 " + log + " and " + k.Extra);
                Check(carve.LevelRequired == (bow ? Math.Max(5, t.Fell) : Math.Max(7, t.Fell + 2)), it.Id + " is carved at " + carve.LevelRequired);
                var finish = content.Node(bow ? "fletching" : "inscription", (bow ? "fletch_" : "inscribe_") + k.Id + t.Wood);
                Check(finish != null && finish.LevelRequired == carve.LevelRequired && finish.Outputs[0].ItemId == it.Id, it.Id + " is finished at the same level");
                TwoSources(log, "woodcutting", "tree_" + t.Wood, t.From, carve.LevelRequired);
                if (t.Horn == "") continue;
                var horn = content.Item(k.Id + t.Horn).Equip;
                Check(horn.Level == it.Equip.Level && horn.Accuracy == it.Equip.Accuracy && horn.Strength == it.Equip.Strength && horn.FreeAmmo > 0, it.Id + " is the horn one's equal, without the ammo saved");
            }
            Check(content.Item("bow_" + t.Wood).SellValue > sells, t.Wood + " sells for more than the wood before");
            sells = content.Item("bow_" + t.Wood).SellValue;
            int x = (int)Math.Round(content.Node("woodcutting", "tree_" + t.Wood).Xp * 10);
            Check(x > xp, t.Wood + " gives more XP than the wood before");
            xp = x;
        }
        // The three between are for weapons alone: no totem, pyre, plank or arrow.
        foreach (var w in new[] { "hickory", "mahogany", "ebony" })
        {
            foreach (var sk in content.SkillList) foreach (var n in sk.Nodes)
                Check(!n.Inputs.Exists(x => x.ItemId == "log_" + w) || n.Id == "craft_unstrung_bow_" + w || n.Id == "craft_blank_staff_" + w, n.Id + " takes no " + w);
            Check(Array.IndexOf(Totems.Woods, w) < 0, "no " + w + " totem");
        }
        // The swords' half of the same check: Starforged gear's own ore was Mining's alone.
        TwoSources("ore_skyshard", "mining", "rock_skyshard", new[] { "frost_giant" }, content.Node("smithing", "smith_starforged_sword").LevelRequired);
    }

    /// <summary>The robe tiers: one fabric each, made like leather by Crafting alone (no glyphs), every one woven from a fibre another skill
    /// gathers and a monster around that level drops too. Levels, XP and defence sit beside the leather's.</summary>
    static void RobeTiersAndFabrics()
    {
        var tiers = new[] {
            new { Set = "linen", Cloth = "cloth_linen", Fibre = "flax", N = 2, Skill = "foraging", Node = "flax_patch", From = "field_cow" },
            new { Set = "cotton", Cloth = "cloth", Fibre = "cotton", N = 2, Skill = "foraging", Node = "cotton_bush", From = "bandit" },
            new { Set = "wool", Cloth = "cloth_wool", Fibre = "wool", N = 3, Skill = "husbandry", Node = "rabbit", From = "skeleton" },
            new { Set = "thistledown", Cloth = "cloth_thistle", Fibre = "thistledown", N = 3, Skill = "foraging", Node = "thistle_patch", From = "troll" },
            new { Set = "lotus", Cloth = "cloth_lotus", Fibre = "lotus_stem", N = 3, Skill = "foraging", Node = "lotus_pond", From = "giant_spider" },
            new { Set = "seasilk", Cloth = "cloth_seasilk", Fibre = "clam_beard", N = 3, Skill = "fishing", Node = "spot_clam_bed", From = "harpy" },
            new { Set = "mothsilk", Cloth = "cloth_moth", Fibre = "moth_cocoon", N = 3, Skill = "foraging", Node = "moth_cocoons", From = "gem_moth" },
            new { Set = "nightbloom", Cloth = "cloth_nightbloom", Fibre = "nightbloom", N = 3, Skill = "foraging", Node = "nightbloom_dell", From = "will_o_wisp" },
            new { Set = "emberweave", Cloth = "cloth_ember", Fibre = "ember_cotton", N = 3, Skill = "farming", Node = "ember_cotton_patch", From = "phoenix" },
            new { Set = "astral", Cloth = "cloth_astral", Fibre = "rift_cocoon", N = 3, Skill = "foraging", Node = "rift_cocoons", From = "astral_titan" } };
        int last = 0;
        for (int i = 0; i < tiers.Length; i++)
        {
            var t = tiers[i];
            for (int k = 0; k < 5; k++)
            {
                var id = t.Set + new[] { "_hat", "_robe_bottom", "_robe_top", "_gloves", "_boots" }[k];
                int cloth = k < 3 ? k + 1 : 1;
                var e = content.Item(id).Equip;
                Check(e.ArmourTier == i + 1 && e.Level == Math.Max(1, i * 10), id + " is tier " + (i + 1) + ", worn at " + e.Level);
                var n = content.Node("crafting", "craft_" + id);
                Check(n.Inputs.Count == 2 && n.Inputs[0].ItemId == t.Cloth && n.Inputs[0].Count == cloth && n.Inputs[1].ItemId == "thread" && n.Inputs[1].Count == 1,
                    id + " takes " + cloth + " " + t.Cloth + " and one thread, nothing else");
                if (k == 0) Check(content.Item(id).SellValue > last, id + " sells for more than the tier before's");
                if (k == 0) last = content.Item(id).SellValue;
            }
            int craft = content.Node("crafting", "craft_" + t.Set + "_hat").LevelRequired;
            var weave = content.Node("crafting", "craft_" + t.Cloth);
            Check(weave.LevelRequired < craft && weave.Inputs.Count == 1 && weave.Inputs[0].ItemId == t.Fibre && weave.Inputs[0].Count == t.N, t.Cloth + ": " + t.N + " " + t.Fibre + ", before its robes");
            TwoSources(t.Fibre, t.Skill, t.Node, new[] { t.From }, craft);
            // Only the fibre drops: the weaving is Crafting's. (Plain cloth turns up in a lot of pockets.)
            if (t.Cloth != "cloth") Check(!content.MonsterList.Exists(m => m.Drops.Exists(d => d.ItemId == t.Cloth)), t.Cloth + " is only woven");
        }
        foreach (var gone in new[] { "shroud_hat", "spidersilk_hat", "harpy_hat", "wispweave_hat", "phoenix_hat", "cloth_shroud", "cloth_spider", "cloth_harpy", "cloth_wisp", "cloth_phoenix" })
            Check(content.Item(gone) == null, gone + " is gone");
        // Tier 10 opens by level alone in every skill that feeds it.
        foreach (var top in new[] { content.Node("mining", "rock_rift_vein"), content.Node("hunter", "beast_bison"), content.Node("foraging", "rift_cocoons") })
            Check(top.LevelRequired == 90 && top.RequiresQuest == null, top.Id + " opens at 90, no quest");
        // Made at the leather's level for the leather's XP, tier by tier. No piece blocks more than the leather one, and a set has
        // this much of the plate's defence: 60% at tier 1, rising to 80% from tier 5.
        var share = new[] { 60, 61, 64, 72, 80, 79, 80, 81, 80, 80 };
        for (int i = 0; i < tiers.Length; i++)
        {
            double robes = 0, plate = 0, leather = 0;
            for (int k = 0; k < 5; k++)
            {
                string robe = tiers[i].Set + new[] { "_hat", "_robe_bottom", "_robe_top", "_gloves", "_boots" }[k], hide = StyleArmourTiers[0][i] + new[] { "_coif", "_chaps", "_body", "_gloves", "_boots" }[k];
                NodeDef a = content.Node("crafting", "craft_" + robe), b = content.Node("crafting", "craft_" + hide);
                Check(a.LevelRequired == b.LevelRequired && a.Xp == b.Xp, robe + " is made at " + a.LevelRequired + " for " + a.Xp + " xp, " + hide + " at " + b.LevelRequired + " for " + b.Xp);
                int def = content.Item(robe).Equip.Defence;
                Check(k < 3 ? def < content.Item(hide).Equip.Defence || i == 0 && k == 0 : def <= content.Item(hide).Equip.Defence, robe + " blocks no more than " + hide + ": " + def);
                robes += def;
                leather += content.Item(hide).Equip.Defence;
                plate += content.Item(PlateTiers[i] + new[] { "_helmet", "_platelegs", "_platebody", "_gauntlets", "_boots" }[k]).Equip.Defence;
            }
            Check(robes < leather && leather < plate, tiers[i].Set + " blocks less than the leather, and that less than the plate: " + robes + ", " + leather + ", " + plate);
            Check(Math.Round(100 * robes / plate) == share[i], tiers[i].Set + " has " + Math.Round(100 * robes / plate) + "% of plate's defence (want " + share[i] + "%)");
        }
        foreach (var gone in new[] { "apprentice_hat", "archmage_robe_top", "void_robe_bottom" }) Check(content.Item(gone) == null, gone + " is gone");
    }

    /// <summary>Every armour set has gloves and boots (owner, 2026-12-25): one bar, hide or fabric each, defence and nothing else, made and worn with the
    /// rest of the set. A full set still blocks what its three pieces did before, give or take a point.</summary>
    static void SetsHaveGlovesAndBoots()
    {
        // What the helmet, body and legs of each tier came to while they were the whole set.
        var was = new[] {
            new[] { 20, 35, 55, 68, 80, 95, 110, 125, 140, 190 }, new[] { 15, 26, 41, 56, 72, 85, 99, 112, 126, 171 }, new[] { 12, 22, 36, 50, 64, 76, 88, 100, 112, 152 } };
        var pieces = new[] { new[] { "_helmet", "_platebody", "_platelegs", "_gauntlets", "_boots" }, new[] { "_coif", "_body", "_chaps", "_gloves", "_boots" }, new[] { "_hat", "_robe_top", "_robe_bottom", "_gloves", "_boots" } };
        var slots = new[] { EquipSlot.Head, EquipSlot.Body, EquipSlot.Legs, EquipSlot.Gloves, EquipSlot.Boots };
        for (int k = 0; k < 3; k++)
            for (int t = 0; t < ArmourTiers.Max; t++)
            {
                string set = k == 0 ? PlateTiers[t] : StyleArmourTiers[k - 1][t];
                var first = content.Item(set + pieces[k][0]).Equip;
                int total = 0;
                for (int i = 0; i < slots.Length; i++)
                {
                    var it = content.Item(set + pieces[k][i]);
                    Check(it != null && it.Equip != null && it.Equip.Slot == slots[i], set + pieces[k][i] + " is a set's " + slots[i]);
                    if (it == null || it.Equip == null) continue;
                    var e = it.Equip;
                    total += e.Defence;
                    Check(e.SkillId == first.SkillId && e.Level == first.Level && e.ArmourTier == t + 1, it.Id + " is worn with the rest of its set");
                    if (i < 3) continue;
                    Check(e.Defence > 0 && e.Defence <= first.Defence && e.Accuracy == 0 && e.Strength == 0 && e.Effect == GearEffect.None, it.Id + " has defence alone, no more than the helmet: " + e.Defence);
                    var n = content.Node(k == 0 ? "smithing" : "crafting", (k == 0 ? "smith_" : "craft_") + it.Id);
                    var body = content.Node(k == 0 ? "smithing" : "crafting", (k == 0 ? "smith_" : "craft_") + set + pieces[k][1]);
                    Check(n != null && n.Inputs[0].Count == 1 && n.Inputs[0].ItemId == body.Inputs[0].ItemId && n.LevelRequired < body.LevelRequired, it.Id + " takes one of what the body takes, before it");
                }
                Check(Math.Abs(total - was[k][t]) <= 1, set + " blocks " + total + " in five pieces, " + was[k][t] + " in three before");
            }
        // Hunter's own pairs and the skill gloves do something else: no defence.
        foreach (var it in content.ItemList)
            if (it.Equip != null && (it.Equip.Slot == EquipSlot.Gloves || it.Equip.Slot == EquipSlot.Boots) && it.Equip.Defence > 0)
                Check(it.Equip.Effect == GearEffect.None && it.Equip.ArmourTier > 0, it.Id + ": defence or an effect, not both");
    }

    /// <summary>The Astral Rift: the endgame area past Drake's Spire, and the gear worn at 90 in every style.</summary>
    static void AstralRift()
    {
        var c = content;
        var rift = c.Area("astral_rift");
        Check(rift != null && c.AreaList[c.AreaList.Count - 1] == rift && rift.UnlockArea == c.Area("drakes_spire"), "the Astral Rift is the last area, opened by kills in Drake's Spire");
        Check(rift.MonsterIds.Count == 2 && rift.MonsterIds[0] == "rift_stalker" && rift.MonsterIds[1] == "astral_titan", "rift stalker, then astral titan");
        Check(c.Monster("astral_titan").CombatLevel > c.Monster("rift_stalker").CombatLevel && c.Monster("rift_stalker").CombatLevel > c.Monster("elder_drake").CombatLevel, "the rift's foes outrank the drake");
        // Gear worn at 90 for every style: plate, leather and robes of one tier, with the same accuracy and max hit.
        var tier = new[] { "astralite_platebody", "rifthide_body", "astral_robe_top" };
        var styles = new[] { SkillIds.Melee, SkillIds.Ranged, SkillIds.Magic };
        for (int i = 0; i < tier.Length; i++)
        {
            var e = c.Item(tier[i]).Equip;
            Check(e.Level == 90 && e.SkillId == styles[i], tier[i] + " is " + styles[i] + " armour worn at 90");
            Check(e.Accuracy == c.Item(tier[0]).Equip.Accuracy && e.Strength == c.Item(tier[0]).Equip.Strength, tier[i] + ": same accuracy and max hit as the other styles");
        }
        // The rift's weapons, each better than everything below it (Drakefang included): the astralite sword at 90, the
        // Astral Bow and Staff at 95 (above every other piece: elderwood ones are worn at 90).
        foreach (var w in new[] { "astralite_sword", "bow_astral", "staff_astral" })
        {
            var e = c.Item(w).Equip;
            int lvl = w == "astralite_sword" ? 90 : 95;
            Check(e.Level == lvl && e.Slot == EquipSlot.Weapon, w + " is a weapon worn at " + lvl);
            foreach (var it in c.ItemList)
                if (it.Id != w && it.Id != ReaperHall.Scythe && it.Equip != null && it.Equip.Slot == EquipSlot.Weapon && it.Equip.SkillId == e.SkillId)
                    Check(Gear.Score(it.Equip) < Gear.Score(e), w + " beats " + it.Id);
        }
        // Above them: the Reaper's Scythe, a relic bought with souls in the Reaper's Hall, worn at 95.
        var scythe = c.Item(ReaperHall.Scythe).Equip;
        Check(scythe.Level == 95 && scythe.SkillId == SkillIds.Melee && Gear.Score(scythe) > Gear.Score(c.Item("astralite_sword").Equip), "the Reaper's Scythe beats the astralite sword, worn at 95");
        Check(c.Item("rift_ring").Equip.Level == 90 && c.Item("titan_heart").Equip.Level == 90, "rare jewellery worn at 90");
        Check(Gear.Score(c.Item("rift_ring").Equip) > Gear.Score(c.Item("diamond_ring").Equip) && Gear.Score(c.Item("titan_heart").Equip) > Gear.Score(c.Item("aurorite_amulet").Equip), "the rift's jewellery beats the crafted best");
        // The rift feeds the tier: only its monsters, vein, beast and cocoons give astralite ore, rift hides and rift cocoons, and the astral weapons take astralite.
        foreach (var id in new[] { "ore_astralite", "hide_rift", "rift_cocoon" })
            foreach (var src in Completion.Sources(c, id)) Check(src == "Combat: Rift Stalker" || src == "Combat: Astral Titan" || src == "Mining: Rift Vein" || src == "Hunter: Rift Bison" || src == "Foraging: Rift Cocoons", id + " comes only from the rift: " + src);
        Check(c.Node("crafting", "craft_unstrung_bow_astral").Inputs.Exists(i => i.ItemId == "bar_astralite")
            && c.Node("crafting", "craft_blank_staff_astral").Inputs.Exists(i => i.ItemId == "bar_astralite"), "astral weapons take astralite");
        Check(c.Node("smithing", "smith_astralite_platebody").LevelRequired == 99 && c.Node("smithing", "smelt_astralite").LevelRequired == 90, "smithing reaches 99");
        // A lower set costs more food there: starsteel more than aurorite, aurorite more than astralite (its suggested tier).
        foreach (var mid in rift.MonsterIds)
        {
            var m = c.Monster(mid);
            double last = double.MaxValue;
            foreach (var metal in new[] { "starsteel", "aurorite", "astralite" })
            {
                var g = NewGame();
                foreach (var id in new[] { SkillIds.Melee, SkillIds.Ranged, SkillIds.Magic, SkillIds.Hitpoints }) g.DevSetLevel(id, m.CombatLevel);
                foreach (var piece in new[] { "sword", "helmet", "platebody", "platelegs", "gauntlets", "boots", "shield" }) g.State.Bank.Add(metal + "_" + piece, 1);
                g.EquipBest();
                double lost = CombatFormulas.HpLostPerKill(c, g.State, m);
                Check(lost < last && CombatFormulas.ThreatOf(c, g.State, m) != Threat.Deadly, mid + " in " + metal + ": " + Math.Round(lost) + " HP a kill, not Deadly");
                last = lost;
            }
        }
    }

    static void AuroriteTier()
    {
        var c = content;
        // Plate reaches the top armour tier of the other styles (Drakehide, Phoenix robes: worn at 80, same bonuses).
        var body = c.Item("aurorite_platebody");
        Check(body.Equip.Level == 80 && body.Equip.SkillId == SkillIds.Melee, "aurorite plate is worn at 80, for Melee");
        var hide = c.Item("mammoth_body");
        Check(hide != null && hide.Equip.Level == body.Equip.Level && hide.Equip.Accuracy == body.Equip.Accuracy && hide.Equip.Strength == body.Equip.Strength,
            "aurorite plate matches mammoth's accuracy and max hit");
        Check(body.Equip.Defence > hide.Equip.Defence, "plate has more defence than leather");
        Check(c.Item("aurorite_sword").Equip.Level == 80 && Gear.Score(c.Item("aurorite_sword").Equip) > Gear.Score(c.Item("starsteel_sword").Equip), "aurorite sword at 80 beats starsteel");
        // Smithing has work up to the 90s: smelt at 80, the five pieces at 82-90.
        Check(c.Node("smithing", "smelt_aurorite").LevelRequired == 80, "aurorite smelts at 80");
        int top = 0;
        foreach (var n in c.Skill("smithing").Nodes) top = Math.Max(top, n.LevelRequired);
        Check(top >= 95, "smithing has a recipe at 95+: " + top);
        // Sources: a Mining rock, the Frost Giant (ore) and the Elder Drake (bars). The amulet takes diamonds.
        Check(c.Node("mining", "rock_aurorite") != null && c.Node("mining", "rock_aurorite").Outputs[0].ItemId == "ore_aurorite", "aurorite rock");
        Check(c.Monster("frost_giant").Drops.Exists(d => d.ItemId == "ore_aurorite"), "frost giants drop aurorite ore");
        Check(c.Monster("elder_drake").Drops.Exists(d => d.ItemId == "bar_aurorite"), "elder drakes drop aurorite bars");
        var amulet = c.Node("crafting", "craft_aurorite_amulet");
        Check(amulet != null && amulet.Inputs.Exists(i => i.ItemId == "diamond") && c.Item("aurorite_amulet").Equip.Level == 80, "aurorite amulet: diamonds, worn at 80");
        Check(Gear.Score(c.Item("aurorite_amulet").Equip) > Gear.Score(c.Item("starsteel_amulet").Equip), "aurorite amulet beats starsteel");
        // It isn't a tool tier: no shop tool, so all five tool tiers are still +50%.
        foreach (var sk in c.SkillList) Check(c.Upgrade(sk.Id + "_tool_aurorite") == null, sk.Id + " has no aurorite tool");
        // The chain works: mine, smelt, smith, wear.
        var g = NewGame();
        g.State.Skill("mining").Xp = XpTable.XpForLevel(82);
        g.State.Skill("smithing").Xp = XpTable.XpForLevel(96);
        g.State.Skill(SkillIds.Melee).Xp = XpTable.XpForLevel(80);
        g.State.Ranks["mining"] = Ranks.Practitioner;
        g.State.Ranks["smithing"] = Ranks.Practitioner;
        string why;
        Check(g.StartSkill("mining", "rock_aurorite", out why), "mine aurorite: " + why);
        g.Tick(90);
        long ore = g.State.Bank.Count("ore_aurorite");
        Check(ore >= 5, "aurorite ore mined: " + ore);
        g.State.Bank.Add("coal", ore * 4);
        Check(g.StartSkill("smithing", "smelt_aurorite", out why), "smelt aurorite: " + why);
        g.Tick(content.Node("smithing", "smelt_aurorite").ActionSeconds * ore + 1);
        Check(g.State.Bank.Count("bar_aurorite") >= 5, "aurorite bars smelted: " + g.State.Bank.Count("bar_aurorite"));
        Check(g.StartSkill("smithing", "smith_aurorite_platebody", out why), "smith an aurorite platebody: " + why);
        g.Tick(content.Node("smithing", "smith_aurorite_platebody").ActionSeconds + 1);
        Check(g.Equip("aurorite_platebody", out why), "wear it: " + why);
    }

    static void MetalTiers()
    {
        // Each metal is a full tier: a bar from Smithing, gear, and a tool for every gather/process skill,
        // and each tier unlocks later and costs more than the one before.
        int prevSmelt = 0, prevWear = 0;
        long prevCost = 0;
        foreach (var metal in Metals)
        {
            var bar = content.Item("bar_" + metal);
            var smelt = content.Node("smithing", "smelt_" + metal);
            Check(bar != null && smelt != null && smelt.Outputs[0].ItemId == bar.Id, metal + " bar is smelted");
            if (smelt == null) continue;
            Check(smelt.LevelRequired >= prevSmelt, metal + " smelts after the metal before");
            prevSmelt = smelt.LevelRequired;
            int wear = content.Item(metal + "_sword").Equip.Level;
            Check(wear > prevWear || metal == "bronze", metal + " gear is worn later than the tier before");
            prevWear = wear;
            foreach (var sk in content.SkillList)
            {
                if (sk.Kind == SkillKind.Combat || sk.Kind == SkillKind.Quest) continue;
                var tool = content.Upgrade(sk.Id + "_tool_" + metal);
                if (HeldTools.For(content, sk.Id).Count > 0) // Cartography's spyglass is gear, a tier per metal
                {
                    var held = content.Item("spyglass_" + metal);
                    Check(held != null && held.HeldTool.SkillId == sk.Id && held.HeldTool.Material == metal, sk.Id + " has a " + metal + " spyglass");
                    continue;
                }
                Check(tool != null && tool.Material == metal, sk.Id + " has a " + metal + " tool");
                if (tool == null) continue;
                if (sk.Id == "woodcutting") { Check(tool.BaseCost > prevCost, metal + " tool costs more"); prevCost = tool.BaseCost; }
            }
        }
        // The new ores come from Mining, from level 1 up the chain works: mine, smelt, smith, wear.
        var g = NewGame();
        g.State.Skill("mining").Xp = XpTable.XpForLevel(70);
        g.State.Skill("smithing").Xp = XpTable.XpForLevel(80);
        g.State.Skill(SkillIds.Melee).Xp = XpTable.XpForLevel(60);
        string why;
        Check(g.StartSkill("mining", "rock_starsteel", out why), "mine starsteel: " + why);
        g.Tick(125);
        long ore = g.State.Bank.Count("ore_starsteel");
        Check(ore >= 10, "starsteel ore mined: " + ore);
        g.State.Bank.Add("coal", ore * 3);
        Check(g.StartSkill("smithing", "smelt_starsteel", out why), "smelt starsteel: " + why);
        g.Tick(content.Node("smithing", "smelt_starsteel").ActionSeconds * ore + 1);
        Check(g.State.Bank.Count("bar_starsteel") >= ore, "bars smelted: " + g.State.Bank.Count("bar_starsteel"));
        Check(g.StartSkill("smithing", "smith_starsteel_sword", out why), "smith a starsteel sword: " + why);
        g.Tick(content.Node("smithing", "smith_starsteel_sword").ActionSeconds + 1);
        Check(g.Equip("starsteel_sword", out why), "wear it: " + why);
        // Steel gear still loses to the new tiers: a duskite or starsteel set beats steel.
        Check(Gear.Score(content.Item("duskite_platebody").Equip) > Gear.Score(content.Item("steel_platebody").Equip), "duskite beats steel");
    }

    static void TotemWoodRules()
    {
        var crafting = content.Skill("crafting");
        foreach (var kind in Totems.Kinds)
        {
            double lastBonus = 0;
            int lastCharges = 0, lastLvl = 0;
            foreach (var wood in Totems.Woods)
            {
                string id = Totems.ItemId(kind, wood);
                var it = content.Item(id);
                Check(it != null && it.Totem != null && it.Totem.Kind == kind, id + " exists");
                if (it == null || it.Totem == null) continue;
                Check(it.Totem.XpBonus > lastBonus && it.Totem.Charges > lastCharges, id + " beats the wood before");
                NodeDef node = null;
                foreach (var n in crafting.Nodes) if (n.Id == "craft_" + id) node = n;
                Check(node != null && node.Outputs[0].ItemId == id, id + " has a recipe");
                if (node == null) continue;
                Check(node.LevelRequired >= lastLvl, id + " level " + node.LevelRequired);
                Check(node.ActionSeconds == Totems.CraftSeconds[Array.IndexOf(Totems.Woods, wood)], id + " takes " + node.ActionSeconds + "s");
                bool log = false, gem = false, totem = false;
                foreach (var inp in node.Inputs)
                {
                    if (inp.ItemId.StartsWith("log_")) log = true;
                    if (inp.ItemId == it.Totem.Gem && inp.Count == 1) gem = true;
                    if (content.Item(inp.ItemId).Totem != null) totem = true;
                }
                Check(log && !totem && gem == (it.Totem.Gem != null), id + ": logs and its gem, one step");
                Check((wood == "normal") == (it.Totem.Gem == null), id + " gem " + it.Totem.Gem);
                lastBonus = it.Totem.XpBonus; lastCharges = it.Totem.Charges; lastLvl = node.LevelRequired;
            }
        }
        Check(content.Item("totem_normal").Totem.XpBonus == 0.05 && content.Item("totem_elderwood").Totem.XpBonus == 0.2, "+5% to +20%");
        Check(content.Item("totem_elderwood").Totem.Charges == 2000 && content.Item("bone_totem_elderwood").Totem.Gem == "diamond", "elderwood: 2,000, diamond");
        Check(content.Node("crafting", "craft_totem_normal").ActionSeconds == 30 && content.Node("crafting", "craft_totem_elderwood").ActionSeconds == 600, "30s to 10 minutes");
        Check(content.Item("totem_oak_3") == null, "no tiers");
    }

    static void MigrateV21Totems()
    {
        // Tiered totems become their wood's one totem everywhere: bank (counts add up), pockets, recipes and stats.
        var st = GameState.CreateNew("old", "Old", T0);
        var d = Json.ParseObject(SaveSerializer.ToJson(st));
        d["version"] = 21L;
        d["bank"] = new List<object> {
            new Dictionary<string, object> { { "id", "totem_oak" }, { "n", 2L } },
            new Dictionary<string, object> { { "id", "totem_oak_3" }, { "n", 3L } },
            new Dictionary<string, object> { { "id", "bone_totem_elderwood_5" }, { "n", 1L } } };
        d["bankOrder"] = new List<object> { "totem_oak", "totem_oak_3" };
        d["equipment"] = new Dictionary<string, object> { { "Pocket", "totem_willow_2" }, { "Pocket2", "totem_willow_4" } };
        d["totemStacks"] = new Dictionary<string, object> {
            { "Pocket", new Dictionary<string, object> { { "n", 2L }, { "charges", 50L } } },
            { "Pocket2", new Dictionary<string, object> { { "n", 3L }, { "charges", 80L } } } };
        Json.GetObject(d, "stats")["node.actions.craft_totem_oak_2"] = 4.0;
        Json.GetObject(d, "stats")["node.actions.craft_totem_oak"] = 6.0;
        var s = SaveSerializer.FromJson(Json.Write(d));
        Check(s.Bank.Count("totem_oak") == 5 && s.Bank.Count("bone_totem_elderwood") == 1 && s.Bank.Count("totem_oak_3") == 0, "bank: one id per wood");
        Check(s.BankOrder.Count == 1 && s.BankOrder[0] == "totem_oak", "bank order has it once");
        Check(s.Equipment[EquipSlot.Pocket] == "totem_willow" && s.TotemStacks[EquipSlot.Pocket].Count == 5 && s.TotemStacks[EquipSlot.Pocket].Charges == 50
            && !s.Equipment.ContainsKey(EquipSlot.Pocket2) && !s.TotemStacks.ContainsKey(EquipSlot.Pocket2), "two pockets of willow: one stack");
        Check(s.Stats.Get(Stat.NodeActions("craft_totem_oak")) == 10, "recipe stats add up");
    }

    static void TotemRules()
    {
        var g = NewGame();
        string why;
        const EquipSlot P1 = EquipSlot.Pocket, P2 = EquipSlot.Pocket2;
        Check(!g.Equip("totem_oak", P1, out why) && why == "Not in your bank", "need one: " + why);
        g.State.Bank.Add("totem_oak", 2);
        g.State.Bank.Add("totem_normal", 3);
        g.State.Bank.Add("bone_totem_normal", 1);
        Check(!g.Equip("totem_oak", EquipSlot.Head, out why) && why.StartsWith("Doesn't go"), "pockets only: " + why);
        int changes = 0;
        g.TotemsChanged += () => changes++;
        g.NormalizeBank();
        g.SetBankPlaceholder("totem_oak", true);
        // The whole stack goes in the chosen gear pocket; the bank keeps a placeholder (its placeholder is on).
        Check(g.Equip("totem_oak", P2, out why), "pocket oak totems: " + why);
        var p = Totems.Stack(g.State, P2);
        var def = content.Item("totem_oak").Totem;
        Check(Gear.Worn(g.State, P2) == "totem_oak" && p.Count == 2 && p.Charges == def.Charges && g.State.Bank.Count("totem_oak") == 0, "whole stack worn");
        Check(g.IsBankPlaceholder("totem_oak"), "placeholder left in the bank");
        Check(Totems.ActiveSlot(content, g.State, TotemKind.Skilling) == P2, "active from pocket 2");
        Check(Gear.Totals(content, g.State).Accuracy == 0, "a totem adds no combat stats");
        // Skilling XP gets the bonus; combat XP doesn't.
        g.StartSkill("woodcutting", "tree_normal", out why);
        var tree = content.Node("woodcutting", "tree_normal");
        g.Tick(tree.ActionSeconds * 10); // 10 chops
        Check(Math.Abs(g.State.Skill("woodcutting").Xp - 10 * tree.Xp * (1 + def.XpBonus)) < 1e-6, "+7.5% woodcutting xp: " + g.State.Skill("woodcutting").Xp);
        Check(p.Charges == def.Charges - 10 && p.Count == 2, "a charge per action: " + p.Charges);
        Check(Math.Abs(g.State.Stats.Get(Stat.TotemXp) - 10 * tree.Xp * def.XpBonus) < 1e-6, "totem xp counted");
        Check(g.State.Stats.Get(Stat.TotemsUsed) == 1, "one started");
        Check(Totems.Bonus(content, g.State, SkillIds.Melee) == 0, "skilling totem doesn't boost combat");
        // The same totem adds to its pocket, wherever no pocket is named.
        g.State.Bank.Add("totem_oak", 1);
        Check(g.Equip("totem_oak") && p.Count == 3 && p.Charges == def.Charges - 10, "same totem stacks");
        // Pocket 1 goes first; pocket 2 waits.
        Check(g.Equip("totem_normal", P1, out why) && Totems.ActiveSlot(content, g.State, TotemKind.Skilling) == P1, "pocket 1 first");
        Check(Totems.Bonus(content, g.State, "mining") == 0.05, "its bonus counts");
        // A different totem swaps the old stack out; the started one is used up.
        g.Tick(tree.ActionSeconds); // one chop on the normal totem
        Check(g.Equip("bone_totem_normal", P1, out why) && g.State.Bank.Count("totem_normal") == 2 && Gear.Worn(g.State, P1) == "bone_totem_normal", "swap: 2 of 3 back");
        Check(Totems.ActiveSlot(content, g.State, TotemKind.Skilling) == P2 && Totems.ActiveSlot(content, g.State, TotemKind.Combat) == P1, "each kind finds its pocket");
        // Untouched stacks come back whole; Equip best leaves pocketed totems alone.
        g.Equip("totem_normal", P1, out why);
        Check(g.State.Bank.Count("bone_totem_normal") == 1 && g.BestFor(P1) == null, "bone back; best leaves totems");
        Check(g.Unequip(P1) && Gear.Worn(g.State, P1) == null && !g.State.TotemStacks.ContainsKey(P1) && g.State.Bank.Count("totem_normal") == 2, "unused stack back whole");
        Check(!g.Unequip(P1), "empty pocket: nothing");
        // A stack runs through, one totem after another, then the pocket frees up.
        changes = 0;
        g.Tick(tree.ActionSeconds * (def.Charges - 10 + 2 * def.Charges) + 2);
        Check(Gear.Worn(g.State, P2) == null && Totems.ActiveSlot(content, g.State, TotemKind.Skilling) == null, "stack runs out");
        Check(changes == 3, "event per totem finished: " + changes);
        Check(g.State.Stats.Get(Stat.TotemsUsed) == 4, "every started totem counted: " + g.State.Stats.Get(Stat.TotemsUsed));
        // Pocket gear and a totem share the pockets: one swaps the other out.
        var c2 = ContentDb.CreateDefault();
        c2.AddItem(new ItemDef { Id = "lucky_pebble", Name = "Lucky Pebble", Category = ItemCategory.Equipment, SellValue = 1,
            Equip = new EquipStats { Slot = EquipSlot.Pocket, Accuracy = 2 } });
        var pg = new Game(c2, GameState.CreateNew("p", "T", T0), new SystemRng(1));
        pg.State.Bank.Add("lucky_pebble", 1);
        pg.State.Bank.Add("totem_normal", 2);
        pg.Equip("lucky_pebble");
        Check(pg.Equip("totem_normal") && Gear.Worn(pg.State, P2) == "totem_normal", "totem takes the free pocket");
        pg.Unequip(P1);
        Check(pg.Equip("lucky_pebble", P2, out why) && pg.State.Bank.Count("totem_normal") == 2 && !pg.State.TotemStacks.ContainsKey(P2), "gear swaps a totem stack out whole: " + why);
        // The bank's pocket slots: a totem moves between pockets with its started one, swapping places with what's there.
        var m = NewGame();
        m.State.Bank.Add("totem_normal", 3);
        m.State.Bank.Add("bone_totem_normal", 2);
        Check(m.PocketTotem("totem_normal", P1, out why) && Totems.Stack(m.State, P1).Count == 3, "pocket into an empty slot: " + why);
        Check(m.CanPocketTotem("totem_normal", P1) != null, "already there, none in the bank");
        Totems.Stack(m.State, P1).Charges = 7;
        m.PocketTotem("bone_totem_normal", P2, out why);
        m.State.Bank.Add("totem_normal", 1);
        Check(m.PocketTotem("totem_normal", P2, out why), "move to the other pocket: " + why);
        Check(Gear.Worn(m.State, P2) == "totem_normal" && Totems.Stack(m.State, P2).Count == 4 && Totems.Stack(m.State, P2).Charges == 7, "moved whole, bank copies added");
        Check(Gear.Worn(m.State, P1) == "bone_totem_normal" && Totems.Stack(m.State, P1).Count == 2 && m.State.Bank.Count("bone_totem_normal") == 0, "the other stack swapped in");
        Check(m.PocketTotem("totem_normal", P1, out why) && Gear.Worn(m.State, P2) == "bone_totem_normal", "and back");
        m.Unequip(P2);
        Check(m.PocketTotem("totem_normal", P2, out why) && Gear.Worn(m.State, P1) == null && !m.State.TotemStacks.ContainsKey(P1), "move into an empty pocket leaves the old one empty");
        Check(m.CanPocketTotem("totem_normal", EquipSlot.Head) != null && m.CanPocketTotem("copper_sword", P1) != null, "pockets and totems only");
        // Combat totem: spent per kill, boosts combat XP only.
        Check(g.Equip("bone_totem_normal", P1, out why), "pocket bone totem: " + why);
        Check(Totems.Bonus(content, g.State, SkillIds.Hitpoints) == 0.05 && Totems.Bonus(content, g.State, "mining") == 0, "bone totem boosts combat");
        g.StartCombat("chicken", out why);
        g.Tick(300);
        double kills = g.State.Stats.Get(Stat.Kills("chicken"));
        Check(kills > 0 && Totems.Stack(g.State, P1).Charges == 500 - kills, "a charge per kill");
        // Saved; a totem worn without a stack is fixed up as a stack of one.
        var back = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        var bt = Totems.Stack(back, P1);
        Check(Gear.Worn(back, P1) == "bone_totem_normal" && bt != null && bt.Count == 1 && bt.Charges == 500 - kills && Gear.Worn(back, P2) == null, "pockets saved");
        back.TotemStacks.Clear();
        back.TotemStacks[EquipSlot.Head] = new TotemStack { Count = 3, Charges = 5 };
        new Game(content, back);
        Check(Totems.Stack(back, P1).Count == 1 && Totems.Stack(back, P1).Charges == 500 && back.TotemStacks.Count == 1, "load fix-up");
        // Failed thefts don't use charges.
        var t = new Game(content, GameState.CreateNew("p", "T", T0), new FixedRng { Value = 0.99 });
        t.State.Bank.Add("totem_normal", 1);
        t.Equip("totem_normal");
        t.State.Bank.Add("shrimp", 1000);
        t.SetFood("shrimp");
        t.StartSkill("thieving", "npc_farmer", out why);
        t.Tick(20);
        Check(t.State.Stats.Get(Stat.SkillFails("thieving")) > 0 && Totems.Stack(t.State, P1).Charges == 500, "fails don't spend charges");
        // Placeholders off: the slot goes.
        var np = NewGame();
        np.State.Bank.Add("totem_normal", 1);
        np.NormalizeBank();
        np.Equip("totem_normal");
        Check(!np.BankAllSlots().Contains("totem_normal"), "no placeholder when they're off");
        // Infinite dev resources don't dupe: the move is real.
        var inf = NewGame();
        inf.State.Bank.Infinite = true;
        Check(!inf.Equip("totem_normal"), "infinite: can't pocket what you don't have");
        // Offline (one big tick) spends the same as many small ones, across totems in the stack.
        var big = NewGame(); var small = NewGame();
        foreach (var x in new[] { big, small }) { x.State.Bank.Add("totem_willow", 2); x.Equip("totem_willow"); x.StartSkill("mining", "rock_copper", out why); }
        // 1200 actions (the first willow totem's 1000 and 200 of the second), ending mid-action so float rounding can't
        // decide whether the last one lands; both games get exactly the same total time.
        double actions = 1200.5 * content.Node("mining", "rock_copper").ActionSeconds;
        big.Tick(actions);
        double left = actions;
        while (left > 0) { double dt = Math.Min(1, left); small.Tick(dt); left -= dt; }
        Check(Totems.Stack(big.State, P1).Count == 1 && Totems.Stack(big.State, P1).Charges == Totems.Stack(small.State, P1).Charges
              && Math.Abs(big.State.Skill("mining").Xp - small.State.Skill("mining").Xp) < 1e-6, "offline path matches: " + Totems.Stack(big.State, P1).Charges + " vs " + Totems.Stack(small.State, P1).Charges);
    }

    static void PocketMigration()
    {
        // v9 saves had one active totem per kind: they're worn in the free gear pockets, a stack of one.
        var d = Json.ParseObject(SaveSerializer.ToJson(GameState.CreateNew("p", "T", T0)));
        d["version"] = 9L;
        d.Remove("totemStacks");
        d["equipment"] = new Dictionary<string, object> { { "Pocket", "copper_sword" } };
        d["totems"] = new Dictionary<string, object> {
            { "Skilling", new Dictionary<string, object> { { "item", "totem_oak" }, { "charges", 7L } } },
            { "Combat", new Dictionary<string, object> { { "item", "bone_totem_oak" }, { "charges", 40L } } } };
        var s = SaveSerializer.FromJson(Json.Write(d));
        Check(s.Equipment[EquipSlot.Pocket2] == "totem_oak" && s.TotemStacks[EquipSlot.Pocket2].Count == 1 && s.TotemStacks[EquipSlot.Pocket2].Charges == 7, "skilling totem in the free pocket");
        Check(s.Bank.Count("bone_totem_oak") == 1 && !s.TotemStacks.ContainsKey(EquipSlot.Pocket), "no pocket left: back to the bank");
    }

    static void StyleArmour()
    {
        // Every piece of head/body/legs gear made by a skill is tied to one style; the three kinds match in bonuses.
        foreach (var set in new[] { new { S = SkillIds.Melee, Ids = new[] { "iron_helmet", "iron_platebody", "iron_platelegs" } },
            new { S = SkillIds.Ranged, Ids = new[] { "snakeskin_coif", "snakeskin_body", "snakeskin_chaps" } },
            new { S = SkillIds.Magic, Ids = new[] { "wool_hat", "wool_robe_top", "wool_robe_bottom" } } })
            for (int i = 0; i < 3; i++)
            {
                var e = content.Item(set.Ids[i]).Equip;
                var plate = content.Item(new[] { "iron_helmet", "iron_platebody", "iron_platelegs" }[i]).Equip;
                Check(e.SkillId == set.S && Gear.ArmourStyle(e) == set.S, set.Ids[i] + " is " + set.S + " armour");
                Check(e.Accuracy == plate.Accuracy && e.Strength == plate.Strength, set.Ids[i] + " has the same bonuses as plate");
                Check(set.S == SkillIds.Melee || e.Defence < plate.Defence, set.Ids[i] + " has less defence than plate");
            }
        Check(content.Item("snakeskin_body").Equip.Defence > content.Item("wool_robe_top").Equip.Defence, "robes the least defence");
        Check(Gear.ArmourStyle(content.Item("iron_shield").Equip) == null, "shields are any style");

        // Bonuses only count with the armour's style; defence always.
        var g = NewGame();
        foreach (var sk in CombatStyle.Skills) g.State.Skill(sk).Xp = XpTable.XpForLevel(20);
        g.State.Bank.Add("snakeskin_body", 1);
        g.State.Bank.Add("bow_oak", 1);
        g.State.Bank.Add("copper_sword", 1);
        g.State.CombatStyle = SkillIds.Ranged; // archers' set (no bow yet: fists), so the bow joins the leather
        g.WearGearSet(SkillIds.Ranged, 0);
        Check(g.Equip("snakeskin_body"), "wear leather");
        var body = content.Item("snakeskin_body").Equip;
        var melee = Gear.Totals(content, g.State);
        Check(CombatStyle.Of(content, g.State) == SkillIds.Melee && melee.Accuracy == 0 && melee.Strength == 0 && melee.Defence == body.Defence, "punching: leather only defends");
        int punch = CombatFormulas.PlayerMaxHit(content, g.State);
        Check(g.Equip("bow_oak"), "wear a bow");
        var ranged = Gear.Totals(content, g.State);
        var bow = content.Item("bow_oak").Equip;
        Check(ranged.Accuracy == bow.Accuracy + body.Accuracy && ranged.Strength == bow.Strength + body.Strength && ranged.Defence == body.Defence, "with a bow, leather adds accuracy and max hit");
        Check(Gear.Totals(content, g.State, SkillIds.Magic).Strength == bow.Strength, "totals for another style leave it out");
        Check(Gear.Describe(content, body).Contains("only with Archery"), "the hover says which style");
        Check(punch > 0, "max hit with fists");

        // Equip best picks armour for the style you fight with.
        var b = NewGame();
        foreach (var sk in CombatStyle.Skills) b.State.Skill(sk).Xp = XpTable.XpForLevel(20);
        foreach (var id in new[] { "iron_platebody", "snakeskin_body", "wool_robe_top" }) b.State.Bank.Add(id, 1);
        b.State.Bank.Add("bow_oak", 1);
        b.Equip("bow_oak");
        b.EquipBest();
        Check(Gear.Worn(b.State, EquipSlot.Body) == "snakeskin_body", "archers get leather: " + Gear.Worn(b.State, EquipSlot.Body));
        b.State.Bank.Add("staff_oak", 1);
        b.State.Skill(SkillIds.Magic).Xp = XpTable.XpForLevel(30);
        b.Equip("staff_oak");
        b.EquipBest();
        Check(Gear.Worn(b.State, EquipSlot.Body) == "wool_robe_top", "mages get robes: " + Gear.Worn(b.State, EquipSlot.Body));
        b.Unequip(EquipSlot.Weapon); // (Equip best would now pick a weapon first; ask for the body alone)
        Check(b.BestFor(EquipSlot.Body).Id == "iron_platebody", "fighters get plate: " + b.BestFor(EquipSlot.Body).Id);

        // Style armour needs its own style's level.
        var w = NewGame();
        w.State.Skill(SkillIds.Melee).Xp = XpTable.XpForLevel(20);
        Check(Gear.CanWear(content, w.State, "snakeskin_body") != null && Gear.CanWear(content, w.State, "wool_robe_top") != null, "Melee doesn't wear leather or robes");
        w.State.Skill(SkillIds.Ranged).Xp = XpTable.XpForLevel(20);
        w.State.Skill(SkillIds.Magic).Xp = XpTable.XpForLevel(20);
        Check(Gear.CanWear(content, w.State, "snakeskin_body") == null && Gear.CanWear(content, w.State, "wool_robe_top") == null, "their own style wears them");
        Check(Gear.CanWear(content, w.State, "crocskin_body") != null, "but the tier's level is needed");

        // Where it comes from: hides (LeatherTiersAndHides) and fabrics (RobeTiersAndFabrics) + thread from flax.
        var thread = content.Node("crafting", "craft_thread");
        Check(thread.Inputs[0].ItemId == "flax" && thread.LevelRequired == 1, "thread from flax at Crafting 1");
        var coif = content.Node("crafting", "craft_leather_coif");
        Check(coif.Inputs.Exists(i => i.ItemId == "hide_leather") && coif.Inputs.Exists(i => i.ItemId == "thread"), "leather from hide and thread");
        var cotton = content.Node("foraging", "cotton_bush");
        Check(cotton != null && cotton.Outputs[0].ItemId == "cotton" && cotton.Forage != null, "cotton is foraged");
        var cloth = content.Node("crafting", "craft_cloth");
        Check(cloth.Inputs[0].ItemId == "cotton" && cloth.Outputs[0].ItemId == "cloth", "cloth woven from cotton");
        foreach (var n in content.Skill("crafting").Nodes)
        {
            var e = content.Item(n.Outputs[0].ItemId).Equip;
            if (Gear.ArmourStyle(e) == null) continue;
            Check(n.LevelRequired >= e.Level, n.Id + " is crafted at or after the level it is worn");
        }
    }

    static void DevEquipNoDupe()
    {
        var g = NewGame();
        g.DevInfiniteResources = true;
        string why;
        Check(!g.Equip("bow_normal", out why) && why == "Not in your bank", "can't equip what you don't own");
        g.State.Bank.Add("bow_normal", 1);
        Check(g.Equip("bow_normal", out why), "can equip what you own: " + why);
        g.Unequip(content.Item("bow_normal").Equip.Slot);
        Check(g.State.Bank.Count("bow_normal") == 1, "and get exactly it back");
        g.DevInfiniteResources = false;
    }

    static void EquipBestNeedsAmmo()
    {
        var g = NewGame();
        var st = g.State;
        st.Bank.Add("bow_normal", 1);
        st.Bank.Add("staff_normal", 1);
        Check(g.BestFor(EquipSlot.Weapon) == null, "no arrows or glyphs: empty hands stay empty");
        g.EquipBest();
        Check(Gear.Worn(st, EquipSlot.Weapon) == null && g.AmmoProblem() == null, "still able to fight");
        st.Bank.Add("arrow_wooden", 10);
        var none = g.BestFor(EquipSlot.Weapon);
        Check(none == null, "the Melee set never takes a bow");
        g.WearGearSet(SkillIds.Ranged, 0);
        var best = g.BestFor(EquipSlot.Weapon);
        Check(best != null && best.Id == "bow_normal", "with arrows the bow is picked");
        st.Bank.Take("arrow_wooden", 10);
        st.Bank.Add("glyph_air", 100);
        g.WearGearSet(SkillIds.Magic, 0);
        best = g.BestFor(EquipSlot.Weapon);
        Check(best != null && best.Id == "staff_normal", "with glyphs for a spell the staff is picked");
        // A worn bow is still kept (it never switches style), even out of arrows.
        Check(g.Equip("bow_normal") && g.EquipBest() == 0 && Gear.Worn(st, EquipSlot.Weapon) == "bow_normal", "a worn bow stays");
    }

    static void LoadoutsPerStyle()
    {
        string why;
        var g = NewGame();
        var st = g.State;
        foreach (var sk in CombatStyle.Skills) st.Skill(sk).Xp = XpTable.XpForLevel(20);
        Check(GearSets.Keys(content).IndexOf(SkillIds.Ranged) == 1 && !GearSets.Keys(content).Contains(GearSets.LegacyCombat), "a set per style");
        Check(g.CombatSet == SkillIds.Melee && g.WornGearSet == SkillIds.Melee, "Melee by default");
        st.Bank.Add("bow_oak", 1);
        st.Bank.Add("copper_sword", 1);
        Check(g.CanSetLoadoutItem(SkillIds.Melee, "bow_oak", EquipSlot.Weapon) != null, "Melee's loadouts refuse a bow");
        Check(g.CanSetLoadoutItem(SkillIds.Ranged, "bow_oak", EquipSlot.Weapon) == null, "Archery's take it");
        Check(g.CanSetLoadoutItem("woodcutting", "bow_oak", EquipSlot.Weapon) == null, "skill sets take any weapon");
        Check(g.EquipTo(SkillIds.Ranged, 2, "bow_oak", out why) && g.HeldCount("bow_oak") == 1, "bow held in Archery loadout 3: " + why);
        g.SetActiveLoadout(SkillIds.Ranged, 2);
        Check(g.UseStyle(SkillIds.Ranged) == null && g.WornGearSet == SkillIds.Ranged && Gear.Worn(st, EquipSlot.Weapon) == "bow_oak", "picking Archery wears its loadout");
        Check(g.UseStyle(SkillIds.Magic) != null && g.CombatSet == SkillIds.Ranged, "no staff: Sorcery refused, Archery kept");
        Check(g.UseStyle(SkillIds.Melee) == null && Gear.Worn(st, EquipSlot.Weapon) == "copper_sword" && g.HeldCount("bow_oak") == 1, "Melee wears its best sword; the bow stays held");
        var back = SaveSerializer.FromJson(SaveSerializer.ToJson(st));
        Check(back.CombatStyle == SkillIds.Melee && back.GearSets[SkillIds.Ranged].Active == 2, "style and loadouts saved");

        // A save from before per-style loadouts: its one Combat set splits by weapon, active loadout worn.
        var old = NewGame();
        var os = old.State;
        foreach (var sk in CombatStyle.Skills) os.Skill(sk).Xp = XpTable.XpForLevel(20);
        os.Bank.Add("bow_oak", 1);
        old.Equip("bow_oak");
        string json = SaveSerializer.ToJson(os);
        var legacy = new GearSet { Active = 1 };
        legacy.Presets[0][EquipSlot.Weapon] = "copper_sword";
        legacy.Presets[0][EquipSlot.Head] = "copper_helmet";
        legacy.Presets[1][EquipSlot.Weapon] = "bow_oak";
        var ls = SaveSerializer.FromJson(json);
        ls.GearSets.Clear();
        ls.GearSets[GearSets.LegacyCombat] = legacy;
        ls.GearSetWorn = GearSets.LegacyCombat;
        ls.CombatStyle = null;
        var split = new Game(content, ls, new SystemRng(1));
        Check(!split.State.GearSets.ContainsKey(GearSets.LegacyCombat), "the old set is gone");
        Check(split.GearSet(SkillIds.Melee).Presets[0][EquipSlot.Weapon] == "copper_sword" && split.GearSet(SkillIds.Melee).Presets[0][EquipSlot.Head] == "copper_helmet", "the sword loadout went to Melee");
        Check(split.CombatSet == SkillIds.Ranged && split.WornGearSet == SkillIds.Ranged && split.GearSet(SkillIds.Ranged).Active == 1
            && Gear.Worn(split.State, EquipSlot.Weapon) == "bow_oak", "the worn bow loadout went to Archery and is still worn");
    }
}