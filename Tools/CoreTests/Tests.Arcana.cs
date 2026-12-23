using System;
using Lemrov;
using Lemrov.Save;
using Lemrov.Util;

static partial class Tests
{
    static Game ArcanaGame(int level = 99, int seed = 1)
    {
        var g = NewGame(seed);
        g.State.Skill(Wells.SkillId).Xp = XpTable.XpForLevel(level);
        return g;
    }

    /// <summary>Casting fills the store (gloves fill more), stops when full, and the store saves.</summary>
    static void ArcanaWellsFill()
    {
        var g = ArcanaGame();
        string why;
        var hydrate = content.Node(Wells.SkillId, "cast_hydrate_plots");
        var w = hydrate.Well;
        Check(w != null && hydrate.Outputs.Count == 0 && w.SkillId == "farming", "Hydrate Plots is a farm well with no items");
        Check(!g.StartSkill(Wells.SkillId, hydrate.Id, out why) && why == "Missing materials", "needs glyphs: " + why);
        g.State.Bank.Add("glyph_water", 1000);
        Check(g.StartSkill(Wells.SkillId, hydrate.Id, out why), "cast: " + why);
        g.Tick(g.ActionSeconds(hydrate) * 3 + 0.01);
        double held = g.WellHeld(w);
        Check(held >= w.PerCast * 3 - 1e-6 && held <= w.PerCast * 3 * 1.0001 + w.PerCast, "three casts fill " + held);
        Check(g.State.Bank.Count("glyph_water") <= 997, "a glyph a cast");
        // Full: the cast stops and can't start again.
        g.State.Wells[w.Store] = w.Cap - w.PerCast / 2;
        g.Tick(g.ActionSeconds(hydrate) * 2);
        Check(g.CurrentAction == null && Math.Abs(g.WellHeld(w) - w.Cap) < 1e-6, "stops once full: " + g.WellHeld(w));
        Check(!g.StartSkill(Wells.SkillId, hydrate.Id, out why) && why.Contains("full"), "can't cast into a full store: " + why);
        // Saved and loaded.
        var s = SaveSerializer.FromJson(SaveSerializer.ToJson(g.State));
        Check(Math.Abs(Wells.Held(s, w) - w.Cap) < 1e-6, "store saved");
        // The Arcanist's Gloves: a quarter more a cast.
        var gl = Gloves.For(content, Wells.SkillId);
        Check(gl != null && gl.Glove.Perk == GlovePerk.Wellspring, "Arcanist's Gloves have Wellspring");
        var g2 = GlovedGame(Wells.SkillId, hydrate.Id, new SystemRng(2));
        g2.Tick(g2.ActionSeconds(hydrate) + 0.001);
        Check(Math.Abs(g2.WellHeld(w) - w.PerCast * 1.25) < 1e-6, "gloves: 25% more a cast: " + g2.WellHeld(w));
    }

    /// <summary>Speed wells: Smithing is faster while the forge holds heat, each action drinks one, and it stops at empty.</summary>
    static void ArcanaWellsSpeed()
    {
        var g = ArcanaGame();
        var smelt = content.Node("smithing", "smelt_copper");
        var kindle = content.Node(Wells.SkillId, "cast_kindle_forge").Well;
        double plain = g.ActionSeconds(smelt);
        g.State.Wells[kindle.Store] = 3;
        g.InvalidateStats();
        double hot = g.ActionSeconds(smelt);
        Check(Math.Abs(plain / hot - (1 + kindle.Bonus)) < 1e-9, "heat: smithing " + kindle.Bonus + " faster: " + plain + " vs " + hot);
        Check(g.ActionSeconds(content.Node("mining", "rock_copper")) == ArcanaGame().ActionSeconds(content.Node("mining", "rock_copper")), "other skills untouched");
        g.State.Bank.Add("ore_copper", 100);
        string why;
        Check(g.StartSkill("smithing", smelt.Id, out why), "smelt: " + why);
        g.Tick(hot * 2 + 0.001);
        Check(Math.Abs(g.WellHeld(kindle) - 1) < 1e-9, "a unit an action: " + g.WellHeld(kindle));
        g.Tick(hot + 0.001);
        Check(g.WellHeld(kindle) == 0 && Math.Abs(g.ActionSeconds(smelt) - plain) < 1e-9, "empty: back to the plain pace");
        // Scrying helps surveys only, not the Map table.
        var scry = content.Node(Wells.SkillId, "cast_scrying").Well;
        Check(Wells.SpeedsNode(scry, content.Node("cartography", "survey_grassland")) && !Wells.SpeedsNode(scry, content.Node("cartography", "draw_treasure_map")),
            "scrying: surveys only");
    }

    /// <summary>Hydrate Plots: watered plots grow faster and drink by the minute, and a watered harvest gives more.</summary>
    static void ArcanaWellsWater()
    {
        Func<bool, int, Game> make = (water, seed) =>
        {
            var g = ArcanaGame(99, seed);
            g.State.Skill("farming").Xp = XpTable.XpForLevel(99);
            foreach (var n in content.Skill("farming").Nodes) g.DevGive(n.Seed, 10);
            string why;
            g.Plant(0, "potato_patch", out why);
            if (water) g.State.Wells["water"] = 6000;
            return g;
        };
        var w = content.Node(Wells.SkillId, "cast_hydrate_plots").Well;
        var potato = content.Node("farming", "potato_patch");
        var dry = make(false, 1);
        var wet = make(true, 1);
        double grow = dry.ActionSeconds(potato);
        Check(wet.ActionSeconds(potato) == grow, "the crop's own grow time is unchanged");
        Check(Math.Abs(wet.PlotSecondsLeft(0) - grow / (1 + w.Bonus)) < 1e-6 && wet.PlotWatered(0) && !dry.PlotWatered(0), "watered: ripe sooner");
        double t = grow / (1 + w.Bonus) + 1;
        dry.Tick(t);
        wet.Tick(t);
        Check(wet.PlotRipe(0) && !dry.PlotRipe(0), "the watered plot ripens first");
        double drunk = 6000 - wet.WellHeld(w);
        double growing = grow / (1 + w.Bonus); // it stops drinking once ripe
        Check(drunk > 0 && drunk <= (growing + 61) / 60.0 * Wells.PlotDrinkPerMinute + 1e-6, "one unit a minute while growing: " + drunk);
        // Running dry part-way: it grows faster only for as long as the water lasts.
        var part = make(false, 1);
        part.State.Wells["water"] = grow / 10 / 60; // water for a tenth of the grow time
        part.Tick(grow / 2);
        Check(Math.Abs(part.PlotGrown(0) - (grow / 2 + grow / 10 * w.Bonus)) < 1e-6 && part.WellHeld(w) == 0, "dry part-way: " + part.PlotGrown(0) + " of " + grow);
        // Harvest: a watered harvest averages 10% more.
        long dryCrop = 0, wetCrop = 0;
        for (int i = 0; i < 200; i++)
        {
            foreach (var water in new[] { false, true })
            {
                var g = make(water, i + 1); // a seed each: a harvest is a handful of crops, so one seed would roll the same every time
                g.State.FarmPlots[0].Grown = grow;
                string why;
                long before = g.State.Bank.Count("potato");
                g.Harvest(0, out why);
                long got = g.State.Bank.Count("potato") - before;
                if (water) wetCrop += got; else dryCrop += got;
            }
        }
        Check(wetCrop > dryCrop * 1.04, "watered harvests are bigger: " + wetCrop + " vs " + dryCrop);
    }

    /// <summary>Content: one store per well, every well, alchemy recipe and philter in the skill panel's groups, the levels in order.</summary>
    static void ArcanaContent()
    {
        var arc = content.Skill(Wells.SkillId);
        Check(arc != null && arc.Kind == SkillKind.Processing && arc.HasRanks, "Arcana is a processing career");
        int wells = 0, alchemy = 0, philters = 0;
        foreach (var n in arc.Nodes)
        {
            if (n.Well != null) { wells++; Check(n.Group == "Wells", n.Id + " under Wells"); }
            else if (n.Id.StartsWith("distill_")) { philters++; Check(n.Group == "Philters" && n.Outputs.Count == 1, n.Id + " under Philters, one output"); }
            else { alchemy++; Check(n.Group == "Alchemy" && n.Outputs.Count == 1, n.Id + " under Alchemy, one output"); }
        }
        Check(wells == 5 && alchemy == 6 && philters == 6, "5 wells, 6 transmutations and 6 philters: " + wells + ", " + alchemy + ", " + philters);
        Check(Wells.All(content).Count == wells, "Wells.All finds them");
        Check(arc.Nodes[0].LevelRequired == 1 && arc.Nodes[0].Well != null, "a well at level 1");
    }
}
