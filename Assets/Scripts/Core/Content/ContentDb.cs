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
            Item(c, "bird_nest", "Bird Nest", ItemCategory.Misc, 50);
            Item(c, "ore_copper", "Copper Ore", ItemCategory.Resource, 2);
            Item(c, "ore_tin", "Tin Ore", ItemCategory.Resource, 2);
            Item(c, "ore_iron", "Iron Ore", ItemCategory.Resource, 6);
            Item(c, "coal", "Coal", ItemCategory.Resource, 8);
            Item(c, "bar_bronze", "Bronze Bar", ItemCategory.Bar, 8);
            Item(c, "bar_iron", "Iron Bar", ItemCategory.Bar, 18);
            Item(c, "bar_steel", "Steel Bar", ItemCategory.Bar, 40);
            Item(c, "raw_shrimp", "Raw Shrimp", ItemCategory.Resource, 1);
            Item(c, "shrimp", "Shrimp", ItemCategory.Food, 3).Heal = 30;
            Item(c, "feather", "Feather", ItemCategory.Misc, 1);
            Item(c, "bones", "Bones", ItemCategory.Misc, 1);
            Item(c, "coins", "Coins", ItemCategory.Currency, 1);
            Item(c, "bread", "Bread", ItemCategory.Food, 4).Heal = 40;
            Item(c, "sapphire", "Sapphire", ItemCategory.Misc, 150);
            Item(c, "gold_ring", "Gold Ring", ItemCategory.Misc, 500);

            // ---- Gathering ----
            var wc = Skill(c, "woodcutting", "Woodcutting", SkillKind.Gathering, "#79a85a", "chop", "chop the ", "chop");
            wc.Depletes = true;
            Node(wc, "tree_normal", "Normal Tree", 1, 3.0, 10, "log_normal").Outputs.Add(new Drop("bird_nest", 1, 1, 0.005));
            Node(wc, "tree_oak", "Oak Tree", 15, 4.0, 15, "log_oak");
            Node(wc, "tree_willow", "Willow Tree", 30, 5.0, 22, "log_willow");

            var mining = Skill(c, "mining", "Mining", SkillKind.Gathering, "#b07a4f", "mine", "mine the ", "mine");
            mining.Depletes = true;
            Node(mining, "rock_copper", "Copper Rock", 1, 3.0, 7, "ore_copper");
            Node(mining, "rock_tin", "Tin Rock", 1, 3.0, 7, "ore_tin");
            Node(mining, "rock_iron", "Iron Rock", 15, 4.0, 14, "ore_iron");
            Node(mining, "rock_coal", "Coal Rock", 30, 5.0, 20, "coal");

            var fishing = Skill(c, "fishing", "Fishing", SkillKind.Gathering, "#4f97bd", "fish", "fish at the ", "fish");
            Node(fishing, "spot_shrimp", "Shrimp Spot", 1, 4.0, 10, "raw_shrimp");

            // ---- Thieving: pickpocket NPCs. Fails hurt (uses your combat food) and stun. ----
            var thieving = Skill(c, "thieving", "Thieving", SkillKind.Gathering, "#9a72c4", "steal", "pickpocket the ", "pickpocket");
            // Loot rolls only on success. Rarity comes from the chance (see Rarity.Of).
            Mark(thieving, "npc_farmer", "Farmer", 1, 2.5, 8, 10, 3, Coins(2, 8),
                new Drop("bread", 1, 1, 0.25), new Drop("feather", 2, 5, 0.15), new Drop("log_normal", 1, 3, 0.10),
                new Drop("bird_nest", 1, 1, 0.01));
            Mark(thieving, "npc_fisherman", "Fisherman", 10, 3.0, 14, 18, 3, Coins(6, 16),
                new Drop("raw_shrimp", 2, 4, 0.30), new Drop("feather", 3, 8, 0.20), new Drop("shrimp", 1, 2, 0.08),
                new Drop("bird_nest", 1, 1, 0.01));
            Mark(thieving, "npc_guard", "Guard", 20, 3.0, 22, 30, 4, Coins(12, 32),
                new Drop("bread", 1, 2, 0.25), new Drop("bar_bronze", 1, 2, 0.15), new Drop("bar_iron", 1, 1, 0.10),
                new Drop("bar_steel", 1, 1, 0.02));
            Mark(thieving, "npc_merchant", "Merchant", 35, 3.5, 35, 40, 4, Coins(24, 64),
                new Drop("coal", 2, 5, 0.25), new Drop("bar_iron", 1, 3, 0.12), new Drop("bar_steel", 1, 2, 0.05),
                new Drop("sapphire", 1, 1, 0.03), new Drop("gold_ring", 1, 1, 0.005));
            Mark(thieving, "npc_noble", "Noble", 50, 4.0, 55, 60, 5, Coins(64, 160),
                new Drop("bread", 2, 3, 0.30), new Drop("bar_steel", 1, 3, 0.10), new Drop("sapphire", 1, 1, 0.06),
                new Drop("gold_ring", 1, 1, 0.02));

            // ---- Processing (fed by gathering) ----
            var smithing = Skill(c, "smithing", "Smithing", SkillKind.Processing, "#d0663c", "smith", "smelt a ", "smith");
            Recipe(smithing, "smelt_bronze", "Bronze Bar", 1, 2.0, 6, "bar_bronze", new ItemStack("ore_copper", 1), new ItemStack("ore_tin", 1));
            Recipe(smithing, "smelt_iron", "Iron Bar", 15, 2.0, 12, "bar_iron", new ItemStack("ore_iron", 1));
            Recipe(smithing, "smelt_steel", "Steel Bar", 30, 2.5, 18, "bar_steel", new ItemStack("ore_iron", 1), new ItemStack("coal", 2));

            var cooking = Skill(c, "cooking", "Cooking", SkillKind.Processing, "#d99a3f", "cook", "cook ", "cook");
            Recipe(cooking, "cook_shrimp", "Shrimp", 1, 2.0, 12, "shrimp", new ItemStack("raw_shrimp", 1));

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
        /// Tool tiers (bronze/iron/steel), repeatable know-how, and extra workers for one skill.
        /// Worker tiers are a list: add a 4th worker by adding a row here.
        /// </summary>
        static void Upgrades(GameContent c, string skillId, string tool, string worker)
        {
            var skill = c.Skill(skillId);
            string prev = null;
            foreach (var t in new[] {
                new { M = "bronze", N = "Bronze", Lvl = 1, Cost = 250L, Cut = 0.05, Bars = 10 },
                new { M = "iron", N = "Iron", Lvl = 10, Cost = 2500L, Cut = 0.10, Bars = 25 },
                new { M = "steel", N = "Steel", Lvl = 25, Cost = 15000L, Cut = 0.15, Bars = 40 } })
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
