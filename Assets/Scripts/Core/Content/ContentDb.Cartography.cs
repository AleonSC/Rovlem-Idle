using System.Collections.Generic;

namespace Lemrov
{
    public static partial class ContentDb
    {
        /// <summary>
        /// What ties Cartography to the other skills, after every skill exists (ContentDb.CreateDefault).
        /// In: Inscription writes parchment from bark; Cartography's Map table draws it with glyphs into maps.
        /// Out: treasure maps (opened from the bank), sea charts (Sailing's voyages use one for a second cargo roll,
        /// NodeDef.Supply) and scouting reports (a kill uses one for a second drop roll, CombatAction). Six
        /// map tiles hide a richer node of another skill (NodeDef.HiddenTile).
        /// </summary>
        static void CartographyLinks(GameContent c)
        {
            // ---- Parchment: Inscription, from any bark (Inscription Bark makes twice as much) ----
            Item(c, "parchment", "Parchment", ItemCategory.Resource, 3);
            var parchment = Recipe(c.Skill("inscription"), "inscribe_parchment", "Parchment", 10, 2.5, 9, "parchment", new ItemStack(Barks[0].ItemId, 1));
            parchment.Outputs[0] = new Drop("parchment", 2, 2);
            parchment.Materials.AddRange(Barks);
            parchment.Group = "Parchment";

            // ---- Map table: Cartography draws maps from parchment and glyph ink ----
            var carto = c.Skill(Cartography.SkillId);
            // Other skills' finds stay under 75% of their rate at Cartography 25, drawing maps nonstop (ContainerSideRates).
            Item(c, "treasure_map", "Treasure Map", ItemCategory.Misc, 15).Contents = new List<Drop> {
                Coins(11, 41), new Drop("ore_gold", 1, 2, 0.175), new Drop("amethyst", 1, 1, 0.06), new Drop("sapphire", 1, 1, 0.02),
                new Drop("emerald", 1, 1, 0.01), new Drop("ruby", 1, 1, 0.004), new Drop("diamond", 1, 1, 0.001),
                new Drop("bird_nest", 1, 1, 0.0138), new Drop("apple_sapling", 1, 1, 0.01) };
            Item(c, ItemIds.ScoutingReport, "Scouting Report", ItemCategory.Misc, 7);
            Item(c, "sea_chart", "Sea Chart", ItemCategory.Misc, 19);
            Recipe(carto, "draw_treasure_map", "Treasure Map", 25, 10.0, 30, "treasure_map",
                new ItemStack("parchment", 2), new ItemStack("glyph_earth", 1)).Group = "Map table";
            var report = Recipe(carto, "draw_scouting_report", "Scouting Report", 30, 6.0, 26, ItemIds.ScoutingReport,
                new ItemStack("parchment", 1), new ItemStack("glyph_air", 2));
            report.Outputs[0] = new Drop(ItemIds.ScoutingReport, 2, 2);
            report.Group = "Map table";
            Recipe(carto, "draw_sea_chart", "Sea Chart", 40, 7.0, 34, "sea_chart",
                new ItemStack("parchment", 2), new ItemStack("glyph_water", 2)).Group = "Map table";
            // Your own boat's voyages (Skipper and Captain) carry a sea chart when you have one; a shiphand's don't.
            foreach (var n in c.Skill("sailing").Nodes)
                if (n.Rank > 0 && n.Survey == null) n.Supply = "sea_chart";

            // ---- Hidden nodes: charting one tile (column, row on Homeland) turns up a richer node in another skill ----
            var mining = c.Skill("mining");
            var wc = c.Skill("woodcutting");
            var seam = Hide(c, Node(mining, "rock_copper_seam", "Copper Hills Seam", 15, 4.0, 15, "ore_copper"), 6, 7, "Charted Land");
            seam.Outputs[0] = new Drop("ore_copper", 2, 2);
            seam.Outputs.Add(new Drop("ore_tin", 2, 2));
            var royal = Hide(c, Node(wc, "tree_royal_oak", "Royal Oak", 25, 5.0, 24, "log_oak"), 13, 8, "Charted Land");
            royal.Outputs[0] = new Drop("log_oak", 2, 3);
            royal.Outputs.Add(new Drop("bird_nest", 1, 1, 0.0069));
            royal.Outputs.Add(new Drop("bark_basic", 1, 1, BasicBarkChance));
            var herbs = Hide(c, Node(c.Skill("foraging"), "marsh_herb_beds", "Marsh Herb Beds", 30, 6.75, 38, "mint"), 2, 8, "Charted Land");
            herbs.Outputs[0] = new Drop("mint", 1, 1);
            herbs.Outputs.Add(new Drop("sage", 1, 1, 0.04)); // under Farming's sage planters (FarmingSideRates)
            herbs.Outputs.Add(new Drop("mint_seed", 1, 1, 0.05));
            var deeps = Hide(c, Node(c.Skill("fishing"), "spot_mirror_deeps", "Mirror Lake Deeps", 48, 6.75, 40, "raw_pike"), 9, 6, "Lake");
            deeps.Outputs.Add(new Drop("raw_glimmerfin", 1, 1, 0.10));
            var yew = Hide(c, Node(wc, "tree_old_growth_yew", "Old-Growth Yew", 65, 7.0, 54, "log_yew"), 4, 3, "Charted Land");
            yew.Outputs[0] = new Drop("log_yew", 1, 2);
            yew.Outputs.Add(new Drop("bird_nest", 1, 1, 0.0104));
            yew.Outputs.Add(new Drop("bark_silver", 1, 1, 0.05));
            yew.Outputs.Add(new Drop("bark_basic", 1, 1, BasicBarkChance));
            var star = Hide(c, Node(mining, "rock_starfall_seam", "Starfall Seam", 75, 7.5, 52.5, "ore_starsteel"), 7, 2, "Charted Land");
            star.Outputs[0] = new Drop("ore_starsteel", 1, 2);
            star.Outputs.Add(new Drop("diamond", 1, 1, 0.01));
            herbs.Forage = new ForageDef { JunkItemId = "weeds", JunkChance = 0.45 };

            // Five more, each with a twist of its own; two lie past Homeland.
            var hive = Hide(c, Node(c.Skill("foraging"), "wild_hive", "Wild Hive", 22, 6.5, 33, "honeycomb"), 18, 5, "Charted Land");
            hive.Settles = true; // the bees calm down while you stay (Settling.cs)
            hive.Forage = new ForageDef { JunkItemId = "weeds", JunkChance = 0.40 };
            var thieving = c.Skill("thieving");
            // Nobody guards it, so nobody catches you: about half what a guarded strongbox pays, and no lockpick.
            var stash = Hide(c, Job(thieving, TheftKind.BreakIn, "breakin_smugglers_stash", "Smuggler's Stash", 45, 4.5, 26, 0, 0, 0, Coins(8, 20),
                new Drop("cloth", 1, 2, 0.15), new Drop("sapphire", 1, 1, 0.02)), 1, 12, TheftDef.Group(TheftKind.BreakIn));
            stash.Theft.Unguarded = true;
            stash.Theft.Perception = 0;
            var cove = HideAt(c, Node(wc, "tree_driftwood_cove", "Driftwood Cove", 62, 6.5, 47, "log_normal"), WorldMap.Tile(25, 39), "Charted Land");
            cove.Outputs[0] = Drop.Random(null, 1, 2, 1, "log_normal", "log_oak", "log_willow", "log_maple", "log_yew");
            cove.Outputs.Add(new Drop("bark_basic", 1, 1, BasicBarkChance));
            var geode = HideAt(c, Node(mining, "rock_crystal_geode", "Crystal Geode", 62, 8.0, 44, "amethyst"), WorldMap.Tile(9, 23), "Charted Land");
            geode.Outputs[0] = Drop.Random(null, 1, 1, 1, "amethyst", "sapphire", "emerald", "ruby", "diamond");
            // Caught is a full minute's stun, four times the Royal Treasury's.
            var hoard = HideAt(c, Job(thieving, TheftKind.Heist, "heist_dragons_hoard", "The Dragon's Hoard", 88, 50.0, 640, 70, 310, 60, Coins(1500, 2800),
                new Drop("ruby", 1, 2, 0.30), new Drop("diamond", 1, 1, 0.30), new Drop("bar_starsteel", 2, 4, 0.04)), WorldMap.Tile(43, 4), TheftDef.Group(TheftKind.Heist));
            hoard.Rank = Ranks.Master;

            // In level order with the rest of each skill's nodes; level 40+ needs a practitioner like every other node.
            foreach (var n in new[] { parchment, carto.Node("draw_treasure_map"), report, carto.Node("draw_sea_chart"), seam, royal, herbs, deeps, yew, star,
                hive, stash, cove, geode, hoard })
            {
                var list = c.Skill(n.SkillId).Nodes;
                list.Remove(n);
                int at = list.FindIndex(o => o.LevelRequired > n.LevelRequired);
                list.Insert(at < 0 ? list.Count : at, n);
                if (n.Rank == 0 && n.LevelRequired >= Ranks.PractitionerLevel) n.Rank = Ranks.Practitioner;
            }
            WorldEdgeContent(c, carto, c.Skill(Cartography.SeaSkillId));
        }

        /// <summary>
        /// The edge of the world (WorldEdge, mockups/edge-of-world): the ice wall round the map (Cartography, tried from the
        /// map) and the firmament past The Crack (a Sailing Captain voyage). Never charted: XP like a node of their level,
        /// a few coins, a remark each try; the first try gives the item, which also turns up now and then after.
        /// </summary>
        static void WorldEdgeContent(GameContent c, SkillDef carto, SkillDef sailing)
        {
            Item(c, WorldEdge.WallItem, "Suspiciously Flat Pebble", ItemCategory.Misc, 1);
            Item(c, WorldEdge.SkyItem, "Chip of Firmament", ItemCategory.Misc, 250);
            var wall = carto.AddNode(new NodeDef { Id = WorldEdge.WallNodeId, Name = "The Ice Wall", LevelRequired = 70, ActionSeconds = 8.0, Xp = 64,
                Edge = EdgeSite.Wall, Group = "The Edge", Rank = Ranks.Practitioner });
            wall.Outputs.Add(Coins(10, 18));
            wall.Outputs.Add(new Drop(WorldEdge.WallItem, 1, 1, 0.005));
            var capt = sailing.Ranks[Ranks.Master];
            var sky = sailing.AddNode(new NodeDef { Id = WorldEdge.SkyNodeId, Name = "The Firmament", LevelRequired = 60, ActionSeconds = 8.0, Xp = 60,
                Edge = EdgeSite.Sky, Group = capt.Name, Rank = capt.Index, SceneVerb = "ship" });
            sky.Outputs.Add(Coins(8, 18));
            sky.Outputs.Add(new Drop(WorldEdge.SkyItem, 1, 1, 0.005));
            // In level order among the Captain voyages.
            var list = sailing.Nodes;
            list.Remove(sky);
            int at = list.FindIndex(o => o.Rank == capt.Index && o.LevelRequired > sky.LevelRequired);
            list.Insert(at < 0 ? list.Count : at, sky);
        }

        /// <summary>Hides a node on one Homeland tile: nothing shows it until that tile is charted (Cartography.Known).</summary>
        static NodeDef Hide(GameContent c, NodeDef n, int col, int row, string group) { return HideAt(c, n, WorldMap.Home(col, row), group); }

        /// <summary>As <see cref="Hide"/>, on any tile of the world map (WorldMap.Tile).</summary>
        static NodeDef HideAt(GameContent c, NodeDef n, int tile, string group)
        {
            n.HiddenTile = tile;
            n.Group = group;
            c.HiddenNodes.Add(n);
            return n;
        }
    }
}
