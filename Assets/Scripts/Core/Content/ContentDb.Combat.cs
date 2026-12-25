using System;
using System.Collections.Generic;
using Lemrov.Util;

namespace Lemrov
{
    // Combat skills, monsters, areas, spells and talent trees.
    public static partial class ContentDb
    {
        static void Combat(GameContent c)
        {
            // ---- Combat skills ----
            // Melee, Archery and Sorcery are the combat styles: the weapon you wear picks one (CombatStyle.cs).
            Skill(c, SkillIds.Melee, "Melee", SkillKind.Combat, "#c2483f", "#a3332b").HowTo = "Close-range combat style. Trains while you fight with a melee weapon (blades, clubs); raises your accuracy and max hit. Spend its skill points in its skill tree.";
            Skill(c, SkillIds.Ranged, "Archery", SkillKind.Combat, "#a8c24a", "#66791c").HowTo = "Bow combat style. Trains while you fight with a bow; every shot uses an arrow from Fletching (the best your Archery level allows). The Oddly-Shaped Bow needs none but hits weaker. Spend its skill points in its skill tree.";
            Skill(c, SkillIds.Magic, "Sorcery", SkillKind.Combat, "#6a6ae8", "#4a4ac4").HowTo = "Spell combat style. Trains while you fight with a staff; every attack casts your spell, using its glyphs from Inscription. The Stick You Found As A Kid needs no glyphs but hits weaker. Spend its skill points in its skill tree.";
            SkillTrees(c);
            MeleeAbilities(c);
            RangedAbilities(c);
            MagicAbilities(c);
            Skill(c, SkillIds.Questing, "Questing", SkillKind.Quest, "#d6b45a", "#8c6a1e").HowTo = "Trained only by quests. Each step you finish and each quest you complete gives Questing XP. A finished quest also adds to your Questing proficiency, more for longer, harder quests; it unlocks bonus Questing XP. Quests ask for levels in other skills, a combat level or an open area, not Questing.";
            Skill(c, SkillIds.Hitpoints, "Hitpoints", SkillKind.Combat, "#c9566b", "#a83a52").HowTo = "Your health. Trains in every fight, whatever the style; more levels mean more HP to survive tougher monsters.";

            Skill(c, SkillIds.Slayer, "Slayer", SkillKind.Combat, "#b5533c", "#8a3420").HowTo = "Trained by defeating what your poster wants: every such kill gives Slayer XP, whatever style you use, and a finished task pays Slayer bounty points for the Slayer page's shop. The next poster starts by itself, and a hunt started from the Slayer page follows it. Dungeon posters come at level " + GameRules.SlayerDungeonLevel + ", and higher levels let you face the dungeons' bosses.";

            EarlyMonsters(c);
            MidMonsters(c);
            LateMonsters(c);
            EndgameMonsters(c);
            CombatSupplies(c);
            CombatAreas(c);
            DungeonsContent(c);
        }

        /// <summary>
        /// Archery and Sorcery supplies from every fight, so the two ammo styles aren't fed only by Fletching and
        /// Inscription. Each monster drops arrows a Ranger of its level can fire plus a log or feathers to fletch more,
        /// and glyphs for the spells of its level plus bark, silverbark or cloth to make more glyphs and furnishings.
        /// Small stacks: a top-up, not a replacement for the skills, except a monster's signature material (CONTENT_RULES:
        /// one or two per monster at 50-75% of the skill that makes it; the CombatSideRates test checks).
        /// </summary>
        static void CombatSupplies(GameContent c)
        {
            var table = new[] {
                new { M = "chicken", R = new[] { new Drop("arrow_wooden", 2, 6, 0.12) }, G = new[] { new Drop("glyph_air", 3, 12, 0.15) } },
                new { M = "field_cow", R = new[] { new Drop("arrow_wooden", 3, 8, 0.12) }, G = new[] { new Drop("glyph_air", 6, 18, 0.15) } },
                new { M = "goblin", R = new[] { new Drop("arrow_bronze", 3, 6, 0.12) },
                      G = new[] { new Drop("glyph_air", 6, 15, 0.15), new Drop("glyph_water", 6, 12, 0.15) } },
                new { M = "bandit", R = new[] { new Drop("arrow_iron", 4, 10, 0.15), new Drop("log_oak", 1, 1, 0.20) },
                      G = new[] { new Drop("glyph_earth", 6, 18, 0.20), new Drop("cotton", 2, 5, 0.15) } },
                new { M = "wild_ox", R = new[] { new Drop("arrow_iron", 4, 10, 0.12) }, G = new[] { new Drop("glyph_earth", 6, 18, 0.15) } },
                new { M = "skeleton", R = new[] { new Drop("arrow_steel", 4, 10, 0.15), Drop.AsCargo("feather", 10, 30, 0.5746) },
                      G = new[] { new Drop("glyph_fire", 9, 24, 0.20), Drop.AsCargo("bark_birch", 1, 3, 0.2) } },
                new { M = "barrow_viper", R = new[] { new Drop("arrow_steel", 4, 10, 0.12) }, G = new[] { new Drop("glyph_fire", 9, 24, 0.15) } },
                new { M = "troll", R = new[] { new Drop("arrow_steel", 6, 14, 0.15) },
                      G = new[] { new Drop("glyph_dust", 8, 20, 0.15), new Drop("glyph_mud", 8, 20, 0.10) } },
                new { M = "giant_spider", R = new[] { new Drop("arrow_steel", 6, 14, 0.12) }, G = new[] { new Drop("glyph_dust", 8, 20, 0.12) } },
                new { M = "cave_hound", R = new[] { new Drop("arrow_steel", 4, 10, 0.12) }, G = new[] { new Drop("glyph_mud", 8, 20, 0.10) } },
                new { M = "troll_digger", R = new[] { new Drop("arrow_steel", 6, 14, 0.12) }, G = new[] { new Drop("glyph_dust", 8, 20, 0.15) } },
                new { M = "old_mossback", R = new[] { new Drop("arrow_duskite", 8, 16, 0.4) }, G = new[] { new Drop("glyph_mud", 24, 48, 0.4) } },
                new { M = "wyvern", R = new[] { new Drop("arrow_duskite", 5, 12, 0.15), Drop.AsCargo("log_maple", 6, 12, 0.355) },
                      G = new[] { new Drop("glyph_storm", 8, 24, 0.15), new Drop("cloth", 1, 3, 0.10) } },
                new { M = "snow_wolf", R = new[] { new Drop("arrow_duskite", 5, 12, 0.12) }, G = new[] { new Drop("glyph_storm", 8, 24, 0.12) } },
                new { M = "harpy", R = new[] { new Drop("arrow_duskite", 5, 12, 0.12) }, G = new[] { new Drop("glyph_storm", 8, 24, 0.15) } },
                new { M = "stone_golem", R = new[] { new Drop("arrow_duskite", 6, 14, 0.15) },
                      G = new[] { new Drop("glyph_magma", 8, 20, 0.12), Drop.AsCargo("bark_silver", 1, 3, 0.15) } },
                new { M = "gem_moth", R = new[] { new Drop("arrow_starsteel", 5, 12, 0.12) }, G = new[] { new Drop("glyph_magma", 8, 20, 0.15) } },
                new { M = "wraith", R = new[] { new Drop("arrow_starsteel", 5, 12, 0.15), Drop.AsCargo("log_yew", 2, 5, 0.2) },
                      G = new[] { new Drop("glyph_steam", 12, 24, 0.15), new Drop("cloth", 2, 4, 0.12) } },
                new { M = "will_o_wisp", R = new[] { new Drop("arrow_starsteel", 5, 12, 0.12) }, G = new[] { new Drop("glyph_smoke", 12, 24, 0.15) } },
                new { M = "frost_giant", R = new[] { new Drop("arrow_ironwood", 5, 12, 0.15), Drop.AsCargo("log_ironwood", 2, 5, 0.15), Drop.AsCargo("feather", 10, 25, 0.4) },
                      G = new[] { new Drop("glyph_void", 8, 20, 0.12), Drop.AsCargo("bark_silver", 2, 4, 0.15) } },
                new { M = "elder_drake", R = new[] { new Drop("arrow_elderwood", 5, 12, 0.15), new Drop("log_elderwood", 2, 4, 0.15) },
                      G = new[] { new Drop("glyph_soul", 8, 16, 0.10), new Drop("glyph_void", 12, 24, 0.12) } },
                new { M = "phoenix", R = new[] { new Drop("arrow_ironwood", 5, 12, 0.12) }, G = new[] { new Drop("glyph_soul", 8, 16, 0.10), new Drop("glyph_magma", 12, 24, 0.12) } },
                new { M = "rift_stalker", R = new[] { new Drop("arrow_elderwood", 8, 16, 0.20), Drop.AsCargo("log_elderwood", 6, 12, 0.535) },
                      G = new[] { new Drop("glyph_soul", 12, 24, 0.15), new Drop("cloth", 2, 5, 0.12) } },
                new { M = "astral_titan", R = new[] { new Drop("arrow_elderwood", 10, 20, 0.20) },
                      G = new[] { new Drop("glyph_soul", 16, 32, 0.18), new Drop("glyph_magma", 16, 32, 0.15), Drop.AsCargo("bark_silver", 3, 6, 0.2) } } };
            foreach (var t in table)
            {
                var m = c.Monster(t.M);
                m.Drops.AddRange(t.R);
                m.Drops.AddRange(t.G);
            }
        }

        /// <summary>
        /// Sorcery spells, one per glyph: what the Sorcery style attacks with (no spell, no attack). Each cast uses one glyph of its own element plus one
        /// supporting glyph (Air Bolt needs only air), and adds a flat max hit and accuracy bonus to your staff.
        /// </summary>
        static void MagicSpells(GameContent c)
        {
            TrainingSpell(c); // shop-only glyphs, below Air Bolt (ContentDb.Training.cs)
            foreach (var s in new[] {
                new { Id = "air_bolt", N = "Air Bolt", Lvl = 1, Max = 4, Acc = 4, Base = "", Own = "air" },
                new { Id = "water_bolt", N = "Water Bolt", Lvl = 8, Max = 6, Acc = 6, Base = "air", Own = "water" },
                new { Id = "earth_bolt", N = "Earth Bolt", Lvl = 15, Max = 8, Acc = 8, Base = "air", Own = "earth" },
                new { Id = "fire_bolt", N = "Fire Bolt", Lvl = 22, Max = 11, Acc = 10, Base = "air", Own = "fire" },
                new { Id = "dust_blast", N = "Dust Blast", Lvl = 35, Max = 15, Acc = 13, Base = "air", Own = "dust" },
                new { Id = "mud_blast", N = "Mud Blast", Lvl = 40, Max = 18, Acc = 15, Base = "earth", Own = "mud" },
                new { Id = "storm_blast", N = "Storm Blast", Lvl = 45, Max = 21, Acc = 17, Base = "air", Own = "storm" },
                new { Id = "smoke_blast", N = "Smoke Blast", Lvl = 50, Max = 24, Acc = 19, Base = "fire", Own = "smoke" },
                new { Id = "steam_blast", N = "Steam Blast", Lvl = 55, Max = 28, Acc = 21, Base = "water", Own = "steam" },
                new { Id = "magma_blast", N = "Magma Blast", Lvl = 65, Max = 34, Acc = 24, Base = "fire", Own = "magma" },
                new { Id = "void_wave", N = "Void Wave", Lvl = 75, Max = 42, Acc = 28, Base = "smoke", Own = "void" },
                new { Id = "soul_surge", N = "Soul Surge", Lvl = 90, Max = 56, Acc = 32, Base = "magma", Own = "soul" } })
            {
                var sp = c.AddSpell(new SpellDef { Id = s.Id, Name = s.N, Level = s.Lvl, MaxHit = s.Max, Accuracy = s.Acc });
                if (s.Base != "") sp.Glyphs.Add(new ItemStack("glyph_" + s.Base, 1));
                sp.Glyphs.Add(new ItemStack("glyph_" + s.Own, 1));
            }
        }

        /// <summary>
        /// The skill tree of each combat style: three branches (columns) of three talents. A talent needs 3 ranks in
        /// the one above it. One point every 3 levels (33 at 99) against 45 ranks, so a tree can't be filled.
        /// Side nodes hang beside a talent and need 3 ranks in it: Archery and Sorcery save ammo there (70%, so 90% with
        /// the best horn weapon), enough that making your own still fits 500 hours to 99 (GameRules.HoursTo99Max).
        /// Melee leans on staying alive, Archery on speed and accuracy, Sorcery on big hits.
        /// </summary>
        static void SkillTrees(GameContent c)
        {
            Tree(c, SkillIds.Melee,
                T("might", "Might", TalentEffect.MaxHit, 0.04), T("weapon_proficiency", "Weapon Proficiency", TalentEffect.Accuracy, 0.05), T("frenzy", "Frenzy", TalentEffect.Speed, 0.02),
                T("iron_skin", "Iron Skin", TalentEffect.Evasion, 0.06), T("bloodthirst", "Bloodthirst", TalentEffect.Lifesteal, 0.02), T("second_wind", "Second Wind", TalentEffect.FoodHeal, 0.05),
                T("veteran", "Veteran", TalentEffect.Xp, 0.02), T("plunder", "Plunder", TalentEffect.Loot, 0.03), T("brutality", "Brutality", TalentEffect.Crit, 0.02));
            Tree(c, SkillIds.Ranged,
                T("steady_aim", "Steady Aim", TalentEffect.Accuracy, 0.06), T("rapid_fire", "Rapid Fire", TalentEffect.Speed, 0.03), T("deadeye", "Deadeye", TalentEffect.Crit, 0.02),
                T("fleet_foot", "Fleet Foot", TalentEffect.Evasion, 0.05), T("field_dressing", "Field Dressing", TalentEffect.FoodHeal, 0.05), T("leeching_shots", "Leeching Shots", TalentEffect.Lifesteal, 0.015),
                T("marksman", "Marksman", TalentEffect.Xp, 0.02), T("scavenger", "Scavenger", TalentEffect.Loot, 0.03), T("piercing_shots", "Piercing Shots", TalentEffect.MaxHit, 0.03));
            SideNode(c, SkillIds.Ranged, "scavenger", 1, T("recover_arrows", "Recover Arrows", TalentEffect.FreeAmmo, 0.14));
            Tree(c, SkillIds.Magic,
                T("arcane_power", "Arcane Power", TalentEffect.MaxHit, 0.05), T("focus", "Focus", TalentEffect.Accuracy, 0.05), T("overload", "Overload", TalentEffect.Crit, 0.02),
                T("mana_shield", "Mana Shield", TalentEffect.Evasion, 0.05), T("drain_life", "Drain Life", TalentEffect.Lifesteal, 0.02), T("meditation", "Meditation", TalentEffect.FoodHeal, 0.05),
                T("scholar", "Scholar", TalentEffect.Xp, 0.02), T("transmute", "Transmute", TalentEffect.Loot, 0.03), T("quicken", "Quicken", TalentEffect.Speed, 0.02));
            SideNode(c, SkillIds.Magic, "transmute", 1, T("spare_glyphs", "Spare Glyphs", TalentEffect.FreeAmmo, 0.14));
            // Hitpoints' Survival tree: always on. Branches Endurance, Recovery and Grit (top to bottom in each).
            Tree(c, SkillIds.Hitpoints,
                T("thick_hide", "Thick Hide", TalentEffect.MaxHp, 0.03), T("hardy", "Hardy", TalentEffect.Toughness, 0.02), T("last_stand", "Last Stand", TalentEffect.LastStand, 0.06),
                T("steady_breath", "Steady Breath", TalentEffect.RestEat, 0.08), T("hearty_appetite", "Hearty Appetite", TalentEffect.FoodHeal, 0.06), T("light_eater", "Light Eater", TalentEffect.LightEater, 0.04),
                T("shake_it_off", "Shake It Off", TalentEffect.Knockout, 8), T("watchful", "Watchful", TalentEffect.AutoEat, 0.03), T("undying", "Undying", TalentEffect.Undying, 0.04));
        }

        /// <summary>
        /// Melee's abilities, unlocked by Melee proficiency (Abilities.cs). Ids are saved (rotations): don't rename.
        /// Each is balanced to add about 5-10% damage a minute in a rotation; together they reward building one.
        /// </summary>
        static void MeleeAbilities(GameContent c)
        {
            Ab(c, "heavy_strike", "Heavy Strike", AbilityKind.Strike, 5, 8, 2.0, "Hits for 200% of your max hit");
            Ab(c, "shield_bash", "Shield Bash", AbilityKind.Stun, 15, 15, 1, "Stuns: the enemy skips its next attack");
            Ab(c, "rend", "Rend", AbilityKind.Bleed, 25, 12, 0.4, "Bleeds for 40% of your max hit over 6s", 1, 6);
            Ab(c, "whirlwind", "Whirlwind", AbilityKind.Flurry, 30, 20, 0.7, "3 quick hits at 70% each", 3);
            Ab(c, "riposte", "Riposte", AbilityKind.Riposte, 45, 10, 1.5, "After you evade, strikes back at 150%");
            Ab(c, "execute", "Execute", AbilityKind.Execute, 60, 18, 3.0, "300% max hit on an enemy under 25% HP");
            Ab(c, "battle_cry", "Battle Cry", AbilityKind.BattleCry, 80, 40, 0.2, "+20% damage and accuracy for 10s", 1, 10);
        }

        /// <summary>Archery's abilities (precision and tempo). Ammo = arrows each fires. Ids are saved: don't rename.</summary>
        static void RangedAbilities(GameContent c)
        {
            string r = SkillIds.Ranged;
            Ab(c, r, "power_shot", "Power Shot", AbilityKind.Strike, 5, 8, 2.0, "Hits for 200% of your max hit");
            Ab(c, r, "pinning_shot", "Pinning Shot", AbilityKind.Stun, 15, 15, 1, "Pins it: the enemy skips its next attack");
            Ab(c, r, "volley", "Volley", AbilityKind.Flurry, 25, 20, 0.7, "3 arrows at 70% each, each rolled on its own", 3, 0, 3);
            Ab(c, r, "aimed_shot", "Aimed Shot", AbilityKind.SureHit, 30, 12, 1.5, "Can't miss, hits for 150%");
            Ab(c, r, "hunters_mark", "Hunter's Mark", AbilityKind.Mark, 45, 30, 0.2, "The enemy takes +20% damage from you for 10s", 1, 10, 0);
            Ab(c, r, "kill_shot", "Kill Shot", AbilityKind.Execute, 60, 18, 3.0, "300% max hit on an enemy under 25% HP");
            Ab(c, r, "barrage", "Barrage", AbilityKind.Haste, 80, 40, 0.5, "Your next 4 shots come 50% faster", 4);
        }

        /// <summary>Sorcery's abilities (burns, wards, healing). Ammo = casts of your picked spell's glyphs. Ids are saved.</summary>
        static void MagicAbilities(GameContent c)
        {
            string m = SkillIds.Magic;
            Ab(c, m, "arcane_bolt", "Arcane Bolt", AbilityKind.Strike, 5, 8, 2.0, "Casts your spell at 200%", 1, 0, 2);
            Ab(c, m, "frost_bind", "Frost Bind", AbilityKind.Stun, 15, 15, 1, "Freezes it: the enemy skips its next attack");
            Ab(c, m, "ignite", "Ignite", AbilityKind.Bleed, 25, 12, 0.5, "Burns for 50% of your max hit over 6s", 1, 6);
            Ab(c, m, "chain_lightning", "Chain Lightning", AbilityKind.Flurry, 30, 20, 0.7, "3 bolts at 70% each", 3, 0, 3);
            Ab(c, m, "ward", "Ward", AbilityKind.Shield, 45, 30, 1, "A ward absorbs the next 2 hits on you", 2);
            Ab(c, m, "soul_siphon", "Soul Siphon", AbilityKind.Drain, 60, 18, 1.5, "Hits for 150% and heals you half the damage");
            Ab(c, m, "meteor", "Meteor", AbilityKind.Strike, 80, 45, 4.0, "Hits for 400% of your max hit", 1, 0, 4);
        }

        static void Ab(GameContent c, string id, string name, AbilityKind kind, int prof, double cooldown, double power, string desc, int hits = 1, double duration = 0)
        {
            Ab(c, SkillIds.Melee, id, name, kind, prof, cooldown, power, desc, hits, duration, 0);
        }

        static void Ab(GameContent c, string style, string id, string name, AbilityKind kind, int prof, double cooldown, double power, string desc,
            int hits = 1, double duration = 0, int ammo = 1)
        {
            c.AddAbility(new AbilityDef { Id = style + "_" + id, Style = style, Name = name, Kind = kind, Proficiency = prof,
                Cooldown = cooldown, Power = power, Hits = hits, Duration = duration, Ammo = ammo, Description = desc });
        }
    }
}