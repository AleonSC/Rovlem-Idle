namespace Lemrov
{
    // Arcana: non-combat magic (Sorcery is the fighting kind). Wells fill a store another skill drinks from while it
    // works (Wells.cs, Game.Wells.cs); Alchemy transmutes one material into another.
    public static partial class ContentDb
    {
        public const string ArcanaWorkplace = "arcane_lectern";

        sealed class WellRow
        {
            public string Id, Name;
            public int Level;
            public double Seconds, Xp;
            public WellDef Well;
            public ItemStack[] Inputs;
        }

        static WellRow WellOf(string id, string name, int level, double seconds, double xp, string store, string storeName, string skill,
            WellHelp helps, double bonus, double harvest, double perCast, double cap, params ItemStack[] inputs)
        {
            return new WellRow
            {
                Id = id, Name = name, Level = level, Seconds = seconds, Xp = xp, Inputs = inputs,
                Well = new WellDef { Store = store, StoreName = storeName, SkillId = skill, Helps = helps, Bonus = bonus, Harvest = harvest, PerCast = perCast, Cap = cap },
            };
        }

        /// <summary>Arcana's wells in level order: each cast adds PerCast to its store (up to Cap).</summary>
        static readonly WellRow[] WellRows =
        {
            WellOf("cast_hydrate_plots", "Hydrate Plots", 1, 3.0, 8, "water", "Water store", "farming", WellHelp.Plots, 0.20, 0.10, 20, 6000, S("glyph_water", 1)),
            WellOf("cast_kindle_forge", "Kindle the Forge", 12, 3.5, 17, "heat", "Forge heat", "smithing", WellHelp.Actions, 0.10, 0, 10, 3000, S("glyph_fire", 1), S("coal", 1)),
            WellOf("cast_quicken_roots", "Quicken Roots", 22, 4.0, 28, "growth", "Growth store", "farming", WellHelp.Trees, 0.15, 0, 8, 2000, S("glyph_mud", 1)),
            WellOf("cast_fair_winds", "Fair Winds", 30, 4.2, 37, "wind", "Wind store", "sailing", WellHelp.Actions, 0.15, 0, 5, 1500, S("glyph_air", 2)),
            WellOf("cast_scrying", "Scrying", 45, 5.0, 60, "sight", "Sight store", "cartography", WellHelp.Surveys, 0.15, 0, 6, 1200, S("glyph_storm", 1)),
        };

        static void ArcanaSkill(GameContent c)
        {
            // The Practitioner's workplace (Careers): Crafting builds it.
            Recipe(c.Skill("crafting"), "craft_" + ArcanaWorkplace, Item(c, ArcanaWorkplace, "Arcane Lectern", ItemCategory.Misc, 210).Name, 22, 10.0, 95,
                ArcanaWorkplace, new ItemStack("log_oak", 20), new ItemStack("glyph_earth", 10)).Group = "Rank Items";

            var arc = Skill(c, Wells.SkillId, "Arcana", SkillKind.Processing, "#a98be8", "#7354bd", "cast", "cast ", "cast");
            arc.HowTo = "Cast spells with glyphs from Inscription. Wells fill a store for another skill, which drinks from it while it works, "
                + "offline too: Hydrate Plots waters your farm (each growing plot drinks 1 water a minute; watered crops grow faster and give more), "
                + "Kindle the Forge heats Smithing, Quicken Roots helps herbs and trees, Fair Winds fills your sails and Scrying guides your surveys "
                + "(1 a Smithing, Sailing or survey action). A full store can't take another cast. "
                + "Alchemy: pick a recipe for the circle and it transmutes one material into another until you run out.";
            foreach (var r in WellRows)
            {
                var n = arc.AddNode(new NodeDef { Id = r.Id, Name = r.Name, LevelRequired = r.Level, ActionSeconds = r.Seconds, Xp = r.Xp, Group = "Wells" });
                n.Inputs.AddRange(r.Inputs);
                n.Well = r.Well;
            }
            Transmute(arc, "transmute_copper_tin", "Copper to Tin", 20, 4.0, 26, "ore_tin", 1, S("ore_copper", 3), S("glyph_earth", 1));
            Transmute(arc, "transmute_sand_glass", "Sand to Glass", 22, 4.2, 30, "molten_glass", 1, S("sand", 2), S("glyph_fire", 1));
            Transmute(arc, "transmute_logs_coal", "Logs to Coal", 25, 4.5, 35, "coal", 2, S("log_normal", 3), S("glyph_fire", 1));
            Transmute(arc, "transmute_bones_compost", "Bones to Compost", 28, 4.8, 40, "compost", 2, S("bones", 2), S("glyph_mud", 1));
            Transmute(arc, "transmute_iron_silver", "Iron to Silver", 40, 6.0, 66, "ore_silver", 1, S("ore_iron", 4), S("glyph_steam", 1));
            Transmute(arc, "transmute_silver_gold", "Silver to Gold", 55, 7.5, 107, "ore_gold", 1, S("ore_silver", 3), S("glyph_magma", 1));
        }

        static void Transmute(SkillDef s, string id, string name, int level, double seconds, double xp, string output, int count, params ItemStack[] inputs)
        {
            var n = Recipe(s, id, name, level, seconds, xp, output, inputs);
            n.Outputs[0] = new Drop(output, count, count, 1);
            n.Group = "Alchemy";
        }
    }
}
