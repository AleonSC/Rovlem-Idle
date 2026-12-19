namespace Lemrov
{
    // Training supplies: shop-only combat consumables and starter gear, bought with coins (ItemDef.ShopPrice). The
    // consumables are in the Hitpoints, Archery and Sorcery sections of Shop → Supplies; the gear in each style's Gear
    // column of Shop → Skills. Never made by a skill or dropped.
    public static partial class ContentDb
    {
        /// <summary>Training gear's shop price over its sell value (rations and ammo cost twice theirs).</summary>
        const int TrainingGearMarkup = 5;

        /// <summary>Training Arrows: below Wooden Arrows, sold by the shop only. Runs first in ArrowRecipes, so it
        /// heads ArrowList (a bow fires the best arrow it holds, so any crafted arrow beats it).</summary>
        static void TrainingArrow(GameContent c)
        {
            var it = Item(c, "arrow_training", "Training Arrow", ItemCategory.Misc, 1);
            it.Arrow = new ArrowDef { Level = 1, MaxHit = 2, Accuracy = 2 };
            c.ArrowList.Add(it);
            ShopSupply(it, SkillIds.Ranged, 2);
        }

        /// <summary>Training Glyphs and the spell that uses them, Training Bolt: below Air Bolt, first in SpellList.</summary>
        static void TrainingSpell(GameContent c)
        {
            var glyph = Item(c, "glyph_training", "Training Glyph", ItemCategory.Misc, 1);
            ShopSupply(glyph, SkillIds.Magic, 2);
            var sp = c.AddSpell(new SpellDef { Id = "training_bolt", Name = "Training Bolt", Level = 1, MaxHit = 2, Accuracy = 2 });
            sp.Glyphs.Add(new ItemStack(glyph.Id, 1));
        }

        /// <summary>
        /// Rations (food that needs no cooking, healing 10 to 50) and a training set for each style: a sword and plate,
        /// leather and robes at half the first tier's bonuses, with no armour tier (between none and tier 1).
        /// </summary>
        static void TrainingSupplies(GameContent c)
        {
            foreach (var r in new[] {
                new { Id = "hardtack", N = "Hardtack", Heal = 10 },
                new { Id = "trail_biscuit", N = "Trail Biscuit", Heal = 20 },
                new { Id = "trail_ration", N = "Trail Ration", Heal = 30 },
                new { Id = "field_ration", N = "Field Ration", Heal = 40 },
                new { Id = "soldiers_ration", N = "Soldier's Ration", Heal = 50 } })
            {
                var it = Item(c, r.Id, r.N, ItemCategory.Food, r.Heal / 10);
                it.Heal = r.Heal;
                ShopSupply(it, SkillIds.Hitpoints, 2 * it.SellValue);
            }

            // Between the wooden sword (tier 0, 4 / 2) and the copper sword (8 / 4).
            ShopSupply(Wear(Item(c, "training_sword", "Training Sword", ItemCategory.Equipment, 3), EquipSlot.Weapon, 6, 3, 0, SkillIds.Melee, 1),
                SkillIds.Melee, 3 * TrainingGearMarkup);
            // Pieces head, body, legs (ArmourAcc/ArmourStr's order); Def is the tier 1 piece's defence.
            var sets = new[] {
                new { Style = SkillIds.Melee, Ids = new[] { "training_helmet", "training_platebody", "training_platelegs" },
                      Names = new[] { "Training Helmet", "Training Platebody", "Training Platelegs" }, Def = new[] { 4, 10, 6 } },
                new { Style = SkillIds.Ranged, Ids = new[] { "training_coif", "training_body", "training_chaps" },
                      Names = new[] { "Training Coif", "Training Body", "Training Chaps" }, Def = new[] { 3, 7, 5 } },
                new { Style = SkillIds.Magic, Ids = new[] { "training_hat", "training_robe_top", "training_robe_bottom" },
                      Names = new[] { "Training Hat", "Training Robe Top", "Training Robe Bottom" }, Def = new[] { 2, 5, 3 } } };
            var slots = new[] { EquipSlot.Head, EquipSlot.Body, EquipSlot.Legs };
            var value = new[] { 2, 5, 3 };
            foreach (var s in sets)
                for (int i = 0; i < 3; i++)
                {
                    var it = Wear(Item(c, s.Ids[i], s.Names[i], ItemCategory.Equipment, value[i]), slots[i],
                        HalfUp(ArmourAcc[i]), ArmourStr[i] / 2, HalfUp(s.Def[i]), s.Style, 1, ArmourTiers.None);
                    ShopSupply(it, s.Style, value[i] * TrainingGearMarkup);
                }
        }

        /// <summary>Half a tier 1 bonus, rounded up (3 → 2, 1 → 1). Max hit is halved rounding down, so every
        /// training bonus stays under tier 1's.</summary>
        static int HalfUp(int v) { return (v + 1) / 2; }

        static ItemDef ShopSupply(ItemDef it, string skillId, int price)
        {
            it.ShopSkill = skillId;
            it.ShopPrice = price;
            return it;
        }
    }
}
