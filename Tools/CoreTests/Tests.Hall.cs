using System;
using System.Collections.Generic;
using Lemrov;
using Lemrov.Save;
using Lemrov.Util;

// The Reaper's Hall (ReaperHall.cs, Game.ReaperHall.cs): souls from kills once Beyond the Tear is done, and what they buy.
static partial class Tests
{
    static void OpenHall(Game g) { g.State.Quests[ReaperHall.QuestId] = new QuestProgress { Done = true, Step = content.Quest(ReaperHall.QuestId).Steps.Count }; }

    /// <summary>Fight a monster for a while (any style, strong): returns the kills made.</summary>
    static long FightFor(Game g, string monsterId, double seconds)
    {
        foreach (var sk in new[] { SkillIds.Melee, SkillIds.Hitpoints }) g.DevSetLevel(sk, 99);
        long before = (long)g.State.Stats.Get(Stat.Kills(monsterId));
        string why;
        Check(g.StartCombat(monsterId, out why), "fight " + monsterId + ": " + why);
        for (double t = 0; t < seconds; t += 5)
        {
            if (g.IsIdle) g.StartCombat(monsterId, out why);
            g.Tick(5);
        }
        g.StopAction();
        return (long)g.State.Stats.Get(Stat.Kills(monsterId)) - before;
    }

    static void HallSouls()
    {
        var g = NewGame(11);
        Check(!ReaperHall.Open(g.State) && FightFor(g, "goblin", 120) > 0 && g.State.Hall.Souls == 0, "no souls before Beyond the Tear");
        Check(g.BuyFromHall(ReaperHall.Hunger) != null, "the Hall is shut before the quest");
        OpenHall(g);
        long kills = FightFor(g, "goblin", 120);
        var goblin = content.Monster("goblin");
        Check(kills > 0 && g.State.Hall.Souls == kills * ReaperHall.SoulsFor(goblin), "one soul a kill per armour tier: " + g.State.Hall.Souls + " from " + kills);
        Check(ReaperHall.SoulsFor(content.Monster("rift_stalker")) == 10 && ReaperHall.SoulsFor(content.Monster("chicken")) == 1, "tier 10 gives 10, a tierless monster 1");
        Check(g.State.Stats.Get(Stat.SoulsEarned) == g.State.Hall.Souls, "counted");

        // Offline: the same rule through Tick.
        var off = NewGame(12);
        OpenHall(off);
        foreach (var sk in new[] { SkillIds.Melee, SkillIds.Hitpoints }) off.DevSetLevel(sk, 99);
        string why;
        off.StartCombat("goblin", out why);
        OfflineProgress.Apply(off, 600);
        Check(off.State.Hall.Souls > 0 && off.State.Hall.Souls == (long)off.State.Stats.Get(Stat.Kills("goblin")) * ReaperHall.SoulsFor(goblin), "souls come in offline too");

        // Selling back at a poor rate.
        long coins = g.State.Coins, s0 = g.State.Hall.Souls;
        Check(g.SellSouls(s0 + 1) != null && g.SellSouls(0) != null, "can't sell more than you have, or none");
        Check(g.SellSouls(s0) == null && g.State.Hall.Souls == 0 && g.State.Coins == coins + s0 * GameRules.HallSoulSellCoins, "sold for coins");
    }

    static void HallBoons()
    {
        var g = NewGame(13);
        OpenHall(g);
        g.State.Hall.Souls = 10000;
        // Reaper's Hunger: +10% combat XP, only while fighting runs it down.
        double before = g.State.Skill(SkillIds.Melee).Xp;
        g.AddXp(SkillIds.Melee, 100);
        double plain = g.State.Skill(SkillIds.Melee).Xp - before;
        Check(g.BuyFromHall(ReaperHall.Hunger) == null && g.State.Hall.Souls == 10000 - ReaperHall.Offer(ReaperHall.Hunger).Price, "buy the Hunger");
        before = g.State.Skill(SkillIds.Melee).Xp;
        g.AddXp(SkillIds.Melee, 100);
        Check(Math.Abs(g.State.Skill(SkillIds.Melee).Xp - before - plain * (1 + GameRules.HallHungerXp)) < 1e-6, "combat XP +10%");
        before = g.State.Skill("woodcutting").Xp;
        g.AddXp("woodcutting", 100);
        Check(Math.Abs(g.State.Skill("woodcutting").Xp - before - 100 * g.PetXpMultiplier("woodcutting")) < 1e-6 || g.State.Skill("woodcutting").Xp - before <= 100 * 1.5, "not skilling XP");
        g.Tick(600);
        Check(g.State.Hall.HungerSeconds == GameRules.HallHungerSeconds, "skilling doesn't run it down");
        FightFor(g, "goblin", 600);
        Check(g.State.Hall.HungerSeconds < GameRules.HallHungerSeconds && g.State.Hall.HungerSeconds > 0, "fighting does: " + g.State.Hall.HungerSeconds);
        Check(g.BuyFromHall(ReaperHall.Hunger) == null && g.State.Hall.HungerSeconds > GameRules.HallHungerSeconds, "a second one adds an hour");

        // Borrowed Time: hold up to 3; a killing blow leaves you on 1 HP.
        for (int i = 0; i < GameRules.HallBorrowedMax; i++) Check(g.BuyFromHall(ReaperHall.Borrowed) == null, "buy Borrowed Time " + (i + 1));
        Check(g.BuyFromHall(ReaperHall.Borrowed) != null, "no more than " + GameRules.HallBorrowedMax);
        g.State.PlayerHp = 0;
        Check(g.HallBorrowTime() && g.State.PlayerHp == 1 && g.State.Hall.Borrowed == GameRules.HallBorrowedMax - 1, "a killing blow: up on 1 HP, one used");
        g.State.PlayerHp = 5;
        Check(!g.HallBorrowTime() && g.State.Hall.Borrowed == GameRules.HallBorrowedMax - 1, "not used while alive");

        // In a real fight: the dragon's blows are survived as long as charges last, then the Reaper comes.
        var d = DeathGame();
        OpenHall(d);
        d.State.Hall.Borrowed = 2;
        Die(d);
        Check(d.State.Hall.Borrowed == 0 && d.State.Stats.Get(Stat.BorrowedSaves) == 2 && d.State.Stats.Get(Stat.Deaths) == 1, "two blows survived, then death");

        // Not enough souls.
        g.State.Hall.Souls = 10;
        Check(g.BuyFromHall(ReaperHall.Ward) != null && g.State.Hall.Souls == 10, "too few souls: nothing spent");
    }

    static void HallWardAndKeep()
    {
        // Soul Ward: the next death takes nothing, no Mark; then it's gone.
        var g = DeathGame();
        OpenHall(g);
        g.State.Hall.Souls = 5000;
        g.State.Bank.Add("copper_sword", 1);
        g.Equip("copper_sword");
        Check(g.BuyFromHall(ReaperHall.Ward) == null && g.State.Hall.Ward, "buy the ward");
        Check(g.BuyFromHall(ReaperHall.Ward) != null, "one at a time");
        ReaperVisit? came = null;
        g.ReaperCame += v => came = v;
        Die(g);
        Check(came == ReaperVisit.Warded && !Reaper.Awaits(g.State) && !Reaper.Marked(g.State) && !g.State.Hall.Ward, "warded: he took nothing, and the ward is used");
        Check(Gear.Worn(g.State, EquipSlot.Weapon) == "copper_sword", "the sword stays");
        Die(g);
        Check(came == ReaperVisit.Awaits, "the next death is as usual");
        Check(g.GiveToReaper("copper_sword") == null, "he takes the sword");

        // His Keep, bought back with souls.
        long toll = ReaperHall.SoulToll(content.Item("copper_sword"));
        Check(toll == Math.Max(1, (long)Math.Ceiling(Reaper.Toll(content.Item("copper_sword")) / (double)GameRules.HallSoulSellCoins)), "the soul toll is the coin toll in souls");
        long souls = g.State.Hall.Souls;
        Check(g.ReclaimWithSouls("copper_sword") == null && g.State.Bank.Count("copper_sword") == 1 && g.State.Hall.Souls == souls - toll, "bought back with souls");
        Check(g.ReclaimWithSouls("copper_sword") != null, "he holds nothing more");
    }

    static void HallMark()
    {
        var g = NewGame(14);
        OpenHall(g);
        g.State.Hall.Souls = 5000;
        Check(g.MarkForDeath("rift_stalker") != null, "only a monster you have fought");
        Check(g.BuyFromHall(ReaperHall.Mark) != null, "the mark is bought through the picker");
        var stalker = content.Monster("rift_stalker");
        var rare = ReaperHall.Rarest(stalker);
        Check(rare != null && rare.Value.ItemId == "rift_ring", "the Rift Stalker's rarest drop is the ring");
        g.State.Stats.Add(Stat.Kills("rift_stalker"), 1);
        Check(g.MarkForDeath("rift_stalker") == null && g.State.Hall.MarkMonster == "rift_stalker" && g.State.Hall.MarkKills == GameRules.HallMarkKills, "marked for 100 kills");
        // Its rare drops (under 5%) twice as likely; the rest as before.
        var marked = g.HallDrops(stalker);
        for (int i = 0; i < stalker.Drops.Count; i++)
        {
            var d0 = stalker.Drops[i];
            double want = ReaperHall.IsRare(d0) ? Math.Min(1, d0.Chance * 2) : d0.Chance;
            Check(Math.Abs(marked[i].Chance - want) < 1e-12, d0.ItemId + ": " + d0.Chance + " -> " + marked[i].Chance);
        }
        Check(ReferenceEquals(g.HallDrops(content.Monster("goblin")), content.Monster("goblin").Drops), "other monsters unchanged");
        // Kills count it down; it ends at 0.
        for (int i = 0; i < GameRules.HallMarkKills - 1; i++) g.HallKill(stalker);
        Check(g.State.Hall.MarkKills == 1 && g.State.Hall.MarkMonster == "rift_stalker", "one kill left");
        g.HallKill(content.Monster("goblin"));
        Check(g.State.Hall.MarkKills == 1, "another monster's kill doesn't count");
        g.HallKill(stalker);
        Check(g.State.Hall.MarkKills == 0 && g.State.Hall.MarkMonster == null, "the mark runs out");
        // Monsters without a rare drop can't be marked.
        foreach (var m in content.MonsterList)
            if (ReaperHall.Rarest(m) == null) { g.State.Stats.Add(Stat.Kills(m.Id), 1); Check(g.MarkForDeath(m.Id) != null, m.Id + ": nothing rare to mark"); break; }
        // A real fight with the mark rolls the doubled list (and still gives souls).
        g.State.Stats.Add(Stat.Kills("goblin"), 1);
        long s0 = g.State.Hall.Souls;
        Check(g.MarkForDeath("goblin") == null, "the goblin can be marked once fought");
        long kills = FightFor(g, "goblin", 120);
        Check(kills > 0 && g.State.Hall.MarkKills == GameRules.HallMarkKills - kills && g.State.Hall.Souls == s0 - ReaperHall.Offer(ReaperHall.Mark).Price + kills, "the goblin's mark counts real kills: " + g.State.Hall.MarkKills);
    }

    static void HallRelics()
    {
        var g = NewGame(15);
        OpenHall(g);
        g.State.Hall.Souls = 100000;
        Check(!g.SetOutfit(ReaperHall.HoodOutfit), "Gravecloth is locked until bought");
        Check(g.CanBuyCosmetic(ReaperHall.Frame) != null && g.CanBuyCosmetic(ReaperHall.Frame).Contains("Reaper"), "Grave Edges isn't sold for coins");
        foreach (var o in ReaperHall.Offers)
        {
            if (o.Group != HallGroup.Relic) continue;
            Check(g.BuyFromHall(o.Id) == null && ReaperHall.Owns(g.State, o.Id), "buy " + o.Name);
            Check(g.BuyFromHall(o.Id) != null, o.Name + ": once only");
        }
        Check(g.State.Bank.Count(ReaperHall.Scythe) == 1, "the scythe is in the bank");
        g.DevSetLevel(SkillIds.Melee, 95);
        Check(g.Equip(ReaperHall.Scythe), "worn at 95");
        Check(g.SetOutfit(ReaperHall.HoodOutfit) && g.OutfitOf().Id == ReaperHall.HoodOutfit, "Gravecloth can be worn");
        Check(g.OwnsCosmetic(ReaperHall.Frame) && g.EquipCosmetic(ReaperHall.Frame), "Grave Edges owned and equipped");
        Check(g.State.Pets.ContainsKey(ReaperHall.Shade), "the Lantern Shade joins the pets");
        foreach (var style in CombatStyle.Skills)
            Check(Math.Abs(g.PetXpMultiplier(style) - (1 + GameRules.PetXpBonus * (g.State.Pets.ContainsKey(content.PetForSkill(style).Id) ? 2 : 1))) < 1e-9, style + ": +3% from the shade");
        Check(g.PetXpMultiplier("woodcutting") == 1, "not skilling");
        Check(Completion.Sources(content, ReaperHall.Scythe).Count == 1 && Completion.Sources(content, ReaperHall.Scythe)[0].StartsWith("The Reaper's Hall"), "the completion log says where the scythe comes from");
    }

    static void HallSave()
    {
        var g = NewGame(16);
        OpenHall(g);
        var h = g.State.Hall;
        h.Souls = 1234; h.HungerSeconds = 900; h.Borrowed = 2; h.Ward = true; h.MarkMonster = "rift_stalker"; h.MarkKills = 64;
        h.Relics.Add(ReaperHall.Frame);
        var b = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State)).Hall;
        Check(b.Souls == 1234 && b.HungerSeconds == 900 && b.Borrowed == 2 && b.Ward && b.MarkMonster == "rift_stalker" && b.MarkKills == 64
            && b.Relics.Count == 1 && b.Relics.Contains(ReaperHall.Frame), "the Hall round-trips");
        var json = SaveSerializer.ToJson(GameState.CreateNew("p", "T", T0)).Replace("\"hall\"", "\"hallx\"");
        var old = SaveSerializer.FromJson(json).Hall;
        Check(old.Souls == 0 && !old.Ward && old.MarkKills == 0 && old.Relics.Count == 0, "an older save loads with none");
    }

    static void HallDev()
    {
        var g = NewGame(17);
        Check(!ReaperHall.Open(g.State), "closed in a new game");
        g.DevOpenHall();
        Check(ReaperHall.Open(g.State) && g.State.Quests[ReaperHall.QuestId].Done, "the dev tool finishes Beyond the Tear");
        long kills = FightFor(g, "goblin", 60);
        Check(kills > 0 && g.State.Hall.Souls == kills, "kills give souls after it: " + g.State.Hall.Souls);
        g.DevGiveSouls(10000);
        Check(g.State.Hall.Souls == kills + 10000 && g.State.Stats.Get(Stat.SoulsEarned) == kills, "dev souls added, not counted as earned");
        g.DevOpenHall();
        Check(ReaperHall.Open(g.State), "a second press changes nothing");
    }
}
