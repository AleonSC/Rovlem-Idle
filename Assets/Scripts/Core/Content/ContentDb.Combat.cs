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
            Skill(c, SkillIds.Melee, "Melee", SkillKind.Combat, "#c2483f").HowTo = "Close-range combat style. Trains while you fight with a melee weapon (blades, clubs); raises your accuracy and max hit. Spend its skill points in its skill tree.";
            Skill(c, SkillIds.Ranged, "Archery", SkillKind.Combat, "#a8c24a").HowTo = "Bow combat style. Trains while you fight with a bow; every shot uses an arrow from Fletching (the best your Archery level allows). The Oddly-Shaped Bow needs none but hits weaker. Spend its skill points in its skill tree.";
            Skill(c, SkillIds.Magic, "Sorcery", SkillKind.Combat, "#6a6ae8").HowTo = "Spell combat style. Trains while you fight with a staff; every attack casts your spell, using its glyphs from Inscription. The Stick You Found As A Kid needs no glyphs but hits weaker. Spend its skill points in its skill tree.";
            SkillTrees(c);
            MeleeAbilities(c);
            RangedAbilities(c);
            MagicAbilities(c);
            Skill(c, SkillIds.Questing, "Questing", SkillKind.Quest, "#d6b45a").HowTo = "Trained only by quests. Each step you finish and each quest you complete gives Questing XP. Quests ask for levels in other skills, a combat level or an open area, not Questing.";
            Skill(c, SkillIds.Hitpoints, "Hitpoints", SkillKind.Combat, "#c9566b").HowTo = "Your health. Trains in every fight, whatever the style; more levels mean more HP to survive tougher monsters.";

            // ---- Monsters (HP is x10 scale like the player's), nearest to town first ----
            // Training Yard: dummies to practise on. They barely hit back, but with no HP regen a long fight still needs food.
            var straw = c.AddMonster(new MonsterDef { Id = "straw_dummy", Weakness = SkillIds.Melee, Name = "Straw Dummy", Hitpoints = 8, MaxHit = 1, AttackLevel = 1, DefenceLevel = 1, AttackSeconds = 4.0 });
            straw.Drops.Add(new Drop("coins", 1, 1, 0.5));
            straw.Drops.Add(Drop.AsCargo("log_normal", 2, 2, 0.65));
            straw.Drops.Add(new Drop("wooden_sword", 1, 1, 0.02)); // tier 0 weapons: one each, never crafted
            var wooden = c.AddMonster(new MonsterDef { Id = "wooden_dummy", Weakness = SkillIds.Ranged, Name = "Wooden Dummy", Hitpoints = 12, MaxHit = 2, AttackLevel = 1, DefenceLevel = 3, AttackSeconds = 3.6 });
            wooden.Drops.Add(new Drop("coins", 1, 1, 0.6));
            wooden.Drops.Add(Drop.AsCargo("log_normal", 2, 4, 0.59));
            wooden.Drops.Add(new Drop("slingshot", 1, 1, 0.02));
            var armoured = c.AddMonster(new MonsterDef { Id = "armoured_dummy", Weakness = SkillIds.Magic, Name = "Armoured Dummy", Hitpoints = 16, MaxHit = 3, AttackLevel = 1, DefenceLevel = 6, AttackSeconds = 3.2 });
            armoured.Drops.Add(new Drop("coins", 1, 1, 0.7));
            armoured.Drops.Add(Drop.AsCargo("ore_copper", 2, 4, 0.602));
            armoured.Drops.Add(Drop.AsCargo("ore_tin", 2, 4, 0.602));
            armoured.Drops.Add(new Drop("bar_bronze", 1, 1, 0.04));
            armoured.Drops.Add(new Drop("simple_wand", 1, 1, 0.02));

            var chicken = c.AddMonster(new MonsterDef { Id = "chicken", Weakness = SkillIds.Ranged, Name = "Chicken", Hitpoints = 20, MaxHit = 5, AttackLevel = 1, DefenceLevel = 1 });
            chicken.Drops.Add(Drop.AsCargo("feather", 5, 15, 0.72));
            chicken.Drops.Add(new Drop("bones"));
            chicken.Drops.Add(new Drop("coins", 3, 16, 0.5));
            chicken.Drops.Add(Drop.AsCargo("raw_shrimp", 1, 3, 0.25));
            chicken.Drops.Add(Drop.AsCargo("egg", 1, 1, 0.04));
            chicken.Drops.Add(Drop.AsCargo("raw_chicken", 1, 1, 0.3));
            chicken.Drops.Add(Drop.AsCargo("log_normal", 1, 3, 0.25));
            chicken.Drops.Add(new Drop("potato_seed", 1, 2, 0.15));

            var goblin = c.AddMonster(new MonsterDef { Id = "goblin", ArmourTier = 1, Weakness = SkillIds.Melee, Name = "Goblin", Hitpoints = 70, MaxHit = 22, AttackLevel = 5, DefenceLevel = 4, AttackSeconds = 2.6 });
            goblin.Drops.Add(new Drop("bones"));
            goblin.Drops.Add(new Drop("coins", 4, 15, 0.8));
            goblin.Drops.Add(Drop.AsCargo("ore_copper", 4, 10, 0.665));
            goblin.Drops.Add(Drop.AsCargo("ore_tin", 2, 5, 0.284));
            goblin.Drops.Add(Drop.AsCargo("raw_perch", 1, 2, 0.2)); // the hens weren't all they took
            goblin.Drops.Add(Drop.AsCargo("raw_chicken", 1, 2, 0.15)); // the stolen hens
            goblin.Drops.Add(new Drop("bar_bronze", 1, 2, 0.12));
            goblin.Drops.Add(new Drop("ore_iron", 1, 3, 0.055));
            goblin.Drops.Add(new Drop("bow_normal", 1, 1, 0.04));
            goblin.Drops.Add(new Drop("hide_leather", 1, 2, 0.3));
            goblin.Drops.Add(new Drop("onion_seed", 1, 2, 0.10));
            goblin.Drops.Add(new Drop("cabbage_seed", 1, 1, 0.05));

            // Higher monsters: tougher, with drops that feed Smithing (ores, bars) and rare gear only they drop.
            // From the Goblin on each suggests an armour tier (ArmourTier, ArmourTiers.cs: a label). Max hits are set so
            // that at the monster's level a full plate set of its tier takes about 9% of your HP a hit on average; food
            // eaten one bite every GameRules.EatSeconds makes up the rest, and with no armour it can't.
            var bandit = c.AddMonster(new MonsterDef { Id = "bandit", ArmourTier = 2, Weakness = SkillIds.Magic, Name = "Bandit", Hitpoints = 120, MaxHit = 97, AttackLevel = 12, DefenceLevel = 10, AttackSeconds = 2.4 });
            bandit.Drops.Add(new Drop("bones"));
            bandit.Drops.Add(new Drop("coins", 4, 12, 0.8));
            bandit.Drops.Add(new Drop("bread", 1, 2, 0.3));
            bandit.Drops.Add(Drop.AsCargo("raw_trout", 1, 2, 0.2));
            bandit.Drops.Add(Drop.AsCargo("raw_rabbit", 1, 2, 0.15)); // poached on the road
            bandit.Drops.Add(Drop.AsCargo("ore_iron", 4, 8, 0.463));
            bandit.Drops.Add(new Drop("bar_iron", 1, 2, 0.08));
            bandit.Drops.Add(new Drop("bronze_sword", 1, 1, 0.03));
            bandit.Drops.Add(new Drop("iron_sword", 1, 1, 0.01));
            bandit.Drops.Add(new Drop("staff_normal", 1, 1, 0.03));
            bandit.Drops.Add(new Drop("hide_tanned", 1, 2, 0.3));
            bandit.Drops.Add(new Drop("hide_hard", 1, 1, 0.1));
            bandit.Drops.Add(new Drop("cabbage_seed", 1, 2, 0.10));
            bandit.Drops.Add(new Drop("wheat_seed", 1, 2, 0.06));

            var skeleton = c.AddMonster(new MonsterDef { Id = "skeleton", ArmourTier = 3, Weakness = SkillIds.Melee, Name = "Skeleton", Hitpoints = 220, MaxHit = 135, AttackLevel = 22, DefenceLevel = 22, AttackSeconds = 2.6 });
            skeleton.Drops.Add(new Drop("bones", 2, 4));
            skeleton.Drops.Add(new Drop("coins", 24, 71, 0.6));
            skeleton.Drops.Add(new Drop("coal", 2, 5, 0.208));
            skeleton.Drops.Add(new Drop("bar_steel", 1, 1, 0.05));
            skeleton.Drops.Add(new Drop("iron_helmet", 1, 1, 0.02));
            skeleton.Drops.Add(new Drop("bone_helmet", 1, 1, 0.01));
            skeleton.Drops.Add(new Drop("hide_hard", 1, 2, 0.3));
            skeleton.Drops.Add(new Drop("wheat_seed", 1, 2, 0.08));
            skeleton.Drops.Add(new Drop("pumpkin_seed", 1, 1, 0.04));

            var troll = c.AddMonster(new MonsterDef { Id = "troll", ArmourTier = 3, Weakness = SkillIds.Magic, Name = "Troll", Hitpoints = 400, MaxHit = 137, AttackLevel = 35, DefenceLevel = 32, AttackSeconds = 3.0 });
            troll.Drops.Add(new Drop("bones", 2, 3));
            troll.Drops.Add(new Drop("coins", 26, 77, 0.8));
            troll.Drops.Add(Drop.AsCargo("log_willow", 3, 8, 0.595));
            troll.Drops.Add(Drop.AsCargo("raw_pike", 1, 3, 0.2)); // fished from under the bridge
            troll.Drops.Add(Drop.AsCargo("raw_goat", 1, 2, 0.15)); // hill trolls eat the flocks
            troll.Drops.Add(new Drop("bar_steel", 1, 3, 0.1));
            troll.Drops.Add(new Drop("sapphire", 1, 1, 0.03));
            troll.Drops.Add(new Drop("troll_club", 1, 1, 0.008));
            troll.Drops.Add(new Drop("hide_troll", 1, 2, 0.35));
            troll.Drops.Add(new Drop("hide_bog", 1, 2, 0.3)); // the mossy underside, for Bogleather
            troll.Drops.Add(new Drop("pumpkin_seed", 1, 2, 0.08));
            troll.Drops.Add(new Drop("moonmelon_seed", 1, 1, 0.03));
            troll.Drops.Add(new Drop("mint_seed", 1, 2, 0.06));

            var wyvern = c.AddMonster(new MonsterDef { Id = "wyvern", ArmourTier = 5, Weakness = SkillIds.Ranged, Name = "Wyvern", Hitpoints = 650, MaxHit = 174, AttackLevel = 50, DefenceLevel = 48, AttackSeconds = 2.8 });
            wyvern.Drops.Add(new Drop("bones", 3, 5));
            wyvern.Drops.Add(Drop.AsCargo("feather", 10, 20, 0.6));
            wyvern.Drops.Add(Drop.AsCargo("raw_sea_bass", 1, 3, 0.2)); // carried up to the nests
            wyvern.Drops.Add(Drop.AsCargo("raw_mutton", 1, 2, 0.15)); // sheep carried off the hills
            wyvern.Drops.Add(new Drop("coins", 73, 183, 0.9));
            wyvern.Drops.Add(new Drop("bar_steel", 2, 4, 0.15));
            wyvern.Drops.Add(new Drop("ore_duskite", 2, 4, 0.108));
            wyvern.Drops.Add(Drop.AsCargo("sapphire", 1, 1, 0.06));
            wyvern.Drops.Add(new Drop("gold_ring", 1, 1, 0.02));
            wyvern.Drops.Add(new Drop("wyvern_shield", 1, 1, 0.008));
            wyvern.Drops.Add(new Drop("hide_wyvern", 1, 2, 0.3));
            wyvern.Drops.Add(new Drop("hide_scale", 1, 2, 0.3));
            wyvern.Drops.Add(new Drop("moonmelon_seed", 1, 1, 0.06));
            wyvern.Drops.Add(new Drop("emberpepper_seed", 1, 1, 0.03));
            wyvern.Drops.Add(new Drop("sage_seed", 1, 2, 0.06));
            wyvern.Drops.Add(new Drop("apple_sapling", 1, 1, 0.015));

            // Late monsters (combat 60-90): need starsteel/aurorite gear and good food. Each has one rare piece of gear.
            var golem = c.AddMonster(new MonsterDef { Id = "stone_golem", ArmourTier = 7, Weakness = SkillIds.Melee, Name = "Stone Golem", Hitpoints = 900, MaxHit = 223, AttackLevel = 60, DefenceLevel = 66, AttackSeconds = 3.2 });
            golem.Drops.Add(new Drop("coins", 308, 748, 0.8));
            golem.Drops.Add(Drop.AsCargo("coal", 4, 10, 0.422));
            golem.Drops.Add(Drop.AsCargo("ore_duskite", 4, 10, 0.495));
            golem.Drops.Add(Drop.AsCargo("ore_starsteel", 1, 2, 0.042));
            golem.Drops.Add(Drop.AsCargo("sand", 2, 6, 0.138)); // it crumbles
            golem.Drops.Add(Drop.AsCargo("sapphire", 1, 2, 0.05));
            golem.Drops.Add(new Drop("golem_helm", 1, 1, 0.008));
            golem.Drops.Add(new Drop("emberpepper_seed", 1, 1, 0.05));
            golem.Drops.Add(new Drop("thyme_seed", 1, 2, 0.06));
            golem.Drops.Add(new Drop("pear_sapling", 1, 1, 0.012));

            var wraith = c.AddMonster(new MonsterDef { Id = "wraith", ArmourTier = 7, Weakness = SkillIds.Magic, Name = "Wraith", Hitpoints = 1100, MaxHit = 224, AttackLevel = 70, DefenceLevel = 62, AttackSeconds = 2.6 });
            wraith.Drops.Add(new Drop("coins", 412, 964, 0.85));
            wraith.Drops.Add(new Drop("bar_duskite", 1, 3, 0.15));
            wraith.Drops.Add(Drop.AsCargo("raw_glimmerfin", 4, 10, 0.582));
            wraith.Drops.Add(new Drop("gold_ring", 1, 1, 0.03));
            wraith.Drops.Add(new Drop("wraith_blade", 1, 1, 0.007));
            wraith.Drops.Add(new Drop("emberpepper_seed", 1, 1, 0.05));
            wraith.Drops.Add(new Drop("starwheat_seed", 1, 1, 0.02));
            wraith.Drops.Add(new Drop("lavender_seed", 1, 2, 0.05));
            wraith.Drops.Add(new Drop("plum_sapling", 1, 1, 0.01));

            var giant = c.AddMonster(new MonsterDef { Id = "frost_giant", ArmourTier = 7, Weakness = SkillIds.Magic, Name = "Frost Giant", Hitpoints = 1500, MaxHit = 237, AttackLevel = 80, DefenceLevel = 75, AttackSeconds = 3.0 });
            giant.Drops.Add(new Drop("bones", 3, 6));
            giant.Drops.Add(new Drop("coins", 574, 1361, 0.85));
            giant.Drops.Add(Drop.AsCargo("ore_starsteel", 8, 16, 0.408));
            giant.Drops.Add(new Drop("starwheat_seed", 1, 1, 0.04));
            giant.Drops.Add(new Drop("moonleaf_seed", 1, 1, 0.05));
            giant.Drops.Add(new Drop("cherry_sapling", 1, 1, 0.008));
            giant.Drops.Add(Drop.AsCargo("raw_moonray", 2, 4, 0.09));
            giant.Drops.Add(Drop.AsCargo("raw_yak", 1, 2, 0.15)); // snowfield herds
            giant.Drops.Add(new Drop("bar_starsteel", 1, 2, 0.06));
            giant.Drops.Add(new Drop("ore_aurorite", 1, 2, 0.055));
            giant.Drops.Add(new Drop("frostplate", 1, 1, 0.006));
            giant.Drops.Add(new Drop("hide_frost", 1, 2, 0.3));

            var drake = c.AddMonster(new MonsterDef { Id = "elder_drake", ArmourTier = 9, Weakness = SkillIds.Ranged, Name = "Elder Drake", Hitpoints = 2200, MaxHit = 274, AttackLevel = 90, DefenceLevel = 88, AttackSeconds = 3.0 });
            drake.Drops.Add(new Drop("bones", 4, 8));
            drake.Drops.Add(Drop.AsCargo("feather", 15, 30, 0.5));
            drake.Drops.Add(new Drop("coins", 1141, 2729, 0.9));
            drake.Drops.Add(new Drop("bar_starsteel", 2, 4, 0.15));
            drake.Drops.Add(new Drop("bar_aurorite", 1, 2, 0.05));
            drake.Drops.Add(Drop.AsCargo("sapphire", 1, 3, 0.31));
            drake.Drops.Add(new Drop("gold_ring", 1, 2, 0.05));
            drake.Drops.Add(new Drop("drakefang", 1, 1, 0.005));
            drake.Drops.Add(new Drop("hide_drake", 1, 2, 0.3));
            drake.Drops.Add(new Drop("moonleaf_seed", 1, 2, 0.06));
            drake.Drops.Add(new Drop("starfruit_sapling", 1, 1, 0.006));

            // Endgame (combat 90+, the Astral Rift): astralite armour; starsteel is two tiers behind and dies. The only source of astralite ore and rift hides, the 90 tier's
            // plate, leather and astral weapons. Each has one rare piece of jewellery worn at 90.
            var stalker = c.AddMonster(new MonsterDef { Id = "rift_stalker", ArmourTier = 10, Weakness = SkillIds.Ranged, Name = "Rift Stalker", Hitpoints = 3400, MaxHit = 319, AttackLevel = 94, DefenceLevel = 92, AttackSeconds = 2.6 });
            stalker.Drops.Add(new Drop("bones", 3, 6));
            stalker.Drops.Add(new Drop("coins", 1018, 2374, 0.9));
            stalker.Drops.Add(Drop.AsCargo("ore_astralite", 1, 2, 0.289));
            stalker.Drops.Add(new Drop("hide_rift", 1, 2, 0.3));
            stalker.Drops.Add(new Drop("bar_aurorite", 1, 2, 0.1));
            stalker.Drops.Add(Drop.AsCargo("raw_anglerfish", 2, 4, 0.2));
            stalker.Drops.Add(Drop.AsCargo("diamond", 1, 1, 0.03));
            stalker.Drops.Add(new Drop("moonleaf_seed", 1, 2, 0.06));
            stalker.Drops.Add(new Drop("rift_ring", 1, 1, 0.005));

            var titan = c.AddMonster(new MonsterDef { Id = "astral_titan", ArmourTier = 10, Weakness = SkillIds.Melee, Name = "Astral Titan", Hitpoints = 4600, MaxHit = 350, AttackLevel = 98, DefenceLevel = 97, AttackSeconds = 3.2 });
            titan.Drops.Add(new Drop("bones", 5, 10));
            titan.Drops.Add(new Drop("coins", 1839, 4179, 0.9));
            titan.Drops.Add(Drop.AsCargo("ore_astralite", 8, 16, 0.462));
            titan.Drops.Add(new Drop("bar_astralite", 1, 2, 0.06));
            titan.Drops.Add(Drop.AsCargo("ore_aurorite", 2, 5, 0.138));
            titan.Drops.Add(Drop.AsCargo("feather", 20, 40, 0.4));
            titan.Drops.Add(Drop.AsCargo("diamond", 1, 2, 0.05));
            titan.Drops.Add(new Drop("starfruit_sapling", 1, 1, 0.008));
            titan.Drops.Add(new Drop("titan_heart", 1, 1, 0.004));

            CombatSupplies(c);

            // ---- Areas: further from town as you go. Each opens after kills of any foe in the one before. ----
            Area(c, "training_yard", "Training Yard", 0, 0, "Every hero starts here.", "straw_dummy", "wooden_dummy", "armoured_dummy");
            Area(c, "town_outskirts", "Lemrov Outskirts", 1, 20, "Farms and fences, and something keeps stealing the hens.", "chicken", "goblin");
            Area(c, "forest_road", "Forest Road", 3, 25, "The trade road into the trees. Travellers go in pairs.", "bandit");
            Area(c, "old_barrow", "Old Barrow", 6, 25, "A burial mound the dead don't stay in.", "skeleton");
            Area(c, "troll_hills", "Troll Hills", 10, 25, "Boulders that sometimes stand up.", "troll");
            Area(c, "wyvern_crags", "Wyvern Crags", 15, 25, "Cliffs, nests and a lot of screeching.", "wyvern");
            Area(c, "deep_quarry", "Deep Quarry", 22, 25, "Abandoned when the rock started moving.", "stone_golem");
            Area(c, "hollow_marsh", "Hollow Marsh", 30, 25, "Mist, reeds and lights you shouldn't follow.", "wraith");
            Area(c, "frostreach", "Frostreach", 40, 25, "Snowfields where the footprints are too big.", "frost_giant");
            Area(c, "drakes_spire", "Drake's Spire", 55, 25, "The mountain at the edge of every map.", "elder_drake");
            Area(c, "astral_rift", "Astral Rift", 75, 25, "A tear in the sky above the Spire. Things keep climbing down.", "rift_stalker", "astral_titan");
        }

        /// <summary>
        /// Archery and Sorcery supplies from every fight, so the two ammo styles aren't fed only by Fletching and
        /// Inscription. Each monster drops arrows a Ranger of its level can fire plus a log or feathers to fletch more,
        /// and glyphs for the spells of its level plus bark, silverbark or cloth to make more glyphs and robes.
        /// Small stacks: a top-up, not a replacement for the skills, except a monster's signature material (CONTENT_RULES:
        /// one or two per monster at 50-75% of the skill that makes it; the CombatSideRates test checks).
        /// </summary>
        static void CombatSupplies(GameContent c)
        {
            var table = new[] {
                new { M = "chicken", R = new[] { new Drop("arrow_wooden", 3, 8, 0.20) }, G = new[] { new Drop("glyph_air", 2, 6, 0.25) } },
                new { M = "goblin", R = new[] { new Drop("arrow_bronze", 3, 8, 0.15) },
                      G = new[] { new Drop("glyph_air", 3, 8, 0.25), new Drop("glyph_water", 2, 5, 0.15) } },
                new { M = "bandit", R = new[] { new Drop("arrow_iron", 4, 10, 0.15), new Drop("log_oak", 2, 4, 0.20) },
                      G = new[] { new Drop("glyph_earth", 2, 6, 0.20), new Drop("cotton", 2, 5, 0.15) } },
                new { M = "skeleton", R = new[] { new Drop("arrow_steel", 4, 10, 0.15), Drop.AsCargo("feather", 10, 30, 0.5746) },
                      G = new[] { new Drop("glyph_fire", 3, 8, 0.20), Drop.AsCargo("bark_birch", 1, 3, 0.2) } },
                new { M = "troll", R = new[] { new Drop("arrow_steel", 6, 14, 0.15) },
                      G = new[] { new Drop("glyph_dust", 2, 5, 0.15), new Drop("glyph_mud", 2, 5, 0.10) } },
                new { M = "wyvern", R = new[] { new Drop("arrow_duskite", 5, 12, 0.15), Drop.AsCargo("log_maple", 6, 12, 0.355) },
                      G = new[] { new Drop("glyph_storm", 2, 6, 0.15), new Drop("cloth", 1, 3, 0.10) } },
                new { M = "stone_golem", R = new[] { new Drop("arrow_duskite", 6, 14, 0.15) },
                      G = new[] { new Drop("glyph_magma", 2, 5, 0.12), Drop.AsCargo("bark_silver", 1, 3, 0.15) } },
                new { M = "wraith", R = new[] { new Drop("arrow_starsteel", 5, 12, 0.15), Drop.AsCargo("log_yew", 2, 5, 0.2) },
                      G = new[] { new Drop("glyph_steam", 3, 6, 0.15), new Drop("cloth", 2, 4, 0.12) } },
                new { M = "frost_giant", R = new[] { new Drop("arrow_ironwood", 5, 12, 0.15), Drop.AsCargo("log_ironwood", 2, 5, 0.15), Drop.AsCargo("feather", 10, 25, 0.4) },
                      G = new[] { new Drop("glyph_void", 2, 5, 0.12), Drop.AsCargo("bark_silver", 2, 4, 0.15) } },
                new { M = "elder_drake", R = new[] { new Drop("arrow_elderwood", 5, 12, 0.15), new Drop("log_elderwood", 2, 4, 0.15) },
                      G = new[] { new Drop("glyph_soul", 2, 4, 0.10), new Drop("glyph_void", 3, 6, 0.12) } },
                new { M = "rift_stalker", R = new[] { new Drop("arrow_elderwood", 8, 16, 0.20), Drop.AsCargo("log_elderwood", 6, 12, 0.535) },
                      G = new[] { new Drop("glyph_soul", 3, 6, 0.15), new Drop("cloth", 2, 5, 0.12) } },
                new { M = "astral_titan", R = new[] { new Drop("arrow_elderwood", 10, 20, 0.20) },
                      G = new[] { new Drop("glyph_soul", 4, 8, 0.18), new Drop("glyph_magma", 4, 8, 0.15), Drop.AsCargo("bark_silver", 3, 6, 0.2) } } };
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
            Tree(c, SkillIds.Magic,
                T("arcane_power", "Arcane Power", TalentEffect.MaxHit, 0.05), T("focus", "Focus", TalentEffect.Accuracy, 0.05), T("overload", "Overload", TalentEffect.Crit, 0.02),
                T("mana_shield", "Mana Shield", TalentEffect.Evasion, 0.05), T("drain_life", "Drain Life", TalentEffect.Lifesteal, 0.02), T("meditation", "Meditation", TalentEffect.FoodHeal, 0.05),
                T("scholar", "Scholar", TalentEffect.Xp, 0.02), T("transmute", "Transmute", TalentEffect.Loot, 0.03), T("quicken", "Quicken", TalentEffect.Speed, 0.02));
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