using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>
    /// Lifetime counters for one profile, stored as named numbers so a new stat needs no save change.
    /// Use the key builders in <see cref="Stat"/>; the statistics screen reads the same keys.
    /// </summary>
    public sealed class Statistics
    {
        readonly Dictionary<string, double> counters = new Dictionary<string, double>();

        public double Get(string key)
        {
            double v;
            return counters.TryGetValue(key, out v) ? v : 0;
        }

        public void Add(string key, double amount)
        {
            if (amount == 0) return;
            double was = Get(key), now = was + amount;
            counters[key] = now;
            if ((was > 0) != (now > 0)) KeysVersion++;
        }

        public void Set(string key, double value)
        {
            if ((Get(key) > 0) != (value > 0)) KeysVersion++;
            counters[key] = value;
        }

        /// <summary>
        /// Moves on whenever a counter becomes positive or stops being: what "has it ever happened" reads (an item
        /// obtained, a monster killed) depend on. Ticks that only add to counters already above 0 leave it alone, so
        /// it is a cheap stamp for the completion log (<see cref="Completion.Of"/>).
        /// </summary>
        public int KeysVersion { get; private set; }

        /// <summary>The total of every counter whose key starts with <paramref name="prefix"/> ("item.sold." = items sold).</summary>
        public double SumPrefix(string prefix)
        {
            double t = 0;
            foreach (var kv in counters) if (kv.Key.StartsWith(prefix, System.StringComparison.Ordinal)) t += kv.Value;
            return t;
        }

        public IEnumerable<KeyValuePair<string, double>> All { get { return counters; } }
        public int Count { get { return counters.Count; } }
    }

    /// <summary>Stat keys. Per-thing keys end in the content id.</summary>
    public static class Stat
    {
        // Keys are built once per (prefix, id) and reused: ticks look them up every frame.
        static readonly Dictionary<string, Dictionary<string, string>> keys = new Dictionary<string, Dictionary<string, string>>();

        static string Key(string prefix, string id)
        {
            Dictionary<string, string> byId;
            if (!keys.TryGetValue(prefix, out byId)) keys[prefix] = byId = new Dictionary<string, string>();
            string k;
            if (id == null) return prefix;
            if (!byId.TryGetValue(id, out k)) byId[id] = k = prefix + id;
            return k;
        }

        // Items
        public static string ItemGained(string itemId) { return Key("item.gained.", itemId); }
        public static string ItemSold(string itemId) { return Key("item.sold.", itemId); }
        public static string ItemSearched(string itemId) { return Key("item.searched.", itemId); }
        public const string CoinsFromSales = "coins.fromSales";
        public const string CoinsSpent = "coins.spent";
        public const string CoinsFromAchievements = "coins.fromAchievements";
        public const string CoinsFromDailies = "coins.fromDailies";
        public const string CoinsFromQuests = "coins.fromQuests";
        public const string CoinsFromTutorial = "coins.fromTutorial";
        public static string Bought(string upgradeId) { return Key("shop.bought.", upgradeId); }
        public static string DevSpawned(string itemId) { return Key("dev.spawned.", itemId); }
        public static string CosmeticBought(string cosmeticId) { return Key("cosmetic.bought.", cosmeticId); }

        // Skills
        public static string SkillActions(string skillId) { return Key("skill.actions.", skillId); }
        public static string SkillXp(string skillId) { return Key("skill.xp.", skillId); }
        public static string SkillSeconds(string skillId) { return Key("skill.seconds.", skillId); }
        public static string SkillDoubles(string skillId) { return Key("skill.doubles.", skillId); }
        public static string SkillPreserved(string skillId) { return Key("skill.preserved.", skillId); }
        public static string SkillClicks(string skillId) { return Key("skill.clicks.", skillId); }
        public static string NodeActions(string nodeId) { return Key("node.actions.", nodeId); }
        /// <summary>Thieving: times caught.</summary>
        public static string SkillFails(string skillId) { return Key("skill.fails.", skillId); }
        /// <summary>Foraging: picks that turned up junk.</summary>
        public static string SkillJunk(string skillId) { return Key("skill.junk.", skillId); }
        /// <summary>Divination: omens charged, and those that came true (Omens.cs).</summary>
        public const string OmensCharged = "divination.omensCharged", OmensTrue = "divination.omensTrue";
        /// <summary>Hunter: baits set out, and your catches that came quicker for one (Bait.cs).</summary>
        public const string BaitUsed = "hunter.baitUsed", BaitedCatches = "hunter.baitedCatches";
        /// <summary>Cartography: map tiles charted.</summary>
        public const string TilesCharted = "cartography.tilesCharted";
        /// <summary>Cartography: points of interest explored.</summary>
        public const string PoisExplored = "cartography.poisExplored";
        /// <summary>Husbandry: times you fed, played with or groomed an animal (Game.Care).</summary>
        public const string AnimalCare = "husbandry.care";
        /// <summary>Farming: compost made in the bin, and plantings that used one (Composting.cs).</summary>
        public const string CompostMade = "farming.compostMade", CompostUsed = "farming.compostUsed";
        public const string AnimalsBred = "husbandry.bred", RaresBred = "husbandry.rares";
        /// <summary>Stature lost when caught.</summary>
        public const string TheftDamage = "thieving.damageTaken";
        public const string KnockedOut = "thieving.knockedOut";
        public const string TeaDrunk = "thieving.teaDrunk";
        public const string StatureRestored = "thieving.statureRestored";

        // Combat
        public static string Kills(string monsterId) { return Key("combat.kills.", monsterId); }
        public const string CombatSeconds = "combat.seconds";
        /// <summary>Dungeon runs cleared (Dungeons.cs), in one and in all.</summary>
        public static string DungeonRuns(string dungeonId) { return Key("dungeons.runs.", dungeonId); }
        public const string DungeonRunsTotal = "dungeons.runs";
        /// <summary>Slayer (Slayer.cs): tasks finished, kills the posters wanted, points earned and spent.</summary>
        public const string SlayerTasks = "slayer.tasks";
        public const string SlayerKills = "slayer.kills";
        public const string SlayerPoints = "slayer.pointsEarned";
        public const string SlayerPointsSpent = "slayer.pointsSpent";
        public const string DamageDealt = "combat.damageDealt";
        public const string DamageTaken = "combat.damageTaken";
        public const string Hits = "combat.hits";
        public const string Misses = "combat.misses";
        public const string SpellsCast = "combat.spellsCast";
        public const string ArrowsFired = "combat.arrowsFired";
        /// <summary>Shots and casts that used no arrow or glyphs: a horn weapon (EquipStats.FreeAmmo) or a full Staghorn set (GearEffect.Thrift).</summary>
        public const string AmmoSaved = "combat.ammoSaved";
        public const string Deaths = "combat.deaths";
        /// <summary>The Reaper (Reaper.cs): visits, items he took, Marks left, tolls paid (and their coins), XP the Mark cost.</summary>
        public const string ReaperVisits = "reaper.visits";
        public const string ReaperTaken = "reaper.taken";
        public const string ReaperMarks = "reaper.marks";
        public const string ReaperTolls = "reaper.tolls";
        public const string ReaperCoins = "reaper.coins";
        public const string ReaperXpLost = "reaper.xpLost";
        /// <summary>The Reaper's Hall (ReaperHall.cs): souls earned, spent and sold; killing blows Borrowed Time took;
        /// deaths a Soul Ward spared; extra combat XP from the Hunger.</summary>
        public const string SoulsEarned = "hall.soulsEarned";
        public const string SoulsSpent = "hall.soulsSpent";
        public const string SoulsSold = "hall.soulsSold";
        public const string BorrowedSaves = "hall.borrowedSaves";
        public const string WardSaves = "hall.wardSaves";
        public const string HungerXp = "hall.hungerXp";
        /// <summary>The Trading Post (TradingPost.cs): units bought from stalls, coins paid for them, and coins its stalls
        /// paid on top of the shop's price.</summary>
        public const string TradeBought = "trade.bought";
        public const string TradeCoinsSpent = "trade.coinsSpent";
        public const string TradeBonusCoins = "trade.bonusCoins";
        public const string FoodEaten = "combat.foodEaten";
        public const string HpHealed = "combat.hpHealed";
        /// <summary>Survival tree: bites Light Eater saved, and killing blows Undying lived through.</summary>
        public const string FoodSaved = "combat.foodSaved";
        public const string Undying = "combat.undying";
        public const string CombatClicks = "combat.clicks";
        /// <summary>Skill tree procs: critical hits, HP healed by lifesteal, kills that dropped double loot.</summary>
        public const string Crits = "combat.crits";
        /// <summary>Cautious stance strikes back after a monster attack.</summary>
        public const string Counters = "combat.counters";
        /// <summary>Abilities fired (Abilities.cs), and enemy attacks skipped to a stun.</summary>
        public const string AbilitiesUsed = "combat.abilities";
        public const string Stuns = "combat.stuns";
        public const string HitsWarded = "combat.warded";
        public const string HpLeeched = "combat.hpLeeched";
        public const string DoubleLoot = "combat.doubleLoot";
        /// <summary>Scouting reports used up on kills (one more drop roll each).</summary>
        public const string ReportsUsed = "combat.reportsUsed";
        /// <summary>Supplies used up by skill actions (NodeDef.Supply: Sailing's sea charts).</summary>
        public const string SuppliesUsed = "skills.suppliesUsed";
        public const string TalentRanks = "combat.talentRanks";

        // Quests
        public const string QuestsStarted = "quests.started";
        public const string QuestSteps = "quests.steps";
        public const string QuestsDone = "quests.done";

        // General
        public const string OfflineSeconds = "offline.seconds";
        public const string OfflineSessions = "offline.sessions";
        public const string PetsFound = "pets.found";
        public const string WishOrbsFound = "wishOrbs.found";
        /// <summary>Pieces of furniture placed at home (Game.Home.cs).</summary>
        public const string FurniturePlaced = "home.placed";
        /// <summary>Devotion: favor won on the pyres, all gods together.</summary>
        public const string FavorGained = "devotion.favor";
        /// <summary>Devotion: relics found.</summary>
        public const string RelicsFound = "devotion.relics";
        /// <summary>Devotion: sticks of incense lit in the censer.</summary>
        public const string IncenseLit = "devotion.incenseLit";
        /// <summary>Devotion: animals dedicated on the Altar.</summary>
        public const string AnimalsDedicated = "devotion.dedicated";
        /// <summary>Devotion: seconds a Rite ran.</summary>
        public const string RiteSeconds = "devotion.riteSeconds";
        /// <summary>Devotion: Devotion actions done with incense lit (key kept from when it counted pyre burns).</summary>
        public const string IncenseActions = "devotion.incenseBurns";
        public const string TotemsUsed = "totems.used";
        /// <summary>Potions and philters drunk from the bank onto the belt (Game.Potions.cs).</summary>
        public const string PotionsDrunk = "potions.drunk";
        /// <summary>Potion doses used: attacks and actions a potion helped.</summary>
        public const string PotionDoses = "potions.doses";
        /// <summary>Extra XP skilling potions gave.</summary>
        public const string PotionXp = "potions.xp";
        public const string TotemXp = "totems.xp";
        /// <summary>Extra XP skilling outfits gave (Outfits.cs).</summary>
        public const string OutfitXp = "outfits.xp";
        public const string JewelleryXp = "jewellery.xp";
        /// <summary>Extra XP from skills' overall proficiency unlocks (Proficiency.SkillUnlocks).</summary>
        public const string ProficiencyXp = "proficiency.xp";
        public const string OvertimeShifts = "overtime.shifts";
        public const string OvertimeCoins = "overtime.coins";
        public const string TempWorkerHours = "tempworker.hours";
        /// <summary>Coins paid for temp workers, less refunds when a hire replaced one.</summary>
        public const string TempWorkerCoins = "tempworker.coins";
        /// <summary>Coins paid for pet training (Game.PetTraining.cs).</summary>
        public const string PetTrainingCoins = "pets.trainingCoins";
        /// <summary>Coins paid for action queue hours (Game.Queue.cs).</summary>
        public const string QueueHourCoins = "queue.hourCoins";
        /// <summary>Coins paid for home decor (Game.HomeDecor.cs).</summary>
        public const string DecorCoins = "home.decorCoins";
        /// <summary>Trips foremen made (Game.Foreman.cs), in total and per skill.</summary>
        public const string ForemanTripsTotal = "foreman.trips";
        public static string ForemanTrips(string skillId) { return Key("foreman.trips.", skillId); }
    }
}
