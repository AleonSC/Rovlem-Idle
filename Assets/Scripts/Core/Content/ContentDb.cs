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
            Item(c, "bird_nest", "Bird Nest", ItemCategory.Misc, 50);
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
            Node(wc, "tree_oak", "Oak Tree", 15, 4.0, 15, "log_oak");
            Node(wc, "tree_willow", "Willow Tree", 30, 5.0, 22, "log_willow");
            Node(wc, "tree_maple", "Maple Tree", 45, 5.5, 30, "log_maple");
            Node(wc, "tree_yew", "Yew Tree", 60, 6.5, 45, "log_yew").Outputs.Add(new Drop("bird_nest", 1, 1, 0.01));
            Node(wc, "tree_ironwood", "Ironwood Tree", 75, 7.5, 62, "log_ironwood");
            Node(wc, "tree_elderwood", "Elderwood Tree", 90, 8.5, 85, "log_elderwood").Outputs.Add(new Drop("bird_nest", 1, 1, 0.02));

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

            // ---- Combat skills ----
            Skill(c, SkillIds.Attack, "Attack", SkillKind.Combat, "#c2483f");
            Skill(c, SkillIds.Strength, "Strength", SkillKind.Combat, "#a8743a");
            Skill(c, SkillIds.Defence, "Defence", SkillKind.Combat, "#6489b3");
            Skill(c, SkillIds.Hitpoints, "Hitpoints", SkillKind.Combat, "#c9566b");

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
            Pet(c, SkillIds.Attack, "Fang the Wolf Pup", SkillIds.Attack, "Bites first, asks questions never.");
            Pet(c, SkillIds.Strength, "Brute the Boar", SkillIds.Strength, "Charges at anything, including walls.");
            Pet(c, SkillIds.Defence, "Shellby the Tortoise", SkillIds.Defence, "Has never once been in a hurry.");
            Pet(c, SkillIds.Hitpoints, "Pip the Phoenix Chick", SkillIds.Hitpoints, "Gets back up. Every time.");

            // ---- Shop upgrades for every gathering/processing skill ----
            Upgrades(c, "woodcutting", "Axe", "woodcutter");
            Upgrades(c, "mining", "Pickaxe", "miner");
            Upgrades(c, "fishing", "Harpoon", "fisher");
            Upgrades(c, "smithing", "Hammer", "smith");
            Upgrades(c, "cooking", "Pan", "cook");
            Upgrades(c, "thieving", "Gloves", "pickpocket");

            // Interface cosmetics. The id is the USS class (Rovlem.uss, "Cosmetics" section).
            Cosmetic(c, "theme_stone", "Stone & Gold", CosmeticSlot.Theme, 0, "Dark stone, parchment and gold. The classic look.", true);
            Cosmetic(c, "theme_ember", "Emberforge", CosmeticSlot.Theme, 50000, "Soot-black iron and glowing coals.");
            Cosmetic(c, "theme_frost", "Frostvale", CosmeticSlot.Theme, 50000, "Slate blue and pale ice.");
            Cosmetic(c, "theme_grove", "Elder Grove", CosmeticSlot.Theme, 50000, "Mossy bark and spring leaves.");
            Cosmetic(c, "frame_plain", "Plain edges", CosmeticSlot.Frame, 0, "Thin stone edges.", true);
            Cosmetic(c, "frame_gilded", "Gilded edges", CosmeticSlot.Frame, 100000, "Thick gold trim on every card.");
            Cosmetic(c, "frame_iron", "Riveted iron", CosmeticSlot.Frame, 100000, "Heavy square iron plating.");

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
