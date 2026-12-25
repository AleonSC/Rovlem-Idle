using System;
using System.Collections.Generic;
using Lemrov.Util;

namespace Lemrov
{
    // Monsters by tier and the combat areas (split from ContentDb.Combat.cs, which keeps the combat skills).
    public static partial class ContentDb
    {
        /// <summary>The Training Yard dummies and the town's outskirts (chickens, goblins).</summary>
        static void EarlyMonsters(GameContent c)
        {
            // ---- Monsters (HP is x10 scale like the player's), nearest to town first ----
            // Training Yard: dummies to practise on. They barely hit back, but with no HP regen a long fight still needs food.
            var straw = c.AddMonster(new MonsterDef { Id = "straw_dummy", Weakness = SkillIds.Melee, Name = "Straw Dummy", Hitpoints = 8, MaxHit = 1, AttackLevel = 1, DefenceLevel = 1, AttackSeconds = 4.0 });
            straw.Drops.Add(new Drop("coins", 1, 1, 0.5));
            straw.Drops.Add(Drop.AsCargo("bark_basic", 1, 1, 0.25));
            straw.Drops.Add(new Drop("wooden_sword", 1, 1, 0.02)); // tier 0 weapons: one each, never crafted
            var wooden = c.AddMonster(new MonsterDef { Id = "wooden_dummy", Weakness = SkillIds.Ranged, Name = "Wooden Dummy", Hitpoints = 12, MaxHit = 2, AttackLevel = 1, DefenceLevel = 3, AttackSeconds = 3.6 });
            wooden.Drops.Add(new Drop("coins", 1, 1, 0.6));
            wooden.Drops.Add(Drop.AsCargo("log_normal", 1, 7, 0.415));
            wooden.Drops.Add(new Drop("slingshot", 1, 1, 0.02));
            var armoured = c.AddMonster(new MonsterDef { Id = "armoured_dummy", Weakness = SkillIds.Magic, Name = "Armoured Dummy", Hitpoints = 16, MaxHit = 3, AttackLevel = 1, DefenceLevel = 6, AttackSeconds = 3.2 });
            armoured.Drops.Add(new Drop("coins", 1, 1, 0.7));
            armoured.Drops.Add(Drop.AsCargo("ore_copper", 1, 8, 0.397));
            armoured.Drops.Add(Drop.AsCargo("ore_tin", 1, 8, 0.397));
            armoured.Drops.Add(new Drop("bar_bronze", 1, 1, 0.04));
            armoured.Drops.Add(new Drop("simple_wand", 1, 1, 0.02));

            var chicken = c.AddMonster(new MonsterDef { Id = "chicken", TaskKills = 150, Weakness = SkillIds.Ranged, Name = "Chicken", Hitpoints = 20, MaxHit = 5, AttackLevel = 1, DefenceLevel = 1 });
            // Its loot is kept small: it dies about twice as fast as a cow, so every drop counts double (EarlyLootStaysSmall test).
            chicken.Drops.Add(Drop.AsCargo("feather", 3, 7, 0.6));
            chicken.Drops.Add(new Drop("bones"));
            chicken.Drops.Add(new Drop("coins", 2, 8, 0.4));
            chicken.Drops.Add(Drop.AsCargo("egg", 1, 1, 0.04));
            chicken.Drops.Add(Drop.AsCargo("raw_chicken", 1, 1, 0.25));
            chicken.Drops.Add(new Drop("potato_seed", 1, 1, 0.10));

            // Tier 1's leather, from its own animal (the goblins only steal some). It suggests no armour: its hide makes your first.
            var cow = c.AddMonster(new MonsterDef { Id = "field_cow", TaskKills = 150, Weakness = SkillIds.Magic, Name = "Cow", Hitpoints = 45, MaxHit = 11, AttackLevel = 3, DefenceLevel = 3, AttackSeconds = 3.2 });
            cow.Drops.Add(new Drop("bones", 1, 2));
            cow.Drops.Add(new Drop("coins", 3, 12, 0.4));
            cow.Drops.Add(new Drop("hide_leather", 1, 2, 0.4));
            cow.Drops.Add(Drop.AsCargo("flax", 1, 11, 0.392)); // pulled up with the grass, and the thread for its leather
            cow.Drops.Add(Drop.AsCargo("raw_beef", 1, 1, 0.1));
            cow.Drops.Add(new Drop("wheat_seed", 1, 1, 0.05));

            var goblin = c.AddMonster(new MonsterDef { Id = "goblin", TaskKills = 140, ArmourTier = 1, Weakness = SkillIds.Melee, Name = "Goblin", Hitpoints = 70, MaxHit = 22, AttackLevel = 5, DefenceLevel = 4, AttackSeconds = 2.6 });
            goblin.Drops.Add(new Drop("bones"));
            goblin.Drops.Add(new Drop("coins", 6, 22, 0.5));
            goblin.Drops.Add(Drop.AsCargo("ore_copper", 1, 20, 0.393));
            goblin.Drops.Add(Drop.AsCargo("raw_perch", 1, 9, 0.389)); // the hens weren't all they took
            goblin.Drops.Add(Drop.AsCargo("raw_chicken", 1, 1, 0.15)); // the stolen hens
            goblin.Drops.Add(new Drop("bar_bronze", 1, 1, 0.05));
            goblin.Drops.Add(new Drop("bow_normal", 1, 1, 0.02));
            goblin.Drops.Add(new Drop("hide_leather", 1, 1, 0.2));
            goblin.Drops.Add(new Drop("onion_seed", 1, 1, 0.08));
        }

        /// <summary>Combat 10-50: bandits to wyverns.</summary>
        static void MidMonsters(GameContent c)
        {
            // Higher monsters: tougher, with drops that feed Smithing (ores, bars) and rare gear only they drop.
            // From the Goblin on each suggests an armour tier (ArmourTier, ArmourTiers.cs: a label). Max hits are set so
            // that at the monster's level a full plate set of its tier takes about 9% of your HP a hit on average; food
            // eaten one bite every GameRules.EatSeconds makes up the rest, and with no armour it can't. Auto-eat bites on a
            // monster's swing, so none swings as slowly as EatSeconds: that would be a bite for every hit, armour or not.
            var bandit = c.AddMonster(new MonsterDef { Id = "bandit", TaskKills = 120, ArmourTier = 2, Weakness = SkillIds.Magic, Name = "Bandit", Hitpoints = 120, MaxHit = 97, AttackLevel = 12, DefenceLevel = 10, AttackSeconds = 2.4 });
            bandit.Drops.Add(new Drop("bones"));
            bandit.Drops.Add(new Drop("coins", 4, 12, 0.8));
            bandit.Drops.Add(new Drop("bread", 1, 2, 0.3));
            bandit.Drops.Add(Drop.AsCargo("raw_trout", 1, 7, 0.405));
            bandit.Drops.Add(Drop.AsCargo("raw_rabbit", 1, 2, 0.15)); // poached on the road
            bandit.Drops.Add(Drop.AsCargo("ore_iron", 1, 10, 0.403));
            bandit.Drops.Add(new Drop("bar_iron", 1, 2, 0.08));
            bandit.Drops.Add(new Drop("bronze_sword", 1, 1, 0.03));
            bandit.Drops.Add(new Drop("iron_sword", 1, 1, 0.01));
            bandit.Drops.Add(new Drop("staff_normal", 1, 1, 0.03));
            bandit.Drops.Add(new Drop("hide_hard", 1, 2, 0.3));
            bandit.Drops.Add(new Drop("cabbage_seed", 1, 2, 0.10));
            bandit.Drops.Add(new Drop("wheat_seed", 1, 2, 0.06));

            // Tier 2's hard leather: an animal with a thicker hide.
            var ox = c.AddMonster(new MonsterDef { Id = "wild_ox", TaskKills = 110, ArmourTier = 2, Weakness = SkillIds.Ranged, Name = "Wild Ox", Hitpoints = 170, MaxHit = 104, AttackLevel = 14, DefenceLevel = 14, AttackSeconds = 2.8 });
            ox.Drops.Add(new Drop("bones", 1, 3));
            ox.Drops.Add(new Drop("coins", 5, 16, 0.4));
            ox.Drops.Add(new Drop("hide_hard", 1, 2, 0.4));
            ox.Drops.Add(Drop.AsCargo("clay", 1, 24, 0.392)); // caked on from the wallow
            ox.Drops.Add(Drop.AsCargo("ore_iron", 1, 12, 0.376)); // stones its hooves turn up
            ox.Drops.Add(Drop.AsCargo("raw_beef", 1, 2, 0.1));
            ox.Drops.Add(new Drop("wheat_seed", 1, 2, 0.06));
            ox.Drops.Add(new Drop("cabbage_seed", 1, 2, 0.08));

            var skeleton = c.AddMonster(new MonsterDef { Id = "skeleton", TaskKills = 130, ArmourTier = 3, Weakness = SkillIds.Melee, Name = "Skeleton", Hitpoints = 220, MaxHit = 135, AttackLevel = 22, DefenceLevel = 22, AttackSeconds = 2.6 });
            skeleton.Drops.Add(new Drop("bones", 2, 4));
            skeleton.Drops.Add(new Drop("coins", 24, 71, 0.6));
            skeleton.Drops.Add(new Drop("coal", 1, 18, 0.316));
            skeleton.Drops.Add(new Drop("bar_steel", 1, 1, 0.05));
            skeleton.Drops.Add(new Drop("iron_helmet", 1, 1, 0.02));
            skeleton.Drops.Add(new Drop("bone_helmet", 1, 1, 0.01));
            skeleton.Drops.Add(Drop.AsCargo("wool", 1, 17, 0.323)); // off its burial blankets, for tier 3's robes
            skeleton.Drops.Add(Drop.AsCargo("log_willow", 1, 7, 0.311)); // the barrow's wicker biers
            skeleton.Drops.Add(new Drop("wheat_seed", 1, 2, 0.08));
            skeleton.Drops.Add(new Drop("pumpkin_seed", 1, 1, 0.04));

            // Tier 3's snakeskin.
            var viper = c.AddMonster(new MonsterDef { Id = "barrow_viper", TaskKills = 120, ArmourTier = 3, Weakness = SkillIds.Magic, Name = "Barrow Viper", Hitpoints = 260, MaxHit = 128, AttackLevel = 26, DefenceLevel = 22, AttackSeconds = 2.4 });
            viper.Drops.Add(new Drop("bones", 1, 2));
            viper.Drops.Add(new Drop("coins", 20, 60, 0.6));
            viper.Drops.Add(new Drop("hide_snake", 1, 2, 0.4));
            viper.Drops.Add(Drop.AsCargo("ore_silver", 1, 11, 0.308)); // turned up by its burrow
            viper.Drops.Add(new Drop("pumpkin_seed", 1, 1, 0.05));

            var troll = c.AddMonster(new MonsterDef { Id = "troll", TaskKills = 90, ArmourTier = 3, Weakness = SkillIds.Magic, Name = "Troll", Hitpoints = 400, MaxHit = 132, AttackLevel = 35, DefenceLevel = 32, AttackSeconds = 2.9 });
            troll.Drops.Add(new Drop("bones", 2, 3));
            troll.Drops.Add(new Drop("coins", 26, 77, 0.8));
            troll.Drops.Add(Drop.AsCargo("log_hickory", 1, 9, 0.221)); // clubs, in the rough
            troll.Drops.Add(Drop.AsCargo("raw_goat", 1, 2, 0.15)); // hill trolls eat the flocks
            troll.Drops.Add(new Drop("bar_steel", 1, 3, 0.1));
            troll.Drops.Add(new Drop("sapphire", 1, 1, 0.03));
            troll.Drops.Add(new Drop("troll_club", 1, 1, 0.008));
            troll.Drops.Add(new Drop("hide_troll", 1, 2, 0.35));
            troll.Drops.Add(new Drop("hide_pig", 1, 2, 0.3)); // the farms' missing pigs
            troll.Drops.Add(Drop.AsCargo("thistledown", 1, 9, 0.231)); // stuck all over it, tier 4's robes
            troll.Drops.Add(new Drop("pumpkin_seed", 1, 2, 0.08));
            troll.Drops.Add(new Drop("moonmelon_seed", 1, 1, 0.03));
            troll.Drops.Add(new Drop("mint_seed", 1, 2, 0.06));

            // Tier 5's lotus stems, from the reeds it hangs its webs in.
            var spider = c.AddMonster(new MonsterDef { Id = "giant_spider", TaskKills = 90, ArmourTier = 4, Weakness = SkillIds.Melee, Name = "Giant Spider", Hitpoints = 480, MaxHit = 138, AttackLevel = 42, DefenceLevel = 36, AttackSeconds = 2.6 });
            spider.Drops.Add(new Drop("coins", 35, 95, 0.8)); // whoever it caught
            spider.Drops.Add(Drop.AsCargo("lotus_stem", 1, 7, 0.021));
            spider.Drops.Add(Drop.AsCargo("mushroom", 1, 6, 0.181)); // they grow where it sits
            spider.Drops.Add(new Drop("bones", 1, 3));
            spider.Drops.Add(new Drop("mint_seed", 1, 2, 0.06));
            spider.Drops.Add(new Drop("moonmelon_seed", 1, 1, 0.03));

            CaveMonsters(c); // the Troll Cave's, between trolls and wyverns

            var wyvern = c.AddMonster(new MonsterDef { Id = "wyvern", TaskKills = 80, ArmourTier = 5, Weakness = SkillIds.Ranged, Name = "Wyvern", Hitpoints = 650, MaxHit = 174, AttackLevel = 50, DefenceLevel = 48, AttackSeconds = 2.8 });
            wyvern.Drops.Add(new Drop("bones", 3, 5));
            wyvern.Drops.Add(Drop.AsCargo("feather", 10, 20, 0.6));
            wyvern.Drops.Add(Drop.AsCargo("raw_sea_bass", 1, 7, 0.077)); // carried up to the nests
            wyvern.Drops.Add(Drop.AsCargo("raw_mutton", 1, 2, 0.15)); // sheep carried off the hills
            wyvern.Drops.Add(new Drop("coins", 73, 183, 0.9));
            wyvern.Drops.Add(new Drop("bar_steel", 2, 4, 0.15));
            wyvern.Drops.Add(new Drop("ore_duskite", 1, 11, 0.074));
            wyvern.Drops.Add(Drop.AsCargo("sapphire", 1, 1, 0.06));
            wyvern.Drops.Add(new Drop("gold_ring", 1, 1, 0.02));
            wyvern.Drops.Add(new Drop("wyvern_shield", 1, 1, 0.008));
            wyvern.Drops.Add(new Drop("hide_wyvern", 1, 2, 0.3));
            wyvern.Drops.Add(new Drop("moonmelon_seed", 1, 1, 0.06));
            wyvern.Drops.Add(new Drop("emberpepper_seed", 1, 1, 0.03));
            wyvern.Drops.Add(new Drop("sage_seed", 1, 2, 0.06));
            wyvern.Drops.Add(new Drop("apple_sapling", 1, 1, 0.015));

            // Tier 6's frostfur: the frost giants' pelts come 25 levels too late for armour worn at 50.
            var wolf = c.AddMonster(new MonsterDef { Id = "snow_wolf", TaskKills = 90, ArmourTier = 6, Weakness = SkillIds.Magic, Name = "Snow Wolf", Hitpoints = 720, MaxHit = 188, AttackLevel = 54, DefenceLevel = 50, AttackSeconds = 2.6 });
            wolf.Drops.Add(new Drop("bones", 2, 4));
            wolf.Drops.Add(new Drop("coins", 80, 200, 0.8));
            wolf.Drops.Add(new Drop("hide_frost", 1, 2, 0.4));
            wolf.Drops.Add(Drop.AsCargo("fur", 2, 5, 0.78));
            wolf.Drops.Add(new Drop("emberpepper_seed", 1, 1, 0.04));
            wolf.Drops.Add(new Drop("sage_seed", 1, 2, 0.05));

            // Tier 6's clam beards: it drops the clams on the rocks to open them. The feathers are for arrows.
            var harpy = c.AddMonster(new MonsterDef { Id = "harpy", TaskKills = 80, ArmourTier = 6, Weakness = SkillIds.Ranged, Name = "Harpy", Hitpoints = 780, MaxHit = 190, AttackLevel = 57, DefenceLevel = 51, AttackSeconds = 2.4 });
            harpy.Drops.Add(new Drop("bones", 2, 4));
            harpy.Drops.Add(new Drop("coins", 85, 210, 0.8));
            harpy.Drops.Add(Drop.AsCargo("clam_beard", 1, 7, 0.123));
            harpy.Drops.Add(Drop.AsCargo("log_mahogany", 1, 9, 0.115)); // off the wrecks its nest is built from
            harpy.Drops.Add(Drop.AsCargo("feather", 12, 24, 0.6));
            harpy.Drops.Add(Drop.AsCargo("bird_nest", 1, 1, 0.02));
            harpy.Drops.Add(new Drop("thyme_seed", 1, 1, 0.05));
            harpy.Drops.Add(new Drop("emberpepper_seed", 1, 1, 0.04));
        }

        /// <summary>The Troll Cave's own (combat 38-46): met only on its runs (<see cref="DungeonsContent"/>).</summary>
        static void CaveMonsters(GameContent c)
        {
            var hound = c.AddMonster(new MonsterDef { Id = "cave_hound", ArmourTier = 4, Weakness = SkillIds.Ranged, Name = "Cave Hound", Hitpoints = 430, MaxHit = 126, AttackLevel = 40, DefenceLevel = 36, AttackSeconds = 2.4 });
            hound.Drops.Add(new Drop("bones", 2, 3));
            hound.Drops.Add(new Drop("coins", 26, 77, 0.7));
            // Tier 5's crocskin is the cave's: the trolls keep crocodiles in the flooded end, and wear them.
            hound.Drops.Add(new Drop("hide_bog", 1, 1, 0.18)); // its masters' leavings
            hound.Drops.Add(new Drop("mint_seed", 1, 2, 0.05));

            var digger = c.AddMonster(new MonsterDef { Id = "troll_digger", ArmourTier = 4, Weakness = SkillIds.Magic, Name = "Troll Digger", Hitpoints = 520, MaxHit = 145, AttackLevel = 43, DefenceLevel = 41, AttackSeconds = 2.9 });
            digger.Drops.Add(new Drop("bones", 2, 3));
            digger.Drops.Add(new Drop("coins", 40, 110, 0.8));
            digger.Drops.Add(Drop.AsCargo("coal", 1, 25, 0.154)); // what the digging is for
            digger.Drops.Add(Drop.AsCargo("ore_titanium", 1, 7, 0.02));
            digger.Drops.Add(new Drop("bar_steel", 1, 2, 0.08));
            digger.Drops.Add(new Drop("hide_bog", 1, 2, 0.35));
            digger.Drops.Add(new Drop("troll_club", 1, 1, 0.006));

            var mossback = c.AddMonster(new MonsterDef { Id = "old_mossback", ArmourTier = 4, Weakness = SkillIds.Melee, Name = "Old Mossback", Hitpoints = 2000, MaxHit = 162, AttackLevel = 47, DefenceLevel = 45, AttackSeconds = 2.9 });
            mossback.Drops.Add(new Drop("bones", 4, 8));
            mossback.Drops.Add(new Drop("coins", 250, 500));
            mossback.Drops.Add(new Drop("hide_bog", 3, 5));
            mossback.Drops.Add(new Drop("moonmelon_seed", 1, 2, 0.15));
        }

        /// <summary>
        /// Dungeons (Dungeons.cs): places Cartography finds, cleared fight by fight for a chest. The run's fights, the boss
        /// (behind a Slayer level), what the chests hold, and how many runs a Slayer task asks for (about an hour).
        /// </summary>
        static void DungeonsContent(GameContent c)
        {
            var cave = new DungeonDef
            {
                Id = "troll_cave", Name = "Troll Cave", PoiId = "poi_troll_cave", ArmourTier = 4, BossId = "old_mossback", BossSlayerLevel = 35, TaskRuns = 6,
                Flavour = "Dug by trolls, guarded by hounds, and older than both at the bottom.",
            };
            foreach (var h in "HHDHDHDHDD") cave.Fights.Add(h == 'H' ? "cave_hound" : "troll_digger");
            cave.Chest.Add(new Drop("coins", 600, 1200));
            cave.Chest.Add(Drop.AsCargo("ore_duskite", 3, 6));
            cave.Chest.Add(new Drop("hide_bog", 2, 3));
            cave.Chest.Add(new Drop("mossback_tusk", 1, 1, 1 / 60.0));
            cave.SmallChest.Add(new Drop("coins", 250, 500));
            cave.SmallChest.Add(Drop.AsCargo("ore_duskite", 1, 3));
            cave.SmallChest.Add(new Drop("hide_bog", 1, 1));
            c.AddDungeon(cave);
        }

        /// <summary>Combat 60-90: golems to the elder drake.</summary>
        static void LateMonsters(GameContent c)
        {
            // Late monsters (combat 60-90): need starsteel/aurorite gear and good food. Each has one rare piece of gear.
            var golem = c.AddMonster(new MonsterDef { Id = "stone_golem", TaskKills = 90, ArmourTier = 7, Weakness = SkillIds.Melee, Name = "Stone Golem", Hitpoints = 900, MaxHit = 202, AttackLevel = 60, DefenceLevel = 66, AttackSeconds = 2.9 });
            golem.Drops.Add(new Drop("coins", 308, 748, 0.8));
            golem.Drops.Add(Drop.AsCargo("ore_duskite", 1, 9, 0.203));
            golem.Drops.Add(Drop.AsCargo("ore_starsteel", 1, 6, 0.02));
            golem.Drops.Add(Drop.AsCargo("sapphire", 1, 2, 0.05));
            golem.Drops.Add(new Drop("hide_stone", 1, 2, 0.3)); // the lizards that bask on it, tier 7's leather
            golem.Drops.Add(new Drop("golem_helm", 1, 1, 0.008));
            golem.Drops.Add(new Drop("emberpepper_seed", 1, 1, 0.05));
            golem.Drops.Add(new Drop("thyme_seed", 1, 2, 0.06));
            golem.Drops.Add(new Drop("pear_sapling", 1, 1, 0.012));

            // Tier 7's cocoons, from what eats the seams the golems were built to dig.
            var moth = c.AddMonster(new MonsterDef { Id = "gem_moth", TaskKills = 80, ArmourTier = 7, Weakness = SkillIds.Magic, Name = "Gem Moth", Hitpoints = 1000, MaxHit = 215, AttackLevel = 66, DefenceLevel = 60, AttackSeconds = 2.4 });
            moth.Drops.Add(new Drop("coins", 260, 660, 0.8));
            moth.Drops.Add(Drop.AsCargo("moth_cocoon", 1, 8, 0.02));
            moth.Drops.Add(Drop.AsCargo("ore_gold", 1, 15, 0.197)); // the dust on its wings
            moth.Drops.Add(Drop.AsCargo("sapphire", 1, 2, 0.08));
            moth.Drops.Add(Drop.AsCargo("emerald", 1, 1, 0.04));
            moth.Drops.Add(new Drop("thyme_seed", 1, 2, 0.05));
            moth.Drops.Add(new Drop("starwheat_seed", 1, 1, 0.02));

            var wraith = c.AddMonster(new MonsterDef { Id = "wraith", TaskKills = 80, ArmourTier = 7, Weakness = SkillIds.Magic, Name = "Wraith", Hitpoints = 1100, MaxHit = 224, AttackLevel = 70, DefenceLevel = 62, AttackSeconds = 2.6 });
            wraith.Drops.Add(new Drop("coins", 343, 895, 0.85));
            wraith.Drops.Add(new Drop("bar_duskite", 1, 3, 0.15));
            wraith.Drops.Add(Drop.AsCargo("raw_glimmerfin", 1, 12, 0.038));
            wraith.Drops.Add(new Drop("gold_ring", 1, 1, 0.03));
            wraith.Drops.Add(new Drop("wraith_blade", 1, 1, 0.007));
            wraith.Drops.Add(new Drop("hide_shadow", 1, 2, 0.3)); // what it wore, tier 8's leather
            wraith.Drops.Add(new Drop("emberpepper_seed", 1, 1, 0.05));
            wraith.Drops.Add(new Drop("starwheat_seed", 1, 1, 0.02));
            wraith.Drops.Add(new Drop("lavender_seed", 1, 2, 0.05));
            wraith.Drops.Add(new Drop("plum_sapling", 1, 1, 0.01));
            wraith.Drops.Add(Drop.AsCargo("raw_pike", 1, 13, 0.216));

            // Tier 8's nightbloom, which opens for its light.
            var wisp = c.AddMonster(new MonsterDef { Id = "will_o_wisp", TaskKills = 70, ArmourTier = 8, Weakness = SkillIds.Ranged, Name = "Will-o'-Wisp", Hitpoints = 1250, MaxHit = 240, AttackLevel = 74, DefenceLevel = 68, AttackSeconds = 2.4 });
            wisp.Drops.Add(new Drop("coins", 380, 980, 0.85)); // out of the pockets of those who followed it
            wisp.Drops.Add(Drop.AsCargo("nightbloom", 1, 8, 0.071));
            wisp.Drops.Add(Drop.AsCargo("log_ebony", 1, 8, 0.073)); // out of the marsh: bog wood
            wisp.Drops.Add(new Drop("gold_ring", 1, 1, 0.03));
            wisp.Drops.Add(new Drop("lavender_seed", 1, 2, 0.05));
            wisp.Drops.Add(new Drop("moonleaf_seed", 1, 1, 0.03));
            wisp.Drops.Add(Drop.AsCargo("raw_catfish", 1, 8, 0.257));

            var giant = c.AddMonster(new MonsterDef { Id = "frost_giant", TaskKills = 70, ArmourTier = 7, Weakness = SkillIds.Magic, Name = "Frost Giant", Hitpoints = 1500, MaxHit = 237, AttackLevel = 80, DefenceLevel = 75, AttackSeconds = 2.9 });
            giant.Drops.Add(new Drop("bones", 3, 6));
            giant.Drops.Add(new Drop("coins", 574, 1361, 0.85));
            giant.Drops.Add(Drop.AsCargo("ore_starsteel", 1, 20, 0.116));
            giant.Drops.Add(Drop.AsCargo("ore_skyshard", 1, 11, 0.118)); // fallen on the snowfields
            giant.Drops.Add(new Drop("starwheat_seed", 1, 1, 0.04));
            giant.Drops.Add(new Drop("moonleaf_seed", 1, 1, 0.05));
            giant.Drops.Add(new Drop("cherry_sapling", 1, 1, 0.008));
            giant.Drops.Add(Drop.AsCargo("raw_moonray", 1, 8, 0.114));
            giant.Drops.Add(Drop.AsCargo("raw_yak", 1, 2, 0.15)); // snowfield herds
            giant.Drops.Add(new Drop("bar_starsteel", 1, 2, 0.06));
            giant.Drops.Add(new Drop("ore_aurorite", 1, 9, 0.121));
            giant.Drops.Add(new Drop("frostplate", 1, 1, 0.006));
            giant.Drops.Add(new Drop("hide_mammoth", 1, 2, 0.3)); // it herds them, and wears them: tier 9's leather
            giant.Drops.Add(Drop.AsCargo("raw_salmon", 1, 10, 0.33));

            var drake = c.AddMonster(new MonsterDef { Id = "elder_drake", TaskKills = 60, ArmourTier = 9, Weakness = SkillIds.Ranged, Name = "Elder Drake", Hitpoints = 2200, MaxHit = 265, AttackLevel = 90, DefenceLevel = 88, AttackSeconds = 2.9 });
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
            drake.Drops.Add(new Drop("ember_cotton_seed", 1, 1, 0.05));
            drake.Drops.Add(new Drop("starfruit_sapling", 1, 1, 0.006));
            drake.Drops.Add(Drop.AsCargo("ore_titanium", 1, 12, 0.414));

            // Tier 9's ember cotton: it lines its nest with it.
            var phoenix = c.AddMonster(new MonsterDef { Id = "phoenix", TaskKills = 60, ArmourTier = 9, Weakness = SkillIds.Magic, Name = "Phoenix", Hitpoints = 2300, MaxHit = 270, AttackLevel = 91, DefenceLevel = 85, AttackSeconds = 2.8 });
            phoenix.Drops.Add(new Drop("coins", 1000, 2500, 0.9));
            phoenix.Drops.Add(new Drop("ember_cotton", 1, 1, 0.059));
            phoenix.Drops.Add(new Drop("ember_cotton_seed", 1, 2, 0.08));
            phoenix.Drops.Add(Drop.AsCargo("log_ironwood", 1, 11, 0.181)); // the nest, and the kindling
            phoenix.Drops.Add(new Drop("bar_aurorite", 1, 2, 0.05));
            phoenix.Drops.Add(new Drop("emberpepper_seed", 1, 2, 0.08));
            phoenix.Drops.Add(new Drop("starfruit_sapling", 1, 1, 0.006));
            phoenix.Drops.Add(Drop.AsCargo("ore_gold", 1, 21, 0.403));
        }

        /// <summary>Combat 90+: the Astral Rift.</summary>
        static void EndgameMonsters(GameContent c)
        {
            // Endgame (combat 90+, the Astral Rift): astralite armour; starsteel is two tiers behind and dies. The fighter's source of astralite ore, rift hides and
            // rift cocoons, the 90 tier's plate, leather and robes. Each has one rare piece of jewellery worn at 90.
            var stalker = c.AddMonster(new MonsterDef { Id = "rift_stalker", TaskKills = 40, ArmourTier = 10, Weakness = SkillIds.Ranged, Name = "Rift Stalker", Hitpoints = 3400, MaxHit = 319, AttackLevel = 94, DefenceLevel = 92, AttackSeconds = 2.6 });
            stalker.Drops.Add(new Drop("bones", 3, 6));
            stalker.Drops.Add(new Drop("coins", 1018, 2374, 0.9));
            stalker.Drops.Add(Drop.AsCargo("ore_astralite", 1, 14, 0.214));
            stalker.Drops.Add(new Drop("hide_rift", 1, 2, 0.3));
            stalker.Drops.Add(new Drop("bar_aurorite", 1, 2, 0.1));
            stalker.Drops.Add(Drop.AsCargo("raw_anglerfish", 1, 13, 0.209));
            stalker.Drops.Add(Drop.AsCargo("diamond", 1, 1, 0.03));
            stalker.Drops.Add(new Drop("moonleaf_seed", 1, 2, 0.06));
            stalker.Drops.Add(new Drop("rift_ring", 1, 1, 0.005));
            stalker.Drops.Add(Drop.AsCargo("raw_sea_bass", 1, 17, 0.393));

            var titan = c.AddMonster(new MonsterDef { Id = "astral_titan", TaskKills = 40, ArmourTier = 10, Weakness = SkillIds.Melee, Name = "Astral Titan", Hitpoints = 4600, MaxHit = 345, AttackLevel = 98, DefenceLevel = 97, AttackSeconds = 2.9 });
            titan.Drops.Add(new Drop("bones", 5, 10));
            titan.Drops.Add(new Drop("coins", 1700, 4040, 0.9));
            titan.Drops.Add(Drop.AsCargo("rift_cocoon", 1, 12, 0.24)); // they hang off it, tier 10's robes
            titan.Drops.Add(Drop.AsCargo("ore_astralite", 1, 14, 0.247));
            titan.Drops.Add(new Drop("bar_astralite", 1, 2, 0.06));
            titan.Drops.Add(Drop.AsCargo("ore_aurorite", 1, 15, 0.248));
            titan.Drops.Add(Drop.AsCargo("feather", 20, 40, 0.4));
            titan.Drops.Add(Drop.AsCargo("diamond", 1, 2, 0.05));
            titan.Drops.Add(new Drop("starfruit_sapling", 1, 1, 0.008));
            titan.Drops.Add(new Drop("titan_heart", 1, 1, 0.004));
            titan.Drops.Add(Drop.AsCargo("ore_duskite", 1, 27, 0.402));
        }

        /// <summary>The combat areas, nearest to town first.</summary>
        static void CombatAreas(GameContent c)
        {
            // ---- Areas: further from town as you go. Each opens after kills of any foe in the one before.
            // The two numbers after the leagues: its tile on the world map (its landmark: ArtGen art/worldareas.py). ----
            Area(c, "training_yard", "Training Yard", 0, 31, 27, 0, "Every hero starts here.", "straw_dummy", "wooden_dummy", "armoured_dummy");
            Area(c, "town_outskirts", "Lemrov Outskirts", 1, 26, 25, 20, "Farms and fences, and something keeps stealing the hens.", "chicken", "field_cow", "goblin");
            Area(c, "forest_road", "Forest Road", 3, 33, 24, 25, "The trade road into the trees. Travellers go in pairs.", "bandit", "wild_ox");
            Area(c, "old_barrow", "Old Barrow", 6, 38, 23, 25, "A burial mound the dead don't stay in.", "skeleton", "barrow_viper");
            Area(c, "troll_hills", "Troll Hills", 10, 29, 19, 25, "Boulders that sometimes stand up.", "troll", "giant_spider");
            Area(c, "wyvern_crags", "Wyvern Crags", 15, 34, 17, 25, "Cliffs, nests and a lot of screeching.", "wyvern", "snow_wolf", "harpy");
            Area(c, "deep_quarry", "Deep Quarry", 22, 8, 26, 25, "Abandoned when the rock started moving.", "stone_golem", "gem_moth");
            Area(c, "hollow_marsh", "Hollow Marsh", 30, 4, 20, 25, "Mist, reeds and lights you shouldn't follow.", "wraith", "will_o_wisp");
            Area(c, "frostreach", "Frostreach", 40, 23, 8, 25, "Snowfields where the footprints are too big.", "frost_giant");
            Area(c, "drakes_spire", "Drake's Spire", 55, 41, 5, 25, "The mountain at the edge of every map.", "elder_drake", "phoenix");
            Area(c, "astral_rift", "Astral Rift", 75, 41, 2, 25, "A tear in the sky above the Spire. Things keep climbing down.", "rift_stalker", "astral_titan");
        }
    }
}
