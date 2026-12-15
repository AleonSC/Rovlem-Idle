using System.Collections.Generic;

namespace Lemrov
{
    // Devotion: pyres that burn logs with an offering to win a god's favor (Devotion.cs, Game.Devotion.cs).
    public static partial class ContentDb
    {
        static void DevotionSkill(GameContent c)
        {
            Item(c, "ash", "Ash", ItemCategory.Resource, 1);
            var relics = new[] {
                new { Id = "relic_sun_disc", N = "Sun Disc" }, new { Id = "relic_gilded_coin", N = "Gilded Coin" }, new { Id = "relic_drowned_crown", N = "Drowned Crown" },
                new { Id = "relic_anvil_heart", N = "Anvil Heart" }, new { Id = "relic_loaded_die", N = "Loaded Die" },
                new { Id = "relic_red_standard", N = "Red Standard" }, new { Id = "relic_widow_veil", N = "Widow's Veil" } };
            foreach (var r in relics) Item(c, r.Id, r.N, ItemCategory.Misc, 5000).Unique = true;

            var crafting = c.Skill("crafting");
            Recipe(crafting, "craft_altar", Item(c, "altar", "Altar", ItemCategory.Misc, 220).Name, 16, 10.0, 85, "altar",
                new ItemStack("log_oak", 25), new ItemStack("cloth", 4)).Group = "Workplaces"; // the Priest rank's workplace

            var dev = Skill(c, Devotion.SkillId, "Devotion", SkillKind.Processing, "#b8475e", "pray", "burn the ", "pyre");
            dev.About = "Burn logs on a pyre with an offering to win your patron god's favor. Favor brings their blessing to other skills or to Combat; it fades slowly, so keep the fires going.";
            var pyres = new[] {
                new { Id = "pyre_normal", N = "Kindling Pyre", Log = "log_normal", Lvl = 1, Sec = 2.5, Xp = 10.0, Scale = 1.0 },
                new { Id = "pyre_oak", N = "Oak Pyre", Log = "log_oak", Lvl = 15, Sec = 2.8, Xp = 20.0, Scale = 1.5 },
                new { Id = "pyre_willow", N = "Willow Pyre", Log = "log_willow", Lvl = 30, Sec = 3.0, Xp = 30.0, Scale = 2.0 },
                new { Id = "pyre_maple", N = "Maple Pyre", Log = "log_maple", Lvl = 45, Sec = 3.3, Xp = 42.0, Scale = 2.5 },
                new { Id = "pyre_yew", N = "Yew Pyre", Log = "log_yew", Lvl = 60, Sec = 3.6, Xp = 56.0, Scale = 3.0 },
                new { Id = "pyre_ironwood", N = "Ironwood Pyre", Log = "log_ironwood", Lvl = 75, Sec = 4.0, Xp = 72.0, Scale = 3.5 },
                new { Id = "pyre_elderwood", N = "Elderwood Pyre", Log = "log_elderwood", Lvl = 90, Sec = 4.4, Xp = 92.0, Scale = 4.0 } };
            foreach (var p in pyres)
            {
                var n = Recipe(dev, p.Id, p.N, p.Lvl, p.Sec, p.Xp, "ash", new ItemStack(p.Log, 1));
                n.Pyre = new PyreDef { Scale = p.Scale };
                n.Group = "Pyres";
            }

            God(c, "solenne", "Solenne", "the Dawn Mother", "Harvest", 1, BlessingKind.Yield, 0.10, "relic_sun_disc", new[] { "farming", "foraging" },
                O("wheat", 2), O("potato", 2), O("cabbage", 3), O("wild_berries", 3), O("apple", 5), O("sunfruit", 8));
            God(c, "aurel", "Aurel", "the Gilded Scale", "Trade", 1, BlessingKind.Yield, 0.08, "relic_gilded_coin", new[] { "woodcutting", "mining" },
                O("ore_copper", 1), O("ore_tin", 1), O("bar_bronze", 2), O("ore_silver", 3), O("bar_silver", 4), O("ore_gold", 5), O("bar_gold", 6))
                .Secondary(BlessingKind.Coins, 0.10);
            God(c, "meridane", "Meridane", "the Drowned Queen", "Sea", 10, BlessingKind.Speed, 0.08, "relic_drowned_crown", new[] { "fishing", "cooking" },
                O("raw_shrimp", 1), O("raw_trout", 2), O("raw_salmon", 3), O("raw_sea_bass", 4), O("raw_sturgeon", 6), O("raw_moonray", 8));
            God(c, "varkhul", "Varkhul", "the Anvil-Father", "Forge", 25, BlessingKind.Speed, 0.08, "relic_anvil_heart", new[] { "mining", "smithing" },
                O("ore_copper", 1), O("ore_iron", 2), O("bar_iron", 3), O("bar_steel", 4), O("bar_gold", 6), O("bar_starsteel", 8));
            God(c, "pellwick", "Pellwick", "the Grinning Thief", "Luck", 40, BlessingKind.Luck, 0.20, "relic_loaded_die", new string[0],
                O("gold_ring", 2), O("sapphire", 3), O("emerald", 4), O("ruby", 5), O("diamond", 6));
            God(c, "korrath", "Korrath", "the Red Banner", "War", 55, BlessingKind.Damage, 0.06, "relic_red_standard", new string[0],
                O("bronze_sword", 1), O("iron_sword", 2), O("steel_sword", 3), O("duskite_sword", 4), O("starsteel_sword", 6), O("aurorite_sword", 8));
            God(c, "morvaine", "Morvaine", "the Ash Widow", "Death", 70, BlessingKind.Loot, 0.10, "relic_widow_veil", new string[0],
                O("ash", 1), O("bones", 2), O("hide_troll", 4), O("hide_wyvern", 6), O("hide_drake", 8));
        }

        static OfferingDef O(string itemId, double favor) { return new OfferingDef(itemId, favor); }

        static GodDef God(GameContent c, string id, string name, string title, string domain, int level, BlessingKind kind, double value,
            string relic, string[] skills, params OfferingDef[] offerings)
        {
            var g = new GodDef { Id = id, Name = name, Title = title, Domain = domain, Level = level, Blessing = kind, Value = value, RelicId = relic };
            g.Skills.AddRange(skills);
            g.Offerings.AddRange(offerings);
            return c.AddGod(g);
        }
    }
}
