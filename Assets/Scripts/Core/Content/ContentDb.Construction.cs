using System;

namespace Lemrov
{
    // Construction: planks, bricks and panes, then furniture (nails come from Smithing) for the house (Home.cs). Mostly for looks: only the
    // Displays (ribbon boards) do something, holding the ribbons monsters drop.
    public static partial class ContentDb
    {
        sealed class BuildRow
        {
            public string Id, Name;
            public int Level, Count = 1;
            public FurnitureDef Furniture; // null: a material
            public ItemStack[] Inputs;
        }

        static BuildRow Part(string id, string name, int level, int count, params ItemStack[] inputs)
        {
            return new BuildRow { Id = id, Name = name, Level = level, Count = count, Inputs = inputs };
        }

        static BuildRow Piece(string id, string name, int level, FurnitureKind kind, int width, params ItemStack[] inputs)
        {
            return new BuildRow { Id = id, Name = name, Level = level, Furniture = new FurnitureDef { Kind = kind, Width = width }, Inputs = inputs };
        }

        static BuildRow Board(string id, string name, int level, int width, int pegs, params ItemStack[] inputs)
        {
            var r = Piece(id, name, level, FurnitureKind.Wall, width, inputs);
            r.Furniture.Pegs = pegs;
            return r;
        }

        static BuildRow Door(string id, string name, int level, string opens, params ItemStack[] inputs)
        {
            var r = Piece(id, name, level, FurnitureKind.Door, 2, inputs);
            r.Furniture.Opens = opens;
            r.Furniture.Lies = id == "trapdoor";
            return r;
        }

        /// <summary>Construction's recipes in level order: materials (planks, bricks, panes) and furniture.</summary>
        static readonly BuildRow[] BuildRows =
        {
            Part("plank", "Plank", 1, 1, S("log_normal", 1)),
            Piece("wooden_stool", "Wooden Stool", 1, FurnitureKind.Floor, 1, S("plank", 3)),
            Piece("crate", "Crate", 3, FurnitureKind.Floor, 1, S("plank", 4)),
            Piece("wall_shelf", "Wall Shelf", 6, FurnitureKind.Wall, 1, S("plank", 3), S("nails_copper", 2)),
            Piece("plain_table", "Plain Table", 8, FurnitureKind.Floor, 2, S("plank", 6), S("nails_copper", 4)),
            Part("plank_oak", "Oak Plank", 10, 1, S("log_oak", 1)),
            Part("brick", "Brick", 12, 1, S("clay", 2)),
            Piece("oak_chair", "Oak Chair", 13, FurnitureKind.Floor, 1, S("plank_oak", 4), S("nails_bronze", 3)),
            Piece("oak_bookshelf", "Oak Bookshelf", 14, FurnitureKind.Floor, 2, S("plank_oak", 8), S("nails_bronze", 4)),
            Door("oak_door", "Oak Door", 16, Home.Workshop, S("plank_oak", 8), S("nails_bronze", 6)),
            Piece("stone_hearth", "Stone Hearth", 20, FurnitureKind.Floor, 2, S("brick", 12), S("nails_iron", 2)),
            Part("window_pane", "Window Pane", 22, 1, S("molten_glass", 1)),
            Piece("red_rug", "Red Rug", 23, FurnitureKind.Rug, 3, S("cloth", 6), S("thread", 4)),
            Board("ribbon_board", "Ribbon Board", 25, 2, 3, S("plank_oak", 6), S("cloth", 4), S("nails_iron", 3)),
            Piece("window", "Window", 26, FurnitureKind.Wall, 2, S("plank_oak", 4), S("window_pane", 2)),
            Piece("potted_fern", "Potted Fern", 28, FurnitureKind.Floor, 1, S("brick", 1), S("weeds", 4)),
            Part("plank_willow", "Willow Plank", 30, 1, S("log_willow", 1)),
            Door("trapdoor", "Trapdoor", 30, Home.Cellar, S("plank_willow", 10), S("nails_iron", 6)),
            Piece("hill_painting", "Hill Painting", 33, FurnitureKind.Wall, 2, S("plank_willow", 3), S("cloth", 2)),
            Piece("willow_chest", "Willow Chest", 36, FurnitureKind.Floor, 1, S("plank_willow", 8), S("nails_iron", 4)),
            Piece("armchair", "Armchair", 40, FurnitureKind.Floor, 1, S("plank_willow", 6), S("cloth", 4), S("nails_steel", 2)),
            Part("plank_maple", "Maple Plank", 45, 1, S("log_maple", 1)),
            Piece("four_poster_bed", "Four-Poster Bed", 46, FurnitureKind.Floor, 3, S("plank_maple", 14), S("cloth", 8), S("nails_steel", 6)),
            Door("staircase", "Staircase", 50, Home.Upstairs, S("plank_maple", 16), S("nails_steel", 8)),
            Piece("grand_bookcase", "Grand Bookcase", 55, FurnitureKind.Floor, 3, S("plank_maple", 12), S("nails_steel", 6)),
            Part("plank_yew", "Yew Plank", 60, 1, S("log_yew", 1)),
            Board("grand_ribbon_board", "Grand Ribbon Board", 60, 3, 6, S("plank_yew", 8), S("cloth", 6), S("bar_gold", 2)),
            Piece("chandelier", "Chandelier", 65, FurnitureKind.Wall, 2, S("bar_gold", 3), S("window_pane", 4)),
            Piece("armour_stand", "Armour Stand", 70, FurnitureKind.Floor, 1, S("bar_steel", 6), S("plank_yew", 4)),
            Part("plank_ironwood", "Ironwood Plank", 75, 1, S("log_ironwood", 1)),
            Piece("great_hearth", "Great Hearth", 76, FurnitureKind.Floor, 3, S("brick", 40), S("nails_steel", 10)),
            Piece("ironwood_throne", "Ironwood Throne", 80, FurnitureKind.Floor, 1, S("plank_ironwood", 10), S("cloth", 6)),
            Part("plank_elderwood", "Elderwood Plank", 90, 1, S("log_elderwood", 1)),
            Piece("elder_wardrobe", "Elder Wardrobe", 92, FurnitureKind.Floor, 2, S("plank_elderwood", 14), S("nails_steel", 8)),
            Piece("golden_statue", "Golden Statue", 99, FurnitureKind.Floor, 1, S("bar_gold", 12)),
        };

        public const string ConstructionWorkplace = "carpenters_bench";
        /// <summary>Cartography level of the Abandoned Shack, where Construction is learned (Shack.cs).</summary>
        public const int ShackLevel = 5;

        /// <summary>XP per second of a Construction recipe at this level (Herblore's pace).</summary>
        static double BuildXpPerSecond(int level) { return (8 + level * 1.2) / (3 + level / 25.0); }

        static void ConstructionSkill(GameContent c)
        {
            // The Practitioner's workplace (Careers): Crafting builds it.
            Recipe(c.Skill("crafting"), "craft_" + ConstructionWorkplace, Item(c, ConstructionWorkplace, "Carpenter's Bench", ItemCategory.Misc, 200).Name, 20, 10.0, 90,
                ConstructionWorkplace, new ItemStack("log_oak", 30), new ItemStack("thread", 8)).Group = "Rank Items";

            var con = Skill(c, Home.SkillId, "Construction", SkillKind.Processing, "#c2804a", "#8f5424", "build", "build ", "build");
            con.HowTo = "Learn it by exploring the Abandoned Shack on the Cartography map (Cartography " + ShackLevel + ", in the fields north-west of camp): it becomes your house. "
                + "Its first four recipes repair the shack, once each and in order (floor, walls, roof, door); furniture opens when it's fixed up. "
                + "Saw logs into planks, and turn clay into bricks and glass into panes. Then build furniture with them, and with nails from Smithing. "
                + "Open your house from Home in the skill bar (Activity): press Furnish, pick a piece in the side window and click a spot on the wall or floor of a room (or drag it there), and place a door to open the next room "
                + "(Oak Door: the Workshop; Trapdoor: the Cellar; Staircase: Upstairs). Placing is free, and pieces go back to the bank when you take them down. "
                + "Most furniture is for looks. A Ribbon Board (3 pegs) or Grand Ribbon Board (6 pegs) holds ribbons: every monster drops its own ribbon now and then "
                + "(1 in " + Math.Round(1 / GameRules.RibbonChance) + " kills, one each), and while it hangs at home you deal "
                + Util.Format.Percent(GameRules.RibbonDamage) + " more damage to that monster.";
            // The Abandoned Shack's repairs (Shack.cs): one-time recipes, done in order, before any furniture.
            var repairs = new[]
            {
                new { Name = "Mend the floor", Level = 1, Seconds = 4.0, Xp = 40.0, In = new[] { S("plank", 6) } },
                new { Name = "Patch the walls", Level = 3, Seconds = 5.0, Xp = 60.0, In = new[] { S("plank", 10) } },
                new { Name = "Fix the roof", Level = 6, Seconds = 6.0, Xp = 90.0, In = new[] { S("plank", 8), S("nails_bronze", 15) } },
                new { Name = "Hang a new door", Level = 9, Seconds = 6.0, Xp = 120.0, In = new[] { S("plank", 12), S("nails_bronze", 6) } },
            };
            for (int i = 0; i < repairs.Length; i++)
            {
                var r = repairs[i];
                var n = con.AddNode(new NodeDef { Id = Shack.RepairIds[i], Name = r.Name, LevelRequired = r.Level, ActionSeconds = r.Seconds, Xp = r.Xp, Group = "Repairs", Repair = i + 1 });
                n.Inputs.AddRange(r.In);
            }
            foreach (var r in BuildRows)
            {
                int value = 0;
                foreach (var i in r.Inputs) value += (int)(c.Item(i.ItemId).SellValue * i.Count);
                value = Math.Max(1, (int)Math.Round(value * 1.25 / r.Count) + 1);
                var it = Item(c, r.Id, r.Name, r.Furniture != null ? ItemCategory.Misc : ItemCategory.Resource, value);
                it.Furniture = r.Furniture;
                int total = 0;
                foreach (var i in r.Inputs) total += (int)i.Count;
                double seconds = r.Furniture == null ? 2.4 : Math.Min(12, 2.5 + total * 0.25);
                var n = Recipe(con, "build_" + r.Id, r.Name, r.Level, seconds, Math.Round(BuildXpPerSecond(r.Level) * seconds, 1), r.Id, r.Inputs);
                if (r.Count > 1) n.Outputs[0] = new Drop(r.Id, r.Count, r.Count);
                n.Group = r.Furniture == null ? "Materials" : r.Furniture.Opens != null ? "Doors" : r.Furniture.Pegs > 0 ? "Displays"
                    : r.Furniture.Kind == FurnitureKind.Wall ? "Wall" : "Furniture";
            }
        }

        /// <summary>How each recipe is worked in Construction's yard (NodeDef.SceneVerb; Tools/ArtGen art/build_bench.py kind() says the
        /// same): a log sawn, clay or earth filled in, glass rolled, a hearth laid, colour painted on, else joined with a hammer.</summary>
        static string BuildVerb(NodeDef n)
        {
            string i = n.Repair > 0 ? n.Id : n.Id.Substring("build_".Length);
            if (i.StartsWith("plank", StringComparison.Ordinal)) return "build_saw";
            if (i == "brick" || i == "potted_fern") return "build_mould";
            if (i == "window_pane") return "build_glass";
            if (i.EndsWith("_hearth", StringComparison.Ordinal)) return "build_lay";
            if (i == "hill_painting" || i == "golden_statue" || i == "red_rug") return "build_paint";
            return "build_join";
        }

        /// <summary>Every monster's ribbon: a rare, one-of-a-kind drop that is hung on a Display at home (Home.RibbonBonus).
        /// Runs after the monsters are added.</summary>
        static void Ribbons(GameContent c)
        {
            foreach (var m in c.MonsterList)
            {
                var it = Item(c, Home.RibbonId(m.Id), m.Name + " Ribbon", ItemCategory.Misc, 50 + 5 * Math.Max(1, m.CombatLevel));
                it.Unique = true;
                it.RibbonOf = m.Id;
                it.Description = "Hang it at home for more damage against the " + m.Name + ".";
                m.Drops.Add(new Drop(it.Id, 1, 1, GameRules.RibbonChance));
            }
        }
    }
}
