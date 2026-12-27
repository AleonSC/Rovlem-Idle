using System;
using System.Collections.Generic;
using Lemrov.Util;

namespace Lemrov
{
    /// <summary>A milestone: unlocks once Value(state) reaches Target, and pays RewardCoins once.</summary>
    public sealed class AchievementDef
    {
        public string Id;
        public string Name;
        public string Description;
        /// <summary>Skills, Combat, Collection or Wealth (UI groups).</summary>
        public string Category;
        /// <summary>Skill for the icon and colour, or null (then IconId is a Skills/ sprite).</summary>
        public string SkillId;
        public string IconId;
        public double Target;
        public Func<GameState, double> Value;
        public long RewardCoins;

        // ---- Its place on the achievements page (AchievementBoard) ----
        /// <summary>The banner it is a step of, or null.</summary>
        public AchievementLadder Ladder;
        /// <summary>The monster whose trophy it is, or null. Neither a banner nor a monster: a feat.</summary>
        public string MonsterId;
        /// <summary>Its mark on the banner ("25", "1K", "50%"), and its line on the banner's card ("Adept"; null: its name).</summary>
        public string Mark, Step;
        /// <summary>What is counted ("level", "action", ...), for "69 actions" to go. Null: a yes or no, or a percentage.</summary>
        public string Unit;

        public double Progress(GameState s) { return AchievementBoard.Part(this, Value(s)); }
    }

    /// <summary>The default achievements, built from the content so new skills, monsters and pets get theirs.</summary>
    public static class Achievements
    {
        static readonly int[] Levels = { 10, 25, 50, 75, 99 };
        static readonly string[] LevelTitles = { "Apprentice", "Adept", "Expert", "Master", "Legend" };
        static readonly long[] LevelRewards = { 50, 250, 2500, 15000, 100000 };
        /// <summary>Total level comes fast while many skills are new, so its first steps pay little.</summary>
        static readonly int[] TotalLevels = { 50, 100, 250, 500, 1000 };
        static readonly long[] TotalLevelRewards = { 500, 1000, 5000, 20000, 100000 };
        /// <summary>Selling and spending pay 1 coin back per this many.</summary>
        const long WealthRewardDivisor = 100;

        public static void AddDefaults(GameContent c)
        {
            foreach (var s in c.SkillList)
            {
                var skill = s;
                var ladder = Ladder(c, s.Id, s.Name, "Skills", s.Id, s.Id);
                for (int i = 0; i < Levels.Length; i++)
                {
                    int lvl = Levels[i];
                    Step(ladder, "level", lvl.ToString(), LevelTitles[i], Add(c, "lvl_" + s.Id + "_" + lvl, s.Name + " " + LevelTitles[i], "Reach " + s.Name + " level " + lvl, "Skills", s.Id, null,
                        lvl, st => st.Level(skill.Id), LevelRewards[i]));
                }
                if (s.Kind == SkillKind.Combat || s.Kind == SkillKind.Quest) continue;
                foreach (var n in new[] { 100, 1000, 10000 })
                    Count(ladder, "action", Format.Short(n), Format.Whole(n) + " actions", Add(c, "act_" + s.Id + "_" + n, s.Name + ": " + Format.Compact(n) + " actions", "Do " + Format.Whole(n) + " " + s.Name + " actions", "Skills", s.Id, null,
                        n, st => st.Stats.Get(Stat.SkillActions(skill.Id)), n / 4));
            }
            foreach (var q in c.QuestList)
            {
                var quest = q;
                Add(c, "quest_" + q.Id, q.Name, "Finish the quest " + q.Name, "Skills", SkillIds.Questing, null,
                    1, st => Quests.IsDone(st, quest.Id) ? 1 : 0, 1000);
            }
            var total = Ladder(c, "total", "Total level", "Skills", null, "statistics");
            for (int i = 0; i < TotalLevels.Length; i++)
            {
                int t = TotalLevels[i];
                Step(total, "level", Format.Short(t), null, Add(c, "total_" + t, "Total level " + t, "Reach a total level of " + t, "Skills", null, "statistics",
                    t, st => TotalLevel(c, st), TotalLevelRewards[i]));
            }
            Add(c, "proficiency_50", "Getting good", "Reach proficiency 50 on any node", "Skills", null, "proficiency", 50, st => BestProficiency(c, st), 5000).Unit = "level";
            Add(c, "proficiency_99", "Perfectionist", "Reach proficiency 99 on any node", "Skills", null, "proficiency", 99, st => BestProficiency(c, st), 100000).Unit = "level";

            var kills = Ladder(c, "kills", "Kills", "Combat", null, "combat");
            foreach (var n in new[] { 10, 100, 1000, 10000 })
                Step(kills, "kill", Format.Short(n), null, Add(c, "kills_" + n, Format.Compact(n) + " kills", "Defeat " + Format.Whole(n) + " monsters", "Combat", null, "combat",
                    n, st => TotalKills(c, st), n * 10L));
            foreach (var m in c.MonsterList)
            {
                var mon = m;
                var trophy = Add(c, "kill_" + m.Id + "_100", m.Name + " hunter", "Defeat 100 " + m.Name + "s", "Combat", null, "combat",
                    100, st => st.Stats.Get(Stat.Kills(mon.Id)), 500);
                trophy.MonsterId = m.Id;
                trophy.Unit = "kill";
            }
            // The edge of the world (WorldEdge): a try at the ice wall, and at the firmament.
            Add(c, "edge_of_world", "Edge of the World", "Try to survey the Ice Wall", "Skills", Cartography.SkillId, null,
                1, st => st.Stats.Get(Stat.NodeActions(WorldEdge.WallNodeId)), 5000);
            Add(c, "solid_rude", "Solid, Rude", "Sail into the Firmament", "Skills", Cartography.SeaSkillId, null,
                1, st => st.Stats.Get(Stat.NodeActions(WorldEdge.SkyNodeId)), 5000);
            Add(c, "deaths_1", "Not today", "Get defeated in combat", "Combat", null, "combat", 1, st => st.Stats.Get(Stat.Deaths), 50);
            Add(c, "caught_100", "Butterfingers", "Get caught pickpocketing 100 times", "Combat", "thieving", null,
                100, st => st.Stats.Get(Stat.SkillFails("thieving")), 1000).Unit = "time";

            var pets = Ladder(c, "pets", "Pets", "Collection", null, "pets");
            int five = Math.Min(5, c.PetList.Count);
            Step(pets, "pet", "1", null, Add(c, "pets_1", "Best friend", "Find a pet", "Collection", null, "pets", 1, st => st.Pets.Count, 1000));
            Step(pets, "pet", Format.Short(five), null, Add(c, "pets_5", "Menagerie", "Find 5 pets", "Collection", null, "pets", five, st => st.Pets.Count, 25000));
            Step(pets, "pet", Format.Short(c.PetList.Count), null, Add(c, "pets_all", "Zookeeper", "Find every pet", "Collection", null, "pets", c.PetList.Count, st => st.Pets.Count, 500000));
            var items = Ladder(c, "items", "Items", "Collection", null, "completion");
            foreach (var pct in new[] { 25, 50, 75, 100 })
                Step(items, null, pct + "%", null, Add(c, "items_" + pct, "Collector " + pct + "%", "Obtain " + pct + "% of all items", "Collection", null, "completion",
                    pct, st => Completion.Of(c, st).Items.Fraction * 100, pct * 200L));
            Add(c, "completion_100", "Completionist", "Reach 100% in the completion log", "Collection", null, "completion",
                100, st => Completion.Of(c, st).Overall.Fraction * 100, 1000000);

            var sales = Ladder(c, "sales", "Trader", "Wealth", null, "trading");
            foreach (var n in new[] { 1000L, 100000L, 10000000L })
                Step(sales, "coin", Format.Short(n), null, Add(c, "sales_" + n, "Trader: " + Format.Compact(n), "Earn " + Format.Compact(n) + " coins from selling", "Wealth", null, "shop",
                    n, st => st.Stats.Get(Stat.CoinsFromSales), n / WealthRewardDivisor));
            var spent = Ladder(c, "spent", "Big spender", "Wealth", null, "shop");
            foreach (var n in new[] { 10000L, 1000000L })
                Step(spent, "coin", Format.Short(n), null, Add(c, "spent_" + n, "Big spender: " + Format.Compact(n), "Spend " + Format.Compact(n) + " coins in the shop", "Wealth", null, "shop",
                    n, st => st.Stats.Get(Stat.CoinsSpent), n / WealthRewardDivisor));
            Add(c, "workers_1", "Management", "Hire a worker", "Wealth", null, "shop", 1, st => HiredWorkers(c, st), 5000);
            Add(c, "foreman_1000", "Hands-off", "Have your foremen make " + Format.Whole(1000) + " trips", "Wealth", null, "shop",
                1000, st => st.Stats.Get(Stat.ForemanTripsTotal), 25000).Unit = "trip";
        }

        static AchievementLadder Ladder(GameContent c, string id, string name, string cat, string skillId, string iconId)
        {
            var l = new AchievementLadder { Id = id, Name = name, Category = cat, SkillId = skillId, IconId = iconId };
            c.AchievementLadders.Add(l);
            return l;
        }

        /// <summary>Hangs <paramref name="a"/> on a banner as its next step.</summary>
        static void Step(AchievementLadder ladder, string unit, string mark, string step, AchievementDef a)
        {
            Hang(ladder, ladder.Steps, unit, mark, step, a);
        }

        /// <summary>The same for an action count: a square under the banner's name.</summary>
        static void Count(AchievementLadder ladder, string unit, string mark, string step, AchievementDef a)
        {
            Hang(ladder, ladder.Counts, unit, mark, step, a);
        }

        static void Hang(AchievementLadder ladder, List<AchievementDef> on, string unit, string mark, string step, AchievementDef a)
        {
            a.Ladder = ladder;
            a.Unit = unit;
            a.Mark = mark;
            a.Step = step;
            on.Add(a);
        }

        static AchievementDef Add(GameContent c, string id, string name, string desc, string cat, string skillId, string iconId,
                        double target, Func<GameState, double> value, long reward)
        {
            return c.AddAchievement(new AchievementDef
            {
                Id = id, Name = name, Description = desc, Category = cat, SkillId = skillId, IconId = iconId ?? skillId,
                Target = target, Value = value, RewardCoins = reward,
            });
        }

        // ---- One check pass (Game.CheckAchievements): what several achievements read is worked out once ----
        static GameState passState;
        static double passTotalLevel, passBestProficiency, passTotalKills;

        /// <summary>From here until <see cref="EndPass"/>, shared values for <paramref name="s"/> are read once.
        /// The pass must not change levels, proficiency or kills.</summary>
        internal static void BeginPass(GameState s)
        {
            passState = s;
            passTotalLevel = passBestProficiency = passTotalKills = -1;
        }

        internal static void EndPass() { passState = null; }

        static double TotalLevel(GameContent c, GameState st)
        {
            if (st != passState) return st.TotalLevel(c);
            if (passTotalLevel < 0) passTotalLevel = st.TotalLevel(c);
            return passTotalLevel;
        }

        static double BestProficiency(GameContent c, GameState st)
        {
            if (st != passState) return ComputeBestProficiency(c, st);
            if (passBestProficiency < 0) passBestProficiency = ComputeBestProficiency(c, st);
            return passBestProficiency;
        }

        static double TotalKills(GameContent c, GameState st)
        {
            if (st != passState) return ComputeTotalKills(c, st);
            if (passTotalKills < 0) passTotalKills = ComputeTotalKills(c, st);
            return passTotalKills;
        }

        static double ComputeBestProficiency(GameContent c, GameState st)
        {
            int best = 0;
            foreach (var s in c.SkillList)
                foreach (var n in s.Nodes) best = Math.Max(best, st.Skill(s.Id).ProficiencyLevel(n.Id));
            return best;
        }

        static double ComputeTotalKills(GameContent c, GameState st)
        {
            double k = 0;
            foreach (var m in c.MonsterList) k += st.Stats.Get(Stat.Kills(m.Id));
            return k;
        }

        static double HiredWorkers(GameContent c, GameState st)
        {
            int n = 0;
            foreach (var u in c.UpgradeList) if (u.Kind == UpgradeKind.Worker) n += st.UpgradeLevel(u.Id);
            return n;
        }
    }
}
