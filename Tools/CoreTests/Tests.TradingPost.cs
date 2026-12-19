using System;
using System.Collections.Generic;
using Lemrov;
using Lemrov.Save;
using Lemrov.Util;

// The Trading Post (TradingPost.cs, Game.TradingPost.cs): a stall per skill, opened by a Cartography point of interest.
static partial class Tests
{
    static void OpenTradingPost(Game g) { g.State.PoisExplored.Add(TradingPost.PoiId); }

    static void TradingPostStalls()
    {
        var g = NewGame(41);
        var poi = content.Poi(TradingPost.PoiId);
        Check(poi != null && WorldMap.At(poi.Tile) == 'G' && poi.Level <= 5, "its point of interest is on grassland, early");
        Check(g.Stall("woodcutting") != null && g.Stall("mining") != null && g.Stall("fishing") != null && g.Stall("smithing") != null,
            "gathering and processing skills get stalls");
        Check(g.Stall(SkillIds.Melee) == null && g.Stall(Cartography.SkillId) == null, "combat and Cartography (coins only) don't");
        var logs = g.StallGood("log_normal");
        Check(g.StallSkill("log_normal") == "woodcutting" && logs.Buyable && logs.Price == 2 && logs.Stock >= 100, "logs: woodcutting's, 2g, a stock: " + logs.Stock);
        Check(g.StallGood("log_oak").Buyable && !g.StallGood("log_willow").Buyable, "oak is sold, willow (tier 3) isn't");
        Check(g.StallSkill("ore_copper") == "mining" && g.StallSkill("bar_bronze") == "smithing" && g.StallSkill("raw_shrimp") == "fishing", "each item at its own skill's stall");
        foreach (var st in g.Stalls)
            foreach (var gd in st.Goods)
            {
                var it = content.Item(gd.ItemId);
                Check(it.SellValue > 0 && (it.Category == ItemCategory.Resource || it.Category == ItemCategory.Bar || it.Category == ItemCategory.Food) && !it.Unique,
                    gd.ItemId + ": a material with a value");
                Check(gd.Buyable == (gd.Level < GameRules.TradeBuyBelowLevel), gd.ItemId + ": sold only below level " + GameRules.TradeBuyBelowLevel);
                if (gd.Buyable) Check(gd.Stock >= 10 && gd.Stock % 10 == 0 && gd.Price >= 1, gd.ItemId + ": stock and price");
            }
    }

    static void TradingPostNoProfitLoop()
    {
        // Buying from a stall and selling back at the best rank, with the best coin blessing, never pays.
        double blessing = 0;
        foreach (var god in content.GodList) blessing = Math.Max(blessing, Devotion.SecondaryAt(god, 99, true));
        var g = NewGame(42);
        foreach (var st in g.Stalls)
            foreach (var gd in st.Goods)
            {
                if (!gd.Buyable) continue;
                double back = content.Item(gd.ItemId).SellValue * (1 + blessing) * (1 + GameRules.TradeSellMaster);
                Check(gd.Price > back, gd.ItemId + ": bought for " + gd.Price + ", sells back for at most " + back);
            }
    }

    static void TradingPostBuy()
    {
        var g = NewGame(43);
        var t = new DateTime(2026, 3, 1, 12, 0, 0, DateTimeKind.Utc);
        g.Now = () => t;
        g.State.Bank.Take(ItemIds.Coins, g.State.Coins);
        g.State.Bank.Add(ItemIds.Coins, 100000);
        Check(g.TradeBuy("log_normal", 10) != null && g.TradeMaxBuy("log_normal") == 0, "shut until its point of interest is explored");
        OpenTradingPost(g);
        var logs = g.StallGood("log_normal");
        long coins = g.State.Coins, gained = (long)g.State.Stats.Get(Stat.ItemGained("log_normal"));
        Check(g.TradeBuy("log_normal", 100) == null, "buy 100 logs");
        Check(g.State.Bank.Count("log_normal") == 100 && g.State.Coins == coins - 100 * logs.Price, "logs in, coins out");
        Check((long)g.State.Stats.Get(Stat.ItemGained("log_normal")) == gained, "bought, not gathered: no gain counted");
        Check(g.TradeStockLeft("log_normal") == logs.Stock - 100 && g.TradeStockLeft("log_oak") == g.StallGood("log_oak").Stock, "stock goes down per item");
        Check(g.TradeBuy("log_normal", logs.Stock) != null, "can't buy past today's stock");
        Check(g.TradeBuy("log_willow", 1) != null && g.TradeBuy("log_normal", 0) != null, "not sold; no amount");
        Check(g.TradeBuy("log_normal", logs.Stock - 100) == null && g.TradeStockLeft("log_normal") == 0 && g.TradeBuy("log_normal", 1) != null, "sold out");
        g.State.Bank.Take(ItemIds.Coins, g.State.Coins);
        Check(g.TradeBuy("log_oak", 1) != null && g.TradeMaxBuy("log_oak") == 0, "not enough coins");
        g.State.Bank.Add(ItemIds.Coins, 1000);
        Check(g.TradeMaxBuy("log_oak") == Math.Min(g.StallGood("log_oak").Stock, 1000 / g.StallGood("log_oak").Price), "max: stock and coins allowing");

        // The next day it restocks; setting the clock back doesn't.
        t = t.AddDays(1);
        Check(g.TradeStockLeft("log_normal") == logs.Stock, "restocked the next day");
        Check(g.TradeBuy("log_normal", 10) == null, "buy on the new day");
        t = t.AddDays(-1);
        Check(g.TradeStockLeft("log_normal") == logs.Stock - 10, "the clock set back keeps today's stock");

        var b = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State)).Trade;
        Check(b.Day == g.State.Trade.Day && b.Bought["log_normal"] == 10, "saved");
        var json = SaveSerializer.ToJson(GameState.CreateNew("p", "T", T0)).Replace("\"trading\"", "\"tradingx\"");
        var old = SaveSerializer.FromJson(json).Trade;
        Check(old.Day == -1 && old.Bought.Count == 0, "an older save loads with full stock");
    }

    static void TradingPostSell()
    {
        var g = NewGame(44, masters: false);
        OpenTradingPost(g);
        g.State.Bank.Add("log_normal", 1000);
        g.State.Bank.Add("log_oak", 100);
        long shop = g.SellPrice("log_normal", 1000);
        Check(g.TradeSellPrice("log_normal", 1000) == shop, "an apprentice gets the shop's price");
        g.State.Ranks["woodcutting"] = Ranks.Practitioner;
        Check(g.TradeSellPrice("log_normal", 1000) == (long)Math.Floor(shop * 1.25 + 1e-6), "+25% at Practitioner");
        g.State.Ranks["woodcutting"] = Ranks.Master;
        Check(g.TradeSellPrice("log_normal", 1000) == (long)Math.Floor(shop * 1.5 + 1e-6), "+50% at Master");
        Check(g.TradeSellPrice("ore_copper", 10) == g.SellPrice("ore_copper", 10), "another stall's goods: by your rank there");
        g.SetLocked("log_oak", true);
        Check(g.TradeSell("log_oak", 100) == 0 && g.State.Bank.Count("log_oak") == 100, "locked items stay");
        long coins = g.State.Coins, price = g.TradeSellPrice("log_normal", 400);
        Check(g.TradeSell("log_normal", 400) == price && g.State.Coins == coins + price && g.State.Bank.Count("log_normal") == 600, "sold");
        Check(g.State.Stats.Get(Stat.TradeBonusCoins) == price - g.SellPrice("log_normal", 400) && g.State.Stats.Get(Stat.ItemSold("log_normal")) == 400, "counted as a sale, the bonus too");
        Check(g.TradeSell("log_normal", 5000) > 0 && g.State.Bank.Count("log_normal") == 0, "selling more than you have sells what you have");
        Check(g.TradeSell("copper_sword", 1) == 0, "no stall buys gear");
    }

    static void TradingPostFoundOnTheMap()
    {
        // Charting its tile and exploring it opens the Trading Post (the sidebar entry follows).
        var g = NewGame(45);
        Check(!TradingPost.Open(g.State) && !Tutorial.Reached(content, g.State, Tutorial.Trading), "shut in a new game");
        g.DevChartMap();
        g.DevSetLevel(Cartography.SkillId, 10);
        var poi = content.Poi(TradingPost.PoiId);
        string why;
        g.SetSurveyTarget(Cartography.NodeFor(content, WorldMap.At(poi.Tile)).Id, poi.Tile);
        Check(g.StartSkill(Cartography.SkillId, Cartography.NodeFor(content, 'G').Id, out why), "survey: " + why);
        for (int i = 0; i < 2000 && !TradingPost.Open(g.State); i++) g.Tick(1);
        Check(TradingPost.Open(g.State) && Tutorial.Reached(content, g.State, Tutorial.Trading), "explored: open");
    }

    static void TradingPostDev()
    {
        var g = NewGame(46);
        long coins = g.State.Coins;
        var poi = content.Poi(TradingPost.PoiId);
        g.DevOpenTradingPost();
        Check(TradingPost.Open(g.State) && Cartography.Charted(g.State, poi.Tile) && g.State.Coins == coins, "the dev tool opens it, no reward");
        g.DevOpenTradingPost();
        Check(TradingPost.Open(g.State), "a second press changes nothing");
    }
}
