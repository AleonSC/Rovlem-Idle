using System;
using System.Collections.Generic;

namespace Rovlem
{
    /// <summary>Starter content: enough of each skill kind to exercise every system. Placeholder numbers.</summary>
    public static class ContentDb
    {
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
            Item(c, "bird_nest", "Bird Nest", ItemCategory.Misc, 30); // worth less than searching it (Crafting)
            // Bark: what Inscription writes glyphs on. Birch and Silverbark have their own trees; the others are a
            // chance drop while chopping. Better bark makes more glyphs per action (InscriptionRecipes).
            Item(c, "bark_birch", "Birch Bark", ItemCategory.Resource, 3);
            Item(c, "bark_oak", "Oak Bark", ItemCategory.Resource, 10);
            Item(c, "bark_yew", "Yew Bark", ItemCategory.Resource, 25);
            Item(c, "bark_silver", "Silverbark", ItemCategory.Resource, 40);
            Item(c, "bark_elder", "Elder Bark", ItemCategory.Resource, 80);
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
            Item(c, "shrimp", "Shrimp", ItemCategory.Food, 3).Heal = 30;
            // Better fish for higher fights: raw from Fishing, cooked by Cooking. Heal grows faster than monster max hits.
            Item(c, "raw_trout", "Raw Trout", ItemCategory.Resource, 6);
            Item(c, "trout", "Trout", ItemCategory.Food, 12).Heal = 60;
            Item(c, "raw_salmon", "Raw Salmon", ItemCategory.Resource, 12);
            Item(c, "salmon", "Salmon", ItemCategory.Food, 25).Heal = 100;
            Item(c, "raw_glimmerfin", "Raw Glimmerfin", ItemCategory.Resource, 25);
            Item(c, "glimmerfin", "Glimmerfin", ItemCategory.Food, 50).Heal = 160;
            Item(c, "raw_moonray", "Raw Moonray", ItemCategory.Resource, 45);
            Item(c, "moonray", "Moonray", ItemCategory.Food, 90).Heal = 240;
            Item(c, "feather", "Feather", ItemCategory.Misc, 1);
            Item(c, "bones", "Bones", ItemCategory.Misc, 1);
            Item(c, "coins", "Coins", ItemCategory.Currency, 1);
            Item(c, "bread", "Bread", ItemCategory.Food, 4).Heal = 40;
            Item(c, "sapphire", "Sapphire", ItemCategory.Misc, 150);
            Item(c, "gold_ring", "Gold Ring", ItemCategory.Misc, 500);

            // ---- Gear: smithed from bars (bronze/iron/steel), plus rare monster-only pieces ----
            var gearRecipes = SmithedGear(c);
            Wear(Item(c, "bone_helmet", "Bone Helmet", ItemCategory.Equipment, 120), EquipSlot.Head, 0, 2, 14, SkillIds.Defence, 30);
            Wear(Item(c, "troll_club", "Troll Club", ItemCategory.Equipment, 400), EquipSlot.Weapon, 18, 26, 0, SkillIds.Attack, 40);
            Wear(Item(c, "wyvern_shield", "Wyvern Scale Shield", ItemCategory.Equipment, 600), EquipSlot.Shield, 0, 0, 36, SkillIds.Defence, 50);
            Wear(Item(c, "golem_helm", "Golem Helm", ItemCategory.Equipment, 1200), EquipSlot.Head, 0, 4, 24, SkillIds.Defence, 55);
            Wear(Item(c, "wraith_blade", "Wraith Blade", ItemCategory.Equipment, 2500), EquipSlot.Weapon, 48, 30, 0, SkillIds.Attack, 65);
            Wear(Item(c, "frostplate", "Frostplate Body", ItemCategory.Equipment, 4000), EquipSlot.Body, 0, 0, 64, SkillIds.Defence, 75);
            Wear(Item(c, "drakefang", "Drakefang", ItemCategory.Equipment, 8000), EquipSlot.Weapon, 62, 42, 0, SkillIds.Attack, 85);

            // ---- Gathering ----
            var wc = Skill(c, "woodcutting", "Woodcutting", SkillKind.Gathering, "#79a85a", "chop", "chop the ", "chop");
            wc.Depletes = true;
            Node(wc, "tree_normal", "Normal Tree", 1, 3.0, 10, "log_normal").Outputs.Add(new Drop("bird_nest", 1, 1, 0.005));
            Node(wc, "tree_birch", "Birch Tree", 5, 3.5, 12, "bark_birch"); // the steady bark for Inscription
            Node(wc, "tree_oak", "Oak Tree", 15, 4.0, 15, "log_oak").Outputs.Add(new Drop("bark_oak", 1, 1, 0.06));
            Node(wc, "tree_willow", "Willow Tree", 30, 5.0, 22, "log_willow").Outputs.Add(new Drop("bark_oak", 1, 1, 0.05));
            Node(wc, "tree_maple", "Maple Tree", 45, 5.5, 30, "log_maple").Outputs.Add(new Drop("bark_yew", 1, 1, 0.04));
            var yew = Node(wc, "tree_yew", "Yew Tree", 60, 6.5, 45, "log_yew");
            yew.Outputs.Add(new Drop("bird_nest", 1, 1, 0.01));
            yew.Outputs.Add(new Drop("bark_yew", 1, 1, 0.05));
            Node(wc, "tree_silverbark", "Silverbark Tree", 70, 7.0, 55, "bark_silver"); // the steady high bark
            Node(wc, "tree_ironwood", "Ironwood Tree", 75, 7.5, 62, "log_ironwood").Outputs.Add(new Drop("bark_elder", 1, 1, 0.02));
            var elder = Node(wc, "tree_elderwood", "Elderwood Tree", 90, 8.5, 85, "log_elderwood");
            elder.Outputs.Add(new Drop("bird_nest", 1, 1, 0.02));
            elder.Outputs.Add(new Drop("bark_elder", 1, 1, 0.03));

            var mining = Skill(c, "mining", "Mining", SkillKind.Gathering, "#b07a4f", "mine", "mine the ", "mine");
            mining.Depletes = true;
            Node(mining, "rock_copper", "Copper Rock", 1, 3.0, 7, "ore_copper");
            Node(mining, "rock_tin", "Tin Rock", 1, 3.0, 7, "ore_tin");
            Node(mining, "rock_iron", "Iron Rock", 15, 4.0, 14, "ore_iron");
            Node(mining, "rock_coal", "Coal Rock", 30, 5.0, 20, "coal");
            Node(mining, "rock_duskite", "Duskite Rock", 50, 6.0, 30, "ore_duskite");
            Node(mining, "rock_starsteel", "Starsteel Rock", 70, 7.0, 42, "ore_starsteel");

            var fishing = Skill(c, "fishing", "Fishing", SkillKind.Gathering, "#4f97bd", "fish", "fish at the ", "fish");
            Node(fishing, "spot_shrimp", "Shrimp Spot", 1, 4.0, 10, "raw_shrimp");
            Node(fishing, "spot_trout", "Trout Stream", 20, 5.0, 20, "raw_trout");
            Node(fishing, "spot_salmon", "Salmon Run", 40, 6.0, 32, "raw_salmon");
            Node(fishing, "spot_glimmerfin", "Glimmerfin Pool", 60, 7.0, 45, "raw_glimmerfin");
            Node(fishing, "spot_moonray", "Moonray Shallows", 80, 8.0, 60, "raw_moonray");

            // ---- Thieving: pickpocket NPCs. Fails hurt (uses your combat food) and stun. ----
            // The coin skill: at 100% success each mark earns about twice the best gathering node of its level
            // (Tools/Balance). XP per hour is in line with the other skills.
            var thieving = Skill(c, "thieving", "Thieving", SkillKind.Gathering, "#9a72c4", "steal", "pickpocket the ", "pickpocket");
            // Loot rolls only on success. Rarity comes from the chance (see Rarity.Of).
            Mark(thieving, "npc_farmer", "Farmer", 1, 2.5, 6, 10, 3, Coins(1, 3),
                new Drop("bread", 1, 1, 0.25), new Drop("feather", 2, 5, 0.15), new Drop("log_normal", 1, 3, 0.10),
                new Drop("bird_nest", 1, 1, 0.01));
            Mark(thieving, "npc_fisherman", "Fisherman", 10, 3.0, 10, 18, 3, Coins(2, 6),
                new Drop("raw_shrimp", 2, 4, 0.30), new Drop("feather", 3, 8, 0.20), new Drop("shrimp", 1, 2, 0.08),
                new Drop("bird_nest", 1, 1, 0.01));
            Mark(thieving, "npc_guard", "Guard", 20, 3.0, 15, 30, 4, Coins(3, 9),
                new Drop("bread", 1, 2, 0.25), new Drop("bar_bronze", 1, 2, 0.15), new Drop("bar_iron", 1, 1, 0.10),
                new Drop("bar_steel", 1, 1, 0.02));
            Mark(thieving, "npc_merchant", "Merchant", 35, 3.5, 22, 40, 4, Coins(5, 15),
                new Drop("coal", 2, 5, 0.25), new Drop("bar_iron", 1, 3, 0.12), new Drop("bar_steel", 1, 2, 0.05),
                new Drop("sapphire", 1, 1, 0.03), new Drop("gold_ring", 1, 1, 0.005));
            Mark(thieving, "npc_noble", "Noble", 50, 4.0, 32, 60, 5, Coins(8, 20),
                new Drop("bread", 2, 3, 0.30), new Drop("bar_steel", 1, 3, 0.10), new Drop("sapphire", 1, 1, 0.06),
                new Drop("gold_ring", 1, 1, 0.02));
            Mark(thieving, "npc_knight", "Knight", 65, 4.5, 45, 90, 5, Coins(15, 35),
                new Drop("salmon", 1, 2, 0.25), new Drop("bar_steel", 1, 3, 0.15), new Drop("bar_duskite", 1, 2, 0.10),
                new Drop("sapphire", 1, 1, 0.04), new Drop("gold_ring", 1, 1, 0.01));
            Mark(thieving, "npc_archmage", "Archmage", 80, 5.0, 58, 120, 6, Coins(25, 60),
                new Drop("glimmerfin", 1, 2, 0.20), new Drop("sapphire", 1, 2, 0.12), new Drop("bar_starsteel", 1, 1, 0.05),
                new Drop("gold_ring", 1, 1, 0.02));
            Mark(thieving, "npc_treasurer", "Royal Treasurer", 90, 5.5, 72, 140, 6, Coins(60, 120),
                new Drop("sapphire", 1, 3, 0.10), new Drop("gold_ring", 1, 1, 0.05), new Drop("bar_starsteel", 1, 2, 0.04),
                new Drop("moonray", 1, 1, 0.15));

            // ---- Processing (fed by gathering) ----
            var smithing = Skill(c, "smithing", "Smithing", SkillKind.Processing, "#d0663c", "smith", "smelt a ", "smith");
            Recipe(smithing, "smelt_bronze", "Bronze Bar", 1, 2.0, 6, "bar_bronze", new ItemStack("ore_copper", 1), new ItemStack("ore_tin", 1));
            Recipe(smithing, "smelt_iron", "Iron Bar", 15, 2.0, 12, "bar_iron", new ItemStack("ore_iron", 1));
            Recipe(smithing, "smelt_steel", "Steel Bar", 30, 2.5, 18, "bar_steel", new ItemStack("ore_iron", 1), new ItemStack("coal", 2));
            Recipe(smithing, "smelt_duskite", "Duskite Bar", 50, 3.0, 28, "bar_duskite", new ItemStack("ore_duskite", 1), new ItemStack("coal", 2));
            Recipe(smithing, "smelt_starsteel", "Starsteel Bar", 70, 3.5, 40, "bar_starsteel", new ItemStack("ore_starsteel", 1), new ItemStack("coal", 3));
            // Gear: 2s + 0.5s per bar, xp per bar by tier. Ordered by level, after the bars they need.
            foreach (var g in gearRecipes) Recipe(smithing, "smith_" + g.Item.Id, g.Item.Name, g.Level, 2.0 + 0.5 * g.Bars, g.Bars * g.XpPerBar, g.Item.Id, new ItemStack(g.Bar, g.Bars));

            var cooking = Skill(c, "cooking", "Cooking", SkillKind.Processing, "#d99a3f", "cook", "cook ", "cook");
            Recipe(cooking, "cook_shrimp", "Shrimp", 1, 2.0, 12, "shrimp", new ItemStack("raw_shrimp", 1));
            Recipe(cooking, "cook_trout", "Trout", 20, 2.5, 26, "trout", new ItemStack("raw_trout", 1));
            Recipe(cooking, "cook_salmon", "Salmon", 40, 3.0, 40, "salmon", new ItemStack("raw_salmon", 1));
            Recipe(cooking, "cook_glimmerfin", "Glimmerfin", 60, 3.5, 60, "glimmerfin", new ItemStack("raw_glimmerfin", 1));
            Recipe(cooking, "cook_moonray", "Moonray", 80, 4.0, 85, "moonray", new ItemStack("raw_moonray", 1));

            // ---- Crafting: turns logs, feathers, bones, nests and gems into totems and jewellery ----
            var crafting = Skill(c, "crafting", "Crafting", SkillKind.Processing, "#5fb0a0", "carve", "craft ", "carve");
            CraftingRecipes(c, crafting);

            // ---- Inscription: writes magic glyphs on bark. Any bark works; better bark gives more glyphs ----
            var inscription = Skill(c, "inscription", "Inscription", SkillKind.Processing, "#6f86d6", "inscribe", "inscribe ", "inscribe");
            InscriptionRecipes(c, inscription);
            StaffRecipes(c, crafting); // after the glyphs they need

            // ---- Combat skills ----
            Skill(c, SkillIds.Attack, "Attack", SkillKind.Combat, "#c2483f");
            Skill(c, SkillIds.Strength, "Strength", SkillKind.Combat, "#a8743a");
            Skill(c, SkillIds.Defence, "Defence", SkillKind.Combat, "#6489b3");
            Skill(c, SkillIds.Hitpoints, "Hitpoints", SkillKind.Combat, "#c9566b");
            Skill(c, SkillIds.Magic, "Magic", SkillKind.Combat, "#9b6ae0");
            MagicSpells(c);

            // ---- Monsters (HP is x10 scale like the player's) ----
            var chicken = c.AddMonster(new MonsterDef { Id = "chicken", Name = "Chicken", Hitpoints = 20, MaxHit = 5, AttackLevel = 1, DefenceLevel = 1 });
            chicken.Drops.Add(new Drop("feather", 5, 15));
            chicken.Drops.Add(new Drop("bones"));
            chicken.Drops.Add(new Drop("coins", 1, 6, 0.5));
            chicken.Drops.Add(new Drop("raw_shrimp", 1, 3, 0.25));
            chicken.Drops.Add(new Drop("log_normal", 1, 3, 0.25));

            var goblin = c.AddMonster(new MonsterDef { Id = "goblin", Name = "Goblin", Hitpoints = 70, MaxHit = 25, AttackLevel = 5, DefenceLevel = 4, AttackSeconds = 2.6 });
            goblin.Drops.Add(new Drop("bones"));
            goblin.Drops.Add(new Drop("coins", 8, 30, 0.8));
            goblin.Drops.Add(new Drop("ore_copper", 2, 5, 0.3));
            goblin.Drops.Add(new Drop("ore_tin", 2, 5, 0.3));
            goblin.Drops.Add(new Drop("bar_bronze", 1, 2, 0.12));
            goblin.Drops.Add(new Drop("ore_iron", 1, 3, 0.08));

            // Higher monsters: tougher, with drops that feed Smithing (ores, bars) and rare gear only they drop.
            var bandit = c.AddMonster(new MonsterDef { Id = "bandit", Name = "Bandit", Hitpoints = 120, MaxHit = 35, AttackLevel = 12, DefenceLevel = 10, AttackSeconds = 2.4 });
            bandit.Drops.Add(new Drop("bones"));
            bandit.Drops.Add(new Drop("coins", 15, 50, 0.8));
            bandit.Drops.Add(new Drop("bread", 1, 2, 0.3));
            bandit.Drops.Add(new Drop("ore_iron", 2, 4, 0.25));
            bandit.Drops.Add(new Drop("bar_iron", 1, 2, 0.08));
            bandit.Drops.Add(new Drop("bronze_sword", 1, 1, 0.03));
            bandit.Drops.Add(new Drop("iron_sword", 1, 1, 0.01));

            var skeleton = c.AddMonster(new MonsterDef { Id = "skeleton", Name = "Skeleton", Hitpoints = 220, MaxHit = 55, AttackLevel = 22, DefenceLevel = 22, AttackSeconds = 2.6 });
            skeleton.Drops.Add(new Drop("bones", 2, 4));
            skeleton.Drops.Add(new Drop("coins", 20, 60, 0.6));
            skeleton.Drops.Add(new Drop("coal", 2, 5, 0.3));
            skeleton.Drops.Add(new Drop("bar_steel", 1, 1, 0.05));
            skeleton.Drops.Add(new Drop("iron_helmet", 1, 1, 0.02));
            skeleton.Drops.Add(new Drop("bone_helmet", 1, 1, 0.01));

            var troll = c.AddMonster(new MonsterDef { Id = "troll", Name = "Troll", Hitpoints = 400, MaxHit = 85, AttackLevel = 35, DefenceLevel = 32, AttackSeconds = 3.0 });
            troll.Drops.Add(new Drop("bones", 2, 3));
            troll.Drops.Add(new Drop("coins", 40, 120, 0.8));
            troll.Drops.Add(new Drop("log_willow", 3, 8, 0.3));
            troll.Drops.Add(new Drop("bar_steel", 1, 3, 0.1));
            troll.Drops.Add(new Drop("sapphire", 1, 1, 0.03));
            troll.Drops.Add(new Drop("troll_club", 1, 1, 0.008));

            var wyvern = c.AddMonster(new MonsterDef { Id = "wyvern", Name = "Wyvern", Hitpoints = 650, MaxHit = 120, AttackLevel = 50, DefenceLevel = 48, AttackSeconds = 2.8 });
            wyvern.Drops.Add(new Drop("bones", 3, 5));
            wyvern.Drops.Add(new Drop("feather", 10, 20, 0.6));
            wyvern.Drops.Add(new Drop("coins", 80, 200, 0.9));
            wyvern.Drops.Add(new Drop("bar_steel", 2, 4, 0.15));
            wyvern.Drops.Add(new Drop("ore_duskite", 2, 4, 0.12));
            wyvern.Drops.Add(new Drop("sapphire", 1, 1, 0.06));
            wyvern.Drops.Add(new Drop("gold_ring", 1, 1, 0.02));
            wyvern.Drops.Add(new Drop("wyvern_shield", 1, 1, 0.008));

            // Late monsters (combat 60-90): need duskite/starsteel gear and good food. Each has one rare piece of gear.
            var golem = c.AddMonster(new MonsterDef { Id = "stone_golem", Name = "Stone Golem", Hitpoints = 900, MaxHit = 150, AttackLevel = 60, DefenceLevel = 66, AttackSeconds = 3.2 });
            golem.Drops.Add(new Drop("coins", 100, 260, 0.8));
            golem.Drops.Add(new Drop("coal", 4, 10, 0.5));
            golem.Drops.Add(new Drop("ore_duskite", 2, 5, 0.3));
            golem.Drops.Add(new Drop("ore_starsteel", 1, 2, 0.06));
            golem.Drops.Add(new Drop("sapphire", 1, 2, 0.05));
            golem.Drops.Add(new Drop("golem_helm", 1, 1, 0.008));

            var wraith = c.AddMonster(new MonsterDef { Id = "wraith", Name = "Wraith", Hitpoints = 1100, MaxHit = 180, AttackLevel = 70, DefenceLevel = 62, AttackSeconds = 2.6 });
            wraith.Drops.Add(new Drop("coins", 140, 340, 0.85));
            wraith.Drops.Add(new Drop("bar_duskite", 1, 3, 0.15));
            wraith.Drops.Add(new Drop("raw_glimmerfin", 2, 5, 0.25));
            wraith.Drops.Add(new Drop("gold_ring", 1, 1, 0.03));
            wraith.Drops.Add(new Drop("wraith_blade", 1, 1, 0.007));

            var giant = c.AddMonster(new MonsterDef { Id = "frost_giant", Name = "Frost Giant", Hitpoints = 1500, MaxHit = 220, AttackLevel = 80, DefenceLevel = 75, AttackSeconds = 3.0 });
            giant.Drops.Add(new Drop("bones", 3, 6));
            giant.Drops.Add(new Drop("coins", 200, 480, 0.85));
            giant.Drops.Add(new Drop("ore_starsteel", 2, 4, 0.25));
            giant.Drops.Add(new Drop("raw_moonray", 2, 4, 0.2));
            giant.Drops.Add(new Drop("bar_starsteel", 1, 2, 0.06));
            giant.Drops.Add(new Drop("frostplate", 1, 1, 0.006));

            var drake = c.AddMonster(new MonsterDef { Id = "elder_drake", Name = "Elder Drake", Hitpoints = 2200, MaxHit = 280, AttackLevel = 90, DefenceLevel = 88, AttackSeconds = 3.0 });
            drake.Drops.Add(new Drop("bones", 4, 8));
            drake.Drops.Add(new Drop("feather", 15, 30, 0.5));
            drake.Drops.Add(new Drop("coins", 300, 750, 0.9));
            drake.Drops.Add(new Drop("bar_starsteel", 2, 4, 0.15));
            drake.Drops.Add(new Drop("sapphire", 1, 3, 0.1));
            drake.Drops.Add(new Drop("gold_ring", 1, 2, 0.05));
            drake.Drops.Add(new Drop("drakefang", 1, 1, 0.005));

            // ---- Pets: one per skill, found while training it ----
            Pet(c, "pet_woodcutting", "Bark the Beaver", "woodcutting", "Gnaws through logs faster than you can swing.");
            Pet(c, "pet_mining", "Pebble the Mole", "mining", "Smells copper from three rocks away.");
            Pet(c, "pet_fishing", "Gil the Otter", "fishing", "Shares exactly none of its catch.");
            Pet(c, "pet_smithing", "Ember the Salamander", "smithing", "Naps in the furnace. Somehow fine.");
            Pet(c, "pet_thieving", "Slink the Ferret", "thieving", "Returns your coin pouch. Usually.");
            Pet(c, "pet_cooking", "Crumb the Raccoon", "cooking", "Taste-tests everything. Twice.");
            Pet(c, "pet_crafting", "Glint the Magpie", "crafting", "Collects the shiniest offcuts. Yours included.");
            Pet(c, "pet_inscription", "Inky the Octopus", "inscription", "Signs every glyph. Eight times.");
            Pet(c, SkillIds.Attack, "Fang the Wolf Pup", SkillIds.Attack, "Bites first, asks questions never.");
            Pet(c, SkillIds.Strength, "Brute the Boar", SkillIds.Strength, "Charges at anything, including walls.");
            Pet(c, SkillIds.Defence, "Shellby the Tortoise", SkillIds.Defence, "Has never once been in a hurry.");
            Pet(c, SkillIds.Hitpoints, "Pip the Phoenix Chick", SkillIds.Hitpoints, "Gets back up. Every time.");
            Pet(c, SkillIds.Magic, "Hoot the Owl", SkillIds.Magic, "Knows every spell. Casts none of them.");

            // ---- Shop upgrades for every gathering/processing skill ----
            Upgrades(c, "woodcutting", "Axe", "woodcutter");
            Upgrades(c, "mining", "Pickaxe", "miner");
            Upgrades(c, "fishing", "Harpoon", "fisher");
            Upgrades(c, "smithing", "Hammer", "smith");
            Upgrades(c, "cooking", "Pan", "cook");
            Upgrades(c, "thieving", "Gloves", "pickpocket");
            Upgrades(c, "crafting", "Knife", "crafter");
            Upgrades(c, "inscription", "Stylus", "scribe");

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

            // Last, so every skill, monster and pet above gets its achievements.
            Achievements.AddDefaults(c);

            return c;
        }

        /// <summary>
        /// Tool tiers (bronze/iron/steel/duskite/starsteel), repeatable know-how, and extra workers for one skill.
        /// Worker tiers are a list: add a 4th worker by adding a row here.
        /// </summary>
        static void Upgrades(GameContent c, string skillId, string tool, string worker)
        {
            var skill = c.Skill(skillId);
            string prev = null;
            foreach (var t in new[] {
                new { M = "bronze", N = "Bronze", Lvl = 1, Cost = 250L, Cut = 0.05, Bars = 10 },
                new { M = "iron", N = "Iron", Lvl = 10, Cost = 2500L, Cut = 0.10, Bars = 25 },
                new { M = "steel", N = "Steel", Lvl = 25, Cost = 15000L, Cut = 0.15, Bars = 40 },
                new { M = "duskite", N = "Duskite", Lvl = 50, Cost = 120000L, Cut = 0.20, Bars = 60 },
                new { M = "starsteel", N = "Starsteel", Lvl = 70, Cost = 750000L, Cut = 0.25, Bars = 80 } })
            {
                var id = skillId + "_tool_" + t.M;
                var tu = c.AddUpgrade(new UpgradeDef
                {
                    Id = id, Name = t.N + " " + tool, SkillId = skillId, Kind = UpgradeKind.Tool, Material = t.M,
                    LevelRequired = t.Lvl, BaseCost = t.Cost, Value = t.Cut, Requires = prev,
                    Description = "-" + System.Math.Round(t.Cut * 100) + "% " + skill.Name + " action time",
                });
                // Tools are forged from Smithing's bars: this is what bars are for.
                tu.Materials.Add(new ItemStack("bar_" + t.M, t.Bars));
                prev = id;
            }

            c.AddUpgrade(new UpgradeDef
            {
                Id = skillId + "_knowhow", Name = skill.Name + " Know-how", SkillId = skillId, Kind = UpgradeKind.Efficiency,
                BaseCost = 500, CostGrowth = 1.6, MaxLevel = 20, Value = 0.05,
                Description = "+5% " + skill.Name + " speed per level",
            });

            prev = null;
            foreach (var w in new[] {
                new { N = 2, Name = "Second", Lvl = 15, Cost = 25000L },
                new { N = 3, Name = "Third", Lvl = 40, Cost = 250000L } })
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
        }

        sealed class GearRecipe { public ItemDef Item; public string Bar; public int Bars, Level; public double XpPerBar; }

        /// <summary>
        /// Sword, helmet, shield, platelegs and platebody in each metal. Weapons need Attack, armour Defence, at the
        /// tier's level (1/10/20/40/60). Bonuses are the bronze piece's times the tier's Mult. Each sells for 1.25x its bars. Returns the Smithing recipes, added with the skill.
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
                    new { Id = "helmet", N = "Helmet", Slot = EquipSlot.Head, Bars = 1, Acc = 0, Str = 0, Def = 4 },
                    new { Id = "shield", N = "Shield", Slot = EquipSlot.Shield, Bars = 2, Acc = 0, Str = 0, Def = 8 },
                    new { Id = "platelegs", N = "Platelegs", Slot = EquipSlot.Legs, Bars = 3, Acc = 0, Str = 0, Def = 6 },
                    new { Id = "platebody", N = "Platebody", Slot = EquipSlot.Body, Bars = 5, Acc = 0, Str = 0, Def = 10 } })
                {
                    double mult = t.Mult;
                    var it = Item(c, t.M + "_" + p.Id, t.N + " " + p.N, ItemCategory.Equipment, (int)Math.Round(p.Bars * t.BarValue * 1.25));
                    Wear(it, p.Slot, (int)Math.Round(p.Acc * mult), (int)Math.Round(p.Str * mult), (int)Math.Round(p.Def * mult),
                        p.Slot == EquipSlot.Weapon ? SkillIds.Attack : SkillIds.Defence, t.Wear);
                    recipes.Add(new GearRecipe { Item = it, Bar = "bar_" + t.M, Bars = p.Bars, Level = t.Smith + recipes.Count % 5 * 2, XpPerBar = t.Xp });
                }
            }
            return recipes;
        }

        /// <summary>
        /// Crafting: a feather totem (skilling XP) and a bone totem (combat XP) per log, bird nest searching, metal
        /// amulets and the sapphire ring. Items are added here too, so the recipes and what they make stay together.
        /// </summary>
        static void CraftingRecipes(GameContent c, SkillDef crafting)
        {
            // Totems: 10 logs + feathers or bones. Better logs: bigger bonus, more charges.
            var logs = new[] {
                new { Log = "log_normal", Id = "normal", N = "Wooden", Lvl = 1, Bonus = 0.05, Charges = 100, Xp = 10.0, Extra = 5 },
                new { Log = "log_oak", Id = "oak", N = "Oak", Lvl = 15, Bonus = 0.075, Charges = 125, Xp = 20.0, Extra = 6 },
                new { Log = "log_willow", Id = "willow", N = "Willow", Lvl = 30, Bonus = 0.10, Charges = 150, Xp = 32.0, Extra = 8 },
                new { Log = "log_maple", Id = "maple", N = "Maple", Lvl = 45, Bonus = 0.125, Charges = 175, Xp = 48.0, Extra = 10 },
                new { Log = "log_yew", Id = "yew", N = "Yew", Lvl = 60, Bonus = 0.15, Charges = 200, Xp = 68.0, Extra = 12 },
                new { Log = "log_ironwood", Id = "ironwood", N = "Ironwood", Lvl = 75, Bonus = 0.175, Charges = 225, Xp = 90.0, Extra = 15 },
                new { Log = "log_elderwood", Id = "elderwood", N = "Elderwood", Lvl = 90, Bonus = 0.20, Charges = 250, Xp = 120.0, Extra = 20 } };
            foreach (var t in logs)
            {
                int logValue = c.Item(t.Log).SellValue;
                foreach (var kind in new[] { TotemKind.Skilling, TotemKind.Combat })
                {
                    bool combat = kind == TotemKind.Combat;
                    string extra = combat ? "bones" : "feather";
                    string id = (combat ? "bone_totem_" : "totem_") + t.Id;
                    var it = Item(c, id, t.N + (combat ? " Bone Totem" : " Totem"), ItemCategory.Misc,
                        (int)Math.Round((10 * logValue + t.Extra * c.Item(extra).SellValue) * 1.2));
                    it.Totem = new TotemDef { Kind = kind, XpBonus = t.Bonus, Charges = t.Charges };
                    // Bone totems unlock a few levels after the feather totem of the same log (never past 90).
                    Recipe(crafting, "craft_" + id, it.Name, combat ? Math.Min(90, t.Lvl + 3) : t.Lvl, 4.0, t.Xp, id,
                        new ItemStack(t.Log, 10), new ItemStack(extra, t.Extra));
                }
            }

            // Searching nests: feathers always, sometimes a gem or a ring (the steady source of jewellery gems).
            var nest = crafting.AddNode(new NodeDef { Id = "search_bird_nest", Name = "Search Bird Nest", LevelRequired = 10, ActionSeconds = 1.5, Xp = 20 });
            nest.Inputs.Add(new ItemStack("bird_nest", 1));
            nest.Outputs.Add(new Drop("feather", 5, 10));
            nest.Outputs.Add(new Drop("sapphire", 1, 1, 0.10));
            nest.Outputs.Add(new Drop("gold_ring", 1, 1, 0.02));

            // Amulets: 2 bars + sapphires, worn in the Amulet slot (Attack level of the metal's gear).
            var amulets = new[] {
                new { M = "bronze", N = "Bronze", Lvl = 20, Gems = 1, Acc = 2, Str = 1, Wear = 1, Xp = 40.0 },
                new { M = "iron", N = "Iron", Lvl = 35, Gems = 1, Acc = 4, Str = 2, Wear = 10, Xp = 70.0 },
                new { M = "steel", N = "Steel", Lvl = 50, Gems = 2, Acc = 6, Str = 3, Wear = 20, Xp = 110.0 },
                new { M = "duskite", N = "Duskite", Lvl = 65, Gems = 2, Acc = 9, Str = 5, Wear = 40, Xp = 160.0 },
                new { M = "starsteel", N = "Starsteel", Lvl = 80, Gems = 3, Acc = 12, Str = 7, Wear = 60, Xp = 220.0 } };
            int gem = c.Item("sapphire").SellValue;
            foreach (var a in amulets)
            {
                string bar = "bar_" + a.M;
                var it = Wear(Item(c, a.M + "_amulet", a.N + " Amulet", ItemCategory.Equipment, (int)Math.Round((2 * c.Item(bar).SellValue + a.Gems * gem) * 1.15)),
                    EquipSlot.Amulet, a.Acc, a.Str, 0, SkillIds.Attack, a.Wear);
                Recipe(crafting, "craft_" + it.Id, it.Name, a.Lvl, 4.0, a.Xp, it.Id, new ItemStack(bar, 2), new ItemStack("sapphire", a.Gems));
            }
            var ring = Wear(Item(c, "sapphire_ring", "Sapphire Ring", ItemCategory.Equipment, (int)Math.Round((c.Item("gold_ring").SellValue + 2 * gem) * 1.15)),
                EquipSlot.Ring, 0, 2, 8, SkillIds.Defence, 30);
            Recipe(crafting, "craft_sapphire_ring", ring.Name, 40, 5.0, 150, ring.Id, new ItemStack("gold_ring", 1), new ItemStack("sapphire", 2));
        }

        /// <summary>Bark Inscription can use, worst first, and how many glyphs each makes per action.</summary>
        public static readonly MaterialOption[] Barks = {
            new MaterialOption("bark_birch", 1), new MaterialOption("bark_oak", 2), new MaterialOption("bark_yew", 3),
            new MaterialOption("bark_silver", 4), new MaterialOption("bark_elder", 6) };

        /// <summary>
        /// Inscription: one glyph per level band. Each takes bark (more for higher glyphs) and the player picks which
        /// bark on the card; the bark sets how many glyphs one action makes (Barks). XP is per action, not per glyph.
        /// </summary>
        static void InscriptionRecipes(GameContent c, SkillDef inscription)
        {
            foreach (var g in new[] {
                new { Id = "air", N = "Air", Lvl = 1, Bark = 1, Sec = 2.5, Xp = 6.0, Value = 4 },
                new { Id = "water", N = "Water", Lvl = 10, Bark = 1, Sec = 2.5, Xp = 10.0, Value = 6 },
                new { Id = "earth", N = "Earth", Lvl = 20, Bark = 1, Sec = 3.0, Xp = 15.0, Value = 9 },
                new { Id = "fire", N = "Fire", Lvl = 30, Bark = 2, Sec = 3.0, Xp = 22.0, Value = 14 },
                new { Id = "storm", N = "Storm", Lvl = 45, Bark = 2, Sec = 3.5, Xp = 32.0, Value = 22 },
                new { Id = "frost", N = "Frost", Lvl = 60, Bark = 2, Sec = 3.5, Xp = 44.0, Value = 32 },
                new { Id = "void", N = "Void", Lvl = 75, Bark = 3, Sec = 4.0, Xp = 60.0, Value = 50 },
                new { Id = "soul", N = "Soul", Lvl = 90, Bark = 3, Sec = 4.5, Xp = 80.0, Value = 78 } })
            {
                var it = Item(c, "glyph_" + g.Id, g.N + " Glyph", ItemCategory.Misc, g.Value);
                var n = Recipe(inscription, "inscribe_" + g.Id, it.Name, g.Lvl, g.Sec, g.Xp, it.Id, new ItemStack(Barks[0].ItemId, g.Bark));
                n.Materials.AddRange(Barks);
            }
        }

        /// <summary>
        /// Magic spells, one per glyph. Each cast uses a few base glyphs plus one of its own element. Max hits sit a little
        /// above melee with the gear of the same level: the glyphs are the price.
        /// </summary>
        static void MagicSpells(GameContent c)
        {
            foreach (var s in new[] {
                new { Id = "air_bolt", N = "Air Bolt", Lvl = 1, Max = 25, Acc = 8, Base = "air", BaseN = 1, Own = "" },
                new { Id = "water_bolt", N = "Water Bolt", Lvl = 10, Max = 40, Acc = 14, Base = "air", BaseN = 1, Own = "water" },
                new { Id = "earth_bolt", N = "Earth Bolt", Lvl = 20, Max = 55, Acc = 20, Base = "air", BaseN = 1, Own = "earth" },
                new { Id = "fire_bolt", N = "Fire Bolt", Lvl = 30, Max = 75, Acc = 26, Base = "air", BaseN = 2, Own = "fire" },
                new { Id = "storm_blast", N = "Storm Blast", Lvl = 45, Max = 100, Acc = 34, Base = "air", BaseN = 2, Own = "storm" },
                new { Id = "frost_blast", N = "Frost Blast", Lvl = 60, Max = 130, Acc = 42, Base = "water", BaseN = 2, Own = "frost" },
                new { Id = "void_wave", N = "Void Wave", Lvl = 75, Max = 165, Acc = 52, Base = "earth", BaseN = 2, Own = "void" },
                new { Id = "soul_surge", N = "Soul Surge", Lvl = 90, Max = 210, Acc = 62, Base = "fire", BaseN = 2, Own = "soul" } })
            {
                var sp = c.AddSpell(new SpellDef { Id = s.Id, Name = s.N, Level = s.Lvl, MaxHit = s.Max, Accuracy = s.Acc });
                sp.Glyphs.Add(new ItemStack("glyph_" + s.Base, s.BaseN));
                if (s.Own != "") sp.Glyphs.Add(new ItemStack("glyph_" + s.Own, 1));
            }
        }

        /// <summary>
        /// Crafting: magic staffs, one per log from oak up. Logs + glyphs; worn in the Weapon slot (Magic level), they add
        /// magic accuracy and % spell damage. They do nothing for melee, so you swap staff and sword with your style.
        /// </summary>
        static void StaffRecipes(GameContent c, SkillDef crafting)
        {
            foreach (var t in new[] {
                new { W = "oak", N = "Oak", Lvl = 20, Glyph = "air", Wear = 1, Acc = 8, Dmg = 5, Xp = 40.0 },
                new { W = "willow", N = "Willow", Lvl = 35, Glyph = "water", Wear = 20, Acc = 14, Dmg = 8, Xp = 70.0 },
                new { W = "maple", N = "Maple", Lvl = 50, Glyph = "earth", Wear = 35, Acc = 22, Dmg = 12, Xp = 110.0 },
                new { W = "yew", N = "Yew", Lvl = 60, Glyph = "fire", Wear = 50, Acc = 32, Dmg = 16, Xp = 150.0 },
                new { W = "ironwood", N = "Ironwood", Lvl = 70, Glyph = "frost", Wear = 65, Acc = 44, Dmg = 20, Xp = 200.0 },
                new { W = "elderwood", N = "Elderwood", Lvl = 85, Glyph = "void", Wear = 80, Acc = 58, Dmg = 25, Xp = 260.0 } })
            {
                string log = "log_" + t.W, glyph = "glyph_" + t.Glyph;
                var it = Item(c, "staff_" + t.W, t.N + " Staff", ItemCategory.Equipment,
                    (int)Math.Round((6 * c.Item(log).SellValue + 20 * c.Item(glyph).SellValue) * 1.15));
                it.Equip = new EquipStats { Slot = EquipSlot.Weapon, MagicAccuracy = t.Acc, MagicDamage = t.Dmg, SkillId = SkillIds.Magic, Level = t.Wear };
                Recipe(crafting, "craft_" + it.Id, it.Name, t.Lvl, 5.0, t.Xp, it.Id, new ItemStack(log, 6), new ItemStack(glyph, 20));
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

        /// <param name="verb">Work-scene clip verb (anim.py SKILL_VERB); <paramref name="phrase"/> starts the scene caption;
        /// <paramref name="sound"/> is the per-action effect (soundgen.py). Combat skills leave all three null.</param>
        static SkillDef Skill(GameContent c, string id, string name, SkillKind kind, string color,
            string verb = null, string phrase = null, string sound = null)
        {
            return c.AddSkill(new SkillDef { Id = id, Name = name, Kind = kind, Color = color, Verb = verb, Phrase = phrase, Sound = sound });
        }

        static NodeDef Node(SkillDef s, string id, string name, int level, double seconds, double xp, string output)
        {
            var n = s.AddNode(new NodeDef { Id = id, Name = name, LevelRequired = level, ActionSeconds = seconds, Xp = xp });
            n.Outputs.Add(new Drop(output));
            return n;
        }

        static Drop Coins(int min, int max) { return new Drop(ItemIds.Coins, min, max); }

        /// <summary>A pickpocket target: loot on success; on failure 1..maxHit damage and a stun.</summary>
        static NodeDef Mark(SkillDef s, string id, string name, int level, double seconds, double xp, int maxHit, double stun, params Drop[] loot)
        {
            var n = s.AddNode(new NodeDef { Id = id, Name = name, LevelRequired = level, ActionSeconds = seconds, Xp = xp });
            n.Outputs.AddRange(loot);
            n.Theft = new TheftDef { MaxHit = maxHit, StunSeconds = stun };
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
