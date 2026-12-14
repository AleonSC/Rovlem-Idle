// Economy report: measures every coin purchase in hours of income at the level it unlocks.
//   Tools/Economy/run.sh [--all]      (--all: every row, not just the ones off target)
// Income (GPH) = coins per hour from a skill's best self-sufficient node (no inputs) open at a level, selling
// everything at sell value, with every tool tier the level allows and no other upgrades (no workers, no know-how).
// Processing (outputs minus inputs) is shown beside it but never used as income: its inputs have to be gathered.
// Skills with no self-sufficient node (processing, combat) are measured against the best gathering skill.
// Compares the real curve to the target curve and flags purchases whose price is off their band.
using System;
using System.Collections.Generic;
using System.Linq;
using Lemrov;

static class Economy
{
    // ---- Target curve: GPH(L) = TargetBase * 2^((L-1)/TargetDoubling) ----
    const double TargetBase = 5000, TargetDoubling = 13;
    static double Target(int lvl) { return TargetBase * Math.Pow(2, (lvl - 1) / TargetDoubling); }

    // ---- Bands: how many hours of the skill's own income each kind of purchase should cost ----
    sealed class Band { public string Kind; public double Lo, Hi; public Band(string k, double lo, double hi) { Kind = k; Lo = lo; Hi = hi; } }
    static readonly Band Tool = new Band("Tool", 1, 3), Worker = new Band("Worker", 2, 6), Foreman = new Band("Foreman", 2, 6),
        Repeat = new Band("Repeatable (1st lvl)", 0.1, 0.5), Rank = new Band("Rank fee", 1, 3), Plot = new Band("Farm plot", 0.5, 3),
        Outfit = new Band("Outfit", 3, 8), Gloves = new Band("Gloves", 10, 30), Cosmetic = new Band("Cosmetic", 3, 8);
    /// <summary>Level used for purchases with no level of their own (outfits, cosmetics); gloves use 99.</summary>
    const int UngatedLevel = 50;

    static GameContent c;
    static readonly Dictionary<string, double[]> gph = new Dictionary<string, double[]>(); // skill -> GPH by level (1..99)
    static readonly Dictionary<string, double[]> added = new Dictionary<string, double[]>(); // processing value added
    static readonly Dictionary<string, string[]> bestNode = new Dictionary<string, string[]>();
    static double[] best = new double[100], bestAdded = new double[100];
    static string[] bestSkill = new string[100], bestAddedNode = new string[100];

    sealed class Row { public string Skill, Name; public Band Band; public int Level; public long Cost; public double Hours, HoursRef; public string Verdict; }
    static readonly List<Row> rows = new List<Row>();

    static int Main(string[] args)
    {
        bool all = args.Contains("--all");
        c = ContentDb.CreateDefault();
        BuildIncome();
        Curve();
        Purchases();
        Report(all);
        Summary();
        return 0;
    }

    static double DropValue(IList<Drop> drops)
    {
        double v = 0;
        foreach (var d in drops) v += d.Chance * (d.Min + d.Max) / 2.0 * c.Item(d.ItemId).SellValue;
        return v;
    }

    /// <summary>Coins per hour on a node at a level, base speed (theft at its own level's chance).</summary>
    static double NodeGph(NodeDef n, int lvl)
    {
        double gp = DropValue(n.Outputs);
        foreach (var i in n.Inputs) gp -= i.Count * c.Item(i.ItemId).SellValue;
        if (n.Theft != null) gp *= TheftDef.Chance(n, lvl);
        if (n.Forage != null) gp = gp * n.Forage.Clean(1) + n.Forage.JunkChance * c.Item(n.Forage.JunkItemId).SellValue;
        return gp * 3600 / n.ActionSeconds;
    }

    static double ToolBonus(string skillId, int lvl)
    {
        double b = 0;
        foreach (var u in c.UpgradesForSkill(skillId)) if (u.Kind == UpgradeKind.Tool && u.LevelRequired <= lvl) b += u.Value;
        return b;
    }

    static void BuildIncome()
    {
        foreach (var s in c.SkillList)
        {
            var g = new double[100]; var a = new double[100]; var bn = new string[100];
            for (int lvl = 1; lvl <= 99; lvl++)
            {
                double tools = 1 + ToolBonus(s.Id, lvl);
                foreach (var n in s.Nodes)
                {
                    if (n.LevelRequired > lvl || n.Plot || n.Survey != null || n.RequiresQuest != null) continue;
                    double v = NodeGph(n, lvl) * tools;
                    if (n.Inputs.Count > 0)
                    {
                        if (v > a[lvl]) a[lvl] = v;
                        if (v > bestAdded[lvl]) { bestAdded[lvl] = v; bestAddedNode[lvl] = s.Id + ":" + n.Id; }
                    }
                    else if (v > g[lvl]) { g[lvl] = v; bn[lvl] = n.Id; }
                }
                if (g[lvl] > best[lvl]) { best[lvl] = g[lvl]; bestSkill[lvl] = s.Id; }
            }
            gph[s.Id] = g; added[s.Id] = a; bestNode[s.Id] = bn;
        }
    }

    static void Curve()
    {
        Console.WriteLine("== Income curve: best gathering GPH vs target ({0:0}/h at 1, x2 every {1} levels) ==", TargetBase, TargetDoubling);
        Console.WriteLine("{0,4} {1,10} {2,10} {3,7}  {4,-32} {5,10}  {6}", "lvl", "target", "gather", "ratio", "best node", "processing", "(value added, inputs not counted)");
        foreach (int l in new[] { 1, 5, 10, 15, 20, 25, 30, 40, 50, 60, 70, 80, 90, 99 })
            Console.WriteLine("{0,4} {1,10} {2,10} {3,6:0.00}x  {4,-32} {5,10}  {6}", l, K(Target(l)), K(best[l]), best[l] / Target(l),
                bestSkill[l] + ":" + bestNode[bestSkill[l]][l], K(bestAdded[l]), bestAddedNode[l]);
        Console.WriteLine();
        int[] cols = { 1, 20, 40, 60, 80, 99 };
        Console.WriteLine("== GPH per skill (gathering | processing value added) at levels {0} ==", string.Join(" / ", cols.Select(x => x.ToString()).ToArray()));
        foreach (var s in c.SkillList)
        {
            var g = gph[s.Id]; var a = added[s.Id];
            if (g[99] == 0 && a[99] == 0) continue;
            Console.WriteLine("{0,-14} {1}  |{2}", s.Id, string.Join(" ", cols.Select(l => K(g[l]).PadLeft(7)).ToArray()),
                string.Join(" ", cols.Select(l => K(a[l]).PadLeft(7)).ToArray()));
        }
        Console.WriteLine();
    }

    /// <summary>The income a purchase is measured against: its skill's own, or the best skill's if it makes none.</summary>
    static double Income(string skillId, int lvl)
    {
        lvl = Math.Max(1, Math.Min(99, lvl));
        double[] g;
        double own = skillId != null && gph.TryGetValue(skillId, out g) ? g[lvl] : 0;
        return own > 0 ? own : best[lvl];
    }

    static void Add(string skill, string name, Band band, int lvl, long cost)
    {
        if (cost <= 0) return;
        lvl = Math.Max(1, lvl);
        var r = new Row { Skill = skill ?? "-", Name = name, Band = band, Level = lvl, Cost = cost };
        r.Hours = cost / Income(skill, lvl);
        r.HoursRef = cost / Target(Math.Min(99, lvl));
        r.Verdict = r.Hours < band.Lo / 2 ? "CHEAP" : r.Hours > band.Hi * 2 ? "DEAR" : r.Hours < band.Lo ? "cheap" : r.Hours > band.Hi ? "dear" : "ok";
        rows.Add(r);
    }

    static void Purchases()
    {
        foreach (var u in c.UpgradeList)
        {
            long mats = 0;
            foreach (var m in u.Materials) mats += m.Count * (long)c.Item(m.ItemId).SellValue;
            Band b = u.Kind == UpgradeKind.Tool ? Tool : u.Kind == UpgradeKind.Worker ? Worker : u.Kind == UpgradeKind.Foreman ? Foreman : Repeat;
            Add(u.SkillId, u.Id + (u.Repeatable ? " (lvl 1 of " + u.MaxLevel + ")" : ""), b, u.LevelRequired, u.CostAt(0) + mats);
        }
        foreach (var s in c.SkillList)
            foreach (var r in s.Ranks)
                Add(s.Id, "rank " + r.Name, Rank, r.Level, r.Fee);
        var farm = c.SkillList.FirstOrDefault(s => s.HasPlots);
        for (int p = 0; p < GameRules.FarmPlotCount; p++)
            Add(farm != null ? farm.Id : null, "plot " + (p + 1), Plot, GameRules.FarmPlotLevels[p], GameRules.FarmPlotCosts[p]);
        foreach (var it in c.ItemList)
        {
            if (it.Outfit != null) Add(it.Outfit.SkillId, it.Id, Outfit, UngatedLevel, it.Outfit.Cost);
            if (it.Glove != null) Add(it.Glove.SkillId, it.Id, Gloves, 99, it.Glove.Cost);
        }
        foreach (var cos in c.CosmeticList) Add(null, "cosmetic " + cos.Id, Cosmetic, UngatedLevel, cos.Cost);
    }

    static void Report(bool all)
    {
        Console.WriteLine("== Purchases in hours of income at their level ({0}) ==", all ? "all" : "off band only; --all for every row");
        Console.WriteLine("'hours' = the skill's own gathering GPH (best gathering skill's if it has none); 'h@target' = the target curve. Outfits/cosmetics at lvl {0}, gloves at 99.", UngatedLevel);
        Console.WriteLine("{0,-14} {1,-40} {2,-20} {3,4} {4,10} {5,7} {6,8} {7,-6} {8}", "skill", "purchase", "kind", "lvl", "cost", "hours", "h@target", "", "band");
        foreach (var r in rows)
        {
            if (!all && (r.Verdict == "ok")) continue;
            Console.WriteLine("{0,-14} {1,-40} {2,-20} {3,4} {4,10} {5,7:0.00} {6,8:0.00} {7,-6} {8}-{9}h",
                Trim(r.Skill, 14), Trim(r.Name, 40), r.Band.Kind, r.Level, K(r.Cost), r.Hours, r.HoursRef, r.Verdict, r.Band.Lo, r.Band.Hi);
        }
        Console.WriteLine("Verdict: ok = in band; cheap/dear = outside it; CHEAP/DEAR = more than 2x outside.");
        Console.WriteLine();
    }

    static void Summary()
    {
        Console.WriteLine("== Summary per kind (median hours, verdict counts) ==");
        Console.WriteLine("{0,-20} {1,6} {2,8} {3,6} {4,6} {5,4} {6,6} {7,6}", "kind", "count", "median h", "CHEAP", "cheap", "ok", "dear", "DEAR");
        foreach (var grp in rows.GroupBy(r => r.Band.Kind))
        {
            var h = grp.Select(r => r.Hours).OrderBy(x => x).ToList();
            Func<string, int> n = v => grp.Count(r => r.Verdict == v);
            Console.WriteLine("{0,-20} {1,6} {2,8:0.00} {3,6} {4,6} {5,4} {6,6} {7,6}", grp.Key, h.Count, h[h.Count / 2], n("CHEAP"), n("cheap"), n("ok"), n("dear"), n("DEAR"));
        }
    }

    static string K(double v)
    {
        if (v >= 1e6) return (v / 1e6).ToString("0.0") + "M";
        if (v >= 1e4) return (v / 1e3).ToString("0") + "k";
        if (v >= 1e3) return (v / 1e3).ToString("0.0") + "k";
        return v.ToString("0");
    }

    static string Trim(string s, int n) { return s.Length <= n ? s : s.Substring(0, n - 1) + "~"; }
}
