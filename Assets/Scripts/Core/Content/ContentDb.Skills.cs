using System;
using System.Collections.Generic;
using Lemrov.Util;

namespace Lemrov
{
    // Gathering and processing skills, their nodes and recipes.
    public static partial class ContentDb
    {
        static void GatheringSkills(GameContent c)
        {
            // ---- Gathering ----
            WoodcuttingSkill(c);
            MiningSkill(c);
            FishingSkill(c);
            ForagingSkill(c);
            HunterSkill(c);
            ThievingSkill(c);

            // ---- Sailing: a career in three ranks (Ranks.cs). Crew other people's ships for a wage, then sail a skiff
            // of your own (Crafting) and keep the cargo, then captain a ship: only a captain hires a crew. ----
            Sailing(c);

            // ---- Cartography: chart the world map tile by tile (Cartography.cs). After Sailing: the tower isle needs a ship. ----
            CartographySkill(c);

            // ---- Farming: plots that grow on their own while you do anything else (Game.Farm.cs) ----
            Farming(c);

            // ---- Husbandry: animals in pens, harvested on their own every few minutes (Game.Pens.cs). After Farming: they eat its crops. ----
            Husbandry(c);
        }

        /// <summary>Woodcutting: trees for logs and bark.</summary>
        static void WoodcuttingSkill(GameContent c)
        {
            var wc = Skill(c, "woodcutting", "Woodcutting", SkillKind.Gathering, "#79a85a", "#467e1e", "chop", "chop the ", "chop");
            wc.HowTo = "Chop trees for logs and bark. Logs feed Crafting (bows, staves, totems, boats), Fletching (arrows) and Devotion's pyres; bark feeds Inscription. Trees sometimes drop bird nests.";
            wc.Depletes = true;
            // Tree times are 13/9 (about 1.44x) of their first pass, XP per cut scaled to match: Melvor-like log rates
            // (a Normal Tree cut every 3.25s), XP per hour as before.
            Node(wc, "tree_normal", "Normal Tree", 1, 3.25, 11.6, "log_normal").Outputs.Add(new Drop("bird_nest", 1, 1, 0.005));
            Node(wc, "tree_birch", "Birch Tree", 5, 5.4, 18.7, "bark_birch"); // only birch bark: the low tier for Inscription
            Node(wc, "tree_oak", "Oak Tree", 15, 6.15, 24.6, "log_oak");
            Node(wc, "tree_willow", "Willow Tree", 24, 7.0, 31.9, "log_willow");
            // Hickory, mahogany and ebony: bows and staves for the tiers between the older woods (worn at 30, 50 and 70), and nothing else.
            Node(wc, "tree_hickory", "Hickory Tree", 34, 7.85, 41.0, "log_hickory");
            Node(wc, "tree_silverbark", "Silverbark Tree", 35, 7.95, 41.9, "bark_silver"); // only silverbark: for combination glyphs
            Node(wc, "tree_maple", "Maple Tree", 45, 8.3, 49.1, "log_maple");
            Node(wc, "tree_mahogany", "Mahogany Tree", 52, 9.0, 58.2, "log_mahogany");
            var yew = Node(wc, "tree_yew", "Yew Tree", 60, 9.75, 69.3, "log_yew");
            yew.Outputs.Add(new Drop("bird_nest", 1, 1, 0.01));
            Node(wc, "tree_ebony", "Ebony Tree", 70, 10.2, 82.2, "log_ebony");
            Node(wc, "tree_ironwood", "Ironwood Tree", 75, 10.45, 89.4, "log_ironwood");
            var elder = Node(wc, "tree_elderwood", "Elderwood Tree", 90, 11.2, 112.7, "log_elderwood");
            elder.Outputs.Add(new Drop("bird_nest", 1, 1, 0.02));
            // Every log tree, whatever its level, sometimes drops Basic Bark.
            foreach (var n in wc.Nodes)
                if (n.Outputs[0].ItemId.StartsWith("log_", StringComparison.Ordinal)) n.Outputs.Add(new Drop("bark_basic", 1, 1, BasicBarkChance));
        }

        /// <summary>Mining: ore, coal, the late rocks and one rock per gem. Each metal's ore opens by its Smithing bar's level
        /// (tin and iron a tier early: the first day's tutorial mines tin, and iron waits in the bank for its bar).</summary>
        static void MiningSkill(GameContent c)
        {
            var mining = Skill(c, "mining", "Mining", SkillKind.Gathering, "#b07a4f", "#96500f", "mine", "mine the ", "pickaxe");
            mining.HowTo = "Mine rocks for ore, coal, clay, sand and gems. Smithing smelts them into bars, the base of all metal gear.";
            mining.Depletes = true;
            Node(mining, "rock_copper", "Copper Rock", 1, 2.9, 6.4, "ore_copper");
            Node(mining, "rock_tin", "Tin Rock", 1, 2.9, 6.4, "ore_tin");
            Node(mining, "rock_clay", "Clay Rock", 1, 2.9, 5.8, "clay");
            Node(mining, "rock_iron", "Iron Rock", 10, 5.8, 19.9, "ore_iron");
            Node(mining, "rock_sand", "Sand Pit", 10, 4.35, 13.0, "sand");
            Node(mining, "rock_silver", "Silver Rock", 20, 5.8, 22.2, "ore_silver");
            // Coal isn't an ore: quick to dig (smelting eats 1 a bar) and the least XP per hour at its level.
            Node(mining, "rock_coal", "Coal Rock", 30, 2.9, 7.2, "coal");
            Node(mining, "rock_titanium", "Titanium Rock", 40, 9.4, 41.9, "ore_titanium");
            Node(mining, "rock_gold", "Gold Rock", 45, 5.8, 27.7, "ore_gold");
            Node(mining, "rock_duskite", "Duskite Rock", 50, 7.2, 36.0, "ore_duskite");
            // Starmetal rocks carry sapphires (the Vein and the Fallen Star too): the mined source of them past 60.
            var starsteel = Node(mining, "rock_starsteel", "Starsteel Rock", 60, 10.85, 66, "ore_starsteel");
            starsteel.Outputs.Add(new Drop("sapphire", 1, 1, 0.12));
            Node(mining, "rock_skyshard", "Skyshard Rock", 70, 8.65, 58, "ore_skyshard");
            Node(mining, "rock_aurorite", "Aurorite Rock", 80, 10.1, 74, "ore_aurorite");
            // Tier 10 opens by skill level alone (owner, 2026-12-25), like the Rift Bison and the Rift Cocoons.
            var riftVein = Node(mining, "rock_rift_vein", "Rift Vein", 90, 10.85, 87, "ore_astralite");
            riftVein.Outputs.Add(new Drop("diamond", 1, 1, 0.02));
            // Late rocks: no new metals, just more of what Smithing's top tiers eat, plus the only mined gems.
            var seam = Node(mining, "rock_deep_coal", "Deep Coal Seam", 80, 8.65, 26.0, "coal");
            seam.Outputs[0] = new Drop("coal", 3, 5);
            seam.Outputs.Add(new Drop("sapphire", 1, 1, 0.016));
            var vein = Node(mining, "rock_starsteel_vein", "Rich Starsteel Vein", 90, 11.55, 94.4, "ore_starsteel");
            vein.Outputs[0] = new Drop("ore_starsteel", 1, 2);
            vein.Outputs.Add(new Drop("sapphire", 1, 1, 0.03));
            var star = Node(mining, "rock_fallen_star", "Fallen Star", 99, 13.0, 113, "ore_starsteel");
            star.Outputs[0] = new Drop("ore_starsteel", 2, 3);
            star.Outputs.Add(new Drop("sapphire", 1, 2, 0.08));
            // Gem rocks: one per gem, a gem every swing (4.35s for amethyst up to 7.2s for diamond), worth about the ore of the level.
            foreach (var g in Gems)
            {
                var rock = Node(mining, g.Rock, g.RockName, g.Lvl, g.Sec, g.Xp, g.Id);
                rock.Outputs[0] = new Drop(g.Id, 1, 1, g.Chance);
                rock.Group = "Gem Rocks";
            }
            // Headers: the gem rocks above, everything else (ore, coal, the late rocks) under Core Ores.
            foreach (var n in mining.Nodes) if (n.Group == null) n.Group = "Core Ores";
        }

        /// <summary>Fishing: spots filed under Coast, River and Lake.</summary>
        static void FishingSkill(GameContent c)
        {
            var fishing = Skill(c, "fishing", "Fishing", SkillKind.Gathering, "#4f97bd", "#1a78b8", "fish", "fish at the ", "fish");
            fishing.HowTo = "Catch raw fish. Cooking turns them into food, which heals you in Combat.";
            // Spots are filed under the water they're in (NodeDef.Group): Coast, River, Lake, three each.
            Node(fishing, "spot_shrimp", "Shrimp Spot", 1, 3.95, 10.1, "raw_shrimp").Group = "Coast";
            Node(fishing, "spot_perch", "Perch Pond", 10, 6.15, 20.3, "raw_perch").Group = "Lake";
            Node(fishing, "spot_trout", "Trout Stream", 20, 7.95, 31.8, "raw_trout").Group = "River";
            // The coast spots wash up a little sand (Mining's Sand Pit is its home).
            var mackerel = Node(fishing, "spot_mackerel", "Mackerel Shoal", 30, 8.65, 40.4, "raw_mackerel");
            mackerel.Group = "Coast";
            mackerel.Outputs.Add(new Drop("sand", 1, 2, 0.08));
            Node(fishing, "spot_salmon", "Salmon Run", 40, 9.4, 50.6, "raw_salmon").Group = "River";
            Node(fishing, "spot_pike", "Pike Reeds", 45, 10.1, 56.3, "raw_pike").Group = "Lake";
            var seaBass = Node(fishing, "spot_sea_bass", "Sea Bass Rocks", 50, 10.45, 60.5, "raw_sea_bass");
            seaBass.Group = "Coast";
            seaBass.Outputs.Add(new Drop("sand", 1, 2, 0.08));
            // Clams, for the beards they hold on to the rock with: sea silk, tier 6's robes. A mackerel gets in the rake now and then.
            var clams = Node(fishing, "spot_clam_bed", "Clam Bed", 52, 10.6, 62.0, "clam_beard");
            clams.Group = "Coast";
            clams.Outputs.Add(new Drop("raw_mackerel", 1, 1, 0.15));
            clams.Outputs.Add(new Drop("sand", 1, 2, 0.08));
            Node(fishing, "spot_catfish", "Catfish Hole", 55, 10.85, 65.1, "raw_catfish").Group = "River";
            Node(fishing, "spot_glimmerfin", "Glimmerfin Pool", 60, 10.85, 69.4, "raw_glimmerfin").Group = "Lake";
            Node(fishing, "spot_sturgeon", "Sturgeon Deeps", 70, 11.55, 83.7, "raw_sturgeon").Group = "River";
            Node(fishing, "spot_moonray", "Moonray Shallows", 80, 11.9, 89.4, "raw_moonray").Group = "Coast";
            // Late spots, one per water: a richer sturgeon run, the anglerfish's trench, and a deep pool with a bit of everything.
            var falls = Node(fishing, "spot_sturgeon_falls", "Sturgeon Falls", 85, 11.55, 92.4, "raw_sturgeon");
            falls.Outputs[0] = new Drop("raw_sturgeon", 2, 3);
            falls.Group = "River";
            Node(fishing, "spot_anglerfish", "Abyssal Trench", 90, 11.9, 98.1, "raw_anglerfish").Group = "Coast";
            var pool = Node(fishing, "spot_leviathan_pool", "Leviathan's Pool", 99, 13.7, 115.4, "raw_anglerfish");
            pool.Outputs[0] = new Drop("raw_anglerfish", 1, 2);
            pool.Outputs.Add(new Drop("raw_moonray", 1, 1, 0.30));
            pool.Outputs.Add(new Drop("sapphire", 1, 1, 0.05));
            pool.Group = "Lake";
            // Maren's ferry landing: opens after The Lantern in the Reeds. More glimmerfin a cast, and now and then a moonray.
            var ferry = Node(fishing, "spot_ferry_landing", "Ferry Landing", 65, 10.85, 75.2, "raw_glimmerfin");
            ferry.Outputs[0] = new Drop("raw_glimmerfin", 1, 2);
            ferry.Outputs.Add(new Drop("raw_moonray", 1, 1, 0.08));
            ferry.RequiresQuest = "lantern_in_the_reeds";
            ferry.Group = "Lake";
        }

        /// <summary>Foraging: plants picked by hand, with weeds now and then on a new plant.</summary>
        static void ForagingSkill(GameContent c)
        {
            // ---- Foraging: plants picked by hand. Flax feeds Crafting's bowstrings; berries and mushrooms are food
            // that needs no cooking (a little weaker than fish of the same level); hedges give feathers.
            // A new plant's picks often turn up weeds instead; that fades out by proficiency 50 (ForageDef). ----
            var foraging = Skill(c, "foraging", "Foraging", SkillKind.Gathering, "#c97aa0", "#a34f7a", "forage", "forage the ", "forage");
            foraging.HowTo = "Pick plants by hand: flax for bowstrings and thread, cotton and rarer fibres for Sorcery robes, feathers, and berries and mushrooms you can eat without cooking. New plants often give weeds instead; that fades with proficiency and stops at " + GameRules.ForageCleanProficiency + ".";
            Node(foraging, "flax_patch", "Flax Patch", 1, 4.7, 13.0, "flax");
            Node(foraging, "berry_bush", "Berry Bush", 10, 6.85, 27.4, "wild_berries");
            Node(foraging, "cotton_bush", "Cotton Bush", 15, 5.4, 24.5, "cotton").Outputs[0] = new Drop("cotton", 1, 2);
            var hedge = Node(foraging, "nesting_hedge", "Nesting Hedge", 20, 5.8, 29.0, "feather");
            hedge.Outputs[0] = new Drop("feather", 3, 6);
            hedge.Outputs.Add(new Drop("bird_nest", 1, 1, 0.01));
            // The rarer fibres, one robe tier each (RobeTiers): thistledown, lotus stems, cocoons and nightbloom.
            Node(foraging, "thistle_patch", "Thistle Patch", 28, 7.5, 40.8, "thistledown");
            Node(foraging, "mushroom_ring", "Mushroom Ring", 35, 10.1, 60.6, "mushroom");
            Node(foraging, "lotus_pond", "Lotus Pond", 44, 8.6, 57.6, "lotus_stem");
            Node(foraging, "flax_field", "Flax Field", 50, 7.95, 60.7, "flax").Outputs[0] = new Drop("flax", 3, 5);
            Node(foraging, "sunfruit_bush", "Sunfruit Bush", 60, 11.2, 86.7, "sunfruit");
            Node(foraging, "moth_cocoons", "Moth Cocoons", 64, 10.4, 81.1, "moth_cocoon");
            var cliff = Node(foraging, "cliffside_nests", "Cliffside Nests", 70, 10.1, 80.8, "bird_nest"); // a nest every pick
            cliff.Outputs.Add(new Drop("feather", 4, 8));
            Node(foraging, "nightbloom_dell", "Nightbloom Dell", 72, 10.6, 85.9, "nightbloom");
            Node(foraging, "glowcap_hollow", "Glowcap Hollow", 80, 11.9, 102.4, "glowcap");
            // Woodcutting's silverbark, gathered wild: one a pick, ~62% of a woodcutter's rate (slowed with the trees) (CONTENT_RULES side sources).
            Node(foraging, "silverbark_thicket", "Silverbark Thicket", 90, 12.85, 119.9, "bark_silver");
            Node(foraging, "rift_cocoons", "Rift Cocoons", 90, 12.85, 120.4, "rift_cocoon");
            // The best raw food in the game, and now and then a sapphire tangled in the roots.
            var glade = Node(foraging, "starbloom_glade", "Starbloom Glade", 99, 14.1, 141.7, "starbloom");
            glade.Outputs.Add(new Drop("sapphire", 1, 1, 0.03));
            // Odda's henhouse: opens after The Hen Thief. Feathers from level 1, and now and then a nest in the straw.
            var henhouse = Node(foraging, "henhouse", "Henhouse", 1, 4.35, 11.6, "feather");
            henhouse.Outputs[0] = new Drop("feather", 2, 4);
            henhouse.Outputs.Add(new Drop("bird_nest", 1, 1, 0.01));
            henhouse.RequiresQuest = "hen_thief";
            // Junk chance at proficiency 1: trickier plants go wrong more often.
            foreach (var f in new[] { new { Id = "flax_patch", Junk = 0.30 }, new { Id = "berry_bush", Junk = 0.35 }, new { Id = "cotton_bush", Junk = 0.38 },
                new { Id = "nesting_hedge", Junk = 0.40 }, new { Id = "mushroom_ring", Junk = 0.45 }, new { Id = "flax_field", Junk = 0.50 },
                new { Id = "sunfruit_bush", Junk = 0.50 }, new { Id = "cliffside_nests", Junk = 0.55 }, new { Id = "glowcap_hollow", Junk = 0.55 },
                new { Id = "thistle_patch", Junk = 0.42 }, new { Id = "lotus_pond", Junk = 0.45 }, new { Id = "moth_cocoons", Junk = 0.50 },
                new { Id = "nightbloom_dell", Junk = 0.55 }, new { Id = "rift_cocoons", Junk = 0.60 },
                new { Id = "silverbark_thicket", Junk = 0.60 }, new { Id = "starbloom_glade", Junk = 0.60 },
                new { Id = "henhouse", Junk = 0.30 } })
                foraging.Node(f.Id).Forage = new ForageDef { JunkItemId = "weeds", JunkChance = f.Junk };
        }

        /// <summary>Thieving: pickpockets, chests, break-ins and heists, and its stealth items.</summary>
        static void ThievingSkill(GameContent c)
        {
            // ---- Thieving: pickpockets, chests, break-ins and heists. Fails knock your Stature down (teas restore it) and stun. ----
            // The coin skill: at 100% success each pickpocket earns about twice the best gathering node of its level
            // (Tools/Balance). XP per hour is in line with the other skills.
            var thieving = Skill(c, "thieving", "Thieving", SkillKind.Gathering, "#9a72c4", "#8748c0", "steal", "pickpocket the ", "pickpocket");
            thieving.HowTo = "Pickpocket townsfolk, pick chests (each try uses a lockpick from Smithing), break into buildings and, as Gang Boss, pull heists. The coin skill. Getting caught stuns you and costs Stature; at 0 you're knocked out for a while, so bring tea. Your stealth (level, proficiency of the mark, stealth gear you find and wear) against its perception sets the odds.";
            // Loot rolls only on success. Rarity comes from the chance (see Rarity.Of).
            // Four kinds of job (TheftKind), each under its own header. Cutpurse (1-39): pickpockets and chests;
            // Thief (40-59): break-ins too; Gang Boss (60+, Rank = Master): heists and the top job of every kind.
            // A chest uses up a lockpick (Smithing, one tier per metal) per attempt, caught or not, and pays in items.
            // A break-in takes longer and hits harder: materials and gems. A heist is a long job with the biggest
            // hits, for the biggest payout. XP per second follows the marks' curve (about 2.4 + 0.12 per level).
            var gangBoss = Ranks.Master;
            Mark(thieving, "npc_farmer", "Farmer", 1, 2.5, 6, 2, 10, 3, Coins(1, 1),
                new Drop("bread", 1, 1, 0.25), new Drop("feather", 2, 5, 0.3046), new Drop("log_normal", 1, 3, 0.235),
                new Drop("bird_nest", 1, 1, 0.0036), new Drop("potato_seed", 1, 3, 0.12), new Drop("onion_seed", 1, 2, 0.06),
                new Drop("cabbage_seed", 1, 1, 0.03));
            Chest(thieving, "chest_farmhouse", "Farmhouse Chest", 5, 3.0, 9, 3, 12, 3, "lockpick_copper", Coins(3, 8),
                new Drop("bread", 1, 2, 0.30), new Drop("potato_seed", 1, 3, 0.20), new Drop("onion_seed", 1, 3, 0.10),
                new Drop("cabbage_seed", 1, 2, 0.05), new Drop("bird_nest", 1, 1, 0.0043));
            Mark(thieving, "npc_fisherman", "Fisherman", 10, 3.0, 10, 4, 18, 3, Coins(2, 5),
                new Drop("raw_shrimp", 2, 4, 0.159), new Drop("feather", 3, 8, 0.2354), new Drop("shrimp", 1, 2, 0.08),
                new Drop("bird_nest", 1, 1, 0.0043));
            Chest(thieving, "chest_tackle_box", "Tackle Box", 15, 3.0, 13, 5, 22, 3, "lockpicks", Coins(3, 9),
                new Drop("raw_perch", 2, 4, 0.097), new Drop("feather", 5, 12, 0.1731), new Drop("raw_trout", 1, 3, 0.15),
                new Drop("bird_nest", 1, 1, 0.0043));
            Mark(thieving, "npc_guard", "Guard", 20, 3.0, 15, 6, 30, 4, Coins(3, 8),
                new Drop("bread", 1, 2, 0.25), new Drop("bar_bronze", 1, 2, 0.038), new Drop("bar_iron", 1, 1, 0.025),
                new Drop("bar_steel", 1, 1, 0.01), new Drop("wheat_seed", 1, 2, 0.08),
                new Drop("ore_copper", 1, 3, 0.465), new Drop("ore_iron", 1, 3, 0.161));
            Chest(thieving, "chest_guardhouse", "Guardhouse Chest", 28, 3.5, 20, 7, 35, 4, "lockpick_iron", Coins(7, 17),
                new Drop("bread", 2, 3, 0.25), new Drop("bar_iron", 1, 3, 0.05), new Drop("wheat_seed", 1, 3, 0.10),
                new Drop("bar_steel", 1, 2, 0.015), new Drop("amethyst", 1, 3, 0.044),
                new Drop("ore_iron", 1, 3, 0.188));
            Mark(thieving, "npc_merchant", "Merchant", 35, 3.5, 22, 8, 40, 4, Coins(7, 20),
                new Drop("coal", 2, 5, 0.208), new Drop("bar_iron", 1, 3, 0.03), new Drop("bar_steel", 1, 2, 0.012),
                new Drop("sapphire", 1, 1, 0.03), new Drop("gold_ring", 1, 1, 0.005), new Drop("pumpkin_seed", 1, 2, 0.06),
                new Drop("ore_iron", 1, 3, 0.188));
            Job(thieving, TheftKind.BreakIn, "breakin_townhouse", "Townhouse", 40, 8.0, 58, 15, 60, 5, Coins(27, 54),
                new Drop("cloth", 2, 4, 0.30), new Drop("thread", 3, 6, 0.25), new Drop("bar_steel", 1, 2, 0.03),
                new Drop("pumpkin_seed", 1, 3, 0.08), new Drop("sapphire", 1, 1, 0.068), new Drop("gold_ring", 1, 1, 0.01),
                new Drop("ore_iron", 1, 3, 0.429));
            Mark(thieving, "npc_courier", "Courier", 43, 3.5, 26, 9, 45, 4, Coins(11, 28),
                new Drop("bread", 1, 2, 0.25), new Drop("cloth", 1, 2, 0.15), new Drop("pumpkin_seed", 1, 2, 0.06),
                new Drop("sapphire", 1, 1, 0.03), new Drop("gold_ring", 1, 1, 0.008));
            Chest(thieving, "chest_strongbox", "Merchant's Strongbox", 45, 4.0, 31, 10, 50, 4, "lockpick_steel", Coins(23, 57),
                new Drop("bar_iron", 2, 4, 0.062), new Drop("bar_steel", 1, 3, 0.038), new Drop("pumpkin_seed", 1, 3, 0.10),
                new Drop("sapphire", 1, 1, 0.034), new Drop("gold_ring", 1, 1, 0.02),
                new Drop("ore_iron", 1, 3, 0.215));
            Job(thieving, TheftKind.BreakIn, "breakin_warehouse", "Warehouse", 47, 9.0, 72, 18, 75, 5, Coins(25, 47),
                new Drop("coal", 5, 10, 0.263), new Drop("ore_iron", 4, 8, 0.163), new Drop("log_willow", 4, 8, 0.13),
                new Drop("cloth", 2, 5, 0.15), new Drop("bar_duskite", 1, 1, 0.01),
                new Drop("ore_duskite", 1, 3, 0.386));
            Mark(thieving, "npc_noble", "Noble", 50, 4.0, 32, 12, 60, 5, Coins(12, 31),
                new Drop("bread", 2, 3, 0.30), new Drop("bar_steel", 1, 3, 0.025), new Drop("sapphire", 1, 1, 0.034),
                new Drop("gold_ring", 1, 1, 0.02), new Drop("moonmelon_seed", 1, 1, 0.05),
                new Drop("ore_iron", 1, 3, 0.215));
            Chest(thieving, "chest_noble_coffer", "Noble's Coffer", 54, 4.0, 36, 12, 62, 5, "lockpick_steel", Coins(24, 52),
                new Drop("bar_steel", 1, 3, 0.038), new Drop("sapphire", 1, 1, 0.034), new Drop("moonmelon_seed", 1, 2, 0.08),
                new Drop("emerald", 1, 1, 0.04), new Drop("gold_ring", 1, 1, 0.03),
                new Drop("ore_iron", 1, 3, 0.215));
            Job(thieving, TheftKind.BreakIn, "breakin_jeweller", "Jeweller's Shop", 55, 10.0, 90, 22, 90, 6, Coins(42, 94),
                new Drop("amethyst", 1, 3, 0.12), new Drop("sapphire", 1, 2, 0.056), new Drop("emerald", 1, 1, 0.06),
                new Drop("gold_ring", 1, 1, 0.05), new Drop("ruby", 1, 1, 0.01));
            Mark(thieving, "npc_banker", "Banker", 57, 4.0, 37, 14, 70, 5, Coins(17, 40),
                new Drop("bread", 2, 3, 0.25), new Drop("sapphire", 1, 1, 0.034), new Drop("moonmelon_seed", 1, 2, 0.05),
                new Drop("gold_ring", 1, 1, 0.02));
            Job(thieving, TheftKind.Heist, "heist_bank_vault", "Bank Vault", 62, 30.0, 295, 40, 200, 10, Coins(278, 555),
                new Drop("gold_ring", 1, 1, 0.10), new Drop("emerald", 1, 2, 0.14), new Drop("ruby", 1, 1, 0.02)).Rank = gangBoss;
            Mark(thieving, "npc_knight", "Knight", 65, 4.5, 45, 18, 90, 5, Coins(20, 46),
                new Drop("salmon", 1, 2, 0.25), new Drop("bar_steel", 1, 3, 0.038), new Drop("bar_duskite", 1, 2, 0.025),
                new Drop("sapphire", 1, 1, 0.041), new Drop("gold_ring", 1, 1, 0.01), new Drop("emberpepper_seed", 1, 1, 0.04),
                new Drop("ore_iron", 1, 3, 0.242), new Drop("ore_duskite", 1, 3, 0.194)).Rank = gangBoss;
            Job(thieving, TheftKind.BreakIn, "breakin_barracks", "Barracks Armoury", 68, 10.0, 106, 30, 130, 6, Coins(73, 135),
                new Drop("bar_steel", 2, 4, 0.075), new Drop("bar_duskite", 1, 2, 0.038), new Drop("emberpepper_seed", 1, 2, 0.05),
                new Drop("steel_sword", 1, 1, 0.04), new Drop("duskite_helmet", 1, 1, 0.01),
                new Drop("ore_iron", 1, 3, 0.536), new Drop("ore_duskite", 1, 3, 0.429)).Rank = gangBoss;
            Chest(thieving, "chest_footlocker", "Knight's Footlocker", 70, 4.5, 49, 20, 100, 5, "lockpick_duskite", Coins(28, 65),
                new Drop("salmon", 1, 3, 0.25), new Drop("bar_duskite", 1, 2, 0.038), new Drop("emerald", 1, 1, 0.031),
                new Drop("emberpepper_seed", 1, 2, 0.06), new Drop("gold_ring", 1, 1, 0.02),
                new Drop("ore_duskite", 1, 3, 0.194)).Rank = gangBoss;
            Job(thieving, TheftKind.Heist, "heist_wizard_tower", "Archmage's Tower", 78, 40.0, 470, 60, 260, 12, Coins(626, 1152),
                new Drop("sapphire", 2, 4, 0.12), new Drop("bar_starsteel", 1, 2, 0.038), new Drop("ruby", 1, 1, 0.25),
                new Drop("starwheat_seed", 1, 3, 0.10), new Drop("ember_cotton_seed", 1, 3, 0.10), new Drop("diamond", 1, 1, 0.033),
                new Drop("ore_starsteel", 4, 10, 0.709)).Rank = gangBoss;
            Mark(thieving, "npc_archmage", "Archmage", 80, 5.0, 58, 24, 120, 6, Coins(30, 70),
                new Drop("glimmerfin", 1, 2, 0.20), new Drop("sapphire", 1, 2, 0.030), new Drop("bar_starsteel", 1, 1, 0.012),
                new Drop("gold_ring", 1, 1, 0.02), new Drop("starwheat_seed", 1, 1, 0.04),
                new Drop("ore_starsteel", 1, 3, 0.31)).Rank = gangBoss;
            Job(thieving, TheftKind.BreakIn, "breakin_estate", "Noble Estate", 85, 12.0, 151, 40, 170, 7, Coins(96, 192),
                new Drop("emerald", 1, 2, 0.056), new Drop("ruby", 1, 1, 0.08), new Drop("starwheat_seed", 1, 2, 0.08), new Drop("ember_cotton_seed", 1, 2, 0.08),
                new Drop("gold_ring", 1, 1, 0.06), new Drop("diamond", 1, 2, 0.039)).Rank = gangBoss;
            Mark(thieving, "npc_treasurer", "Royal Treasurer", 90, 5.5, 72, 28, 140, 6, Coins(67, 132),
                new Drop("sapphire", 1, 3, 0.025), new Drop("gold_ring", 1, 1, 0.05), new Drop("bar_starsteel", 1, 2, 0.01),
                new Drop("moonray", 1, 1, 0.15), new Drop("starwheat_seed", 1, 2, 0.04),
                new Drop("ore_starsteel", 1, 3, 0.341)).Rank = gangBoss;
            Chest(thieving, "chest_royal_strongbox", "Royal Strongbox", 92, 5.5, 74, 30, 150, 6, "lockpick_starsteel", Coins(92, 183),
                new Drop("ruby", 1, 1, 0.034), new Drop("bar_starsteel", 1, 2, 0.025), new Drop("gold_ring", 1, 1, 0.05),
                new Drop("diamond", 1, 1, 0.026),
                new Drop("ore_starsteel", 1, 3, 0.341)).Rank = gangBoss;
            Job(thieving, TheftKind.Heist, "heist_royal_treasury", "Royal Treasury", 95, 60.0, 828, 80, 350, 15, Coins(1930, 3474),
                new Drop("gold_ring", 2, 4, 0.30), new Drop("ruby", 1, 2, 0.25), new Drop("diamond", 1, 1, 0.29),
                new Drop("starwheat_seed", 2, 4, 0.10), new Drop("moonray", 2, 4, 0.04)).Rank = gangBoss;

            StealthItems(c, thieving);
        }

        /// <summary>
        /// Thieving's stealth gear (Stealth.cs): each pickpocket mark, and a few chests and break-ins, rarely drop their
        /// own piece, one of each at most. Worn in its slot of your Thieving gear set (a pocket item in a pocket), it adds
        /// its Stealth on every job, so a full set builds up as you climb: early pieces are small and quick to find, later
        /// ones bigger and rarer, and every gear slot has at least one. The best piece for each slot lets level 99 and
        /// proficiency 99 beat every mark's perception. Wearing it needs the Thieving level of the job that drops it.
        /// Chance per success: one in (hours of successful attempts at base speed), raised by your stealth.
        /// </summary>
        static void StealthItems(GameContent c, SkillDef thieving)
        {
            var items = new[] {
                new { From = "npc_farmer", Id = "burlap_hood", N = "Burlap Hood", Slot = EquipSlot.Head, Stealth = 1, Hours = 0.75 },
                new { From = "chest_farmhouse", Id = "cutpurse_knife", N = "Cutpurse's Knife", Slot = EquipSlot.Weapon, Stealth = 1, Hours = 0.75 },
                new { From = "npc_fisherman", Id = "eelskin_gloves", N = "Eel-Skin Gloves", Slot = EquipSlot.Gloves, Stealth = 2, Hours = 1.0 },
                new { From = "npc_guard", Id = "shuttered_lantern", N = "Shuttered Lantern", Slot = EquipSlot.Shield, Stealth = 2, Hours = 1.25 },
                new { From = "chest_guardhouse", Id = "smoke_pellets", N = "Smoke Pellets", Slot = EquipSlot.Ammo, Stealth = 2, Hours = 1.25 },
                new { From = "npc_merchant", Id = "decoy_purse", N = "Decoy Purse", Slot = EquipSlot.Pocket, Stealth = 3, Hours = 1.5 },
                new { From = "breakin_townhouse", Id = "padded_breeches", N = "Padded Breeches", Slot = EquipSlot.Legs, Stealth = 3, Hours = 1.5 },
                new { From = "npc_courier", Id = "felt_slippers", N = "Felt Slippers", Slot = EquipSlot.Boots, Stealth = 3, Hours = 1.75 },
                new { From = "breakin_warehouse", Id = "shadowweave_vest", N = "Shadowweave Vest", Slot = EquipSlot.Body, Stealth = 4, Hours = 2.0 },
                new { From = "npc_noble", Id = "masquerade_mask", N = "Masquerade Mask", Slot = EquipSlot.Head, Stealth = 4, Hours = 2.0 },
                new { From = "npc_banker", Id = "forged_seal", N = "Forged Seal", Slot = EquipSlot.Ring, Stealth = 5, Hours = 2.5 },
                new { From = "npc_knight", Id = "midnight_cloak", N = "Midnight Cloak", Slot = EquipSlot.Cape, Stealth = 5, Hours = 3.0 },
                new { From = "npc_archmage", Id = "hushstone", N = "Hushstone", Slot = EquipSlot.Amulet, Stealth = 7, Hours = 3.5 },
                new { From = "npc_treasurer", Id = "shadow_key", N = "Shadow Key", Slot = EquipSlot.Pocket, Stealth = 8, Hours = 4.0 } };
            foreach (var t in items)
            {
                var job = thieving.Node(t.From);
                var it = Item(c, t.Id, t.N, ItemCategory.Equipment, 250 * t.Stealth);
                it.Equip = new EquipStats { Slot = t.Slot, SkillId = thieving.Id, Level = job.LevelRequired };
                it.Stealth = t.Stealth;
                it.Unique = true;
                c.StealthItemList.Add(it);
                job.Outputs.Add(new Drop(t.Id, 1, 1, Math.Round(job.ActionSeconds / (3600 * t.Hours), 6)));
            }
        }

        static void ProcessingSkills(GameContent c, List<GearRecipe> gearRecipes)
        {
            // ---- Processing (fed by gathering) ----
            var smithing = Skill(c, "smithing", "Smithing", SkillKind.Processing, "#d0663c", "#c23f1c", "smith", "smelt a ", "smith");
            smithing.HowTo = "Smelt ore into bars, then hammer bars into weapons and armour. Your main source of melee gear.";
            // A bar per armour tier, one every 10 levels (pure metal, then an alloy), plus silver and gold for jewellery.
            Recipe(smithing, "smelt_copper", "Copper Bar", 1, 2.9, 7.2, "bar_copper", new ItemStack("ore_copper", 1)).Group = "Copper";
            Recipe(smithing, "smelt_bronze", "Bronze Bar", 10, 5.8, 23.2, "bar_bronze", new ItemStack("ore_copper", 1), new ItemStack("ore_tin", 1)).Group = "Bronze";
            Recipe(smithing, "smelt_iron", "Iron Bar", 20, 5.8, 34.8, "bar_iron", new ItemStack("ore_iron", 1)).Group = "Iron";
            Recipe(smithing, "smelt_silver", "Silver Bar", 20, 5.8, 43.5, "bar_silver", new ItemStack("ore_silver", 1)).Group = "Silver";
            Recipe(smithing, "smelt_steel", "Steel Bar", 30, 8.65, 62.0, "bar_steel", new ItemStack("ore_iron", 1), new ItemStack("coal", 1)).Group = "Steel";
            Recipe(smithing, "smelt_titanium", "Titanium Bar", 40, 9.4, 82.4, "bar_titanium", new ItemStack("ore_titanium", 1)).Group = "Titanium";
            Recipe(smithing, "smelt_gold", "Gold Bar", 45, 5.8, 55.1, "bar_gold", new ItemStack("ore_gold", 1)).Group = "Gold";
            Recipe(smithing, "smelt_duskite", "Duskite Bar", 50, 10.1, 93.8, "bar_duskite", new ItemStack("ore_duskite", 1), new ItemStack("coal", 1)).Group = "Duskite";
            Recipe(smithing, "smelt_starsteel", "Starsteel Bar", 60, 10.85, 115.7, "bar_starsteel", new ItemStack("ore_starsteel", 1)).Group = "Starsteel";
            Recipe(smithing, "smelt_starforged", "Starforged Bar", 70, 11.55, 138.6, "bar_starforged", new ItemStack("ore_skyshard", 1), new ItemStack("coal", 1)).Group = "Starforged";
            Recipe(smithing, "smelt_aurorite", "Aurorite Bar", 80, 12.3, 160.6, "bar_aurorite", new ItemStack("ore_aurorite", 1), new ItemStack("coal", 1)).Group = "Aurorite";
            Recipe(smithing, "smelt_astralite", "Astralite Bar", 90, 13.0, 184.9, "bar_astralite", new ItemStack("ore_astralite", 1), new ItemStack("coal", 1)).Group = "Astralite";
            // Smelting keeps these times (RecipePace skips it): copper 2s, bronze and iron 4s, then steel 6s rising 0.5s a
            // tier to astralite 9s, each about as long as mining the bar's ore and coal. XP keeps each tier's XP per hour.
            foreach (var n in smithing.Nodes) if (n.Id.StartsWith("smelt_", StringComparison.Ordinal)) n.SceneVerb = "smelt"; // the furnace and crucible, not the anvil
            // Gear, ordered by level, after the bars they need. Time and XP come from the bars (ForgePace).
            foreach (var g in gearRecipes) Recipe(smithing, "smith_" + g.Item.Id, g.Item.Name, g.Level, 0, 0, g.Item.Id, new ItemStack(g.Bar, g.Bars)).Group = g.Group;

            var cooking = Skill(c, "cooking", "Cooking", SkillKind.Processing, "#d99a3f", "#a06210", "cook", "cook ", "cook");
            cooking.HowTo = "Cook raw fish, vegetables and meat into food that heals you in Combat, and brew foraged plants, farmed herbs and weeds into teas that restore your Stature while Thieving. Butcher Husbandry animals from your bank into raw meat and bones (and, from the big animals, a hide or the Golden Fleece): the meat comes double " + Util.Format.Percent(Lemrov.Butchery.StartChance) + " of the time at the recipe's level, " + Util.Format.Percent(Lemrov.Butchery.PerLevel) + " more per level past it, up to " + Util.Format.Percent(Lemrov.Butchery.MaxChance) + ", and a rare variant gives double everything. Meat cooks into dishes like fish. A new dish often burns into Burnt Food; that fades as your level and the recipe's proficiency grow. Teas never burn.";
            Recipe(cooking, "cook_shrimp", "Shrimp", 1, 2.0, 12, "shrimp", new ItemStack("raw_shrimp", 1));
            Recipe(cooking, "cook_perch", "Perch", 10, 2.2, 18, "perch", new ItemStack("raw_perch", 1));
            Recipe(cooking, "cook_trout", "Trout", 20, 2.5, 26, "trout", new ItemStack("raw_trout", 1));
            Recipe(cooking, "cook_mackerel", "Mackerel", 30, 2.8, 33, "mackerel", new ItemStack("raw_mackerel", 1));
            Recipe(cooking, "cook_salmon", "Salmon", 40, 3.0, 40, "salmon", new ItemStack("raw_salmon", 1));
            Recipe(cooking, "cook_pike", "Pike", 45, 3.1, 45, "pike", new ItemStack("raw_pike", 1));
            Recipe(cooking, "cook_sea_bass", "Sea Bass", 50, 3.2, 50, "sea_bass", new ItemStack("raw_sea_bass", 1));
            Recipe(cooking, "cook_catfish", "Catfish", 55, 3.4, 55, "catfish", new ItemStack("raw_catfish", 1));
            Recipe(cooking, "cook_glimmerfin", "Glimmerfin", 60, 3.5, 60, "glimmerfin", new ItemStack("raw_glimmerfin", 1));
            Recipe(cooking, "cook_sturgeon", "Sturgeon", 70, 3.8, 72, "sturgeon", new ItemStack("raw_sturgeon", 1));
            Recipe(cooking, "cook_moonray", "Moonray", 80, 4.0, 85, "moonray", new ItemStack("raw_moonray", 1));
            Recipe(cooking, "cook_fish_stew", "Hearty Fish Stew", 85, 4.2, 92, "fish_stew", new ItemStack("sturgeon", 1), new ItemStack("mushroom", 1), Dish);
            Recipe(cooking, "cook_anglerfish", "Anglerfish", 90, 4.3, 96, "anglerfish", new ItemStack("raw_anglerfish", 1));
            Recipe(cooking, "cook_glazed_moonray", "Glazed Moonray", 92, 4.5, 102, "glazed_moonray", new ItemStack("moonray", 1), new ItemStack("sunfruit", 1));
            Recipe(cooking, "cook_starfeast", "Starfeast Platter", 99, 5.0, 118, "starfeast",
                new ItemStack("moonray", 1), new ItemStack("glowcap", 1), new ItemStack("sunfruit", 1));
            foreach (var t in Teas) Recipe(cooking, "brew_" + t.Id, t.Name, t.Level, t.Seconds, t.Xp, t.Id, new ItemStack(t.Input, t.Amount));
            FarmDishes(c, cooking);
            EggAndMilkDishes(c, cooking);
            ButcheryRecipes(c, cooking); // Husbandry's animals into meat, and meat dishes
            // Every dish can burn (Burning.cs); teas and butchering can't.
            foreach (var n in cooking.Nodes) n.Burns = !n.Id.StartsWith("brew_") && n.Butchers == null;

            // ---- Crafting: turns logs, hides, cloth, bones, bars and gems into totems, gear, jewellery and workplaces ----
            var crafting = Skill(c, "crafting", "Crafting", SkillKind.Processing, "#5fb0a0", "#2f7f70", "carve", "craft ", "carve");
            crafting.HowTo = "Turn logs, flax, cotton, wool, hides, fabrics, feathers, bones, bars, gems, clay and sand into unstrung bows, bowstrings, blank staves, totems, leather and robes, jewellery, cooking dishes, vials and rank items (what other skills claim a rank with) like boats and the altar. Totems boost XP in other skills.";

            // ---- Fletching: bows and arrows for the Archery style, from logs, flax, feathers and bars ----
            var fletching = Skill(c, "fletching", "Fletching", SkillKind.Processing, "#b89a5a", "#806524", "fletch", "fletch ", "fletch");
            fletching.HowTo = "String the bows Crafting carves, and whittle arrows from logs and feathers, tipped with metal from bronze up. Every shot from a crafted bow uses an arrow: no arrows, no Archery.";
            CraftingRecipes(c, crafting, fletching);
            ArrowRecipes(c, fletching);

            // ---- Inscription: basic glyphs on bark, then Silverbark binds them into combination glyphs ----
            var inscription = Skill(c, "inscription", "Inscription", SkillKind.Processing, "#6f86d6", "#4a62b8", "inscribe", "inscribe ", "inscribe");
            inscription.HowTo = "Write basic magic glyphs on bark, bind them into stronger glyphs with Silverbark, and inscribe the blank staves Crafting carves. Sorcery spells burn glyphs as ammo: no glyphs, no Sorcery (except with the starter wand).";
            InscriptionRecipes(c, inscription);
            StaffInscriptions(c, inscription);
            MagicSpells(c);
            RobeRecipes(c, crafting);
            HunterGear(c, crafting);
            HunterSets(c, crafting);
            PotteryRecipes(c, crafting);
            Workplaces(c, crafting, smithing); // some take cloth
        }

        /// <summary>A strung bow's price: the unstrung bow and its string, plus Fletching's 15% share,
        /// so stringing earns something.</summary>
        static int StrungValue(int unstrung, int stringValue) { return (int)Math.Round((unstrung + stringValue) * 1.15); }

        /// <summary>
        /// Cartography: one survey node per terrain on the world map (WorldMap). A survey works the nearest tile of its
        /// terrain in reach (or the one the player picks); Cartography.SurveysAt(level) chart it (20 on Grassland) and open the land around it. A Surveyor's raft
        /// (Crafting) opens the lake; only a ship (Sailing's Captain rank) reaches the tower isle.
        /// </summary>
        static void CartographySkill(GameContent c)
        {
            var s = Skill(c, Cartography.SkillId, "Cartography", SkillKind.Gathering, "#8a9bb0", "#566a84", "survey", "chart the ", "survey");
            s.ForemanTitle = "Head Scout";
            s.HowTo = "Explore the land tile by tile on the world map. Each terrain has a survey node: a tile is charted after a number of surveys (20 on Grassland, more on higher land), which opens the land around it. Turn on Auto explore to go straight on to the next tile. "
                + "Every survey pays a few coins, charting a tile sometimes turns up more coins or a nest, and charted land can still be patrolled for XP. A raft (Crafting) takes you onto the lake.";
            foreach (var t in new[] {
                new { Id = "survey_grassland", N = "Grassland", T = 'G', Lvl = 1, Sec = 3.0, Xp = 8.0, Lo = 1, Hi = 2 },
                new { Id = "survey_farmland", N = "Farmland", T = 'A', Lvl = 5, Sec = 3.2, Xp = 11.0, Lo = 1, Hi = 3 },
                new { Id = "survey_kingswood", N = "Kingswood", T = 'F', Lvl = 10, Sec = 3.5, Xp = 14.0, Lo = 2, Hi = 4 },
                new { Id = "survey_river", N = "River Valley", T = 'R', Lvl = 15, Sec = 3.8, Xp = 17.0, Lo = 2, Hi = 5 },
                new { Id = "survey_copper_hills", N = "Copper Hills", T = 'C', Lvl = 20, Sec = 4.0, Xp = 20.0, Lo = 3, Hi = 6 },
                new { Id = "survey_marsh", N = "Hollow Marsh", T = 'M', Lvl = 25, Sec = 4.5, Xp = 24.0, Lo = 3, Hi = 7 },
                new { Id = "survey_troll_hills", N = "Troll Hills", T = 'H', Lvl = 30, Sec = 5.0, Xp = 28.0, Lo = 4, Hi = 8 },
                new { Id = "survey_pines", N = "Old-Growth Pines", T = 'P', Lvl = 35, Sec = 5.5, Xp = 32.0, Lo = 4, Hi = 9 },
                new { Id = "survey_lake", N = "Mirror Lake", T = 'L', Lvl = 40, Sec = 5.5, Xp = 36.0, Lo = 5, Hi = 10 },
                new { Id = "survey_sunken_coast", N = "Sunken Coast", T = 'U', Lvl = 45, Sec = 6.0, Xp = 40.0, Lo = 5, Hi = 11 },
                new { Id = "survey_lake_isle", N = "Lake Isle", T = 'K', Lvl = 50, Sec = 6.5, Xp = 45.0, Lo = 6, Hi = 12 },
                new { Id = "survey_crater", N = "Starfall Crater", T = 'X', Lvl = 60, Sec = 7.0, Xp = 52.0, Lo = 8, Hi = 15 },
                new { Id = "survey_whitepeaks", N = "Whitepeaks", T = 'S', Lvl = 70, Sec = 7.5, Xp = 60.0, Lo = 10, Hi = 18 },
                new { Id = "survey_tower_isle", N = "Tower Isle", T = 'Z', Lvl = 85, Sec = 8.5, Xp = 72.0, Lo = 14, Hi = 26 } })
            {
                var n = s.AddNode(new NodeDef { Id = t.Id, Name = t.N, LevelRequired = t.Lvl, ActionSeconds = t.Sec, Xp = t.Xp });
                n.Outputs.Add(Coins(t.Lo, t.Hi));
                n.Survey = new SurveyDef { Terrain = t.T, Surveys = Cartography.SurveysAt(t.Lvl) };
            }
            // The tower isle is out at sea: only a ship gets you there.
            s.Node("survey_tower_isle").Survey = new SurveyDef { Terrain = 'Z', Surveys = Cartography.SurveysAt(85), NeedsSkill = "sailing", NeedsRank = Ranks.Master, NeedsWhat = "a ship" };
            // Points of interest: a site on one tile, found by charting it, explored once by that terrain's node.
            // Bonus XP is ten of that node's surveys.
            foreach (var p in new[] {
                new { Id = TradingPost.PoiId, N = "Trading Post", V = "Find the trading post", C = 4, R = 12, Lvl = 3,
                    D = "Carts and a painted sign at a crossroads west of camp. Traders here deal in every skill's goods.", Rw = new[] { new Drop(ItemIds.Coins, 100, 100) } },
                new { Id = Shack.PoiId, N = "Abandoned Shack", V = "Explore the shack", C = 7, R = 10, Lvl = ShackLevel,
                    D = "A shack in the fields north-west of camp, roof holed, door hanging open. The walls are sound. Nobody has lived here in years.",
                    Rw = new[] { new Drop(ItemIds.Coins, 300, 300), new Drop("plank", 20, 20) } },
                new { Id = "poi_old_barn", N = "Old Barn", V = "Search the old barn", C = 12, R = 11, Lvl = 10,
                    D = "A leaning barn, door off its hinges. Something has been living in the hayloft.", Rw = new[] { new Drop(ItemIds.Coins, 250, 250), new Drop("wheat_seed", 5, 5) } },
                new { Id = "poi_watchtower", N = "Ruined Watchtower", V = "Climb the watchtower", C = 12, R = 10, Lvl = 12,
                    D = "A broken stone tower above the trees. From the top you can see half the kingdom.", Rw = new[] { new Drop(ItemIds.Coins, 400, 400), new Drop("bird_nest", 2, 2) } },
                new { Id = "poi_old_mill", N = "Old Mill", V = "Visit the old mill", C = 15, R = 6, Lvl = 18,
                    D = "The wheel still turns, but nobody has ground flour here in years.", Rw = new[] { new Drop(ItemIds.Coins, 300, 300), new Drop("bread", 10, 10) } },
                new { Id = "poi_sturgeon_falls", N = "Sturgeon Falls", V = "Follow the riverbank", C = 14, R = 7, Lvl = 20,
                    D = "Where the river drops over a ledge, big fish leap the falls.", Rw = new[] { new Drop("raw_sturgeon", 5, 5), new Drop("raw_salmon", 10, 10) } },
                new { Id = "poi_old_pits", N = "Old Pits", V = "Peer down the old pits", C = 7, R = 8, Lvl = 24,
                    D = "Shafts sunk by miners long gone. The seams below aren't worked out.", Rw = new[] { new Drop("coal", 25, 25), new Drop("ore_iron", 25, 25) } },
                new { Id = "poi_barrow", N = "Barrow Mound", V = "Enter the barrow", C = 17, R = 9, Lvl = 28,
                    D = "A grassy mound with a stone door. Old kings were buried with their gold.", Rw = new[] { new Drop(ItemIds.Coins, 800, 800), new Drop("gold_ring", 1, 1), new Drop("bones", 20, 20) } },
                new { Id = "poi_marsh_shrine", N = "Marsh Shrine", V = "Follow the marsh lights", C = 4, R = 7, Lvl = 30,
                    D = "Pale lights drift over the reeds and lead to a sunken shrine.", Rw = new[] { new Drop(ItemIds.Coins, 500, 500), new Drop("sapphire", 1, 1) } },
                new { Id = "poi_troll_cave", N = "Troll Cave", V = "Find the troll cave", C = 10, R = 5, Lvl = 36,
                    D = "A cave that smells of smoke and wet dog. The trolls keep what they dig up.", Rw = new[] { new Drop("hide_troll", 10, 10), new Drop("ore_duskite", 15, 15) } },
                new { Id = "poi_hermit", N = "Hermit's Hut", V = "Find the hermit", C = 3, R = 3, Lvl = 40,
                    D = "Deep in the pines lives a hermit who trades in odd things.", Rw = new[] { new Drop("log_yew", 30, 30), new Drop("emerald", 1, 1) } },
                new { Id = "poi_drowned_bell", N = "Drowned Bell", V = "Ring the drowned bell", C = 0, R = 12, Lvl = 50,
                    D = "At low tide the old bell tower rises out of the sea. Ring it and the tide gives something back.", Rw = new[] { new Drop(ItemIds.Coins, 2500, 2500), new Drop("gold_ring", 1, 1) } },
                new { Id = "poi_lake_cave", N = "Lakeheart Cave", V = "Enter the lake cave", C = 10, R = 7, Lvl = 55,
                    D = "A cave under the island, half full of glowing water.", Rw = new[] { new Drop("raw_glimmerfin", 15, 15), new Drop("ruby", 1, 1) } },
                new { Id = "poi_star_heart", N = "Heart of the Star", V = "Touch the heart of the star", C = 8, R = 2, Lvl = 65,
                    D = "At the bottom of the crater, the fallen star still glows warm.", Rw = new[] { new Drop("ore_starsteel", 25, 25), new Drop("diamond", 1, 1) } },
                new { Id = "poi_summit", N = "Whitepeak Summit", V = "Reach the summit", C = 12, R = 2, Lvl = 75,
                    D = "The highest point in the land. Someone left a cairn at the top.", Rw = new[] { new Drop(ItemIds.Coins, 5000, 5000), new Drop("diamond", 1, 1) } },
                new { Id = "poi_stormwatch", N = "Stormwatch Tower", V = "Climb the Stormwatch Tower", C = 18, R = 2, Lvl = 90,
                    D = "A lighthouse-tower on a rock at sea, lit by no one. The keeper's hoard is still inside.", Rw = new[] { new Drop(ItemIds.Coins, 10000, 10000), new Drop("bar_starsteel", 10, 10) } } })
            {
                int tile = WorldMap.Home(p.C, p.R);
                var node = Cartography.NodeFor(c, WorldMap.At(tile));
                var poi = new PoiDef { Id = p.Id, Name = p.N, Verb = p.V, Description = p.D, Tile = tile, Level = p.Lvl, Xp = node != null ? node.Xp * 10 : 0 };
                poi.Reward.AddRange(p.Rw);
                c.PoiList.Add(poi);
            }
            // Surveyor (40): your own raft, for the lake and everything past it.
            Career(c, s, "raft", "Walk the open country around Lemrov on foot.",
                "Pole your own raft out onto the lake, and range further afield.", "Hire scouts and a head scout to chart for you.",
                null, new[] { "Wanderer", "Surveyor", "Cartographer" });
        }

        static Drop Cargo(Drop d) { d.Cargo = true; return d; }

        static void Sailing(GameContent c)
        {
            var s = Skill(c, "sailing", "Sailing", SkillKind.Gathering, "#3f8fa8", "#23708a", "sail", "sail the ", "sail");
            s.ForemanTitle = "First Mate"; // the foreman at sea: sails a voyage you pick while you're ashore
            s.HowTo = "Start on the quay: dock chores (scrubbing, coiling rope, topping off the kegs, loading, tarring) pay a small wage until a ship takes you on at level 10. Then crew other people's boats for a wage as a deckhand, build a skiff (Crafting) to sail your own coastal runs, then a ship to captain long voyages and hire a crew. From Skipper, chart the sea on the Cartography map (Chart the Waters) and find new land.";
            Career(c, s, "skiff", "Crew other people's boats for a wage. The cargo isn't yours.",
                "Sail your own skiff on short runs and keep the cargo.",
                "Captain a ship on long voyages, and hire sailors and a First Mate (Shop).", "ship",
                new[] { "Deckhand", "Skipper", "Captain" });
            var deck = s.Ranks[Ranks.Apprentice];
            var skip = s.Ranks[Ranks.Practitioner];
            var capt = s.Ranks[Ranks.Master];

            Func<RankDef, string, string, int, double, double, Drop, NodeDef> voyage = (rank, id, name, lvl, sec, xp, pay) =>
            {
                var n = s.AddNode(new NodeDef { Id = id, Name = name, LevelRequired = lvl, ActionSeconds = sec, Xp = xp, Rank = rank.Index, Group = rank.Name });
                if (rank == skip) n.SceneVerb = "steer"; // the scene shows you at the tiller of your skiff
                if (rank == capt) n.SceneVerb = "ship"; // ...and your ship, its hired crew at their stations
                n.Outputs.Add(pay);
                return n;
            };
            // Sailing pays in coins and carries other skills' materials as cargo (Drop.Cargo). Rule: each material comes
            // in at 50-75% of the rate of its own skill's best node at the voyage's level (aimed at ~62%, at full speed,
            // no upgrades), so sailing feeds the other skills without replacing them. A sea chart rolls only the coins
            // and rare finds again, never the cargo. The SideSourceRates test holds the 75% ceiling.
            // Apprentice, first: dock chores (mockups/sailing-dock-chores). Menial work on the quay for a wage, before any
            // ship takes you on; now and then something turns up (side-source rule as the voyages).
            DockChore(s, "dock_scrub_deck", "Scrubbing the Deck", 1, 2.5, 6, Coins(1, 2));
            DockChore(s, "dock_coil_rope", "Coiling Rope", 2, 2.6, 7, Coins(1, 2));
            DockChore(s, "dock_top_off_kegs", "Topping Off the Kegs", 4, 2.8, 9, Coins(1, 3), new Drop(ItemIds.Coins, 2, 4, 0.1));
            DockChore(s, "dock_load_ship", "Loading the Ship", 6, 3.0, 10, Coins(1, 3));
            DockChore(s, "dock_tar_hull", "Tarring the Hull", 8, 3.2, 12, Coins(2, 3));
            // Then crew for a wage, and a share of the hold.
            voyage(deck, "crew_ferry", "Harbour Ferry Shiphand", 10, 3.5, 13, Coins(2, 4));
            // A share of the catch: the small fish a boat brings in at Fishing 15, together ~62% of a fisher's rate there.
            voyage(deck, "crew_fishing_boat", "Fishing Boat Shiphand", 15, 3.8, 16, Coins(2, 4))
                .Outputs.Add(Cargo(Drop.Random("Random fish", 1, 1, 0.78, "raw_shrimp", "raw_perch")));
            // A crate from the hold: one or two of a basic material, together ~62% of a copper-seam miner's rate there.
            voyage(deck, "crew_merchant_ship", "Merchant Ship Shiphand", 25, 4.0, 18, Coins(3, 6))
                .Outputs.Add(Cargo(Drop.Random(null, 1, 2, 0.83, "log_normal", "ore_copper", "ore_tin", "flax")));
            // Practitioner (your skiff): your own cargo, worth more than the wage.
            var coast = voyage(skip, "sail_coastal_run", "Coastal Run", 40, 4.5, 24, Drop.AsCargo("raw_trout", 1, 3, 0.194));
            coast.Outputs.Add(Drop.AsCargo("cotton", 2, 4, 0.2562));
            coast.Outputs.Add(Coins(2, 6));
            var islands = voyage(skip, "sail_island_hop", "Island Hop", 45, 5.0, 30, Drop.AsCargo("feather", 4, 10, 0.3462));
            islands.Outputs.Add(Drop.AsCargo("sunfruit", 1, 2, 0.1869));
            islands.Outputs.Add(Coins(3, 8));
            islands.Outputs.Add(new Drop("sapphire", 1, 1, 0.02));
            islands.Outputs.Add(new Drop("mint_seed", 1, 1, 0.02));
            var river = voyage(skip, "sail_river_trade", "River Trade", 50, 5.5, 37, Drop.AsCargo("log_maple", 1, 3, 0.215));
            river.Outputs.Add(Drop.AsCargo("coal", 2, 5, 0.367));
            river.Outputs.Add(Drop.AsCargo("ore_silver", 1, 3, 0.298));
            river.Outputs.Add(Coins(3, 8));
            river.Outputs.Add(Drop.AsCargo("bar_iron", 1, 2, 0.08));
            // Skipper: chart the sea on the Cartography map (Cartography.SeaTerrain), sounding a tile at a time like a survey.
            // Near waters by skiff; the deep sea needs a Captain's ship (Cartography.InReach). Reaching land across the
            // water is a landfall: Cartography can then survey it. Pays a wage of coins, no cargo.
            var chart = voyage(skip, Cartography.SeaNodeId, "Chart the Waters", 40, 5.0, 27, Coins(3, 8));
            chart.Survey = new SurveyDef { Terrain = Cartography.SeaTerrain, Surveys = Cartography.SurveysAt(40) };
            // Master (your ship): long voyages for late materials, and seeds from far-off gardens.
            var trade = voyage(capt, "sail_trade_route", "Trade Route", 60, 6.0, 45, Drop.AsCargo("raw_salmon", 1, 3, 0.215));
            trade.Outputs.Add(Drop.AsCargo("ore_gold", 1, 3, 0.291));
            trade.Outputs.Add(Coins(8, 18));
            trade.Outputs.Add(new Drop("sapphire", 1, 1, 0.027));
            trade.Outputs.Add(new Drop("sage_seed", 1, 1, 0.015));
            var isles = voyage(capt, "sail_far_isles", "Far Isles", 70, 7.0, 58, Drop.AsCargo("ore_duskite", 1, 3, 0.324));
            isles.Outputs.Add(Drop.AsCargo("raw_glimmerfin", 1, 3, 0.298));
            isles.Outputs.Add(Coins(15, 35));
            isles.Outputs.Add(new Drop("gold_ring", 1, 1, 0.02));
            isles.Outputs.Add(new Drop("thyme_seed", 1, 1, 0.015));
            var edge = voyage(capt, "sail_edge_of_map", "Edge of the Map", 85, 8.0, 72, Drop.AsCargo("ore_starsteel", 1, 3, 0.5));
            edge.Outputs.Add(Drop.AsCargo("raw_moonray", 1, 2, 0.284));
            edge.Outputs.Add(Coins(25, 55));
            edge.Outputs.Add(new Drop("sapphire", 1, 2, 0.024));
            edge.Outputs.Add(new Drop("gold_ring", 1, 1, 0.03));
            edge.Outputs.Add(new Drop("lavender_seed", 1, 1, 0.015));
        }

        /// <summary>
        /// Crafting: a feather totem (skilling XP) and a bone totem (combat XP) per log, an unstrung bow and a blank staff
        /// per log, the bowstring, metal amulets, the sapphire ring and Inscription Bark; and Fletching's bows (Archery): it
        /// strings each unstrung bow with a bowstring. Inscription finishes the staves (Sorcery): StaffInscriptions.
        /// Items are added here too, so the recipes and what they make stay together. Each recipe sits under a skill panel
        /// header (NodeDef.Group) by what it makes: Crafting's Bows, Staves, Totems, Bone Totems, Jewellery, Bark, Leather and
        /// Robes, then Pottery & Glass (PotteryRecipes), in that order (a group's place is where its first recipe is added); Fletching's Bows, then Arrows.
        /// </summary>
        static void CraftingRecipes(GameContent c, SkillDef crafting, SkillDef fletching)
        {
            // Bowstring: spun from Foraging's flax. Every bow needs one, so it sits with the bows.
            var bowstring = new ItemStack("bowstring", 1);
            int stringValue = c.Item("bowstring").SellValue;
            Recipe(crafting, "craft_bowstring", "Bowstring", 1, 2.0, 5, "bowstring", new ItemStack("flax", 1)).Group = "Bows";

            // Crude Bow and Crude Staff: plain logs, at level 1, so combat can start right away. Weaker than wooden.
            // Crafting carves every bow unstrung; Fletching strings it with a bowstring.
            int crudeValue = (int)Math.Round(4 * c.Item("log_normal").SellValue * 1.2);
            var crudeUnstrung = Item(c, "unstrung_crude_bow", "Unstrung Crude Bow", ItemCategory.Misc, crudeValue);
            Recipe(crafting, "craft_unstrung_crude_bow", crudeUnstrung.Name, 1, 2.5, 5, crudeUnstrung.Id, new ItemStack("log_normal", 4)).Group = "Bows";
            var crudeBow = Wear(Item(c, "crude_bow", "Crude Bow", ItemCategory.Equipment, StrungValue(crudeValue, stringValue)), EquipSlot.Weapon, 6, 2, 0, SkillIds.Ranged, 1);
            Recipe(fletching, "fletch_crude_bow", crudeBow.Name, 1, 2.0, 4, crudeBow.Id, new ItemStack(crudeUnstrung.Id, 1), bowstring).Group = "Bows";
            var crudeStaff = Wear(Item(c, "crude_staff", "Crude Staff", ItemCategory.Equipment, crudeValue), EquipSlot.Weapon, 4, 3, 0, SkillIds.Magic, 1);
            Recipe(crafting, "craft_crude_staff", crudeStaff.Name, 1, 3.0, 8, crudeStaff.Id, new ItemStack("log_normal", 4)).Group = "Staves";

            // Totems: one per wood and kind, carved in one step (30s for plain wood up to 10 minutes for elderwood; TotemXp is XP a second: counting the materials, Crafting's best) from 15 logs, feathers (skilling) or bones (combat) and the
            // wood's gem (none for plain wood). Better wood: bigger bonus (+5% to +20%) and more charges (500 to 2,000).
            // Ids from Totems.ItemId (totem_oak, bone_totem_oak); the old tiers II-V (totem_oak_3) load as these.
            var logs = new[] {
                new { Log = "log_normal", Id = "normal", N = "Wooden", Lvl = 1, Bonus = 0.05, Charges = 500, TotemXp = 6.0, Extra = 5, Gem = (string)null },
                new { Log = "log_oak", Id = "oak", N = "Oak", Lvl = 15, Bonus = 0.075, Charges = 750, TotemXp = 9.0, Extra = 6, Gem = "amethyst" },
                new { Log = "log_willow", Id = "willow", N = "Willow", Lvl = 30, Bonus = 0.10, Charges = 1000, TotemXp = 9.5, Extra = 8, Gem = "amethyst" },
                new { Log = "log_maple", Id = "maple", N = "Maple", Lvl = 45, Bonus = 0.125, Charges = 1250, TotemXp = 10.0, Extra = 10, Gem = "sapphire" },
                new { Log = "log_yew", Id = "yew", N = "Yew", Lvl = 60, Bonus = 0.15, Charges = 1500, TotemXp = 10.4, Extra = 12, Gem = "emerald" },
                new { Log = "log_ironwood", Id = "ironwood", N = "Ironwood", Lvl = 75, Bonus = 0.175, Charges = 1750, TotemXp = 10.8, Extra = 15, Gem = "ruby" },
                new { Log = "log_elderwood", Id = "elderwood", N = "Elderwood", Lvl = 90, Bonus = 0.20, Charges = 2000, TotemXp = 11.2, Extra = 20, Gem = "diamond" } };
            for (int w = 0; w < logs.Length; w++)
            {
                var t = logs[w];
                double sec = Totems.CraftSeconds[w];
                int logValue = c.Item(t.Log).SellValue;
                int gemValue = t.Gem != null ? c.Item(t.Gem).SellValue : 0;
                foreach (var kind in Totems.Kinds)
                {
                    bool combat = kind == TotemKind.Combat;
                    string extra = combat ? "bones" : "feather";
                    int nExtra = t.Extra * 2;
                    string id = Totems.ItemId(kind, t.Id);
                    int value = (int)Math.Round((Totems.Logs * logValue + nExtra * c.Item(extra).SellValue + gemValue) * 1.2);
                    var it = Item(c, id, t.N + (combat ? " Bone Totem" : " Totem"), ItemCategory.Misc, value);
                    it.Totem = new TotemDef { Kind = kind, XpBonus = t.Bonus, Charges = t.Charges, Gem = t.Gem };
                    // Bone totems unlock a few levels after the feather totem of the same wood.
                    int lvl = Math.Min(90, t.Lvl + (combat ? 3 : 0));
                    var inputs = new List<ItemStack> { new ItemStack(t.Log, Totems.Logs), new ItemStack(extra, nExtra) };
                    if (t.Gem != null) inputs.Add(new ItemStack(t.Gem, 1));
                    Recipe(crafting, "craft_" + id, it.Name, lvl, sec, Math.Round(t.TotemXp * sec), id, inputs.ToArray()).Group = combat ? "Bone Totems" : "Totems";
                }
            }

            // Bows and staves: a wood for every tier, the Astral pair above them, and Hunter's horn ones.
            WoodWeapons(c, crafting, fletching);
            HornWeapons(c, crafting, fletching);

            // Every piece of jewellery: one bar (or a gold ring) + one gem, 4s. Amulets: the gem of the metal's tier, made once both can be had, worn in the Amulet slot (combat level of the metal's gear).
            var amulets = new[] {
                new { M = "bronze", N = "Bronze", Lvl = 20, Gem = "amethyst", Acc = 2, Str = 1, Wear = 1, Xp = 40.0 },
                new { M = "iron", N = "Iron", Lvl = 25, Gem = "amethyst", Acc = 4, Str = 2, Wear = 10, Xp = 60.0 },
                new { M = "steel", N = "Steel", Lvl = 40, Gem = "sapphire", Acc = 6, Str = 3, Wear = 20, Xp = 80.0 },
                new { M = "duskite", N = "Duskite", Lvl = 55, Gem = "emerald", Acc = 9, Str = 5, Wear = 40, Xp = 95.0 },
                new { M = "starsteel", N = "Starsteel", Lvl = 70, Gem = "ruby", Acc = 12, Str = 7, Wear = 60, Xp = 110.0 },
                new { M = "aurorite", N = "Aurorite", Lvl = 85, Gem = "diamond", Acc = 15, Str = 9, Wear = 80, Xp = 130.0 } };
            foreach (var a in amulets)
            {
                string bar = "bar_" + a.M;
                var it = Wear(Item(c, a.M + "_amulet", a.N + " Amulet", ItemCategory.Equipment, (int)Math.Round((c.Item(bar).SellValue + c.Item(a.Gem).SellValue) * 1.15)),
                    EquipSlot.Amulet, a.Acc, a.Str, 0, null, a.Wear);
                Recipe(crafting, "craft_" + it.Id, it.Name, a.Lvl, 4.0, a.Xp, it.Id, new ItemStack(bar, 1), new ItemStack(a.Gem, 1)).Group = "Jewellery";
            }
            // A gold ring from a gold bar (Smithing 45), so rings no longer wait on a lucky find (bird nests, monsters and thieving still give them).
            Recipe(crafting, "craft_gold_ring", "Gold Ring", 45, 4.0, 40, "gold_ring", new ItemStack("bar_gold", 1)).Group = "Jewellery";
            // Rings: a gold ring set with a gem, one per gem (GemDef.Ring*).
            foreach (var g in Gems)
            {
                var ring = Wear(Item(c, g.Id + "_ring", g.N + " Ring", ItemCategory.Equipment, (int)Math.Round((c.Item("gold_ring").SellValue + g.Value) * 1.15)),
                    EquipSlot.Ring, g.RingAcc, g.RingStr, g.RingDef, null, g.RingWear);
                Recipe(crafting, "craft_" + ring.Id, ring.Name, g.RingLvl, 4.0, g.RingXp, ring.Id, new ItemStack("gold_ring", 1), new ItemStack(g.Id, 1)).Group = "Jewellery";
            }
            // Skilling jewellery (Jewellery): per gem a silver and a gold band (speed) and pendant (XP), each one bar + the gem.
            foreach (var jg in JewelGems)
                foreach (var metal in new[] { new { M = "silver", N = "Silver", Lvl = jg.Silver, V = SilverJewelBonus }, new { M = "gold", N = "Gold", Lvl = jg.Gold, V = GoldJewelBonus } })
                    foreach (var kind in new[] { JewelKind.Speed, JewelKind.Xp })
                    {
                        bool band = kind == JewelKind.Speed;
                        const int bars = 1;
                        string bar = "bar_" + metal.M, gemName = c.Item(jg.Gem).Name;
                        var it = Wear(Item(c, metal.M + "_" + jg.Gem + (band ? "_band" : "_pendant"), metal.N + " " + gemName + (band ? " Band" : " Pendant"), ItemCategory.Equipment,
                            (int)Math.Round((bars * c.Item(bar).SellValue + c.Item(jg.Gem).SellValue) * 1.15)), Jewellery.SlotOf(kind), 0, 0, 0, null, 1);
                        it.Jewel = new JewelDef { Skills = jg.Skills, Kind = kind, Value = metal.V };
                        Recipe(crafting, "craft_" + it.Id, it.Name, metal.Lvl, 4.0, 35 + metal.Lvl * (band ? 0.6 : 0.8), it.Id, new ItemStack(bar, bars), new ItemStack(jg.Gem, 1)).Group = "Skilling Jewellery";
                    }
            // Basic Bark from any tree, flattened and trimmed into the middle Inscription tier.
            Recipe(crafting, "craft_bark_inscription", "Inscription Bark", 1, 2.0, 6, "bark_inscription", new ItemStack("bark_basic", 1)).Group = "Bark";

            // Archery leather: hides (1 coif, gloves or boots, 2 chaps, 3 body) + one thread spun from flax. Less defence than plate.
            var spin = Recipe(crafting, "craft_thread", "Thread", 1, 2.0, 5, "thread", new ItemStack("flax", 1));
            spin.Group = "Leather";
            // Husbandry's wool spins into thread too, two from each (Game.SetMaterial picks it).
            spin.Materials.Add(new MaterialOption("flax", 1));
            spin.Materials.Add(new MaterialOption("wool", 2));
            int thread = c.Item("thread").SellValue;
            var leatherPieces = new[] {
                new { Id = "coif", N = "Coif", Slot = EquipSlot.Head, Hides = 1, P = 0, Up = 0 },
                new { Id = "gloves", N = "Gloves", Slot = EquipSlot.Gloves, Hides = 1, P = 3, Up = 0 },
                new { Id = "boots", N = "Boots", Slot = EquipSlot.Boots, Hides = 1, P = 4, Up = 1 },
                new { Id = "chaps", N = "Chaps", Slot = EquipSlot.Legs, Hides = 2, P = 2, Up = 1 },
                new { Id = "body", N = "Body", Slot = EquipSlot.Body, Hides = 3, P = 1, Up = 2 } };
            foreach (var t in LeatherTiers)
                foreach (var p in leatherPieces)
                {
                    var from = new List<ItemStack> { new ItemStack(t.Hide, p.Hides) };
                    from.Add(new ItemStack("thread", 1));
                    var it = Wear(Item(c, t.Id + "_" + p.Id, t.N + " " + p.N, ItemCategory.Equipment, (int)Math.Round((p.Hides * t.HideValue + thread) * 1.2)), p.Slot,
                        (int)Math.Round(ArmourAcc[p.P] * t.Mult), (int)Math.Round(ArmourStr[p.P] * t.Mult), (int)Math.Round(SetDef[p.P] * LeatherDef * t.Mult * t.DefMult), SkillIds.Ranged, t.Wear, t.Tier);
                    Recipe(crafting, "craft_" + it.Id, it.Name, t.Craft + p.Up, LeatherSecondsPer * p.Hides, t.Xp * p.Hides, it.Id, from.ToArray()).Group = "Leather";
                }
        }

        /// <summary>
        /// Archery and Sorcery weapons: 8 logs + feathers (bow) or bones (staff), one of each per wood and a wood for every ten levels, so the
        /// basic range is all skilling (the owner's rule). Bows are made at the level that fells the wood, staves 2 later. Bows are accurate, staves
        /// hit hard. Bonuses are the wooden one's times the tier's Mult: a metal sword's at 1, 10, 20, 40, 60, 80 and 90, and at 30, 50 and 70 that of
        /// Hunter's horn weapons (<see cref="HornWeapons"/>), which cost far more work and save ammo on top.
        /// </summary>
        static void WoodWeapons(GameContent c, SkillDef crafting, SkillDef fletching)
        {
            var bowstring = new ItemStack("bowstring", 1);
            int stringValue = c.Item("bowstring").SellValue;
            foreach (var t in new[] {
                new { Id = "normal", N = "Wooden", Lvl = 1, Wear = 1, Mult = 1.0, Xp = 10.0, Extra = 5 },
                new { Id = "oak", N = "Oak", Lvl = 15, Wear = 10, Mult = 1.75, Xp = 14.0, Extra = 6 },
                new { Id = "willow", N = "Willow", Lvl = 24, Wear = 20, Mult = 2.75, Xp = 16.0, Extra = 8 },
                new { Id = "hickory", N = "Hickory", Lvl = 34, Wear = 30, Mult = 3.4, Xp = 19.5, Extra = 9 },
                new { Id = "maple", N = "Maple", Lvl = 45, Wear = 40, Mult = 4.0, Xp = 23.0, Extra = 10 },
                new { Id = "mahogany", N = "Mahogany", Lvl = 52, Wear = 50, Mult = 4.75, Xp = 25.5, Extra = 11 },
                new { Id = "yew", N = "Yew", Lvl = 60, Wear = 60, Mult = 5.5, Xp = 28.0, Extra = 12 },
                new { Id = "ebony", N = "Ebony", Lvl = 70, Wear = 70, Mult = 6.25, Xp = 30.0, Extra = 14 },
                new { Id = "ironwood", N = "Ironwood", Lvl = 75, Wear = 80, Mult = 7.0, Xp = 31.0, Extra = 15 },
                new { Id = "elderwood", N = "Elderwood", Lvl = 90, Wear = 90, Mult = 9.5, Xp = 33.0, Extra = 20 } })
            {
                string log = "log_" + t.Id;
                foreach (var k in new[] {
                    new { Id = "bow_", N = " Bow", Skill = SkillIds.Ranged, Extra = "feather", Acc = 10, Str = 3, Lvl = Math.Max(5, t.Lvl), G = "Bows" },
                    new { Id = "staff_", N = " Staff", Skill = SkillIds.Magic, Extra = "bones", Acc = 6, Str = 5, Lvl = Math.Max(7, t.Lvl + 2), G = "Staves" } })
                {
                    bool isBow = k.Skill == SkillIds.Ranged;
                    int value = (int)Math.Round((8 * c.Item(log).SellValue + t.Extra * c.Item(k.Extra).SellValue) * 1.2);
                    var it = Wear(Item(c, k.Id + t.Id, t.N + k.N, ItemCategory.Equipment, isBow ? StrungValue(value, stringValue) : value), EquipSlot.Weapon,
                        (int)Math.Round(k.Acc * t.Mult), (int)Math.Round(k.Str * t.Mult), 0, k.Skill, t.Wear);
                    var wood = new[] { new ItemStack(log, 8), new ItemStack(k.Extra, t.Extra) };
                    if (!isBow)
                    {
                        // A staff: Crafting carves it blank (most of the XP), Inscription writes its glyphs (StaffInscriptions).
                        var blank = Item(c, "blank_" + it.Id, "Blank " + it.Name, ItemCategory.Misc, value);
                        Recipe(crafting, "craft_" + blank.Id, blank.Name, k.Lvl, 4.0, t.Xp * 1.5, blank.Id, wood).Group = k.G;
                        continue;
                    }
                    // A bow: Crafting carves it unstrung (most of the XP), Fletching strings it.
                    var unstrung = Item(c, "unstrung_" + it.Id, "Unstrung " + it.Name, ItemCategory.Misc, value);
                    Recipe(crafting, "craft_" + unstrung.Id, unstrung.Name, k.Lvl, 3.0, t.Xp, unstrung.Id, wood).Group = k.G;
                    Recipe(fletching, "fletch_" + it.Id, it.Name, k.Lvl, 2.5, t.Xp * 0.75, it.Id, new ItemStack(unstrung.Id, 1), bowstring).Group = k.G;
                }
            }
            // The Astral Bow and Staff (worn at 95, above every other piece): elderwood carved around astralite bars from the Astral Rift, then
            // strung (Fletching) or inscribed with soul glyphs (Inscription, StaffInscriptions) like the others.
            const double astralMult = 10.75, astralXp = 35;
            foreach (var k in new[] {
                new { Id = "bow_astral", N = "Astral Bow", Skill = SkillIds.Ranged, Extra = "feather", Acc = 10, Str = 3, Lvl = 97, G = "Bows" },
                new { Id = "staff_astral", N = "Astral Staff", Skill = SkillIds.Magic, Extra = "bones", Acc = 6, Str = 5, Lvl = 98, G = "Staves" } })
            {
                bool isBow = k.Skill == SkillIds.Ranged;
                var wood = new[] { new ItemStack("log_elderwood", 8), new ItemStack("bar_astralite", 3), new ItemStack(k.Extra, 20) };
                int value = (int)Math.Round((8 * c.Item("log_elderwood").SellValue + 3 * c.Item("bar_astralite").SellValue + 20 * c.Item(k.Extra).SellValue) * 1.2);
                var it = Wear(Item(c, k.Id, k.N, ItemCategory.Equipment, isBow ? StrungValue(value, stringValue) : value), EquipSlot.Weapon,
                    (int)Math.Round(k.Acc * astralMult), (int)Math.Round(k.Str * astralMult), 0, k.Skill, 95);
                var part = Item(c, (isBow ? "unstrung_" : "blank_") + k.Id, (isBow ? "Unstrung " : "Blank ") + k.N, ItemCategory.Misc, value);
                Recipe(crafting, "craft_" + part.Id, part.Name, k.Lvl, isBow ? 3.0 : 4.0, isBow ? astralXp : astralXp * 1.5, part.Id, wood).Group = k.G;
                if (isBow) Recipe(fletching, "fletch_" + it.Id, it.Name, k.Lvl, 2.5, astralXp * 0.75, it.Id, new ItemStack(part.Id, 1), bowstring).Group = k.G;
            }
        }

        /// <summary>
        /// Fletching: Archery ammo (<see cref="Arrows"/>), a bow fires one per shot. Wooden arrows are plain logs and
        /// feathers at Fletching 1; the rest tip a tier's logs with a bar (the last two use starsteel on the two best woods). At 60, 75
        /// and 90 a Hunter's fang does for the bar: barbed arrows hit about 20% softer but bleed (ArrowDef.Bleed). They sit before
        /// the metal arrow of their level in the list, so a bow picks the metal one by itself (Arrows.Best). Bonuses track the spell of the same level: Archery's lower damage and quicker shots give each
        /// point the same damage per second as a spell's.
        /// </summary>
        static void ArrowRecipes(GameContent c, SkillDef fletching)
        {
            TrainingArrow(c); // shop-only, below wooden (ContentDb.Training.cs)
            foreach (var t in new[] {
                new { Id = "wooden", N = "Wooden", Bar = "", Log = "log_normal", Lvl = 1, Craft = 1, Max = 3, Acc = 3, Xp = 4.0, Out = 5 },
                new { Id = "bronze", N = "Bronze", Bar = "bar_bronze", Log = "log_normal", Lvl = 5, Craft = 5, Max = 5, Acc = 5, Xp = 8.0, Out = 10 },
                new { Id = "iron", N = "Iron", Bar = "bar_iron", Log = "log_oak", Lvl = 10, Craft = 12, Max = 7, Acc = 7, Xp = 14.0, Out = 10 },
                new { Id = "steel", N = "Steel", Bar = "bar_steel", Log = "log_willow", Lvl = 20, Craft = 30, Max = 10, Acc = 9, Xp = 24.0, Out = 10 },
                new { Id = "duskite", N = "Duskite", Bar = "bar_duskite", Log = "log_maple", Lvl = 40, Craft = 45, Max = 17, Acc = 14, Xp = 40.0, Out = 10 },
                new { Id = "barbed_yew", N = "Barbed Yew", Bar = "fang", Log = "log_yew", Lvl = 60, Craft = 60, Max = 22, Acc = 20, Xp = 42.0, Out = 10 },
                new { Id = "starsteel", N = "Starsteel", Bar = "bar_starsteel", Log = "log_yew", Lvl = 60, Craft = 60, Max = 28, Acc = 20, Xp = 42.0, Out = 10 },
                new { Id = "barbed_ironwood", N = "Barbed Ironwood", Bar = "fang", Log = "log_ironwood", Lvl = 75, Craft = 75, Max = 32, Acc = 26, Xp = 48.0, Out = 10 },
                new { Id = "ironwood", N = "Ironwood", Bar = "bar_starsteel", Log = "log_ironwood", Lvl = 75, Craft = 75, Max = 40, Acc = 26, Xp = 48.0, Out = 10 },
                new { Id = "barbed_elderwood", N = "Barbed Elderwood", Bar = "fang", Log = "log_elderwood", Lvl = 90, Craft = 90, Max = 43, Acc = 30, Xp = 55.0, Out = 10 },
                new { Id = "elderwood", N = "Elderwood", Bar = "bar_starsteel", Log = "log_elderwood", Lvl = 90, Craft = 90, Max = 54, Acc = 30, Xp = 55.0, Out = 10 } })
            {
                int feathers = t.Bar == "" ? 1 : 2;
                // Never worth less than what went in (rounding once made bronze arrows lose coins).
                int inputs = c.Item(t.Log).SellValue + feathers * c.Item("feather").SellValue + (t.Bar == "" ? 0 : c.Item(t.Bar).SellValue);
                var it = Item(c, "arrow_" + t.Id, t.N + " Arrow", ItemCategory.Misc, Math.Max((int)Math.Round(inputs * 1.2 / t.Out), (int)Math.Ceiling((double)inputs / t.Out)));
                it.Arrow = new ArrowDef { Level = t.Lvl, MaxHit = t.Max, Accuracy = t.Acc, Bleed = t.Bar == "fang" ? 0.04 : 0 };
                c.ArrowList.Add(it);
                var r = Recipe(fletching, "fletch_" + it.Id, it.Name, t.Craft, t.Bar == "" ? 2.0 : 2.5, t.Xp, it.Id, new ItemStack(t.Log, 1), new ItemStack("feather", feathers));
                if (t.Bar != "") r.Inputs.Insert(0, new ItemStack(t.Bar, 1));
                r.Outputs[0] = new Drop(it.Id, t.Out, t.Out);
                r.Group = "Arrows";
            }
        }

        /// <summary>How each recipe is worked in Crafting's scene (NodeDef.SceneVerb; its motions: Tools/ArtGen art/craft_bench.py).</summary>
        static void CraftScenes(SkillDef crafting)
        {
            foreach (var n in crafting.Nodes) n.SceneVerb = CraftVerb(n);
        }

        /// <summary>Fletching's two kinds of bench work (Tools/ArtGen art/fletch_bench.py): a bow is strung, an arrow whittled, feathered and tipped.</summary>
        static void FletchScenes(SkillDef fletching)
        {
            foreach (var n in fletching.Nodes) n.SceneVerb = n.Group == "Arrows" ? "fletch_arrow" : "fletch_bow";
        }

        /// <summary>By what the recipe makes (craft_bench.py kind() says the same): thrown on the wheel, blown, sewn, stitched
        /// from hide, hammered, else carved.</summary>
        static string CraftVerb(NodeDef n)
        {
            string i = n.Id.Substring("craft_".Length);
            if (i == "cooking_dish") return "craft_clay";
            if (i == "molten_glass" || i == VialId) return "craft_glass";
            if (i == "bowstring" || i == "thread" || n.Group == "Robes") return "craft_cloth";
            if (i == "bellows" || n.Group == "Leather" || n.Group == HunterGearGroup || n.Group == HunterSetGroup) return "craft_leather";
            if (n.Group == "Jewellery" || n.Group == "Skilling Jewellery") return "craft_jewel";
            return "craft_wood";
        }

        /// <summary>The station a recipe is cooked at in Cooking's scene (NodeDef.SceneVerb; cook_station.py recipe() says the same): the
        /// tea table, the butcher's block, the brick oven, the cauldron, else a pan on the range.</summary>
        static string CookVerb(NodeDef n)
        {
            if (n.Butchers != null) return "cook_block";
            if (n.Id.StartsWith("brew_", StringComparison.Ordinal)) return "cook_tea";
            string i = n.Id.Substring("cook_".Length);
            if (i == "custard" || i == "starbread" || i == "baked_potato" || i.EndsWith("_pie", StringComparison.Ordinal)) return "cook_oven";
            foreach (var pot in new[] { "cheese", "_soup", "_stew", "_curry" }) if (i.EndsWith(pot, StringComparison.Ordinal)) return "cook_pot";
            return "cook_pan";
        }

        /// <summary>How each recipe is worked over Inscription's altar (Tools/ArtGen art/scribe_altar.py kind() says the same): runes
        /// climbing a staff, bark bleached into a sheet, else a sign burned into bark.</summary>
        static string ScribeVerb(NodeDef n)
        {
            if (n.Id == "inscribe_parchment") return "scribe_sheet";
            return n.Id.StartsWith("inscribe_staff_", StringComparison.Ordinal) ? "scribe_staff" : "scribe_glyph";
        }

        /// <summary>Crafting's Pottery & Glass: the cooking dish from clay, and vials from sand.</summary>
        static void PotteryRecipes(GameContent c, SkillDef crafting)
        {
            // Pottery & Glass: Mining's clay shaped into the dish Cooking's soups, stews and pies need; its sand melted
            // into glass and blown into vials (cheaper than the Herblore shop's).
            Recipe(crafting, "craft_cooking_dish", "Cooking Dish", 1, 2.5, 6, "cooking_dish", new ItemStack("clay", 1)).Group = "Pottery & Glass";
            Recipe(crafting, "craft_molten_glass", "Molten Glass", 10, 2.5, 10, "molten_glass", new ItemStack("sand", 1)).Group = "Pottery & Glass";
            Recipe(crafting, "craft_vial", "Empty Vial", 12, 2.5, 12, VialId, new ItemStack("molten_glass", 1)).Group = "Pottery & Glass";
        }

        /// <summary>Crafting's Robes: the fabrics it weaves, then the Sorcery armour sewn from every tier's fabric.</summary>
        static void RobeRecipes(GameContent c, SkillDef crafting)
        {
            // Sorcery robes: one fabric per tier (1 hat, gloves or boots, 2 bottom, 3 top) + one thread, as leather takes hides. The least
            // defence of the three armour kinds. Every fabric is woven here first, a level or so before its hat.
            foreach (var t in RobeTiers)
                Recipe(crafting, "craft_" + t.Cloth, t.ClothName, t.Weave, 2.5, t.WeaveXp, t.Cloth, new ItemStack(t.Fibre, t.Fibres)).Group = "Robes";
            // Hunter's fur felts into cloth too, three from every two (Game.SetMaterial picks it).
            var weave = crafting.Node("craft_cloth");
            weave.Materials.Add(new MaterialOption("cotton", 1));
            weave.Materials.Add(new MaterialOption("fur", 3));
            int thread = c.Item("thread").SellValue;
            var robePieces = new[] {
                new { Id = "hat", N = "Hat", Slot = EquipSlot.Head, Cloth = 1, P = 0, Up = 0 },
                new { Id = "gloves", N = "Gloves", Slot = EquipSlot.Gloves, Cloth = 1, P = 3, Up = 0 },
                new { Id = "boots", N = "Boots", Slot = EquipSlot.Boots, Cloth = 1, P = 4, Up = 1 },
                new { Id = "robe_bottom", N = "Robe Bottom", Slot = EquipSlot.Legs, Cloth = 2, P = 2, Up = 1 },
                new { Id = "robe_top", N = "Robe Top", Slot = EquipSlot.Body, Cloth = 3, P = 1, Up = 2 } };
            foreach (var t in RobeTiers)
                foreach (var p in robePieces)
                {
                    var it = Wear(Item(c, t.Id + "_" + p.Id, t.N + " " + p.N, ItemCategory.Equipment, (int)Math.Round((p.Cloth * t.ClothValue + thread) * 1.2)), p.Slot,
                        (int)Math.Round(ArmourAcc[p.P] * t.Mult), (int)Math.Round(ArmourStr[p.P] * t.Mult), (int)Math.Round(SetDef[p.P] * RobeDef * t.Mult * t.DefMult), SkillIds.Magic, t.Wear, t.Tier);
                    Recipe(crafting, "craft_" + it.Id, it.Name, t.Craft + p.Up, LeatherSecondsPer * p.Cloth, t.Xp * p.Cloth, it.Id, new ItemStack(t.Cloth, p.Cloth), new ItemStack("thread", 1)).Group = "Robes";
                }
        }

        /// <summary>
        /// Inscription in three tiers. Basic glyphs (Air, Water, Earth, Fire) take one bark of the player's pick (Barks:
        /// better bark, more glyphs) for 5. Combination glyphs bind two basic glyphs with Silverbark, and the top glyphs
        /// (Void, Soul) bind two combination glyphs with Silverbark. Every binding uses 1 Silverbark + 2 of each glyph for 10,
        /// so an hour of Sorcery's glyphs takes about the work of an hour of Archery's arrows (the AmmoWork test).
        /// XP is per action, not per glyph.
        /// </summary>
        static void InscriptionRecipes(GameContent c, SkillDef inscription)
        {
            foreach (var g in new[] {
                new { Id = "air", N = "Air", Lvl = 1, Sec = 2.5, Xp = 6.0, Value = 1, A = "", B = "" },
                new { Id = "water", N = "Water", Lvl = 5, Sec = 2.5, Xp = 8.0, Value = 1, A = "", B = "" },
                new { Id = "earth", N = "Earth", Lvl = 10, Sec = 2.5, Xp = 10.0, Value = 1, A = "", B = "" },
                new { Id = "fire", N = "Fire", Lvl = 15, Sec = 2.5, Xp = 12.0, Value = 1, A = "", B = "" },
                new { Id = "dust", N = "Dust", Lvl = 30, Sec = 3.5, Xp = 30.0, Value = 5, A = "air", B = "earth" },
                new { Id = "mud", N = "Mud", Lvl = 35, Sec = 3.5, Xp = 34.0, Value = 5, A = "water", B = "earth" },
                new { Id = "storm", N = "Storm", Lvl = 40, Sec = 3.5, Xp = 38.0, Value = 6, A = "air", B = "water" },
                new { Id = "smoke", N = "Smoke", Lvl = 45, Sec = 3.5, Xp = 42.0, Value = 6, A = "air", B = "fire" },
                new { Id = "steam", N = "Steam", Lvl = 50, Sec = 3.5, Xp = 46.0, Value = 7, A = "water", B = "fire" },
                new { Id = "magma", N = "Magma", Lvl = 60, Sec = 4.0, Xp = 55.0, Value = 7, A = "earth", B = "fire" },
                new { Id = "void", N = "Void", Lvl = 75, Sec = 4.5, Xp = 80.0, Value = 15, A = "smoke", B = "dust" },
                new { Id = "soul", N = "Soul", Lvl = 90, Sec = 5.0, Xp = 110.0, Value = 18, A = "storm", B = "magma" } })
            {
                var it = Item(c, "glyph_" + g.Id, g.N + " Glyph", ItemCategory.Misc, g.Value);
                if (g.A == "")
                {
                    var n = Recipe(inscription, "inscribe_" + g.Id, it.Name, g.Lvl, g.Sec, g.Xp, it.Id, new ItemStack(Barks[0].ItemId, 1));
                    n.Materials.AddRange(Barks);
                    n.Outputs[0] = new Drop(it.Id, 5, 5);
                    n.Group = "Basic glyphs";
                }
                else
                {
                    var n = Recipe(inscription, "inscribe_" + g.Id, it.Name, g.Lvl, g.Sec, g.Xp, it.Id, new ItemStack("bark_silver", 1),
                        new ItemStack("glyph_" + g.A, 2), new ItemStack("glyph_" + g.B, 2));
                    n.Outputs[0] = new Drop(it.Id, 10, 10);
                    n.Group = g.Lvl >= 75 ? "Top glyphs" : "Combination glyphs";
                }
            }
        }

        /// <summary>
        /// Inscription finishes each blank staff Crafting carves by writing glyphs on it: one glyph per wood, from the
        /// basic glyphs up to Soul, at the level its blank is carved. The staff is worth the blank plus its glyphs.
        /// </summary>
        static void StaffInscriptions(GameContent c, SkillDef inscription)
        {
            var crafting = c.Skill("crafting");
            foreach (var s in new[] {
                new { W = "normal", Glyph = "air", N = 10, Xp = 10.0 },
                new { W = "oak", Glyph = "earth", N = 10, Xp = 20.0 },
                new { W = "willow", Glyph = "fire", N = 10, Xp = 27.0 },
                new { W = "hickory", Glyph = "mud", N = 10, Xp = 37.0 },
                new { W = "maple", Glyph = "storm", N = 10, Xp = 48.0 },
                new { W = "mahogany", Glyph = "smoke", N = 10, Xp = 57.0 },
                new { W = "yew", Glyph = "magma", N = 10, Xp = 68.0 },
                new { W = "ebony", Glyph = "magma", N = 14, Xp = 80.0 },
                new { W = "ironwood", Glyph = "void", N = 8, Xp = 90.0 },
                new { W = "elderwood", Glyph = "soul", N = 8, Xp = 120.0 },
                new { W = "astral", Glyph = "soul", N = 12, Xp = 150.0 },
                new { W = "horn", Glyph = "dust", N = 8, Xp = 40.0 },
                new { W = "titanhorn", Glyph = "steam", N = 10, Xp = 58.0 },
                new { W = "starhorn", Glyph = "magma", N = 14, Xp = 78.0 } })
            {
                var it = c.Item("staff_" + s.W);
                var blank = c.Item("blank_" + it.Id);
                var glyph = c.Item("glyph_" + s.Glyph);
                it.SellValue = blank.SellValue + (int)Math.Round(s.N * glyph.SellValue * 1.2);
                Recipe(inscription, "inscribe_" + it.Id, it.Name, crafting.Node("craft_" + blank.Id).LevelRequired, 3.0, s.Xp, it.Id,
                    new ItemStack(blank.Id, 1), new ItemStack(glyph.Id, s.N)).Group = "Staves";
            }
        }

        /// <summary>
        /// The workplaces careers are claimed with (Careers), each made by another skill: Crafting builds the wooden
        /// ones and boats ("Rank Items"), Smithing the metal ones (under their metal).
        /// </summary>
        static void Workplaces(GameContent c, SkillDef crafting, SkillDef smithing)
        {
            Func<string, string, int, ItemDef> place = (id, name, value) => Item(c, id, name, ItemCategory.Misc, value);
            Recipe(crafting, "craft_logging_camp", place("logging_camp", "Logging Camp", 150).Name, 12, 10.0, 60, "logging_camp",
                new ItemStack("log_normal", 40), new ItemStack("thread", 10)).Group = "Rank Items";
            Recipe(crafting, "craft_hay_rack", place("hay_rack", "Hay Rack", 150).Name, 16, 10.0, 70, "hay_rack",
                new ItemStack("log_oak", 30), new ItemStack("thread", 8)).Group = "Rank Items";
            Recipe(crafting, "craft_rowboat", place("rowboat", "Rowboat", 200).Name, 15, 10.0, 80, "rowboat",
                new ItemStack("log_oak", 25), new ItemStack("thread", 6)).Group = "Rank Items";
            Recipe(crafting, "craft_foragers_basket", place("foragers_basket", "Forager's Basket", 60).Name, 5, 8.0, 40, "foragers_basket",
                new ItemStack("log_normal", 20), new ItemStack("thread", 5)).Group = "Rank Items";
            Recipe(crafting, "craft_bellows", place("bellows", "Bellows", 120).Name, 15, 8.0, 70, "bellows",
                new ItemStack("hide_leather", 3), new ItemStack("log_oak", 10)).Group = "Rank Items";
            Recipe(crafting, "craft_scribes_desk", place("scribes_desk", "Scribe's Desk", 180).Name, 15, 10.0, 80, "scribes_desk",
                new ItemStack("log_oak", 25), new ItemStack("cloth", 2)).Group = "Rank Items";
            Recipe(crafting, "craft_fletchers_bench", place("fletchers_bench", "Fletcher's Bench", 160).Name, 14, 10.0, 75, "fletchers_bench",
                new ItemStack("log_oak", 25), new ItemStack("feather", 30)).Group = "Rank Items";
            Recipe(crafting, "craft_skiff", place("skiff", "Skiff", 400).Name, 20, 20.0, 160, "skiff",
                new ItemStack("log_oak", 40), new ItemStack("cloth", 4), new ItemStack("thread", 10)).Group = "Rank Items";
            Recipe(crafting, "craft_raft", place("raft", "Raft", 250).Name, 18, 12.0, 90, "raft",
                new ItemStack("log_oak", 30), new ItemStack("thread", 8)).Group = "Rank Items";
            Recipe(crafting, "craft_ship", place("ship", "Ship", 2500).Name, 40, 40.0, 650, "ship",
                new ItemStack("log_willow", 60), new ItemStack("cloth", 20), new ItemStack("thread", 30), new ItemStack("bar_steel", 15)).Group = "Rank Items";
            HuntingBlind(c, crafting);
            Recipe(smithing, "smith_tool_chest", place("tool_chest", "Tool Chest", 70).Name, 10, 0, 0, "tool_chest", new ItemStack("bar_bronze", 8)).Group = "Bronze";
            Recipe(smithing, "smith_mine_cart", place("mine_cart", "Mine Cart", 200).Name, 25, 0, 0, "mine_cart", new ItemStack("bar_iron", 10)).Group = "Iron";
            Recipe(smithing, "smith_iron_stove", place("iron_stove", "Iron Stove", 160).Name, 27, 0, 0, "iron_stove", new ItemStack("bar_iron", 8)).Group = "Iron";
            Recipe(smithing, "smith_wheelbarrow", place("wheelbarrow", "Wheelbarrow", 140).Name, 21, 0, 0, "wheelbarrow", new ItemStack("bar_iron", 6)).Group = "Iron";
            Recipe(smithing, "smith_crowbar", place("crowbar", "Crowbar", 150).Name, 20, 0, 0, "crowbar", new ItemStack("bar_iron", 6)).Group = "Iron";
            // Workplaces, lockpicks and nails take their time and XP from their bars too (ForgePace).
            Lockpicks(c, smithing);
            Nails(c, smithing);
        }

        /// <summary>Construction's nails: five from a bar, one tier per metal (they used to be a Construction recipe).
        /// Construction builds furniture and doors with them.</summary>
        static void Nails(GameContent c, SkillDef smithing)
        {
            foreach (var t in new[] {
                new { M = "copper", N = "Copper", Lvl = 5 },
                new { M = "bronze", N = "Bronze", Lvl = 15 },
                new { M = "iron", N = "Iron", Lvl = 20 },
                new { M = "steel", N = "Steel", Lvl = 35 } })
            {
                string id = "nails_" + t.M;
                int value = Math.Max(1, (int)Math.Round(c.Item("bar_" + t.M).SellValue * 1.25 / 5) + 1);
                var it = Item(c, id, t.N + " Nails", ItemCategory.Resource, value);
                var n = Recipe(smithing, "smith_" + id, it.Name, t.Lvl, 0, 0, id, new ItemStack("bar_" + t.M, 1));
                n.Outputs[0] = new Drop(id, 5, 5);
                n.Group = t.N;
            }
        }

        /// <summary>
        /// Thieving's lockpicks: one tier per metal, five from a bar. A chest (TheftKind.Chest) uses up one per attempt,
        /// caught or not. The bronze tier keeps the id "lockpicks" (it used to be the Thief rank's workplace, now the Crowbar).
        /// </summary>
        static void Lockpicks(GameContent c, SkillDef smithing)
        {
            foreach (var t in new[] {
                new { Id = "lockpick_copper", M = "copper", N = "Copper", Lvl = 4, Value = 1 },
                new { Id = "lockpicks", M = "bronze", N = "Bronze", Lvl = 13, Value = 2 },
                new { Id = "lockpick_iron", M = "iron", N = "Iron", Lvl = 23, Value = 4 },
                new { Id = "lockpick_steel", M = "steel", N = "Steel", Lvl = 33, Value = 8 },
                new { Id = "lockpick_duskite", M = "duskite", N = "Duskite", Lvl = 53, Value = 16 },
                new { Id = "lockpick_starsteel", M = "starsteel", N = "Starsteel", Lvl = 73, Value = 30 } })
            {
                var it = Item(c, t.Id, t.N + " Lockpick", ItemCategory.Misc, t.Value);
                var n = Recipe(smithing, t.Id == "lockpicks" ? "smith_lockpicks" : "smith_" + t.Id, it.Name, t.Lvl, 0, 0, t.Id, new ItemStack("bar_" + t.M, 1));
                n.Outputs[0] = new Drop(t.Id, 5, 5);
                n.Group = t.N;
            }        }

        /// <summary>
        /// Sailing's voyages. An apprentice crews other people's boats for a wage (coins, a little cargo); a
        /// practitioner sails a skiff of their own and a master a ship, bringing back cargo for other skills. Each
        /// rank's nodes share its name as their Group. The master rank takes the Ship instead of a guild fee.
        /// </summary>
        /// <summary>
        /// Farming (Game.Farm.cs): a field in three tiers of plots, one per rank (GameRules.FarmPlotTier): a Farmhand
        /// works vegetable beds (and does chores, plain nodes, for a wage and now and then a seed), a Farmer adds herb
        /// planters, a Farm Owner fruit trees. Each crop grows in its own tier's plots (NodeDef.PlotTier) over its time
        /// (ActionSeconds) on its own and waits ripe for a harvest, which gives a whole grow time's worth of XP at once.
        /// Vegetables feed Cooking (FarmDishes), herbs its teas (Teas), and fruit is eaten raw; a tree keeps fruiting.
        /// </summary>
        static void Farming(GameContent c)
        {
            Item(c, "potato", "Potato", ItemCategory.Resource, 3);
            Item(c, "onion", "Onion", ItemCategory.Resource, 4);
            Item(c, "cabbage", "Cabbage", ItemCategory.Resource, 6);
            Item(c, "wheat", "Wheat", ItemCategory.Resource, 3);
            Item(c, "pumpkin", "Pumpkin", ItemCategory.Resource, 25);
            Item(c, "moonmelon", "Moonmelon", ItemCategory.Food, 40).Heal = 200;
            Item(c, "emberpepper", "Emberpepper", ItemCategory.Resource, 30);
            Item(c, "starwheat", "Starwheat", ItemCategory.Resource, 60);
            // The one crop that isn't food: Crafting weaves it (tier 9's robes).
            Item(c, "ember_cotton", "Ember Cotton", ItemCategory.Resource, 45);
            // Herbs (Herb planters): Cooking brews them into teas (Teas).
            Item(c, "mint", "Mint", ItemCategory.Resource, 12);
            Item(c, "sage", "Sage", ItemCategory.Resource, 20);
            Item(c, "thyme", "Thyme", ItemCategory.Resource, 30);
            Item(c, "lavender", "Lavender", ItemCategory.Resource, 45);
            Item(c, "moonleaf", "Moonleaf", ItemCategory.Resource, 70);
            // Fruit (Fruit trees): eaten raw.
            Item(c, "apple", "Apple", ItemCategory.Food, 30).Heal = 170;
            Item(c, "pear", "Pear", ItemCategory.Food, 40).Heal = 210;
            Item(c, "plum", "Plum", ItemCategory.Food, 55).Heal = 250;
            Item(c, "cherry", "Cherry", ItemCategory.Food, 70).Heal = 290;
            Item(c, "starfruit", "Starfruit", ItemCategory.Food, 120).Heal = 350;

            var farming = Skill(c, "farming", "Farming", SkillKind.Gathering, "#8db84a", "#587c20", "harvest", "harvest the ", "harvest");
            farming.HowTo = "Three steps, each with plots of its own. As a farmhand you do chores on other people's farms for a wage and grow vegetables in beds of your own. As a farmer you add herb planters, and as a farm owner fruit trees and hired farmhands. Seeds are loot (monsters, pickpocketing, bird nests, chores); plots grow on their own while you train anything else, offline too. Cooking turns vegetables into food and herbs into teas; fruit is eaten raw. The compost bin turns Weeds and Burnt Food into compost: a plot planted with it gives 25% more crops at harvest. Sift Weeds shakes 5 Weeds through a sieve for a 25% chance of a seed you can plant. Burnt Food planted in a bed grows a Charcoal Patch: more Burnt Food, and now and then a Smoke Ring that makes Cooking burn less.";
            // Seeds are loot (monsters, pickpockets, bird nests, chores): planting a plot uses one up. A sapling plants a tree.
            Item(c, "potato_seed", "Potato Seed", ItemCategory.Resource, 1);
            Item(c, "onion_seed", "Onion Seed", ItemCategory.Resource, 1);
            Item(c, "cabbage_seed", "Cabbage Seed", ItemCategory.Resource, 2);
            Item(c, "wheat_seed", "Wheat Seed", ItemCategory.Resource, 2);
            Item(c, "pumpkin_seed", "Pumpkin Seed", ItemCategory.Resource, 5);
            Item(c, "moonmelon_seed", "Moonmelon Seed", ItemCategory.Resource, 8);
            Item(c, "emberpepper_seed", "Emberpepper Seed", ItemCategory.Resource, 10);
            Item(c, "starwheat_seed", "Starwheat Seed", ItemCategory.Resource, 15);
            Item(c, "ember_cotton_seed", "Ember Cotton Seed", ItemCategory.Resource, 14);
            Item(c, "mint_seed", "Mint Seed", ItemCategory.Resource, 6);
            Item(c, "sage_seed", "Sage Seed", ItemCategory.Resource, 8);
            Item(c, "thyme_seed", "Thyme Seed", ItemCategory.Resource, 10);
            Item(c, "lavender_seed", "Lavender Seed", ItemCategory.Resource, 14);
            Item(c, "moonleaf_seed", "Moonleaf Seed", ItemCategory.Resource, 20);
            Item(c, "apple_sapling", "Apple Sapling", ItemCategory.Resource, 150);
            Item(c, "pear_sapling", "Pear Sapling", ItemCategory.Resource, 250);
            Item(c, "plum_sapling", "Plum Sapling", ItemCategory.Resource, 400);
            Item(c, "cherry_sapling", "Cherry Sapling", ItemCategory.Resource, 600);
            Item(c, "starfruit_sapling", "Starfruit Sapling", ItemCategory.Resource, 1000);
            // Farmhand (rank 0): chores on someone else's farm for a wage, now and then pocketing a seed.
            Chore(farming, "pull_weeds", "Pulling Weeds", 1, 2.5, 6, new Drop("weeds", 1, 2), new Drop("potato_seed", 1, 1, 0.05));
            // Old bones turn up in the furrows: ~190 an hour, ~62% of what a low-level fighter collects (bone totems and
            // staves without fighting).
            Chore(farming, "till_soil", "Tilling Soil", 5, 3.0, 9, Coins(1, 3), new Drop("onion_seed", 1, 1, 0.05), new Drop("bones", 1, 1, 0.16));
            Chore(farming, "gather_water", "Gathering Water", 12, 3.5, 14, Coins(2, 4), new Drop("cabbage_seed", 1, 1, 0.05));
            Chore(farming, "plant_seeds", "Planting Seeds", 20, 4.0, 20, Coins(2, 5), new Drop("wheat_seed", 1, 1, 0.06));
            Chore(farming, "mend_fences", "Mending Fences", 30, 4.5, 27, Coins(3, 7), new Drop("pumpkin_seed", 1, 1, 0.05));
            // The last chore: picking a neighbour's vegetables, one of them at random each go.
            Chore(farming, "pick_vegetables", "Picking Vegetables", 35, 5.0, 37,
                Drop.Random("Random vegetable", 1, 1, 1.0, "potato", "onion", "cabbage", "wheat", "pumpkin"));
            SiftWeeds(farming);
            // Each chore has its own motion over the list (chore_poses.py); tilling swings Farming's hoe.
            foreach (var v in new[] { "pull_weeds:weed", "sift_weeds:sift", "gather_water:haul", "plant_seeds:sow", "mend_fences:build", "pick_vegetables:pluck" })
            {
                var parts = v.Split(':');
                farming.Node(parts[0]).SceneVerb = parts[1];
            }
            // Vegetable beds (tier 0, from Farmhand). Their level is the planting level; 40+ needs the Farmer rank too.
            Plot(farming, "potato_patch", "Potato Patch", 0, 1, 600, 120, "potato", "potato_seed", 4, 6);
            CharcoalPatch(c, farming);
            Plot(farming, "onion_patch", "Onion Patch", 0, 8, 900, 200, "onion", "onion_seed", 4, 6);
            Plot(farming, "cabbage_patch", "Cabbage Patch", 0, 15, 1500, 360, "cabbage", "cabbage_seed", 3, 5);
            Plot(farming, "wheat_field", "Wheat Field", 0, 25, 2400, 640, "wheat", "wheat_seed", 6, 9);
            Plot(farming, "pumpkin_patch", "Pumpkin Patch", 0, 33, 3600, 1050, "pumpkin", "pumpkin_seed", 2, 4);
            Plot(farming, "moonmelon_patch", "Moonmelon Patch", 0, 50, 5400, 1800, "moonmelon", "moonmelon_seed", 2, 3);
            Plot(farming, "emberpepper_patch", "Emberpepper Patch", 0, 65, 7200, 2600, "emberpepper", "emberpepper_seed", 3, 5);
            Plot(farming, "ember_cotton_patch", "Ember Cotton Patch", 0, 80, 9600, 3750, "ember_cotton", "ember_cotton_seed", 8, 12);
            Plot(farming, "starwheat_field", "Starwheat Field", 0, 85, 10800, 4500, "starwheat", "starwheat_seed", 3, 5);
            // Herb planters (tier 1, Farmer).
            Plot(farming, "mint_planter", "Mint Planter", 1, 40, 1800, 650, "mint", "mint_seed", 3, 5);
            Plot(farming, "sage_planter", "Sage Planter", 1, 44, 2400, 900, "sage", "sage_seed", 3, 5);
            Plot(farming, "thyme_planter", "Thyme Planter", 1, 48, 3000, 1180, "thyme", "thyme_seed", 3, 5);
            Plot(farming, "lavender_planter", "Lavender Planter", 1, 52, 3900, 1600, "lavender", "lavender_seed", 3, 5);
            Plot(farming, "moonleaf_planter", "Moonleaf Planter", 1, 56, 4800, 2100, "moonleaf", "moonleaf_seed", 2, 4);
            // Fruit trees (tier 2, Farm Owner): planted once from a sapling, they fruit again after every harvest.
            Plot(farming, "apple_tree", "Apple Tree", 2, 60, 7200, 3000, "apple", "apple_sapling", 4, 7).Perennial = true;
            Plot(farming, "pear_tree", "Pear Tree", 2, 66, 9000, 3900, "pear", "pear_sapling", 4, 7).Perennial = true;
            Plot(farming, "plum_tree", "Plum Tree", 2, 72, 10800, 4800, "plum", "plum_sapling", 4, 7).Perennial = true;
            Plot(farming, "cherry_tree", "Cherry Tree", 2, 80, 12600, 5800, "cherry", "cherry_sapling", 5, 8).Perennial = true;
            Plot(farming, "starfruit_tree", "Starfruit Tree", 2, 90, 16200, 7700, "starfruit", "starfruit_sapling", 3, 6).Perennial = true;
            // Sift Weeds lists every seed it can ever give (the crops exist now): Sifting.Share over all of them.
            farming.Node("sift_weeds").Outputs.AddRange(Sifting.Share(Sifting.Crops(c)));
        }

        /// <summary>
        /// The Charcoal Patch (Burning.PatchId): plant burnt food, harvest burnt food (it's already cooked, it just grows
        /// more of itself), and once in a while the Smoke Ring, which makes Cooking burn less (JewelKind.Burn).
        /// </summary>
        static void CharcoalPatch(GameContent c, SkillDef farming)
        {
            var ring = Wear(Item(c, Burning.RingId, "Smoke Ring", ItemCategory.Equipment, 60), EquipSlot.Ring, 0, 0, 0, null, 1);
            ring.Jewel = new JewelDef { Skills = new[] { "cooking" }, Kind = JewelKind.Burn, Value = GameRules.SmokeRingCut };
            var patch = Plot(farming, Burning.PatchId, "Charcoal Patch", 0, 1, GameRules.CharcoalGrowSeconds, 30, Burning.ItemId, Burning.ItemId, 1, 3);
            patch.Outputs.Add(new Drop(Burning.RingId, 1, 1, GameRules.SmokeRingChance));
        }

        /// <summary>Farming's plot tiers (GameRules.FarmPlotTier): the crops' group, by tier.</summary>
        public static readonly string[] FarmTierGroups = { "Vegetables", "Herbs", "Fruit trees" };

        /// <summary>A farming plot (NodeDef.Plot): planted with one seed in a plot of its tier, grows over growSeconds,
        /// then gives min..max of its crop per harvest. Its tier is also the rank it needs.</summary>
        static NodeDef Plot(SkillDef s, string id, string name, int tier, int level, double growSeconds, double xp, string crop, string seed, int min, int max)
        {
            var n = Node(s, id, name, level, growSeconds, xp, crop);
            n.Outputs[0] = new Drop(crop, min, max);
            n.Plot = true;
            n.Seed = seed;
            n.PlotTier = tier;
            n.Rank = tier; // vegetables from Farmhand (40+ get Farmer in Careers), herbs Farmer, trees Farm Owner
            n.Group = FarmTierGroups[tier];
            return n;
        }

        /// <summary>The group Sailing's dock chores are filed under: worked on the quay, so the scene stays moored.</summary>
        public const string DockChores = "Dock chores";

        /// <summary>A deckhand's dock chore (Sailing rank 0): menial work on the quay, for the drops given.</summary>
        static NodeDef DockChore(SkillDef s, string id, string name, int level, double seconds, double xp, params Drop[] drops)
        {
            var n = s.AddNode(new NodeDef { Id = id, Name = name, LevelRequired = level, ActionSeconds = seconds, Xp = xp, Rank = Ranks.Apprentice });
            n.Outputs.AddRange(drops);
            n.Group = DockChores;
            return n;
        }

        /// <summary>A farmhand's chore (Farming rank 0): work on someone else's farm, for the drops given.</summary>
        static NodeDef Chore(SkillDef s, string id, string name, int level, double seconds, double xp, params Drop[] drops)
        {
            var n = s.AddNode(new NodeDef { Id = id, Name = name, LevelRequired = level, ActionSeconds = seconds, Xp = xp });
            n.Outputs.AddRange(drops);
            n.Group = "Farm chores";
            return n;
        }

        /// <summary>
        /// Sift Weeds (Sifting.cs): 5 Weeds a sift for a chance at a seed you can plant. Runs after every crop exists, as its
        /// Outputs list every seed it can give (what you actually get follows your level and rank).
        /// </summary>
        static void SiftWeeds(SkillDef farming)
        {
            var n = farming.AddNode(new NodeDef { Id = "sift_weeds", Name = "Sift Weeds", LevelRequired = 3, ActionSeconds = 3.0, Xp = 10 });
            n.Inputs.Add(new ItemStack("weeds", 5));
            n.Group = "Farm chores";
            n.SiftsSeeds = true;
        }

        /// <summary>Cooking's dishes from Farming's crops (and bread from its wheat).</summary>
        /// <summary>
        /// Cooking's dishes from Farming's crops. Each sits between the fish on Cooking's heal ladder (CookingReaches99).
        /// </summary>
        /// <summary>Crafting's clay dish: every soup, stew and pie is cooked in one, and it goes with the food.</summary>
        static ItemStack Dish { get { return new ItemStack("cooking_dish", 1); } }

        static void FarmDishes(GameContent c, SkillDef cooking)
        {
            Item(c, "baked_potato", "Baked Potato", ItemCategory.Food, 9).Heal = 34;
            Item(c, "vegetable_soup", "Vegetable Soup", ItemCategory.Food, 48).Heal = 58;
            Item(c, "pumpkin_pie", "Pumpkin Pie", ItemCategory.Food, 102).Heal = 110;
            Item(c, "ember_stew", "Ember Stew", ItemCategory.Food, 120).Heal = 200;
            Item(c, "starbread", "Starbread", ItemCategory.Food, 369).Heal = 340;
            Recipe(cooking, "cook_baked_potato", "Baked Potato", 5, 2.1, 15, "baked_potato", new ItemStack("potato", 1));
            Recipe(cooking, "cook_vegetable_soup", "Vegetable Soup", 15, 2.4, 24, "vegetable_soup",
                new ItemStack("potato", 1), new ItemStack("onion", 1), new ItemStack("cabbage", 1), Dish);
            Recipe(cooking, "cook_pumpkin_pie", "Pumpkin Pie", 35, 2.9, 38, "pumpkin_pie", new ItemStack("pumpkin", 1), new ItemStack("wheat", 2), Dish);
            Recipe(cooking, "cook_ember_stew", "Ember Stew", 65, 3.6, 68, "ember_stew",
                new ItemStack("emberpepper", 1), new ItemStack("onion", 1), new ItemStack("potato", 1), Dish);
            Recipe(cooking, "cook_starbread", "Starbread", 88, 4.2, 94, "starbread", new ItemStack("starwheat", 2), new ItemStack("wheat", 1));
        }

        /// <summary>
        /// Cooking's dishes from Husbandry's eggs and milk (Hens and Ducks lay early; milk comes from Goats at 40). Each
        /// sits between the dishes around it on Cooking's heal ladder (CookingReaches99) and sells for about 3x its
        /// ingredients (CookingMealsProfit).
        /// </summary>
        static void EggAndMilkDishes(GameContent c, SkillDef cooking)
        {
            Item(c, "omelette", "Omelette", ItemCategory.Food, 36).Heal = 82;
            Item(c, "custard", "Custard", ItemCategory.Food, 51).Heal = 135;
            Item(c, "cheese", "Cheese", ItemCategory.Food, 54).Heal = 148;
            Item(c, "fish_pie", "Fish Pie", ItemCategory.Food, 111).Heal = 155;
            Item(c, "truffle_pie", "Truffle Pie", ItemCategory.Food, 300).Heal = 175;
            Recipe(cooking, "cook_omelette", "Omelette", 25, 2.6, 30, "omelette", new ItemStack("egg", 2), new ItemStack("onion", 1));
            Recipe(cooking, "cook_custard", "Custard", 42, 3.0, 42, "custard", new ItemStack("egg", 2), new ItemStack("milk", 1), Dish);
            Recipe(cooking, "cook_cheese", "Cheese", 48, 3.2, 47, "cheese", new ItemStack("milk", 3));
            Recipe(cooking, "cook_fish_pie", "Fish Pie", 52, 3.3, 52, "fish_pie",
                new ItemStack("salmon", 1), new ItemStack("milk", 1), new ItemStack("potato", 1), Dish);
            // The Pig's truffles (Husbandry 54): their one use besides selling.
            Recipe(cooking, "cook_truffle_pie", "Truffle Pie", 57, 3.4, 56, "truffle_pie",
                new ItemStack("truffle", 1), new ItemStack("potato", 1), new ItemStack("wheat", 1), Dish);
        }

        /// <summary>The skill panel's headers for the skills that don't set <see cref="NodeDef.Group"/> where their nodes
        /// are made (every node has one: <c>Validate</c>). A node missing here fails <c>Validate</c>.</summary>
        static void NodeGroups(GameContent c)
        {
            SetGroups(c, "woodcutting",
                "Logs", "tree_normal tree_oak tree_willow tree_hickory tree_maple tree_mahogany tree_yew tree_ebony tree_ironwood tree_elderwood",
                "Bark", "tree_birch tree_silverbark");
            SetGroups(c, "foraging",
                "Fibres", "flax_patch cotton_bush thistle_patch lotus_pond flax_field moth_cocoons nightbloom_dell rift_cocoons",
                "Fruit & Fungi", "berry_bush mushroom_ring sunfruit_bush glowcap_hollow",
                "Feathers & Nests", "henhouse nesting_hedge cliffside_nests",
                "Rare Finds", "silverbark_thicket starbloom_glade");
            SetGroups(c, "cartography",
                "Home Lands", "survey_grassland survey_farmland survey_kingswood survey_river",
                "Wild Lands", "survey_copper_hills survey_marsh survey_troll_hills survey_pines survey_lake",
                "Far Lands", "survey_sunken_coast survey_lake_isle survey_crater survey_whitepeaks survey_tower_isle");
            SetGroups(c, "cooking",
                "Fish", "cook_shrimp cook_perch cook_trout cook_mackerel cook_salmon cook_pike cook_sea_bass cook_catfish cook_glimmerfin cook_sturgeon cook_moonray cook_anglerfish",
                "Meals", "cook_baked_potato cook_vegetable_soup cook_omelette cook_pumpkin_pie cook_custard cook_cheese cook_fish_pie cook_truffle_pie cook_ember_stew cook_fish_stew cook_starbread cook_glazed_moonray cook_starfeast",
                "Teas", "brew_nettle_tea brew_berry_tea brew_mint_tea brew_mushroom_brew brew_sage_tea brew_sunfruit_tea brew_thyme_tea brew_glowcap_brew brew_lavender_tea brew_starbloom_tonic brew_moonleaf_tonic");
            // Cooking's farm dishes are added after its fish and teas: put the list in level order (stable) so each header
            // lists its dishes by level.
            var cooking = c.Skill("cooking").Nodes;
            var byLevel = new List<NodeDef>(cooking);
            var at = new Dictionary<NodeDef, int>();
            for (int i = 0; i < byLevel.Count; i++) at[byLevel[i]] = i;
            byLevel.Sort((a, b) => a.LevelRequired != b.LevelRequired ? a.LevelRequired.CompareTo(b.LevelRequired) : at[a].CompareTo(at[b]));
            cooking.Clear();
            cooking.AddRange(byLevel);
        }

        /// <summary>Pairs of (group, space-separated node ids). The node list keeps its level order; the skill panel makes
        /// a header where a group first appears and lists its nodes by level.</summary>
        static void SetGroups(GameContent c, string skillId, params string[] pairs)
        {
            var skill = c.Skill(skillId);
            for (int i = 0; i + 1 < pairs.Length; i += 2)
                foreach (var id in pairs[i + 1].Split(' '))
                {
                    var n = skill.Node(id);
                    if (n == null) throw new Exception(skillId + ": no node " + id + " to group");
                    n.Group = pairs[i];
                }
        }
    }
}
