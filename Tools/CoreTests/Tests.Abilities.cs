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
        Check(content.AbilitiesFor(SkillIds.Ranged).Count == 0, "Ranged has none yet");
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

        // A bow fights without Melee's rotation.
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
        Check(!any && Abilities.ProficiencyXp(r.State, SkillIds.Ranged) == 0, "no abilities or proficiency for a style without them");
    }
}
