using System;
using System.Collections.Generic;
using Rovlem.Util;

namespace Rovlem
{
    /// <summary>Starter content: enough of each skill kind to exercise every system. Placeholder numbers.</summary>
    public static class ContentDb
    {
        static AreaDef Area(GameContent c, string id, string name, int leagues, string unlockMonster, int unlockKills, string flavour, params string[] monsters)
        {
            var a = new AreaDef { Id = id, Name = name, Leagues = leagues, UnlockMonsterId = unlockMonster, UnlockKills = unlockKills, Flavour = flavour };
            a.MonsterIds.AddRange(monsters);
            return c.AddArea(a);
        }

        public static GameContent CreateDefault()
        {
            var c = new GameContent();

            // ---- Items ----
            Item(c, "log_normal", "Logs", ItemCategory.Resource, 1);
            Item(c, "log_oak", "Oak Logs", ItemCategory.Resource, 5);
            Item(c, "log_willow", "Willow Logs", ItemCategory.Resource, 10);
            Item(c, "log_maple", "Maple Logs", ItemCategory.Resource, 20);
            Item(c, "log_yew", "Yew Logs", ItemCategory.Resource, 40);
            Item(c, "log_ironwood", "Ironwood Logs", ItemCategory.Resource, 70);
            Item(c, "log_elderwood", "Elderwood Logs", ItemCategory.Resource, 120);
            // Searched from the bank: feathers always, sometimes a gem or a ring (the steady source of jewellery gems).
            // Worth less than searching it.
            Item(c, "bird_nest", "Bird Nest", ItemCategory.Misc, 30).Contents = new List<Drop> {
                new Drop("feather", 5, 10), new Drop("sapphire", 1, 1, 0.10), new Drop("gold_ring", 1, 1, 0.02) };
            // Bark: what Inscription writes glyphs on. Birch Bark has its own tree; every other log tree sometimes drops
            // Basic Bark, which Crafting turns into Inscription Bark. Either writes the basic glyphs (Inscription Bark
            // makes more per action). Silverbark, from its own tree, binds glyphs into combination glyphs.
            // Wish orbs: seven collectables, a very rare find on any action (Game.RollWishOrb); you hold one of each at most.
            string[] orbs = { "Pocket Lint", "Mild Wish", "Overdue", "Bit Cursed", "Tax Refund", "Offline Gains", "Lemon" };
            for (int i = 0; i < orbs.Length; i++)
            {
                var orb = Item(c, "wish_orb_" + (i + 1), (i + 1) + "-Star " + orbs[i] + " Orb", ItemCategory.Misc, 777 * (i + 1));
                orb.Unique = true;
                c.WishOrbList.Add(orb);
            }
            Item(c, "bark_birch", "Birch Bark", ItemCategory.Resource, 3);
            Item(c, "bark_basic", "Basic Bark", ItemCategory.Resource, 4);
            Item(c, "bark_inscription", "Inscription Bark", ItemCategory.Resource, 7);
            Item(c, "bark_silver", "Silverbark", ItemCategory.Resource, 20);
            Item(c, "ore_copper", "Copper Ore", ItemCategory.Resource, 2);
            Item(c, "ore_tin", "Tin Ore", ItemCategory.Resource, 2);
            Item(c, "ore_iron", "Iron Ore", ItemCategory.Resource, 6);
            Item(c, "coal", "Coal", ItemCategory.Resource, 8);
            Item(c, "ore_duskite", "Duskite Ore", ItemCategory.Resource, 15);
            Item(c, "ore_starsteel", "Starsteel Ore", ItemCategory.Resource, 30);
            Item(c, "bar_bronze", "Bronze Bar", ItemCategory.Bar, 8);
            Item(c, "bar_iron", "Iron Bar", ItemCategory.Bar, 18);
            Item(c, "bar_steel", "Steel Bar", ItemCategory.Bar, 40);
            Item(c, "bar_duskite", "Duskite Bar", ItemCategory.Bar, 80);
            Item(c, "bar_starsteel", "Starsteel Bar", ItemCategory.Bar, 150);
            Item(c, "raw_shrimp", "Raw Shrimp", ItemCategory.Resource, 1);
            Item(c, "shrimp", "Shrimp", ItemCategory.Food, 3).Heal = 60;
            // Better fish for higher fights: raw from Fishing, cooked by Cooking. Heal grows faster than monster max hits.
            Item(c, "raw_perch", "Raw Perch", ItemCategory.Resource, 3);
            Item(c, "perch", "Perch", ItemCategory.Food, 6).Heal = 240;
            Item(c, "raw_trout", "Raw Trout", ItemCategory.Resource, 6);
            Item(c, "trout", "Trout", ItemCategory.Food, 12).Heal = 480;
            Item(c, "raw_mackerel", "Raw Mackerel", ItemCategory.Resource, 9);
            Item(c, "mackerel", "Mackerel", ItemCategory.Food, 18).Heal = 720;
            Item(c, "raw_salmon", "Raw Salmon", ItemCategory.Resource, 12);
            Item(c, "salmon", "Salmon", ItemCategory.Food, 25).Heal = 1000;
            Item(c, "raw_glimmerfin", "Raw Glimmerfin", ItemCategory.Resource, 25);
            Item(c, "glimmerfin", "Glimmerfin", ItemCategory.Food, 50).Heal = 1600;
            Item(c, "raw_sturgeon", "Raw Sturgeon", ItemCategory.Resource, 35);
            Item(c, "sturgeon", "Sturgeon", ItemCategory.Food, 70).Heal = 2000;
            Item(c, "raw_moonray", "Raw Moonray", ItemCategory.Resource, 45);
            Item(c, "moonray", "Moonray", ItemCategory.Food, 90).Heal = 2400;
            Item(c, "raw_anglerfish", "Raw Anglerfish", ItemCategory.Resource, 55);
            Item(c, "anglerfish", "Anglerfish", ItemCategory.Food, 120).Heal = 3200;
            // Late Cooking: dishes from a cooked fish and foraged food. Each heals more per bite than anything before it.
            Item(c, "fish_stew", "Hearty Fish Stew", ItemCategory.Food, 100).Heal = 3000;
            Item(c, "glazed_moonray", "Glazed Moonray", ItemCategory.Food, 140).Heal = 3500;
            Item(c, "starfeast", "Starfeast Platter", ItemCategory.Food, 210).Heal = 4200;
            Item(c, "feather", "Feather", ItemCategory.Misc, 1);
            Item(c, "bones", "Bones", ItemCategory.Misc, 1);
            Item(c, "coins", "Coins", ItemCategory.Currency, 1);
            Item(c, "bread", "Bread", ItemCategory.Food, 4).Heal = 80;
            // Gems: one rock each in Mining (GemRocks), worst first. Crafting sets them in amulets and rings.
            foreach (var g in Gems) Item(c, g.Id, g.N, ItemCategory.Misc, g.Value);
            Item(c, "gold_ring", "Gold Ring", ItemCategory.Misc, 500);
            // Foraging: flax (Crafting spins it into bowstrings for every bow), wild food and feathers.
            Item(c, "flax", "Flax", ItemCategory.Resource, 2);
            Item(c, "bowstring", "Bowstring", ItemCategory.Resource, 5);
            Item(c, "wild_berries", "Wild Berries", ItemCategory.Food, 5).Heal = 150;
            Item(c, "mushroom", "Forest Mushroom", ItemCategory.Food, 15).Heal = 750;
            Item(c, "sunfruit", "Sunfruit", ItemCategory.Food, 30).Heal = 1300;
            Item(c, "glowcap", "Glowcap", ItemCategory.Food, 55).Heal = 2100;
            Item(c, "starbloom", "Starbloom", ItemCategory.Food, 120).Heal = 2800;
            // Teas (Cooking, from foraged plants): restore Stature while thieving, never HP. One per tier of marks.
            foreach (var t in Teas) Item(c, t.Id, t.Name, ItemCategory.Food, t.Value).Stature = t.Stature;
            // What a clumsy pick turns up instead of the plant (ForageDef). Sells for next to nothing.
            Item(c, "weeds", "Weeds", ItemCategory.Misc, 1);
            // Cotton (Foraging): Crafting weaves it into cloth for Magic robes. Thread (from flax) stitches leather.
            Item(c, "cotton", "Cotton", ItemCategory.Resource, 3);
            Item(c, "cloth", "Cloth", ItemCategory.Resource, 8);
            Item(c, "thread", "Thread", ItemCategory.Resource, 3);
            // Hides: dropped by monsters, stitched into Ranged leather armour (CraftingRecipes), one per leather tier.
            foreach (var h in LeatherTiers) Item(c, h.Hide, h.HideName, ItemCategory.Resource, h.HideValue);

            // ---- Gear: smithed from bars (bronze/iron/steel), plus rare monster-only pieces ----
            var gearRecipes = SmithedGear(c);
            Wear(Item(c, "bone_helmet", "Bone Helmet", ItemCategory.Equipment, 120), EquipSlot.Head, 0, 2, 14, null, 30);
            Wear(Item(c, "troll_club", "Troll Club", ItemCategory.Equipment, 400), EquipSlot.Weapon, 18, 26, 0, SkillIds.Melee, 40);
            Wear(Item(c, "wyvern_shield", "Wyvern Scale Shield", ItemCategory.Equipment, 600), EquipSlot.Shield, 0, 0, 36, null, 50);
            Wear(Item(c, "golem_helm", "Golem Helm", ItemCategory.Equipment, 1200), EquipSlot.Head, 0, 4, 24, null, 55);
            Wear(Item(c, "wraith_blade", "Wraith Blade", ItemCategory.Equipment, 2500), EquipSlot.Weapon, 48, 30, 0, SkillIds.Melee, 65);
            Wear(Item(c, "frostplate", "Frostplate Body", ItemCategory.Equipment, 4000), EquipSlot.Body, 0, 0, 64, null, 75);
            Wear(Item(c, "drakefang", "Drakefang", ItemCategory.Equipment, 8000), EquipSlot.Weapon, 62, 42, 0, SkillIds.Melee, 85);
            // Quest-only: kept from the Drowned Lamplighter (The Lantern in the Reeds). An off-hand that hits harder and truer.
            Wear(Item(c, "lamplighter_lantern", "Lamplighter's Lantern", ItemCategory.Equipment, 3000), EquipSlot.Shield, 16, 12, 10, null, 60);
            // Quest-only: Grubb's parting gift (The Hen Thief). A first amulet for new players.
            Wear(Item(c, "grubbs_tooth", "Grubb's Lucky Tooth", ItemCategory.Equipment, 150), EquipSlot.Amulet, 2, 2, 0, null, 1);

            // ---- Gathering ----
            var wc = Skill(c, "woodcutting", "Woodcutting", SkillKind.Gathering, "#79a85a", "chop", "chop the ", "chop");
            wc.About = "Chop trees for logs and bark. Logs feed Crafting (bows, staves, totems); bark feeds Inscription. Trees sometimes drop bird nests.";
            wc.Depletes = true;
            Node(wc, "tree_normal", "Normal Tree", 1, 3.0, 10, "log_normal").Outputs.Add(new Drop("bird_nest", 1, 1, 0.005));
            Node(wc, "tree_birch", "Birch Tree", 5, 3.5, 12, "bark_birch"); // only birch bark: the low tier for Inscription
            Node(wc, "tree_oak", "Oak Tree", 15, 4.0, 15, "log_oak");
            Node(wc, "tree_willow", "Willow Tree", 30, 5.0, 22, "log_willow");
            Node(wc, "tree_silverbark", "Silverbark Tree", 35, 5.0, 25, "bark_silver"); // only silverbark: for combination glyphs
            Node(wc, "tree_maple", "Maple Tree", 45, 5.5, 30, "log_maple");
            var yew = Node(wc, "tree_yew", "Yew Tree", 60, 6.5, 45, "log_yew");
            yew.Outputs.Add(new Drop("bird_nest", 1, 1, 0.01));
            Node(wc, "tree_ironwood", "Ironwood Tree", 75, 7.5, 62, "log_ironwood");
            var elder = Node(wc, "tree_elderwood", "Elderwood Tree", 90, 8.5, 85, "log_elderwood");
            elder.Outputs.Add(new Drop("bird_nest", 1, 1, 0.02));
            // Every log tree, whatever its level, sometimes drops Basic Bark.
            foreach (var n in wc.Nodes)
                if (n.Outputs[0].ItemId.StartsWith("log_", StringComparison.Ordinal)) n.Outputs.Add(new Drop("bark_basic", 1, 1, BasicBarkChance));

            var mining = Skill(c, "mining", "Mining", SkillKind.Gathering, "#b07a4f", "mine", "mine the ", "mine");
            mining.About = "Mine rocks for ore and coal. Smithing smelts them into bars, the base of all metal gear.";
            mining.Depletes = true;
            Node(mining, "rock_copper", "Copper Rock", 1, 3.0, 7, "ore_copper");
            Node(mining, "rock_tin", "Tin Rock", 1, 3.0, 7, "ore_tin");
            Node(mining, "rock_iron", "Iron Rock", 10, 4.0, 14, "ore_iron");
            Node(mining, "rock_coal", "Coal Rock", 30, 5.0, 20, "coal");
            Node(mining, "rock_duskite", "Duskite Rock", 50, 6.0, 30, "ore_duskite");
            Node(mining, "rock_starsteel", "Starsteel Rock", 70, 7.0, 42, "ore_starsteel");
            // Late rocks: no new metals, just more of what Smithing's top tiers eat, plus the only mined gems.
            var geode = Node(mining, "rock_geode", "Sapphire Geode", 60, 6.5, 36, "coal");
            geode.Outputs[0] = new Drop("coal", 1, 2);
            geode.Outputs.Add(new Drop("sapphire", 1, 1, 0.12));
            var seam = Node(mining, "rock_deep_coal", "Deep Coal Seam", 80, 7.5, 52, "coal");
            seam.Outputs[0] = new Drop("coal", 3, 5);
            seam.Outputs.Add(new Drop("sapphire", 1, 1, 0.02));
            var vein = Node(mining, "rock_starsteel_vein", "Rich Starsteel Vein", 90, 8.0, 60, "ore_starsteel");
            vein.Outputs[0] = new Drop("ore_starsteel", 1, 2);
            vein.Outputs.Add(new Drop("sapphire", 1, 1, 0.03));
            var star = Node(mining, "rock_fallen_star", "Fallen Star", 99, 9.0, 72, "ore_starsteel");
            star.Outputs[0] = new Drop("ore_starsteel", 2, 3);
            star.Outputs.Add(new Drop("sapphire", 1, 2, 0.08));
            // Gem rocks: one per gem, nothing but the gem, and only now and then (worth about the ore of the level).
            foreach (var g in Gems)
                Node(mining, g.Rock, g.RockName, g.Lvl, g.Sec, g.Xp, g.Id).Outputs[0] = new Drop(g.Id, 1, 1, g.Chance);

            var fishing = Skill(c, "fishing", "Fishing", SkillKind.Gathering, "#4f97bd", "fish", "fish at the ", "fish");
            fishing.About = "Catch raw fish. Cooking turns them into food, which heals you in Combat.";
            // Spots are filed under the water they're in (NodeDef.Group): Coast, River, Lake, three each.
            Node(fishing, "spot_shrimp", "Shrimp Spot", 1, 4.0, 10, "raw_shrimp").Group = "Coast";
            Node(fishing, "spot_perch", "Perch Pond", 10, 4.5, 15, "raw_perch").Group = "Lake";
            Node(fishing, "spot_trout", "Trout Stream", 20, 5.0, 20, "raw_trout").Group = "River";
            Node(fishing, "spot_mackerel", "Mackerel Shoal", 30, 5.5, 26, "raw_mackerel").Group = "Coast";
            Node(fishing, "spot_salmon", "Salmon Run", 40, 6.0, 32, "raw_salmon").Group = "River";
            Node(fishing, "spot_glimmerfin", "Glimmerfin Pool", 60, 7.0, 45, "raw_glimmerfin").Group = "Lake";
            Node(fishing, "spot_sturgeon", "Sturgeon Deeps", 70, 7.5, 54, "raw_sturgeon").Group = "River";
            Node(fishing, "spot_moonray", "Moonray Shallows", 80, 8.0, 60, "raw_moonray").Group = "Coast";
            // Late spots, one per water: a richer sturgeon run, the anglerfish's trench, and a deep pool with a bit of everything.
            var falls = Node(fishing, "spot_sturgeon_falls", "Sturgeon Falls", 85, 8.0, 64, "raw_sturgeon");
            falls.Outputs[0] = new Drop("raw_sturgeon", 2, 3);
            falls.Group = "River";
            Node(fishing, "spot_anglerfish", "Abyssal Trench", 90, 8.5, 70, "raw_anglerfish").Group = "Coast";
            var pool = Node(fishing, "spot_leviathan_pool", "Leviathan's Pool", 99, 9.5, 80, "raw_anglerfish");
            pool.Outputs[0] = new Drop("raw_anglerfish", 1, 2);
            pool.Outputs.Add(new Drop("raw_moonray", 1, 1, 0.30));
            pool.Outputs.Add(new Drop("sapphire", 1, 1, 0.05));
            pool.Group = "Lake";
            // Maren's ferry landing: opens after The Lantern in the Reeds. More glimmerfin a cast, and now and then a moonray.
            var ferry = Node(fishing, "spot_ferry_landing", "Ferry Landing", 65, 7.5, 52, "raw_glimmerfin");
            ferry.Outputs[0] = new Drop("raw_glimmerfin", 1, 2);
            ferry.Outputs.Add(new Drop("raw_moonray", 1, 1, 0.08));
            ferry.RequiresQuest = "lantern_in_the_reeds";
            ferry.Group = "Lake";

            // ---- Foraging: plants picked by hand. Flax feeds Crafting's bowstrings; berries and mushrooms are food
            // that needs no cooking (a little weaker than fish of the same level); hedges give feathers.
            // A new plant's picks often turn up weeds instead; that fades out by mastery 50 (ForageDef). ----
            var foraging = Skill(c, "foraging", "Foraging", SkillKind.Gathering, "#c97aa0", "forage", "forage the ", "forage");
            foraging.About = "Pick plants by hand: flax for bowstrings and thread, cotton for Magic robes, feathers, and berries and mushrooms you can eat without cooking. New plants often give weeds or break; that fades with mastery.";
            Node(foraging, "flax_patch", "Flax Patch", 1, 3.0, 8, "flax");
            Node(foraging, "berry_bush", "Berry Bush", 10, 3.5, 14, "wild_berries");
            Node(foraging, "cotton_bush", "Cotton Bush", 15, 3.75, 17, "cotton").Outputs[0] = new Drop("cotton", 1, 2);
            var hedge = Node(foraging, "nesting_hedge", "Nesting Hedge", 20, 4.0, 20, "feather");
            hedge.Outputs[0] = new Drop("feather", 3, 6);
            hedge.Outputs.Add(new Drop("bird_nest", 1, 1, 0.01));
            Node(foraging, "mushroom_ring", "Mushroom Ring", 35, 5.0, 30, "mushroom");
            Node(foraging, "flax_field", "Flax Field", 50, 5.5, 42, "flax").Outputs[0] = new Drop("flax", 3, 5);
            Node(foraging, "sunfruit_bush", "Sunfruit Bush", 60, 6.0, 46, "sunfruit");
            var cliff = Node(foraging, "cliffside_nests", "Cliffside Nests", 70, 6.5, 52, "bird_nest"); // a nest every pick
            cliff.Outputs.Add(new Drop("feather", 4, 8));
            Node(foraging, "glowcap_hollow", "Glowcap Hollow", 80, 7.0, 60, "glowcap");
            Node(foraging, "silverbark_thicket", "Silverbark Thicket", 90, 7.5, 70, "bark_silver").Outputs[0] = new Drop("bark_silver", 1, 2);
            // The best raw food in the game, and now and then a sapphire tangled in the roots.
            var glade = Node(foraging, "starbloom_glade", "Starbloom Glade", 99, 8.0, 80, "starbloom");
            glade.Outputs.Add(new Drop("sapphire", 1, 1, 0.03));
            // Odda's henhouse: opens after The Hen Thief. Feathers from level 1, and now and then a nest in the straw.
            var henhouse = Node(foraging, "henhouse", "Henhouse", 1, 3.0, 8, "feather");
            henhouse.Outputs[0] = new Drop("feather", 2, 4);
            henhouse.Outputs.Add(new Drop("bird_nest", 1, 1, 0.01));
            henhouse.RequiresQuest = "hen_thief";
            // Junk chance at mastery 1: trickier plants go wrong more often.
            foreach (var f in new[] { new { Id = "flax_patch", Junk = 0.30 }, new { Id = "berry_bush", Junk = 0.35 }, new { Id = "cotton_bush", Junk = 0.38 },
                new { Id = "nesting_hedge", Junk = 0.40 }, new { Id = "mushroom_ring", Junk = 0.45 }, new { Id = "flax_field", Junk = 0.50 },
                new { Id = "sunfruit_bush", Junk = 0.50 }, new { Id = "cliffside_nests", Junk = 0.55 }, new { Id = "glowcap_hollow", Junk = 0.55 },
                new { Id = "silverbark_thicket", Junk = 0.60 }, new { Id = "starbloom_glade", Junk = 0.60 },
                new { Id = "henhouse", Junk = 0.30 } })
                foraging.Node(f.Id).Forage = new ForageDef { JunkItemId = "weeds", JunkChance = f.Junk };

            // ---- Thieving: pickpocket NPCs. Fails knock your Stature down (teas restore it) and stun. ----
            // The coin skill: at 100% success each mark earns about twice the best gathering node of its level
            // (Tools/Balance). XP per hour is in line with the other skills.
            var thieving = Skill(c, "thieving", "Thieving", SkillKind.Gathering, "#9a72c4", "steal", "pickpocket the ", "pickpocket");
            thieving.About = "Pickpocket townsfolk for coins and loot. The coin skill. Getting caught stuns you and costs Stature; at 0 you're knocked out for a while, so bring tea. Higher level and mastery mean better odds.";
            // Loot rolls only on success. Rarity comes from the chance (see Rarity.Of).
            Mark(thieving, "npc_farmer", "Farmer", 1, 2.5, 6, 2, 10, 3, Coins(1, 3),
                new Drop("bread", 1, 1, 0.25), new Drop("feather", 2, 5, 0.15), new Drop("log_normal", 1, 3, 0.10),
                new Drop("bird_nest", 1, 1, 0.01));
            Mark(thieving, "npc_fisherman", "Fisherman", 10, 3.0, 10, 4, 18, 3, Coins(2, 6),
                new Drop("raw_shrimp", 2, 4, 0.30), new Drop("feather", 3, 8, 0.20), new Drop("shrimp", 1, 2, 0.08),
                new Drop("bird_nest", 1, 1, 0.01));
            Mark(thieving, "npc_guard", "Guard", 20, 3.0, 15, 6, 30, 4, Coins(3, 9),
                new Drop("bread", 1, 2, 0.25), new Drop("bar_bronze", 1, 2, 0.15), new Drop("bar_iron", 1, 1, 0.10),
                new Drop("bar_steel", 1, 1, 0.02));
            Mark(thieving, "npc_merchant", "Merchant", 35, 3.5, 22, 8, 40, 4, Coins(5, 15),
                new Drop("coal", 2, 5, 0.25), new Drop("bar_iron", 1, 3, 0.12), new Drop("bar_steel", 1, 2, 0.05),
                new Drop("sapphire", 1, 1, 0.03), new Drop("gold_ring", 1, 1, 0.005));
            Mark(thieving, "npc_noble", "Noble", 50, 4.0, 32, 12, 60, 5, Coins(8, 20),
                new Drop("bread", 2, 3, 0.30), new Drop("bar_steel", 1, 3, 0.10), new Drop("sapphire", 1, 1, 0.06),
                new Drop("gold_ring", 1, 1, 0.02));
            Mark(thieving, "npc_knight", "Knight", 65, 4.5, 45, 18, 90, 5, Coins(15, 35),
                new Drop("salmon", 1, 2, 0.25), new Drop("bar_steel", 1, 3, 0.15), new Drop("bar_duskite", 1, 2, 0.10),
                new Drop("sapphire", 1, 1, 0.04), new Drop("gold_ring", 1, 1, 0.01));
            Mark(thieving, "npc_archmage", "Archmage", 80, 5.0, 58, 24, 120, 6, Coins(25, 60),
                new Drop("glimmerfin", 1, 2, 0.20), new Drop("sapphire", 1, 2, 0.12), new Drop("bar_starsteel", 1, 1, 0.05),
                new Drop("gold_ring", 1, 1, 0.02));
            Mark(thieving, "npc_treasurer", "Royal Treasurer", 90, 5.5, 72, 28, 140, 6, Coins(60, 120),
                new Drop("sapphire", 1, 3, 0.10), new Drop("gold_ring", 1, 1, 0.05), new Drop("bar_starsteel", 1, 2, 0.04),
                new Drop("moonray", 1, 1, 0.15));

            // ---- Sailing: a career in three ranks (Ranks.cs). Crew other people's ships for a wage, then sail a skiff
            // of your own (Crafting) and keep the cargo, then captain a ship: only a captain hires a crew. ----
            Sailing(c);

            // ---- Farming: plots that grow on their own while you do anything else (Game.Farm.cs) ----
            Farming(c);

            // ---- Processing (fed by gathering) ----
            var smithing = Skill(c, "smithing", "Smithing", SkillKind.Processing, "#d0663c", "smith", "smelt a ", "smith");
            smithing.About = "Smelt ore into bars, then hammer bars into weapons and armour. Your main source of melee gear.";
            Recipe(smithing, "smelt_bronze", "Bronze Bar", 1, 2.0, 6, "bar_bronze", new ItemStack("ore_copper", 1), new ItemStack("ore_tin", 1)).Group = "Bronze";
            Recipe(smithing, "smelt_iron", "Iron Bar", 10, 2.0, 12, "bar_iron", new ItemStack("ore_iron", 1)).Group = "Iron";
            Recipe(smithing, "smelt_steel", "Steel Bar", 30, 2.5, 18, "bar_steel", new ItemStack("ore_iron", 1), new ItemStack("coal", 2)).Group = "Steel";
            Recipe(smithing, "smelt_duskite", "Duskite Bar", 50, 3.0, 28, "bar_duskite", new ItemStack("ore_duskite", 1), new ItemStack("coal", 2)).Group = "Duskite";
            Recipe(smithing, "smelt_starsteel", "Starsteel Bar", 70, 3.5, 40, "bar_starsteel", new ItemStack("ore_starsteel", 1), new ItemStack("coal", 3)).Group = "Starsteel";
            // Gear: 2s + 0.5s per bar, xp per bar by tier. Ordered by level, after the bars they need.
            foreach (var g in gearRecipes) Recipe(smithing, "smith_" + g.Item.Id, g.Item.Name, g.Level, 2.0 + 0.5 * g.Bars, g.Bars * g.XpPerBar, g.Item.Id, new ItemStack(g.Bar, g.Bars)).Group = g.Group;

            var cooking = Skill(c, "cooking", "Cooking", SkillKind.Processing, "#d99a3f", "cook", "cook ", "cook");
            cooking.About = "Cook raw fish into food that heals you in Combat, and brew foraged plants into teas that restore your Stature while Thieving.";
            Recipe(cooking, "cook_shrimp", "Shrimp", 1, 2.0, 12, "shrimp", new ItemStack("raw_shrimp", 1));
            Recipe(cooking, "cook_perch", "Perch", 10, 2.2, 18, "perch", new ItemStack("raw_perch", 1));
            Recipe(cooking, "cook_trout", "Trout", 20, 2.5, 26, "trout", new ItemStack("raw_trout", 1));
            Recipe(cooking, "cook_mackerel", "Mackerel", 30, 2.8, 33, "mackerel", new ItemStack("raw_mackerel", 1));
            Recipe(cooking, "cook_salmon", "Salmon", 40, 3.0, 40, "salmon", new ItemStack("raw_salmon", 1));
            Recipe(cooking, "cook_glimmerfin", "Glimmerfin", 60, 3.5, 60, "glimmerfin", new ItemStack("raw_glimmerfin", 1));
            Recipe(cooking, "cook_sturgeon", "Sturgeon", 70, 3.8, 72, "sturgeon", new ItemStack("raw_sturgeon", 1));
            Recipe(cooking, "cook_moonray", "Moonray", 80, 4.0, 85, "moonray", new ItemStack("raw_moonray", 1));
            Recipe(cooking, "cook_fish_stew", "Hearty Fish Stew", 85, 4.2, 92, "fish_stew", new ItemStack("sturgeon", 1), new ItemStack("mushroom", 1));
            Recipe(cooking, "cook_anglerfish", "Anglerfish", 90, 4.3, 96, "anglerfish", new ItemStack("raw_anglerfish", 1));
            Recipe(cooking, "cook_glazed_moonray", "Glazed Moonray", 92, 4.5, 102, "glazed_moonray", new ItemStack("moonray", 1), new ItemStack("sunfruit", 1));
            Recipe(cooking, "cook_starfeast", "Starfeast Platter", 99, 5.0, 118, "starfeast",
                new ItemStack("moonray", 1), new ItemStack("glowcap", 1), new ItemStack("sunfruit", 1));
            foreach (var t in Teas) Recipe(cooking, "brew_" + t.Id, t.Name, t.Level, t.Seconds, t.Xp, t.Id, new ItemStack(t.Input, t.Amount));
            FarmDishes(c, cooking);

            // ---- Crafting: turns logs, feathers, bones, nests and gems into totems and jewellery ----
            var crafting = Skill(c, "crafting", "Crafting", SkillKind.Processing, "#5fb0a0", "carve", "craft ", "carve");
            crafting.About = "Turn logs, flax, feathers, bones, nests and gems into unstrung bows, bowstrings, blank staves, totems, armour and jewellery. Totems boost XP in other skills.";

            // ---- Fletching: bows and arrows for the Ranged style, from logs, flax, feathers and bars ----
            var fletching = Skill(c, "fletching", "Fletching", SkillKind.Processing, "#b89a5a", "fletch", "fletch ", "fletch");
            fletching.About = "String the bows Crafting carves, and whittle arrows tipped with metal and fletched with feathers. Every bow shot uses an arrow: no arrows, no Ranged.";
            CraftingRecipes(c, crafting, fletching);
            ArrowRecipes(c, fletching);

            // ---- Inscription: basic glyphs on bark, then Silverbark binds them into combination glyphs ----
            var inscription = Skill(c, "inscription", "Inscription", SkillKind.Processing, "#6f86d6", "inscribe", "inscribe ", "inscribe");
            inscription.About = "Write basic magic glyphs on bark, bind them into stronger glyphs with Silverbark, and inscribe the blank staves Crafting carves. Magic spells burn glyphs as ammo: no glyphs, no Magic.";
            InscriptionRecipes(c, inscription);
            StaffInscriptions(c, inscription);
            MagicSpells(c);
            RobeRecipes(c, crafting); // robes take glyphs, so they come after Inscription
            Workplaces(c, crafting, smithing); // some take cloth

            // ---- Combat skills ----
            // Melee, Ranged and Magic are the combat styles: the weapon you wear picks one (CombatStyle.cs).
            Skill(c, SkillIds.Melee, "Melee", SkillKind.Combat, "#c2483f").About = "Close-range combat style. Trains while you fight with a melee weapon (blades, clubs); raises your accuracy and max hit. Spend its skill points in the tree below.";
            Skill(c, SkillIds.Ranged, "Ranged", SkillKind.Combat, "#a8c24a").About = "Bow combat style. Trains while you fight with a bow; every shot uses an arrow from Crafting (the best you have). Spend its skill points in the tree below.";
            Skill(c, SkillIds.Magic, "Magic", SkillKind.Combat, "#6a6ae8").About = "Spell combat style. Trains while you fight with a staff; every attack casts your spell, using its glyphs from Inscription. Spend its skill points in the tree below.";
            SkillTrees(c);
            Skill(c, SkillIds.Questing, "Questing", SkillKind.Quest, "#d6b45a").About = "Trained only by quests. Each step you finish and each quest you complete gives Questing XP; later quests need a Questing level.";
            Skill(c, SkillIds.Hitpoints, "Hitpoints", SkillKind.Combat, "#c9566b").About = "Your health. Trains in every fight, whatever the style; more levels mean more HP to survive tougher monsters.";

            // ---- Monsters (HP is x10 scale like the player's), nearest to town first ----
            // Training Yard: dummies to practise on. They barely hit back, so a new player needs no food.
            var straw = c.AddMonster(new MonsterDef { Id = "straw_dummy", Name = "Straw Dummy", Hitpoints = 8, MaxHit = 1, AttackLevel = 1, DefenceLevel = 1, AttackSeconds = 4.0 });
            straw.Drops.Add(new Drop("coins", 1, 2, 0.5));
            straw.Drops.Add(new Drop("log_normal", 1, 1, 0.2));
            var wooden = c.AddMonster(new MonsterDef { Id = "wooden_dummy", Name = "Wooden Dummy", Hitpoints = 12, MaxHit = 2, AttackLevel = 1, DefenceLevel = 3, AttackSeconds = 3.6 });
            wooden.Drops.Add(new Drop("coins", 1, 4, 0.6));
            wooden.Drops.Add(new Drop("log_normal", 1, 2, 0.4));
            var armoured = c.AddMonster(new MonsterDef { Id = "armoured_dummy", Name = "Armoured Dummy", Hitpoints = 16, MaxHit = 3, AttackLevel = 1, DefenceLevel = 6, AttackSeconds = 3.2 });
            armoured.Drops.Add(new Drop("coins", 2, 6, 0.7));
            armoured.Drops.Add(new Drop("ore_copper", 1, 2, 0.2));
            armoured.Drops.Add(new Drop("ore_tin", 1, 2, 0.2));
            armoured.Drops.Add(new Drop("bar_bronze", 1, 1, 0.04));

            var chicken = c.AddMonster(new MonsterDef { Id = "chicken", Name = "Chicken", Hitpoints = 20, MaxHit = 5, AttackLevel = 1, DefenceLevel = 1 });
            chicken.Drops.Add(new Drop("feather", 5, 15));
            chicken.Drops.Add(new Drop("bones"));
            chicken.Drops.Add(new Drop("coins", 1, 6, 0.5));
            chicken.Drops.Add(new Drop("raw_shrimp", 1, 3, 0.25));
            chicken.Drops.Add(new Drop("log_normal", 1, 3, 0.25));

            var goblin = c.AddMonster(new MonsterDef { Id = "goblin", Name = "Goblin", Hitpoints = 70, MaxHit = 50, AttackLevel = 5, DefenceLevel = 4, AttackSeconds = 2.6 });
            goblin.Drops.Add(new Drop("bones"));
            goblin.Drops.Add(new Drop("coins", 8, 30, 0.8));
            goblin.Drops.Add(new Drop("ore_copper", 2, 5, 0.3));
            goblin.Drops.Add(new Drop("ore_tin", 2, 5, 0.3));
            goblin.Drops.Add(new Drop("bar_bronze", 1, 2, 0.12));
            goblin.Drops.Add(new Drop("ore_iron", 1, 3, 0.08));
            goblin.Drops.Add(new Drop("bow_normal", 1, 1, 0.04));
            goblin.Drops.Add(new Drop("hide_leather", 1, 2, 0.3));

            // Higher monsters: tougher, with drops that feed Smithing (ores, bars) and rare gear only they drop.
            var bandit = c.AddMonster(new MonsterDef { Id = "bandit", Name = "Bandit", Hitpoints = 120, MaxHit = 175, AttackLevel = 12, DefenceLevel = 10, AttackSeconds = 2.4 });
            bandit.Drops.Add(new Drop("bones"));
            bandit.Drops.Add(new Drop("coins", 15, 50, 0.8));
            bandit.Drops.Add(new Drop("bread", 1, 2, 0.3));
            bandit.Drops.Add(new Drop("ore_iron", 2, 4, 0.25));
            bandit.Drops.Add(new Drop("bar_iron", 1, 2, 0.08));
            bandit.Drops.Add(new Drop("bronze_sword", 1, 1, 0.03));
            bandit.Drops.Add(new Drop("iron_sword", 1, 1, 0.01));
            bandit.Drops.Add(new Drop("staff_normal", 1, 1, 0.03));
            bandit.Drops.Add(new Drop("hide_leather", 1, 2, 0.3));
            bandit.Drops.Add(new Drop("hide_hard", 1, 1, 0.1));

            var skeleton = c.AddMonster(new MonsterDef { Id = "skeleton", Name = "Skeleton", Hitpoints = 220, MaxHit = 450, AttackLevel = 22, DefenceLevel = 22, AttackSeconds = 2.6 });
            skeleton.Drops.Add(new Drop("bones", 2, 4));
            skeleton.Drops.Add(new Drop("coins", 20, 60, 0.6));
            skeleton.Drops.Add(new Drop("coal", 2, 5, 0.3));
            skeleton.Drops.Add(new Drop("bar_steel", 1, 1, 0.05));
            skeleton.Drops.Add(new Drop("iron_helmet", 1, 1, 0.02));
            skeleton.Drops.Add(new Drop("bone_helmet", 1, 1, 0.01));
            skeleton.Drops.Add(new Drop("hide_hard", 1, 2, 0.3));

            var troll = c.AddMonster(new MonsterDef { Id = "troll", Name = "Troll", Hitpoints = 400, MaxHit = 820, AttackLevel = 35, DefenceLevel = 32, AttackSeconds = 3.0 });
            troll.Drops.Add(new Drop("bones", 2, 3));
            troll.Drops.Add(new Drop("coins", 40, 120, 0.8));
            troll.Drops.Add(new Drop("log_willow", 3, 8, 0.3));
            troll.Drops.Add(new Drop("bar_steel", 1, 3, 0.1));
            troll.Drops.Add(new Drop("sapphire", 1, 1, 0.03));
            troll.Drops.Add(new Drop("troll_club", 1, 1, 0.008));
            troll.Drops.Add(new Drop("hide_troll", 1, 2, 0.35));

            var wyvern = c.AddMonster(new MonsterDef { Id = "wyvern", Name = "Wyvern", Hitpoints = 650, MaxHit = 1200, AttackLevel = 50, DefenceLevel = 48, AttackSeconds = 2.8 });
            wyvern.Drops.Add(new Drop("bones", 3, 5));
            wyvern.Drops.Add(new Drop("feather", 10, 20, 0.6));
            wyvern.Drops.Add(new Drop("coins", 80, 200, 0.9));
            wyvern.Drops.Add(new Drop("bar_steel", 2, 4, 0.15));
            wyvern.Drops.Add(new Drop("ore_duskite", 2, 4, 0.12));
            wyvern.Drops.Add(new Drop("sapphire", 1, 1, 0.06));
            wyvern.Drops.Add(new Drop("gold_ring", 1, 1, 0.02));
            wyvern.Drops.Add(new Drop("wyvern_shield", 1, 1, 0.008));
            wyvern.Drops.Add(new Drop("hide_wyvern", 1, 2, 0.3));

            // Late monsters (combat 60-90): need duskite/starsteel gear and good food. Each has one rare piece of gear.
            var golem = c.AddMonster(new MonsterDef { Id = "stone_golem", Name = "Stone Golem", Hitpoints = 900, MaxHit = 1470, AttackLevel = 60, DefenceLevel = 66, AttackSeconds = 3.2 });
            golem.Drops.Add(new Drop("coins", 100, 260, 0.8));
            golem.Drops.Add(new Drop("coal", 4, 10, 0.5));
            golem.Drops.Add(new Drop("ore_duskite", 2, 5, 0.3));
            golem.Drops.Add(new Drop("ore_starsteel", 1, 2, 0.06));
            golem.Drops.Add(new Drop("sapphire", 1, 2, 0.05));
            golem.Drops.Add(new Drop("golem_helm", 1, 1, 0.008));

            var wraith = c.AddMonster(new MonsterDef { Id = "wraith", Name = "Wraith", Hitpoints = 1100, MaxHit = 1800, AttackLevel = 70, DefenceLevel = 62, AttackSeconds = 2.6 });
            wraith.Drops.Add(new Drop("coins", 140, 340, 0.85));
            wraith.Drops.Add(new Drop("bar_duskite", 1, 3, 0.15));
            wraith.Drops.Add(new Drop("raw_glimmerfin", 2, 5, 0.25));
            wraith.Drops.Add(new Drop("gold_ring", 1, 1, 0.03));
            wraith.Drops.Add(new Drop("wraith_blade", 1, 1, 0.007));

            var giant = c.AddMonster(new MonsterDef { Id = "frost_giant", Name = "Frost Giant", Hitpoints = 1500, MaxHit = 2200, AttackLevel = 80, DefenceLevel = 75, AttackSeconds = 3.0 });
            giant.Drops.Add(new Drop("bones", 3, 6));
            giant.Drops.Add(new Drop("coins", 200, 480, 0.85));
            giant.Drops.Add(new Drop("ore_starsteel", 2, 4, 0.25));
            giant.Drops.Add(new Drop("raw_moonray", 2, 4, 0.2));
            giant.Drops.Add(new Drop("bar_starsteel", 1, 2, 0.06));
            giant.Drops.Add(new Drop("frostplate", 1, 1, 0.006));

            var drake = c.AddMonster(new MonsterDef { Id = "elder_drake", Name = "Elder Drake", Hitpoints = 2200, MaxHit = 2800, AttackLevel = 90, DefenceLevel = 88, AttackSeconds = 3.0 });
            drake.Drops.Add(new Drop("bones", 4, 8));
            drake.Drops.Add(new Drop("feather", 15, 30, 0.5));
            drake.Drops.Add(new Drop("coins", 300, 750, 0.9));
            drake.Drops.Add(new Drop("bar_starsteel", 2, 4, 0.15));
            drake.Drops.Add(new Drop("sapphire", 1, 3, 0.1));
            drake.Drops.Add(new Drop("gold_ring", 1, 2, 0.05));
            drake.Drops.Add(new Drop("drakefang", 1, 1, 0.005));
            drake.Drops.Add(new Drop("hide_drake", 1, 2, 0.3));

            // ---- Areas: further from town as you go. Each opens after kills of the last foe of the one before. ----
            Area(c, "training_yard", "Training Yard", 0, null, 0, "Straw, wood and a dented breastplate. Every hero starts here.", "straw_dummy", "wooden_dummy", "armoured_dummy");
            Area(c, "town_outskirts", "Town Outskirts", 1, "armoured_dummy", 20, "Farms and fences, and something keeps stealing the hens.", "chicken", "goblin");
            Area(c, "forest_road", "Forest Road", 3, "goblin", 25, "The trade road into the trees. Travellers go in pairs.", "bandit");
            Area(c, "old_barrow", "Old Barrow", 6, "bandit", 25, "A burial mound the dead don't stay in.", "skeleton");
            Area(c, "troll_hills", "Troll Hills", 10, "skeleton", 25, "Boulders that sometimes stand up.", "troll");
            Area(c, "wyvern_crags", "Wyvern Crags", 15, "troll", 25, "Cliffs, nests and a lot of screeching.", "wyvern");
            Area(c, "deep_quarry", "Deep Quarry", 22, "wyvern", 25, "Abandoned when the rock started moving.", "stone_golem");
            Area(c, "hollow_marsh", "Hollow Marsh", 30, "stone_golem", 25, "Mist, reeds and lights you shouldn't follow.", "wraith");
            Area(c, "frostreach", "Frostreach", 40, "wraith", 25, "Snowfields where the footprints are too big.", "frost_giant");
            Area(c, "drakes_spire", "Drake's Spire", 55, "frost_giant", 25, "The mountain at the edge of every map.", "elder_drake");

            // ---- Pets: one per skill, found while training it ----
            Pet(c, "pet_woodcutting", "Bark the Beaver", "woodcutting", "Gnaws through logs faster than you can swing.");
            Pet(c, "pet_mining", "Pebble the Mole", "mining", "Smells copper from three rocks away.");
            Pet(c, "pet_fishing", "Gil the Otter", "fishing", "Shares exactly none of its catch.");
            Pet(c, "pet_smithing", "Ember the Salamander", "smithing", "Naps in the furnace. Somehow fine.");
            Pet(c, "pet_foraging", "Bramble the Hedgehog", "foraging", "Finds every berry. Eats most of them.");
            Pet(c, "pet_sailing", "Gully the Seagull", "sailing", "Rides the mast. Steals your lunch at every port.");
            Pet(c, "pet_thieving", "Slink the Ferret", "thieving", "Returns your coin pouch. Usually.");
            Pet(c, "pet_cooking", "Crumb the Raccoon", "cooking", "Taste-tests everything. Twice.");
            Pet(c, "pet_crafting", "Glint the Magpie", "crafting", "Collects the shiniest offcuts. Yours included.");
            Pet(c, "pet_inscription", "Inky the Octopus", "inscription", "Signs every glyph. Eight times.");
            Pet(c, "pet_fletching", "Quill the Porcupine", "fletching", "Grows its own arrows. Won't share them.");
            Pet(c, "pet_farming", "Clover the Rabbit", "farming", "Guards the cabbages. Eats the cabbages.");
            Pet(c, SkillIds.Melee, "Fang the Wolf Pup", SkillIds.Melee, "Bites first, asks questions never.");
            Pet(c, SkillIds.Ranged, "Talon the Falcon", SkillIds.Ranged, "Never misses. Lunch least of all.");
            Pet(c, SkillIds.Magic, "Hex the Owlet", SkillIds.Magic, "Knows one spell. It's 'hoot'.");
            Pet(c, "pet_questing", "Wisp the Marsh-light", SkillIds.Questing, "Followed you home from a quest. Won't say which.");
            Pet(c, SkillIds.Hitpoints, "Pip the Phoenix Chick", SkillIds.Hitpoints, "Gets back up. Every time.");

            // ---- Shop upgrades for every gathering/processing skill ----
            // ---- Careers: Apprentice, Practitioner (own workplace, Lv 40), Master (hires, Lv 60) in every non-combat skill ----
            Careers(c);

            Upgrades(c, "woodcutting", "Axe", "woodcutter");
            Upgrades(c, "mining", "Pickaxe", "miner");
            Upgrades(c, "fishing", "Harpoon", "fisher");
            Upgrades(c, "smithing", "Hammer", "smith");
            Upgrades(c, "cooking", "Pan", "cook");
            Upgrades(c, "thieving", "Fingerguards", "pickpocket");
            Upgrades(c, "foraging", "Sickle", "forager");
            Upgrades(c, "sailing", "Compass", "sailor");
            Upgrades(c, "crafting", "Knife", "crafter");
            Upgrades(c, "inscription", "Stylus", "scribe");
            Upgrades(c, "fletching", "Whittling Knife", "fletcher");
            Upgrades(c, "farming", "Hoe", "farmhand");
            Training(c);
            SkillingOutfits(c);
            SkillGloves(c);

            // Interface cosmetics. The id is the USS class (Rovlem.uss, "Cosmetics" section).
            Cosmetic(c, "theme_stone", "Stone & Gold", CosmeticSlot.Theme, 0, "Dark stone, parchment and gold. The classic look.", true);
            Cosmetic(c, "theme_ember", "Emberforge", CosmeticSlot.Theme, 50000, "Soot-black iron and glowing coals.");
            Cosmetic(c, "theme_frost", "Frostvale", CosmeticSlot.Theme, 50000, "Slate blue and pale ice.");
            Cosmetic(c, "theme_grove", "Elder Grove", CosmeticSlot.Theme, 50000, "Mossy bark and spring leaves.");
            Cosmetic(c, "frame_plain", "Plain edges", CosmeticSlot.Frame, 0, "Thin stone edges.", true);
            Cosmetic(c, "frame_gilded", "Gilded edges", CosmeticSlot.Frame, 100000, "Thick gold trim on every card.");
            Cosmetic(c, "frame_iron", "Riveted iron", CosmeticSlot.Frame, 100000, "Heavy square iron plating.");
            Cosmetic(c, "frame_neon_trail", "Neon Trail", CosmeticSlot.Frame, 250000, "A comet of cyan light runs round every card.");
            Cosmetic(c, "frame_back_glow", "Back Glow", CosmeticSlot.Frame, 200000, "A magenta glow breathes along the edges.");
            Cosmetic(c, "frame_twin_comets", "Twin Comets", CosmeticSlot.Frame, 300000, "Pink and cyan trails chase each other round the rim.");
            Cosmetic(c, "frame_prism", "Prism Rim", CosmeticSlot.Frame, 400000, "A slowly turning rainbow border.");
            Cosmetic(c, "frame_flicker", "Flicker Sign", CosmeticSlot.Frame, 200000, "A green neon tube that buzzes like an old shop sign.");
            Cosmetic(c, "frame_circuit", "Circuit Corners", CosmeticSlot.Frame, 150000, "Amber brackets lock onto the corners and breathe.");
            Cosmetic(c, "frame_marquee", "Marquee", CosmeticSlot.Frame, 200000, "Marching lights circle the edge like a theatre sign.");
            Cosmetic(c, "frame_pulse_ring", "Pulse Ring", CosmeticSlot.Frame, 200000, "Rings ripple in from the edge like a sonar ping.");
            Cosmetic(c, "frame_scanline", "Scanline", CosmeticSlot.Frame, 150000, "A violet sheen sweeps across every few seconds.");
            Cosmetic(c, "frame_double_tube", "Double Tube", CosmeticSlot.Frame, 250000, "Pink and cyan tubes humming in sync.");
            Cosmetic(c, "frame_aurora", "Aurora Halo", CosmeticSlot.Frame, 400000, "A soft drifting haze of colour round the edges.");
            Cosmetic(c, "frame_gilded_trail", "Gilded Trail", CosmeticSlot.Frame, 300000, "The light trail in your theme's gold.");
            Cosmetic(c, "bg_plain", "Plain stone", CosmeticSlot.Background, 0, "A plain dark backdrop.", true);
            Cosmetic(c, "bg_cobble", "Cobblestone", CosmeticSlot.Background, 75000, "Rounded stones. Quiet enough for every screen.");
            Cosmetic(c, "bg_parchment", "Parchment Grain", CosmeticSlot.Background, 75000, "Warm grain like an old map.");
            Cosmetic(c, "bg_planks", "Oak Planks", CosmeticSlot.Background, 75000, "Tavern floorboards.");
            Cosmetic(c, "bg_scales", "Dragon Scales", CosmeticSlot.Background, 150000, "Overlapping green-black scales.");
            Cosmetic(c, "bg_keep_wall", "Keep Wall", CosmeticSlot.Background, 75000, "Offset bricks and dark mortar.");
            Cosmetic(c, "bg_leather", "Tooled Leather", CosmeticSlot.Background, 100000, "Diamond-quilted leather.");
            Cosmetic(c, "bg_runes", "Rune Stone", CosmeticSlot.Background, 150000, "Faint gold runes carved into the stone.");
            Cosmetic(c, "bg_embers", "Rising Embers", CosmeticSlot.Background, 250000, "Sparks drift up from a warm glow.");
            Cosmetic(c, "bg_night_sky", "Night Sky", CosmeticSlot.Background, 250000, "Deep blue with twinkling stars.");
            Cosmetic(c, "bg_synthwave", "Synthwave Grid", CosmeticSlot.Background, 300000, "A neon grid rolling toward the horizon.");
            Cosmetic(c, "bg_hex", "Hex Mesh", CosmeticSlot.Background, 200000, "Cyan honeycomb with a slow glow sweep.");
            Cosmetic(c, "bg_neon_rain", "Neon Rain", CosmeticSlot.Background, 250000, "Thin cyan streaks falling through the dark.");
            Cosmetic(c, "button_classic", "Classic", CosmeticSlot.Button, 0, "Stone buttons, gold for the main one.", true);
            Cosmetic(c, "button_gilded", "Gilded", CosmeticSlot.Button, 50000, "Polished gold with a raised edge.");
            Cosmetic(c, "button_wax_seal", "Wax Seal", CosmeticSlot.Button, 75000, "Red sealing wax.");
            Cosmetic(c, "button_stone", "Carved Stone", CosmeticSlot.Button, 50000, "Chunky stone blocks that sink when pressed.");
            Cosmetic(c, "button_scroll", "Scroll", CosmeticSlot.Button, 75000, "Parchment with rolled ends and inked links.");
            Cosmetic(c, "button_iron", "Riveted Iron", CosmeticSlot.Button, 75000, "Cold steel plates with four rivets.");
            Cosmetic(c, "button_rune", "Rune Glow", CosmeticSlot.Button, 150000, "A slow violet arcane pulse.");
            Cosmetic(c, "button_neon_outline", "Neon Outline", CosmeticSlot.Button, 150000, "Glowing cyan and pink tubes.");
            Cosmetic(c, "button_neon_fill", "Neon Fill", CosmeticSlot.Button, 150000, "Solid magenta that hums with light.");
            Cosmetic(c, "button_neon_trail", "Neon Trail", CosmeticSlot.Button, 200000, "Light runs round the edge of every button.");
            Cosmetic(c, "button_glitch", "Glitch", CosmeticSlot.Button, 150000, "Split pink and cyan text that jitters now and then.");
            Cosmetic(c, "button_pixel", "8-bit", CosmeticSlot.Button, 75000, "Chunky pixel blocks to match the sprites.");
            Cosmetic(c, "button_shine", "Shine Sweep", CosmeticSlot.Button, 100000, "Gold with a glint that sweeps across.");
            Cosmetic(c, "cursor_system", "System pointer", CosmeticSlot.Cursor, 0, "Your computer's own pointer.", true);
            Cosmetic(c, "cursor_gilded_arrow", "Gilded Arrow", CosmeticSlot.Cursor, 50000, "The classic pointer in polished gold.");
            Cosmetic(c, "cursor_gauntlet", "Iron Gauntlet", CosmeticSlot.Cursor, 75000, "A plated fist with one finger out. Turns gold over buttons.");
            Cosmetic(c, "cursor_sword", "Sword", CosmeticSlot.Cursor, 75000, "Point with the tip of a blade.");
            Cosmetic(c, "cursor_quill", "Quill", CosmeticSlot.Cursor, 100000, "A scribe's feather. Leaves an ink blot on click.");
            Cosmetic(c, "cursor_wand", "Wand", CosmeticSlot.Cursor, 150000, "A twinkling star tip that sparks on click.");
            Cosmetic(c, "cursor_pickaxe", "Pickaxe", CosmeticSlot.Cursor, 75000, "The miner's tool, tip first.");
            Cosmetic(c, "cursor_torch", "Torch", CosmeticSlot.Cursor, 150000, "A flickering flame lights the way.");
            Cosmetic(c, "cursor_glove", "8-bit Glove", CosmeticSlot.Cursor, 75000, "A white retro glove with a green cuff.");
            Cosmetic(c, "cursor_neon_arrow", "Neon Arrow", CosmeticSlot.Cursor, 100000, "A cyan tube outline.");
            Cosmetic(c, "cursor_crosshair", "Neon Crosshair", CosmeticSlot.Cursor, 150000, "A pink reticle that pulses on every click.");
            Cosmetic(c, "cursor_comet", "Comet", CosmeticSlot.Cursor, 200000, "A bright arrow that leaves a trail as it moves.");
            Cosmetic(c, "cursor_rune_ring", "Rune Ring", CosmeticSlot.Cursor, 200000, "A violet reticle with runes, slowly turning.");

            // ---- Quests (after areas and skills: bosses live in an area, quest nodes in a skill) ----
            QuestContent(c);

            // Last, so every skill, monster, pet and quest above gets its achievements.
            Achievements.AddDefaults(c);

            Descriptions.Apply(c);
            return c;
        }

        static NpcDef Npc(GameContent c, string id, string name, string title)
        {
            return c.AddNpc(new NpcDef { Id = id, Name = name, Title = title });
        }

        static DialogueLine Say(string speaker, string text, string ifChoice = null) { return new DialogueLine(speaker, text, ifChoice); }

        static QuestStep Step(QuestDef q, string id, QuestStepKind kind, string objective, double xp, string journal, params DialogueLine[] lines)
        {
            var s = new QuestStep { Id = id, Kind = kind, Objective = objective, Xp = xp, Journal = journal };
            s.Lines.AddRange(lines);
            q.Steps.Add(s);
            return s;
        }

        /// <summary>A quest-only node for a Node step: idled like any node, but only while its quest is on that step.</summary>
        static NodeDef QuestNode(GameContent c, QuestDef q, string skillId, string id, string name, int level, double seconds, double xp)
        {
            return c.Skill(skillId).AddQuestNode(new NodeDef { Id = id, Name = name, LevelRequired = level, ActionSeconds = seconds, Xp = xp, QuestId = q.Id, Group = "Quest" });
        }

        /// <summary>Story quests. Each one: an NPC, requirements, steps told through dialogue, and a payoff (CONTENT_RULES.md).</summary>
        static void QuestContent(GameContent c)
        {
            const string you = DialogueLine.Player;
            Npc(c, "maren", "Maren Vell", "Ferrywoman");
            Npc(c, "tobin", "Tobin Vell", "Maren's brother");
            Npc(c, "lamplighter", "The Drowned Lamplighter", "Keeper of the marsh-lights");
            Npc(c, "odda", "Odda Brisk", "Farmer");
            Npc(c, "grubb", "Grubb", "A very small goblin");

            HenThief(c);

            // ---- The Lantern in the Reeds (Hollow Marsh) ----
            var q = c.AddQuest(new QuestDef
            {
                Id = "lantern_in_the_reeds", Name = "The Lantern in the Reeds", Giver = "maren", AreaId = "hollow_marsh", Xp = 3000,
                Summary = "Maren's brother Tobin followed the marsh-lights three nights ago and never came back. She can't leave the ferry. You can.",
            });
            q.Requires.Add(Requirement.AreaOpen("hollow_marsh"));
            q.Requires.Add(Requirement.Skill("foraging", 60));
            q.Requires.Add(Requirement.Skill("inscription", 45));
            q.Requires.Add(Requirement.Skill("crafting", 40));
            q.Requires.Add(Requirement.Skill("thieving", 50));
            q.Requires.Add(Requirement.Combat(60));
            q.Reward.Coins = 5000;
            q.Reward.NodeSkillId = "fishing";
            q.Reward.NodeId = "spot_ferry_landing";

            Step(q, "marens_plea", QuestStepKind.Talk, "Hear Maren out", 250,
                "Maren Vell's brother Tobin followed the marsh-lights into the Hollow Reeds. I said I'd find him.",
                Say("maren", "You came through the Quarry? Then you can handle mud. Please, listen."),
                Say("maren", "Three nights back my brother Tobin saw lights out in the reeds. Little green lanterns, bobbing. He said someone was lost out there and took his own lantern after them."),
                Say("maren", "He hasn't come back. The ferry can't run itself, and I can't swim. Folk say you shouldn't follow the lights."),
                Say(you, "Then I won't follow them. I'll find him."),
                Say("maren", "Start where the reeds grow tallest. If he dropped anything, it'll be there.")).Button = "I'll find him";

            var wade = Step(q, "wade_reeds", QuestStepKind.Node, "Wade the Hollow Reeds (Foraging)", 2000,
                "Deep in the reeds I found Tobin's lantern, cold and wet, with glyphs etched into the glass.",
                Say("maren", "Mind the sinkholes. The reeds close behind you."));
            wade.Node = QuestNode(c, q, "foraging", "quest_wade_reeds", "Wade the Hollow Reeds", 60, 6.0, 46);
            wade.Count = 450;
            wade.KeyItem = "Tobin's Lantern";

            var read = Step(q, "read_glyphs", QuestStepKind.Node, "Read the lantern's glyphs (Inscription)", 2000,
                "The glyphs are a binding: a lamplighter, drowned long ago, keeps lost souls in his lantern to light his way. Tobin is one of them now. The glyphs also name his lighthouse.",
                Say(you, "These marks aren't Tobin's. They're old, and they're still warm."),
                Say("maren", "Can you read them? Take Silverbark from my stores if you've none. Old binding glyphs only show up on it."));
            read.Node = QuestNode(c, q, "inscription", "quest_read_glyphs", "Read the Lantern's Glyphs", 45, 7.5, 90);
            read.Node.Inputs.Add(new ItemStack("bark_silver", 1));
            read.Count = 240;

            var ward = Step(q, "ward_lantern", QuestStepKind.Node, "Ward the lantern (Crafting)", 1000,
                "I set sapphires and Smoke Glyphs into Tobin's lantern. It burns blue now, and the marsh-lights can't pull me in while I carry it.",
                Say(you, "If he binds souls with glyphs, I can ward against him with glyphs. Smoke to hide, sapphires to hold it."));
            ward.Node = QuestNode(c, q, "crafting", "quest_ward_lantern", "Ward the Lantern", 40, 30.0, 300);
            ward.Node.Inputs.Add(new ItemStack("sapphire", 2));
            ward.Node.Inputs.Add(new ItemStack("glyph_smoke", 20));
            ward.Count = 1;
            ward.KeyItem = "Warded Lantern";

            var sneak = Step(q, "slip_past", QuestStepKind.Node, "Slip past the Lightkeepers (Thieving)", 2000,
                "I got through the drowned lighthouse by keeping to the dark between the Lightkeepers' lamps. The lamplighter waits at the top.",
                Say("maren", "The lighthouse is half under the water now. Things walk its stairs with lamps for heads. Don't let them see you."));
            sneak.Node = QuestNode(c, q, "thieving", "quest_slip_past", "Slip past the Lightkeepers", 50, 5.0, 40);
            sneak.Node.Theft = new TheftDef { MinHit = 30, MaxHit = 150, StunSeconds = 5 };
            sneak.Count = 240;

            var boss = c.AddQuestBoss(new MonsterDef { Id = "drowned_lamplighter", Name = "The Drowned Lamplighter", Hitpoints = 2400, MaxHit = 1500, AttackLevel = 68, DefenceLevel = 64, AttackSeconds = 2.8 }, "hollow_marsh");
            boss.Drops.Add(new Drop("coins", 600, 1200));
            boss.Drops.Add(new Drop("bar_duskite", 2, 4));
            var fight = Step(q, "lamplighter", QuestStepKind.Boss, "Defeat the Drowned Lamplighter", 3000,
                "I beat the Drowned Lamplighter. His lantern rolled across the floor, full of small green lights. One of them kept knocking against the glass.",
                Say("lamplighter", "Another light come to join my lantern? Good. The marsh is very dark."),
                Say(you, "I came for Tobin Vell."),
                Say("lamplighter", "Then come and take him."));
            fight.Boss = boss;

            var choice = Step(q, "lantern_choice", QuestStepKind.Choice, "Decide what to do with the lantern", 500, null,
                Say(you, "The lantern hums in my hands. Every light in it is someone the marsh took. Tobin's is the one knocking."),
                Say(you, "Break it, and they all go free. Or keep it. A lantern like this could light any fight."));
            var shatter = new QuestChoice
            {
                Id = "shatter", Label = "Shatter the lantern", Hint = "Every soul goes free and Tobin comes home. +5% Foraging speed for good.",
                Journal = "I shattered the lantern. The lights rose out of the reeds, and one of them was Tobin.",
            };
            shatter.Reward.SpeedSkillId = "foraging";
            shatter.Reward.Speed = 0.05;
            var keep = new QuestChoice
            {
                Id = "keep", Label = "Keep the lantern", Hint = "Its power is yours: the Lamplighter's Lantern (off-hand). Tobin stays a light in the reeds.",
                Journal = "I kept the lantern. It lights my way now. Somewhere in it, a light still knocks.",
            };
            keep.Reward.Items.Add(new ItemStack("lamplighter_lantern", 1));
            choice.Choices.Add(shatter);
            choice.Choices.Add(keep);

            Step(q, "landing", QuestStepKind.Talk, "Return to Maren at the landing", 500,
                "Back at the landing. The ferry runs again, and Maren lets me fish from it.",
                Say("tobin", "I remember lights, and cold, and then you. Thank you.", "shatter"),
                Say("maren", "He's home. He's soaked and he won't stop talking, and he's home.", "shatter"),
                Say("maren", "Tobin knows the dry paths through the reeds better than anyone. He'll show you. And the ferry's yours to fish from, any time.", "shatter"),
                Say("maren", "You found him. And you kept him in a box.", "keep"),
                Say(you, "The lantern was too strong to waste.", "keep"),
                Say("maren", "Take the ferry when you like. I'll be on the far side.", "keep")).Button = "Farewell";
        }

        /// <summary>The Hen Thief (Town Outskirts): the first quest, for brand-new players. Every step is level 1-5.</summary>
        static void HenThief(GameContent c)
        {
            const string you = DialogueLine.Player;
            var q = c.AddQuest(new QuestDef
            {
                Id = "hen_thief", Name = "The Hen Thief", Giver = "odda", AreaId = "town_outskirts", Xp = 400,
                Summary = "Something keeps stealing Farmer Odda's hens. Six gone this week, and nobody's seen a thing.",
            });
            q.Requires.Add(Requirement.AreaOpen("town_outskirts"));
            q.Requires.Add(Requirement.Skill("foraging", 5));
            q.Reward.Coins = 300;
            q.Reward.NodeSkillId = "foraging";
            q.Reward.NodeId = "henhouse";

            Step(q, "oddas_hens", QuestStepKind.Talk, "Hear Odda out", 100,
                "Farmer Odda has lost six hens. Feathers by the fence, small muddy footprints. I said I'd find the thief.",
                Say("odda", "You! You look like you can hit things. Someone's taking my hens."),
                Say("odda", "Six this week. No blood, no noise. Just feathers by the fence and footprints, little ones, like a child's. Muddy."),
                Say(you, "A fox?"),
                Say("odda", "Foxes don't wear boots. Follow the feathers. I'll be here, counting what's left.")).Button = "I'll find them";

            var trail = Step(q, "follow_feathers", QuestStepKind.Node, "Follow the feathers (Foraging)", 200,
                "The feathers led through the hedges to a burrow under the old mill. It smells of hen and of something worse.",
                Say("odda", "They go off toward the old mill. Mind the nettles."));
            trail.Node = QuestNode(c, q, "foraging", "quest_follow_feathers", "Follow the Feathers", 1, 3.0, 10);
            trail.Count = 60;

            var bait = Step(q, "bait_trail", QuestStepKind.Bring, "Bait the trail with 10 cooked shrimp", 150,
                "I left a trail of shrimp from the burrow to the coop. Whatever it is, it was hungry enough to sniff at it.",
                Say(you, "Whatever lives in that burrow eats well. Hens, mostly. I'll give it something easier to find."),
                Say("odda", "Shrimp? It'll stink the whole yard out. Fine. Anything."));
            bait.Items.Add(new ItemStack("shrimp", 10));
            bait.Button = "Hand in";

            var watch = Step(q, "stake_out", QuestStepKind.Node, "Stake out the coop (Thieving)", 200,
                "I hid in the straw until the thief came for the shrimp: a goblin, barely knee-high, with a sack bigger than he is.",
                Say(you, "Now I wait in the straw and keep very still."));
            watch.Node = QuestNode(c, q, "thieving", "quest_stake_out", "Stake out the Coop", 1, 3.0, 10);
            watch.Count = 60;
            watch.KeyItem = "A sack of feathers";

            var grubb = c.AddQuestBoss(new MonsterDef { Id = "grubb", Name = "Grubb", Hitpoints = 90, MaxHit = 30, AttackLevel = 4, DefenceLevel = 3, AttackSeconds = 3.2 }, "town_outskirts");
            grubb.Drops.Add(new Drop("coins", 20, 60));
            grubb.Drops.Add(new Drop("bar_bronze", 1, 2));
            var fight = Step(q, "corner_grubb", QuestStepKind.Boss, "Corner the thief", 300,
                "I beat the goblin. His name is Grubb, and he says the hens were for his mum.",
                Say("grubb", "Not my shrimp! Finders keepers!"),
                Say(you, "And the hens?"),
                Say("grubb", "Also finders keepers!"));
            fight.Boss = grubb;

            var choice = Step(q, "grubb_choice", QuestStepKind.Choice, "Decide what to do with Grubb", 50, null,
                Say("grubb", "Don't tell the farmer. She has a pitchfork. I'll go away. Or I can work! I'm very good at finding eggs."),
                Say(you, "He could go home to the hills. Or Odda could use a hand who knows every hiding place in her yard."));
            var packing = new QuestChoice
            {
                Id = "packing", Label = "Send him packing", Hint = "Grubb goes home and the hens come back. +3% Cooking speed for good.",
                Journal = "I sent Grubb back to the hills. By morning, three of the hens had wandered home on their own.",
            };
            packing.Reward.SpeedSkillId = "cooking";
            packing.Reward.Speed = 0.03;
            var stay = new QuestChoice
            {
                Id = "stay", Label = "Let him stay as a farmhand", Hint = "Grubb works for Odda and gives you his lucky tooth: +2 accuracy, +2 strength (amulet).",
                Journal = "Grubb works for Odda now. He gave me his lucky tooth. He says it's lucky because it fell out on its own.",
            };
            stay.Reward.Items.Add(new ItemStack("grubbs_tooth", 1));
            choice.Choices.Add(packing);
            choice.Choices.Add(stay);

            Step(q, "back_to_odda", QuestStepKind.Talk, "Return to Odda", 100,
                "Back at the farm. Odda says I can gather feathers in her henhouse whenever I like.",
                Say("odda", "A goblin. A tiny one. Well. At least he's gone, and some of the girls found their own way home.", "packing"),
                Say("odda", "A goblin farmhand. He found nine eggs I didn't know I had, and he's eaten four of them.", "stay"),
                Say("grubb", "Only the small ones!", "stay"),
                Say("odda", "The henhouse is yours to pick over, feathers and all. Thank you.")).Button = "Farewell";
        }

        /// <summary>Combat's shop line: Melee, Ranged and Magic Training, repeatable attack speed for that style (priced
        /// like know-how). The same for every style, so none is ahead.</summary>
        static void Training(GameContent c)
        {
            foreach (var style in new[] { SkillIds.Melee, SkillIds.Ranged, SkillIds.Magic })
            {
                var u = c.AddUpgrade(new UpgradeDef
                {
                    Id = style + "_knowhow", Name = c.Skill(style).Name + " Training", SkillId = style, Kind = UpgradeKind.Efficiency,
                    BaseCost = 500, CostGrowth = 1.6, MaxLevel = 20, Value = 0.05,
                });
                u.Description = "+" + Format.Percent(u.Value) + " " + c.Skill(style).Name + " attack speed per level";
            }
        }

        /// <summary>
        /// Tool tiers (bronze/iron/steel/duskite/starsteel, +10% speed each, all stacking), repeatable know-how, and
        /// extra workers for one skill; processing skills also get Thrift (keep inputs) and Surplus (double output).
        /// Worker tiers are a list: add a worker by adding a row here (and a look in anim.py).
        /// </summary>
        static void Upgrades(GameContent c, string skillId, string tool, string worker)
        {
            var skill = c.Skill(skillId);
            string prev = null;
            foreach (var t in new[] {
                new { M = "bronze", N = "Bronze", Lvl = 1, Cost = 250L, Bars = 10 },
                new { M = "iron", N = "Iron", Lvl = 10, Cost = 2500L, Bars = 30 },
                new { M = "steel", N = "Steel", Lvl = 30, Cost = 15000L, Bars = 75 },
                new { M = "duskite", N = "Duskite", Lvl = 50, Cost = 120000L, Bars = 150 },
                new { M = "starsteel", N = "Starsteel", Lvl = 70, Cost = 750000L, Bars = 300 } })
            {
                var id = skillId + "_tool_" + t.M;
                var tu = c.AddUpgrade(new UpgradeDef
                {
                    Id = id, Name = t.N + " " + tool, SkillId = skillId, Kind = UpgradeKind.Tool, Material = t.M,
                    LevelRequired = t.Lvl, BaseCost = t.Cost, Value = 0.10, Requires = prev,
                });
                tu.Description = "+" + Format.Percent(tu.Value) + " " + skill.Name + " speed, stacking with your other tools";
                // Tools are forged from Smithing's bars: this is what bars are for.
                tu.Materials.Add(new ItemStack("bar_" + t.M, t.Bars));
                prev = id;
            }

            var kh = c.AddUpgrade(new UpgradeDef
            {
                Id = skillId + "_knowhow", Name = skill.Name + " Know-how", SkillId = skillId, Kind = UpgradeKind.Efficiency,
                BaseCost = 500, CostGrowth = 1.6, MaxLevel = 20, Value = 0.05,
            });
            kh.Description = "+" + Format.Percent(kh.Value) + " " + skill.Name + " speed per level";

            prev = null;
            // Hiring needs the Master rank (level Ranks.MasterLevel), so the first hire opens there.
            foreach (var w in new[] {
                new { N = 2, Name = "Second", Lvl = Ranks.MasterLevel, Cost = 10000L },
                new { N = 3, Name = "Third", Lvl = 70, Cost = 100000L },
                new { N = 4, Name = "Fourth", Lvl = 80, Cost = 400000L },
                new { N = 5, Name = "Fifth", Lvl = 90, Cost = 1500000L } })
            {
                var id = skillId + "_worker" + w.N;
                c.AddUpgrade(new UpgradeDef
                {
                    Id = id, Name = "Hire a " + w.Name.ToLowerInvariant() + " " + worker, SkillId = skillId, Kind = UpgradeKind.Worker,
                    LevelRequired = w.Lvl, BaseCost = w.Cost, Value = 1, Requires = prev,
                    Description = w.Name + " " + worker + " works alongside you: " + w.N + "x " + skill.Name + " progress",
                });
                prev = id;
            }

            // Gathering skills with a node a foreman can work (not Thieving: its marks catch you).
            if (Game.ForemanSkill(skill))
                c.AddUpgrade(new UpgradeDef
                {
                    Id = skillId + "_foreman", Name = skill.ForemanTitle == "Foreman" ? skill.Name + " Foreman" : skill.ForemanTitle, SkillId = skillId, Kind = UpgradeKind.Foreman,
                    LevelRequired = GameRules.ForemanLevel, BaseCost = GameRules.ForemanCost, Value = GameRules.ForemanRate,
                    Requires = skillId + "_worker2",
                    Description = (skill.ForemanTitle == "Foreman" ? "Keeps" : "Your " + skill.ForemanWord + " keeps") + " your " + worker + "s gathering on a node you pick while you train something else, at "
                        + (int)(GameRules.ForemanRate * 100) + "% speed. No XP",
                });

            // Speed alone can't make more from the same inputs; these do.
            if (skill.Kind != SkillKind.Processing) return;
            var thrift = c.AddUpgrade(new UpgradeDef
            {
                Id = skillId + "_thrift", Name = skill.Name + " Thrift", SkillId = skillId, Kind = UpgradeKind.Thrift,
                LevelRequired = 10, BaseCost = 5000, CostGrowth = 1.6, MaxLevel = 10, Value = 0.02,
            });
            thrift.Description = "+" + Format.Percent(thrift.Value) + " chance per level to keep a " + skill.Name + " recipe's materials";
            var surplus = c.AddUpgrade(new UpgradeDef
            {
                Id = skillId + "_surplus", Name = skill.Name + " Surplus", SkillId = skillId, Kind = UpgradeKind.Surplus,
                LevelRequired = 25, BaseCost = 8000, CostGrowth = 1.6, MaxLevel = 10, Value = 0.025,
            });
            surplus.Description = "+" + Format.Percent(surplus.Value) + " chance per level to make double " + skill.Name + " output";
        }

        /// <summary>Style armour bonuses at the first tier, by piece (head, body, legs): the same for plate (Melee),
        /// leather (Ranged) and robes (Magic), so no style is ahead. Only the defence differs: plate most, robes least.</summary>
        static readonly int[] ArmourAcc = { 2, 3, 2 }, ArmourStr = { 1, 2, 1 };

        sealed class LeatherTier { public string Id, N, Hide, HideName; public int HideValue, Wear, Craft; public double Mult, Xp; }

        /// <summary>Ranged leather: one hide per tier, dropped by monsters (goblins and bandits, then skeletons, trolls,
        /// wyverns and elder drakes). Worn at 1/20/40/60/80; the bonuses are the first tier's times Mult.</summary>
        static readonly LeatherTier[] LeatherTiers = {
            new LeatherTier { Id = "leather", N = "Leather", Hide = "hide_leather", HideName = "Leather Hide", HideValue = 6, Wear = 1, Craft = 6, Mult = 1.0, Xp = 10 },
            new LeatherTier { Id = "hardleather", N = "Hard Leather", Hide = "hide_hard", HideName = "Thick Hide", HideValue = 15, Wear = 20, Craft = 26, Mult = 2.75, Xp = 22 },
            new LeatherTier { Id = "trollhide", N = "Troll Hide", Hide = "hide_troll", HideName = "Troll Hide", HideValue = 35, Wear = 40, Craft = 46, Mult = 4.0, Xp = 36 },
            new LeatherTier { Id = "wyvernhide", N = "Wyvern Hide", Hide = "hide_wyvern", HideName = "Wyvern Hide", HideValue = 70, Wear = 60, Craft = 66, Mult = 5.5, Xp = 52 },
            new LeatherTier { Id = "drakehide", N = "Drakehide", Hide = "hide_drake", HideName = "Drake Hide", HideValue = 140, Wear = 80, Craft = 86, Mult = 7.0, Xp = 70 } };

        sealed class RobeTier { public string Id, N, Glyph; public int Wear, Craft; public double Mult, Xp; }

        /// <summary>Magic robes: one glyph per tier (Inscription), worn at 1/20/40/60/80 like leather.</summary>
        static readonly RobeTier[] RobeTiers = {
            new RobeTier { Id = "apprentice", N = "Apprentice", Glyph = "air", Wear = 1, Craft = 12, Mult = 1.0, Xp = 14 },
            new RobeTier { Id = "adept", N = "Adept", Glyph = "fire", Wear = 20, Craft = 29, Mult = 2.75, Xp = 26 },
            new RobeTier { Id = "mystic", N = "Mystic", Glyph = "storm", Wear = 40, Craft = 49, Mult = 4.0, Xp = 40 },
            new RobeTier { Id = "arcane", N = "Arcane", Glyph = "magma", Wear = 60, Craft = 69, Mult = 5.5, Xp = 56 },
            new RobeTier { Id = "void", N = "Void", Glyph = "void", Wear = 80, Craft = 89, Mult = 7.0, Xp = 75 } };

        sealed class GearRecipe { public ItemDef Item; public string Bar, Group; public int Bars, Level; public double XpPerBar; }

        /// <summary>
        /// Sword, helmet, shield, platelegs and platebody in each metal. The sword needs Melee, the armour any combat
        /// style, at the tier's level (1/10/20/40/60). Helmet, platelegs and platebody are Melee armour (their accuracy
        /// and max hit only count with Melee, like leather for Ranged and robes for Magic); the shield is any style. Bonuses are the bronze piece's times the tier's Mult. Each sells for 1.25x its bars. Returns the Smithing recipes, added with the skill.
        /// </summary>
        static List<GearRecipe> SmithedGear(GameContent c)
        {
            var recipes = new List<GearRecipe>();
            foreach (var t in new[] {
                new { M = "bronze", N = "Bronze", Wear = 1, Smith = 2, BarValue = 8, Xp = 8.0, Mult = 1.0 },
                new { M = "iron", N = "Iron", Wear = 10, Smith = 16, BarValue = 18, Xp = 16.0, Mult = 1.75 },
                new { M = "steel", N = "Steel", Wear = 20, Smith = 32, BarValue = 40, Xp = 24.0, Mult = 2.75 },
                new { M = "duskite", N = "Duskite", Wear = 40, Smith = 52, BarValue = 80, Xp = 32.0, Mult = 4.0 },
                new { M = "starsteel", N = "Starsteel", Wear = 60, Smith = 72, BarValue = 150, Xp = 40.0, Mult = 5.5 } })
            {
                // Piece: slot, bars, accuracy/strength/defence at bronze (times the tier's Mult, rounded).
                foreach (var p in new[] {
                    new { Id = "sword", N = "Sword", Slot = EquipSlot.Weapon, Bars = 1, Acc = 8, Str = 4, Def = 0 },
                    new { Id = "helmet", N = "Helmet", Slot = EquipSlot.Head, Bars = 1, Acc = ArmourAcc[0], Str = ArmourStr[0], Def = 4 },
                    new { Id = "shield", N = "Shield", Slot = EquipSlot.Shield, Bars = 2, Acc = 0, Str = 0, Def = 8 },
                    new { Id = "platelegs", N = "Platelegs", Slot = EquipSlot.Legs, Bars = 3, Acc = ArmourAcc[2], Str = ArmourStr[2], Def = 6 },
                    new { Id = "platebody", N = "Platebody", Slot = EquipSlot.Body, Bars = 5, Acc = ArmourAcc[1], Str = ArmourStr[1], Def = 10 } })
                {
                    double mult = t.Mult;
                    var it = Item(c, t.M + "_" + p.Id, t.N + " " + p.N, ItemCategory.Equipment, (int)Math.Round(p.Bars * t.BarValue * 1.25));
                    Wear(it, p.Slot, (int)Math.Round(p.Acc * mult), (int)Math.Round(p.Str * mult), (int)Math.Round(p.Def * mult),
                        p.Slot == EquipSlot.Shield ? null : SkillIds.Melee, t.Wear);
                    recipes.Add(new GearRecipe { Item = it, Bar = "bar_" + t.M, Group = t.N, Bars = p.Bars, Level = t.Smith + recipes.Count % 5 * 2, XpPerBar = t.Xp });
                }
            }
            return recipes;
        }

        /// <summary>A gem: its Mining rock (Lvl, Sec, Xp, Chance of the gem per action) and its Crafting ring.</summary>
        public sealed class GemDef
        {
            public string Id, N, Rock, RockName;
            public int Value, Lvl, RingLvl, RingWear, RingAcc, RingStr, RingDef;
            public double Sec, Xp, Chance, RingXp;
        }

        /// <summary>Every gem, worst first. Sapphire keeps its old ring stats. Each rock earns about what the ore of its level
        /// does (Tools/Balance); the ring needs the rock's level in Crafting (sapphire's stays at 40).</summary>
        public static readonly GemDef[] Gems = {
            new GemDef { Id = "amethyst", N = "Amethyst", Value = 40, Rock = "rock_amethyst", RockName = "Amethyst Rock", Lvl = 20, Sec = 4.5, Xp = 17, Chance = 0.18,
                RingLvl = 25, RingXp = 90, RingWear = 10, RingAcc = 2, RingStr = 1, RingDef = 4 },
            new GemDef { Id = "sapphire", N = "Sapphire", Value = 150, Rock = "rock_sapphire", RockName = "Sapphire Rock", Lvl = 40, Sec = 5.5, Xp = 26, Chance = 0.075,
                RingLvl = 40, RingXp = 150, RingWear = 30, RingAcc = 0, RingStr = 2, RingDef = 8 },
            new GemDef { Id = "emerald", N = "Emerald", Value = 250, Rock = "rock_emerald", RockName = "Emerald Rock", Lvl = 55, Sec = 6.25, Xp = 34, Chance = 0.07,
                RingLvl = 58, RingXp = 200, RingWear = 45, RingAcc = 6, RingStr = 3, RingDef = 6 },
            new GemDef { Id = "ruby", N = "Ruby", Value = 400, Rock = "rock_ruby", RockName = "Ruby Rock", Lvl = 70, Sec = 7.0, Xp = 43, Chance = 0.07,
                RingLvl = 72, RingXp = 260, RingWear = 60, RingAcc = 4, RingStr = 7, RingDef = 8 },
            new GemDef { Id = "diamond", N = "Diamond", Value = 700, Rock = "rock_diamond", RockName = "Diamond Rock", Lvl = 85, Sec = 7.75, Xp = 56, Chance = 0.06,
                RingLvl = 86, RingXp = 340, RingWear = 80, RingAcc = 8, RingStr = 8, RingDef = 14 } };

        /// <summary>A strung bow's price: the unstrung bow and its string, plus Fletching's 15% share,
        /// so stringing earns something.</summary>
        static int StrungValue(int unstrung, int stringValue) { return (int)Math.Round((unstrung + stringValue) * 1.15); }

        /// <summary>
        /// Crafting: a feather totem (skilling XP) and a bone totem (combat XP) per log, an unstrung bow and a blank staff
        /// per log, the bowstring, metal amulets, the sapphire ring and Inscription Bark; and Fletching's bows (Ranged): it
        /// strings each unstrung bow with a bowstring. Inscription finishes the staves (Magic): StaffInscriptions.
        /// Items are added here too, so the recipes and what they make stay together. Each recipe sits under a skill panel
        /// header (NodeDef.Group) by what it makes: Crafting's Bows, Staves, Totems, Bone Totems, Jewellery, Bark, Leather and
        /// Robes, in that order (a group's place is where its first recipe is added); Fletching's Bows, then Arrows.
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

            // Totems: 10 logs + feathers or bones make tier I. Better logs: bigger base bonus, more charges. Tiers II-V
            // are carved from the tier below plus more logs and feathers/bones (sapphires at IV and V): bonus = base x tier,
            // charges +25% a tier. Tier I keeps the old ids (totem_oak); higher tiers add _<tier> (totem_oak_3).
            var logs = new[] {
                new { Log = "log_normal", Id = "normal", N = "Wooden", Lvl = 1, Bonus = 0.01, Charges = 100, Xp = 10.0, Extra = 5 },
                new { Log = "log_oak", Id = "oak", N = "Oak", Lvl = 15, Bonus = 0.015, Charges = 125, Xp = 20.0, Extra = 6 },
                new { Log = "log_willow", Id = "willow", N = "Willow", Lvl = 30, Bonus = 0.02, Charges = 150, Xp = 32.0, Extra = 8 },
                new { Log = "log_maple", Id = "maple", N = "Maple", Lvl = 45, Bonus = 0.025, Charges = 175, Xp = 48.0, Extra = 10 },
                new { Log = "log_yew", Id = "yew", N = "Yew", Lvl = 60, Bonus = 0.03, Charges = 200, Xp = 68.0, Extra = 12 },
                new { Log = "log_ironwood", Id = "ironwood", N = "Ironwood", Lvl = 75, Bonus = 0.035, Charges = 225, Xp = 90.0, Extra = 15 },
                new { Log = "log_elderwood", Id = "elderwood", N = "Elderwood", Lvl = 90, Bonus = 0.04, Charges = 250, Xp = 120.0, Extra = 20 } };
            int gemValue = c.Item("sapphire").SellValue;
            foreach (var t in logs)
            {
                int logValue = c.Item(t.Log).SellValue;
                foreach (var kind in new[] { TotemKind.Skilling, TotemKind.Combat })
                {
                    bool combat = kind == TotemKind.Combat;
                    string extra = combat ? "bones" : "feather";
                    int extraValue = c.Item(extra).SellValue;
                    string prev = null;
                    int prevValue = 0;
                    for (int tier = 1; tier <= Totems.MaxTier; tier++)
                    {
                        string id = Totems.ItemId(kind, t.Id, tier);
                        int nLogs = tier == 1 ? 10 : 5 * tier;
                        int nExtra = tier == 1 ? t.Extra : t.Extra * tier / 2;
                        int gems = Totems.Sapphires(tier);
                        int value = (int)Math.Round((prevValue + nLogs * logValue + nExtra * extraValue + gems * gemValue) * 1.2);
                        var it = Item(c, id, t.N + (combat ? " Bone Totem" : " Totem") + (tier > 1 ? " " + Totems.Roman(tier) : ""), ItemCategory.Misc, value);
                        it.Totem = new TotemDef { Kind = kind, Tier = tier, XpBonus = Math.Round(t.Bonus * tier, 4), Charges = Totems.TierCharges(t.Charges, tier) };
                        // Tier I opens at the wood's level; each tier also needs its Crafting gate (Totems.TierLevel).
                        // Bone totems unlock a few levels after the feather totem of the same log and tier.
                        int lvl = tier == 1 ? t.Lvl : Math.Max(t.Lvl + 2 * (tier - 1), Totems.TierLevel(tier));
                        lvl = Math.Min(tier == 1 ? 90 : 99, lvl + (combat ? 3 : 0));
                        var inputs = new List<ItemStack>();
                        if (prev != null) inputs.Add(new ItemStack(prev, 1));
                        inputs.Add(new ItemStack(t.Log, nLogs));
                        inputs.Add(new ItemStack(extra, nExtra));
                        if (gems > 0) inputs.Add(new ItemStack("sapphire", gems));
                        Recipe(crafting, "craft_" + id, it.Name, lvl, 4.0 + 0.5 * (tier - 1), t.Xp * tier, id, inputs.ToArray()).Group = combat ? "Bone Totems" : "Totems";
                        prev = id;
                        prevValue = value;
                    }
                }
            }

            // Ranged and Magic weapons: 8 logs + feathers (bow) or bones (staff), one of each per log. Bows are accurate,
            // staves hit hard. Bonuses are the wooden one's times the tier's Mult, like smithed swords; the last two
            // woods go past starsteel (wear 75 and 85).
            var woods = new[] {
                new { Wear = 1, Mult = 1.0 }, new { Wear = 10, Mult = 1.75 }, new { Wear = 20, Mult = 2.75 }, new { Wear = 40, Mult = 4.0 },
                new { Wear = 60, Mult = 5.5 }, new { Wear = 75, Mult = 6.75 }, new { Wear = 85, Mult = 8.0 } };
            for (int i = 0; i < logs.Length; i++)
            {
                var t = logs[i];
                var w = woods[i];
                foreach (var k in new[] {
                    new { Id = "bow_", N = " Bow", Skill = SkillIds.Ranged, Extra = "feather", Acc = 10, Str = 3, Lvl = Math.Min(95, t.Lvl + 5), G = "Bows" },
                    new { Id = "staff_", N = " Staff", Skill = SkillIds.Magic, Extra = "bones", Acc = 6, Str = 5, Lvl = Math.Min(97, t.Lvl + 8), G = "Staves" } })
                {
                    bool isBow = k.Skill == SkillIds.Ranged;
                    int value = (int)Math.Round((8 * c.Item(t.Log).SellValue + t.Extra * c.Item(k.Extra).SellValue) * 1.2);
                    var it = Wear(Item(c, k.Id + t.Id, t.N + k.N, ItemCategory.Equipment, isBow ? StrungValue(value, stringValue) : value), EquipSlot.Weapon,
                        (int)Math.Round(k.Acc * w.Mult), (int)Math.Round(k.Str * w.Mult), 0, k.Skill, w.Wear);
                    var wood = new[] { new ItemStack(t.Log, 8), new ItemStack(k.Extra, t.Extra) };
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

            // Amulets: 2 bars + gems (the gem of the metal's tier), worn in the Amulet slot (combat level of the metal's gear).
            var amulets = new[] {
                new { M = "bronze", N = "Bronze", Lvl = 20, Gem = "amethyst", Gems = 1, Acc = 2, Str = 1, Wear = 1, Xp = 40.0 },
                new { M = "iron", N = "Iron", Lvl = 35, Gem = "amethyst", Gems = 2, Acc = 4, Str = 2, Wear = 10, Xp = 70.0 },
                new { M = "steel", N = "Steel", Lvl = 50, Gem = "sapphire", Gems = 2, Acc = 6, Str = 3, Wear = 20, Xp = 110.0 },
                new { M = "duskite", N = "Duskite", Lvl = 65, Gem = "emerald", Gems = 2, Acc = 9, Str = 5, Wear = 40, Xp = 160.0 },
                new { M = "starsteel", N = "Starsteel", Lvl = 80, Gem = "ruby", Gems = 2, Acc = 12, Str = 7, Wear = 60, Xp = 220.0 } };
            foreach (var a in amulets)
            {
                string bar = "bar_" + a.M;
                var it = Wear(Item(c, a.M + "_amulet", a.N + " Amulet", ItemCategory.Equipment, (int)Math.Round((2 * c.Item(bar).SellValue + a.Gems * c.Item(a.Gem).SellValue) * 1.15)),
                    EquipSlot.Amulet, a.Acc, a.Str, 0, null, a.Wear);
                Recipe(crafting, "craft_" + it.Id, it.Name, a.Lvl, 4.0, a.Xp, it.Id, new ItemStack(bar, 2), new ItemStack(a.Gem, a.Gems)).Group = "Jewellery";
            }
            // Rings: a gold ring set with 2 gems, one per gem (GemDef.Ring*).
            foreach (var g in Gems)
            {
                var ring = Wear(Item(c, g.Id + "_ring", g.N + " Ring", ItemCategory.Equipment, (int)Math.Round((c.Item("gold_ring").SellValue + 2 * g.Value) * 1.15)),
                    EquipSlot.Ring, g.RingAcc, g.RingStr, g.RingDef, null, g.RingWear);
                Recipe(crafting, "craft_" + ring.Id, ring.Name, g.RingLvl, 5.0, g.RingXp, ring.Id, new ItemStack("gold_ring", 1), new ItemStack(g.Id, 2)).Group = "Jewellery";
            }
            // Basic Bark from any tree, flattened and trimmed into the middle Inscription tier.
            Recipe(crafting, "craft_bark_inscription", "Inscription Bark", 1, 2.0, 6, "bark_inscription", new ItemStack("bark_basic", 1)).Group = "Bark";

            // Ranged leather: hides (1 coif, 2 chaps, 3 body) + one thread spun from flax. Less defence than plate.
            Recipe(crafting, "craft_thread", "Thread", 1, 2.0, 5, "thread", new ItemStack("flax", 1)).Group = "Leather";
            int thread = c.Item("thread").SellValue;
            var leatherPieces = new[] {
                new { Id = "coif", N = "Coif", Slot = EquipSlot.Head, Hides = 1, Def = 3, P = 0 },
                new { Id = "chaps", N = "Chaps", Slot = EquipSlot.Legs, Hides = 2, Def = 5, P = 2 },
                new { Id = "body", N = "Body", Slot = EquipSlot.Body, Hides = 3, Def = 7, P = 1 } };
            foreach (var t in LeatherTiers)
                for (int i = 0; i < leatherPieces.Length; i++)
                {
                    var p = leatherPieces[i];
                    var it = Wear(Item(c, t.Id + "_" + p.Id, t.N + " " + p.N, ItemCategory.Equipment, (int)Math.Round((p.Hides * t.HideValue + thread) * 1.2)), p.Slot,
                        (int)Math.Round(ArmourAcc[p.P] * t.Mult), (int)Math.Round(ArmourStr[p.P] * t.Mult), (int)Math.Round(p.Def * t.Mult), SkillIds.Ranged, t.Wear);
                    Recipe(crafting, "craft_" + it.Id, it.Name, t.Craft + i, 4.0, t.Xp * p.Hides, it.Id, new ItemStack(t.Hide, p.Hides), new ItemStack("thread", 1)).Group = "Leather";
                }
        }

        /// <summary>
        /// Fletching: Ranged ammo (<see cref="Arrows"/>), a bow fires one per shot. Wooden arrows are plain logs and
        /// feathers at Fletching 1; the rest tip a tier's logs with a bar (the last two use starsteel on the two best woods). Bonuses track the spell of the same level: Ranged's lower damage and quicker shots give each
        /// point the same damage per second as a spell's.
        /// </summary>
        static void ArrowRecipes(GameContent c, SkillDef fletching)
        {
            foreach (var t in new[] {
                new { Id = "wooden", N = "Wooden", Bar = "", Log = "log_normal", Lvl = 1, Craft = 1, Max = 3, Acc = 3, Xp = 4.0, Out = 5 },
                new { Id = "bronze", N = "Bronze", Bar = "bar_bronze", Log = "log_normal", Lvl = 5, Craft = 5, Max = 5, Acc = 5, Xp = 8.0, Out = 10 },
                new { Id = "iron", N = "Iron", Bar = "bar_iron", Log = "log_oak", Lvl = 10, Craft = 12, Max = 7, Acc = 7, Xp = 14.0, Out = 10 },
                new { Id = "steel", N = "Steel", Bar = "bar_steel", Log = "log_willow", Lvl = 20, Craft = 30, Max = 10, Acc = 9, Xp = 24.0, Out = 10 },
                new { Id = "duskite", N = "Duskite", Bar = "bar_duskite", Log = "log_maple", Lvl = 40, Craft = 45, Max = 17, Acc = 14, Xp = 40.0, Out = 10 },
                new { Id = "starsteel", N = "Starsteel", Bar = "bar_starsteel", Log = "log_yew", Lvl = 60, Craft = 60, Max = 28, Acc = 20, Xp = 60.0, Out = 10 },
                new { Id = "ironwood", N = "Ironwood", Bar = "bar_starsteel", Log = "log_ironwood", Lvl = 75, Craft = 75, Max = 40, Acc = 26, Xp = 80.0, Out = 10 },
                new { Id = "elderwood", N = "Elderwood", Bar = "bar_starsteel", Log = "log_elderwood", Lvl = 90, Craft = 90, Max = 54, Acc = 30, Xp = 105.0, Out = 10 } })
            {
                int feathers = t.Bar == "" ? 1 : 2;
                // Never worth less than what went in (rounding once made bronze arrows lose coins).
                int inputs = c.Item(t.Log).SellValue + feathers * c.Item("feather").SellValue + (t.Bar == "" ? 0 : c.Item(t.Bar).SellValue);
                var it = Item(c, "arrow_" + t.Id, t.N + " Arrow", ItemCategory.Misc, Math.Max((int)Math.Round(inputs * 1.2 / t.Out), (int)Math.Ceiling((double)inputs / t.Out)));
                it.Arrow = new ArrowDef { Level = t.Lvl, MaxHit = t.Max, Accuracy = t.Acc };
                c.ArrowList.Add(it);
                var r = Recipe(fletching, "fletch_" + it.Id, it.Name, t.Craft, t.Bar == "" ? 2.0 : 2.5, t.Xp, it.Id, new ItemStack(t.Log, 1), new ItemStack("feather", feathers));
                if (t.Bar != "") r.Inputs.Insert(0, new ItemStack(t.Bar, 1));
                r.Outputs[0] = new Drop(it.Id, t.Out, t.Out);
                r.Group = "Arrows";
            }
        }

        /// <summary>Crafting's last group, Robes: Magic armour from cloth and glyphs.</summary>
        static void RobeRecipes(GameContent c, SkillDef crafting)
        {
            // Magic robes: cloth woven from Foraging's cotton (1 hat, 2 bottom, 3 top) + 3 glyphs per cloth, a
            // stronger glyph each tier. The least defence of the three armour kinds.
            Recipe(crafting, "craft_cloth", "Cloth", 10, 2.5, 8, "cloth", new ItemStack("cotton", 2)).Group = "Robes";
            int cloth = c.Item("cloth").SellValue;
            var robePieces = new[] {
                new { Id = "hat", N = "Hat", Slot = EquipSlot.Head, Cloth = 1, Def = 2, P = 0 },
                new { Id = "robe_bottom", N = "Robe Bottom", Slot = EquipSlot.Legs, Cloth = 2, Def = 3, P = 2 },
                new { Id = "robe_top", N = "Robe Top", Slot = EquipSlot.Body, Cloth = 3, Def = 5, P = 1 } };
            foreach (var t in RobeTiers)
                for (int i = 0; i < robePieces.Length; i++)
                {
                    var p = robePieces[i];
                    string glyph = "glyph_" + t.Glyph;
                    var it = Wear(Item(c, t.Id + "_" + p.Id, t.N + " " + p.N, ItemCategory.Equipment, (int)Math.Round(p.Cloth * (cloth + 3 * c.Item(glyph).SellValue) * 1.2)), p.Slot,
                        (int)Math.Round(ArmourAcc[p.P] * t.Mult), (int)Math.Round(ArmourStr[p.P] * t.Mult), (int)Math.Round(p.Def * t.Mult), SkillIds.Magic, t.Wear);
                    Recipe(crafting, "craft_" + it.Id, it.Name, t.Craft + i, 4.0, t.Xp * p.Cloth, it.Id, new ItemStack("cloth", p.Cloth), new ItemStack(glyph, 3 * p.Cloth)).Group = "Robes";
                }
        }

        /// <summary>Bark the basic glyphs can use, worst first, and how many glyphs each makes per action.</summary>
        public static readonly MaterialOption[] Barks = {
            new MaterialOption("bark_birch", 1), new MaterialOption("bark_inscription", 2) };

        /// <summary>Chance every log tree drops Basic Bark per action.</summary>
        public const double BasicBarkChance = 0.05;

        /// <summary>
        /// Magic spells, one per glyph: what the Magic style attacks with (no spell, no attack). Each cast uses one glyph of its own element plus one
        /// supporting glyph (Air Bolt needs only air), and adds a flat max hit and accuracy bonus to your staff.
        /// </summary>
        static void MagicSpells(GameContent c)
        {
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
        /// Inscription in three tiers. Basic glyphs (Air, Water, Earth, Fire) take one bark of the player's pick (Barks:
        /// better bark, more glyphs). Combination glyphs bind two basic glyphs with Silverbark, and the top glyphs (Void,
        /// Soul) bind two combination glyphs with Silverbark. Every binding uses 1 Silverbark + 2 of each glyph for 2.
        /// XP is per action, not per glyph.
        /// </summary>
        static void InscriptionRecipes(GameContent c, SkillDef inscription)
        {
            foreach (var g in new[] {
                new { Id = "air", N = "Air", Lvl = 1, Sec = 2.5, Xp = 6.0, Value = 4, A = "", B = "" },
                new { Id = "water", N = "Water", Lvl = 5, Sec = 2.5, Xp = 8.0, Value = 5, A = "", B = "" },
                new { Id = "earth", N = "Earth", Lvl = 10, Sec = 2.5, Xp = 10.0, Value = 6, A = "", B = "" },
                new { Id = "fire", N = "Fire", Lvl = 15, Sec = 2.5, Xp = 12.0, Value = 7, A = "", B = "" },
                new { Id = "dust", N = "Dust", Lvl = 30, Sec = 3.5, Xp = 30.0, Value = 24, A = "air", B = "earth" },
                new { Id = "mud", N = "Mud", Lvl = 35, Sec = 3.5, Xp = 34.0, Value = 27, A = "water", B = "earth" },
                new { Id = "storm", N = "Storm", Lvl = 40, Sec = 3.5, Xp = 38.0, Value = 28, A = "air", B = "water" },
                new { Id = "smoke", N = "Smoke", Lvl = 45, Sec = 3.5, Xp = 42.0, Value = 30, A = "air", B = "fire" },
                new { Id = "steam", N = "Steam", Lvl = 50, Sec = 3.5, Xp = 46.0, Value = 33, A = "water", B = "fire" },
                new { Id = "magma", N = "Magma", Lvl = 60, Sec = 4.0, Xp = 55.0, Value = 36, A = "earth", B = "fire" },
                new { Id = "void", N = "Void", Lvl = 75, Sec = 4.5, Xp = 80.0, Value = 75, A = "smoke", B = "dust" },
                new { Id = "soul", N = "Soul", Lvl = 90, Sec = 5.0, Xp = 110.0, Value = 90, A = "storm", B = "magma" } })
            {
                var it = Item(c, "glyph_" + g.Id, g.N + " Glyph", ItemCategory.Misc, g.Value);
                if (g.A == "")
                {
                    var n = Recipe(inscription, "inscribe_" + g.Id, it.Name, g.Lvl, g.Sec, g.Xp, it.Id, new ItemStack(Barks[0].ItemId, 1));
                    n.Materials.AddRange(Barks);
                    n.Group = "Basic glyphs";
                }
                else
                {
                    var n = Recipe(inscription, "inscribe_" + g.Id, it.Name, g.Lvl, g.Sec, g.Xp, it.Id, new ItemStack("bark_silver", 1),
                        new ItemStack("glyph_" + g.A, 2), new ItemStack("glyph_" + g.B, 2));
                    n.Outputs[0] = new Drop(it.Id, 2, 2);
                    n.Group = g.Lvl >= 75 ? "Top glyphs" : "Combination glyphs";
                }
            }
        }

        /// <summary>
        /// Inscription finishes each blank staff Crafting carves by writing glyphs on it: one glyph per wood, from the
        /// basic glyphs up to Soul, at or above that glyph's own level. The staff is worth the blank plus its glyphs.
        /// </summary>
        static void StaffInscriptions(GameContent c, SkillDef inscription)
        {
            foreach (var s in new[] {
                new { W = "normal", Lvl = 5, Glyph = "air", N = 10, Xp = 10.0 },
                new { W = "oak", Lvl = 15, Glyph = "earth", N = 10, Xp = 20.0 },
                new { W = "willow", Lvl = 25, Glyph = "fire", N = 10, Xp = 32.0 },
                new { W = "maple", Lvl = 45, Glyph = "storm", N = 10, Xp = 48.0 },
                new { W = "yew", Lvl = 62, Glyph = "magma", N = 10, Xp = 68.0 },
                new { W = "ironwood", Lvl = 78, Glyph = "void", N = 8, Xp = 90.0 },
                new { W = "elderwood", Lvl = 92, Glyph = "soul", N = 8, Xp = 120.0 } })
            {
                var it = c.Item("staff_" + s.W);
                var blank = c.Item("blank_" + it.Id);
                var glyph = c.Item("glyph_" + s.Glyph);
                it.SellValue = blank.SellValue + (int)Math.Round(s.N * glyph.SellValue * 1.2);
                Recipe(inscription, "inscribe_" + it.Id, it.Name, s.Lvl, 3.0, s.Xp, it.Id,
                    new ItemStack(blank.Id, 1), new ItemStack(glyph.Id, s.N)).Group = "Staves";
            }
        }

        /// <summary>
        /// The skill tree of each combat style: three branches (columns) of three talents. A talent needs 3 ranks in
        /// the one above it. One point every 3 levels (33 at 99) against 45 ranks, so a tree can't be filled.
        /// Melee leans on staying alive, Ranged on speed and accuracy, Magic on big hits.
        /// </summary>
        static void SkillTrees(GameContent c)
        {
            Tree(c, SkillIds.Melee,
                T("might", "Might", TalentEffect.MaxHit, 0.04), T("weapon_mastery", "Weapon Mastery", TalentEffect.Accuracy, 0.05), T("frenzy", "Frenzy", TalentEffect.Speed, 0.02),
                T("iron_skin", "Iron Skin", TalentEffect.Evasion, 0.06), T("bloodthirst", "Bloodthirst", TalentEffect.Lifesteal, 0.02), T("second_wind", "Second Wind", TalentEffect.Regen, 0.25),
                T("veteran", "Veteran", TalentEffect.Xp, 0.02), T("plunder", "Plunder", TalentEffect.Loot, 0.03), T("brutality", "Brutality", TalentEffect.Crit, 0.02));
            Tree(c, SkillIds.Ranged,
                T("steady_aim", "Steady Aim", TalentEffect.Accuracy, 0.06), T("rapid_fire", "Rapid Fire", TalentEffect.Speed, 0.03), T("deadeye", "Deadeye", TalentEffect.Crit, 0.02),
                T("fleet_foot", "Fleet Foot", TalentEffect.Evasion, 0.05), T("field_dressing", "Field Dressing", TalentEffect.Regen, 0.20), T("leeching_shots", "Leeching Shots", TalentEffect.Lifesteal, 0.015),
                T("marksman", "Marksman", TalentEffect.Xp, 0.02), T("scavenger", "Scavenger", TalentEffect.Loot, 0.03), T("piercing_shots", "Piercing Shots", TalentEffect.MaxHit, 0.03));
            Tree(c, SkillIds.Magic,
                T("arcane_power", "Arcane Power", TalentEffect.MaxHit, 0.05), T("focus", "Focus", TalentEffect.Accuracy, 0.05), T("overload", "Overload", TalentEffect.Crit, 0.02),
                T("mana_shield", "Mana Shield", TalentEffect.Evasion, 0.05), T("drain_life", "Drain Life", TalentEffect.Lifesteal, 0.02), T("meditation", "Meditation", TalentEffect.Regen, 0.20),
                T("scholar", "Scholar", TalentEffect.Xp, 0.02), T("transmute", "Transmute", TalentEffect.Loot, 0.03), T("quicken", "Quicken", TalentEffect.Speed, 0.02));
        }

        static TalentDef T(string id, string name, TalentEffect effect, double value)
        {
            return new TalentDef { Id = id, Name = name, Effect = effect, Value = value };
        }

        /// <summary>Lays talents out three to a column, top to bottom; each needs the one above. Ids get the skill's prefix.</summary>
        static void Tree(GameContent c, string skillId, params TalentDef[] talents)
        {
            for (int i = 0; i < talents.Length; i++)
            {
                var t = talents[i];
                t.Id = skillId + "_" + t.Id;
                t.SkillId = skillId;
                t.Col = i / 3;
                t.Row = i % 3;
                if (t.Row > 0) t.Requires = talents[i - 1].Id;
                c.AddTalent(t);
            }
        }

        static ItemDef Wear(ItemDef it, EquipSlot slot, int accuracy, int strength, int defence, string skillId, int level)
        {
            it.Equip = new EquipStats { Slot = slot, Accuracy = accuracy, Strength = strength, Defence = defence, SkillId = skillId, Level = level };
            return it;
        }

        static CosmeticDef Cosmetic(GameContent c, string id, string name, CosmeticSlot slot, long cost, string description, bool isDefault = false)
        {
            return c.AddCosmetic(new CosmeticDef { Id = id, Name = name, Slot = slot, Cost = cost, Description = description, IsDefault = isDefault });
        }

        static PetDef Pet(GameContent c, string id, string name, string skillId, string flavour)
        {
            if (!id.StartsWith("pet_")) id = "pet_" + id;
            return c.AddPet(new PetDef { Id = id, Name = name, SkillId = skillId, Flavour = flavour });
        }

        static ItemDef Item(GameContent c, string id, string name, ItemCategory cat, int value)
        {
            return c.AddItem(new ItemDef { Id = id, Name = name, Category = cat, SellValue = value });
        }

        /// <summary>
        /// Sailing's voyages. An apprentice crews other people's boats for a wage (coins, a little cargo); a
        /// practitioner sails a skiff of their own and a master a ship, bringing back cargo for other skills. Each
        /// rank's nodes share its name as their Group. The master rank takes the Ship instead of a guild fee.
        /// </summary>
        /// <summary>
        /// Farming (Game.Farm.cs): one plot per crop, opened by level. Each grows over its time (ActionSeconds) on its
        /// own and waits ripe for a harvest, which gives a whole grow time's worth of XP at once. Crops feed Cooking
        /// (FarmDishes); the Moonmelon is eaten raw.
        /// </summary>
        static void Farming(GameContent c)
        {
            Item(c, "potato", "Potato", ItemCategory.Resource, 3);
            Item(c, "onion", "Onion", ItemCategory.Resource, 4);
            Item(c, "cabbage", "Cabbage", ItemCategory.Resource, 6);
            Item(c, "wheat", "Wheat", ItemCategory.Resource, 3);
            Item(c, "pumpkin", "Pumpkin", ItemCategory.Resource, 25);
            Item(c, "moonmelon", "Moonmelon", ItemCategory.Food, 40).Heal = 1800;
            Item(c, "emberpepper", "Emberpepper", ItemCategory.Resource, 30);
            Item(c, "starwheat", "Starwheat", ItemCategory.Resource, 60);

            var farming = Skill(c, "farming", "Farming", SkillKind.Gathering, "#8db84a", "harvest", "harvest the ", "harvest");
            farming.About = "Plant crops in plots that grow on their own while you train anything else, offline too. Harvest them when ripe for vegetables, grain and fruit that Cooking turns into food. Hired farmhands harvest for you.";
            Plot(farming, "potato_patch", "Potato Patch", 1, 600, 160, "potato", 4, 6);
            Plot(farming, "onion_patch", "Onion Patch", 8, 900, 280, "onion", 4, 6);
            Plot(farming, "cabbage_patch", "Cabbage Patch", 15, 1500, 540, "cabbage", 3, 5);
            Plot(farming, "wheat_field", "Wheat Field", 25, 2400, 1100, "wheat", 6, 9);
            Plot(farming, "pumpkin_patch", "Pumpkin Patch", 35, 3600, 2000, "pumpkin", 2, 4);
            Plot(farming, "moonmelon_patch", "Moonmelon Patch", 50, 5400, 4000, "moonmelon", 2, 3);
            Plot(farming, "emberpepper_patch", "Emberpepper Patch", 65, 7200, 6000, "emberpepper", 3, 5);
            Plot(farming, "starwheat_field", "Starwheat Field", 85, 10800, 10000, "starwheat", 3, 5);
        }

        /// <summary>A farming plot (NodeDef.Plot): grows over growSeconds, then gives min..max of its crop per harvest.</summary>
        static NodeDef Plot(SkillDef s, string id, string name, int level, double growSeconds, double xp, string crop, int min, int max)
        {
            var n = Node(s, id, name, level, growSeconds, xp, crop);
            n.Outputs[0] = new Drop(crop, min, max);
            n.Plot = true;
            return n;
        }

        /// <summary>Cooking's dishes from Farming's crops (and bread from its wheat).</summary>
        /// <summary>
        /// Cooking's dishes from Farming's crops. Each sits between the fish on Cooking's heal ladder (CookingReaches99).
        /// </summary>
        static void FarmDishes(GameContent c, SkillDef cooking)
        {
            Item(c, "baked_potato", "Baked Potato", ItemCategory.Food, 5).Heal = 120;
            Item(c, "vegetable_soup", "Vegetable Soup", ItemCategory.Food, 10).Heal = 360;
            Item(c, "pumpkin_pie", "Pumpkin Pie", ItemCategory.Food, 22).Heal = 860;
            Item(c, "ember_stew", "Ember Stew", ItemCategory.Food, 60).Heal = 1800;
            Item(c, "starbread", "Starbread", ItemCategory.Food, 110).Heal = 3100;
            Recipe(cooking, "cook_baked_potato", "Baked Potato", 5, 2.1, 15, "baked_potato", new ItemStack("potato", 1));
            Recipe(cooking, "cook_vegetable_soup", "Vegetable Soup", 15, 2.4, 24, "vegetable_soup",
                new ItemStack("potato", 1), new ItemStack("onion", 1), new ItemStack("cabbage", 1));
            Recipe(cooking, "cook_pumpkin_pie", "Pumpkin Pie", 35, 2.9, 38, "pumpkin_pie", new ItemStack("pumpkin", 1), new ItemStack("wheat", 2));
            Recipe(cooking, "cook_ember_stew", "Ember Stew", 65, 3.6, 68, "ember_stew",
                new ItemStack("emberpepper", 1), new ItemStack("onion", 1), new ItemStack("potato", 1));
            Recipe(cooking, "cook_starbread", "Starbread", 88, 4.2, 94, "starbread", new ItemStack("starwheat", 2), new ItemStack("wheat", 1));
        }

        static void Sailing(GameContent c)
        {
            var s = Skill(c, "sailing", "Sailing", SkillKind.Gathering, "#3f8fa8", "sail", "sail the ", "sail");
            s.ForemanTitle = "First Mate"; // the foreman at sea: sails a voyage you pick while you're ashore
            s.About = "Crew other people's boats for a wage as an apprentice, build a skiff (Crafting) to sail your own coastal runs, then a ship to captain long voyages and hire a crew.";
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
            // Apprentice: crew for a wage, and now and then something from the hold. Deliberately slow for materials:
            // a shiphand's catch shouldn't beat Fishing or Foraging at them.
            voyage(deck, "crew_ferry", "Harbour Ferry Shiphand", 1, 3.0, 8, Coins(1, 3));
            var fish = new List<string>();
            foreach (var n in c.Skill("fishing").Nodes)
                if (n.Outputs.Count > 0 && !fish.Contains(n.Outputs[0].ItemId)) fish.Add(n.Outputs[0].ItemId);
            voyage(deck, "crew_fishing_boat", "Fishing Boat Shiphand", 10, 3.5, 13, Coins(2, 4))
                .Outputs.Add(Drop.Random("Random fish", 1, 1, 0.05, fish.ToArray()));
            voyage(deck, "crew_merchant_ship", "Merchant Ship Shiphand", 25, 4.0, 18, Coins(3, 6))
                .Outputs.Add(Drop.Random(null, 1, 1, 0.15, "log_normal", "ore_copper", "ore_tin", "flax", "feather"));
            // Practitioner (your skiff): your own cargo, worth more than the wage. Coins per hour stay a little under Thieving's at the
            // same level (Tools/Balance): Thieving is the coin skill, Sailing brings materials.
            var coast = voyage(skip, "sail_coastal_run", "Coastal Run", 40, 4.5, 24, new Drop("raw_trout", 1, 3, 0.5));
            coast.Outputs.Add(new Drop("cotton", 2, 4, 0.35));
            coast.Outputs.Add(Coins(2, 6));
            var islands = voyage(skip, "sail_island_hop", "Island Hop", 45, 5.0, 30, new Drop("feather", 4, 10, 0.5));
            islands.Outputs.Add(new Drop("sunfruit", 1, 2, 0.2));
            islands.Outputs.Add(Coins(3, 8));
            islands.Outputs.Add(new Drop("sapphire", 1, 1, 0.02));
            var river = voyage(skip, "sail_river_trade", "River Trade", 50, 5.5, 37, new Drop("log_maple", 2, 3, 0.35));
            river.Outputs.Add(new Drop("coal", 2, 3, 0.3));
            river.Outputs.Add(Coins(3, 8));
            river.Outputs.Add(new Drop("bar_iron", 1, 2, 0.08));
            // Master (your ship): long voyages for late materials.
            var trade = voyage(capt, "sail_trade_route", "Trade Route", 60, 6.0, 45, new Drop("raw_salmon", 2, 3, 0.4));
            trade.Outputs.Add(new Drop("bar_steel", 1, 2, 0.15));
            trade.Outputs.Add(Coins(8, 18));
            trade.Outputs.Add(new Drop("sapphire", 1, 1, 0.04));
            var isles = voyage(capt, "sail_far_isles", "Far Isles", 70, 7.0, 58, new Drop("ore_duskite", 2, 4, 0.3));
            isles.Outputs.Add(new Drop("raw_glimmerfin", 1, 3, 0.3));
            isles.Outputs.Add(Coins(15, 35));
            isles.Outputs.Add(new Drop("gold_ring", 1, 1, 0.02));
            var edge = voyage(capt, "sail_edge_of_map", "Edge of the Map", 85, 8.0, 72, new Drop("ore_starsteel", 1, 3, 0.3));
            edge.Outputs.Add(new Drop("raw_moonray", 1, 2, 0.3));
            edge.Outputs.Add(Coins(25, 55));
            edge.Outputs.Add(new Drop("sapphire", 1, 2, 0.06));
            edge.Outputs.Add(new Drop("gold_ring", 1, 1, 0.03));
        }

        /// <summary>
        /// Every gathering and processing skill's career (Ranks.cs): Apprentice (learn: the nodes below level 40),
        /// Practitioner (do: claimed at 40 with a workplace another skill makes; opens the rest) and Master (direct:
        /// claimed at 60 for a guild fee; hires workers and a foreman). Sailing sets its own first. Thieving and
        /// Sailing name their ranks their own way.
        /// </summary>
        /// <summary>One skilling outfit per gathering/processing skill (Outfits.cs): sold in the skill's shop page,
        /// fills head, body and legs, +5% XP in its skill.</summary>
        static void SkillingOutfits(GameContent c)
        {
            foreach (var o in new[] {
                new { Skill = "woodcutting", N = "Lumberjack" }, new { Skill = "mining", N = "Prospector" },
                new { Skill = "fishing", N = "Angler" }, new { Skill = "foraging", N = "Forager" },
                new { Skill = "thieving", N = "Rogue" }, new { Skill = "sailing", N = "Sailor" },
                new { Skill = "smithing", N = "Blacksmith" }, new { Skill = "cooking", N = "Chef" },
                new { Skill = "crafting", N = "Artisan" }, new { Skill = "fletching", N = "Fletcher" },
                new { Skill = "inscription", N = "Scribe" }, new { Skill = "farming", N = "Farmer" } })
            {
                const long cost = 25000;
                var it = Item(c, "outfit_" + o.Skill, o.N + " Outfit", ItemCategory.Equipment, (int)(cost / 5));
                it.Equip = new EquipStats { Slot = EquipSlot.Body, Covers = Outfits.Slots, Level = 1 };
                it.Outfit = new OutfitDef { SkillId = o.Skill, XpBonus = 0.05, Cost = cost };
            }
        }

        /// <summary>One pair of skill gloves per gathering/processing skill (Gloves.cs): sold in the skill's shop page at
        /// level 99, worn in the gloves slot of its gear set, each with a perk of its own.</summary>
        static void SkillGloves(GameContent c)
        {
            foreach (var g in new[] {
                new { Skill = "woodcutting", N = "Lumberjack's Gloves", P = GlovePerk.Nest, V = 0.05 },
                new { Skill = "mining", N = "Prospector's Gloves", P = GlovePerk.Gem, V = 0.03 },
                new { Skill = "fishing", N = "Angler's Gloves", P = GlovePerk.Cooked, V = 0.25 },
                new { Skill = "foraging", N = "Forager's Gloves", P = GlovePerk.NoJunk, V = 0.0 },
                new { Skill = "thieving", N = "Rogue's Gloves", P = GlovePerk.Slippery, V = 0.5 },
                new { Skill = "sailing", N = "Sailor's Gloves", P = GlovePerk.Swift, V = 0.15 },
                new { Skill = "smithing", N = "Blacksmith's Gloves", P = GlovePerk.Keep, V = 0.15 },
                new { Skill = "cooking", N = "Chef's Gloves", P = GlovePerk.Double, V = 0.15 },
                new { Skill = "crafting", N = "Artisan's Gloves", P = GlovePerk.Mastery, V = 1.0 },
                new { Skill = "fletching", N = "Fletcher's Gloves", P = GlovePerk.Nimble, V = 1.0 },
                new { Skill = "inscription", N = "Scribe's Gloves", P = GlovePerk.Stipend, V = 0.25 },
                new { Skill = "farming", N = "Farmer's Gloves", P = GlovePerk.Regrow, V = 0.25 } })
            {
                const long cost = 2000000;
                var it = Item(c, "gloves_" + g.Skill, g.N, ItemCategory.Equipment, (int)(cost / 5));
                it.Equip = new EquipStats { Slot = EquipSlot.Gloves, Level = 1 };
                it.Glove = new GloveDef { SkillId = g.Skill, Perk = g.P, Value = g.V, Cost = cost };
            }
        }

        static void Careers(GameContent c)
        {
            Career(c, c.Skill("woodcutting"), "logging_camp", "Fell the small trees in the woods anyone may cut.",
                "Run your own logging camp and work the big timber.", "Hire woodcutters and a foreman to fell for you.");
            Career(c, c.Skill("mining"), "mine_cart", "Dig the surface rocks with a borrowed pick.",
                "Open your own claim, with a cart to haul the deep ore out.", "Hire miners and a foreman to work your claim.");
            Career(c, c.Skill("fishing"), "rowboat", "Fish the shallows from the shore.",
                "Row your own boat out to the streams and runs.", "Hire fishers and a foreman to work the water.");
            Career(c, c.Skill("foraging"), "foragers_basket", "Pick the patches by the road.",
                "Carry a proper basket to the far hedges and glades.", "Hire foragers and a foreman to pick for you.");
            Career(c, c.Skill("thieving"), "lockpicks", "Lift purses from farmers, fishermen, guards and merchants.",
                "With your own lockpicks, rob nobles and knights.", "Run a gang: hire pickpockets to steal for you.",
                null, new[] { "Cutpurse", "Thief", "Gang Boss" });
            Career(c, c.Skill("smithing"), "bellows", "Smelt and hammer bronze at someone else's forge.",
                "Fire your own forge with a bellows: iron and better.", "Hire smiths to work your forge.");
            Career(c, c.Skill("cooking"), "iron_stove", "Cook shrimp at the inn's hearth.",
                "Cook the better fish on a stove of your own.", "Hire cooks to run your kitchen.");
            Career(c, c.Skill("crafting"), "tool_chest", "Carve the simple pieces at a shared bench.",
                "Work from your own tool chest: the finer gear, totems and boats.", "Hire crafters to work your benches.");
            Career(c, c.Skill("inscription"), "scribes_desk", "Copy the basic glyphs in the scriptorium.",
                "Write at your own desk: the stronger glyphs.", "Hire scribes to copy for you.");
            Career(c, c.Skill("fletching"), "fletchers_bench", "String simple bows and fletch plain arrows at the bowyer's.",
                "Work at your own bench: the finer bows, steel heads and better.", "Hire fletchers to fill your quivers.");
            Career(c, c.Skill("farming"), "wheelbarrow", "Tend a borrowed patch at the edge of town.",
                "Work a field of your own, with a barrow to haul the harvest.", "Hire farmhands to harvest your plots.");
        }

        /// <summary>
        /// Gives a skill the three ranks (once) and files its level 40+ nodes under Practitioner. names: the skill's
        /// own three rank names (null for Apprentice, Practitioner, Master).
        /// </summary>
        static void Career(GameContent c, SkillDef s, string workplace, string learn, string doText, string direct,
            string masterWorkplace = null, string[] names = null)
        {
            if (!s.HasRanks)
            {
                var nm = names ?? Ranks.Names;
                s.AddRank(new RankDef { Name = nm[0], About = "Learn: " + learn });
                s.AddRank(new RankDef { Name = nm[1], Level = Ranks.PractitionerLevel, WorkplaceId = workplace, About = "Do: " + doText });
                s.AddRank(new RankDef { Name = nm[2], Level = Ranks.MasterLevel, WorkplaceId = masterWorkplace,
                    Fee = masterWorkplace == null ? Ranks.MasterFee : 0, About = "Direct: " + direct });
            }
            foreach (var n in s.Nodes)
                if (n.Rank == 0 && n.LevelRequired >= Ranks.PractitionerLevel) n.Rank = Ranks.Practitioner;
        }

        /// <summary>
        /// The workplaces careers are claimed with (Careers), each made by another skill: Crafting builds the wooden
        /// ones and boats ("Workplaces"), Smithing the metal ones (under their metal).
        /// </summary>
        static void Workplaces(GameContent c, SkillDef crafting, SkillDef smithing)
        {
            Func<string, string, int, ItemDef> place = (id, name, value) => Item(c, id, name, ItemCategory.Misc, value);
            Recipe(crafting, "craft_logging_camp", place("logging_camp", "Logging Camp", 150).Name, 12, 10.0, 60, "logging_camp",
                new ItemStack("log_normal", 40), new ItemStack("thread", 10)).Group = "Workplaces";
            Recipe(crafting, "craft_rowboat", place("rowboat", "Rowboat", 200).Name, 15, 10.0, 80, "rowboat",
                new ItemStack("log_oak", 25), new ItemStack("thread", 6)).Group = "Workplaces";
            Recipe(crafting, "craft_foragers_basket", place("foragers_basket", "Forager's Basket", 60).Name, 5, 8.0, 40, "foragers_basket",
                new ItemStack("log_normal", 20), new ItemStack("thread", 5)).Group = "Workplaces";
            Recipe(crafting, "craft_bellows", place("bellows", "Bellows", 120).Name, 15, 8.0, 70, "bellows",
                new ItemStack("hide_leather", 3), new ItemStack("log_oak", 10)).Group = "Workplaces";
            Recipe(crafting, "craft_scribes_desk", place("scribes_desk", "Scribe's Desk", 180).Name, 15, 10.0, 80, "scribes_desk",
                new ItemStack("log_oak", 25), new ItemStack("cloth", 2)).Group = "Workplaces";
            Recipe(crafting, "craft_fletchers_bench", place("fletchers_bench", "Fletcher's Bench", 160).Name, 14, 10.0, 75, "fletchers_bench",
                new ItemStack("log_oak", 25), new ItemStack("feather", 30)).Group = "Workplaces";
            Recipe(crafting, "craft_skiff", place("skiff", "Skiff", 400).Name, 20, 20.0, 160, "skiff",
                new ItemStack("log_oak", 40), new ItemStack("cloth", 4), new ItemStack("thread", 10)).Group = "Workplaces";
            Recipe(crafting, "craft_ship", place("ship", "Ship", 2500).Name, 40, 40.0, 650, "ship",
                new ItemStack("log_willow", 60), new ItemStack("cloth", 20), new ItemStack("thread", 30), new ItemStack("bar_steel", 15)).Group = "Workplaces";
            Recipe(smithing, "smith_lockpicks", place("lockpicks", "Lockpicks", 40).Name, 8, 4.0, 30, "lockpicks", new ItemStack("bar_bronze", 4)).Group = "Bronze";
            Recipe(smithing, "smith_tool_chest", place("tool_chest", "Tool Chest", 70).Name, 10, 6.0, 50, "tool_chest", new ItemStack("bar_bronze", 8)).Group = "Bronze";
            Recipe(smithing, "smith_mine_cart", place("mine_cart", "Mine Cart", 200).Name, 15, 8.0, 120, "mine_cart", new ItemStack("bar_iron", 10)).Group = "Iron";
            Recipe(smithing, "smith_iron_stove", place("iron_stove", "Iron Stove", 160).Name, 18, 8.0, 100, "iron_stove", new ItemStack("bar_iron", 8)).Group = "Iron";
            Recipe(smithing, "smith_wheelbarrow", place("wheelbarrow", "Wheelbarrow", 140).Name, 12, 7.0, 90, "wheelbarrow", new ItemStack("bar_iron", 6)).Group = "Iron";
        }

        /// <param name="verb">Work-scene clip verb (anim.py SKILL_VERB); <paramref name="phrase"/> starts the scene caption;
        /// <paramref name="sound"/> is the per-action effect (soundgen.py). Combat skills leave all three null.</param>
        static SkillDef Skill(GameContent c, string id, string name, SkillKind kind, string color,
            string verb = null, string phrase = null, string sound = null)
        {
            return c.AddSkill(new SkillDef { Id = id, Name = name, Kind = kind, Color = color, Verb = verb, Phrase = phrase, Sound = sound });
        }

        /// <summary>A tea: brewed by Cooking from a foraged plant, restores Stature while thieving.</summary>
        sealed class TeaDef
        {
            public string Id, Name, Input;
            public int Amount, Level, Value, Stature;
            public double Seconds, Xp;
        }

        static TeaDef Tea(string id, string name, string input, int amount, int level, double seconds, double xp, int value, int stature)
        {
            return new TeaDef { Id = id, Name = name, Input = input, Amount = amount, Level = level, Seconds = seconds, Xp = xp, Value = value, Stature = stature };
        }

        /// <summary>Weakest first; Stature grows with the marks you'll need it for (max Stature: 100 at Thieving 1, 1080 at 99).</summary>
        static readonly TeaDef[] Teas =
        {
            Tea("nettle_tea", "Nettle Tea", "weeds", 2, 1, 2.0, 8, 3, 30),
            Tea("berry_tea", "Berry Tea", "wild_berries", 1, 10, 2.2, 14, 8, 60),
            Tea("mushroom_brew", "Mushroom Brew", "mushroom", 1, 30, 2.8, 30, 20, 140),
            Tea("sunfruit_tea", "Sunfruit Tea", "sunfruit", 1, 50, 3.2, 45, 38, 250),
            Tea("glowcap_brew", "Glowcap Brew", "glowcap", 1, 70, 3.8, 65, 65, 400),
            Tea("starbloom_tonic", "Starbloom Tonic", "starbloom", 1, 85, 4.2, 85, 135, 600),
        };

        static NodeDef Node(SkillDef s, string id, string name, int level, double seconds, double xp, string output)
        {
            var n = s.AddNode(new NodeDef { Id = id, Name = name, LevelRequired = level, ActionSeconds = seconds, Xp = xp });
            n.Outputs.Add(new Drop(output));
            return n;
        }

        static Drop Coins(int min, int max) { return new Drop(ItemIds.Coins, min, max); }

        /// <summary>A pickpocket target: loot on success; on failure minHit..maxHit Stature lost (mastery-weighted) and a stun.</summary>
        static NodeDef Mark(SkillDef s, string id, string name, int level, double seconds, double xp, int minHit, int maxHit, double stun, params Drop[] loot)
        {
            var n = s.AddNode(new NodeDef { Id = id, Name = name, LevelRequired = level, ActionSeconds = seconds, Xp = xp });
            n.Outputs.AddRange(loot);
            n.Theft = new TheftDef { MinHit = minHit, MaxHit = maxHit, StunSeconds = stun };
            return n;
        }

        static NodeDef Recipe(SkillDef s, string id, string name, int level, double seconds, double xp, string output, params ItemStack[] inputs)
        {
            var n = Node(s, id, name, level, seconds, xp, output);
            n.Inputs.AddRange(inputs);
            return n;
        }
    }
}
