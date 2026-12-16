using System;
using System.Collections.Generic;
using Lemrov;
using Lemrov.Save;

// Style proficiency, abilities and rotations (Abilities.cs, Game.Abilities.cs, CombatAction).
static partial class Tests
{
    static void AbilitiesRules()
    {
        string why;
        var melee = content.AbilitiesFor(SkillIds.Melee);
        Check(melee.Count == 7, "Melee has 7 abilities: " + melee.Count);
        for (int i = 1; i < melee.Count; i++) Check(melee[i].Proficiency > melee[i - 1].Proficiency, "unlock levels rise: " + melee[i].Id);
        Check(content.AbilitiesFor(SkillIds.Ranged).Count == 7 && content.AbilitiesFor(SkillIds.Magic).Count == 7, "Ranged and Magic have 7 each");
        foreach (var a in melee) Check(a.Ammo == 0, a.Id + ": Melee uses no ammo");
        Check(Abilities.Slots(1) == 2 && Abilities.Slots(20) == 3 && Abilities.Slots(50) == 4 && Abilities.Slots(99) == 5, "slots 2, then 20, 50, 90");
        Check(Abilities.NextSlotLevel(34) == 50 && Abilities.NextSlotLevel(95) == 0, "next slot level");

        var g = NewGame();
        var st = g.State;
        Check(Abilities.Level(st, SkillIds.Melee) == 1, "proficiency starts at 1");
        Check(!g.SetAbilityOn("melee_heavy_strike", true, out why) && why.Contains("proficiency 5"), "locked: " + why);
        Check(!g.SetAbilityOn("nope", true, out why), "unknown ability refused");

        // Proficiency comes from landed melee hits and announces what it unlocks.
        var unlocked = new List<string>();
        g.StyleProficiencyLevelUp += (style, lvl, list) => { foreach (var a in list) unlocked.Add(a.Id); };
        st.Skill(SkillIds.Melee).Xp = XpTable.XpForLevel(40);
        st.Skill(SkillIds.Hitpoints).Xp = XpTable.XpForLevel(40);
        g.StartCombat("goblin", out why);
        OfflineProgress.Apply(g, 1800);
        Check(Abilities.ProficiencyXp(st, SkillIds.Melee) > 0 && Abilities.Level(st, SkillIds.Melee) >= 5, "fighting raises proficiency: " + Abilities.Level(st, SkillIds.Melee));
        Check(unlocked.Contains("melee_heavy_strike"), "Heavy Strike announced");
        Check(Abilities.Rotation(content, st, SkillIds.Melee).Count == 0, "nothing switches on by itself");
        g.StopAction();

        // Switching on, slots, order.
        st.StyleProficiency[SkillIds.Melee] = XpTable.XpForLevel(30);
        Check(g.SetAbilityOn("melee_heavy_strike", true, out why) && g.SetAbilityOn("melee_shield_bash", true, out why) && g.SetAbilityOn("melee_rend", true, out why), "three on: " + why);
        Check(!g.SetAbilityOn("melee_whirlwind", true, out why) && why.Contains("full") && why.Contains("50"), "rotation full at 3 slots: " + why);
        Check(g.MoveAbility("melee_rend", 0) && Abilities.Rotation(content, st, SkillIds.Melee)[0].Id == "melee_rend", "rend moved first");
        Check(g.SetAbilityOn("melee_shield_bash", false, out why) && g.SetAbilityOn("melee_whirlwind", true, out why), "off frees a slot");
        var order = Abilities.Rotation(content, st, SkillIds.Melee);
        Check(order.Count == 3 && order[0].Id == "melee_rend" && order[1].Id == "melee_heavy_strike" && order[2].Id == "melee_whirlwind", "order kept, new one last");
        Check(Abilities.DamageBonus(content, st, SkillIds.Melee, 2.4) > 0, "the rotation adds damage");

        // Drag and drop: swap within the rotation, replace from outside it, append into an empty open slot.
        Check(g.PlaceAbility("melee_whirlwind", 0, out why), "place: " + why);
        order = Abilities.Rotation(content, st, SkillIds.Melee);
        Check(order[0].Id == "melee_whirlwind" && order[2].Id == "melee_rend", "dropping on a full slot swaps");
        Check(g.PlaceAbility("melee_shield_bash", 1, out why) && !Abilities.IsOn(st, content.Ability("melee_heavy_strike")), "an outside ability takes the slot");
        Check(!g.PlaceAbility("melee_heavy_strike", 3, out why) && why.Contains("50"), "slot 4 shut below 50: " + why);
        Check(!g.PlaceAbility("melee_battle_cry", 0, out why) && why.Contains("80"), "a locked ability can't be placed: " + why);
        g.SetAbilityOn("melee_rend", false, out why);
        Check(g.PlaceAbility("melee_heavy_strike", 2, out why) && Abilities.Rotation(content, st, SkillIds.Melee)[2].Id == "melee_heavy_strike", "an empty slot appends");
        Check(g.PlaceAbility("melee_whirlwind", 2, out why) && Abilities.Rotation(content, st, SkillIds.Melee)[0].Id == "melee_heavy_strike", "a swap from first to last");
        g.SetAbilityOn("melee_heavy_strike", false, out why);
        g.PlaceAbility("melee_rend", 2, out why);
        order = Abilities.Rotation(content, st, SkillIds.Melee);
        Check(order.Count == 3 && order[0].Id == "melee_shield_bash" && order[1].Id == "melee_whirlwind" && order[2].Id == "melee_rend", "rotation after drops");
        // Back to the order the save check below expects (rend, heavy strike, whirlwind).
        g.SetAbilityOn("melee_shield_bash", false, out why); g.SetAbilityOn("melee_whirlwind", false, out why);
        g.SetAbilityOn("melee_heavy_strike", true, out why); g.SetAbilityOn("melee_whirlwind", true, out why);

        // Saved; a stale id or a slot lost to lower proficiency (bad data) is ignored, not crashed on.
        st.Rotation[SkillIds.Melee].Add("melee_gone");
        var back = SaveSerializer.FromJson(SaveSerializer.ToJson(st));
        Check(Math.Abs(Abilities.ProficiencyXp(back, SkillIds.Melee) - Abilities.ProficiencyXp(st, SkillIds.Melee)) < 1e-6, "proficiency saved");
        Check(back.Rotation[SkillIds.Melee].Count == 4 && Abilities.Rotation(content, back, SkillIds.Melee).Count == 3, "rotation saved, stale id skipped");
        back.StyleProficiency[SkillIds.Melee] = 0;
        Check(Abilities.Rotation(content, back, SkillIds.Melee).Count == 0, "locked abilities don't fight");
    }

    static void AbilitiesInCombat()
    {
        string why;
        var g = NewGame(3);
        var st = g.State;
        foreach (var id in new[] { SkillIds.Melee, SkillIds.Hitpoints }) st.Skill(id).Xp = XpTable.XpForLevel(50);
        st.StyleProficiency[SkillIds.Melee] = XpTable.XpForLevel(99);
        st.Bank.Add("bronze_sword", 1);
        g.Equip("bronze_sword");
        foreach (var p in new[] { "steel_helmet", "steel_platebody", "steel_platelegs" }) { st.Bank.Add(p, 1); g.Equip(p); } // the troll's armour tier
        foreach (var id in new[] { "melee_heavy_strike", "melee_shield_bash", "melee_rend", "melee_riposte" }) Check(g.SetAbilityOn(id, true, out why), id + ": " + why);
        var uses = new Dictionary<string, int>();
        int bleeds = 0, stunned = 0;
        g.CombatHit += h =>
        {
            if (h.Bleed) bleeds++;
            if (h.Stunned) stunned++;
            if (h.ByPlayer && h.AbilityId != null && !h.Bleed) { int n; uses.TryGetValue(h.AbilityId, out n); uses[h.AbilityId] = n + 1; }
        };
        st.Bank.Add("moonray", 1000);
        g.SetFood("moonray");
        g.StartCombat("troll", out why);
        Check(why == null, "fight: " + why);
        OfflineProgress.Apply(g, 600);
        int heavy;
        uses.TryGetValue("melee_heavy_strike", out heavy);
        Check(heavy > 30 && heavy <= 600 / 8 + 1, "Heavy Strike fires once per 8s cooldown at most: " + heavy);
        Check(bleeds > 0 && stunned > 0 && st.Stats.Get(Stat.Stuns) == stunned, "Rend bleeds, Shield Bash stuns: " + bleeds + " / " + stunned);
        Check(uses.ContainsKey("melee_riposte"), "Riposte answers a miss");
        Check(st.Stats.Get(Stat.AbilitiesUsed) > heavy, "abilities counted");

        // A bow fights without Melee's rotation, and trains Ranged proficiency instead.
        var r = NewGame(3);
        r.State.StyleProficiency[SkillIds.Melee] = XpTable.XpForLevel(99);
        r.SetAbilityOn("melee_heavy_strike", true, out why);
        r.State.Bank.Add("bow_normal", 1);
        r.State.Bank.Add("arrow_wooden", 1000);
        r.Equip("bow_normal");
        bool any = false;
        r.CombatHit += h => { if (h.AbilityId != null) any = true; };
        r.StartCombat("chicken", out why);
        OfflineProgress.Apply(r, 120);
        Check(!any && Abilities.ProficiencyXp(r.State, SkillIds.Ranged) > 0 && Abilities.ProficiencyXp(r.State, SkillIds.Melee) == XpTable.XpForLevel(99),
            "only the style you fight with: its own rotation and proficiency");
    }

    /// <summary>A fight with a style's whole rotation on (99 proficiency), counting what each ability did.</summary>
    static Game AbilityFight(string style, string weapon, string ammo, string[] on, string monster, double seconds,
        Dictionary<string, int> uses, List<CombatHitInfo> hits)
    {
        string why;
        var g = NewGame(3);
        var st = g.State;
        st.Skill(style).Xp = XpTable.XpForLevel(50);
        st.Skill(SkillIds.Hitpoints).Xp = XpTable.XpForLevel(80); // no HP regen: enough HP that the troll never knocks you out
        st.StyleProficiency[style] = XpTable.XpForLevel(99);
        st.Bank.Add(weapon, 1);
        st.Bank.Add(ammo, 100000);
        // Only the test's ammo: arrows a kill drops (the troll's steel) would be fired first and could run out mid-volley.
        g.MonsterKilled += _ => { foreach (var a in g.Content.ArrowList) if (a.Id != ammo) st.Bank.TryRemove(a.Id, st.Bank.Count(a.Id)); };
        Check(g.Equip(weapon), "wear " + weapon);
        foreach (var id in on) Check(g.SetAbilityOn(id, true, out why), id + ": " + why);
        g.CombatHit += h =>
        {
            hits.Add(h);
            if (h.ByPlayer && h.AbilityId != null && !h.Bleed) { int n; uses.TryGetValue(h.AbilityId, out n); uses[h.AbilityId] = n + 1; }
        };
        st.Bank.Add("moonray", 1000);
        g.SetFood("moonray");
        Check(g.StartCombat(monster, out why), "fight: " + why);
        OfflineProgress.Apply(g, seconds);
        return g;
    }

    static int Uses(Dictionary<string, int> uses, string id) { int n; uses.TryGetValue(id, out n); return n; }

    static void RangedMagicAbilities()
    {
        // Ranged: Aimed Shot never misses, Hunter's Mark shoots nothing, Volley fires 3 arrows, Barrage speeds shots up.
        var uses = new Dictionary<string, int>();
        var hits = new List<CombatHitInfo>();
        var r = AbilityFight(SkillIds.Ranged, "bow_normal", "arrow_wooden",
            new[] { "ranged_barrage", "ranged_volley", "ranged_aimed_shot", "ranged_hunters_mark", "ranged_pinning_shot" }, "troll", 600, uses, hits);
        int aimedMiss = 0, marks = 0, volleys = 0, inVolley = 0;
        foreach (var h in hits)
        {
            // A volley is up to 3 hits in a row (fewer when the enemy dies part-way).
            if (h.ByPlayer && h.AbilityId == "ranged_volley") { if (inVolley == 0) volleys++; inVolley = (inVolley + 1) % 3; }
            else if (h.ByPlayer) inVolley = 0;
            if (h.AbilityId == "ranged_aimed_shot" && !h.Hit) aimedMiss++;
            if (h.Marked) { marks++; Check(h.Damage == 0, "a mark deals no damage"); }
        }
        Check(Uses(uses, "ranged_aimed_shot") > 5 && aimedMiss == 0, "Aimed Shot can't miss: " + Uses(uses, "ranged_aimed_shot") + " / " + aimedMiss);
        Check(marks > 0 && marks <= 600 / 30 + 1, "Hunter's Mark once per 30s at most: " + marks);
        Check(volleys > 0 && Uses(uses, "ranged_volley") <= 3 * volleys, "Volley: up to 3 hits a time: " + Uses(uses, "ranged_volley") + " / " + volleys);
        Check(Uses(uses, "ranged_barrage") > 0, "Barrage fires");
        double fired = r.State.Stats.Get(Stat.ArrowsFired), attacks = r.State.Stats.Get(Stat.SkillActions(SkillIds.Ranged));
        Check(fired == attacks - marks + 2 * volleys, "arrows: 1 an attack, Volley 3, the mark none: " + fired + " / " + attacks + " d" + r.State.Stats.Get(Stat.Deaths) + " m" + marks + " v" + volleys + " vu " + Uses(uses, "ranged_volley") + " kills " + r.State.Stats.Get(Stat.Kills("troll")) + " last " + string.Join(",", hits.GetRange(hits.Count - 6, 6).ConvertAll(h => (h.ByPlayer ? "P" : "M") + h.AbilityId)));

        // Barrage: the same time fits more attacks than without it.
        var plain = AbilityFight(SkillIds.Ranged, "bow_normal", "arrow_wooden", new string[0], "troll", 600, new Dictionary<string, int>(), new List<CombatHitInfo>());
        var fast = AbilityFight(SkillIds.Ranged, "bow_normal", "arrow_wooden", new[] { "ranged_barrage" }, "troll", 600, new Dictionary<string, int>(), new List<CombatHitInfo>());
        double a0 = plain.State.Stats.Get(Stat.SkillActions(SkillIds.Ranged)), a1 = fast.State.Stats.Get(Stat.SkillActions(SkillIds.Ranged));
        Check(a1 > a0 * 1.05, "Barrage adds attacks: " + a0 + " -> " + a1);

        // Magic: Ward absorbs hits, Ignite burns, Soul Siphon heals, Meteor and Arcane Bolt use more glyphs.
        uses = new Dictionary<string, int>();
        hits = new List<CombatHitInfo>();
        var m = AbilityFight(SkillIds.Magic, "staff_normal", "glyph_air",
            new[] { "magic_meteor", "magic_ward", "magic_ignite", "magic_soul_siphon", "magic_arcane_bolt" }, "troll", 600, uses, hits);
        int warded = 0, burns = 0;
        foreach (var h in hits) { if (h.Warded) warded++; if (h.Bleed) burns++; }
        Check(warded > 0 && m.State.Stats.Get(Stat.HitsWarded) == warded, "Ward absorbs hits: " + warded);
        Check(burns > 0, "Ignite burns");
        Check(Uses(uses, "magic_soul_siphon") > 0 && m.State.Stats.Get(Stat.HpLeeched) > 0, "Soul Siphon heals");
        double casts = m.State.Stats.Get(Stat.SpellsCast), mAttacks = m.State.Stats.Get(Stat.SkillActions(SkillIds.Magic));
        double extra = 3 * Uses(uses, "magic_meteor") + Uses(uses, "magic_arcane_bolt");
        Check(Uses(uses, "magic_meteor") > 0 && casts == mAttacks + extra, "Meteor 4 casts, Arcane Bolt 2: " + casts + " / " + mAttacks + " + " + extra);

        // Estimates count the new kinds.
        var st = m.State;
        Check(Abilities.SkipShare(content, st, SkillIds.Magic, 2.4, 3) > 0, "Ward counts as skipped hits");
        st.Rotation[SkillIds.Ranged] = new List<string> { "ranged_barrage", "ranged_aimed_shot" };
        st.StyleProficiency[SkillIds.Ranged] = XpTable.XpForLevel(99);
        Check(Abilities.DamageBonus(content, st, SkillIds.Ranged, 2.4) > 0, "Barrage and Aimed Shot add damage");
    }
}
