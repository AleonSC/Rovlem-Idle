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
        Check(g.Stall(SkillIds.Melee) == null && g.Stall("inscription") == null, "combat and Inscription (glyphs and staves aren't materials) don't");
        Check(g.StallSkill("parchment") == Cartography.SkillId, "parchment is at Cartography's stall");
        var logs = g.StallGood("log_normal");
        Check(g.StallSkill("log_normal") == "woodcutting" && logs.Price == 2 && logs.Stock >= 100, "logs: woodcutting's, 2g, a stock: " + logs.Stock);
        Check(g.StallGood("log_willow") != null && g.StallGood("log_willow").Price > 0, "every tier is traded, willow (tier 3) too");
        Check(g.StallSkill("ore_copper") == "mining" && g.StallSkill("bar_bronze") == "smithing" && g.StallSkill("raw_shrimp") == "fishing", "each item at its own skill's stall");
        foreach (var st in g.Stalls)
            foreach (var gd in st.Goods)
            {
                var it = content.Item(gd.ItemId);
                Check(it.SellValue > 0 && (it.Category == ItemCategory.Resource || it.Category == ItemCategory.Bar || it.Category == ItemCategory.Food) && !it.Unique,
                    gd.ItemId + ": a material with a value");
                Check(gd.Stock >= 10 && gd.Stock % 10 == 0 && gd.Price >= 1, gd.ItemId + ": stock and price");
            }
    }

    static void TradingPostNoProfitLoop()
    {
        // Buying from a stall and selling back at the best level, with the best coin blessing, never pays.
        double blessing = 0;
        foreach (var god in content.GodList) blessing = Math.Max(blessing, Devotion.SecondaryAt(god, 99, true));
        var g = NewGame(42);
        foreach (var st in g.Stalls)
            foreach (var gd in st.Goods)
            {
                double back = content.Item(gd.ItemId).SellValue * (1 + blessing) * (1 + GameRules.TradeSellBest);
                Check(gd.Price > back, gd.ItemId + ": bought for " + gd.Price + ", sells back for at most " + back);
            }
    }

    static void TradingPostBuy()
    {
        var g = NewGame(43);
        var t = new DateTime(2026, 3, 1, 12, 0, 0, DateTimeKind.Utc);
        g.Now = () => t;
        g.State.Bank.Take(ItemIds.Coins, g.State.Coins);
        g.State.Bank.Add(ItemIds.Coins, 1000000);
        var offer = g.TradeOffer("woodcutting");
        Check(offer.Count == TradingPost.OfferSize(g.Stall("woodcutting")) && offer.Count >= 2, "woodcutting offers a pick of its goods");
        string a = offer[0].ItemId, b = offer[1].ItemId;
        Check(g.TradeBuy(a, 10) != null && g.TradeMaxBuy(a) == 0, "shut until its point of interest is explored");
        OpenTradingPost(g);
        var ga = g.StallGood(a);
        long coins = g.State.Coins, gained = (long)g.State.Stats.Get(Stat.ItemGained(a));
        Check(g.TradeBuy(a, 10) == null, "buy 10 " + a);
        Check(g.State.Bank.Count(a) == 10 && g.State.Coins == coins - 10 * ga.Price, "goods in, coins out");
        Check((long)g.State.Stats.Get(Stat.ItemGained(a)) == gained, "bought, not gathered: no gain counted");
        Check(g.TradeStockLeft(a) == ga.Stock - 10 && g.TradeStockLeft(b) == g.StallGood(b).Stock, "stock goes down per item");
        Check(g.TradeBuy(a, ga.Stock) != null, "can't buy past the restock's stock");
        string off = null;
        foreach (var gd in g.Stall("woodcutting").Goods) if (!g.TradeOnOffer(gd.ItemId)) { off = gd.ItemId; break; }
        Check(off != null && g.TradeBuy(off, 1) != null && g.TradeStockLeft(off) == 0 && g.TradeMaxBuy(off) == 0, "goods not in this pick can't be bought: " + off);
        Check(g.TradeBuy("copper_sword", 1) != null && g.TradeBuy(a, 0) != null, "not sold; no amount");
        Check(g.TradeBuy(a, ga.Stock - 10) == null && g.TradeStockLeft(a) == 0 && g.TradeBuy(a, 1) != null, "sold out");
        g.State.Bank.Take(ItemIds.Coins, g.State.Coins);
        Check(g.TradeBuy(b, 1) != null && g.TradeMaxBuy(b) == 0, "not enough coins");
        g.State.Bank.Add(ItemIds.Coins, 1000);
        Check(g.TradeMaxBuy(b) == Math.Min(g.StallGood(b).Stock, 1000 / g.StallGood(b).Price), "max: stock and coins allowing");

        // The next restock (4 hours on) is a fresh one; setting the clock back doesn't refill.
        int w = g.TradeWindow();
        t = t.AddHours(GameRules.TradeRotateHours);
        Check(g.TradeWindow() == w + 1, "4 hours on is the next restock");
        string c2 = g.TradeOffer("woodcutting")[0].ItemId;
        Check(g.TradeStockLeft(c2) == g.StallGood(c2).Stock, "restocked");
        g.State.Bank.Add(ItemIds.Coins, 1000000);
        Check(g.TradeBuy(c2, 10) == null, "buy in the new restock");
        t = t.AddHours(-GameRules.TradeRotateHours);
        Check(g.TradeWindow() == w + 1 && g.TradeStockLeft(c2) == g.StallGood(c2).Stock - 10, "the clock set back keeps this restock");

        // A clock that was a year ahead when you bought: on the next load the stalls restock as normal again.
        var f = NewGame(43);
        var ft = t.AddYears(1);
        f.Now = () => ft;
        OpenTradingPost(f);
        f.State.Bank.Add(ItemIds.Coins, 1000000);
        string fa = f.TradeOffer("woodcutting")[0].ItemId;
        Check(f.TradeBuy(fa, 5) == null, "buy with the clock a year ahead");
        ft = t;
        OfflineProgress.Claim(f.State, ft);
        Check(f.TradeWindow() == TradingPost.WindowOf(t) && f.State.Trade.Bought[fa] == 5, "the clock put right: this restock, what was bought still counted");
        ft = t.AddHours(GameRules.TradeRotateHours);
        Check(f.TradeWindow() == TradingPost.WindowOf(ft), "and the next one comes on time");

        var saved = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State)).Trade;
        Check(saved.Window == g.State.Trade.Window && saved.Bought[c2] == 10, "saved");
        var json = SaveSerializer.ToJson(GameState.CreateNew("p", "T", T0)).Replace("\"trading\"", "\"tradingx\"");
        var old = SaveSerializer.FromJson(json).Trade;
        Check(old.Window == -1 && old.Bought.Count == 0, "an older save loads with full stock");
        var daily = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State).Replace("\"window\"", "\"day\"")).Trade;
        Check(daily.Window == -1 && daily.Bought.Count == 0, "a save from the daily restock loads with full stock");
    }

    static void TradingPostRotation()
    {
        var g = NewGame(47);
        var t = new DateTime(2026, 3, 1, 0, 0, 0, DateTimeKind.Utc);
        g.Now = () => t;
        // Restocks are 4-hour blocks of local time from midnight; the clock counts down to the next.
        for (int h = 0; h < 48; h++)
        {
            var at = t.AddHours(h).AddMinutes(17);
            var left = TradingPost.UntilRotate(at);
            Check(left > TimeSpan.Zero && left <= TimeSpan.FromHours(GameRules.TradeRotateHours), "time to restock in range at +" + h + "h");
            Check(TradingPost.WindowOf(at + left - TimeSpan.FromSeconds(1)) == TradingPost.WindowOf(at)
                && TradingPost.WindowOf(at + left) == TradingPost.WindowOf(at) + 1, "the restock turns over when the clock reaches 0");
        }
        Check(TradingPost.WindowOf(t.AddDays(1)) - TradingPost.WindowOf(t) == 24 / GameRules.TradeRotateHours, "six restocks a day");

        // Each stall offers a third of its goods (at least 3), the same pick every time for a restock, and over a few
        // days every good comes round.
        foreach (var st in g.Stalls)
        {
            int k = TradingPost.OfferSize(st);
            Check(k == Math.Min(st.Goods.Count, Math.Max(GameRules.TradeOfferMin, (int)Math.Ceiling(st.Goods.Count / 3.0))), st.SkillId + ": offers " + k + " of " + st.Goods.Count);
            var seen = new HashSet<string>();
            bool changes = false;
            string prev = null;
            for (int w = 1000; w < 1000 + 60; w++)
            {
                var o = TradingPost.Offer(st, w);
                Check(o.Count == k, st.SkillId + ": " + k + " goods each restock");
                var ids = new HashSet<string>();
                string key = "";
                foreach (var gd in o) { ids.Add(gd.ItemId); seen.Add(gd.ItemId); key += gd.ItemId + ","; }
                Check(ids.Count == k, st.SkillId + ": no good twice");
                string again = "";
                foreach (var gd in TradingPost.Offer(st, w)) again += gd.ItemId + ",";
                Check(again == key, st.SkillId + ": the same pick every time for a restock");
                if (prev != null && prev != key) changes = true;
                prev = key;
            }
            Check(seen.Count == st.Goods.Count, st.SkillId + ": every good comes round within 10 days (" + seen.Count + "/" + st.Goods.Count + ")");
            Check(changes || k == st.Goods.Count, st.SkillId + ": the pick changes between restocks");
        }
        // Every tier is sold: the stall offers its top-tier goods some of the time.
        bool top = false;
        for (int w = 0; w < 60 && !top; w++) foreach (var gd in TradingPost.Offer(g.Stall("woodcutting"), w)) if (gd.Level >= 90) top = true;
        Check(top, "woodcutting's level 90 logs come round");
    }

    static void TradingPostSell()
    {
        var g = NewGame(44);
        OpenTradingPost(g);
        g.State.Bank.Add("log_normal", 1000);
        g.State.Bank.Add("log_oak", 100);
        long shop = g.SellPrice("log_normal", 1000);
        Check(g.TradeSellPrice("log_normal", 1000) == shop, "the shop's price to start with");
        g.DevSetLevel("woodcutting", 39);
        Check(g.TradeSellPrice("log_normal", 1000) == shop, "and still at 39");
        g.DevSetLevel("woodcutting", 40);
        Check(g.TradeSellPrice("log_normal", 1000) == (long)Math.Floor(shop * 1.25 + 1e-6), "+25% from 40");
        g.DevSetLevel("woodcutting", 60);
        Check(g.TradeSellPrice("log_normal", 1000) == (long)Math.Floor(shop * 1.5 + 1e-6), "+50% from 60");
        Check(g.TradeSellPrice("ore_copper", 10) == g.SellPrice("ore_copper", 10), "another stall's goods: by your level there");
        g.SetLocked("log_oak", true);
        Check(g.TradeSell("log_oak", 100) == 0 && g.State.Bank.Count("log_oak") == 100, "locked items stay");
        long coins = g.State.Coins, price = g.TradeSellPrice("log_normal", 400);
        Check(g.TradeSell("log_normal", 400) == price && g.State.Coins == coins + price && g.State.Bank.Count("log_normal") == 600, "sold");
        Check(g.State.Stats.Get(Stat.TradeBonusCoins) == price - g.SellPrice("log_normal", 400) && g.State.Stats.Get(Stat.ItemSold("log_normal")) == 400, "counted as a sale, the bonus too");
        Check(g.TradeSell("log_normal", 5000) > 0 && g.State.Bank.Count("log_normal") == 0, "selling more than you have sells what you have");
        Check(g.TradeSell("copper_sword", 1) == 0, "no stall buys gear");
    }

    static void TradingPostSellAll()
    {
        var g = NewGame(47);
        g.State.Bank.Add("shrimp", 40);
        g.State.Bank.Add("perch", 30);
        g.State.Bank.Add("roast_chicken", 20);
        g.State.Bank.Add("log_oak", 10);
        Check(g.ValueOfTradeSellAll("cooking") == 0 && g.TradeSellAll("cooking") == 0 && g.State.Bank.Count("shrimp") == 40, "shut until the Trading Post is found");
        OpenTradingPost(g);
        g.DevSetLevel("cooking", 40);
        g.SetLocked("perch", true);
        g.State.FoodItemId = "roast_chicken";
        long value = g.ValueOfTradeSellAll("cooking"), coins = g.State.Coins;
        Check(value > 0 && value == g.TradeSellPrice("shrimp", 40), "worth: at the stall's price, without locked items and your combat food");
        Check(g.TradeSellAll("cooking") == value && g.State.Coins == coins + value, "sells for that much");
        Check(g.State.Bank.Count("shrimp") == 0 && g.State.Bank.Count("perch") == 30 && g.State.Bank.Count("roast_chicken") == 20, "locked items and combat food stay");
        Check(g.State.Bank.Count("log_oak") == 10, "other stalls' goods stay");
        Check(g.ValueOfTradeSellAll("cooking") == 0 && g.TradeSellAll("no_such_stall") == 0, "nothing left to sell");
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
