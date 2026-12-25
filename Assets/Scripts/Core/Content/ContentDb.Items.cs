using System;
using System.Collections.Generic;
using Lemrov.Util;

namespace Lemrov
{
    // Items, raw materials and the gear smithed or dropped.
    public static partial class ContentDb
    {
        static List<GearRecipe> Items(GameContent c)
        {
            // ---- Items ----
            Item(c, "log_normal", "Logs", ItemCategory.Resource, 1);
            Item(c, "log_oak", "Oak Logs", ItemCategory.Resource, 5);
            Item(c, "log_willow", "Willow Logs", ItemCategory.Resource, 10);
            Item(c, "log_hickory", "Hickory Logs", ItemCategory.Resource, 14);
            Item(c, "log_maple", "Maple Logs", ItemCategory.Resource, 20);
            Item(c, "log_mahogany", "Mahogany Logs", ItemCategory.Resource, 28);
            Item(c, "log_yew", "Yew Logs", ItemCategory.Resource, 40);
            Item(c, "log_ebony", "Ebony Logs", ItemCategory.Resource, 45);
            Item(c, "log_ironwood", "Ironwood Logs", ItemCategory.Resource, 50);
            Item(c, "log_elderwood", "Elderwood Logs", ItemCategory.Resource, 70);
            // Searched from the bank: feathers always, sometimes a gem or a ring (the steady source of jewellery gems), or seeds.
            // Worth less than searching it.
            Item(c, "bird_nest", "Bird Nest", ItemCategory.Misc, 30).Contents = new List<Drop> {
                new Drop("feather", 5, 10), new Drop("sapphire", 1, 1, 0.074), new Drop("gold_ring", 1, 1, 0.02),
                new Drop("potato_seed", 1, 3, 0.25), new Drop("onion_seed", 1, 2, 0.15), new Drop("wheat_seed", 1, 2, 0.10), new Drop("pumpkin_seed", 1, 1, 0.05),
                new Drop("mint_seed", 1, 2, 0.06), new Drop("sage_seed", 1, 1, 0.03), new Drop("apple_sapling", 1, 1, 0.005) };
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
            Item(c, "coal", "Coal", ItemCategory.Resource, 3); // quick to mine, so cheap: about the coins per hour it had at 5.5s and 8
            // Clay and sand: Crafting's pottery (the cooking dish) and glass (vials).
            Item(c, "clay", "Clay", ItemCategory.Resource, 1);
            Item(c, "sand", "Sand", ItemCategory.Resource, 2);
            Item(c, "cooking_dish", "Cooking Dish", ItemCategory.Misc, 3);
            Item(c, "molten_glass", "Molten Glass", ItemCategory.Resource, 4);
            Item(c, "ore_silver", "Silver Ore", ItemCategory.Resource, 6);
            Item(c, "ore_gold", "Gold Ore", ItemCategory.Resource, 15);
            Item(c, "ore_titanium", "Titanium Ore", ItemCategory.Resource, 13);
            Item(c, "ore_duskite", "Duskite Ore", ItemCategory.Resource, 12);
            Item(c, "ore_starsteel", "Starsteel Ore", ItemCategory.Resource, 27);
            Item(c, "ore_skyshard", "Skyshard Ore", ItemCategory.Resource, 28); // the Starforged bar's own ore
            Item(c, "ore_aurorite", "Aurorite Ore", ItemCategory.Resource, 39);
            // The Rift Vein's (Mining 90) and the Astral Rift's monsters': the endgame metal (gear worn at 90).
            Item(c, "ore_astralite", "Astralite Ore", ItemCategory.Resource, 54);
            Item(c, "bar_copper", "Copper Bar", ItemCategory.Bar, 4);
            Item(c, "bar_bronze", "Bronze Bar", ItemCategory.Bar, 8);
            Item(c, "bar_iron", "Iron Bar", ItemCategory.Bar, 18);
            Item(c, "bar_steel", "Steel Bar", ItemCategory.Bar, 40);
            Item(c, "bar_silver", "Silver Bar", ItemCategory.Bar, 22);
            Item(c, "bar_gold", "Gold Bar", ItemCategory.Bar, 90);
            Item(c, "bar_titanium", "Titanium Bar", ItemCategory.Bar, 60);
            Item(c, "bar_duskite", "Duskite Bar", ItemCategory.Bar, 80);
            Item(c, "bar_starsteel", "Starsteel Bar", ItemCategory.Bar, 150);
            Item(c, "bar_starforged", "Starforged Bar", ItemCategory.Bar, 210);
            Item(c, "bar_aurorite", "Aurorite Bar", ItemCategory.Bar, 280);
            Item(c, "bar_astralite", "Astralite Bar", ItemCategory.Bar, 450);
            Item(c, "raw_shrimp", "Raw Shrimp", ItemCategory.Resource, 1);
            Item(c, "shrimp", "Shrimp", ItemCategory.Food, 3).Heal = 28;
            // Better fish for higher fights: raw from Fishing, cooked by Cooking. Heal grows faster than monster max hits.
            Item(c, "raw_perch", "Raw Perch", ItemCategory.Resource, 3);
            Item(c, "perch", "Perch", ItemCategory.Food, 6).Heal = 46;
            Item(c, "raw_trout", "Raw Trout", ItemCategory.Resource, 6);
            Item(c, "trout", "Trout", ItemCategory.Food, 12).Heal = 70;
            Item(c, "raw_mackerel", "Raw Mackerel", ItemCategory.Resource, 9);
            Item(c, "mackerel", "Mackerel", ItemCategory.Food, 18).Heal = 94;
            Item(c, "raw_salmon", "Raw Salmon", ItemCategory.Resource, 12);
            Item(c, "salmon", "Salmon", ItemCategory.Food, 25).Heal = 120;
            Item(c, "raw_pike", "Raw Pike", ItemCategory.Resource, 15);
            Item(c, "pike", "Pike", ItemCategory.Food, 31).Heal = 140;
            Item(c, "raw_sea_bass", "Raw Sea Bass", ItemCategory.Resource, 18);
            Item(c, "sea_bass", "Sea Bass", ItemCategory.Food, 37).Heal = 150;
            Item(c, "raw_catfish", "Raw Catfish", ItemCategory.Resource, 21);
            Item(c, "catfish", "Catfish", ItemCategory.Food, 43).Heal = 170;
            Item(c, "raw_glimmerfin", "Raw Glimmerfin", ItemCategory.Resource, 25);
            Item(c, "glimmerfin", "Glimmerfin", ItemCategory.Food, 50).Heal = 180;
            Item(c, "raw_sturgeon", "Raw Sturgeon", ItemCategory.Resource, 35);
            Item(c, "sturgeon", "Sturgeon", ItemCategory.Food, 70).Heal = 220;
            Item(c, "raw_moonray", "Raw Moonray", ItemCategory.Resource, 45);
            Item(c, "moonray", "Moonray", ItemCategory.Food, 90).Heal = 260;
            Item(c, "raw_anglerfish", "Raw Anglerfish", ItemCategory.Resource, 55);
            Item(c, "anglerfish", "Anglerfish", ItemCategory.Food, 120).Heal = 350;
            // Late Cooking: dishes from a cooked fish and foraged food. Each heals more per bite than anything before it.
            Item(c, "fish_stew", "Hearty Fish Stew", ItemCategory.Food, 264).Heal = 330;
            Item(c, "glazed_moonray", "Glazed Moonray", ItemCategory.Food, 360).Heal = 380;
            Item(c, "starfeast", "Starfeast Platter", ItemCategory.Food, 525).Heal = 460;
            Item(c, "feather", "Feather", ItemCategory.Misc, 1);
            Item(c, "bones", "Bones", ItemCategory.Misc, 1);
            Item(c, "coins", "Coins", ItemCategory.Currency, 1);
            Item(c, "bread", "Bread", ItemCategory.Food, 4).Heal = 30;
            // Gems: one rock each in Mining (GemRocks), worst first. Crafting sets them in amulets and rings.
            foreach (var g in Gems) Item(c, g.Id, g.N, ItemCategory.Misc, g.Value);
            Item(c, "gold_ring", "Gold Ring", ItemCategory.Misc, 115); // one gold bar (90), worked
            // Foraging: flax (Crafting spins it into bowstrings for every bow), wild food and feathers.
            Item(c, "flax", "Flax", ItemCategory.Resource, 2);
            Item(c, "bowstring", "Bowstring", ItemCategory.Resource, 5);
            Item(c, "wild_berries", "Wild Berries", ItemCategory.Food, 5).Heal = 38;
            Item(c, "honeycomb", "Honeycomb", ItemCategory.Food, 9).Heal = 62;
            Item(c, "mushroom", "Forest Mushroom", ItemCategory.Food, 15).Heal = 98;
            Item(c, "sunfruit", "Sunfruit", ItemCategory.Food, 30).Heal = 150;
            Item(c, "glowcap", "Glowcap", ItemCategory.Food, 55).Heal = 230;
            Item(c, "starbloom", "Starbloom", ItemCategory.Food, 120).Heal = 310;
            // Teas (Cooking, from foraged plants, farm herbs and weeds): restore Stature while thieving, never HP. One per tier of marks.
            foreach (var t in Teas) Item(c, t.Id, t.Name, ItemCategory.Food, t.Value).Stature = t.Stature;
            // What a clumsy pick turns up instead of the plant (ForageDef). Sells for next to nothing.
            Item(c, "weeds", "Weeds", ItemCategory.Misc, 1);
            // What a burnt dish turns into, whatever it was (Burning.cs). Morvaine takes it as an offering.
            Item(c, Burning.ItemId, "Burnt Food", ItemCategory.Misc, 1);
            // Farming's compost bin turns that junk into compost: a bigger harvest from the plot it's planted with (Composting.cs).
            var compost = Item(c, Composting.ItemId, "Compost", ItemCategory.Misc, 3);
            // Also bought in Farming's section of the shop's Supplies tab.
            compost.ShopPrice = Composting.ShopPrice;
            compost.ShopSkill = "farming";
            // Cotton (Foraging): Crafting weaves it into cloth, for the Cotton robes and furniture. Thread (from flax) stitches leather and robes.
            Item(c, "cotton", "Cotton", ItemCategory.Resource, 3);
            Item(c, "thread", "Thread", ItemCategory.Resource, 3);
            // The rarer fibres, one per robe tier (RobeTiers): Foraging's, Fishing's clams and Farming's ember cotton. Each sells for about what
            // its skill's other goods of that level do.
            Item(c, "thistledown", "Thistledown", ItemCategory.Resource, 10);
            Item(c, "lotus_stem", "Lotus Stem", ItemCategory.Resource, 15);
            Item(c, "clam_beard", "Clam Beard", ItemCategory.Resource, 19);
            Item(c, "moth_cocoon", "Moth Cocoon", ItemCategory.Resource, 30);
            Item(c, "nightbloom", "Nightbloom", ItemCategory.Resource, 40);
            Item(c, "rift_cocoon", "Rift Cocoon", ItemCategory.Resource, 70);
            // Fabrics: one per robe tier, woven from its fibre (RobeRecipes).
            foreach (var t in RobeTiers) Item(c, t.Cloth, t.ClothName, ItemCategory.Resource, t.ClothValue);
            // Hides: from Hunter and monsters, stitched into Archery leather armour (CraftingRecipes), one per leather tier.
            foreach (var h in LeatherTiers) Item(c, h.Hide, h.HideName, ItemCategory.Resource, h.HideValue);
            // Hides only one monster has, no longer a basic set's: the gods want them (Devotion) and Herblore brews two of them.
            Item(c, "hide_troll", "Troll Hide", ItemCategory.Resource, 35);
            Item(c, "hide_wyvern", "Wyvern Hide", ItemCategory.Resource, 70);
            Item(c, "hide_drake", "Drake Hide", ItemCategory.Resource, 140);

            HunterMaterials(c);

            // ---- Gear: smithed from bars (bronze/iron/steel), plus rare monster-only pieces ----
            var gearRecipes = SmithedGear(c);
            Wear(Item(c, "bone_helmet", "Bone Helmet", ItemCategory.Equipment, 120), EquipSlot.Head, 0, 2, 10, null, 30, 3);
            Wear(Item(c, "troll_club", "Troll Club", ItemCategory.Equipment, 400), EquipSlot.Weapon, 18, 26, 0, SkillIds.Melee, 40);
            Wear(Item(c, "wyvern_shield", "Wyvern Scale Shield", ItemCategory.Equipment, 600), EquipSlot.Shield, 0, 0, 36, null, 50);
            Wear(Item(c, "golem_helm", "Golem Helm", ItemCategory.Equipment, 1200), EquipSlot.Head, 0, 4, 18, null, 55, 5);
            Wear(Item(c, "wraith_blade", "Wraith Blade", ItemCategory.Equipment, 2500), EquipSlot.Weapon, 48, 30, 0, SkillIds.Melee, 65);
            Wear(Item(c, "frostplate", "Frostplate Body", ItemCategory.Equipment, 4000), EquipSlot.Body, 0, 0, 51, null, 75, 7);
            Wear(Item(c, "drakefang", "Drakefang", ItemCategory.Equipment, 8000), EquipSlot.Weapon, 62, 42, 0, SkillIds.Melee, 85);
            // The Troll Cave's chest only (rare): hits hardest of the amulets worn at 40, but it's no truer.
            Wear(Item(c, "mossback_tusk", "Mossback's Tusk", ItemCategory.Equipment, 900), EquipSlot.Amulet, 7, 9, 0, null, 40);
            // Slayer points only (the Slayer page): a pocket charm against what your poster wants.
            Wear(Item(c, Slayer.Charm, "Slayer's Charm", ItemCategory.Equipment, 100), EquipSlot.Pocket, 0, 0, 0, null, 1).Equip.SlayerDamage = GameRules.SlayerCharmDamage;
            // The Astral Rift's rare jewellery (any style, worn at 90): a ring and an amulet a tier above the crafted ones.
            Wear(Item(c, "rift_ring", "Riftwalker's Ring", ItemCategory.Equipment, 12000), EquipSlot.Ring, 10, 10, 18, null, 90);
            Wear(Item(c, "titan_heart", "Titan's Heart", ItemCategory.Equipment, 16000), EquipSlot.Amulet, 18, 12, 0, null, 90);
            // Quest-only: kept from the Drowned Lamplighter (The Lantern in the Reeds). An off-hand that hits harder and truer.
            Wear(Item(c, "lamplighter_lantern", "Lamplighter's Lantern", ItemCategory.Equipment, 3000), EquipSlot.Shield, 16, 12, 10, null, 60);
            // Quest-only: the Hollow Star's heart in a shield (The Hollow Star). Any style, worn at 90.
            Wear(Item(c, "starward_aegis", "Starward Aegis", ItemCategory.Equipment, 15000), EquipSlot.Shield, 22, 16, 30, null, 90);
            // The Reaper's Hall only (a relic bought with souls): the best Melee weapon, worn at 95.
            Wear(Item(c, ReaperHall.Scythe, "Reaper's Scythe", ItemCategory.Equipment, 10000), EquipSlot.Weapon, 80, 56, 0, SkillIds.Melee, 95);
            // Quest-only: Grubb's parting gift (The Hen Thief). A first amulet for new players.
            Wear(Item(c, "grubbs_tooth", "Grubb's Lucky Tooth", ItemCategory.Equipment, 150), EquipSlot.Amulet, 2, 2, 0, null, 1);
            // Tier 0 starter weapons: rare drops from the Training Yard dummies, one of each (Unique), never crafted.
            // They need no arrows or glyphs (NoAmmo) but get no ammo bonus, so they hit weaker than crafted weapons.
            foreach (var w in new[] {
                new { Id = "slingshot", N = "Oddly-Shaped Bow", Style = SkillIds.Ranged, Acc = 4, Str = 1 },
                new { Id = "simple_wand", N = "The Stick You Found As A Kid", Style = SkillIds.Magic, Acc = 3, Str = 2 },
                new { Id = "wooden_sword", N = "Undeniably Legendary Heroic Item", Style = SkillIds.Melee, Acc = 4, Str = 2 } })
            {
                var it = Wear(Item(c, w.Id, w.N, ItemCategory.Equipment, 5), EquipSlot.Weapon, w.Acc, w.Str, 0, w.Style, 1);
                it.Unique = true;
                it.Equip.NoAmmo = true;
            }
            return gearRecipes;
        }

        /// <summary>A gem: its Mining rock (Lvl, Sec, Xp, Chance of the gem per action) and its Crafting ring.</summary>
        public sealed class GemDef
        {
            public string Id, N, Rock, RockName;
            public int Value, Lvl, RingLvl, RingWear, RingAcc, RingStr, RingDef;
            public double Sec, Xp, Chance, RingXp;
        }

        /// <summary>Every gem, worst first. Sapphire keeps its old ring stats. Each rock gives a gem every swing and earns about
        /// what it did when gems were a chance per swing (gem prices dropped to match); the ring needs the rock's level in Crafting (sapphire's stays at 40).</summary>
        public static readonly GemDef[] Gems = {
            new GemDef { Id = "amethyst", N = "Amethyst", Value = 5, Rock = "rock_amethyst", RockName = "Amethyst Rock", Lvl = 20, Sec = 4.35, Xp = 16.4, Chance = 1,
                RingLvl = 25, RingXp = 50, RingWear = 10, RingAcc = 2, RingStr = 1, RingDef = 4 },
            new GemDef { Id = "sapphire", N = "Sapphire", Value = 7, Rock = "rock_sapphire", RockName = "Sapphire Rock", Lvl = 40, Sec = 5.05, Xp = 23.8, Chance = 1,
                RingLvl = 40, RingXp = 70, RingWear = 30, RingAcc = 0, RingStr = 2, RingDef = 8 },
            new GemDef { Id = "emerald", N = "Emerald", Value = 11, Rock = "rock_emerald", RockName = "Emerald Rock", Lvl = 55, Sec = 5.8, Xp = 31.6, Chance = 1,
                RingLvl = 58, RingXp = 85, RingWear = 45, RingAcc = 6, RingStr = 3, RingDef = 6 },
            new GemDef { Id = "ruby", N = "Ruby", Value = 18, Rock = "rock_ruby", RockName = "Ruby Rock", Lvl = 70, Sec = 6.5, Xp = 43.5, Chance = 1,
                RingLvl = 72, RingXp = 100, RingWear = 60, RingAcc = 4, RingStr = 7, RingDef = 8 },
            new GemDef { Id = "diamond", N = "Diamond", Value = 27, Rock = "rock_diamond", RockName = "Diamond Rock", Lvl = 85, Sec = 7.2, Xp = 56.5, Chance = 1,
                RingLvl = 86, RingXp = 115, RingWear = 80, RingAcc = 8, RingStr = 8, RingDef = 14 } };

        /// <summary>Skilling jewellery (<see cref="Jewellery"/>): each gem helps a group of skills. Crafting makes a silver
        /// and a gold band (speed) and pendant (XP) per gem; Silver/Gold are the Crafting levels.</summary>
        public static readonly JewelGem[] JewelGems = {
            new JewelGem { Gem = "amethyst", Silver = 20, Gold = 45, Skills = new[] { "woodcutting", "fletching", Bait.SkillId, Devotion.SkillId } },
            new JewelGem { Gem = "sapphire", Silver = 35, Gold = 60, Skills = new[] { "fishing", "cooking", "sailing", "cartography" } },
            new JewelGem { Gem = "emerald", Silver = 50, Gold = 70, Skills = new[] { "foraging", "farming", "herblore", "husbandry" } },
            new JewelGem { Gem = "ruby", Silver = 65, Gold = 80, Skills = new[] { "mining", "smithing", Home.SkillId } },
            new JewelGem { Gem = "diamond", Silver = 80, Gold = 90, Skills = new[] { "crafting", "inscription", "thieving", Wells.SkillId } } };

        public sealed class JewelGem { public string Gem; public int Silver, Gold; public string[] Skills; }

        /// <summary>The two jewellery metals: bonus per piece. Silver is the weaker, earlier one.</summary>
        public const double SilverJewelBonus = 0.05, GoldJewelBonus = 0.10;

        /// <summary>Style armour bonuses at the first tier, by piece (head, body, legs; gloves and boots have defence only): the same for plate (Melee),
        /// leather (Archery) and robes (Sorcery), so no style is ahead. Only the defence differs: plate most, robes least.</summary>
        static readonly int[] ArmourAcc = { 2, 3, 2, 0, 0 }, ArmourStr = { 1, 2, 1, 0, 0 };

        /// <summary>Plate's defence at the first tier, by piece (head, body, legs, gloves, boots). Leather has LeatherDef of it and robes RobeDef,
        /// before a tier's DefMult.</summary>
        static readonly int[] SetDef = { 3, 8, 5, 2, 2 };
        const double LeatherDef = 0.75, RobeDef = 0.5;

        /// <summary>Hide: what it's made from, and what one sells for.</summary>
        sealed class LeatherTier { public string Id, N, Hide, HideName; public int HideValue, Wear, Craft; public double Mult, Xp, DefMult = 1; public int Tier; }

        /// <summary>Archery leather, one animal per tier (the owner's list, 2026-12-25). Hunter catches every tier's animal a little after the
        /// set is worn, and monsters around that level drop its hide too, slower: a basic set never waits on fighting, nor on hunting.
        /// One tier every 10 levels of wear, like plate; the bonuses are the first tier's times Mult.</summary>
        static readonly LeatherTier[] LeatherTiers = {
            new LeatherTier { Id = "leather", Tier = 1, N = "Leather", Hide = "hide_leather", HideName = "Leather Hide", HideValue = 6, Wear = 1, Craft = 6, Mult = 1.0, Xp = 10 },
            new LeatherTier { Id = "hardleather", Tier = 2, N = "Hard Leather", Hide = "hide_hard", HideName = "Thick Hide", HideValue = 15, Wear = 10, Craft = 16, Mult = 1.75, Xp = 16 },
            new LeatherTier { Id = "snakeskin", Tier = 3, N = "Snakeskin", Hide = "hide_snake", HideName = "Snakeskin", HideValue = 20, Wear = 20, Craft = 26, Mult = 2.75, Xp = 22 },
            new LeatherTier { Id = "pigskin", Tier = 4, N = "Pigskin", Hide = "hide_pig", HideName = "Pigskin", HideValue = 25, Wear = 30, Craft = 36, Mult = 3.4, Xp = 29, DefMult = 1.1 },
            new LeatherTier { Id = "crocskin", Tier = 5, N = "Crocskin", Hide = "hide_bog", HideName = "Croc Hide", HideValue = 35, Wear = 40, Craft = 46, Mult = 4.0, Xp = 36, DefMult = 1.2 },
            new LeatherTier { Id = "frostfur", Tier = 6, N = "Frostfur", Hide = "hide_frost", HideName = "Frost Pelt", HideValue = 100, Wear = 50, Craft = 56, Mult = 4.75, Xp = 44, DefMult = 1.2 },
            new LeatherTier { Id = "stonehide", Tier = 7, N = "Stonehide", Hide = "hide_stone", HideName = "Stony Hide", HideValue = 120, Wear = 60, Craft = 66, Mult = 5.5, Xp = 52, DefMult = 1.2 },
            new LeatherTier { Id = "shadowhide", Tier = 8, N = "Shadowhide", Hide = "hide_shadow", HideName = "Shadowhide", HideValue = 130, Wear = 70, Craft = 76, Mult = 6.25, Xp = 61, DefMult = 1.2 },
            new LeatherTier { Id = "mammoth", Tier = 9, N = "Mammoth", Hide = "hide_mammoth", HideName = "Mammoth Hide", HideValue = 140, Wear = 80, Craft = 86, Mult = 7.0, Xp = 70, DefMult = 1.2 },
            new LeatherTier { Id = "rifthide", Tier = 10, N = "Rifthide", Hide = "hide_rift", HideName = "Rift Hide", HideValue = 230, Wear = 90, Craft = 94, Mult = 9.5, Xp = 88, DefMult = 1.2 } };

        /// <summary>Leather and robes take this long per hide or fabric (coif, gloves and boots 4s, chaps 8s, body 12s), so every piece of a tier gives the same XP per hour.</summary>
        const double LeatherSecondsPer = 4.0;

        /// <summary>Cloth: the fabric it's made from, and what that sells for. Fibre: what Crafting weaves one from (Fibres of them, at level
        /// Weave, for WeaveXp).</summary>
        sealed class RobeTier { public string Id, N, Cloth, ClothName, Fibre; public int ClothValue, Wear, Craft, Fibres, Weave; public double Mult, Xp, WeaveXp, DefMult = 1; public int Tier; }

        /// <summary>Sorcery robes, one fabric per tier (the owner's list, 2026-12-25) and made like leather, by Crafting alone: every fabric is woven
        /// from a fibre another skill gathers (Foraging most of them, Husbandry's wool, Fishing's clams, Farming's ember cotton), and
        /// monsters around the level it is worn at drop the fibre too, at about 62% of that skill's rate. One tier every 10 levels of wear. Crafting levels and XP
        /// are the leather's of the same tier; weaving gives about three quarters of sewing's XP an hour. Defence is 60% of
        /// plate's at tier 1, rising to 80% from tier 5 (DefMult), no piece above the leather one of its tier.</summary>
        static readonly RobeTier[] RobeTiers = {
            new RobeTier { Id = "linen", Tier = 1, N = "Linen", Cloth = "cloth_linen", ClothName = "Linen", ClothValue = 6, Wear = 1, Craft = 6, Mult = 1.0, Xp = 10, DefMult = 1.2,
                Fibre = "flax", Fibres = 2, Weave = 5, WeaveXp = 7 },
            new RobeTier { Id = "cotton", Tier = 2, N = "Cotton", Cloth = "cloth", ClothName = "Cloth", ClothValue = 8, Wear = 10, Craft = 16, Mult = 1.75, Xp = 16, DefMult = 1.3,
                Fibre = "cotton", Fibres = 2, Weave = 10, WeaveXp = 8 },
            new RobeTier { Id = "wool", Tier = 3, N = "Wool", Cloth = "cloth_wool", ClothName = "Wool Cloth", ClothValue = 27, Wear = 20, Craft = 26, Mult = 2.75, Xp = 22, DefMult = 1.3,
                Fibre = "wool", Fibres = 3, Weave = 25, WeaveXp = 11 },
            new RobeTier { Id = "thistledown", Tier = 4, N = "Thistledown", Cloth = "cloth_thistle", ClothName = "Thistle Cloth", ClothValue = 36, Wear = 30, Craft = 36, Mult = 3.4, Xp = 29, DefMult = 1.45,
                Fibre = "thistledown", Fibres = 3, Weave = 35, WeaveXp = 14 },
            new RobeTier { Id = "lotus", Tier = 5, N = "Lotus", Cloth = "cloth_lotus", ClothName = "Lotus Silk", ClothValue = 55, Wear = 40, Craft = 46, Mult = 4.0, Xp = 36, DefMult = 1.6,
                Fibre = "lotus_stem", Fibres = 3, Weave = 45, WeaveXp = 17 },
            new RobeTier { Id = "seasilk", Tier = 6, N = "Sea Silk", Cloth = "cloth_seasilk", ClothName = "Sea Silk", ClothValue = 70, Wear = 50, Craft = 56, Mult = 4.75, Xp = 44, DefMult = 1.6,
                Fibre = "clam_beard", Fibres = 3, Weave = 55, WeaveXp = 21 },
            new RobeTier { Id = "mothsilk", Tier = 7, N = "Mothsilk", Cloth = "cloth_moth", ClothName = "Mothsilk", ClothValue = 110, Wear = 60, Craft = 66, Mult = 5.5, Xp = 52, DefMult = 1.6,
                Fibre = "moth_cocoon", Fibres = 3, Weave = 65, WeaveXp = 24 },
            new RobeTier { Id = "nightbloom", Tier = 8, N = "Nightbloom", Cloth = "cloth_nightbloom", ClothName = "Nightbloom Cloth", ClothValue = 145, Wear = 70, Craft = 76, Mult = 6.25, Xp = 61, DefMult = 1.6,
                Fibre = "nightbloom", Fibres = 3, Weave = 75, WeaveXp = 29 },
            new RobeTier { Id = "emberweave", Tier = 9, N = "Emberweave", Cloth = "cloth_ember", ClothName = "Ember Cloth", ClothValue = 165, Wear = 80, Craft = 86, Mult = 7.0, Xp = 70, DefMult = 1.6,
                Fibre = "ember_cotton", Fibres = 3, Weave = 85, WeaveXp = 33 },
            new RobeTier { Id = "astral", Tier = 10, N = "Astral", Cloth = "cloth_astral", ClothName = "Astral Silk", ClothValue = 255, Wear = 90, Craft = 94, Mult = 9.5, Xp = 88, DefMult = 1.6,
                Fibre = "rift_cocoon", Fibres = 3, Weave = 93, WeaveXp = 41 } };

        sealed class GearRecipe { public ItemDef Item; public string Bar, Group; public int Bars, Level; }

        /// <summary>
        /// Sword, gauntlets, helmet, boots, shield, platelegs and platebody in each metal. The sword needs Melee, the armour any combat
        /// style, at the tier's level (1, 10, 20 ... 90). All but the shield are Melee gear (their accuracy and max hit only count with
        /// Melee, like leather for Archery and robes for Sorcery); the shield is any style. Bonuses are the copper piece's times the
        /// tier's Mult; gauntlets and boots have defence only. Each sells for 1.25x its bars. Returns the Smithing recipes, added with the skill.
        /// </summary>
        static List<GearRecipe> SmithedGear(GameContent c)
        {
            var recipes = new List<GearRecipe>();
            foreach (var t in new[] {
                // Ten tiers, one every 10 levels, alternating a pure metal (one ore) and an alloy (two inputs, or ore + coal).
                // Mult follows the wear level, the same as leather and robes worn there.
                new { M = "copper", Tier = 1, N = "Copper", Wear = 1, Smith = 1, BarValue = 4, Mult = 1.0 },
                new { M = "bronze", Tier = 2, N = "Bronze", Wear = 10, Smith = 12, BarValue = 8, Mult = 1.75 },
                new { M = "iron", Tier = 3, N = "Iron", Wear = 20, Smith = 22, BarValue = 18, Mult = 2.75 },
                new { M = "steel", Tier = 4, N = "Steel", Wear = 30, Smith = 32, BarValue = 40, Mult = 3.4 },
                new { M = "titanium", Tier = 5, N = "Titanium", Wear = 40, Smith = 42, BarValue = 60, Mult = 4.0 },
                new { M = "duskite", Tier = 6, N = "Duskite", Wear = 50, Smith = 52, BarValue = 80, Mult = 4.75 },
                new { M = "starsteel", Tier = 7, N = "Starsteel", Wear = 60, Smith = 62, BarValue = 150, Mult = 5.5 },
                new { M = "starforged", Tier = 8, N = "Starforged", Wear = 70, Smith = 72, BarValue = 210, Mult = 6.25 },
                new { M = "aurorite", Tier = 9, N = "Aurorite", Wear = 80, Smith = 82, BarValue = 280, Mult = 7.0 },
                // The endgame tier, from the Astral Rift's ore: worn at 90, Smithing 92-98 like every tier, the platebody at 99.
                new { M = "astralite", Tier = 10, N = "Astralite", Wear = 90, Smith = 92, BarValue = 450, Mult = 9.5 } })
            {
                // Piece: slot, bars, accuracy/strength/defence at copper (times the tier's Mult, rounded), and how many levels after the
                // tier's first it is smithed.
                foreach (var p in new[] {
                    new { Id = "sword", N = "Sword", Slot = EquipSlot.Weapon, Bars = 1, Acc = 8, Str = 4, Def = 0, Up = 0 },
                    new { Id = "gauntlets", N = "Gauntlets", Slot = EquipSlot.Gloves, Bars = 1, Acc = 0, Str = 0, Def = SetDef[3], Up = 1 },
                    new { Id = "helmet", N = "Helmet", Slot = EquipSlot.Head, Bars = 1, Acc = ArmourAcc[0], Str = ArmourStr[0], Def = SetDef[0], Up = 2 },
                    new { Id = "boots", N = "Boots", Slot = EquipSlot.Boots, Bars = 1, Acc = 0, Str = 0, Def = SetDef[4], Up = 3 },
                    new { Id = "shield", N = "Shield", Slot = EquipSlot.Shield, Bars = 2, Acc = 0, Str = 0, Def = 8, Up = 4 },
                    new { Id = "platelegs", N = "Platelegs", Slot = EquipSlot.Legs, Bars = 3, Acc = ArmourAcc[2], Str = ArmourStr[2], Def = SetDef[2], Up = 6 },
                    new { Id = "platebody", N = "Platebody", Slot = EquipSlot.Body, Bars = 5, Acc = ArmourAcc[1], Str = ArmourStr[1], Def = SetDef[1], Up = 8 } })
                {
                    double mult = t.Mult;
                    var it = Item(c, t.M + "_" + p.Id, t.N + " " + p.N, ItemCategory.Equipment, (int)Math.Round(p.Bars * t.BarValue * 1.25));
                    Wear(it, p.Slot, (int)Math.Round(p.Acc * mult), (int)Math.Round(p.Str * mult), (int)Math.Round(p.Def * mult),
                        p.Slot == EquipSlot.Shield ? null : SkillIds.Melee, t.Wear, ArmourTiers.HasTier(p.Slot) ? t.Tier : 0);
                    recipes.Add(new GearRecipe { Item = it, Bar = "bar_" + t.M, Group = t.N, Bars = p.Bars, Level = Math.Min(XpTable.MaxLevel, t.Smith + p.Up) });
                }
            }
            return recipes;
        }

        /// <summary>Bark the basic glyphs can use, worst first, and how many glyphs each makes per action.</summary>
        public static readonly MaterialOption[] Barks = {
            new MaterialOption("bark_birch", 1), new MaterialOption("bark_inscription", 2) };

        /// <summary>Chance every log tree drops Basic Bark per action.</summary>
        public const double BasicBarkChance = 0.05;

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
            Tea("mint_tea", "Mint Tea", "mint", 1, 30, 2.5, 22, 16, 100),
            Tea("mushroom_brew", "Mushroom Brew", "mushroom", 1, 35, 2.8, 30, 20, 140),
            Tea("sage_tea", "Sage Tea", "sage", 1, 40, 3.0, 38, 28, 190),
            Tea("sunfruit_tea", "Sunfruit Tea", "sunfruit", 1, 50, 3.2, 45, 38, 250),
            Tea("thyme_tea", "Thyme Tea", "thyme", 1, 60, 3.5, 55, 50, 320),
            Tea("lavender_tea", "Lavender Tea", "lavender", 1, 70, 4.0, 75, 90, 500),
            Tea("glowcap_brew", "Glowcap Brew", "glowcap", 1, 82, 4.2, 85, 100, 600),
            Tea("moonleaf_tonic", "Moonleaf Tonic", "moonleaf", 1, 92, 4.3, 92, 160, 800),
            Tea("starbloom_tonic", "Starbloom Tonic", "starbloom", 1, 99, 4.4, 100, 200, 1000),
        };
    }
}
