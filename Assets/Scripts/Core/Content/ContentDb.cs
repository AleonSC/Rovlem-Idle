using System;
using System.Collections.Generic;
using Rovlem.Util;

namespace Rovlem
{
    /// <summary>Starter content: enough of each skill kind to exercise every system. Placeholder numbers.</summary>
    public static partial class ContentDb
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

            // In order: each part uses what the ones before it added.
            var gearRecipes = Items(c);
            GatheringSkills(c);
            ProcessingSkills(c, gearRecipes);
            Combat(c);
            PetsAndShop(c);

            // ---- Quests (after areas and skills: bosses live in an area, quest nodes in a skill) ----
            QuestContent(c);

            // Last, so every skill, monster, pet and quest above gets its achievements.
            Achievements.AddDefaults(c);

            Descriptions.Apply(c);
            return c;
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
