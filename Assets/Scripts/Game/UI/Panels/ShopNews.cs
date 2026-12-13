using System.Collections.Generic;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// How many upgrades the shop flags NEW (<see cref="Game.IsNewInShop"/>), per skill and in all: counted at most
    /// twice a second (or right after <see cref="Recount"/>), and shared by the sidebar's "N new" and the shop's tabs
    /// and chips so the shop isn't walked twice.
    /// </summary>
    public sealed class ShopNews
    {
        readonly Game game;
        readonly Dictionary<string, int> perSkill = new Dictionary<string, int>();
        Throttle check;
        int total;

        public ShopNews(Game game) { this.game = game; }

        /// <summary>Moves on each time the counts are taken again.</summary>
        public int Version { get; private set; }

        /// <summary>Upgrades flagged NEW in all.</summary>
        public int Total { get { Update(); return total; } }

        /// <summary>Upgrades flagged NEW for one skill.</summary>
        public int For(string skillId)
        {
            Update();
            int n;
            return perSkill.TryGetValue(skillId, out n) ? n : 0;
        }

        /// <summary>Something was bought: count again at the next look.</summary>
        public void Recount() { check.Reset(); }

        void Update()
        {
            if (!check.Due(0.5f)) return;
            total = 0;
            perSkill.Clear();
            foreach (var u in game.Content.UpgradeList)
            {
                if (!game.IsNewInShop(u.Id)) continue;
                total++;
                int n;
                perSkill.TryGetValue(u.SkillId, out n);
                perSkill[u.SkillId] = n + 1;
            }
            Version++;
        }
    }
}
