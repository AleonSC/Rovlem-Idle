using System;
using System.Collections.Generic;
using System.Linq;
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
        Check(hunter != null && hunter.Nodes.Count == 20 && hunter.Kind == SkillKind.Gathering, "20 beasts to gather from");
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
        Check(string.Join(",", lands.ToArray()) == "Meadow,Woods,Marsh,Highlands,Frostwild,Riftlands", "six lands: " + string.Join(",", lands.ToArray()));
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

    static void RareFinds()
    {
        var want = new[] { new { B = "beast_deer", I = "crowned_antler", H = 3 }, new { B = "beast_wolf", I = "dire_pelt", H = 3 }, new { B = "beast_bear", I = "great_claw", H = 3 },
            new { B = "beast_leopard", I = "ghost_pelt", H = 3 }, new { B = "beast_sabrecat", I = "sabre_tooth", H = 4 }, new { B = "beast_stag", I = "moonlit_antler", H = 5 } };
        int rares = 0;
        foreach (var n in content.Skill(Bait.SkillId).Nodes)
        {
            var w = Array.Find(want, x => x.B == n.Id);
            Check(n.RareFind == (w != null ? w.I : null), n.Id + "'s rare find: " + n.RareFind);
            if (w == null) continue;
            rares++;
            var d = n.Outputs[n.Outputs.Count - 1];
            double hours = n.ActionSeconds / d.Chance / 3600;
            Check(d.ItemId == w.I && d.Min == 1 && d.Max == 1 && Math.Abs(hours - w.H) < 0.02, n.Id + ": one about every " + w.H + "h: " + hours);
            var page = Lines(new Wiki(content), WikiKind.Node, n.Id, NewGame());
            Check(page.Contains("Rare find") && page.Contains(content.ItemName(w.I) + "  ·  about 1 in " + Math.Round(1 / d.Chance) + " catches"), n.Id + "'s wiki page: " + page);
            Check(Math.Abs(Gloves.Likelier(n.Outputs, 0.25)[n.Outputs.Count - 1].Chance - d.Chance * 1.25) < 1e-12, "keen gloves: 25% more often");
        }
        Check(rares == 6, "six beasts have one");
        // It really drops: the last roll of a catch, at its chance.
        var luck = new FixedRng { Value = 1 / 541.0 };
        var g = new Game(content, GameState.CreateNew("p", "T", T0), luck);
        g.DevSetLevel(Bait.SkillId, 60);
        string why;
        Check(g.StartSkill(Bait.SkillId, "beast_deer", out why), "hunt: " + why);
        g.Tick(g.CrewSeconds(content.Node(Bait.SkillId, "beast_deer")) * 1.001);
        Check(g.State.Bank.Count("crowned_antler") > 0, "a lucky catch");
        luck.Value = 1 / 539.0;
        long had = g.State.Bank.Count("crowned_antler"), caught = Caught(g, "beast_deer");
        g.Tick(g.CrewSeconds(content.Node(Bait.SkillId, "beast_deer")) * 1.001);
        Check(Caught(g, "beast_deer") > caught && g.State.Bank.Count("crowned_antler") == had, "just missed");
    }

    static readonly string[] HunterPieces = { "harefoot_boots", "foxtail_cape", "boartusk_gloves", "mirecroc_boots", "ramhorn_gloves", "golden_mantle", "frostpaw_boots", "sabreclaw_gloves", "whitestag_cloak" };

    /// <summary>A fighter at 99 with a sword, one piece on (null: none), fighting this monster.</summary>
    static Game PieceGame(string piece, string monster, IRng rng = null, string weapon = "iron_sword", string stance = null)
    {
        var g = new Game(content, GameState.CreateNew("p", "T", T0), rng ?? new SystemRng(7));
        g.DevOpenAllAreas();
        foreach (var id in new[] { SkillIds.Melee, SkillIds.Ranged, SkillIds.Magic, SkillIds.Hitpoints }) g.DevSetLevel(id, 99);
        string why;
        g.State.Bank.Add(weapon, 1);
        Check(g.Equip(weapon, out why), "hold " + weapon + ": " + why);
        if (piece != null)
        {
            g.State.Bank.Add(piece, 1);
            Check(g.Equip(piece, out why), "wear " + piece + ": " + why);
        }
        if (stance != null) Check(g.SetStance(CombatStyle.Of(content, g.State), stance) == null, "stance " + stance);
        if (monster != null) Check(g.StartCombat(monster, out why), "fight: " + why);
        return g;
    }

    static void HunterGearPieces()
    {
        int found = 0;
        foreach (var it in content.ItemList)
        {
            if (it.Equip == null || it.Equip.Effect == GearEffect.None) continue;
            found++;
            Check(Array.IndexOf(HunterPieces, it.Id) >= 0, it.Id + " is one of the nine");
            var e = it.Equip;
            Check(Gear.Score(e) == 0 && e.SkillId == null, it.Id + ": no stats, any style");
            string says = GearEffects.Describe(e.Effect, e.EffectValue);
            Check(says.Length > 0 && Gear.Describe(e) == says && Gear.Perk(e) == says, it.Id + " says what it does: " + Gear.Describe(e));
            var tip = Lines(new Wiki(content), WikiKind.Item, it.Id, NewGame());
            Check(tip.Contains(says), it.Id + "'s wiki page says so: " + tip);
            var r = content.Node("crafting", "craft_" + it.Id);
            Check(r != null && r.LevelRequired > e.Level && r.LevelRequired <= e.Level + 10, it.Id + ": made a few levels above where it's worn: " + r.LevelRequired);
            // Mostly the hunting: half an hour to three hours of catches at base speed, whichever beast is quickest for each.
            double hours = 0;
            foreach (var i in r.Inputs)
            {
                double best = 0;
                foreach (var b in content.Skill(Bait.SkillId).Nodes)
                    foreach (var d in b.Outputs)
                        if (d.ItemId == i.ItemId && b.RareFind != i.ItemId) best = Math.Max(best, d.Chance * (d.Min + d.Max) / 2 * 3600 / b.ActionSeconds);
                if (best > 0) hours += i.Count / best;
            }
            Check(hours >= 0.4 && hours <= 5, it.Id + ": " + hours.ToString("0.0") + "h of hunting");
        }
        Check(found == HunterPieces.Length, "nine pieces: " + found);

        // Equip best: an empty slot takes the highest level you can wear; a piece you picked only makes way for more of the same.
        var g = PieceGame(null, null);
        g.State.Bank.Add("foxtail_cape", 1);
        g.State.Bank.Add("whitestag_cloak", 1);
        Check(g.BestFor(EquipSlot.Cape).Id == "whitestag_cloak", "empty: the highest level");
        g.Equip("foxtail_cape");
        Check(g.BestFor(EquipSlot.Cape).Id == "foxtail_cape", "your pick stays");
        g.State.Bank.Add("golden_mantle", 1);
        Check(g.BestFor(EquipSlot.Cape).Id == "golden_mantle", "but more double loot beats some");
        // Gloves and boots of an armour set fill an empty slot, but an effect you picked stays.
        g.State.Bank.Add("frostpaw_boots", 1);
        g.State.Bank.Add("astralite_boots", 1);
        Check(g.BestFor(EquipSlot.Boots).Id == "astralite_boots", "empty: the set's boots, for their defence");
        g.Equip("frostpaw_boots");
        Check(g.BestFor(EquipSlot.Boots).Id == "frostpaw_boots", "your Frostpaw Boots stay");
        // They go in every combat set, and need the level in any one style.
        var low = NewGame();
        low.State.Bank.Add("harefoot_boots", 1);
        string why;
        Check(!low.Equip("harefoot_boots", out why) && why.Contains("level 10"), "too low: " + why);
        low.DevSetLevel(SkillIds.Magic, 10);
        Check(low.Equip("harefoot_boots", out why), "any style's level does: " + why);
    }

    static void GearEffectsInFights()
    {
        var none = PieceGame(null, null);
        var chicken = content.Monster("chicken");
        var foe = content.Monster("stone_golem");
        Func<string, Game> with = p => PieceGame(p, null);

        // Harefoot: one second less between monsters, live and in the forecast.
        var hare = with("harefoot_boots");
        Check(CombatFormulas.RespawnSeconds(content, none.State) == 2 && CombatFormulas.RespawnSeconds(content, hare.State) == 1, "a second sooner");
        Check(Math.Abs(CombatFormulas.SecondsPerKill(content, none.State, chicken) - CombatFormulas.SecondsPerKill(content, hare.State, chicken) - 1) < 1e-9, "the forecast knows");
        foreach (var p in new[] { null, "harefoot_boots" })
        {
            var g = PieceGame(p, "chicken");
            var ca = (CombatAction)g.CurrentAction;
            while (ca.MonsterAlive) g.Tick(0.05);
            double t = 0;
            while (!ca.MonsterAlive) { g.Tick(0.05); t += 0.05; }
            Check(Math.Abs(t - (p == null ? 2 : 1)) < 0.11, (p ?? "nothing") + ": the next came after " + t + "s");
            Check(ca.Respawn01 == 1, "alive");
        }
        // Put on during the wait, it cuts what is left.
        var late = PieceGame(null, "chicken");
        late.State.Bank.Add("harefoot_boots", 1);
        var la = (CombatAction)late.CurrentAction;
        while (la.MonsterAlive) late.Tick(0.05);
        late.Equip("harefoot_boots");
        late.Tick(1.01);
        Check(la.MonsterAlive, "no longer than the boots' wait");

        // Capes: more double loot, counted.
        Check(Math.Abs(CombatFormulas.DoubleLootChance(content, with("foxtail_cape").State, SkillIds.Melee) - 0.03) < 1e-9
            && Math.Abs(CombatFormulas.DoubleLootChance(content, with("golden_mantle").State, SkillIds.Melee) - 0.08) < 1e-9, "3% and 8% double loot");
        var loot = PieceGame("golden_mantle", "chicken");
        loot.Tick(6 * 3600);
        double kills = loot.State.Stats.Get(Stat.Kills("chicken")), twice = loot.State.Stats.Get(Stat.DoubleLoot);
        Check(kills > 2000 && Math.Abs(twice / kills - 0.08) < 0.02, "about 8% of kills: " + twice + " of " + kills);

        // Boar-Tusk: only the first hit on each monster, half as much again.
        var plainHits = new List<int>();
        var tuskHits = new List<int>();
        foreach (var p in new[] { null, "boartusk_gloves" })
        {
            var g = PieceGame(p, foe.Id, new FixedRng { Value = 0.3 });
            var into = p == null ? plainHits : tuskHits;
            g.CombatHit += h => { if (h.ByPlayer && h.Hit && !h.Bleed) into.Add(h.Damage); };
            for (int i = 0; i < 400 && into.Count < 3; i++) g.Tick(0.1);
        }
        Check(plainHits.Count >= 3 && tuskHits.Count >= 3 && tuskHits[0] == (int)Math.Round(plainHits[0] * 1.5) && tuskHits[1] == plainHits[1] && tuskHits[2] == plainHits[2],
            "the first only: " + string.Join(",", tuskHits.ConvertAll(x => x.ToString()).ToArray()) + " for " + string.Join(",", plainHits.ConvertAll(x => x.ToString()).ToArray()));
        Check(CombatFormulas.SecondsPerKill(content, with("boartusk_gloves").State, foe) <= CombatFormulas.SecondsPerKill(content, none.State, foe), "the forecast knows");

        // Mirecroc: 4% less damage, on top of Hardy's share; Ramhorn: 2% critical chance.
        Check(Math.Abs(PlayerHealth.DamageTaken(content, with("mirecroc_boots").State) - 0.96) < 1e-9 && Math.Abs(PlayerHealth.DamageTakenSteady(content, with("mirecroc_boots").State) - 0.96) < 1e-9, "4% less");
        Check(Math.Abs(CombatFormulas.CritChance(content, with("ramhorn_gloves").State) - CombatFormulas.CritChance(content, none.State) - 0.02) < 1e-9, "2% crits");

        // Frostpaw: slower monsters, but not in Cautious, where you wait for them.
        var frost = with("frostpaw_boots");
        Check(Math.Abs(CombatFormulas.MonsterAttackSeconds(content, frost.State, foe) - foe.AttackSeconds * 1.06) < 1e-9, "6% slower");
        Check(CombatFormulas.DamageTakenPerKill(content, frost.State, foe) < CombatFormulas.DamageTakenPerKill(content, none.State, foe), "so it hurts you less");
        var wary = PieceGame("frostpaw_boots", null, null, "iron_sword", "cautious");
        Check(CombatFormulas.MonsterAttackSeconds(content, wary.State, foe) == foe.AttackSeconds && CombatFormulas.AttackSecondsVs(content, wary.State, foe) == foe.AttackSeconds, "Cautious: as ever");
        var sniper = PieceGame("frostpaw_boots", null, null, "bow_maple", "sniper");
        Check(Math.Abs(CombatFormulas.MonsterAttackSeconds(content, sniper.State, foe) - foe.AttackSeconds * 1.3 * 1.06) < 1e-9, "with Sniper shot: both");
        Check(Math.Abs(((CombatAction)PieceGame("frostpaw_boots", foe.Id).CurrentAction).MonsterAttackSeconds - foe.AttackSeconds * 1.06) < 1e-9, "in the fight too");

        // Sabreclaw: 5% more, bled out, with any weapon; it adds to barbed arrows.
        var claw = PieceGame("sabreclaw_gloves", foe.Id);
        double hits = 0, bled = 0;
        claw.CombatHit += h => { if (!h.ByPlayer) return; if (h.Bleed) bled += h.Damage; else hits += h.Damage; };
        for (int i = 0; i < 6000; i++) { claw.State.PlayerHp = 900; claw.Tick(0.1); }
        Check(hits > 1000 && bled / hits > 0.03 && bled / hits <= 0.05, "about 5% more: " + bled + " on " + hits);
        var barbed = PieceGame("sabreclaw_gloves", null, null, "bow_maple");
        barbed.State.Bank.Add("arrow_barbed_yew", 10);
        Check(Math.Abs(CombatLoadout.Of(content, barbed.State).Bleed - 0.09) < 1e-9, "4% + 5%");

        // White Stag: 2% of what you hit for comes back.
        var stag = PieceGame("whitestag_cloak", foe.Id);
        double dealt = 0;
        stag.CombatHit += h => { if (h.ByPlayer) dealt += h.Damage; };
        for (int i = 0; i < 3000; i++) { stag.State.PlayerHp = 500; stag.Tick(0.1); }
        Check(dealt > 1000 && Math.Abs(stag.State.Stats.Get(Stat.HpLeeched) / dealt - 0.02) < 0.001, "2% back: " + stag.State.Stats.Get(Stat.HpLeeched) + " of " + dealt);
        // Nothing worn, nothing given.
        foreach (GearEffect e in Enum.GetValues(typeof(GearEffect))) if (e != GearEffect.None) Check(GearEffects.Of(content, none.State, e) == 0, e + ": none without gear");
    }

    /// <summary>One long tick does what many small ones do, whatever you wear.</summary>
    static void GearEffectsAway()
    {
        // 607.3s, so no swing lands right on the end; the troll takes several hits, the chicken one. Your swing
        // and the troll's often land together: you strike first both ways.
        foreach (var p in HunterPieces)
            foreach (var foe in new[] { "chicken", "troll" })
            {
                Func<bool, string> run = big =>
                {
                    var g = PieceGame(p, foe, new SystemRng(11));
                    g.State.Bank.Add("salmon", 100000);
                    g.State.FoodItemId = "salmon";
                    if (big) g.Tick(607.3); else for (int i = 0; i < 6073; i++) g.Tick(0.1);
                    var st = g.State.Stats;
                    return st.Get(Stat.Kills(foe)) + " kills, " + st.Get(Stat.DamageDealt) + " dealt, " + st.Get(Stat.DamageTaken) + " taken, " + st.Get(Stat.DoubleLoot) + " doubled, "
                        + st.Get(Stat.HpLeeched).ToString("0.###") + " healed, " + Items(g) + " items";
                };
                string one = run(true), many = run(false);
                Check(one == many, p + " on a " + foe + ": away " + one + "; watched " + many);
            }
    }

    /// <summary>The sets: their style, a weapon of it, and the armour worn at the same level (head, body, legs).</summary>
    static readonly string[][] HunterSetsLike = {
        new[] { "bearhide", SkillIds.Melee, "iron_sword", "starsteel_helmet", "starsteel_platebody", "starsteel_platelegs" },
        new[] { "wolfpelt", SkillIds.Ranged, "bow_maple", "stonehide_coif", "stonehide_body", "stonehide_chaps" },
        new[] { "staghorn", SkillIds.Magic, "staff_maple", "mothsilk_hat", "mothsilk_robe_top", "mothsilk_robe_bottom" } };

    static ArmourSet SetOf(string id) { return content.ArmourSetList.Find(x => x.Id == id); }

    /// <summary>A fighter at 99 in this armour (three ids; null: none).</summary>
    static Game ArmourGame(string[] armour, string weapon, string monster = null, IRng rng = null)
    {
        var g = PieceGame(null, null, rng, weapon);
        string why;
        if (armour != null) foreach (var p in armour) { g.State.Bank.Add(p, 1); Check(g.Equip(p, out why), "wear " + p + ": " + why); }
        g.State.Bank.Add("arrow_iron", 1000000);
        foreach (var sp in content.SpellList) foreach (var i in sp.Glyphs) if (g.State.Bank.Count(i.ItemId) < 1000000) g.State.Bank.Add(i.ItemId, 1000000);
        if (monster != null) Check(g.StartCombat(monster, out why), "fight: " + why);
        return g;
    }

    static void HunterArmourSets()
    {
        Check(content.ArmourSetList.Count == HunterSetsLike.Length, "three sets");
        var rares = new HashSet<string>();
        foreach (var row in HunterSetsLike)
        {
            var set = SetOf(row[0]);
            double hours = 0;
            for (int i = 0; i < 3; i++)
            {
                var it = content.Item(set.Pieces[i]);
                var e = it.Equip;
                var like = content.Item(row[3 + i]).Equip;
                Check(e.Slot == like.Slot && e.Level == 60 && e.ArmourTier == 7 && e.SkillId == row[1] && e.Effect == GearEffect.None, it.Id + ": worn at 60, tier 7, " + row[1]);
                Check(e.Accuracy == like.Accuracy && e.Strength == like.Strength && e.Defence == like.Defence, it.Id + " has " + row[3 + i] + "'s stats: " + Gear.Describe(e));
                // Head, legs and body: one, two and three shares, and only the body waits on a rare find.
                var r = content.Node("crafting", "craft_" + it.Id);
                Check(r != null && r.LevelRequired > 60 && r.LevelRequired <= 70, it.Id + " is made at " + r.LevelRequired);
                int share = i == 0 ? 1 : i == 1 ? 3 : 2;
                foreach (var need in r.Inputs)
                {
                    if (need.Count == 1) { Check(i == 1 && rares.Add(need.ItemId) && content.SkillList.Exists(k => k.Nodes.Exists(n => n.RareFind == need.ItemId)), it.Id + " takes a rare find: " + need.ItemId); continue; }
                    Check(need.Count == share * content.Node("crafting", "craft_" + set.Pieces[0]).Inputs.Find(x => x.ItemId == need.ItemId).Count, it.Id + ": " + share + " shares of " + need.ItemId);
                    double best = 0;
                    foreach (var b in content.Skill(Bait.SkillId).Nodes)
                        foreach (var d in b.Outputs) if (d.ItemId == need.ItemId) best = Math.Max(best, d.Chance * (d.Min + d.Max) / 2 * 3600 / b.ActionSeconds);
                    hours += need.Count / best;
                }
                Check((i == 1) == (r.Inputs.Exists(x => x.Count == 1)), it.Id + ": only the body needs one");
                // It says what the set does wherever gear is described.
                Check(Gear.Describe(content, e).Contains(set.Describe()), it.Id + "'s hover: " + Gear.Describe(content, e));
                var page = Lines(new Wiki(content), WikiKind.Item, it.Id, NewGame());
                Check(page.Contains(set.Describe()) && page.Contains("0 of 3 worn"), it.Id + "'s wiki page: " + page);
            }
            if (Environment.GetEnvironmentVariable("LEMROV_SETS") != null) foreach (var p in set.Pieces) Console.WriteLine(p + " value " + content.Item(p).SellValue + " xp " + content.Node("crafting", "craft_" + p).Xp + " " + hours.ToString("0.00") + "h " + Gear.ItemLine(content, content.Item(p)));
            Check(hours > 1.5 && hours < 4, row[0] + ": " + hours.ToString("0.0") + "h of hunting, one material at a time");
            // Equip best: a set's piece over one with the same stats, never over a better one; and only for its own style.
            var g = PieceGame(null, null, null, row[2]);
            for (int i = 0; i < 3; i++) { g.State.Bank.Add(row[3 + i], 1); g.State.Bank.Add(set.Pieces[i], 1); }
            Check(g.EquipBest() == 3 && set.Worn(g.State) == 3, row[0] + ": equip best puts the set on");
            Check(g.EquipBest() == 0, "and leaves it on");
            Check(!Gear.Beats(content.Item(row[3]).Equip, content.Item(set.Pieces[0]).Equip, row[1]) && Gear.Beats(content.Item("astralite_helmet").Equip, content.Item(set.Pieces[0]).Equip, SkillIds.Melee), "stats come first");
        }
        Check(string.Join(",", rares.OrderBy(x => x).ToArray()) == "crowned_antler,dire_pelt,great_claw", "the three rare finds: " + string.Join(",", rares.ToArray()));
    }

    static void ArmourSetsInFights()
    {
        foreach (var row in HunterSetsLike)
        {
            var set = SetOf(row[0]);
            var like = new[] { row[3], row[4], row[5] };
            // Two of the three do nothing; the third brings the bonus; another style's weapon turns it off.
            var g = ArmourGame(like, row[2]);
            for (int i = 0; i < 3; i++)
            {
                Check(ArmourSet.Full(content, g.State) == null && GearEffects.Of(content, g.State, set.Effect) == 0, row[0] + ": nothing for " + i);
                g.State.Bank.Add(set.Pieces[i], 1);
                Check(g.Equip(set.Pieces[i]), "wear " + set.Pieces[i]);
                Check(set.Worn(g.State) == i + 1 && set.Describe(g.State).EndsWith("(" + (i + 1) + " of 3 worn)"), set.Describe(g.State));
            }
            Check(ArmourSet.Full(content, g.State) == set && GearEffects.Of(content, g.State, set.Effect) == set.EffectValue, row[0] + ": all three");
            foreach (GearEffect e in Enum.GetValues(typeof(GearEffect))) if (e != GearEffect.None && e != set.Effect) Check(GearEffects.Of(content, g.State, e) == 0, row[0] + ": no " + e);
            foreach (var other in HunterSetsLike)
            {
                if (other == row) continue;
                var off = ArmourGame(set.Pieces, row[2]);
                off.State.Equipment[EquipSlot.Weapon] = other[2];
                Check(GearEffects.Of(content, off.State, set.Effect) == 0, row[0] + " with " + other[2] + ": no bonus");
            }
        }
        Func<string, Game> full = id => { var row = Array.Find(HunterSetsLike, r => r[0] == id); return ArmourGame(SetOf(id).Pieces, row[2]); };
        Func<string, Game> plain = id => { var row = Array.Find(HunterSetsLike, r => r[0] == id); return ArmourGame(new[] { row[3], row[4], row[5] }, row[2]); };
        var foe = content.Monster("stone_golem");

        // Bearhide: 8% less, adding to Mirecroc's 4%, in the forecast too.
        var bear = full("bearhide");
        Check(Math.Abs(PlayerHealth.DamageTaken(content, bear.State) - 0.92) < 1e-9, "8% less");
        Check(CombatFormulas.DamageTakenPerKill(content, bear.State, foe) < CombatFormulas.DamageTakenPerKill(content, plain("bearhide").State, foe), "the forecast knows");
        bear.State.Bank.Add("mirecroc_boots", 1);
        bear.Equip("mirecroc_boots");
        Check(Math.Abs(PlayerHealth.DamageTaken(content, bear.State) - 0.88) < 1e-9, "12% with the boots");

        // Wolfpelt: 3 points more critical chance.
        Check(Math.Abs(CombatFormulas.CritChance(content, full("wolfpelt").State) - CombatFormulas.CritChance(content, plain("wolfpelt").State) - 0.03) < 1e-9, "3% crits");

        // Staghorn: 15% of casts are free, 35% with a yew horn staff's 20%.
        Check(Math.Abs(CombatLoadout.Of(content, full("staghorn").State).FreeAmmo - 0.15) < 1e-9 && CombatLoadout.Of(content, plain("staghorn").State).FreeAmmo == 0, "15% free");
        var horned = content.ItemList.Find(x => x.Equip != null && x.Equip.FreeAmmo > 0 && x.Equip.SkillId == SkillIds.Magic);
        var both = ArmourGame(SetOf("staghorn").Pieces, horned.Id);
        Check(Math.Abs(CombatLoadout.Of(content, both.State).FreeAmmo - 0.15 - horned.Equip.FreeAmmo) < 1e-9, "on top of a " + horned.Name);
        var cast = ArmourGame(SetOf("staghorn").Pieces, "staff_maple", foe.Id);
        int casts = 0;
        cast.CombatHit += h => { if (h.ByPlayer && !h.Bleed) casts++; };
        for (int i = 0; i < 12000; i++) { cast.State.PlayerHp = 900; cast.Tick(0.1); }
        double free = cast.State.Stats.Get(Stat.AmmoSaved);
        Check(casts > 300 && Math.Abs(free / casts - 0.15) < 0.04, "about 15% of casts: " + free + " of " + casts);
    }

    static void ArmourSetsAway()
    {
        foreach (var row in HunterSetsLike)
            foreach (var foe in new[] { "chicken", "troll" })
            {
                Func<bool, string> run = big =>
                {
                    var g = ArmourGame(SetOf(row[0]).Pieces, row[2], foe, new SystemRng(11));
                    g.State.Bank.Add("salmon", 100000);
                    g.State.FoodItemId = "salmon";
                    if (big) g.Tick(607.3); else for (int i = 0; i < 6073; i++) g.Tick(0.1);
                    var st = g.State.Stats;
                    return st.Get(Stat.Kills(foe)) + " kills, " + st.Get(Stat.DamageDealt) + " dealt, " + st.Get(Stat.DamageTaken) + " taken, " + st.Get(Stat.AmmoSaved) + " free, " + Items(g) + " items";
                };
                string one = run(true), many = run(false);
                Check(one == many, row[0] + " on a " + foe + ": away " + one + "; watched " + many);
            }
    }

    static long Items(Game g) { long n = 0; foreach (var i in g.State.Bank.Items) n += i.Count; return n; }

    static void DailiesSkipBigJobs()
    {
        // At every Crafting level, the daily Make goal is never hunting gear, horn weapons or a boat.
        var big = new HashSet<string>();
        foreach (var s in content.SkillList) foreach (var n in s.Nodes) foreach (var i in n.Inputs) if (i.Count >= GameRules.DailyMaxInput) big.Add(n.Outputs[0].ItemId);
        foreach (var p in HunterPieces) Check(big.Contains(p), p + " is a big job");
        foreach (var set in content.ArmourSetList) foreach (var p in set.Pieces) Check(big.Contains(p), p + " is a big job");
        int makes = 0;
        for (int lvl = 1; lvl <= 99; lvl++)
        {
            var g = NewGame();
            foreach (var id in new[] { "crafting", "fletching" }) g.DevSetLevel(id, lvl);
            for (int day = 0; day < 4; day++)
                foreach (var t in Dailies.Generate(g, day))
                    if (t.Kind == DailyKind.Make) { makes++; Check(!big.Contains(t.TargetId), "level " + lvl + " asks for " + t.Amount + " " + t.TargetId); }
        }
        Check(makes > 50, "Make goals are still asked for: " + makes);
        if (Environment.GetEnvironmentVariable("LEMROV_BIG_JOBS") != null) Console.WriteLine(string.Join(" ", new List<string>(big).ToArray()));
    }
}
