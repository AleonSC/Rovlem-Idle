using System;
using System.Collections.Generic;
using Lemrov.Util;

namespace Lemrov
{
    /// <summary>One banner of the achievements page: a skill's levels, total level, kills, ... It unrolls a step at a time.</summary>
    public sealed class AchievementLadder
    {
        /// <summary>The skill's id, or "total", "kills", "pets", "items", "sales", "spent".</summary>
        public string Id;
        public string Name;
        /// <summary>The tab it hangs on (<see cref="AchievementDef.Category"/>).</summary>
        public string Category;
        /// <summary>Its skill, for the cloth's colour and the level shown, or null.</summary>
        public string SkillId;
        public string IconId;
        /// <summary>What it unrolls by, easiest first.</summary>
        public readonly List<AchievementDef> Steps = new List<AchievementDef>();
        /// <summary>A skill's action counts: squares under the name, easiest first.</summary>
        public readonly List<AchievementDef> Counts = new List<AchievementDef>();

        /// <summary>The step being worked on: the first not unlocked yet, Steps.Count once all are. The banner hangs down to
        /// exactly this step's mark, its rolled-up end behind it, however far along the step is.</summary>
        public int Next(GameState s) { return First(Steps, s); }

        /// <summary>The same among the <see cref="Counts"/>.</summary>
        public int NextCount(GameState s) { return First(Counts, s); }

        static int First(List<AchievementDef> list, GameState s)
        {
            for (int i = 0; i < list.Count; i++)
                if (!s.Achievements.ContainsKey(list[i].Id)) return i;
            return list.Count;
        }
    }

    /// <summary>A tab of the achievements page: every achievement of its category is on a banner, a monster's trophy or a feat.</summary>
    public sealed class AchievementPage
    {
        public string Category;
        public readonly List<AchievementLadder> Ladders = new List<AchievementLadder>();
        public readonly List<AchievementDef> Trophies = new List<AchievementDef>();
        /// <summary>The ones on their own: quests, proficiency, odd deeds, and any new one given no banner.</summary>
        public readonly List<AchievementDef> Feats = new List<AchievementDef>();
    }

    /// <summary>What hangs where on the achievements page.</summary>
    public static class AchievementBoard
    {
        public static readonly string[] Categories = { "Skills", "Combat", "Collection", "Wealth" };

        public static AchievementPage Page(GameContent c, string category)
        {
            var p = new AchievementPage { Category = category };
            for (int rank = 0; rank < Ranks; rank++)
                foreach (var l in c.AchievementLadders)
                    if (l.Category == category && Rank(c, l) == rank) p.Ladders.Add(l);
            foreach (var a in c.AchievementList)
            {
                if (a.Category != category || a.Ladder != null) continue;
                (a.MonsterId != null ? p.Trophies : p.Feats).Add(a);
            }
            return p;
        }

        // The Skills wall: gathering and the combat styles (its first row on a wide screen), then processing, Hitpoints, Questing, total level.
        const int Ranks = 6;

        static int Rank(GameContent c, AchievementLadder l)
        {
            var s = c.Skill(l.SkillId);
            if (s == null) return 5;
            switch (s.Kind)
            {
                case SkillKind.Gathering: return 0;
                case SkillKind.Processing: return 2;
                case SkillKind.Combat: return CombatStyle.IsStyle(s.Id) ? 1 : 3;
                default: return 4;
            }
        }

        /// <summary>The banners in a row, given how many fit: as even as can be (24 where 10 fit: three rows of 8).</summary>
        public static int PerRow(int banners, int fit)
        {
            fit = Math.Max(1, fit);
            if (banners <= fit) return Math.Max(1, banners);
            int rows = (banners + fit - 1) / fit;
            return (banners + rows - 1) / rows;
        }

        /// <summary>The unfinished ones, closest first (content order among equals), at most <paramref name="most"/>.
        /// value: how far each is (AchievementDef.Value, or as already read).</summary>
        public static List<AchievementDef> NextUp(GameContent c, GameState s, Func<AchievementDef, double> value, int most)
        {
            var open = new List<AchievementDef>();
            var progress = new Dictionary<AchievementDef, double>();
            var order = new Dictionary<AchievementDef, int>();
            foreach (var a in c.AchievementList)
            {
                if (s.Achievements.ContainsKey(a.Id)) continue;
                progress[a] = Part(a, value(a));
                order[a] = open.Count;
                open.Add(a);
            }
            open.Sort((x, y) => { int by = progress[y].CompareTo(progress[x]); return by != 0 ? by : order[x].CompareTo(order[y]); });
            if (open.Count > most) open.RemoveRange(most, open.Count - most);
            return open;
        }

        /// <summary>0..1, as <see cref="AchievementDef.Progress"/>, from a value already read.</summary>
        public static double Part(AchievementDef a, double value) { return Math.Min(1, Math.Max(0, value) / a.Target); }

        /// <summary>How far off it is: "1 level", "69 actions", "12%" ("" for a yes or no, like a quest).</summary>
        public static string Left(AchievementDef a, double value)
        {
            double left = Math.Max(0, Math.Ceiling(a.Target - value - 1e-9));
            if (a.Unit != null) return Format.Compact(left) + " " + Format.Plural(a.Unit, (long)left);
            return a.Target > 1 ? Format.Whole(left) + "%" : "";
        }

        /// <summary>"24 / 25", "31% / 50%", or "" for a yes or no.</summary>
        public static string Amount(AchievementDef a, double value)
        {
            if (a.Unit == null && a.Target <= 1) return "";
            string pct = a.Unit == null ? "%" : "";
            return Format.Compact(Math.Floor(Math.Min(value, a.Target) + 1e-9)) + pct + " / " + Format.Compact(a.Target) + pct;
        }
    }
}
