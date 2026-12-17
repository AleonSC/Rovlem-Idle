namespace Lemrov
{
    // Cooking's Butchery: Husbandry animals from the bank become raw meat (Butchery.cs), then meat dishes.
    public static partial class ContentDb
    {
        /// <summary>One row per plain Husbandry animal: the butcher recipe (at the animal's Husbandry level), its meat, bones and
        /// by-product, and the dish cooked from the meat (heals a little more than the fish of the same level).</summary>
        sealed class MeatRow
        {
            public string Animal, Meat, MeatName, Dish, DishName, Extra;
            public int Level, MeatN, Bones, MeatValue, DishValue, Heal;
            public double Secs, Xp, CookSecs, CookXp;
        }

        static readonly MeatRow[] MeatRows = {
            new MeatRow { Animal = "hen", Bones = 1, Level = 1, Secs = 2.5, Xp = 15, Meat = "raw_chicken", MeatName = "Raw Chicken", MeatN = 2, MeatValue = 2,
                Dish = "roast_chicken", DishName = "Roast Chicken", DishValue = 4, Heal = 32, CookSecs = 2.0, CookXp = 12 },
            new MeatRow { Animal = "duck", Bones = 1, Level = 10, Secs = 2.8, Xp = 24, Meat = "raw_duck", MeatName = "Raw Duck", MeatN = 2, MeatValue = 3,
                Dish = "roast_duck", DishName = "Roast Duck", DishValue = 7, Heal = 50, CookSecs = 2.2, CookXp = 18 },
            new MeatRow { Animal = "rabbit", Bones = 1, Level = 20, Secs = 3.0, Xp = 36, Meat = "raw_rabbit", MeatName = "Raw Rabbit", MeatN = 3, MeatValue = 6,
                Dish = "rabbit_stew", DishName = "Rabbit Stew", DishValue = 13, Heal = 76, CookSecs = 2.5, CookXp = 26 },
            new MeatRow { Animal = "goat", Bones = 2, Level = 40, Secs = 3.5, Xp = 70, Meat = "raw_goat", MeatName = "Raw Goat", MeatN = 4, MeatValue = 12,
                Dish = "goat_curry", DishName = "Goat Curry", DishValue = 27, Heal = 130, CookSecs = 3.0, CookXp = 40 },
            new MeatRow { Animal = "sheep", Bones = 2, Level = 46, Secs = 3.6, Xp = 85, Meat = "raw_mutton", MeatName = "Raw Mutton", MeatN = 5, MeatValue = 15,
                Dish = "mutton_chop", DishName = "Mutton Chop", DishValue = 33, Heal = 145, CookSecs = 3.1, CookXp = 46 },
            new MeatRow { Animal = "pig", Bones = 2, Level = 54, Secs = 3.8, Xp = 100, Meat = "raw_pork", MeatName = "Raw Pork", MeatN = 6, MeatValue = 20,
                Dish = "pork_roast", DishName = "Pork Roast", DishValue = 46, Heal = 160, CookSecs = 3.3, CookXp = 54 },
            new MeatRow { Animal = "cow", Bones = 3, Level = 60, Secs = 4.2, Xp = 140, Meat = "raw_beef", MeatName = "Raw Beef", MeatN = 8, Extra = "hide_leather", MeatValue = 25,
                Dish = "beef_steak", DishName = "Beef Steak", DishValue = 54, Heal = 196, CookSecs = 3.5, CookXp = 60 },
            new MeatRow { Animal = "yak", Bones = 3, Level = 72, Secs = 4.6, Xp = 180, Meat = "raw_yak", MeatName = "Raw Yak", MeatN = 10, Extra = "hide_tanned", MeatValue = 36,
                Dish = "yak_stew", DishName = "Yak Stew", DishValue = 76, Heal = 236, CookSecs = 3.9, CookXp = 74 },
            new MeatRow { Animal = "golden_ram", Bones = 3, Level = 85, Secs = 5.0, Xp = 260, Meat = "raw_golden_mutton", MeatName = "Golden Mutton", MeatN = 6, Extra = "golden_fleece", MeatValue = 60,
                Dish = "golden_roast", DishName = "Golden Roast", DishValue = 130, Heal = 335, CookSecs = 4.2, CookXp = 90 } };

        /// <summary>
        /// Butchery and meat dishes in Cooking (after Husbandry: it needs the animals). "butcher_&lt;animal&gt;" takes one
        /// animal (or its rare variant, giving double) and gives its meat, bones and by-product (a hide, the Golden Fleece); "cook_&lt;dish&gt;" cooks one
        /// meat into one dish. Butchering doesn't burn; the dishes do.
        /// </summary>
        static void ButcheryRecipes(GameContent c, SkillDef cooking)
        {
            var hus = c.Skill("husbandry");
            foreach (var r in MeatRows)
            {
                Item(c, r.Meat, r.MeatName, ItemCategory.Resource, r.MeatValue);
                Item(c, r.Dish, r.DishName, ItemCategory.Food, r.DishValue).Heal = r.Heal;

                var animal = hus.Node(r.Animal);
                var b = Recipe(cooking, "butcher_" + r.Animal, "Butcher " + animal.Name, r.Level, r.Secs, r.Xp, r.Meat, new ItemStack(r.Animal, 1));
                b.Outputs[0] = new Drop(r.Meat, r.MeatN, r.MeatN);
                b.Outputs.Add(new Drop("bones", r.Bones, r.Bones));
                if (r.Extra != null) b.Outputs.Add(new Drop(r.Extra, 1, 1));
                b.Materials.Add(new MaterialOption(r.Animal, 1));
                if (animal.Rare != null) b.Materials.Add(new MaterialOption(animal.Rare, 2));
                b.Butchers = r.Animal;
                b.Group = "Butchery";

                Recipe(cooking, "cook_" + r.Dish, r.DishName, r.Level, r.CookSecs, r.CookXp, r.Dish, new ItemStack(r.Meat, 1)).Group = "Meat";
            }
        }
    }
}
