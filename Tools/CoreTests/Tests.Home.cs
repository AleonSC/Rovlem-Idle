using System;
using System.Collections.Generic;
using Lemrov;
using Lemrov.Save;
using Lemrov.Util;

static partial class Tests
{
    /// <summary>Decor: bought once with coins, used in any room (wall or floor), put back, saved; bad save data dropped.</summary>
    static void HomeDecor()
    {
        var g = NewGame(3);
        string why;
        var wall = Decor.Get("wall_whitewash");
        var floor = Decor.Get("floor_checker");
        Check(wall != null && wall.Kind == DecorKind.Wall && floor != null && floor.Kind == DecorKind.Floor, "decor defined");
        var ids = new HashSet<string>();
        foreach (var d in Decor.All) Check(ids.Add(d.Id) && d.Cost > 0 && !string.IsNullOrEmpty(d.Name), "decor " + d.Id + ": unique id, a price, a name");
        Check(g.SetRoomDecor(Home.Hall, DecorKind.Wall, wall.Id) != null, "can't use it before buying");
        Check(!g.BuyDecor(wall.Id, out why) && why.Contains("coins"), "needs coins: " + why);
        g.State.Bank.Add(ItemIds.Coins, wall.Cost + floor.Cost);
        int v = g.HomeVersion;
        Check(g.BuyDecor(wall.Id, out why) && g.BuyDecor(floor.Id, out why) && g.State.Coins == 0, "bought both");
        Check(g.HomeVersion > v && g.State.Stats.Get(Stat.DecorCoins) == wall.Cost + floor.Cost, "house changed, coins counted");
        Check(!g.BuyDecor(wall.Id, out why) && why == "Already yours", "bought once");
        Check(g.SetRoomDecor(Home.Hall, DecorKind.Floor, wall.Id) != null, "a wallpaper isn't a floor");
        Check(g.SetRoomDecor(Home.Hall, DecorKind.Wall, wall.Id) == null && g.SetRoomDecor(Home.Cellar, DecorKind.Wall, wall.Id) == null, "one wallpaper, two rooms");
        Check(g.SetRoomDecor(Home.Hall, DecorKind.Floor, floor.Id) == null, "floor");
        Check(Decor.InRoom(g.State, Home.Hall, DecorKind.Wall) == wall && Decor.InRoom(g.State, Home.Hall, DecorKind.Floor) == floor, "hall shows both");
        Check(Decor.InRoom(g.State, Home.Workshop, DecorKind.Wall) == null, "other rooms keep their own");
        Check(g.SetRoomDecor(Home.Cellar, DecorKind.Wall, null) == null && Decor.InRoom(g.State, Home.Cellar, DecorKind.Wall) == null, "room's own back");

        var s = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        Check(s.HomeDecor.Owned.Count == 2 && Decor.InRoom(s, Home.Hall, DecorKind.Wall) == wall && Decor.InRoom(s, Home.Hall, DecorKind.Floor) == floor, "saved");

        var json = SaveSerializer.ToJson(g.State).Replace("\"floor_checker\"", "\"nope\"");
        var bad = SaveSerializer.FromJson(json);
        Check(bad.HomeDecor.Owned.Count == 1 && Decor.InRoom(bad, Home.Hall, DecorKind.Floor) == null, "unknown decor dropped");
    }

    /// <summary>Placing, moving and taking down furniture; rows don't clash; doors open rooms and stay while the room is used.</summary>
    static void HomePlacing()
    {
        var g = NewGame(3);
        Check(Home.IsOpen(content, g.State, Home.Hall) && !Home.IsOpen(content, g.State, Home.Workshop), "only the Hall starts open");
        Check(g.PlaceFurniture(Home.Hall, "oak_chair", 0) != null, "nothing in the bank: refused");
        g.State.Bank.Add("oak_chair", 2);
        g.State.Bank.Add("plain_table", 1);
        g.State.Bank.Add("window", 1);
        g.State.Bank.Add("red_rug", 1);
        Check(g.PlaceFurniture(Home.Hall, "oak_chair", 0) == null && g.State.Bank.Count("oak_chair") == 1, "placed: out of the bank");
        Check(g.State.Stats.Get(Stat.FurniturePlaced) == 1, "counted");
        Check(g.OwnedCount("oak_chair") == 2, "a placed piece still counts as owned");
        Check(g.PlaceFurniture(Home.Hall, "plain_table", 0) != null, "same floor cell: blocked");
        Check(g.PlaceFurniture(Home.Hall, "plain_table", Home.Columns - 1) != null, "past the right edge: blocked");
        Check(g.PlaceFurniture(Home.Hall, "plain_table", 1) == null, "next to it: fine");
        Check(g.PlaceFurniture(Home.Hall, "window", 0) == null, "a wall piece above the floor ones: fine");
        Check(g.PlaceFurniture(Home.Hall, "red_rug", 0) == null, "a rug under them: fine");
        Check(g.PlaceFurniture(Home.Workshop, "oak_chair", 5) != null, "a closed room takes nothing");
        Check(g.MoveFurniture(Home.Hall, 0, 1) != null && g.MoveFurniture(Home.Hall, 0, 10) == null && g.PiecesIn(Home.Hall)[0].Col == 10, "move: blocked by the table, fine further on");
        Check(g.MoveFurniture(Home.Hall, 1, 2) == null, "a piece can move over its own old cells");

        // Doors
        g.State.Bank.Add("oak_door", 1);
        g.State.Bank.Add("staircase", 1);
        Check(g.PlaceFurniture(Home.Hall, "oak_door", 14) == null && Home.IsOpen(content, g.State, Home.Workshop), "the oak door opens the Workshop");
        g.State.Bank.Add("oak_door", 1);
        Check(g.PlaceFurniture(Home.Hall, "oak_door", 4) != null, "a second door to the same room: refused");
        Check(g.PlaceFurniture(Home.Workshop, "staircase", 0) == null && Home.IsOpen(content, g.State, Home.Upstairs), "a staircase in the Workshop opens Upstairs");
        Check(g.PlaceFurniture(Home.Workshop, "oak_chair", 5) == null, "the Workshop takes furniture now");
        int doorAt = g.PiecesIn(Home.Hall).FindIndex(p => p.ItemId == "oak_door");
        Check(g.PickUpFurniture(Home.Hall, doorAt) != null, "the door stays while the Workshop is in use");
        Check(g.ClearRoom(Home.Workshop) == 2 && g.PiecesIn(Home.Workshop) == null && !Home.IsOpen(content, g.State, Home.Upstairs)
            && g.State.Bank.Count("staircase") == 1, "clearing the Workshop takes the chair and the staircase (Upstairs is empty)");
        Check(g.PickUpFurniture(Home.Hall, doorAt) == null && !Home.IsOpen(content, g.State, Home.Workshop), "the empty Workshop's door comes down");
    }

    /// <summary>Ribbons: a monster's rare drop, one each; hung on a Display it adds damage against that monster only; save round trip.</summary>
    static void HomeRibbons()
    {
        foreach (var m in content.MonsterList)
        {
            var r = content.Item(Home.RibbonId(m.Id));
            Check(r != null && r.Unique && r.RibbonOf == m.Id, m.Id + " has a ribbon");
        }
        var g = NewGame(4);
        var goblin = content.Monster("goblin");
        var bandit = content.Monster("bandit");
        var lo = CombatLoadout.Of(content, g.State);
        g.State.Skill(SkillIds.Melee).Xp = XpTable.XpForLevel(60);
        g.InvalidateStats();
        int before = CombatFormulas.PlayerMaxHit(content, g.State, lo, goblin);
        g.State.Bank.Add("ribbon_board", 1);
        g.State.Bank.Add("ribbon_goblin", 1);
        Check(g.PlaceFurniture(Home.Hall, "ribbon_board", 3) == null, "board placed");
        var board = g.PiecesIn(Home.Hall)[0];
        Check(board.Ribbons != null && board.Ribbons.Length == 3, "three pegs");
        Check(g.HangRibbon(Home.Hall, 0, 0, "oak_chair") != null && g.HangRibbon(Home.Hall, 0, 0, "ribbon_bandit") != null, "only ribbons you hold");
        Check(g.HangRibbon(Home.Hall, 0, 1, "ribbon_goblin") == null && g.State.Bank.Count("ribbon_goblin") == 0 && Home.IsHung(g.State, "ribbon_goblin"), "hung");
        Check(Math.Abs(Home.RibbonBonus(content, g.State, goblin) - GameRules.RibbonDamage) < 1e-9 && Home.RibbonBonus(content, g.State, bandit) == 0, "+5% vs goblins only");
        int after = CombatFormulas.PlayerMaxHit(content, g.State, lo, goblin);
        Check(before >= 20 && after > before && after <= Math.Floor(before * (1 + GameRules.RibbonDamage)) + 1, "max hit vs goblins rises: " + before + " → " + after);
        Check(CombatFormulas.PlayerMaxHit(content, g.State, lo, bandit) == CombatFormulas.PlayerMaxHit(content, g.State, lo, bandit) && Home.RibbonBonus(content, g.State, bandit) == 0, "bandits unchanged");
        // One each: a hung ribbon still counts, so no second one drops.
        g.GainItem("ribbon_goblin", 1);
        Check(g.State.Bank.Count("ribbon_goblin") == 0, "a hung ribbon blocks a second");
        // Save round trip
        var s = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        var g2 = new Game(content, s, new SystemRng(1));
        Check(g2.PiecesIn(Home.Hall) != null && g2.PiecesIn(Home.Hall)[0].Ribbons[1] == "ribbon_goblin" && Home.IsHung(g2.State, "ribbon_goblin"), "saved and loaded");
        // Take it down
        Check(g.TakeDownRibbon(Home.Hall, 0, 1) && g.State.Bank.Count("ribbon_goblin") == 1 && Home.RibbonBonus(content, g.State, goblin) == 0, "taken down: back in the bank, no bonus");
        Check(g.HangRibbon(Home.Hall, 0, 2, "ribbon_goblin") == null && g.PickUpFurniture(Home.Hall, 0) == null
            && g.State.Bank.Count("ribbon_goblin") == 1 && g.State.Bank.Count("ribbon_board") == 1, "taking the board down returns its ribbons");
        // Bad saves: unknown items and rooms go, extra ribbons return to the bank.
        var bs = NewGame(6).State;
        bs.Home.Room(Home.Hall).Add(new PlacedPiece { ItemId = "nope", Col = 0 });
        bs.Home.Room(Home.Hall).Add(new PlacedPiece { ItemId = "oak_chair", Col = 99 });
        bs.Home.Room(Home.Hall).Add(new PlacedPiece { ItemId = "ribbon_board", Col = 4, Ribbons = new[] { "ribbon_goblin", "log_oak", null, "ribbon_bandit" } });
        bs.Home.Room("attic").Add(new PlacedPiece { ItemId = "crate", Col = 0 });
        var bad = SaveSerializer.FromJson(SaveSerializer.ToJson(bs));
        var g3 = new Game(content, bad, new SystemRng(1));
        var hall = g3.PiecesIn(Home.Hall);
        Check(hall != null && hall.Count == 1 && hall[0].ItemId == "ribbon_board" && hall[0].Ribbons.Length == 3 && hall[0].Ribbons[0] == "ribbon_goblin" && hall[0].Ribbons[1] == null,
            "bad pieces dropped, pegs trimmed");
        Check(g3.State.Bank.Count("oak_chair") == 1 && g3.State.Bank.Count("crate") == 1 && g3.State.Bank.Count("ribbon_bandit") == 1 && g3.PiecesIn("attic") == null,
            "known items come back to the bank");
    }

    /// <summary>The Carpenter's Gloves raise every hung ribbon's bonus.</summary>
    static void HomeGloves()
    {
        var gl = Gloves.For(content, Home.SkillId);
        Check(gl != null && gl.Glove.Perk == GlovePerk.Proud, "Construction's gloves: Proud");
        var g = NewGame(5);
        g.State.Bank.Add("ribbon_board", 1);
        g.State.Bank.Add("ribbon_goblin", 1);
        g.PlaceFurniture(Home.Hall, "ribbon_board", 0);
        g.HangRibbon(Home.Hall, 0, 0, "ribbon_goblin");
        g.State.Skill(Home.SkillId).Xp = XpTable.XpForLevel(99);
        g.State.Bank.Add(gl.Id, 1);
        string why;
        Check(g.Equip(gl.Id, out why), "worn in the Construction set: " + why);
        Check(Math.Abs(Home.RibbonBonus(content, g.State, content.Monster("goblin")) - GameRules.RibbonDamage * (1 + gl.Glove.Value)) < 1e-9, "ribbons give more");
    }
    /// <summary>The Abandoned Shack: Construction is locked until it's explored; four repairs in order, once each; furniture
    /// waits for them; saved; old saves of builders keep their house.</summary>
    static void HomeShack()
    {
        var g = NewGame(5);
        var s = g.State;
        s.PoisExplored.Remove(Shack.PoiId);
        s.ShackRepairs = 0;
        var con = content.Skill(Home.SkillId);
        var floor = con.Node("repair_floor");
        var walls = con.Node("repair_walls");
        var plank = con.Node("build_plank");
        var stool = con.Node("build_wooden_stool");
        Check(content.Poi(Shack.PoiId) != null && content.Poi(Shack.PoiId).Level == ContentDb.ShackLevel, "the shack is on the map");
        g.DevGive("log_normal", 100);
        g.DevGive("plank", 100);
        g.DevGive("nails_bronze", 100);
        Check(g.CanStartSkill(Home.SkillId, plank.Id) == Shack.NotLearned, "every recipe locked before the shack: " + g.CanStartSkill(Home.SkillId, plank.Id));
        Check(g.CanStartSkill(Home.SkillId, floor.Id) == Shack.NotLearned, "repairs too");
        s.PoisExplored.Add(Shack.PoiId);
        Check(Shack.Learned(s) && !Shack.Repaired(s) && Shack.Stage(s) == 0, "claimed, in ruins");
        Check(g.CanStartSkill(Home.SkillId, plank.Id) == null, "planks open");
        Check(g.CanStartSkill(Home.SkillId, stool.Id).StartsWith("Repair the shack first"), "furniture waits for the repairs");
        Check(g.CanStartSkill(Home.SkillId, walls.Id) != null, "repairs go in order");
        string why;
        Check(g.StartSkill(Home.SkillId, floor.Id, out why), "start the floor: " + why);
        long planks = s.Bank.Count("plank");
        double xp = s.Skill(Home.SkillId).Xp;
        g.Tick(g.ActionSeconds(floor) + 0.01);
        Check(s.ShackRepairs == 1 && Shack.Stage(s) == 1, "the floor is mended");
        Check(s.Bank.Count("plank") == planks - 6 && s.Skill(Home.SkillId).Xp >= xp + floor.Xp - 0.01, "it used its planks and gave XP");
        Check(g.IsIdle && g.CanStartSkill(Home.SkillId, floor.Id) == "Already repaired", "done once, then it stops");
        s.Skill(Home.SkillId).Xp = XpTable.XpForLevel(9);
        Check(g.PlaceFurniture(Home.Hall, "wooden_stool", 0) != null, "nothing placed in the ruins");
        foreach (var id in new[] { "repair_walls", "repair_roof", "repair_door" })
        {
            Check(g.StartSkill(Home.SkillId, id, out why), "start " + id + ": " + why);
            g.Tick(g.ActionSeconds(con.Node(id)) + 0.01);
        }
        Check(Shack.Repaired(s) && Shack.Stage(s) == -1, "all four done: it's the Hall");
        Check(g.CanStartSkill(Home.SkillId, stool.Id) == null, "furniture opens");
        g.DevGive("wooden_stool", 1);
        Check(g.PlaceFurniture(Home.Hall, "wooden_stool", 0) == null, "and can be placed");
        var back = SaveSerializer.FromJson(SaveSerializer.ToJson(s));
        Check(back.ShackRepairs == Shack.RepairCount && Shack.Learned(back), "saved");

        // v22 -> v23: builders keep their house; others find the shack like anyone new.
        var fresh = NewGame(6);
        fresh.State.PoisExplored.Remove(Shack.PoiId);
        fresh.State.ShackRepairs = 0;
        var json = SaveSerializer.ToJson(fresh.State).Replace("\"version\": " + SaveSerializer.CurrentVersion, "\"version\": 22");
        Check(json.Contains("\"version\": 22"), "old save made");
        var old = SaveSerializer.FromJson(json);
        Check(!Shack.Learned(old) && old.ShackRepairs == 0, "an old save without Construction finds the shack");
        fresh.State.Skill(Home.SkillId).Xp = 50;
        old = SaveSerializer.FromJson(SaveSerializer.ToJson(fresh.State).Replace("\"version\": " + SaveSerializer.CurrentVersion, "\"version\": 22"));
        Check(Shack.Learned(old) && Shack.Repaired(old), "an old save with Construction XP has its house");
    }
}
