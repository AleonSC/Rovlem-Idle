namespace Lemrov
{
    // Husbandry: barn chores, and animals kept in pens (Game.Pens.cs).
    public static partial class ContentDb
    {
        /// <summary>Husbandry's pens (GameRules.PenTier): the animals' group, by pen.</summary>
        public static readonly string[] PenGroups = { "Small pen", "Medium pen", "Large pen" };

        /// <summary>Harvests a fully happy Golden Ram takes to grow a Golden Fleece: a full pen of them earns about what the best of the large pen does.</summary>
        const int FleeceHarvests = 18;

        /// <summary>
        /// Husbandry (Game.Pens.cs): three pens, one per rank (GameRules.PenTier): a Stablehand does barn chores (plain
        /// nodes, for a wage and now and then some produce) and keeps a small pen, a Herder adds a medium pen, a Rancher a
        /// large one. Animals are bought in the shop (their Stock item) and put in their pen's slots, where they're fed
        /// (a Farming crop), played with and groomed; every few minutes each one gives its produce times its pen's
        /// happiness. Feathers feed Fletching and hides Crafting.
        /// </summary>
        static void Husbandry(GameContent c)
        {
            Item(c, "egg", "Egg", ItemCategory.Resource, 4);
            Item(c, "wool", "Wool", ItemCategory.Resource, 8);
            Item(c, "milk", "Milk", ItemCategory.Resource, 6);
            Item(c, "truffle", "Truffle", ItemCategory.Resource, 90);
            Item(c, "golden_fleece", "Golden Fleece", ItemCategory.Resource, 2500);

            var hus = Skill(c, "husbandry", "Husbandry", SkillKind.Gathering, "#d39a5c", "#9c6428", "tend", "tend the ", "tend");
            hus.HowTo = "Buy animals in the Shop (Supplies, Husbandry section) and put them in a pen slot. Every " + Util.Format.Duration(GameRules.PenHarvestSeconds) + " each gives its produce and XP times its pen's happiness, straight to the bank, offline too.\n\n"
                + "Each animal has three needs: fed, fun and clean. They run empty in " + GameRules.NeedEmptyHours[0] + ", " + GameRules.NeedEmptyHours[1] + " and " + GameRules.NeedEmptyHours[2] + " hours, and an animal with all three empty gives nothing, so look in about twice a day. Its happiness is the average of its needs, and a pen's the average of its animals'.\n\n"
                + "Tend an animal with Feed, Play or Groom: you work at it like any job, and that need rises a little each action. Feeding uses one of its crop from Farming each time. A need tended to 100 is maxed: it stays full and gives " + (int)(GameRules.MaxedBonus * 100) + "% more produce until the next harvest. Tend All does this for every animal in every pen, the unhappiest first, and + Queue beside it adds that to your queue.\n\n"
                + "You start as a stablehand, doing chores in other people's barns for a wage, with a small pen; a herder adds a medium pen and a rancher a large one. In the breeding pen a pair of one kind has a baby every 4 to " + GameRules.BreedHours + " hours instead, sooner the happier they are.";

            // Stablehand (rank 0): chores in someone else's barn for a wage, now and then pocketing some produce.
            BarnChore(hus, "muck_out", "Mucking Out", 1, 2.5, 6, Coins(1, 2), new Drop("egg", 1, 1, 0.05));
            BarnChore(hus, "carry_hay", "Carrying Hay", 8, 3.0, 10, Coins(1, 3), new Drop("feather", 1, 2, 0.1));
            BarnChore(hus, "collect_eggs", "Collecting Eggs", 15, 3.5, 15, new Drop("egg", 1, 2), new Drop("feather", 1, 2, 0.2));
            BarnChore(hus, "brush_horses", "Brushing Horses", 25, 4.0, 22, Coins(2, 5));
            BarnChore(hus, "shear_sheep", "Shearing Sheep", 35, 4.5, 33.5, new Drop("wool", 1, 2));

            // Small pen (Stablehand).
            Animal(c, hus, "hen", "Hen", 0, 1, 150, "potato", 30, new Drop("feather", 20, 20), new Drop("egg", 4, 4));
            Animal(c, hus, "duck", "Duck", 0, 10, 600, "onion", 50, new Drop("feather", 15, 15), new Drop("egg", 6, 6));
            Animal(c, hus, "rabbit", "Rabbit", 0, 20, 1500, "cabbage", 80, new Drop("wool", 6, 6));
            // Medium pen (Herder).
            Animal(c, hus, "goat", "Goat", 1, 40, 8000, "cabbage", 190, new Drop("milk", 8, 8));
            Animal(c, hus, "sheep", "Sheep", 1, 46, 14000, "wheat", 230, new Drop("wool", 18, 18));
            Animal(c, hus, "pig", "Pig", 1, 54, 25000, "pumpkin", 280, new Drop("truffle", 2, 2));
            // Large pen (Rancher).
            Animal(c, hus, "cow", "Cow", 2, 60, 50000, "wheat", 350, new Drop("milk", 20, 20), new Drop("hide_leather", 2, 2));
            Animal(c, hus, "yak", "Yak", 2, 72, 90000, "pumpkin", 440, new Drop("wool", 30, 30));
            Animal(c, hus, "bison", "Bison", 2, 85, 200000, "starwheat", 540, new Drop("wool", 24, 24), new Drop("hide_hard", 3, 3));

            // Rare variants: only born in the breeding pen (a small chance from a plain pair, more with rare parents).
            // Twice the produce, half again the XP; they live in their plain kind's pen and eat the same.
            Rare(c, hus, "hen", "golden_hen", "Golden Hen");
            Rare(c, hus, "duck", "jade_duck", "Jade Duck");
            Rare(c, hus, "rabbit", "moon_rabbit", "Moon Rabbit");
            Rare(c, hus, "goat", "silver_goat", "Silver Goat");
            Rare(c, hus, "sheep", "golden_ram", "Golden Ram").Outputs.Add(Drop.Grown("golden_fleece", FleeceHarvests)); // and, now and then, the Golden Fleece
            Rare(c, hus, "pig", "rose_pig", "Rose Pig");
            Rare(c, hus, "cow", "starry_cow", "Starry Cow");
            Rare(c, hus, "yak", "frost_yak", "Frost Yak");
            Rare(c, hus, "bison", "white_bison", "White Bison");
        }

        /// <summary>
        /// A Husbandry animal (NodeDef.Animal) and the item it's bought as (the same id, sold in the Husbandry shop at
        /// <paramref name="price"/>): lives in pen <paramref name="tier"/> (also the rank it needs), eats
        /// <paramref name="feed"/>, and gives <paramref name="produce"/> (sure amounts) and <paramref name="xp"/> at each
        /// harvest, times its pen's happiness.
        /// </summary>
        static NodeDef Animal(GameContent c, SkillDef s, string id, string name, int tier, int level, int price, string feed, double xp, params Drop[] produce)
        {
            var stock = Item(c, id, name, ItemCategory.Misc, price / 5);
            stock.ShopPrice = price;
            stock.ShopSkill = s.Id;
            var n = s.AddNode(new NodeDef { Id = id, Name = name, LevelRequired = level, ActionSeconds = GameRules.PenHarvestSeconds, Xp = xp });
            n.Outputs.AddRange(produce);
            n.Stock = id;
            n.Feed = feed;
            n.PenTier = tier;
            n.Rank = tier;
            n.Group = PenGroups[tier];
            n.Animal = true;
            return n;
        }

        /// <summary>An animal's rare variant (NodeDef.RareOf): bred only, never sold in the shop (sells for three times the
        /// plain one), twice the produce and half again the XP, in the same pen on the same feed.</summary>
        static NodeDef Rare(GameContent c, SkillDef s, string plainId, string id, string name)
        {
            var plain = s.Node(plainId);
            var plainItem = c.Item(plainId);
            Item(c, id, name, ItemCategory.Misc, plainItem.SellValue * 3);
            var n = s.AddNode(new NodeDef { Id = id, Name = name, LevelRequired = plain.LevelRequired, ActionSeconds = plain.ActionSeconds, Xp = plain.Xp * 1.5 });
            foreach (var d in plain.Outputs) n.Outputs.Add(new Drop(d.ItemId, d.Min * 2, d.Max * 2));
            n.Stock = id;
            n.Feed = plain.Feed;
            n.PenTier = plain.PenTier;
            n.Rank = plain.Rank;
            n.Group = plain.Group;
            n.RareOf = plainId;
            n.Animal = true;
            plain.Rare = id;
            return n;
        }

        /// <summary>A stablehand's chore (Husbandry rank 0): work in someone else's barn, for the drops given.</summary>
        static NodeDef BarnChore(SkillDef s, string id, string name, int level, double seconds, double xp, params Drop[] drops)
        {
            var n = s.AddNode(new NodeDef { Id = id, Name = name, LevelRequired = level, ActionSeconds = seconds, Xp = xp });
            n.Outputs.AddRange(drops);
            n.Group = "Barn chores";
            return n;
        }
    }
}
