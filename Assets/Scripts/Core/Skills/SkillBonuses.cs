using System;
using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>One source of a skill-wide bonus ("Tools" +0.2) in <see cref="SkillBonuses"/>.</summary>
    public struct BonusPart
    {
        public string Source;
        public double Value;
        public BonusPart(string source, double value) { Source = source; Value = value; }
    }

    /// <summary>
    /// A skill's bonuses that hold for every node, split by source, for the About window: speed (each part a factor,
    /// +0.2 = ×1.2, multiplied together as in Game.ComputeActionSeconds), extra resource chance and keep-materials
    /// chance (parts added, as in Game.ExtraChance / KeepChance). Each node's own proficiency comes on top, and so do
    /// bonuses that depend on the node (wells, Thieving's stealth); parts that are 0 are left out.
    /// </summary>
    public sealed class SkillBonuses
    {
        public readonly List<BonusPart> Speed = new List<BonusPart>();
        public readonly List<BonusPart> Extra = new List<BonusPart>();
        public readonly List<BonusPart> Keep = new List<BonusPart>();

        /// <summary>Total speed bonus: 0.26 = 26% faster than base.</summary>
        public double SpeedTotal { get { double m = 1; foreach (var p in Speed) m *= 1 + p.Value; return m - 1; } }
        public double ExtraTotal { get { return Sum(Extra); } }
        /// <summary>Keep chance before the node's proficiency; the game caps the total at GameRules.PreserveCap.</summary>
        public double KeepTotal { get { return Math.Min(GameRules.PreserveCap, Sum(Keep)); } }

        static double Sum(List<BonusPart> parts) { double t = 0; foreach (var p in parts) t += p.Value; return t; }

        static void Add(List<BonusPart> list, string source, double value) { if (value > 1e-9) list.Add(new BonusPart(source, value)); }

        public static SkillBonuses Of(Game g, string skillId)
        {
            var c = g.Content; var s = g.State;
            var r = new SkillBonuses();
            var b = g.Boosts(skillId);
            int prof = g.SkillProficiency(skillId);

            Add(r.Speed, b.HeldTool != null ? b.HeldTool.Name : "Tools", b.ToolBonus);
            Add(r.Speed, "Encyclopedia", b.EfficiencyBonus);
            Add(r.Speed, b.Temp ? "Temp worker" : "Hired workers", b.WorkerPower - 1);
            Add(r.Speed, "Proficiency", Proficiency.SkillBonus(prof, SkillUnlockKind.Speed));
            Add(r.Speed, "Gloves", Gloves.Value(c, s, skillId, GlovePerk.Swift));
            Add(r.Speed, "Jewellery", Jewellery.Bonus(c, s, skillId, JewelKind.Speed));
            Add(r.Speed, "Blessing", Devotion.Bonus(c, s, BlessingKind.Speed, skillId));
            Add(r.Speed, "Quests", Quests.SpeedBonus(c, s, skillId));
            var def = c.Skill(skillId);
            if (def == null || !def.HasPlots) Add(r.Speed, "Potion", Potions.SkillBonus(c, s, skillId, PotionEffect.Speed)); // crops grow on their own

            Add(r.Extra, "Surplus", b.ExtraChance);
            Add(r.Extra, "Proficiency", Proficiency.SkillBonus(prof, SkillUnlockKind.Yield));
            Add(r.Extra, "Gloves", Gloves.Value(c, s, skillId, GlovePerk.Double));
            Add(r.Extra, "Blessing", Devotion.Bonus(c, s, BlessingKind.Yield, skillId));
            Add(r.Extra, "Potion", Potions.SkillBonus(c, s, skillId, PotionEffect.Extra));

            Add(r.Keep, "Thrift", b.KeepChance);
            Add(r.Keep, "Gloves", Gloves.Value(c, s, skillId, GlovePerk.Keep));
            Add(r.Keep, "Potion", Potions.SkillBonus(c, s, skillId, PotionEffect.Keep));
            return r;
        }
    }
}
