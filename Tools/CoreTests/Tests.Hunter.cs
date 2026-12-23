using System;
using System.Collections.Generic;
using System.IO;
using Lemrov;
using Lemrov.Save;
using Lemrov.Util;

static partial class Tests
{
    /// <summary>A Hunter at the beast's level with bait for it in the bank, catching it.</summary>
    static Game HuntGame(string beast, int bait, bool ticked, int seed = 1)
    {
        var g = NewGame(seed);
        var n = content.Node(Bait.SkillId, beast);
        g.State.Skill(Bait.SkillId).Xp = XpTable.XpForLevel(n.LevelRequired);
        g.InvalidateStats();
        if (bait > 0) g.State.Bank.Add(n.Bait, bait);
        if (ticked) Check(g.SetBait(beast, true), "tick " + beast);
        string why;
        Check(g.StartSkill(Bait.SkillId, beast, out why), "hunt " + beast + ": " + why);
        return g;
    }

    static long Caught(Game g, string beast) { return (long)g.State.Stats.Get(Stat.NodeActions(beast)); }

    static void HunterBeasts()
    {
        var hunter = content.Skill(Bait.SkillId);
        Check(hunter != null && hunter.Nodes.Count == 13 && hunter.Kind == SkillKind.Gathering, "13 beasts to gather from");
        var baits = new HashSet<string>();
        var lands = new List<string>();
        foreach (var n in hunter.Nodes)
        {
            Check(content.Item(n.Bait) != null, n.Id + " takes a bait");
            Check(baits.Add(n.Bait), n.Id + ": its own bait, not another beast's: " + n.Bait);
            if (!lands.Contains(n.Group)) lands.Add(n.Group);
            Check(Bait.Beasts(content, n.Bait).Contains(n), n.Bait + " knows its beast");
            // Feeding a beast what it drops itself would run for ever.
            foreach (var d in n.Outputs) Check(d.ItemId != n.Bait, n.Id + " doesn't drop its own bait");
        }
        Check(string.Join(",", lands.ToArray()) == "Meadow,Woods,Highlands,Marsh,Frostwild", "five lands: " + string.Join(",", lands.ToArray()));
        var levels = new List<int>();
        foreach (var n in hunter.Nodes) levels.Add(n.LevelRequired);
        levels.Sort();
        Check(levels[0] == 1 && levels[levels.Count - 1] == 99, "level 1 to 99");
        for (int i = 1; i < levels.Count; i++) Check(levels[i] - levels[i - 1] <= 20, "a new beast by level " + levels[i]);
    }

    static void BaitSpeed()
    {
        const string beast = "beast_hare";
        var off = HuntGame(beast, 10, false);
        var node = content.Node(Bait.SkillId, beast);
        double plain = off.ActionSeconds(node);
        Check(!off.BaitOn(node) && !off.Baited(node), "off by default");
        off.Tick(plain * 1.001);
        Check(Caught(off, beast) == 1 && off.State.Bank.Count(node.Bait) == 10 && off.BaitLeft(node) == 0, "unticked: normal time, no bait used");

        var on = HuntGame(beast, 10, true);
        Check(on.State.Bank.Count(node.Bait) == 9 && on.BaitLeft(node) == GameRules.BaitCatches, "one goes in the trap as the hunt starts");
        Check(Math.Abs(on.CrewSeconds(node) - plain * 0.8) < 1e-9, "20% less time: " + on.CrewSeconds(node) + " for " + plain);
        Check(Math.Abs(on.QueueSecondsPerAction(QueueEntry.Skill(Bait.SkillId, beast, 60)) - plain * 0.8) < 1e-9, "the queue's estimate knows");
        on.Tick(plain * 0.799);
        Check(Caught(on, beast) == 0, "not yet");
        on.Tick(plain * 0.002);
        Check(Caught(on, beast) == 1 && on.BaitLeft(node) == 4, "caught in 80% of the time, 4 catches left");
        on.Tick(on.CrewSeconds(node) * 4.01);
        Check(Caught(on, beast) == 5 && on.State.Bank.Count(node.Bait) == 8 && on.BaitLeft(node) == 5, "after 5 catches a second bait: " + Caught(on, beast) + ", " + on.State.Bank.Count(node.Bait));
        Check(on.State.Stats.Get(Stat.BaitUsed) == 2 && on.State.Stats.Get(Stat.BaitedCatches) == 5, "counted");

        // Unticked half way: the rest of the bait waits in the trap for when it's ticked again.
        on.Tick(on.CrewSeconds(node) * 1.01);
        int left = on.BaitLeft(node);
        on.SetBait(beast, false);
        Check(!on.Baited(node) && Math.Abs(on.CrewSeconds(node) - on.ActionSeconds(node)) < 1e-9, "unticked: normal time at once");
        on.Tick(on.ActionSeconds(node) * 3);
        Check(on.BaitLeft(node) == left && on.State.Bank.Count(node.Bait) == 8, "and nothing used");
        on.SetBait(beast, true);
        Check(on.BaitLeft(node) == left && on.State.Bank.Count(node.Bait) == 8, "ticked again: the same bait goes on");

        // Ticking while you hunt it sets one out at once; each beast has its own box.
        var mid = HuntGame(beast, 1, false);
        mid.SetBait("beast_fox", true);
        Check(mid.BaitLeft(node) == 0 && !mid.BaitOn(node), "another beast's box changes nothing here");
        mid.SetBait(beast, true);
        Check(mid.BaitLeft(node) == 5 && mid.State.Bank.Count(node.Bait) == 0, "ticked mid-hunt: set out now");
        Check(!mid.SetBait("tree_normal", true) && !mid.SetBait("no_such", true), "only beasts take bait");
    }

    static void BaitRunsOut()
    {
        const string beast = "beast_hare";
        var g = HuntGame(beast, 1, true);
        var node = content.Node(Bait.SkillId, beast);
        for (int i = 0; i < 5; i++) g.Tick(g.CrewSeconds(node) * 1.0001);
        Check(Caught(g, beast) == 5 && g.BaitLeft(node) == 0 && !g.Baited(node), "used up after 5");
        Check(g.BaitOn(node) && !g.IsIdle, "the box stays ticked and the hunt goes on");
        double plain = g.ActionSeconds(node);
        Check(Math.Abs(g.CrewSeconds(node) - plain) < 1e-9, "at the normal time");
        g.Tick(plain * 0.5);
        g.State.Bank.Add(node.Bait, 2);
        g.Tick(plain * 0.51);
        Check(Caught(g, beast) == 6 && g.BaitLeft(node) == 5 && g.State.Bank.Count(node.Bait) == 1, "more in the bank: the next catch has it");
    }

    static void BaitOfflineAndSaved()
    {
        const string beast = "beast_boar";
        var node = content.Node(Bait.SkillId, beast);
        Func<Game> make = () =>
        {
            var g = HuntGame(beast, 30, true, 11); // runs out part-way
            g.State.Bank.Add(ItemIds.Coins, 1000000000);
            g.State.Skill(Bait.SkillId).Xp = XpTable.XpForLevel(80);
            g.InvalidateStats();
            string why;
            Check(g.Buy("hunter_worker2", out why) && g.Buy("hunter_worker3", out why), "hire trappers: " + why);
            return g;
        };
        var big = make();
        var small = make();
        const double seconds = 6 * 3600;
        big.Tick(seconds);
        for (int i = 0; i < seconds; i++) small.Tick(1);
        Check(small.State.Bank.Count(node.Bait) == 0 && small.State.Stats.Get(Stat.BaitedCatches) == 150, "30 baits, 150 quicker catches: " + small.State.Stats.Get(Stat.BaitedCatches));
        // Proficiency levels re-read as they come, and both ways see them at the same catch.
        Check(Caught(big, beast) == Caught(small, beast), "same catches: " + Caught(big, beast) + " and " + Caught(small, beast));
        foreach (var d in node.Outputs)
            Check(big.State.Bank.Count(d.ItemId) == small.State.Bank.Count(d.ItemId), "same " + d.ItemId + ": " + big.State.Bank.Count(d.ItemId) + " and " + small.State.Bank.Count(d.ItemId));

        // Saved: the box and what is left on the bait.
        var a = HuntGame(beast, 3, true);
        a.SetBait("beast_fox", true);
        a.Tick(a.CrewSeconds(node) * 2.01);
        var st = SaveSerializer.FromJson(SaveSerializer.ToJson(a.State));
        var b = new Game(content, st, new SystemRng(1));
        Check(b.BaitOn(node) && b.BaitOn(content.Node(Bait.SkillId, "beast_fox")) && b.BaitLeft(node) == 3 && b.State.Bank.Count(node.Bait) == 2, "saved: ticked, 3 catches left: " + b.BaitLeft(node));
        Check(st.BaitOn.Count == 2, "only the ticked ones");
        // Junk in a save (a beast that's gone, too many catches) is dropped.
        st.BaitOn.Add("beast_gone");
        st.BaitLeft["beast_gone"] = 3;
        st.BaitLeft[beast] = 99;
        var c = new Game(content, st, new SystemRng(1));
        Check(st.BaitOn.Count == 2 && !st.BaitLeft.ContainsKey("beast_gone") && c.BaitLeft(node) == GameRules.BaitCatches, "a save's junk is dropped");
        // A save from before Hunter has every box off.
        Check(GameState.CreateNew("p", "T", T0).BaitOn.Count == 0, "a new game: all off");
    }

    static void BaitIsYours()
    {
        const string beast = "beast_hare";
        var node = content.Node(Bait.SkillId, beast);
        Func<bool, Game> crew = ticked =>
        {
            var g = HuntGame(beast, 1000, ticked, 5);
            g.State.Bank.Add(ItemIds.Coins, 1000000000);
            g.State.Skill(Bait.SkillId).Xp = XpTable.XpForLevel(60);
            g.InvalidateStats();
            string why;
            Check(g.Buy("hunter_worker2", out why), "hire a trapper: " + why);
            return g;
        };
        var plain = crew(false);
        var bait = crew(true);
        var pa = (SkillAction)plain.CurrentAction;
        var ba = (SkillAction)bait.CurrentAction;
        plain.Tick(0.01);
        bait.Tick(0.01);
        Check(pa.CrewSize == 2 && ba.CrewSize == 2, "you and a trapper");
        double youPlain = pa.MemberSecondsLeft(0) + 0.01, youBait = ba.MemberSecondsLeft(0) + 0.01;
        Check(Math.Abs(youBait / youPlain - 0.8) < 1e-9, "yours are quicker: " + youBait + " for " + youPlain);
        Check(Math.Abs(ba.MemberSecondsLeft(1) - pa.MemberSecondsLeft(1)) < 1e-9, "the trapper's aren't");
        // The crew's time adds up: rates of you and the trapper.
        double trapper = ba.MemberSecondsLeft(1) + 0.01, rate = 1 / youBait + 1 / trapper;
        Check(Math.Abs(1 / bait.CrewSeconds(node) - rate) < 1e-9, "the crew's time is both together");
        Check(Math.Abs(bait.XpShare(node) - 1 / youBait / rate) < 1e-9, "and your share of it");
        // Only your catches use bait.
        bait.Tick(3600);
        long yours = (long)bait.State.Stats.Get(Stat.BaitedCatches);
        Check(yours < Caught(bait, beast) && yours > Caught(bait, beast) / 2, "yours only: " + yours + " of " + Caught(bait, beast));

        // Pet and wish orb rolls run on the real time worked, so the seconds they saw match the clock, bait or not.
        var sum = new CountingRng();
        var solo = new Game(content, GameState.CreateNew("p", "T", T0), sum);
        solo.State.Bank.Add(node.Bait, 1000);
        solo.State.Skill(Bait.SkillId).Xp = XpTable.XpForLevel(10);
        solo.InvalidateStats();
        solo.SetBait(beast, true);
        string w;
        Check(solo.StartSkill(Bait.SkillId, beast, out w), "hunt: " + w);
        Check(Math.Abs(((SkillAction)solo.CurrentAction).Duration - solo.CrewSeconds(node)) < 1e-9, "the pet roll's time is the catch's own");
    }

    sealed class CountingRng : IRng
    {
        public double NextDouble() { return 0.999; }
        public int Range(int a, int b) { return a; }
    }

    static void HunterMaterialsAndGloves()
    {
        // Musk stands in for sage, thyme and lavender one for one in incense and potions, not teas.
        int musk = 0;
        foreach (var s in content.SkillList)
            foreach (var n in s.Nodes)
            {
                bool herb = n.Inputs.Count > 0 && (n.Inputs[0].ItemId == "sage" || n.Inputs[0].ItemId == "thyme" || n.Inputs[0].ItemId == "lavender");
                MaterialOption m = null;
                foreach (var o in n.Materials) if (o.ItemId == "musk") m = o;
                if (m != null) musk++;
                bool wants = herb && (s.Id == Devotion.SkillId || s.Id == "herblore");
                Check((m != null) == wants && (m == null || m.Yield == 1), n.Id + ": musk " + (wants ? "does for its herb" : "doesn't belong"));
            }
        Check(musk == 7, "7 recipes take musk: " + musk);
        var g = NewGame();
        g.DevSetLevel(Devotion.SkillId, 60);
        g.State.Bank.Add("musk", 2);
        foreach (var i in content.Node(Devotion.SkillId, "make_incense_sage").Inputs) if (i.ItemId != "sage") g.State.Bank.Add(i.ItemId, i.Count * 2);
        string why;
        g.SetMaterial(Devotion.SkillId, "make_incense_sage", "musk");
        Check(g.StartSkill(Devotion.SkillId, "make_incense_sage", out why), "incense from musk: " + why);
        g.Tick(3600);
        Check(g.State.Bank.Count("musk") == 0 && g.State.Bank.Count(content.Node(Devotion.SkillId, "make_incense_sage").Outputs[0].ItemId) >= 2, "2 musk, 2 lots");

        // Fur makes three cloth where cotton makes one.
        var cloth = content.Node("crafting", "craft_cloth");
        Check(cloth.Materials.Count == 2 && cloth.Materials[0].ItemId == "cotton" && cloth.Materials[1].ItemId == "fur" && cloth.Materials[1].Yield == 3, "fur makes 3 cloth");

        // Keen gloves: what only comes sometimes comes 25% more often; what always comes doesn't change.
        var deer = content.Node(Bait.SkillId, "beast_deer");
        var keen = Gloves.Likelier(deer.Outputs, 0.25);
        Check(keen.Count == deer.Outputs.Count && keen[0].Chance == 1 && Math.Abs(keen[1].Chance - 0.35 * 1.25) < 1e-9 && Math.Abs(deer.Outputs[1].Chance - 0.35) < 1e-9, "keen: " + keen[1].Chance);
        var gloves = content.Item("gloves_hunter");
        Check(gloves != null && gloves.Glove.Perk == GlovePerk.Keen && gloves.Glove.SkillId == Bait.SkillId, "Hunter's gloves are the keen ones");

        // Sell all keeps the bait of a ticked beast.
        var h = NewGame();
        Check(content.IsMaterial("cabbage") && content.IsMaterial("raw_salmon"), "bait counts as a material");
        Check(!h.IsBaitInUse("cabbage"), "not while the box is off");
        h.SetBait("beast_hare", true);
        Check(h.IsBaitInUse("cabbage") && !h.IsBaitInUse("egg"), "in use once ticked");
    }

    static void HornWeaponsSaveAmmo()
    {
        foreach (var t in new[] { new { Id = "horn", Lvl = 30, Free = 0.10 }, new { Id = "titanhorn", Lvl = 50, Free = 0.15 }, new { Id = "starhorn", Lvl = 70, Free = 0.20 } })
            foreach (var k in new[] { "bow_", "staff_" })
            {
                var it = content.Item(k + t.Id);
                Check(it != null && it.Equip.Slot == EquipSlot.Weapon && it.Equip.Level == t.Lvl && it.Equip.FreeAmmo == t.Free, k + t.Id + ": worn at " + t.Lvl);
                Check(Gear.Describe(it.Equip).Contains(k == "bow_" ? "of shots use no arrow" : "of casts use no glyphs"), "described: " + Gear.Describe(it.Equip));
            }
        // Counted over a long fight: about 10% of a horn bow's shots take no arrow.
        var g = NewGame(9);
        foreach (var id in new[] { SkillIds.Ranged, SkillIds.Hitpoints }) g.DevSetLevel(id, 60);
        g.State.Bank.Add("bow_horn", 1);
        g.State.Bank.Add("arrow_steel", 5000);
        Check(g.Equip("bow_horn"), "wear it");
        string why;
        Check(g.StartCombat("chicken", out why), "fight: " + why);
        g.Tick(3 * 3600);
        double fired = g.State.Stats.Get(Stat.ArrowsFired), saved = g.State.Stats.Get(Stat.AmmoSaved);
        Check(5000 - g.State.Bank.Count("arrow_steel") == (long)fired && fired > 1000, "arrows fired leave the bank: " + fired);
        Check(Math.Abs(saved / (saved + fired) - 0.10) < 0.03, "about 10% saved: " + saved + " of " + (saved + fired));
        // A wooden bow saves none.
        var w = NewGame(9);
        w.DevSetLevel(SkillIds.Ranged, 60);
        w.DevSetLevel(SkillIds.Hitpoints, 60);
        w.State.Bank.Add("bow_maple", 1);
        w.State.Bank.Add("arrow_steel", 5000);
        w.Equip("bow_maple");
        w.StartCombat("chicken", out why);
        w.Tick(3600);
        Check(w.State.Stats.Get(Stat.ArrowsFired) > 100 && w.State.Stats.Get(Stat.AmmoSaved) == 0, "wood saves none");
    }

    static void BarbedArrows()
    {
        foreach (var p in new[] { new[] { "arrow_barbed_yew", "arrow_starsteel" }, new[] { "arrow_barbed_ironwood", "arrow_ironwood" }, new[] { "arrow_barbed_elderwood", "arrow_elderwood" } })
        {
            var b = content.Item(p[0]).Arrow;
            var m = content.Item(p[1]).Arrow;
            Check(b.Level == m.Level && b.Accuracy == m.Accuracy && b.Bleed == 0.04 && m.Bleed == 0, p[0] + ": the metal arrow's level and aim, and it bleeds");
            Check(Math.Abs((double)b.MaxHit / m.MaxHit - 0.8) < 0.02, p[0] + ": about 20% softer: " + b.MaxHit + " for " + m.MaxHit);
            var rb = content.Node("fletching", "fletch_" + p[0]);
            var rm = content.Node("fletching", "fletch_" + p[1]);
            Check(rb.Xp == rm.Xp && rb.ActionSeconds == rm.ActionSeconds && rb.Outputs[0].Min == 10, p[0] + ": fletched as the metal one");
            Check(Arrows.Describe(b).Contains("bleeds for 4% more"), Arrows.Describe(b));
        }

        // Picking an arrow: the best by itself; your pick while you hold it; the best again when it runs out.
        var g = NewGame(3);
        var st = g.State;
        foreach (var id in new[] { SkillIds.Ranged, SkillIds.Hitpoints }) g.DevSetLevel(id, 60);
        st.Bank.Add("bow_maple", 1);
        g.Equip("bow_maple");
        st.Bank.Add("arrow_barbed_yew", 3);
        st.Bank.Add("arrow_starsteel", 500);
        st.Bank.Add("arrow_iron", 500);
        Check(st.ArrowId == null && Arrows.Firing(content, st).Id == "arrow_starsteel", "by itself the metal one: " + Arrows.Firing(content, st).Id);
        Check(g.SetArrow("arrow_barbed_yew") == null && Arrows.Firing(content, st).Id == "arrow_barbed_yew", "picked");
        Check(g.SetArrow("arrow_elderwood") != null && g.SetArrow("log_oak") != null && Arrows.Firing(content, st).Id == "arrow_barbed_yew", "not one above your level, nor a log");
        var again = SaveSerializer.FromJson(SaveSerializer.ToJson(st));
        Check(again.ArrowId == "arrow_barbed_yew", "saved");
        string why;
        Check(g.StartCombat("straw_dummy", out why), "fight: " + why);
        g.Tick(60);
        Check(st.Bank.Count("arrow_barbed_yew") == 0 && st.Bank.Count("arrow_starsteel") < 500 && !g.IsIdle, "3 fired, then the best");
        Check(st.ArrowId == "arrow_barbed_yew", "the pick waits for more");
        Check(g.SetArrow("arrow_iron") == null && Arrows.Firing(content, st).Id == "arrow_iron", "a cheap one, to save the good");
        g.SetArrow(null);
        Check(Arrows.Firing(content, st).Id == "arrow_starsteel", "back to the best");

        // The bleed adds 4% to what barbed arrows deal, and one long tick bleeds as many short ones do.
        Func<string, double, double> dealt = (arrow, step) =>
        {
            var x = NewGame(21);
            foreach (var id in new[] { SkillIds.Ranged, SkillIds.Hitpoints }) x.DevSetLevel(id, 60);
            x.State.Bank.Add("bow_maple", 1);
            x.Equip("bow_maple");
            x.State.Bank.Add(arrow, 100000);
            string w;
            Check(x.StartCombat("mountain_ogre", out w) || x.StartCombat("straw_dummy", out w), "fight: " + w);
            for (double t = 0; t < 7200; t += step) x.Tick(step);
            return x.State.Stats.Get(Stat.DamageDealt);
        };
        double big = dealt("arrow_barbed_yew", 7200), small = dealt("arrow_barbed_yew", 0.5);
        Check(big > 0 && Math.Abs(big / small - 1) < 0.02, "one long tick bleeds as many short ones: " + big + " and " + small);
        var ds = NewGame();
        foreach (var id in new[] { SkillIds.Ranged, SkillIds.Hitpoints }) ds.DevSetLevel(id, 60);
        ds.State.Bank.Add("bow_maple", 1);
        ds.Equip("bow_maple");
        ds.State.Bank.Add("arrow_barbed_yew", 100);
        double with = CombatFormulas.SecondsPerKill(content, ds.State, content.Monster("chicken"));
        content.Item("arrow_barbed_yew").Arrow.Bleed = 0;
        double without = CombatFormulas.SecondsPerKill(content, ds.State, content.Monster("chicken"));
        content.Item("arrow_barbed_yew").Arrow.Bleed = 0.04;
        Check(with <= without, "time per kill counts the bleed: " + with + " and " + without);
    }

    /// <summary>Every beast's art (Tools/ArtGen hunt_strip.py, hunt_poses.py, hunt_backdrops.py): its land behind the trap at every look, the
    /// hunter's motion, the job's five catches of 40 frames (20 to a row of 106 x 48 px, WorkScene.JobWide), and the land behind
    /// the cards, with its loop and blurs.</summary>
    static void HunterArt()
    {
        const string art = "Assets/Resources/Art/";
        var missing = new List<string>();
        Action<string> need = f => { if (!File.Exists(art + f)) missing.Add(f); };
        foreach (var clip in new[] { "player_hunt_strip", "player_hunt_strip_idle", "player_hunt", "worker2_hunt_strip" }) need("Anim/" + clip + ".png");
        foreach (var n in content.Skill(Bait.SkillId).Nodes)
        {
            string land = n.Group.ToLowerInvariant();
            foreach (var look in new[] { "night", "dawn", "day", "dusk" }) need("BackdropFx/farmstrip_hunt_" + land + "_living_" + look + ".txt");
            foreach (var clip in new[] { "idle", "job", "burst" }) need("Anim/" + n.Id + "_" + clip + ".png");
            foreach (var f in new[] { "HuntBackdrops/" + land, "HuntBackdropBlur/" + land, "LivingBackdrops/hunter_" + land + "_blur" }) need(f + ".png");
            need("BackdropFx/hunter_living_" + land + ".txt");
            string job = art + "Anim/" + n.Id + "_job.png";
            if (File.Exists(job)) Check(PngWidth(job) == 20 * 106, n.Id + ": its job sheet is 20 frames of 106 px wide");
        }
        Check(missing.Count == 0, "Hunter art missing: " + string.Join(", ", missing.ToArray()));
    }
}
