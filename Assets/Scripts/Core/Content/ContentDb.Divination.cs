using System;

namespace Lemrov
{
    // Divination: energy drawn from wisps, and the omens it charges (mockups/divination/README.md). Rules in Omens.cs and Game.Omens.cs.
    public static partial class ContentDb
    {
        /// <summary>The four energies. Items first: monsters drop some too.</summary>
        static void Energies(GameContent c)
        {
            Item(c, Surge.Vital, "Vital Energy", ItemCategory.Resource, 3);
            Item(c, Surge.Ember, "Ember Energy", ItemCategory.Resource, 5);
            Item(c, Surge.Shade, "Shade Energy", ItemCategory.Resource, 7);
            Item(c, Surge.Astral, "Astral Energy", ItemCategory.Resource, 30);
        }

        /// <summary>
        /// Divination: a wand draws energy out of wisps into a jar, one wisp a node, filed by its energy. One energy surges at a
        /// time (<see cref="Surge"/>). XP an hour follows Hunter's level for level; a reading pays about 15% more than wisps of its level.
        /// </summary>
        static void DivinationSkill(GameContent c)
        {
            var div = Skill(c, Omens.SkillId, "Divination", SkillKind.Gathering, "#4fb3ae", "#1f7a76", "draw", "draw energy from the ", "wisp");
            div.HowTo = "Draw energy out of wisps: vital, ember, shade and, from level 80, astral. One energy surges at a time and gives " + Util.Format.Percent(GameRules.SurgeBonus)
                + " more, then the next takes its turn, every " + (int)(GameRules.SurgeSeconds / 3600) + " hours. Tick \"Follow the surge\" and you move to your best wisp of it by yourself, away too. "
                + "Some monsters drop energy as well, and " + Util.Format.Percent(GameRules.SiphonBonus) + " more of it if you beat them with a staff. "
                + "Energy charges omens: read one until its readings are done and it waits, then comes true the next time you do what it is about. "
                + Omens.MaxWaiting + " can wait at once, one of each. Hold one to keep it for later.";

            Wisp(div, "Vital", "wisp_dew", "Dew Wisp", 1, 6, 17, 1, 1);
            Wisp(div, "Ember", "wisp_cinder", "Cinder Wisp", 8, 6.5, 24, 1, 1);
            Wisp(div, "Shade", "wisp_gloom", "Gloom Wisp", 16, 7, 32, 1, 1);
            Wisp(div, "Vital", "wisp_fern", "Fern Wisp", 25, 8, 42, 1, 2);
            Wisp(div, "Ember", "wisp_vent", "Vent Wisp", 34, 9, 53, 1, 2);
            Wisp(div, "Shade", "wisp_grave", "Grave Wisp", 43, 10, 67, 2, 2);
            Wisp(div, "Vital", "wisp_heartwood", "Heartwood Wisp", 54, 11, 83, 2, 4);
            Wisp(div, "Ember", "wisp_magma", "Magma Wisp", 62, 12, 95, 3, 4);
            Wisp(div, "Shade", "wisp_veil", "Veil Wisp", 70, 13, 107, 3, 5);
            Wisp(div, "Astral", "wisp_rift", "Rift Wisp", 80, 15, 131, 1, 2);
            Wisp(div, "Astral", "wisp_star", "Star Wisp", 90, 16, 149, 2, 3);
            Wisp(div, "Astral", "wisp_first_light", "First Light", 99, 18, 181, 3, 5);

            Omen(div, "omen_plenty", "Omen of Plenty", 10, 36, new OmenDef { Kind = OmenKind.Plenty, Readings = 40, Power = 2,
                Waits = "your next harvest", Does = "Your next farm harvest gives double" }, new ItemStack(Surge.Vital, 3));
            Omen(div, "omen_vein", "Omen of the Vein", 22, 46, new OmenDef { Kind = OmenKind.Vein, Readings = 50, Power = 10,
                Waits = "your next gem", Does = "The next gem you mine is ten gems" }, new ItemStack(Surge.Ember, 3));
            Omen(div, "omen_unseen", "Omen of the Unseen", 36, 55, new OmenDef { Kind = OmenKind.Unseen, Readings = 60, Uses = 50, UsesWord = "thefts",
                Waits = "your next theft", Does = "You can't be caught for your next 50 thefts" }, new ItemStack(Surge.Shade, 4));
            Omen(div, "omen_beast", "Omen of the Beast", 50, 66, new OmenDef { Kind = OmenKind.Beast, Readings = 70, Uses = 100, UsesWord = "catches", Power = 5,
                Waits = "your next catch", Does = "Your next 100 catches are 5 times as likely to bring a rare find" }, new ItemStack(Surge.Vital, 2), new ItemStack(Surge.Shade, 2));
            Omen(div, "omen_ill", "Ill Omen", 65, 74, new OmenDef { Kind = OmenKind.Giant, Readings = 80, Power = 50, Health = 5,
                Waits = "your next monster", Does = "The next monster is a giant: 5 times the health, 50 times the loot" }, new ItemStack(Surge.Ember, 3), new ItemStack(Surge.Shade, 3));
            Omen(div, "omen_star", "Omen of the Star", 85, 83, new OmenDef { Kind = OmenKind.Star, Readings = 100, Power = 2,
                Waits = "your next dungeon chest", Does = "Your next dungeon chest opens twice" }, new ItemStack(Surge.Astral, 3));
        }

        static void Wisp(SkillDef div, string group, string id, string name, int level, double seconds, double xp, int min, int max)
        {
            var n = div.AddNode(new NodeDef { Id = id, Name = name, LevelRequired = level, ActionSeconds = seconds, Xp = xp, Group = group });
            n.Outputs.Add(new Drop("energy_" + group.ToLowerInvariant(), min, max));
        }

        /// <summary>One omen: every action is a reading of 8 seconds.</summary>
        static void Omen(SkillDef div, string id, string name, int level, double xp, OmenDef omen, params ItemStack[] uses)
        {
            var n = div.AddNode(new NodeDef { Id = id, Name = name, LevelRequired = level, ActionSeconds = 8, Xp = xp, Group = Omens.Group, SceneVerb = "read", Omen = omen });
            n.Inputs.AddRange(uses);
        }

        /// <summary>Crafting's Scrying Bowl: what a Seeker becomes a Diviner with (Careers).</summary>
        static void ScryingBowl(GameContent c, SkillDef crafting)
        {
            var bowl = Item(c, "scrying_bowl", "Scrying Bowl", ItemCategory.Misc, 180);
            Recipe(crafting, "craft_scrying_bowl", bowl.Name, 19, 10.0, 84, bowl.Id, new ItemStack("log_oak", 20), new ItemStack("bar_silver", 6)).Group = "Rank Items";
        }
    }
}
