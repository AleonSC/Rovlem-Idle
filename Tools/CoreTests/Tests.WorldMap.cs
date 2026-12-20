using System;
using System.Collections.Generic;
using Lemrov;
using Lemrov.Save;
using Lemrov.Util;

static partial class Tests
{
    /// <summary>The 60x45 world: Homeland in the middle, levels that climb past it, fog, and old saves moved into it.</summary>
    static void WorldMapBig()
    {
        Check(WorldMap.Cols == 60 && WorldMap.Rows == 45, "the world is 60x45");
        Check(WorldMap.At(WorldMap.Home(9, 11)) == WorldMap.Town && WorldMap.InHome(WorldMap.Home(9, 11)), "town sits in Homeland");
        Check(WorldMap.HomeDistance(WorldMap.Tile(0, 0)) == 20 && WorldMap.HomeDistance(WorldMap.Home(0, 0)) == 0, "steps from Homeland's edge");
        // Land past Homeland can be walked to (the west and east joins) and needs more level the further out it is.
        int west = Cartography.NoTile;
        for (int c = WorldMap.HomeCol - 1; c >= 0 && west == Cartography.NoTile; c--)
            for (int r = 0; r < WorldMap.Rows; r++)
            {
                int t = WorldMap.Tile(c, r);
                if (WorldMap.Chartable(t) && WorldMap.Distance[t] != WorldMap.Unreachable && WorldMap.HomeDistance(t) == 3) { west = t; break; }
            }
        Check(west != Cartography.NoTile, "land past Homeland you can walk to");
        var node = Cartography.NodeFor(content, WorldMap.At(west));
        int lvl = Cartography.TileLevel(content, west);
        Check(lvl == Math.Max(node.LevelRequired, Cartography.OuterLevel + 3 * Cartography.LevelPerStep), "3 steps out: level " + lvl);
        Check(Cartography.SurveysToChart(content, west) >= Cartography.SurveysAt(lvl), "more surveys for higher land");
        foreach (int t in WorldMap.TilesOf('G'))
            if (WorldMap.InHome(t)) Check(Cartography.TileLevel(content, t) == 1, "Homeland's grassland stays level 1");

        // A tile past Homeland next to charted land: locked by its level, open once you have it.
        var g = NewGame();
        foreach (int n in WorldMap.Neighbours(west)) if (WorldMap.Chartable(n)) g.State.MapCharted.Add(n);
        g.State.Skill(Cartography.SkillId).Xp = XpTable.XpForLevel(lvl - 1);
        Check(!Cartography.InReach(content, g.State, west) && Cartography.TileLock(content, g.State, west) == "Needs Cartography level " + lvl, "a level short");
        g.State.Skill(Cartography.SkillId).Xp = XpTable.XpForLevel(lvl);
        Check(Cartography.InReach(content, g.State, west) && Cartography.TileLock(content, g.State, west) == null, "in reach at its level");

        // Fog: Homeland and what's within sight of charted land; the far corners are unknown.
        var fresh = NewGame();
        var v = Cartography.Revealed(fresh.State);
        Check(v[WorldMap.Home(0, 0)] && !v[WorldMap.Tile(0, 0)] && !v[WorldMap.Tile(59, 44)], "fog past Homeland at the start");
        int edge = WorldMap.Home(0, 7);
        fresh.State.MapCharted.Add(edge);
        v = Cartography.Revealed(fresh.State);
        Check(v[edge - Cartography.SightRange] && !v[edge - Cartography.SightRange - 1], "charting lifts the fog " + Cartography.SightRange + " tiles around");
    }

    /// <summary>Sailing charts the sea from Skipper: near waters by skiff, the deep sea by ship; reaching land is a landfall.</summary>
    static void WorldMapSea()
    {
        var sea = content.Node(Cartography.SeaSkillId, Cartography.SeaNodeId);
        Check(sea != null && sea.Survey != null && sea.Survey.Terrain == Cartography.SeaTerrain && sea.Rank == Ranks.Practitioner && sea.LevelRequired == 40,
            "Chart the Waters: a Skipper's node at Sailing 40");
        Check(Cartography.NodeFor(content, WorldMap.Sea) == sea && Cartography.NodeFor(content, WorldMap.Isles) == sea, "the sea's node");
        // Near water by Homeland's south coast.
        int coast = Cartography.NoTile, deep = Cartography.NoTile;
        foreach (int t in WorldMap.SeaTiles)
        {
            if (coast == Cartography.NoTile && WorldMap.InHome(t) && !WorldMap.DeepSea(t) && WorldMap.Row(t) == WorldMap.HomeRow + 13) coast = t;
            if (deep == Cartography.NoTile && WorldMap.DeepSea(t)) deep = t;
        }
        Check(coast != Cartography.NoTile && deep != Cartography.NoTile, "near and deep water");

        var g = NewGame();
        foreach (int n in WorldMap.Neighbours(coast)) if (WorldMap.Chartable(n)) g.State.MapCharted.Add(n);
        bool touchesLand = false;
        foreach (int n in WorldMap.Neighbours(coast)) if (Cartography.Charted(g.State, n)) touchesLand = true;
        Check(touchesLand, "the coast tile touches charted land");
        string why;
        Check(!g.StartSkill(Cartography.SeaSkillId, sea.Id, out why), "a deckhand can't chart the sea: " + why);
        g.DevSetLevel(Cartography.SeaSkillId, 40);
        g.State.Ranks[Cartography.SeaSkillId] = Ranks.Practitioner;
        Check(Cartography.InReach(content, g.State, coast), "Skipper: near water next to charted land is in reach");
        Check(g.SetSurveyTarget(sea.Id, coast) && g.SurveyTarget(sea) == coast, "aim the sea node at it");
        Check(!g.SetSurveyTarget(sea.Id, WorldMap.Home(9, 11)), "the sea node can't aim at land");
        Check(g.StartSkill(Cartography.SeaSkillId, sea.Id, out why), "set sail: " + why);
        var done = new List<ActionCompletedInfo>();
        g.ActionCompleted += i => done.Add(i);
        for (int i = 0; i < Cartography.SurveysToChart(content, coast); i++) OneAction(g, sea);
        Check(g.State.SeaCharted.Contains(coast) && !g.State.MapCharted.Contains(coast) && Cartography.Charted(g.State, coast), "charted sea is kept apart from land");
        Check(done.Count > 0 && done[done.Count - 1].Charted && done[0].SkillId == Cartography.SeaSkillId, "Sailing actions chart it");
        Check(g.State.Stats.Get(Stat.TilesCharted) == 0, "sea doesn't count as land charted");

        // The deep sea: a ship (Captain) and Sailing 60.
        var d = NewGame();
        foreach (int n in WorldMap.Neighbours(deep)) if (WorldMap.IsSea(n)) d.State.SeaCharted.Add(n);
        d.DevSetLevel(Cartography.SeaSkillId, 60);
        d.State.Ranks[Cartography.SeaSkillId] = Ranks.Practitioner;
        Check(!Cartography.InReach(content, d.State, deep) && Cartography.TileLock(content, d.State, deep).Contains("ship"), "deep sea needs a ship");
        d.State.Ranks[Cartography.SeaSkillId] = Ranks.Master;
        Check(Cartography.InReach(content, d.State, deep) && Cartography.TileLevel(content, deep) == Cartography.DeepSeaLevel, "a Captain sails it at 60");

        // Landfall: charting water next to land you can't walk to, that nothing charted touched before.
        int island = Cartography.NoTile, shore = Cartography.NoTile;
        foreach (int t in WorldMap.SeaTiles)
        {
            foreach (int n in WorldMap.Neighbours(t))
                if (WorldMap.Chartable(n) && WorldMap.Distance[n] == WorldMap.Unreachable && WorldMap.At(n) != 'Z') { island = n; shore = t; break; }
            if (island != Cartography.NoTile) break;
        }
        Check(island != Cartography.NoTile, "an island to find");
        var l = NewGame();
        Check(Cartography.Landfall(l.State, shore) == island, "first water beside it: a landfall");
        l.State.SeaCharted.Add(shore);
        Check(Cartography.NextToCharted(l.State, island), "the island touches charted sea");
        l.State.Skill(Cartography.SkillId).Xp = XpTable.XpForLevel(99);
        Check(Cartography.InReach(content, l.State, island), "Cartography can survey it now");
        int other = Cartography.NoTile;
        foreach (int n in WorldMap.Neighbours(island)) if (WorldMap.IsSea(n) && n != shore) other = n;
        if (other != Cartography.NoTile) Check(Cartography.Landfall(l.State, other) == Cartography.NoTile, "only the first sighting is a landfall");
    }

    /// <summary>v23 -> v24: tile numbers from the 20x15 map move to Homeland's place in the world.</summary>
    static void MigrateV23BigMap()
    {
        var st = GameState.CreateNew("old", "Old", T0);
        var d = Json.ParseObject(SaveSerializer.ToJson(st));
        d["version"] = 23L;
        int oldT = 11 * 20 + 8; // (8,11) on the old map: grassland by town
        d["map"] = new Dictionary<string, object> {
            { "charted", new List<object> { (long)oldT } },
            { "surveys", new Dictionary<string, object> { { (oldT - 1).ToString(), 5L } } },
            { "targets", new Dictionary<string, object> { { "survey_grassland", (long)(oldT - 20) } } },
            { "queue", new List<object> { (long)(oldT - 20), 9999L } },
            { "auto", true } };
        var s = SaveSerializer.FromJson(Json.Write(d));
        Check(s.MapCharted.Contains(WorldMap.Home(8, 11)) && s.MapCharted.Count == 1, "charted tile moved");
        Check(Cartography.Surveys(s, WorldMap.Home(7, 11)) == 5, "surveys moved");
        Check(s.SurveyTargets["survey_grassland"] == WorldMap.Home(8, 10), "target moved");
        Check(s.MapQueue.Count == 1 && s.MapQueue[0] == WorldMap.Home(8, 10), "queue moved (bad tiles dropped)");
        Check(s.MapAutoExplore && s.SeaCharted.Count == 0, "the rest kept");
        // Charted sea survives a save.
        var g = NewGame();
        g.State.SeaCharted.Add(WorldMap.Tile(0, 0));
        var back = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        Check(back.SeaCharted.Contains(WorldMap.Tile(0, 0)), "charted sea saved");
    }
}
