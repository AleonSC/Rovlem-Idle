using System.Collections.Generic;

namespace Rovlem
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
            counters[key] = Get(key) + amount;
        }

        public void Set(string key, double value) { counters[key] = value; }

        public IEnumerable<KeyValuePair<string, double>> All { get { return counters; } }
        public int Count { get { return counters.Count; } }
    }

    /// <summary>Stat keys. Per-thing keys end in the content id.</summary>
    public static class Stat
    {
        // Items
        public static string ItemGained(string itemId) { return "item.gained." + itemId; }
        public static string ItemSold(string itemId) { return "item.sold." + itemId; }
        public const string CoinsFromSales = "coins.fromSales";
        public const string CoinsSpent = "coins.spent";
        public static string Bought(string upgradeId) { return "shop.bought." + upgradeId; }
        public static string CosmeticBought(string cosmeticId) { return "cosmetic.bought." + cosmeticId; }
        public static string DevSpawned(string itemId) { return "dev.spawned." + itemId; }

        // Skills
        public static string SkillActions(string skillId) { return "skill.actions." + skillId; }
        public static string SkillXp(string skillId) { return "skill.xp." + skillId; }
        public static string SkillSeconds(string skillId) { return "skill.seconds." + skillId; }
        public static string SkillDoubles(string skillId) { return "skill.doubles." + skillId; }
        public static string SkillPreserved(string skillId) { return "skill.preserved." + skillId; }
        public static string SkillClicks(string skillId) { return "skill.clicks." + skillId; }
        public static string NodeActions(string nodeId) { return "node.actions." + nodeId; }
        public static string SkillFails(string skillId) { return "skill.fails." + skillId; }
        public const string TheftDamage = "thieving.damageTaken";
        public const string KnockedOut = "thieving.knockedOut";

        // Combat
        public static string Kills(string monsterId) { return "combat.kills." + monsterId; }
        public const string CombatSeconds = "combat.seconds";
        public const string DamageDealt = "combat.damageDealt";
        public const string DamageTaken = "combat.damageTaken";
        public const string Hits = "combat.hits";
        public const string Misses = "combat.misses";
        public const string Deaths = "combat.deaths";
        public const string FoodEaten = "combat.foodEaten";
        public const string HpHealed = "combat.hpHealed";
        public const string CombatClicks = "combat.clicks";

        // General
        public const string OfflineSeconds = "offline.seconds";
        public const string OfflineSessions = "offline.sessions";
        public const string PetsFound = "pets.found";
    }
}
