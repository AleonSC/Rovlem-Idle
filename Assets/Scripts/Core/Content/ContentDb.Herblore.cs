using System;

namespace Lemrov
{
    // Herblore: brews herbs, weeds and monster parts into potions for the potion belt (Potions.cs, Game.Potions.cs).
    public static partial class ContentDb
    {
        sealed class PotionRow
        {
            public string Id, Name;
            public int Level, Doses;
            public PotionKind Kind;
            public PotionEffect Effect;
            public double Value;
            public ItemStack[] Inputs;
        }

        static PotionRow Brew(string id, string name, int level, PotionKind kind, PotionEffect effect, double value, int doses, params ItemStack[] inputs)
        {
            return new PotionRow { Id = id, Name = name, Level = level, Kind = kind, Effect = effect, Value = value, Doses = doses, Inputs = inputs };
        }

        static ItemStack S(string id, int n) { return new ItemStack(id, n); }

        /// <summary>Herblore's potions in level order: combat ones last a number of attacks, skilling ones actions.</summary>
        static readonly PotionRow[] PotionRows =
        {
            Brew("nettle_draught", "Nettle Draught", 1, PotionKind.Combat, PotionEffect.Accuracy, 0.04, 300, S("weeds", 3)),
            Brew("ashen_draught", "Ashen Draught", 8, PotionKind.Skilling, PotionEffect.Keep, 0.05, 200, S("ash", 3)),
            Brew("berry_brawn", "Berry Brawn", 10, PotionKind.Combat, PotionEffect.MaxHit, 0.04, 300, S("wild_berries", 2), S("bones", 1)),
            Brew("barkskin_tonic", "Barkskin Tonic", 20, PotionKind.Combat, PotionEffect.Defence, 0.06, 300, S("bark_basic", 2)),
            Brew("sage_focus", "Sage Focus", 30, PotionKind.Skilling, PotionEffect.Xp, 0.05, 200, S("sage", 2)),
            Brew("mint_mending", "Mint Mending", 35, PotionKind.Combat, PotionEffect.Regen, 0.01, 300, S("mint", 2)),
            Brew("mushroom_might", "Mushroom Might", 42, PotionKind.Combat, PotionEffect.MaxHit, 0.06, 300, S("mushroom", 2), S("bones", 2)),
            Brew("thyme_haste", "Thyme Haste", 48, PotionKind.Skilling, PotionEffect.Speed, 0.08, 200, S("thyme", 2)),
            Brew("lavender_focus", "Lavender Focus", 55, PotionKind.Combat, PotionEffect.Accuracy, 0.08, 300, S("lavender", 2), S("feather", 5)),
            Brew("moonleaf_fortune", "Moonleaf Fortune", 58, PotionKind.Skilling, PotionEffect.Extra, 0.10, 200, S("moonleaf", 2)),
            Brew("sunfruit_vigor", "Sunfruit Vigor", 66, PotionKind.Skilling, PotionEffect.Xp, 0.08, 250, S("sunfruit", 2), S("mint", 1)),
            Brew("glowcap_fury", "Glowcap Fury", 80, PotionKind.Combat, PotionEffect.MaxHit, 0.08, 400, S("glowcap", 2), S("hide_wyvern", 1)),
            Brew("starfruit_swiftness", "Starfruit Swiftness", 88, PotionKind.Skilling, PotionEffect.Speed, 0.12, 300, S("thyme", 2), S("starfruit", 1)),
            Brew("starbloom_elixir", "Starbloom Elixir", 95, PotionKind.Combat, PotionEffect.AllCombat, 0.07, 500, S("starbloom", 2), S("hide_drake", 1)),
        };

        public const string VialId = "vial";

        /// <summary>A potion's time and XP by level, before KitchenPace stretches both (Arcana's philters pay the same XP a second).</summary>
        static double BrewSeconds(int level) { return 3.0 + level / 25.0; }
        static double BrewXp(int level) { return 9.5 + level * 1.4; }

        static void HerbloreSkill(GameContent c)
        {
            var vial = Item(c, VialId, "Empty Vial", ItemCategory.Misc, 1);
            vial.ShopPrice = 5;
            vial.ShopSkill = "herblore";

            // The Practitioner's workplace (Careers): Crafting builds it.
            Recipe(c.Skill("crafting"), "craft_apothecary_table", Item(c, "apothecary_table", "Apothecary Table", ItemCategory.Misc, 190).Name, 18, 10.0, 85,
                "apothecary_table", new ItemStack("log_oak", 25), new ItemStack("thread", 6)).Group = "Rank Items";

            var herb = Skill(c, "herblore", "Herblore", SkillKind.Processing, "#7fbf6a", "#42803a", "brew", "brew ", "brew");
            herb.HowTo = "Brew herbs, weeds and monster parts into potions, each in an Empty Vial (Shop → Supplies, or Crafting). Put a potion on the potion belt (top bar): "
                + "one combat potion helps every attack and one skilling potion every gathering or processing action, for a number of doses. With Auto-drink on, "
                + "the next one is drunk from the bank when it runs out, offline too.";
            foreach (var r in PotionRows)
            {
                int value = vial.ShopPrice; // the vial is bought
                foreach (var i in r.Inputs) value += (int)(c.Item(i.ItemId).SellValue * i.Count);
                var it = Item(c, r.Id, r.Name, ItemCategory.Misc, (int)Math.Round(value * 1.25) + 1);
                it.Potion = new PotionDef { Kind = r.Kind, Effect = r.Effect, Value = r.Value, Doses = r.Doses };
                var inputs = new ItemStack[r.Inputs.Length + 1];
                r.Inputs.CopyTo(inputs, 0);
                inputs[r.Inputs.Length] = new ItemStack(VialId, 1);
                var n = Recipe(herb, "brew_" + r.Id, r.Name, r.Level, BrewSeconds(r.Level), BrewXp(r.Level), r.Id, inputs);
                n.Group = r.Kind == PotionKind.Combat ? "Combat Potions" : "Skilling Potions";
                MuskFor(n);
            }
        }
    }
}
