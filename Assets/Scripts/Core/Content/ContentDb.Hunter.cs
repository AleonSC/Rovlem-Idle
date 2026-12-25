using System;
using System.Collections.Generic;

namespace Lemrov
{
    // Hunter: beasts caught in traps, their bait, and what their horn, fur, fangs and musk make (mockups/hunter/README.md).
    public static partial class ContentDb
    {
        /// <summary>Hunter's own materials. Items first: Crafting, Fletching, Devotion and Herblore take them.</summary>
        static void HunterMaterials(GameContent c)
        {
            // The one hide only Hunter's gear takes; the others are Archery's tiers (LeatherTiers), one beast each.
            Item(c, "hide_fox", "Fox Pelt", ItemCategory.Resource, 10);
            Item(c, "horn", "Horn", ItemCategory.Resource, 20);
            Item(c, "fur", "Fur", ItemCategory.Resource, 14);
            Item(c, "fang", "Fang", ItemCategory.Resource, 40);
            Item(c, "musk", "Musk", ItemCategory.Resource, 45);
            // The rare finds (NodeDef.RareFind): one beast each, one piece of gear each: a cape, boots, gloves or a set's body.
            Item(c, "crowned_antler", "Crowned Antler", ItemCategory.Resource, 1200);
            Item(c, "dire_pelt", "Dire Pelt", ItemCategory.Resource, 1500);
            Item(c, "great_claw", "Great Claw", ItemCategory.Resource, 1800);
            Item(c, "ghost_pelt", "Ghost Pelt", ItemCategory.Resource, 2000);
            Item(c, "sabre_tooth", "Sabre Tooth", ItemCategory.Resource, 3500);
            Item(c, "moonlit_antler", "Moonlit Antler", ItemCategory.Resource, 5000);
        }

        /// <summary>
        /// Hunter: one beast per node, caught in a trap every 5-44s: slower than other gathering, but every catch gives
        /// something good. Filed by the land it lives on (NodeDef.Group). Each beast likes one bait (NodeDef.Bait), off
        /// until the player ticks it (Bait.cs). Every leather tier has a beast (LeatherTiers), and its hide comes 2 to 4 times
        /// as fast as from the monster that drops it.
        /// </summary>
        static void HunterSkill(GameContent c)
        {
            var hunter = Skill(c, Bait.SkillId, "Hunter", SkillKind.Gathering, "#5a8f72", "#2f6b4a", "hunt", "hunt the ", "trap");
            hunter.HowTo = "Set traps and wait for a beast: hides for leather, horn for bows and staves, fur for cloth, fangs for barbed arrows, and musk that stands in for herbs. "
                + "The bigger beasts also have a rare find, for the best capes, boots, gloves and armour Crafting makes from a hunter's catch. "
                + "Every beast likes one bait. Tick the box on its card and catches take " + Util.Format.Percent(GameRules.BaitCut) + " less time while you have some; one bait lasts "
                + GameRules.BaitCatches + " catches. Bait is off until you tick it, and your trappers don't use it.";

            Beast(hunter, "Meadow", "beast_pigeon", "Wood Pigeon", 1, 5.5, 15.3, "weeds", new Drop("feather", 2, 3));
            Beast(hunter, "Meadow", "beast_hare", "Wild Hare", 6, 14.5, 51.6, "cabbage", new Drop("hide_leather"), new Drop("raw_rabbit", 1, 1, 0.5));
            Beast(hunter, "Woods", "beast_badger", "Badger", 10, 16, 63.5, "wild_berries", new Drop("hide_hard"), new Drop("fur", 1, 1, 0.15));
            Beast(hunter, "Meadow", "beast_fox", "Red Fox", 12, 17, 70.8, "egg", new Drop("hide_fox"), new Drop("raw_chicken", 1, 2, 0.25));
            Beast(hunter, "Marsh", "beast_adder", "Marsh Adder", 18, 18, 84.6, "raw_rabbit", new Drop("hide_snake"), new Drop("egg", 1, 2, 0.10));
            Beast(hunter, "Woods", "beast_boar", "Wild Boar", 22, 20, 101, "potato", new Drop("hide_pig"), new Drop("raw_pork", 1, 1, 0.10));
            Beast(hunter, "Highlands", "beast_ram", "Mountain Ram", 30, 16.5, 91.7, "wheat", new Drop("horn"), new Drop("raw_mutton", 1, 1, 0.15));
            Beast(hunter, "Marsh", "beast_crocodile", "Mire Crocodile", 36, 22, 132, "raw_duck", new Drop("hide_bog"), new Drop("fang", 1, 1, 0.10));
            Beast(hunter, "Marsh", "beast_beaver", "River Beaver", 45, 19, 129.3, "log_willow", new Drop("fur", 2, 2));
            Beast(hunter, "Frostwild", "beast_snowfox", "Snow Fox", 50, 30, 216, "raw_chicken", new Drop("hide_frost"), new Drop("fur", 1, 1, 0.25));
            Beast(hunter, "Woods", "beast_deer", "Musk Deer", 55, 20, 151.1, "apple", new Drop("horn", 1, 2), new Drop("musk", 1, 1, 0.35));
            Beast(hunter, "Highlands", "beast_wolf", "Dire Wolf", 60, 24, 186.7, "raw_goat", new Drop("fang", 1, 2), new Drop("fur", 1, 1, 0.35));
            Beast(hunter, "Highlands", "beast_lizard", "Stoneback Lizard", 62, 34, 267.6, "sunfruit", new Drop("hide_stone"), new Drop("amethyst", 1, 1, 0.08));
            Beast(hunter, "Woods", "beast_bear", "Great Bear", 66, 25, 201.4, "raw_salmon", new Drop("fur", 4, 6), new Drop("fang", 1, 1, 0.25));
            Beast(hunter, "Woods", "beast_panther", "Shadow Panther", 70, 36, 296.3, "raw_beef", new Drop("hide_shadow"), new Drop("fang", 1, 1, 0.10));
            Beast(hunter, "Frostwild", "beast_leopard", "Snow Leopard", 76, 31, 262.6, "raw_mutton", new Drop("hide_frost"), new Drop("fur", 1, 2, 0.5));
            Beast(hunter, "Frostwild", "beast_mammoth", "Woolly Mammoth", 80, 34, 296.5, "pear", new Drop("hide_mammoth"), new Drop("horn", 1, 2, 0.4));
            Beast(hunter, "Frostwild", "beast_sabrecat", "Sabrecat", 88, 26, 239.8, "raw_yak", new Drop("fang", 2, 4), new Drop("fur", 1, 3, 0.5));
            Beast(hunter, RiftLand, "beast_bison", "Rift Bison", 90, 44, 412.3, "glowcap", new Drop("hide_rift"), new Drop("horn", 1, 3, 0.4));
            Beast(hunter, "Highlands", "beast_stag", "White Stag", 99, 28, 281.6, "moonmelon", new Drop("horn", 5, 7), new Drop("musk"), new Drop("fur", 1, 3, 0.5));

            // Rare finds, rolled on every catch like Thieving's stealth gear: about one every 3 to 5 hours at base speed.
            RareFind(hunter, "beast_deer", "crowned_antler", 540);
            RareFind(hunter, "beast_wolf", "dire_pelt", 450);
            RareFind(hunter, "beast_bear", "great_claw", 432);
            RareFind(hunter, "beast_leopard", "ghost_pelt", 348);
            RareFind(hunter, "beast_sabrecat", "sabre_tooth", 554);
            RareFind(hunter, "beast_stag", "moonlit_antler", 643);
        }

        /// <summary>The land under the Astral Rift, the last one Hunter opens.</summary>
        const string RiftLand = "Riftlands";

        static void RareFind(SkillDef hunter, string beast, string item, int oneIn)
        {
            var n = hunter.Node(beast);
            n.RareFind = item;
            n.Outputs.Add(new Drop(item, 1, 1, 1.0 / oneIn));
        }

        static void Beast(SkillDef hunter, string land, string id, string name, int level, double seconds, double xp, string bait, params Drop[] loot)
        {
            var n = hunter.AddNode(new NodeDef { Id = id, Name = name, LevelRequired = level, ActionSeconds = seconds, Xp = xp, Group = land, Bait = bait });
            n.Outputs.AddRange(loot);
        }

        /// <summary>
        /// Horn bows and staves, worn at 30, 50 and 70. The same stats as the hickory, mahogany and ebony ones of that
        /// level (WoodWeapons), and some attacks use no arrow or glyphs (EquipStats.FreeAmmo). Crafting carves them, Fletching strings the
        /// bows (with the others') and Inscription finishes the staves (StaffInscriptions).
        /// </summary>
        static void HornWeapons(GameContent c, SkillDef crafting, SkillDef fletching)
        {
            var bowstring = new ItemStack("bowstring", 1);
            int stringValue = c.Item("bowstring").SellValue;
            foreach (var t in new[] {
                new { Id = "horn", N = "Horn", Wear = 30, Horn = 60, Bar = "", Craft = 42, Mult = 3.4, Free = 0.10, Sec = 90.0, Xp = 21.0 },
                new { Id = "titanhorn", N = "Titanhorn", Wear = 50, Horn = 150, Bar = "bar_titanium", Craft = 58, Mult = 4.75, Free = 0.15, Sec = 105.0, Xp = 26.0 },
                new { Id = "starhorn", N = "Starhorn", Wear = 70, Horn = 300, Bar = "bar_starforged", Craft = 73, Mult = 6.25, Free = 0.20, Sec = 120.0, Xp = 30.0 } })
                foreach (var k in new[] {
                    new { Id = "bow_", N = " Bow", Skill = SkillIds.Ranged, Acc = 10, Str = 3, Later = 0, G = "Bows" },
                    new { Id = "staff_", N = " Staff", Skill = SkillIds.Magic, Acc = 6, Str = 5, Later = 3, G = "Staves" } })
                {
                    bool bow = k.Skill == SkillIds.Ranged;
                    var from = new List<ItemStack> { new ItemStack("horn", t.Horn) };
                    if (t.Bar != "") from.Add(new ItemStack(t.Bar, 3));
                    double worth = 0;
                    foreach (var i in from) worth += i.Count * c.Item(i.ItemId).SellValue;
                    int value = (int)Math.Round(worth * 1.2);
                    var it = Wear(Item(c, k.Id + t.Id, t.N + k.N, ItemCategory.Equipment, bow ? StrungValue(value, stringValue) : value), EquipSlot.Weapon,
                        (int)Math.Round(k.Acc * t.Mult), (int)Math.Round(k.Str * t.Mult), 0, k.Skill, t.Wear);
                    it.Equip.FreeAmmo = t.Free;
                    var part = Item(c, (bow ? "unstrung_" : "blank_") + it.Id, (bow ? "Unstrung " : "Blank ") + it.Name, ItemCategory.Misc, value);
                    // The work is mostly the hunting: carving takes a set time (about a wooden one's), not one per horn. XP per
                    // hour sits between the wooden bows and staves of the levels around it.
                    Recipe(crafting, "craft_" + part.Id, part.Name, t.Craft + k.Later, t.Sec, Math.Round(t.Xp * (bow ? 1 / 3.0 : 1.5 / 4) * t.Sec), part.Id, from.ToArray()).Group = k.G;
                    if (bow) Recipe(fletching, "fletch_" + it.Id, it.Name, t.Craft, 2.5, t.Xp * 0.75, it.Id, new ItemStack(part.Id, 1), bowstring).Group = k.G;
                }
        }

        /// <summary>
        /// Capes, boots and gloves for fighting: no stats, one effect each (GearEffects), for any style. The work is mostly the
        /// hunting: about half an hour to 2.5 hours of catches a piece, so making one takes a set time. XP a second is the
        /// leather's worn at that level.
        /// </summary>
        static void HunterGear(GameContent c, SkillDef crafting)
        {
            foreach (var g in new[] {
                new { Id = "harefoot_boots", N = "Harefoot Boots", Slot = EquipSlot.Boots, Wear = 10, Craft = 18, Sec = 60.0, Xp = 4.0, E = GearEffect.Haste, V = 1.0,
                    From = new[] { new ItemStack("hide_leather", 120) } },
                new { Id = "foxtail_cape", N = "Foxtail Cape", Slot = EquipSlot.Cape, Wear = 20, Craft = 28, Sec = 75.0, Xp = 5.5, E = GearEffect.Loot, V = 0.03,
                    From = new[] { new ItemStack("hide_fox", 150), new ItemStack("hide_leather", 60) } },
                new { Id = "boartusk_gloves", N = "Boar-Tusk Gloves", Slot = EquipSlot.Gloves, Wear = 20, Craft = 29, Sec = 75.0, Xp = 5.5, E = GearEffect.Ambush, V = 0.5,
                    From = new[] { new ItemStack("hide_pig", 150), new ItemStack("hide_fox", 50) } },
                new { Id = "mirecroc_boots", N = "Mirecroc Boots", Slot = EquipSlot.Boots, Wear = 40, Craft = 48, Sec = 90.0, Xp = 9.0, E = GearEffect.Shelter, V = 0.04,
                    From = new[] { new ItemStack("hide_bog", 200), new ItemStack("fang", 15) } },
                new { Id = "ramhorn_gloves", N = "Ramhorn Gloves", Slot = EquipSlot.Gloves, Wear = 40, Craft = 49, Sec = 90.0, Xp = 9.0, E = GearEffect.Crit, V = 0.02,
                    From = new[] { new ItemStack("horn", 250), new ItemStack("hide_pig", 100), new ItemStack("bar_titanium", 10) } },
                new { Id = "golden_mantle", N = "Golden Fleece Mantle", Slot = EquipSlot.Cape, Wear = 60, Craft = 68, Sec = 120.0, Xp = 13.0, E = GearEffect.Loot, V = 0.08,
                    From = new[] { new ItemStack("fur", 1000), new ItemStack("golden_fleece", 1) } },
                new { Id = "frostpaw_boots", N = "Frostpaw Boots", Slot = EquipSlot.Boots, Wear = 70, Craft = 78, Sec = 120.0, Xp = 15.0, E = GearEffect.Chill, V = 0.06,
                    From = new[] { new ItemStack("hide_frost", 200), new ItemStack("fur", 300), new ItemStack("bar_starforged", 10), new ItemStack("ghost_pelt", 1) } },
                new { Id = "sabreclaw_gloves", N = "Sabreclaw Gloves", Slot = EquipSlot.Gloves, Wear = 80, Craft = 88, Sec = 135.0, Xp = 17.5, E = GearEffect.Bleed, V = 0.05,
                    From = new[] { new ItemStack("fang", 800), new ItemStack("fur", 300), new ItemStack("bar_starforged", 10), new ItemStack("sabre_tooth", 1) } },
                new { Id = "whitestag_cloak", N = "White Stag Cloak", Slot = EquipSlot.Cape, Wear = 90, Craft = 95, Sec = 150.0, Xp = 22.0, E = GearEffect.Leech, V = 0.02,
                    From = new[] { new ItemStack("horn", 1500), new ItemStack("fur", 400), new ItemStack("musk", 250), new ItemStack("moonlit_antler", 1) } } })
            {
                double worth = 0;
                foreach (var i in g.From) worth += i.Count * c.Item(i.ItemId).SellValue;
                var it = Wear(Item(c, g.Id, g.N, ItemCategory.Equipment, (int)Math.Round(worth * 1.2)), g.Slot, 0, 0, 0, null, g.Wear);
                it.Equip.Effect = g.E;
                it.Equip.EffectValue = g.V;
                Recipe(crafting, "craft_" + g.Id, g.N, g.Craft, g.Sec, Math.Round(g.Xp * g.Sec), g.Id, g.From).Group = HunterGearGroup;
            }
        }

        const string HunterGearGroup = "Hunting Gear", HunterSetGroup = "Hunting Sets";

        /// <summary>
        /// Three sets of armour worn at 60, one a style, each with a bonus for wearing all of it (<see cref="ArmourSet"/>). The stats are those of
        /// the plate, leather and robes worn at that level. Head, legs and body take one, two and three shares of the catch, and only the body the
        /// rare find, so the other two never wait on luck: two to three hours of hunting a set.
        /// </summary>
        static void HunterSets(GameContent c, SkillDef crafting)
        {
            var slots = new[] { EquipSlot.Head, EquipSlot.Legs, EquipSlot.Body };
            foreach (var t in new[] {
                new { Id = "bearhide", N = "Bearhide", Names = new[] { "Helmet", "Leggings", "Coat" },
                    Like = new[] { "starsteel_helmet", "starsteel_platelegs", "starsteel_platebody" }, E = GearEffect.Shelter, V = 0.08,
                    Share = new[] { new ItemStack("fur", 300), new ItemStack("fang", 15) }, Rare = "great_claw" },
                new { Id = "wolfpelt", N = "Wolfpelt", Names = new[] { "Coif", "Chaps", "Body" },
                    Like = new[] { "stonehide_coif", "stonehide_chaps", "stonehide_body" }, E = GearEffect.Crit, V = 0.03,
                    Share = new[] { new ItemStack("fang", 75), new ItemStack("fur", 100) }, Rare = "dire_pelt" },
                new { Id = "staghorn", N = "Staghorn", Names = new[] { "Hat", "Robe Bottom", "Robe Top" },
                    Like = new[] { "mothsilk_hat", "mothsilk_robe_bottom", "mothsilk_robe_top" }, E = GearEffect.Thrift, V = 0.15,
                    Share = new[] { new ItemStack("horn", 100), new ItemStack("musk", 20), new ItemStack("fur", 50) }, Rare = "crowned_antler" } })
            {
                var ids = new string[slots.Length];
                for (int i = 0; i < slots.Length; i++) ids[i] = t.Id + "_" + t.Names[i].ToLowerInvariant().Replace(' ', '_');
                var set = new ArmourSet { Id = t.Id, Name = t.N, Effect = t.E, EffectValue = t.V, Pieces = new[] { ids[0], ids[2], ids[1] } };
                c.ArmourSetList.Add(set);
                for (int i = 0; i < slots.Length; i++)
                {
                    var from = new List<ItemStack>();
                    foreach (var s in t.Share) from.Add(new ItemStack(s.ItemId, s.Count * (i + 1)));
                    if (slots[i] == EquipSlot.Body) from.Add(new ItemStack(t.Rare, 1));
                    double worth = 0, sec = 40.0 * (i + 1);
                    foreach (var f in from) worth += f.Count * c.Item(f.ItemId).SellValue;
                    var like = c.Item(t.Like[i]).Equip;
                    var it = Wear(Item(c, ids[i], t.N + " " + t.Names[i], ItemCategory.Equipment, (int)Math.Round(worth * 1.2)), slots[i],
                        like.Accuracy, like.Strength, like.Defence, like.SkillId, like.Level, like.ArmourTier);
                    it.Equip.Set = set;
                    Recipe(crafting, "craft_" + it.Id, it.Name, 66 + i, sec, 13 * sec, it.Id, from.ToArray()).Group = HunterSetGroup;
                }
            }
        }

        /// <summary>Crafting's Hunting Blind: what a Trapper becomes a Tracker with (Careers).</summary>
        static void HuntingBlind(GameContent c, SkillDef crafting)
        {
            var blind = Item(c, "hunting_blind", "Hunting Blind", ItemCategory.Misc, 180);
            Recipe(crafting, "craft_hunting_blind", blind.Name, 17, 10.0, 80, blind.Id, new ItemStack("log_oak", 25), new ItemStack("thread", 8)).Group = "Rank Items";
        }

        /// <summary>Musk does for a herb, one for one, in what already takes sage, thyme or lavender (not teas).</summary>
        static void MuskFor(NodeDef n)
        {
            string herb = n.Inputs[0].ItemId;
            if (herb != "sage" && herb != "thyme" && herb != "lavender") return;
            n.Materials.Add(new MaterialOption(herb, 1));
            n.Materials.Add(new MaterialOption("musk", 1));
        }
    }
}
