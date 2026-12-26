using System;
using System.Collections.Generic;
using Lemrov;
using Lemrov.Util;
using Lemrov.Save;

static partial class Tests
{
    /// <summary>Run the current skill action for exactly one action's time.</summary>
    static void OneAction(Game g, NodeDef n) { g.Tick(g.ActionSeconds(n)); }

    static void CartographyMap()
    {
        int town = WorldMap.Home(9, 11);
        Check(WorldMap.At(town) == WorldMap.Town && WorldMap.Distance[town] == 0, "town is at distance 0");
        Check(WorldMap.Distance[WorldMap.Home(0, 0)] == WorldMap.Unreachable, "sea is unreachable on foot");
        foreach (int z in WorldMap.TilesOf('Z')) Check(WorldMap.Distance[z] == WorldMap.Unreachable, "the tower isle is out at sea");
        // Every terrain on the map has exactly one survey node, and every survey node has land to chart. The rest are
        // the Map table's recipes.
        var seen = new HashSet<char>();
        for (int i = 0; i < WorldMap.Tiles; i++)
            if (WorldMap.Chartable(i) && seen.Add(WorldMap.At(i)))
                Check(Cartography.NodeFor(content, WorldMap.At(i)) != null, "survey node for terrain " + WorldMap.At(i));
        foreach (var n in content.Skill(Cartography.SkillId).Nodes)
            if (n.Group == "Map table") Check(n.Survey == null && n.Inputs.Count > 0, n.Id + ": a Map table recipe");
            else if (n.Edge != EdgeSite.None) Check(n.Survey == null && n.Inputs.Count == 0, n.Id + ": the ice wall (WorldEdge), never charted");
            else Check(n.Survey != null && WorldMap.TilesOf(n.Survey.Terrain).Count > 0, n.Id + " has land to chart");

        var g = NewGame();
        var grass = content.Node(Cartography.SkillId, "survey_grassland");
        int t = g.SurveyTarget(grass);
        Check(t != Cartography.NoTile && Cartography.InReach(content, g.State, t), "grassland next to town is in reach");
        Check(WorldMap.Distance[t] == 1, "the first target is next to town: " + t);
        Check(!Cartography.InReach(content, g.State, WorldMap.Home(5, 1)), "far grassland isn't in reach yet");
        Check(g.CanStartSkill(Cartography.SkillId, "survey_marsh") != null, "the marsh is out of reach at the start");
        // Picking a target: only a tile of the node's terrain that's in reach.
        int other = Cartography.NoTile;
        foreach (int x in WorldMap.TilesOf('G')) if (x != t && Cartography.InReach(content, g.State, x)) { other = x; break; }
        Check(other != Cartography.NoTile && g.SetSurveyTarget("survey_grassland", other) && g.SurveyTarget(grass) == other, "pick another tile in reach");
        Check(!g.SetSurveyTarget("survey_grassland", WorldMap.Home(5, 1)), "can't pick a tile out of reach");
        Check(!g.SetSurveyTarget("survey_grassland", WorldMap.Home(11, 11)), "can't pick another terrain's tile");
        Check(!g.SetSurveyTarget("survey_grassland", -1) && !g.SetSurveyTarget("tree_normal", other), "bad tile or node");
    }

    static void CartographyCharting()
    {
        var g = NewGame();
        var grass = content.Node(Cartography.SkillId, "survey_grassland");
        int t = g.SurveyTarget(grass);
        var done = new List<ActionCompletedInfo>();
        g.ActionCompleted += i => done.Add(i);
        string why;
        Check(g.StartSkill(Cartography.SkillId, grass.Id, out why), "start grassland: " + why);
        for (int i = 0; i < Cartography.SurveysToChart(content, t) - 1; i++) OneAction(g, grass);
        Check(!Cartography.Charted(g.State, t) && Cartography.Surveys(g.State, t) == Cartography.SurveysToChart(content, t) - 1, "surveys count up on the target");
        Check(done.Count == Cartography.SurveysToChart(content, t) - 1 && done[0].SurveyedTile == t && !done[0].Charted, "each action surveys the target");
        OneAction(g, grass);
        Check(Cartography.Charted(g.State, t) && Cartography.Surveys(g.State, t) == 0, "the last survey charts it");
        Check(done[done.Count - 1].Charted && g.State.Stats.Get(Stat.TilesCharted) == 1, "charted: event and stat");
        Check(g.SurveyTarget(grass) != t, "moves on to the next tile");
        // Auto explore off (the default): charting a tile stops the survey. On: it goes on to the next tile.
        Check(!g.State.MapAutoExplore && g.CurrentAction == null, "stops after charting a tile");
        g.SetAutoExplore(true);
        Check(g.StartSkill(Cartography.SkillId, grass.Id, out why), "start again: " + why);
        int next = g.SurveyTarget(grass);
        for (int i = 0; i < Cartography.SurveysToChart(content, t); i++) OneAction(g, grass);
        Check(Cartography.Charted(g.State, next) && g.CurrentAction != null && g.SurveyTarget(grass) != next, "auto explore goes on");
        Check(SaveSerializer.FromJson(SaveSerializer.ToJson(g.State)).MapAutoExplore, "auto explore saved");
        // Charting opens the land around it.
        foreach (int n in WorldMap.Neighbours(t))
            if (WorldMap.Chartable(n) && !Cartography.Charted(g.State, n) && Cartography.CanReach(g.State, Cartography.NodeFor(content, WorldMap.At(n)).Survey))
                Check(Cartography.InReach(content, g.State, n), "neighbour " + n + " now in reach");

        // Finds are fixed per tile: the same for everyone.
        Drop a, b;
        Check(Cartography.Find(t, out a) == Cartography.Find(t, out b) && a.ItemId == b.ItemId, "finds are fixed per tile");

        // Chart everything: the node keeps training (patrolling), with nothing left to chart.
        g.DevChartMap();
        g.State.PoisExplored.Add(TradingPost.PoiId); // the grassland's early site, explored on the way
        Check(g.SurveyTarget(grass) == Cartography.NoTile && g.CanStartSkill(Cartography.SkillId, grass.Id) == null, "patrol charted land");
        double xp = g.State.Skill(Cartography.SkillId).Xp;
        OneAction(g, grass);
        Check(g.State.Skill(Cartography.SkillId).Xp > xp && done[done.Count - 1].SurveyedTile == Cartography.NoTile, "patrolling still trains");
        Check(Cartography.ChartedTotal(g.State) == Cartography.ChartableTotal(), "whole map charted");
    }

    static void CartographyLocks()
    {
        var g = NewGame(1, false);
        g.DevChartMap();
        g.State.Skill(Cartography.SkillId).Xp = XpTable.XpForLevel(99);
        string lake = g.CanStartSkill(Cartography.SkillId, "survey_lake");
        Check(lake != null && lake.Contains("Surveyor"), "the lake needs the Surveyor rank (a raft): " + lake);
        Check(lake.Contains("buy a Raft in the Shop"), "the shop sells the Surveyor rank as a raft: " + lake);
        g.State.Ranks[Cartography.SkillId] = Ranks.Master;
        Check(g.CanStartSkill(Cartography.SkillId, "survey_lake") == null, "with the rank, the lake opens");
        string isle = g.CanStartSkill(Cartography.SkillId, "survey_tower_isle");
        Check(isle != null && isle.Contains("ship"), "the tower isle needs a ship: " + isle);
        g.State.Ranks["sailing"] = Ranks.Master;
        Check(g.CanStartSkill(Cartography.SkillId, "survey_tower_isle") == null, "a Captain reaches it");
        // By sea, the isle is in reach without charted land next to it.
        var h = NewGame();
        h.State.Skill(Cartography.SkillId).Xp = XpTable.XpForLevel(99);
        Check(h.CanStartSkill(Cartography.SkillId, "survey_tower_isle") == null, "a ship reaches the isle from the start");
        Check(Cartography.InReach(content, h.State, WorldMap.TilesOf('Z')[0]), "isle tile in reach by sea");
        // Foremen and dailies use the same lock (Ranks.NodeLock).
        Check(Ranks.NodeLock(content, h.State, content.Node(Cartography.SkillId, "survey_marsh")) != null, "NodeLock has the map lock");
    }

    /// <summary>The survey target is the uncharted tile in reach nearest town (ties: map order), whatever is charted.</summary>
    static void CartographyTargets()
    {
        var rnd = new Random(7);
        int compared = 0;
        for (int round = 0; round < 12; round++)
        {
            var g = NewGame();
            g.DevSetAllLevels(round % 3 == 0 ? 45 : 99);
            if (round % 2 == 1) AllMasters(g);
            for (int t = 0; t < WorldMap.Tiles; t++)
            {
                if (rnd.NextDouble() >= round / 11.0) continue;
                if (WorldMap.IsSea(t)) g.State.SeaCharted.Add(t); else if (WorldMap.Chartable(t)) g.State.MapCharted.Add(t);
            }
            foreach (var sk in new[] { Cartography.SkillId, Cartography.SeaSkillId })
                foreach (var n in content.Skill(sk).Nodes)
                {
                    if (n.Survey == null) continue;
                    int best = Cartography.NoTile;
                    Func<int, int> near = t => WorldMap.Distance[t] != WorldMap.Unreachable ? WorldMap.Distance[t] : WorldMap.Unreachable + WorldMap.Steps[t];
                    foreach (int t in Cartography.TilesFor(n.Survey))
                        if (Cartography.InReach(content, g.State, t) && (best == Cartography.NoTile || near(t) < near(best))) best = t;
                    int got = g.SurveyTarget(n);
                    if (best != Cartography.NoTile) { compared++; Check(got == best, n.Id + " round " + round + ": " + got + " not " + best); }
                    else Check(got == Cartography.NoTile || content.PoiAt(got) != null, n.Id + ": nothing in reach, so a point of interest or none");
                }
        }
        Check(compared > 40, "compared " + compared);
    }

    static void CartographySaveOffline()
    {
        var g = NewGame();
        g.DevChartMap();
        var s = g.State;
        int some = WorldMap.TilesOf('G')[3];
        s.MapCharted.Remove(some);
        s.MapSurveys[some] = 2;
        s.SurveyTargets["survey_grassland"] = some;
        var back = SaveSerializer.FromJson(SaveSerializer.ToJson(s));
        Check(back.MapCharted.SetEquals(s.MapCharted), "charted tiles saved");
        Check(back.MapSurveys.Count == 1 && back.MapSurveys[some] == 2, "surveys saved");
        Check(back.SurveyTargets["survey_grassland"] == some, "targets saved");
        var old = SaveSerializer.FromJson(SaveSerializer.ToJson(NewGame().State).Replace("\"map\"", "\"_gone\""));
        Check(old.MapCharted.Count == 0 && old.MapSurveys.Count == 0, "a save without the map starts at town");

        // One big offline tick charts the same as many small live ones.
        Func<bool, GameState> run = big =>
        {
            var x = NewGame(3);
            string why;
            x.SetAutoExplore(true);
            x.StartSkill(Cartography.SkillId, "survey_grassland", out why);
            if (big) OfflineProgress.Apply(x, 600);
            else for (int i = 0; i < 600 * 8; i++) x.Tick(0.125);
            return x.State;
        };
        var a = run(true);
        var b = run(false);
        Check(a.MapCharted.Count > 5 && a.MapCharted.SetEquals(b.MapCharted), "offline charts like live: " + a.MapCharted.Count + " vs " + b.MapCharted.Count);
    }

    static void CartographyPois()
    {
        Check(content.PoiList.Count >= 10, "points of interest on the map: " + content.PoiList.Count);
        var barn = content.Poi(Shack.PoiId);
        var oldBarn = content.Poi("poi_old_barn");
        Check(oldBarn != null && WorldMap.At(oldBarn.Tile) == 'F' && oldBarn.Level >= 10, "the old barn is in the forest");
        var grass = content.Node(Cartography.SkillId, "survey_grassland");
        Check(barn != null && WorldMap.At(barn.Tile) == 'G' && content.PoiAt(barn.Tile) == barn, "the abandoned shack is on grassland");

        var g = NewGame();
        var s = g.State;
        s.PoisExplored.Remove(Shack.PoiId); // NewGame claims the shack
        s.ShackRepairs = 0;
        Check(!Shack.Learned(s), "Construction isn't learned before the shack");
        Check(!Tutorial.Reached(content, s, Tutorial.Home), "Home hides from the sidebar before the shack");
        Check(!Cartography.PoiFound(s, barn) && !g.SetSurveyTarget(grass.Id, barn.Tile), "unfound until its tile is charted");
        s.MapCharted.Add(barn.Tile);
        Check(Cartography.PoiFound(s, barn) && Cartography.PoiLock(content, s, barn).Contains("level " + barn.Level), "found, but needs its level");
        Check(!g.SetSurveyTarget(grass.Id, barn.Tile), "can't target it under its level");
        s.Skill(Cartography.SkillId).Xp = XpTable.XpForLevel(barn.Level);
        Check(Cartography.PoiOpen(content, s, barn), "open at its level");
        Check(g.SurveyTarget(grass) != barn.Tile, "charting comes first by default");
        Check(g.SetSurveyTarget(grass.Id, barn.Tile) && g.SurveyTarget(grass) == barn.Tile, "pick it to explore it");

        var done = new List<ActionCompletedInfo>();
        g.ActionCompleted += i => done.Add(i);
        string why;
        Check(g.StartSkill(Cartography.SkillId, grass.Id, out why), "start: " + why);
        long coins = s.Bank.Count(ItemIds.Coins);
        for (int i = 0; i < Cartography.PoiSurveys(content, barn) - 1; i++) OneAction(g, grass);
        Check(Cartography.PoiProgress(s, barn) == Cartography.PoiSurveys(content, barn) - 1 && done[0].Poi == barn && !done[0].PoiExplored, "surveys count on the site");
        var back = SaveSerializer.FromJson(SaveSerializer.ToJson(s));
        Check(back.PoiProgress[Shack.PoiId] == Cartography.PoiSurveys(content, barn) - 1, "progress saved");
        double xp = s.Skill(Cartography.SkillId).Xp;
        OneAction(g, grass);
        var last = done[done.Count - 1];
        Check(last.PoiExplored && Cartography.PoiExplored(s, barn) && Cartography.PoiProgress(s, barn) == 0, "the last survey explores it");
        Check(s.Skill(Cartography.SkillId).Xp >= xp + barn.Xp + grass.Xp - 0.01, "bonus XP");
        Check(s.Bank.Count(ItemIds.Coins) >= coins + 300 && s.Bank.Count("plank") >= 20, "its reward");
        Check(Shack.Learned(s), "exploring the shack teaches Construction");
        Check(Tutorial.Reached(content, s, Tutorial.Home), "Home shows in the sidebar once the shack is found");
        Check(s.Stats.Get(Stat.PoisExplored) == 1, "stat");
        Check(g.SurveyTarget(grass) != barn.Tile && !g.SetSurveyTarget(grass.Id, barn.Tile), "explored once only");
        back = SaveSerializer.FromJson(SaveSerializer.ToJson(s));
        Check(back.PoisExplored.Contains(Shack.PoiId) && back.PoiProgress.Count == 0, "explored saved");

        // With nothing left to chart, the node explores open sites on its land before patrolling.
        var h = NewGame();
        h.State.PoisExplored.Remove(Shack.PoiId); // NewGame claims the shack
        h.DevChartMap();
        h.State.Skill(Cartography.SkillId).Xp = XpTable.XpForLevel(99);
        var tomb = content.Poi("poi_barrow");
        var post = content.Poi(TradingPost.PoiId);
        Check(WorldMap.At(tomb.Tile) == 'G' && h.SurveyTarget(grass) == post.Tile, "auto-explores the first open site");
        h.State.PoisExplored.Add(post.Id);
        Check(h.SurveyTarget(grass) == barn.Tile, "then the next");
        h.State.PoisExplored.Add(barn.Id);
        Check(h.SurveyTarget(grass) == tomb.Tile, "then the next");
        h.State.PoisExplored.Add(tomb.Id);
        Check(h.SurveyTarget(grass) == Cartography.NoTile, "then patrols");
    }

    /// <summary>Hidden nodes (NodeDef.HiddenTile): one tile each, 25% more surveys, named nowhere until that tile is charted.</summary>
    static void CartographyHidden()
    {
        Check(content.HiddenNodes.Count >= 6, "the hidden nodes: " + content.HiddenNodes.Count);
        foreach (var n in content.HiddenNodes)
        {
            var land = Cartography.NodeFor(content, WorldMap.At(n.HiddenTile));
            Check(n.SkillId != Cartography.SkillId && n.Group != null && content.HiddenAt(n.HiddenTile) == n, n.Id + ": on a tile of its own, in another skill");
            Check(!WorldMap.InHome(n.HiddenTile) || Cartography.SurveysToChart(content, n.HiddenTile) == (int)Math.Ceiling(land.Survey.Surveys * 1.25), n.Id + ": 25% more surveys than the rest of its land");
        }

        // The Royal Oak: charting all the Kingswood around it says nothing; its own tile turns it up.
        var g = NewGame();
        var oak = content.Node("woodcutting", "tree_royal_oak");
        var wood = Cartography.NodeFor(content, 'F');
        g.State.Skill("woodcutting").Xp = XpTable.XpForLevel(oak.LevelRequired);
        g.State.Skill(Cartography.SkillId).Xp = XpTable.XpForLevel(wood.LevelRequired);
        foreach (int t in WorldMap.TilesOf('F')) if (t != oak.HiddenTile) g.State.MapCharted.Add(t);
        g.InvalidateStats();
        string why;
        Check(!Cartography.Known(g.State, oak) && Ranks.NodeLock(content, g.State, oak) == "Not found yet", "not found by charting other tiles");
        Check(!g.StartSkill("woodcutting", oak.Id, out why), "can't be worked before that");
        // Nothing the player can read names it: the wiki's lists, search, skill page and item pages, and the completion log.
        var w = new Wiki(content);
        Func<bool> named = () => w.Search("royal oak", 50, null, g.State).Exists(e => e.Id == oak.Id) || w.Count(WikiKind.Node, g.State) == w.Count(WikiKind.Node)
            || Lines(w, WikiKind.Skill, "woodcutting", g).Contains(oak.Name) || Lines(w, WikiKind.Item, "log_oak", g).Contains(oak.Name)
            || w.LogWays(WikiKind.Item, "log_oak", g).Exists(x => x.Name.Contains(oak.Name));
        Check(!named(), "nothing names it before it's found");
        foreach (var n in content.HiddenNodes)
            foreach (var e in w.Entries)
                if (e.Kind != WikiKind.Node && e.Keywords.Contains(n.Name.ToLowerInvariant())) Check(false, e.Id + ": its search words name the hidden " + n.Name);

        Check(g.SetSurveyTarget(wood.Id, oak.HiddenTile) && g.StartSkill(Cartography.SkillId, wood.Id, out why), "survey its tile: " + why);
        NodeDef found = null;
        g.ActionCompleted += info => { if (info.FoundNode != null) found = info.FoundNode; };
        int plain = wood.Survey.Surveys, all = Cartography.SurveysNeeded(content, g.State, oak.HiddenTile);
        Check(plain == 34 && all == 43, "43 surveys, not 34: " + all);
        for (int i = 0; i < all - 1; i++) OneAction(g, wood);
        Check(found == null && !Cartography.Known(g.State, oak), "nothing yet, one survey short");
        OneAction(g, wood);
        Check(found == oak && Cartography.Known(g.State, oak), "charting its tile finds it");
        Check(w.Search("royal oak", 50, null, g.State).Exists(e => e.Id == oak.Id) && Lines(w, WikiKind.Skill, "woodcutting", g).Contains(oak.Name)
            && Lines(w, WikiKind.Item, "log_oak", g).Contains(oak.Name), "then the wiki knows it");
        g.StopAction();
        Check(g.StartSkill("woodcutting", oak.Id, out why), "and it can be worked: " + why);
        g.StopAction();
        var back = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        Check(Cartography.Known(back, oak) && back.HiddenKept.Count == 0, "still found after a reload");

        // Away: the welcome-back report says what turned up.
        var off = NewGame();
        off.State.Skill(Cartography.SkillId).Xp = XpTable.XpForLevel(wood.LevelRequired);
        foreach (int n in WorldMap.Neighbours(oak.HiddenTile)) off.State.MapCharted.Add(n);
        off.InvalidateStats();
        Check(off.SetSurveyTarget(wood.Id, oak.HiddenTile) && off.StartSkill(Cartography.SkillId, wood.Id, out why), "survey it, then leave: " + why);
        var report = OfflineProgress.Apply(off, 600);
        Check(report.NodesFound.Count == 1 && report.NodesFound[0] == oak && report.HasAnything, "found while away: " + report.NodesFound.Count);
    }

    /// <summary>A game with this hidden node found and open.</summary>
    static Game Found(NodeDef n, IRng rng = null)
    {
        var g = rng == null ? NewGame() : new Game(content, GameState.CreateNew("p", "T", T0), rng);
        g.State.Skill(n.SkillId).Xp = XpTable.XpForLevel(n.LevelRequired);
        if (n.Rank > 0) g.State.Ranks[n.SkillId] = n.Rank;
        g.State.MapCharted.Add(n.HiddenTile);
        g.InvalidateStats();
        return g;
    }

    /// <summary>The Wild Hive (Settling.cs): 5% faster every minute of one stretch, up to 25%; the same away as watched, kept
    /// by a save, gone when you leave.</summary>
    static void WildHiveSettles()
    {
        var hive = content.Node("foraging", "wild_hive");
        foreach (var s in content.SkillList) foreach (var n in s.Nodes) Check(n.Settles == (n == hive), n.Id + ": only the hive settles");
        Check(Settling.MaxMinutes == 5 && Settling.Bonus(59.9) == 0 && Math.Abs(Settling.Bonus(60) - 0.05) < 1e-9 && Math.Abs(Settling.Bonus(299.9) - 0.20) < 1e-9
            && Settling.Bonus(300) == 0.25 && Settling.Bonus(36000) == 0.25, "5% a minute, 25% at most");
        Check(Settling.SecondsToNext(0) == 60 && Math.Abs(Settling.SecondsToNext(90) - 30) < 1e-9 && double.IsInfinity(Settling.SecondsToNext(300)), "counts down to the next minute");
        Check(Settling.Describe() == "5% faster every minute you stay, up to 25%", Settling.Describe());

        string why;
        var g = Found(hive);
        Check(g.StartSkill("foraging", hive.Id, out why), "open: " + why);
        double plain = g.ActionSeconds(hive);
        var sa = (SkillAction)g.CurrentAction;
        Check(sa.SettleBonus == 0 && sa.Duration == plain, "no faster at first");
        g.Tick(130);
        Check(Math.Abs(sa.Stayed - 130) < 1e-6 && Math.Abs(sa.SettleBonus - 0.10) < 1e-9 && Math.Abs(sa.Duration - g.ActionSeconds(hive) / 1.10) < 1e-9, "two minutes: 10% faster: " + sa.SettleBonus);
        Check(Math.Abs(g.ForemanSeconds(hive) - g.ActionSeconds(hive) / GameRules.ForemanRate) < 1e-9, "a foreman gets none of it");

        // Saved and loaded: it goes on. Leaving, even to come straight back, starts it over.
        g.SyncState();
        var back = new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(g.State)), new SystemRng(1));
        Check(back.CurrentAction != null && Math.Abs(((SkillAction)back.CurrentAction).Stayed - 130) < 1e-6, "a save keeps the stretch");
        g.StopAction();
        g.StartSkill("foraging", hive.Id, out why);
        Check(((SkillAction)g.CurrentAction).Stayed == 0, "leaving starts it over");

        // One long tick (away) does what many small live ones do, with a crew on overtime too.
        Func<bool, bool, double[]> run = (big, crew) =>
        {
            var h = Found(hive, new FixedRng { Value = 0.99 });
            if (crew)
            {
                foreach (var u in content.UpgradesForSkill("foraging")) if (u.Kind == UpgradeKind.Worker) h.State.Upgrades[u.Id] = 1;
                h.State.Overtime["foraging"] = 200;
                h.InvalidateStats();
            }
            h.StartSkill("foraging", hive.Id, out why);
            if (big) h.Tick(900); else for (int i = 0; i < 900 * 16; i++) h.Tick(1.0 / 16);
            var a = (SkillAction)h.CurrentAction;
            double rate = 0; // everyone settles in, hired workers too: their paces add up to the crew's
            for (int i = 0; i < a.CrewSize; i++) rate += (1 - a.MemberProgress01(i)) / a.MemberSecondsLeft(i);
            Check(Math.Abs(1 / rate - a.Duration) < 1e-6 && a.SettleBonus == 0.25, "a crew of " + a.CrewSize + " settles in together: " + 1 / rate + " vs " + a.Duration);
            return new[] { h.State.Bank.Count("honeycomb"), a.Stayed, h.State.Skill("foraging").Xp, a.Progress01 };
        };
        foreach (bool crew in new[] { false, true })
        {
            var one = run(true, crew); var many = run(false, crew);
            Check(one[0] == many[0] && Math.Abs(one[1] - 900) < 1e-6 && Math.Abs(many[1] - 900) < 1e-6 && Math.Abs(one[2] - many[2]) < 1e-6 && Math.Abs(one[3] - many[3]) < 1e-3,
                "away = watched" + (crew ? " with a crew" : "") + ": " + string.Join(" ", Array.ConvertAll(one, v => v.ToString("0.###"))) + " vs " + string.Join(" ", Array.ConvertAll(many, v => v.ToString("0.###"))));
            if (!crew) Check(one[0] > 900 / plain * 1.15, "well over the plain pace: " + one[0]);
        }

        // Honeycomb comes from nowhere else, so until the hive is found its page says to look on the map, and not where.
        var w = new Wiki(content);
        var fresh = NewGame();
        string page = Lines(w, WikiKind.Item, "honeycomb", fresh);
        Check(page.Contains("A hidden place|chart the map to find it") && !page.Contains(hive.Name), "not found: " + page);
        Check(w.LogWays(WikiKind.Item, "honeycomb", fresh).Count == 1, "the completion log says so too");
        Check(Lines(w, WikiKind.Item, "honeycomb", Found(hive)).Contains(hive.Name), "found: the wiki names it");
    }

    static void HiddenTwists()
    {
        string why;
        // Nobody guards the Smuggler's Stash: never caught at any stealth, and stealth doesn't double it.
        var stash = content.Node("thieving", "breakin_smugglers_stash");
        Check(TheftDef.Chance(stash, 0) == 1 && Stealth.DoubleBonus(stash, 500) == 0 && Stealth.ItemFactor(stash, 500) == 1, "never caught, nothing from stealth");
        var g = Found(stash, new FixedRng { Value = 0.999 });
        double stature = g.State.PlayerStature;
        int caught = 0, done = 0;
        g.ActionCompleted += info => { done++; if (info.Failed) caught++; };
        Check(g.StartSkill("thieving", stash.Id, out why), "open: " + why);
        g.Tick(300);
        Check(done > 50 && caught == 0 && g.State.PlayerStature == stature && g.State.Bank.Count(ItemIds.Coins) >= done * 8, "never caught, always paid: " + done + " tries, " + caught + " caught");
        var guarded = content.Node("thieving", "chest_strongbox");
        Check(stash.Outputs[0].Min * 2 < guarded.Outputs[0].Min && stash.Outputs[0].Max * 2 < guarded.Outputs[0].Max, "it pays under half of a guarded chest's coins");
        var w = new Wiki(content);
        Check(TipText(w.Page(w.Find(WikiKind.Node, stash.Id), g)).Contains("never caught"), "the wiki says so");

        // The Dragon's Hoard: waking the drake is a full minute's stun, and a knockout there is never shorter.
        var hoard = content.Node("thieving", "heist_dragons_hoard");
        Check(hoard.Rank == Ranks.Master && hoard.Theft.StunSeconds == 60, "a Gang Boss's heist, 60s out cold");
        foreach (bool low in new[] { false, true })
        {
            g = Found(hoard, new FixedRng { Value = 0.999 }); // over the chance at level 88
            Check(g.TheftChance(hoard) < 0.99, "can be caught: " + g.TheftChance(hoard));
            Check(g.StartSkill("thieving", hoard.Id, out why), "open: " + why);
            if (low) g.State.PlayerStature = 1;
            g.Tick(g.ActionSeconds(hoard) + 0.5);
            var sa = (SkillAction)g.CurrentAction;
            Check(sa.StunLeft > 59 && sa.StunLeft <= 60 && sa.KnockedOut == low, (low ? "knocked out" : "stunned") + ": " + sa.StunLeft);
        }

        // The Crystal Geode gives every gem, one at a time; Driftwood Cove one or two logs of any kind up to Yew, never better.
        foreach (var t in new[] { new { Id = "rock_crystal_geode", Skill = "mining", Max = 1, Items = "amethyst sapphire emerald ruby diamond" },
            new { Id = "tree_driftwood_cove", Skill = "woodcutting", Max = 2, Items = "log_normal log_oak log_willow log_maple log_yew" } })
        {
            var n = content.Node(t.Skill, t.Id);
            var want = new HashSet<string>(t.Items.Split(' '));
            var got = new HashSet<string>();
            g = Found(n);
            long least = long.MaxValue, most = 0;
            g.ActionCompleted += info =>
            {
                foreach (var i in info.Gained)
                    if (want.Contains(i.ItemId)) { got.Add(i.ItemId); if (info.Extra == 0) { least = Math.Min(least, i.Count); most = Math.Max(most, i.Count); } }
            };
            Check(g.StartSkill(t.Skill, n.Id, out why), "open: " + why);
            g.Tick(3600);
            Check(got.SetEquals(want) && least == 1 && most == t.Max, n.Id + ": all five kinds, 1 to " + t.Max + ": " + got.Count + ", " + least + "-" + most);
            // Each kind is listed as something it gives, on the item's page and in the completion log.
            foreach (var id in want)
                Check(Completion.Sources(content, id).Exists(x => x.EndsWith(": " + n.Name)) && Lines(w, WikiKind.Item, id, g).Contains(n.Name), id + ": from " + n.Name);
        }
    }

    /// <summary>All the text on a wiki page's lines.</summary>
    static string Lines(Wiki w, WikiKind kind, string id, Game g)
    {
        var sb = new System.Text.StringBuilder();
        foreach (var s in w.Page(w.Find(kind, id), g).Sections) foreach (var l in s.Lines) sb.Append(l.Label).Append('|').Append(l.Value).Append('\n');
        return sb.ToString();
    }

    /// <summary>v28 saves opened these nodes by charting enough of their land: one that had keeps them, one that hadn't has to find them.</summary>
    static void MigrateV28Hidden()
    {
        var oak = content.Node("woodcutting", "tree_royal_oak");
        var yew = content.Node("woodcutting", "tree_old_growth_yew");
        var g = NewGame();
        int f = 0, p = 0;
        foreach (int t in WorldMap.TilesOf('F')) if (t != oak.HiddenTile && f < 12) { g.State.MapCharted.Add(t); f++; }
        foreach (int t in WorldMap.TilesOf('P')) if (t != yew.HiddenTile && p < 9) { g.State.MapCharted.Add(t); p++; }
        string v28 = SaveSerializer.ToJson(g.State).Replace("\"version\": " + SaveSerializer.CurrentVersion, "\"version\": 28");
        var s = SaveSerializer.FromJson(v28);
        Check(Cartography.Known(s, oak) && s.HiddenKept.Count == 1, "12 Kingswood tiles charted: the Royal Oak stays open");
        Check(!Cartography.Known(s, yew), "9 of the 10 pines: the Old-Growth Yew is hidden now");
        Check(Cartography.SurveysNeeded(content, s, oak.HiddenTile) == Cartography.NodeFor(content, 'F').Survey.Surveys, "its tile holds no surprise for them, so it isn't slower");
        Check(Cartography.Known(SaveSerializer.FromJson(SaveSerializer.ToJson(s)), oak), "kept after another save");
    }

    /// <summary>Survey costs climb with the land; the Map table turns bark into parchment and parchment into maps
    /// that Sailing and Combat use up for an extra roll.</summary>
    static void CartographyLinks()
    {
        // Higher land takes more surveys per tile, so the map (and what it opens) keeps pace with the level curve.
        int prev = 0;
        foreach (var n in content.Skill(Cartography.SkillId).Nodes)
            if (n.Survey != null)
            {
                Check(n.Survey.Surveys == Cartography.SurveysAt(n.LevelRequired) && n.Survey.Surveys > prev, n.Id + ": " + n.Survey.Surveys + " surveys a tile, more than lower land");
                prev = n.Survey.Surveys;
            }
        Check(Cartography.SurveysAt(1) == 20 && Cartography.SurveysToChart(content, WorldMap.TilesOf('F').Find(WorldMap.InHome)) == 34
            && Cartography.PoiSurveys(content, content.PoiList[content.PoiList.Count - 1]) == Cartography.SurveysAt(85), "20 on Grassland, 34 in the Kingswood; a site takes its land's count");

        var g = NewGame();
        string why;
        // The Map table: parchment from bark, then maps from parchment and nothing else. Parchment opens with the first map.
        var carto = content.Skill(Cartography.SkillId);
        var press = carto.Node("draw_parchment");
        int first = 99;
        foreach (var n in carto.Nodes)
            if (n.Group == "Map table" && n != press)
            {
                first = Math.Min(first, n.LevelRequired);
                Check(n.Inputs.Count == 1 && n.Inputs[0].ItemId == "parchment", n.Id + " takes parchment alone");
            }
        Check(press.Group == "Map table" && press.LevelRequired == first && first == 25, "parchment opens with the first map: " + press.LevelRequired);
        Check(carto.Nodes.IndexOf(press) < carto.Nodes.IndexOf(carto.Node("draw_treasure_map")), "and is listed before it");
        Check(press.Makes(press.Materials[0]) == 2 && press.Makes(press.Materials[1]) == 4, "2 from Birch Bark, 4 from Inscription Bark");
        foreach (var n in content.Skill("inscription").Nodes) Check(n.Outputs[0].ItemId != "parchment", n.Id + ": Inscription makes no parchment");
        g.State.Skill(Cartography.SkillId).Xp = XpTable.XpForLevel(25);
        g.DevGive("bark_birch", 1);
        Check(g.StartSkill(Cartography.SkillId, press.Id, out why), "make parchment: " + why);
        g.Tick(g.ActionSeconds(press) + 0.01);
        Check(g.State.Bank.Count("parchment") >= 2, "bark makes parchment: " + g.State.Bank.Count("parchment"));
        g.StopAction();
        g.State.Skill(Cartography.SkillId).Xp = XpTable.XpForLevel(40);
        g.DevGive("parchment", 2);
        var draw = content.Node(Cartography.SkillId, "draw_sea_chart");
        Check(g.StartSkill(Cartography.SkillId, draw.Id, out why), "draw a sea chart: " + why);
        g.Tick(g.ActionSeconds(draw) + 0.01);
        Check(g.State.Bank.Count("sea_chart") >= 1 && g.State.Skill(Cartography.SkillId).Xp > XpTable.XpForLevel(40), "drew " + g.State.Bank.Count("sea_chart"));
        g.StopAction();
        Check(content.Item("treasure_map").Contents != null && content.Item("treasure_map").Contents.Count > 0, "a treasure map is searched from the bank");

        // Sea charts: your own boat's voyages use one per trip for a second cargo roll; without, the voyage still sails.
        // (Not the firmament, WorldEdge: nothing out there to roll again.)
        foreach (var n in content.Skill("sailing").Nodes) Check((n.Supply == "sea_chart") == (n.Rank > 0 && n.Survey == null && n.Edge == EdgeSite.None), n.Id + ": sea charts on your own boat's voyages");
        var v = NewGame(2);
        var trade = content.Node("sailing", "sail_trade_route");
        v.State.Skill("sailing").Xp = XpTable.XpForLevel(trade.LevelRequired);
        v.DevGive("sea_chart", 1);
        Check(v.StartSkill("sailing", trade.Id, out why), "sail: " + why);
        v.Tick(v.ActionSeconds(trade) + 0.01);
        Check(v.State.Bank.Count("sea_chart") == 0 && v.State.Stats.Get(Stat.SuppliesUsed) == 1, "a voyage used the chart");
        v.Tick(v.ActionSeconds(trade));
        Check(!v.IsIdle && v.State.Stats.Get(Stat.NodeActions(trade.Id)) == 2 && v.State.Stats.Get(Stat.SuppliesUsed) == 1, "and sails on without one");

        // The chart's extra roll skips cargo (other skills' materials, Drop.Cargo): only coins and rare finds roll again.
        var c2 = ContentDb.CreateDefault();
        var route = c2.Node("sailing", "sail_trade_route");
        route.Outputs.Clear();
        route.Outputs.Add(Drop.AsCargo("raw_salmon", 1, 1, 1));
        route.Outputs.Add(new Drop("sapphire", 1, 1, 1));
        var cg = new Game(c2, GameState.CreateNew("p2", "Test", T0), new Lemrov.Util.SystemRng(4));
        AllMasters(cg);
        cg.State.Skill("sailing").Xp = XpTable.XpForLevel(route.LevelRequired);
        cg.DevGive("sea_chart", 5);
        Check(cg.StartSkill("sailing", route.Id, out why), "sail with charts: " + why);
        for (int i = 0; i < 8; i++) cg.Tick(cg.ActionSeconds(route) + 0.01);
        double charts = cg.State.Stats.Get(Stat.SuppliesUsed);
        Check(charts == 5 && cg.State.Bank.Count("sapphire") - cg.State.Bank.Count("raw_salmon") == charts,
            "a chart rolls the sapphire again, not the cargo: " + cg.State.Bank.Count("sapphire") + " sapphires, " + cg.State.Bank.Count("raw_salmon") + " salmon, " + charts + " charts");

        // Scouting reports: a kill uses one for a second drop roll, unless switched off (saved).
        var f = new Game(content, GameState.CreateNew("p", "T", T0), new FixedRng { Value = 0 });
        f.DevGive(ItemIds.ScoutingReport, 2);
        Check(f.StartCombat("straw_dummy", out why), "fight: " + why);
        f.Tick(30);
        double kills = f.State.Stats.Get(Stat.Kills("straw_dummy"));
        Check(kills >= 2 && f.State.Bank.Count(ItemIds.ScoutingReport) == 0 && f.State.Stats.Get(Stat.ReportsUsed) == 2, "a report per kill until gone: " + kills);
        f.StopAction();
        f.DevGive(ItemIds.ScoutingReport, 3);
        f.SetScoutingReports(false);
        Check(f.StartCombat("straw_dummy", out why), "fight again: " + why);
        f.Tick(30);
        Check(f.State.Bank.Count(ItemIds.ScoutingReport) == 3, "switched off: kept");
        var saved = SaveSerializer.FromJson(SaveSerializer.ToJson(f.State));
        Check(saved.ScoutingReportsOff && !SaveSerializer.FromJson(SaveSerializer.ToJson(GameState.CreateNew("q", "T", T0))).ScoutingReportsOff, "the switch is saved; on by default");

        // A report's extra roll skips cargo (other skills' materials): the straw dummy's bark comes once a kill, its coins twice.
        var straw = content.Monster("straw_dummy");
        Check(straw.Drops.Exists(d => d.ItemId == "bark_basic" && d.Cargo) && straw.Drops.Exists(d => d.ItemId == ItemIds.Coins && !d.Cargo), "bark is cargo, coins aren't");
        var r = new Game(content, GameState.CreateNew("p", "T", T0), new FixedRng { Value = 0 });
        r.DevGive(ItemIds.ScoutingReport, 2);
        double lootBark = 0, lootCoins = 0;
        r.MonsterKilled += id =>
        {
            foreach (var st in ((CombatAction)r.CurrentAction).LastLoot)
            {
                if (st.ItemId == "bark_basic") lootBark += st.Count;
                if (st.ItemId == ItemIds.Coins) lootCoins += st.Count;
            }
        };
        Check(r.StartCombat("straw_dummy", out why), "fight with reports: " + why);
        r.Tick(30);
        double rk = r.State.Stats.Get(Stat.Kills("straw_dummy"));
        var bark = straw.Drops.Find(d => d.ItemId == "bark_basic");
        var coin = straw.Drops.Find(d => d.ItemId == ItemIds.Coins);
        Check(rk >= 3 && lootBark == rk * bark.Min && lootCoins == (rk + 2) * coin.Min,
            "reports roll the coins again, not the bark: " + rk + " kills, " + lootBark + " bark, " + lootCoins + " coins");
    }
}

static partial class Tests
{
    /// <summary>The tile queue: a line of tiles worked in order across lands; then auto explore decides.</summary>
    static void CartographyQueue()
    {
        var g = NewGame();
        var grass = content.Node(Cartography.SkillId, "survey_grassland");
        int a = g.SurveyTarget(grass);
        // A second grassland tile next to the first (reached only once the first is charted), then a line into
        // another land: the queue follows it whatever the land.
        int b = Cartography.NoTile;
        foreach (int n in WorldMap.Neighbours(a))
            if (WorldMap.At(n) == 'G' && !Cartography.InReach(content, g.State, n)) { b = n; break; }
        if (b == Cartography.NoTile) foreach (int n in WorldMap.Neighbours(a)) if (WorldMap.At(n) == 'G' && n != a) { b = n; break; }
        Check(b != Cartography.NoTile, "a grassland tile next to the first");
        string why;
        Check(g.QueueTile(a, out why) && g.QueueTile(b, out why), "queue two tiles: " + why);
        Check(!g.QueueTile(a, out why) && why.Contains("queue"), "a tile goes in once");
        Check(!g.QueueTile(WorldMap.Home(9, 11), out why), "town isn't queued");
        Check(!g.QueueTile(WorldMap.Home(0, 0), out why), "nor the sea");
        Check(g.MapQueueHead() == a, "the head is the first queued");
        Check(g.StartMapQueue(out why) && g.SurveyTarget(grass) == a, "start the queue: " + why);
        // Auto explore off: with tiles queued, charting goes on along the queue anyway.
        for (int i = 0; i < Cartography.SurveysToChart(content, a); i++) OneAction(g, grass);
        Check(Cartography.Charted(g.State, a) && g.CurrentAction != null && g.SurveyTarget(grass) == b, "goes on to the next queued tile");
        Check(g.State.MapQueue.Count == 1 && g.State.MapQueue[0] == b, "done tiles drop off");
        // Saved with the map.
        var back = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        Check(back.MapQueue.Count == 1 && back.MapQueue[0] == b, "queue saved");
        var old = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State).Replace("\"queue\"", "\"_gone\""));
        Check(old.MapQueue.Count == 0, "an older save has an empty queue");
        // Queue empty, auto explore off: charting the last tile stops.
        for (int i = 0; i < Cartography.SurveysToChart(content, b); i++) OneAction(g, grass);
        Check(Cartography.Charted(g.State, b) && g.State.MapQueue.Count == 0 && g.CurrentAction == null, "queue done, auto explore off: stop");

        // Another land: the queue switches node.
        var h = NewGame();
        h.State.Skill(Cartography.SkillId).Xp = XpTable.XpForLevel(99);
        int g1 = Cartography.NoTile, other = Cartography.NoTile;
        foreach (int t in WorldMap.TilesOf('G'))
        {
            if (!Cartography.InReach(content, h.State, t)) continue;
            foreach (int n in WorldMap.Neighbours(t))
            {
                if (!WorldMap.Chartable(n) || WorldMap.At(n) == 'G' || Cartography.Charted(h.State, n)) continue;
                var on = Cartography.NodeFor(content, WorldMap.At(n));
                if (on == null || on.Survey.NeedsSkill != null || h.CanStartSkill(Cartography.SkillId, on.Id) != null && Cartography.InReach(content, h.State, n)) continue;
                g1 = t; other = n; break;
            }
            if (g1 != Cartography.NoTile) break;
        }
        Check(g1 != Cartography.NoTile, "a grassland tile in reach with other land next to it");
        Check(h.QueueTile(g1, out why) && h.QueueTile(other, out why), "queue across lands: " + why);
        Check(h.StartMapQueue(out why), "start: " + why);
        for (int i = 0; i < Cartography.SurveysToChart(content, g1); i++) OneAction(h, grass);
        var sa = h.CurrentAction as SkillAction;
        var otherNode = Cartography.NodeFor(content, WorldMap.At(other));
        Check(Cartography.Charted(h.State, g1) && sa != null && sa.Node == otherNode && h.SurveyTarget(otherNode) == other,
            "switched to " + otherNode.Id + " for the next queued tile");
        h.UnqueueTile(other);
        Check(h.State.MapQueue.Count == 0, "unqueue");
        // A queued tile out of reach blocks with a reason.
        var k = NewGame();
        Check(k.QueueTile(WorldMap.Home(5, 1), out why) && !k.StartMapQueue(out why) && why.Contains("out of reach"), "out of reach blocks: " + why);
        k.ClearMapQueue();
        Check(k.State.MapQueue.Count == 0, "clear");
    }
}

static partial class Tests
{
    /// <summary>The map points at a tile to click until one is clicked, across sessions, then never again.</summary>
    static void CartographyMapHint()
    {
        var g = NewGame();
        var grass = content.Node(Cartography.SkillId, "survey_grassland");
        int t = g.MapHintTile();
        Check(t == g.SurveyTarget(grass) && Cartography.InReach(content, g.State, t), "a new player: the first land's next tile");
        // Surveying without a click on the map (the action queue, say) doesn't end it: it moves on with the survey.
        string why;
        Check(g.StartSkill(Cartography.SkillId, grass.Id, out why), "start grassland: " + why);
        for (int i = Cartography.SurveysNeeded(content, g.State, t); i > 0; i--) OneAction(g, grass);
        Check(Cartography.Charted(g.State, t) && g.MapHintTile() != t && Cartography.InReach(content, g.State, g.MapHintTile()), "charted: another tile in reach");
        var back = new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(g.State)));
        Check(back.MapHintTile() == g.MapHintTile(), "not clicked yet: still there next session");
        back.MapTileClicked();
        Check(back.MapHintTile() == Cartography.NoTile, "clicked: gone");
        back = new Game(content, SaveSerializer.FromJson(SaveSerializer.ToJson(back.State)));
        Check(back.MapHintTile() == Cartography.NoTile, "and never back");
    }

    static void CartographySpyglass()
    {
        var g = NewGame();
        var s = g.State;
        string why;
        Check(content.Upgrade("cartography_tool_bronze") == null && HeldTools.For(content, Cartography.SkillId).Count == 5, "Cartography's spyglass is gear: five tiers, no tool upgrades");
        Check(!g.BuyHeldTool("spyglass_bronze", out why) && why.Contains("level 10"), "needs its level: " + why);
        s.Skill(Cartography.SkillId).Xp = XpTable.XpForLevel(45);
        Check(!g.BuyHeldTool("spyglass_bronze", out why) && why.StartsWith("Need"), "needs coins: " + why);
        s.Bank.Add(ItemIds.Coins, 100000);
        Check(!g.BuyHeldTool("spyglass_bronze", out why) && why.Contains("Bronze Bar"), "and bars: " + why);
        s.Bank.Add("bar_bronze", 25);
        s.Bank.Add("bar_steel", 100);
        double before = g.Boosts(Cartography.SkillId).SpeedMultiplier;
        Check(g.BuyHeldTool("spyglass_bronze", out why), "buy bronze: " + why);
        Check(s.Bank.Count("bar_bronze") == 0 && s.Bank.Count(ItemIds.Coins) == 100000 - 500, "coins and bars spent");
        Check(g.GearSetItem(Cartography.SkillId, HeldTools.Slot) == "spyglass_bronze" && s.Bank.Count("spyglass_bronze") == 0, "it goes straight into the Cartography gear set");
        Check(!g.BuyHeldTool("spyglass_bronze", out why) && why.Contains("already"), "one each: " + why);
        // Its speed and survey cut count while you wear the Cartography set, i.e. while surveying.
        var grass = content.Node(Cartography.SkillId, "survey_grassland");
        Check(g.StartSkill(Cartography.SkillId, grass.Id, out why), "start: " + why);
        var b = g.Boosts(Cartography.SkillId);
        Check(Math.Abs(b.SpeedMultiplier - before * 1.1) < 1e-9 && b.ToolMaterial == "bronze", "bronze: +10% speed, its metal in the scene");
        int t = g.SurveyTarget(grass);
        Check(Cartography.SurveysNeeded(content, s, t) == (int)Math.Round(Cartography.SurveysToChart(content, t) * 0.97), "bronze: 3% fewer surveys a tile");
        double withSteel = b.With(content.Item("spyglass_steel")).OwnSpeed;
        Check(g.BuyHeldTool("spyglass_steel", out why) && Gear.Worn(s, EquipSlot.Weapon) == "spyglass_steel" && s.Bank.Count("spyglass_bronze") == 1,
            "a better one goes on; the old one to the bank: " + why);
        b = g.Boosts(Cartography.SkillId);
        Check(Math.Abs(b.SpeedMultiplier - before * 1.3) < 1e-9 && b.HeldTool.Id == "spyglass_steel", "steel alone: +30%, no stacking");
        Check(Math.Abs(b.OwnSpeed - withSteel) < 1e-9, "the shop's \"with it\" for a spyglass is what wearing it gives");
        Check(Cartography.SurveysNeeded(content, s, t) == (int)Math.Round(Cartography.SurveysToChart(content, t) * 0.91), "steel: 9% fewer");
        // A tile charts at the lower count.
        for (int i = 0; i < Cartography.SurveysNeeded(content, s, t); i++) OneAction(g, grass);
        Check(Cartography.Charted(s, t), "charted after the spyglass's count");
        // Only in the Cartography set: no other set takes it, and it does nothing for another skill.
        Check(Outfits.WrongSet(content, "spyglass_bronze", "woodcutting") != null && Outfits.WrongSet(content, "spyglass_bronze", SkillIds.Melee) != null, "Cartography's set only");
        Check(g.Boosts("woodcutting").HeldTool == null, "no other skill's speed");
        Check(g.BestFor(EquipSlot.Weapon) == null || g.BestFor(EquipSlot.Weapon).HeldTool == null, "Equip best leaves it alone");
        Check(Completion.Sources(content, "spyglass_iron").Count > 0, "the shop is its source");
    }

    static void CartographyShopUpgrades()
    {
        var g = NewGame();
        var s = g.State;
        s.Skill(Cartography.SkillId).Xp = XpTable.XpForLevel(30);
        s.Bank.Add(ItemIds.Coins, 1000000);
        string why;
        // Signal Flags: points of interest need 8% fewer surveys a level; tiles don't.
        var barn = content.Poi("poi_old_barn");
        int full = Cartography.PoiSurveysNeeded(content, s, barn);
        Check(full == Cartography.PoiSurveys(content, barn), "no flags: a site's full count");
        Check(g.Buy("cartography_flags", out why) && g.Buy("cartography_flags", out why), "two levels of flags: " + why);
        Check(Cartography.PoiSurveysNeeded(content, s, barn) == (int)Math.Round(full * 0.84), "-16% on a site");
        Check(Cartography.SurveysNeeded(content, s, barn.Tile) == full, "tiles unchanged");
        // Drafting Table and Fixative Ink: the Map table's Surplus and Thrift; surveys get neither.
        var draw = content.Node(Cartography.SkillId, "draw_treasure_map");
        var grass = content.Node(Cartography.SkillId, "survey_grassland");
        double extra = g.ExtraChance(draw), keep = g.KeepChance(draw), survey = g.ExtraChance(grass);
        Check(g.Buy("cartography_surplus", out why) && g.Buy("cartography_thrift", out why), "table and ink: " + why);
        Check(Math.Abs(g.ExtraChance(draw) - extra - 0.025) < 1e-9, "the table: +2.5% double draws");
        Check(Math.Abs(g.KeepChance(draw) - keep - 0.02) < 1e-9, "the ink: +2% keep");
        Check(g.ExtraChance(grass) == survey && g.KeepChance(grass) == 0, "surveys aren't helped");
        Check(content.Upgrade("cartography_surplus").Name == "Drafting Table" && UpgradeDef.SharedArt(content.Upgrade("cartography_thrift")) == "fixative_ink", "their own names and art");
    }
}
