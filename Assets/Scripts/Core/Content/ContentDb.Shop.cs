using System;
using System.Collections.Generic;
using Lemrov.Util;

namespace Lemrov
{
    // Pets, shop upgrades, careers, outfits and interface cosmetics.
    public static partial class ContentDb
    {
        static void PetsAndShop(GameContent c)
        {
            // ---- Pets: one per skill, found while training it ----
            Pet(c, "pet_woodcutting", "Bark the Beaver", "woodcutting", "Gnaws through logs faster than you can swing.");
            Pet(c, "pet_mining", "Pebble the Mole", "mining", "Smells copper from three rocks away.");
            Pet(c, "pet_fishing", "Gil the Otter", "fishing", "Shares exactly none of its catch.");
            Pet(c, "pet_smithing", "Ember the Salamander", "smithing", "Naps in the furnace. Somehow fine.");
            Pet(c, "pet_foraging", "Bramble the Hedgehog", "foraging", "Finds every berry. Eats most of them.");
            Pet(c, "pet_hunter", "Tuft the Lynx", Bait.SkillId, "Tracks anything. Mostly dinner.");
            Pet(c, "pet_divination", "Mote the Wisp", Omens.SkillId, "Climbed out of the jar and stayed. Knows what's coming. Only hums about it.");
            Pet(c, "pet_sailing", "Gully the Seagull", "sailing", "Rides the mast. Steals your lunch at every port.");
            Pet(c, "pet_thieving", "Slink the Ferret", "thieving", "Returns your coin pouch. Usually.");
            Pet(c, "pet_cooking", "Crumb the Raccoon", "cooking", "Taste-tests everything. Twice.");
            Pet(c, "pet_crafting", "Glint the Magpie", "crafting", "Collects the shiniest offcuts. Yours included.");
            Pet(c, "pet_inscription", "Inky the Octopus", "inscription", "Signs every glyph. Eight times.");
            Pet(c, "pet_fletching", "Quill the Porcupine", "fletching", "Grows its own arrows. Won't share them.");
            Pet(c, "pet_cartography", "Compass the Tortoise", "cartography", "Always knows the way north. Takes a while to get there.");
            Pet(c, "pet_farming", "Clover the Rabbit", "farming", "Guards the cabbages. Eats the cabbages.");
            Pet(c, "pet_husbandry", "Patch the Sheepdog", "husbandry", "Herds the hens into a neat line. Loses count at three.");
            Pet(c, "pet_herblore", "Bubbles the Toad", "herblore", "Sits in the cauldron and calls it a bath. Every potion tastes faintly of toad.");
            Pet(c, "pet_arcana", "Glimmer the Moon Moth", Wells.SkillId, "Drawn to every spell you cast. Leaves glitter on the spellbook.");
            Pet(c, "pet_construction", "Mortar the Badger", Home.SkillId, "Digs a cellar under every room. Nobody asked for a cellar.");
            Pet(c, "pet_devotion", "Cinder the Ember Sprite", Devotion.SkillId, "Dances on every pyre. Takes the credit for every blessing.");
            Pet(c, SkillIds.Melee, "Fang the Wolf Pup", SkillIds.Melee, "Bites first, asks questions never.");
            Pet(c, SkillIds.Ranged, "Talon the Falcon", SkillIds.Ranged, "Never misses. Lunch least of all.");
            Pet(c, SkillIds.Magic, "Hex the Owlet", SkillIds.Magic, "Knows one spell. It's 'hoot'.");
            Pet(c, "pet_questing", "Wisp the Marsh-light", SkillIds.Questing, "Followed you home from a quest. Won't say which.");
            Pet(c, SkillIds.Hitpoints, "Pip the Phoenix Chick", SkillIds.Hitpoints, "Gets back up. Every time.");
            Pet(c, "pet_slayer", "Snare the Bloodhound", SkillIds.Slayer, "Has the scent before you have the poster.");
            // The Reaper's Hall only (a relic bought with souls): no skill drops it; its bonus is every combat style's.
            c.AddPet(new PetDef { Id = ReaperHall.Shade, Name = "Lantern Shade", AllCombat = true, Flavour = "Lights the way to the Hall. Never says where it got the lantern." });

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
            Upgrades(c, Bait.SkillId, "Trap", "trapper");
            Upgrades(c, Omens.SkillId, "Wand", "diviner");
            Upgrades(c, "sailing", "Compass", "sailor");
            Upgrades(c, "crafting", "Knife", "crafter");
            Upgrades(c, "inscription", "Stylus", "scribe");
            Upgrades(c, "fletching", "Whittling Knife", "fletcher");
            Upgrades(c, "farming", "Hoe", "farmhand");
            Upgrades(c, "husbandry", "Pitchfork", "stablehand");
            Upgrades(c, "cartography", null, "scout"); // its spyglass is gear (Spyglasses)
            CartographyShop(c);
            Upgrades(c, Devotion.SkillId, "Censer", "acolyte");
            Upgrades(c, "herblore", "Pestle", "herbalist");
            Upgrades(c, Wells.SkillId, "Wand", "adept");
            Upgrades(c, Home.SkillId, "Saw", "builder");
            Training(c);
            SkillingOutfits(c);
            SkillGloves(c);
            Spyglasses(c);

            // Interface cosmetics. The id is the USS class (Styles/cosmetics.uss).
            Cosmetic(c, "theme_stone", "Stone & Gold", CosmeticSlot.Theme, 0, "Dark stone, parchment and gold. The classic look.", true);
            Cosmetic(c, "frame_plain", "Plain edges", CosmeticSlot.Frame, 0, "Thin stone edges.", true);
            Cosmetic(c, "frame_gilded", "Gilded edges", CosmeticSlot.Frame, 100000, "Thick gold trim on every card.");
            Cosmetic(c, "frame_iron", "Riveted iron", CosmeticSlot.Frame, 100000, "Heavy square iron plating.");
            Cosmetic(c, ReaperHall.Frame, "Grave Edges", CosmeticSlot.Frame, 0, "Bone-pale edges with a soul's glow. From the Reaper's Hall.").HallOnly = true;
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
            Cosmetic(c, "bg_cobble", "Cobblestone", CosmeticSlot.Background, 75000, "A cobbled street at night, warm lamp light on one side and the moon on the other.");
            Cosmetic(c, "bg_parchment", "Parchment Grain", CosmeticSlot.Background, 75000, "An old map with burnt edges, its coasts and compass in faded ink.");
            Cosmetic(c, "bg_planks", "Oak Planks", CosmeticSlot.Background, 75000, "Tavern floorboards by the hearth, moonlight falling through a window.");
            Cosmetic(c, "bg_scales", "Dragon Scales", CosmeticSlot.Background, 150000, "Green-black scales, glowing at the edges with the fire beneath.");
            Cosmetic(c, "bg_keep_wall", "Keep Wall", CosmeticSlot.Background, 75000, "A mossy castle wall lit by two flickering torches.");
            Cosmetic(c, "bg_leather", "Tooled Leather", CosmeticSlot.Background, 100000, "Quilted leather with brass studs and a tooled border.");
            Cosmetic(c, "bg_runes", "Rune Stone", CosmeticSlot.Background, 150000, "A rune circle carved in dark stone, gold light running round it.");
            Cosmetic(c, "bg_embers", "Rising Embers", CosmeticSlot.Background, 250000, "Sparks drift up from cracked, glowing lava.");
            Cosmetic(c, "bg_night_sky", "Night Sky", CosmeticSlot.Background, 250000, "Twinkling stars and the moon over snowy mountains.");
            Cosmetic(c, "bg_synthwave", "Synthwave Grid", CosmeticSlot.Background, 300000, "A neon grid rolling toward a setting sun.");
            Cosmetic(c, "bg_hex", "Hex Mesh", CosmeticSlot.Background, 200000, "Cyan honeycomb with cells that light up and a slow glow sweeping across.");
            Cosmetic(c, "bg_neon_rain", "Neon Rain", CosmeticSlot.Background, 250000, "Rain over a neon city, its lights in the wet street.");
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

            // The character's outfits and look weapons: one per CharacterLooks entry, id = prefix + its id.
            Cosmetic(c, "outfit_adventurer", "Adventurer", CosmeticSlot.Outfit, 0, "Tunic, helm and sturdy trousers. While you work, your skilling outfit, gloves and stealth gear show over it.", true);
            Cosmetic(c, "outfit_hooded", "Hooded", CosmeticSlot.Outfit, 75000, "A deep hood for quiet roads.");
            Cosmetic(c, "outfit_robe", "Robe", CosmeticSlot.Outfit, 75000, "A long, plain scholar's robe.");
            Cosmetic(c, "outfit_wizard", "Wizard", CosmeticSlot.Outfit, 150000, "Robe and tall pointed hat.");
            Cosmetic(c, "outfit_knight", "Knight", CosmeticSlot.Outfit, 150000, "Full plate, gauntlets and all.");
            Cosmetic(c, "outfit_pirate", "Pirate", CosmeticSlot.Outfit, 100000, "Dressed for the high seas.");
            Cosmetic(c, "outfit_ranger", "Ranger", CosmeticSlot.Outfit, 100000, "Woodland gear, light on the feet.");
            Cosmetic(c, "outfit_bandit", "Bandit", CosmeticSlot.Outfit, 75000, "Nobody saw your face.");
            Cosmetic(c, CosmeticDef.OutfitPrefix + ReaperHall.HoodOutfit, "Gravecloth", CosmeticSlot.Outfit, 0, "Your face in shadow, two pale eyes. From the Reaper's Hall.").HallOnly = true;
            Cosmetic(c, CosmeticDef.OutfitPrefix + Slayer.HunterOutfit, "Bounty Hunter", CosmeticSlot.Outfit, 0, "Wide brim, long coat, a list of names. Bought with Slayer bounty points.").SlayerOnly = true;
            Cosmetic(c, "outfit_circuit", "Circuit suit", CosmeticSlot.Outfit, 300000, "Dark armour with glowing seams, in a colour you pick.");
            Cosmetic(c, "outfit_sentinel", "Grid sentinel", CosmeticSlot.Outfit, 300000, "Heavy armour lit from within, in a colour you pick.");
            Cosmetic(c, "weapon_sword", "Sword & shield", CosmeticSlot.Weapon, 0, "The adventurer's pair. Only a look: combat shows the gear you wear.", true);
            Cosmetic(c, "weapon_axe", "Axe", CosmeticSlot.Weapon, 50000, "A broad axe. Only a look: combat shows the gear you wear.");
            Cosmetic(c, "weapon_spear", "Spear", CosmeticSlot.Weapon, 50000, "A long spear. Only a look: combat shows the gear you wear.");
            Cosmetic(c, "weapon_staff", "Staff", CosmeticSlot.Weapon, 75000, "A mage's staff. Only a look: combat shows the gear you wear.");
            Cosmetic(c, "weapon_bow", "Bow", CosmeticSlot.Weapon, 75000, "A hunter's bow. Only a look: combat shows the gear you wear.");
            Cosmetic(c, "weapon_blade", "Blade", CosmeticSlot.Weapon, 250000, "A humming blade of light, in a colour you pick. Only a look: combat shows the gear you wear.");
            Cosmetic(c, "weapon_none", "None", CosmeticSlot.Weapon, 0, "Empty hands.").Free = true;
        }

        /// <summary>
        /// Tool tiers (bronze/iron/steel/duskite/starsteel, +10% speed each, all stacking), repeatable encyclopedia, and
        /// extra workers for one skill; processing skills also get Thrift (keep inputs) and Surplus (extra output).
        /// Worker tiers are a list: add a worker by adding a row here (and a look in anim.py).
        /// </summary>
        /// <summary>A metal tier of tools: a skill's tool upgrades (<see cref="Upgrades"/>) and Cartography's spyglasses.</summary>
        sealed class ToolTier { public string M, N; public int Lvl, Bars; public long Cost; }

        static readonly ToolTier[] ToolTiers = {
            new ToolTier { M = "bronze", N = "Bronze", Lvl = 10, Cost = 500L, Bars = 25 },
            new ToolTier { M = "iron", N = "Iron", Lvl = 20, Cost = 2500L, Bars = 50 },
            new ToolTier { M = "steel", N = "Steel", Lvl = 40, Cost = 10000L, Bars = 100 },
            new ToolTier { M = "duskite", N = "Duskite", Lvl = 60, Cost = 50000L, Bars = 200 },
            new ToolTier { M = "starsteel", N = "Starsteel", Lvl = 80, Cost = 200000L, Bars = 400 } };

        /// <param name="tool">The tool's name ("Axe"), or null for a skill with held tools instead (Cartography's
        /// spyglass, <see cref="Spyglasses"/>): no tool upgrades.</param>
        static void Upgrades(GameContent c, string skillId, string tool, string worker)
        {
            var skill = c.Skill(skillId);
            string prev = null;
            foreach (var t in tool == null ? new ToolTier[0] : ToolTiers)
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
                Id = skillId + "_knowhow", Name = skill.Name + " Encyclopedia", SkillId = skillId, Kind = UpgradeKind.Efficiency,
                BaseCost = 500, CostGrowth = 1.35, MaxLevel = 20, Value = 0.05,
            });
            kh.Description = "+" + Format.Percent(kh.Value) + " " + skill.Name + " speed per level";

            prev = null;
            // Hiring needs the Master rank (level Ranks.MasterLevel), so the first hire opens there.
            foreach (var w in new[] {
                new { N = 2, Name = "Second", Lvl = Ranks.MasterLevel, Cost = 50000L },
                new { N = 3, Name = "Third", Lvl = 70, Cost = 100000L },
                new { N = 4, Name = "Fourth", Lvl = 80, Cost = 150000L },
                new { N = 5, Name = "Fifth", Lvl = 90, Cost = 200000L } })
            {
                var id = skillId + "_worker" + w.N;
                c.AddUpgrade(new UpgradeDef
                {
                    Id = id, Name = "Hire a " + w.Name.ToLowerInvariant() + " " + worker, SkillId = skillId, Kind = UpgradeKind.Worker,
                    LevelRequired = w.Lvl, BaseCost = w.Cost, Value = 1, Requires = prev,
                    Description = w.Name + " " + worker + " works alongside you: " + w.N + "x " + skill.Name + " items. Workers give no XP",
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

            // Late game: once the last worker is hired, drill the crew (endless). Not where workers only tend plots
            // (Farming: crops grow at their own pace, as for overtime and temp workers).
            if (!skill.HasPlots)
            {
                var drill = c.AddUpgrade(new UpgradeDef
                {
                    Id = skillId + "_drill", Name = skill.Name + " Crew Drills", SkillId = skillId, Kind = UpgradeKind.Drill,
                    BaseCost = GameRules.DrillCost, CostGrowth = GameRules.DrillGrowth, MaxLevel = GameRules.EndlessMaxLevel,
                    Value = GameRules.DrillBonus, Requires = prev,
                });
                drill.Description = "Each hired " + worker + " makes +" + Format.Percent(drill.Value) + " items per level. No level cap; no XP";
            }
            Treatise(c, skill, kh);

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
            var more = c.AddUpgrade(new UpgradeDef
            {
                Id = skillId + "_abundance", Name = skill.Name + " Abundance", SkillId = skillId, Kind = UpgradeKind.Surplus,
                BaseCost = GameRules.AbundanceCost, CostGrowth = GameRules.AbundanceGrowth, MaxLevel = GameRules.EndlessMaxLevel,
                Value = GameRules.AbundanceChance, Requires = surplus.Id, RequiresMaxed = true,
            });
            more.Description = "Surplus past its cap: +" + Format.Percent(more.Value) + " chance per level to make double " + skill.Name + " output. No level cap";
        }

        /// <summary>The endless speed line after a skill's Encyclopedia (or a style's Training) is maxed.</summary>
        static void Treatise(GameContent c, SkillDef skill, UpgradeDef after)
        {
            var t = c.AddUpgrade(new UpgradeDef
            {
                Id = skill.Id + "_treatise", Name = skill.Name + " Treatise", SkillId = skill.Id, Kind = UpgradeKind.Efficiency,
                BaseCost = GameRules.TreatiseCost, CostGrowth = GameRules.TreatiseGrowth, MaxLevel = GameRules.EndlessMaxLevel,
                Value = GameRules.TreatiseSpeed, Requires = after.Id, RequiresMaxed = true,
            });
            t.Description = "+" + Format.Percent(t.Value) + " " + skill.Name + (skill.Kind == SkillKind.Combat ? " attack" : "") + " speed per level, after " + after.Name + " " + after.MaxLevel + ". No level cap";
        }

        /// <summary>Combat's shop line: Melee, Archery and Sorcery Training, repeatable attack speed for that style (priced
        /// like encyclopedia). The same for every style, so none is ahead.</summary>
        static void Training(GameContent c)
        {
            foreach (var style in new[] { SkillIds.Melee, SkillIds.Ranged, SkillIds.Magic })
            {
                var u = c.AddUpgrade(new UpgradeDef
                {
                    Id = style + "_knowhow", Name = c.Skill(style).Name + " Training", SkillId = style, Kind = UpgradeKind.Efficiency,
                    BaseCost = 500, CostGrowth = 1.35, MaxLevel = 20, Value = 0.05,
                });
                u.Description = "+" + Format.Percent(u.Value) + " " + c.Skill(style).Name + " attack speed per level";
                Treatise(c, c.Skill(style), u);
            }
        }

        /// <summary>
        /// Every gathering and processing skill's career (Ranks.cs): Apprentice (learn: the nodes below level 40),
        /// Practitioner (do: claimed at 40 with a workplace another skill makes; opens the rest) and Master (direct:
        /// claimed at 60 for a guild fee; hires workers and a foreman). Sailing sets its own first. Thieving,
        /// Sailing and Hunter name their ranks their own way.
        /// </summary>
        /// <summary>One skilling outfit per gathering/processing skill (Outfits.cs): sold in the skill's shop page,
        /// fills head, body and legs, +5% XP in its skill.</summary>
        static void SkillingOutfits(GameContent c)
        {
            foreach (var o in new[] {
                new { Skill = "woodcutting", N = "Lumberjack" }, new { Skill = "mining", N = "Prospector" },
                new { Skill = "fishing", N = "Angler" }, new { Skill = "foraging", N = "Forager" },
                new { Skill = Bait.SkillId, N = "Trapper" }, new { Skill = Omens.SkillId, N = "Diviner" }, new { Skill = "thieving", N = "Rogue" }, new { Skill = "sailing", N = "Sailor" },
                new { Skill = "smithing", N = "Blacksmith" }, new { Skill = "cooking", N = "Chef" },
                new { Skill = "crafting", N = "Artisan" }, new { Skill = "fletching", N = "Fletcher" },
                new { Skill = "inscription", N = "Scribe" }, new { Skill = "farming", N = "Farmer" },
                new { Skill = "cartography", N = "Explorer" }, new { Skill = Devotion.SkillId, N = "Acolyte" },
                new { Skill = "herblore", N = "Herbalist" }, new { Skill = "husbandry", N = "Herdsman" },
                new { Skill = Wells.SkillId, N = "Arcanist" },
                new { Skill = Home.SkillId, N = "Carpenter" } })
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
                new { Skill = Bait.SkillId, N = "Trapper's Gloves", P = GlovePerk.Keen, V = 0.25 },
                new { Skill = Omens.SkillId, N = "Diviner's Gloves", P = GlovePerk.Surging, V = 0.25 },
                new { Skill = "thieving", N = "Rogue's Gloves", P = GlovePerk.Slippery, V = 0.5 },
                new { Skill = "sailing", N = "Sailor's Gloves", P = GlovePerk.Swift, V = 0.15 },
                new { Skill = "smithing", N = "Blacksmith's Gloves", P = GlovePerk.Keep, V = 0.15 },
                new { Skill = "cooking", N = "Chef's Gloves", P = GlovePerk.Double, V = 0.15 },
                new { Skill = "crafting", N = "Artisan's Gloves", P = GlovePerk.Proficiency, V = 1.0 },
                new { Skill = "fletching", N = "Fletcher's Gloves", P = GlovePerk.Nimble, V = 1.0 },
                new { Skill = "inscription", N = "Scribe's Gloves", P = GlovePerk.Stipend, V = 0.25 },
                new { Skill = "farming", N = "Farmer's Gloves", P = GlovePerk.Regrow, V = 0.25 },
                new { Skill = "cartography", N = "Explorer's Gloves", P = GlovePerk.Pathfinder, V = 0.25 },
                new { Skill = Devotion.SkillId, N = "Acolyte's Gloves", P = GlovePerk.Devout, V = 0.25 },
                new { Skill = "herblore", N = "Herbalist's Gloves", P = GlovePerk.Spare, V = 0.25 },
                new { Skill = Wells.SkillId, N = "Arcanist's Gloves", P = GlovePerk.Wellspring, V = 0.25 },
                new { Skill = "husbandry", N = "Herdsman's Gloves", P = GlovePerk.Calm, V = 0.25 },
                new { Skill = Home.SkillId, N = "Carpenter's Gloves", P = GlovePerk.Proud, V = 0.5 } })
            {
                const long cost = 2000000;
                var it = Item(c, "gloves_" + g.Skill, g.N, ItemCategory.Equipment, (int)(cost / 5));
                it.Equip = new EquipStats { Slot = EquipSlot.Gloves, Level = 1 };
                it.Glove = new GloveDef { SkillId = g.Skill, Perk = g.P, Value = g.V, Cost = cost };
            }
        }

        /// <summary>Cartography's spyglass (HeldTools.cs): one per metal, at the tool tiers' levels, coins and bars, worn
        /// in the weapon slot of the Cartography gear set. Only the worn one counts, so tier n gives n times a tool's
        /// +10% speed, and 3% fewer surveys a tile per tier.</summary>
        static void Spyglasses(GameContent c)
        {
            for (int i = 0; i < ToolTiers.Length; i++)
            {
                var t = ToolTiers[i];
                var it = Item(c, "spyglass_" + t.M, t.N + " Spyglass", ItemCategory.Equipment, (int)(t.Cost / 5));
                it.Equip = new EquipStats { Slot = HeldTools.Slot, SkillId = Cartography.SkillId, Level = t.Lvl };
                it.HeldTool = new HeldToolDef { SkillId = Cartography.SkillId, Material = t.M, Speed = 0.10 * (i + 1), SurveyCut = 0.03 * (i + 1), Cost = t.Cost, Bars = t.Bars };
            }
        }

        /// <summary>Cartography's own upgrades: Signal Flags (points of interest need fewer surveys), the Drafting Table
        /// (Surplus for the Map table) and Fixative Ink (Thrift for it). Speed alone only makes more surveys.</summary>
        static void CartographyShop(GameContent c)
        {
            string id = Cartography.SkillId;
            var flags = c.AddUpgrade(new UpgradeDef
            {
                Id = id + "_flags", Name = "Signal Flags", SkillId = id, Kind = UpgradeKind.Explore, Art = "signal_flags",
                LevelRequired = 20, BaseCost = 8000, CostGrowth = 1.6, MaxLevel = 5, Value = 0.08,
            });
            flags.Description = "Points of interest need " + Format.Percent(flags.Value) + " fewer surveys to explore per level";
            var table = c.AddUpgrade(new UpgradeDef
            {
                Id = id + "_surplus", Name = "Drafting Table", SkillId = id, Kind = UpgradeKind.Surplus, Art = "drafting_table",
                LevelRequired = 25, BaseCost = 6000, CostGrowth = 1.6, MaxLevel = 10, Value = 0.025,
            });
            table.Description = "+" + Format.Percent(table.Value) + " chance per level that a Map table draw makes two";
            var ink = c.AddUpgrade(new UpgradeDef
            {
                Id = id + "_thrift", Name = "Fixative Ink", SkillId = id, Kind = UpgradeKind.Thrift, Art = "fixative_ink",
                LevelRequired = 25, BaseCost = 5000, CostGrowth = 1.6, MaxLevel = 10, Value = 0.02,
            });
            ink.Description = "+" + Format.Percent(ink.Value) + " chance per level to keep a Map table draw's materials";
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
            Career(c, c.Skill(Bait.SkillId), "hunting_blind", "Set snares in the meadow for pigeons, hares and foxes.",
                "Hide in a blind of your own: beavers and deer, and later wolves and bears.", "Lead the hunt: hire trappers and a foreman to work your traps.",
                null, new[] { "Trapper", "Tracker", "Huntmaster" });
            Career(c, c.Skill(Omens.SkillId), "scrying_bowl", "Draw energy from the small wisps, and read the first omens in borrowed bowls.",
                "Read a scrying bowl of your own: the old wisps, and omens of beasts and giants.", "Lead a circle of seers: hire diviners and a foreman to draw energy for you.",
                null, new[] { "Seeker", "Diviner", "Oracle" });
            Career(c, c.Skill("thieving"), "crowbar", "Lift purses in town and pick the locks of small chests.",
                "With a crowbar of your own, break into townhouses and shops, and rob couriers, nobles and bankers.",
                "Run a gang: pull heists, take on the richest marks and hire pickpockets to steal for you.",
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
            Career(c, c.Skill("farming"), "wheelbarrow", "Do chores on other people's farms and grow vegetables in beds of your own.",
                "Farm in earnest, with a barrow to haul the harvest: herb planters for the teas.",
                "Run your own farm: plant fruit trees, and hire farmhands to harvest the plots for you.",
                null, new[] { "Farmhand", "Farmer", "Farm Owner" });
            Career(c, c.Skill("husbandry"), "hay_rack", "Do chores in other people's barns and keep a few hens in a small pen of your own.",
                "Keep a herd, with a hay rack to feed it: a medium pen for goats, sheep and pigs.",
                "Run your own ranch: a large pen for cattle, and hire stablehands to work the barn for you.",
                null, new[] { "Stablehand", "Herder", "Rancher" });
            Career(c, c.Skill(Devotion.SkillId), "altar", "Tend the temple's kindling pyres for the priests.",
                "Raise an altar of your own and burn the great pyres.", "Lead a temple: acolytes keep your pyres burning.",
                null, new[] { "Acolyte", "Priest", "High Priest" });
            Career(c, c.Skill("herblore"), "apothecary_table", "Grind weeds and berries for the village apothecary.",
                "Set up an apothecary table of your own and brew the strong potions.", "Run an apothecary: hire herbalists to keep the cauldrons bubbling.");
            Career(c, c.Skill(Wells.SkillId), ArcanaWorkplace, "Cast the simple spells for the village wise woman.",
                "Study at an arcane lectern of your own: the stronger wells, transmutations and philters.", "Run a circle of your own: hire adepts to keep the spells going.");
            Career(c, c.Skill(Home.SkillId), ConstructionWorkplace, "Knock together stools and shelves in a borrowed yard.",
                "Work at a carpenter's bench of your own: the finer furniture, beds and staircases.",
                "Run a building firm: hire builders to keep the saws going.", null, new[] { "Apprentice", "Carpenter", "Master Builder" });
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
    }
}
