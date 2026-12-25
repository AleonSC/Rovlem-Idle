using System.Collections.Generic;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// How many things the Skills tab flags NEW (<see cref="Game.IsNewInShop"/>, and a rank that can be bought), per skill and in all: counted at most
    /// twice a second (or right after <see cref="Recount"/>), and shared by the sidebar's "N new" and the shop's tab,
    /// first page and drawers so the shop isn't walked twice.
    /// </summary>
    public sealed class ShopNews
    {
        readonly Game game;
        readonly Dictionary<string, int> perSkill = new Dictionary<string, int>();
        Throttle check;
        int total;
        long which;

        public ShopNews(Game game) { this.game = game; }

        /// <summary>Moves on each time the counts are taken again.</summary>
        public int Version { get; private set; }

        /// <summary>A stamp of what is flagged NEW: it changes when one more is, or one no longer is.</summary>
        public long Which { get { Update(); return which; } }

        /// <summary>Things flagged NEW in all.</summary>
        public int Total { get { Update(); return total; } }

        /// <summary>Things flagged NEW for one skill.</summary>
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
            which = 17;
            foreach (var u in game.Content.UpgradeList)
                if (game.IsNewInShop(u.Id)) Count(u.SkillId, u.Id);
            foreach (var s in game.Content.SkillList)
                if (Ranks.Buyable(game.Content, game.State, s.Id)) Count(s.Id, s.Id + ".rank" + game.Rank(s.Id));
            Version++;
        }

        void Count(string skillId, string what)
        {
            total++;
            which = unchecked(which * 31 + what.GetHashCode());
            int n;
            perSkill.TryGetValue(skillId, out n);
            perSkill[skillId] = n + 1;
        }
    }
}
