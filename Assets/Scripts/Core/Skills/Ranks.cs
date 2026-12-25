using System;
using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>
    /// One step of a skill's career (SkillDef.Ranks), three in every gathering and processing skill:
    /// Apprentice (learn: the early nodes), Practitioner (do: a workplace of your own opens the rest) and Master
    /// (direct: hire workers and a foreman). A skill can name them its own way (Thieving: Cutpurse, Thief, Gang Boss).
    /// The Shop sells them in the skill's drawer (Game.BuyRank), the Practitioner's as its workplace: a Mine Cart.
    /// </summary>
    public sealed class RankDef
    {
        /// <summary>Position in SkillDef.Ranks (set by SkillDef.AddRank). 0 is where everyone starts.</summary>
        public int Index { get; internal set; }
        public string Name { get; set; }
        /// <summary>Skill level needed to buy it (1 for the first rank).</summary>
        public int Level { get; set; }
        /// <summary>What the Shop sells the rank as, "Mine Cart": only a name and a picture, nothing lands in the bank.
        /// Null: it goes by the rank's own name (a master).</summary>
        public string Thing { get; set; }
        /// <summary>The <see cref="Thing"/>'s picture (Art/Items) and its line in Descriptions.cs: "mine_cart".</summary>
        public string ThingId { get; set; }
        /// <summary>Its price in coins (0 for the first rank). What you pay is <see cref="Ranks.Price"/>.</summary>
        public long Cost { get; set; }
        /// <summary>What changes at this rank, in a sentence: the skill page and wiki show it.</summary>
        public string About { get; set; }

        /// <summary>Its name on the shelf: "Mine Cart", "Master".</summary>
        public string Title { get { return Thing ?? Name; } }

        public RankDef() { Level = 1; }
    }

    /// <summary>Rank rules that only need content and state (the UI, wiki and Game share them).</summary>
    public static class Ranks
    {
        /// <summary>A career's three ranks, in order, unless the skill names its own (ContentDb.Career).</summary>
        public static readonly string[] Names = { "Apprentice", "Practitioner", "Master" };
        public const int Apprentice = 0, Practitioner = 1, Master = 2;
        /// <summary>Levels the later ranks are sold from (ContentDb.Career).</summary>
        public const int PractitionerLevel = 40, MasterLevel = 60;
        /// <summary>The practitioner level before careers moved to 40/60: what pre-career saves had open.</summary>
        public const int LegacyPractitionerLevel = 20;
        /// <summary>What the later ranks cost in the Shop.</summary>
        public const long PractitionerCost = 5000, MasterCost = 25000;

        /// <summary>
        /// Saves from before careers (v8 and older): every skill gets the rank its level and hires already show, so
        /// nobody loses nodes or workers. Level 20+ (LegacyPractitionerLevel) = Practitioner; a worker or foreman bought = Master.
        /// </summary>
        public static void SeedOldSave(GameContent c, GameState s)
        {
            foreach (var sk in c.SkillList)
            {
                if (!sk.HasRanks) continue;
                int r = Of(s, sk.Id);
                if (s.Level(sk.Id) >= LegacyPractitionerLevel) r = Math.Max(r, Practitioner);
                foreach (var u in c.UpgradesForSkill(sk.Id))
                    if ((u.Kind == UpgradeKind.Worker || u.Kind == UpgradeKind.Foreman) && s.UpgradeLevel(u.Id) > 0) r = Math.Max(r, sk.Ranks.Count - 1);
                if (r > 0) s.Ranks[sk.Id] = r;
            }
        }

        /// <summary>The rank a skill is at: 0 when it has none or nothing was bought.</summary>
        public static int Of(GameState s, string skillId)
        {
            int r;
            return skillId != null && s.Ranks.TryGetValue(skillId, out r) && r > 0 ? r : 0;
        }

        public static RankDef Current(GameContent c, GameState s, string skillId)
        {
            var sk = c.Skill(skillId);
            if (sk == null || !sk.HasRanks) return null;
            return sk.Ranks[Math.Min(Of(s, skillId), sk.Ranks.Count - 1)];
        }

        /// <summary>The next rank to buy, or null at the top (or for a skill without ranks).</summary>
        public static RankDef Next(GameContent c, GameState s, string skillId)
        {
            var sk = c.Skill(skillId);
            if (sk == null || !sk.HasRanks) return null;
            int r = Of(s, skillId) + 1;
            return r < sk.Ranks.Count ? sk.Ranks[r] : null;
        }

        /// <summary>The rank that hires workers and a foreman (the last), or null for skills without ranks.</summary>
        public static RankDef Top(SkillDef skill)
        {
            return skill == null || !skill.HasRanks ? null : skill.Ranks[skill.Ranks.Count - 1];
        }

        /// <summary>Rank a node needs, or null when it needs none (rank 0, or a skill without ranks).</summary>
        public static RankDef Needed(GameContent c, NodeDef node)
        {
            var sk = c.Skill(node.SkillId);
            if (sk == null || !sk.HasRanks || node.Rank <= 0) return null;
            return sk.Ranks[Math.Min(node.Rank, sk.Ranks.Count - 1)];
        }

        /// <summary>Null if the node's level and rank are reached, else why not.</summary>
        public static string NodeLock(GameContent c, GameState s, NodeDef node)
        {
            string why;
            CheckNode(c, s, node, true, out why);
            return why;
        }

        /// <summary>True if the node's level and rank are reached (<see cref="NodeLock"/> is null), without building a reason.</summary>
        public static bool NodeOpen(GameContent c, GameState s, NodeDef node)
        {
            string why;
            return CheckNode(c, s, node, false, out why);
        }

        /// <summary>The rules behind NodeLock and NodeOpen. explain false leaves reason null (nothing is built).</summary>
        static bool CheckNode(GameContent c, GameState s, NodeDef node, bool explain, out string reason)
        {
            reason = null;
            var sk = c.Skill(node.SkillId);
            if (sk == null) { if (explain) reason = "Unknown skill"; return false; }
            if (!Quests.NodeOpen(s, node))
            {
                if (explain)
                {
                    var q = c.Quest(node.RequiresQuest);
                    reason = "Finish the quest " + (q != null ? q.Name : node.RequiresQuest) + " first";
                }
                return false;
            }
            if (s.Level(sk.Id) < node.LevelRequired) { if (explain) reason = "Requires " + sk.Name + " level " + node.LevelRequired; return false; }
            var need = Needed(c, node);
            if (need != null && Of(s, sk.Id) < need.Index) { if (explain) reason = Lock(need); return false; }
            if (!Shack.CheckLock(c, s, node, explain, out reason)) return false;
            return Cartography.CheckLock(c, s, node, explain, out reason);
        }

        /// <summary>"Needs Practitioner rank: buy a Mine Cart in the Shop for 5,000 coins": what a rank lock says, so the
        /// player learns what to do, not just what's missing.</summary>
        public static string Lock(RankDef rank)
        {
            return "Needs " + rank.Name + " rank: " + HowTo(rank);
        }

        /// <summary>"buy a Mine Cart in the Shop for 5,000 coins", "buy it in the Shop for 25K coins".</summary>
        public static string HowTo(RankDef rank)
        {
            return "buy " + (rank.Thing != null ? Util.Format.Article(rank.Thing) : "it") + " in the Shop for " + Util.Format.Compact(rank.Cost) + " coins";
        }

        /// <summary>What a rank costs you: nothing when its thing was made back when that's how ranks were claimed
        /// (<see cref="GameState.RankThings"/>).</summary>
        public static long Price(GameState s, RankDef rank)
        {
            return rank.ThingId != null && s.RankThings.Contains(rank.ThingId) ? 0 : rank.Cost;
        }

        /// <summary>"Mining Practitioner", "Gang Boss": a skill's own names say enough.</summary>
        public static string FullName(SkillDef skill, RankDef rank)
        {
            return Array.IndexOf(Names, rank.Name) >= 0 ? skill.Name + " " + rank.Name : rank.Name;
        }

        /// <summary>What a rank opens: "Opens Titanium Rock and 15 more.", "Lets you hire workers and a foreman.", or both.
        /// Hidden nodes not found yet aren't named or counted.</summary>
        public static string Opens(GameContent c, GameState s, SkillDef skill, RankDef rank)
        {
            NodeDef first = null;
            int count = 0;
            foreach (var n in skill.Nodes)
            {
                if (n.Rank != rank.Index || !Cartography.Known(s, n)) continue;
                count++;
                if (first == null || n.LevelRequired < first.LevelRequired) first = n;
            }
            var parts = new List<string>();
            if (first != null) parts.Add("Opens " + first.Name + (count > 1 ? " and " + (count - 1) + " more" : "") + ".");
            if (rank == Top(skill))
            {
                bool workers = false, foreman = false;
                foreach (var u in c.UpgradesForSkill(skill.Id))
                {
                    if (u.Kind == UpgradeKind.Worker) workers = true;
                    if (u.Kind == UpgradeKind.Foreman) foreman = true;
                }
                string who = workers && foreman ? "workers and a " + skill.ForemanWord : workers ? "workers" : foreman ? "a " + skill.ForemanWord : null;
                if (who != null) parts.Add("Lets you hire " + who + ".");
            }
            return string.Join(" ", parts.ToArray());
        }

        /// <summary>True when the skill's next rank can be bought now (Game.CanBuyRank is null), without building
        /// a reason: cheap enough for the sidebar and the shop's NEW count to ask every skill.</summary>
        public static bool Buyable(GameContent c, GameState s, string skillId)
        {
            var next = Next(c, s, skillId);
            if (next == null || s.Level(skillId) < next.Level) return false;
            long price = Price(s, next);
            return price <= 0 || s.Bank.Has(ItemIds.Coins, price);
        }

        /// <summary>Workers and foremen of a ranked skill wait for its last rank. Null when not locked by rank.</summary>
        public static string HireLock(GameContent c, GameState s, UpgradeDef u)
        {
            if (HireOpen(c, s, u)) return null;
            var top = Top(c.Skill(u.SkillId));
            return "Requires " + top.Name + " rank: only a master hires workers";
        }

        /// <summary>True when <see cref="HireLock"/> is null (not locked by rank), without building a reason.</summary>
        public static bool HireOpen(GameContent c, GameState s, UpgradeDef u)
        {
            if (u.Kind != UpgradeKind.Worker && u.Kind != UpgradeKind.Foreman) return true;
            var master = Top(c.Skill(u.SkillId));
            return master == null || Of(s, u.SkillId) >= master.Index;
        }

        /// <summary>Nodes that open at a rank (for the skill page and wiki).</summary>
        public static List<NodeDef> NodesAt(SkillDef skill, int rank)
        {
            var list = new List<NodeDef>();
            foreach (var n in skill.Nodes) if (n.Rank == rank) list.Add(n);
            return list;
        }
    }
}
