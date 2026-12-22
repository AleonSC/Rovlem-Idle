using System;
using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>What a god's blessing does while they are your patron (<see cref="Devotion.Bonus"/>).</summary>
    public enum BlessingKind
    {
        /// <summary>Extra resource chance (Game.ExtraChance) in the god's skills.</summary>
        Yield,
        /// <summary>Faster actions (Game.ActionSeconds) in the god's skills.</summary>
        Speed,
        /// <summary>Thieving: a cut to the chance of getting caught.</summary>
        Luck,
        /// <summary>Combat: a bigger max hit.</summary>
        Damage,
        /// <summary>Combat: chance a kill drops double loot.</summary>
        Loot,
        /// <summary>More coins when selling items to the shop (Game.SellPrice).</summary>
        Coins
    }

    /// <summary>One thing a god accepts on the pyre, and the favor it is worth per burn (before the pyre's scale).</summary>
    public sealed class OfferingDef
    {
        public readonly string ItemId;
        public readonly double Favor;
        public OfferingDef(string itemId, double favor) { ItemId = itemId; Favor = favor; }
    }

    /// <summary>
    /// A god of Devotion. Burning a pyre with one of their offerings while they are your patron wins their favor; their
    /// blessing grows with it (<see cref="Devotion.Tier"/>). Favor fades slowly for every god, patron or not.
    /// </summary>
    public sealed class GodDef
    {
        public string Id;
        public string Name;
        /// <summary>"the Dawn Mother".</summary>
        public string Title;
        /// <summary>"Harvest".</summary>
        public string Domain;
        /// <summary>Devotion level needed to take them as patron.</summary>
        public int Level;
        public BlessingKind Blessing;
        /// <summary>Skills the blessing helps (Yield and Speed); empty for the others.</summary>
        public readonly List<string> Skills = new List<string>();
        /// <summary>The blessing at full favor (Tier III), as a fraction (0.10 = 10%).</summary>
        public double Value;
        /// <summary>An optional second blessing (not per skill), growing with the same favor and relic. Null for none.</summary>
        public BlessingKind? SecondaryKind;
        /// <summary>The second blessing at full favor, as a fraction.</summary>
        public double SecondaryValue;
        /// <summary>Worst first. The first is the default pick.</summary>
        public readonly List<OfferingDef> Offerings = new List<OfferingDef>();
        /// <summary>The god's relic (a Unique Misc item): a rare find while burning for them.</summary>
        public string RelicId;

        /// <summary>Give the god a second blessing (content builder).</summary>
        public GodDef Secondary(BlessingKind kind, double value) { SecondaryKind = kind; SecondaryValue = value; return this; }

        public OfferingDef Offering(string itemId)
        {
            foreach (var o in Offerings) if (o.ItemId == itemId) return o;
            return null;
        }
    }

    /// <summary>
    /// What a Husbandry animal is worth on the Altar (<see cref="ItemDef.Dedication"/>): dedicated to your patron, it gives
    /// <see cref="Favor"/> at once and a Rite of <see cref="RiteHours"/> (their blessing at Tier III).
    /// </summary>
    public sealed class DedicationDef
    {
        public double Favor;
        public double RiteHours;
    }

    /// <summary>A pyre (Devotion node): burns its log plus the patron's offering. Favor per burn = offering × Scale.</summary>
    public sealed class PyreDef
    {
        public double Scale = 1;
    }

    /// <summary>Devotion's rules: favor, its tiers and decay, blessings and relics. State lives in GameState.</summary>
    public static class Devotion
    {
        public const string SkillId = "devotion";
        /// <summary>A full favor bar.</summary>
        public const double MaxFavor = 10000;
        /// <summary>Favor every god loses per hour (1% of a full bar), offline too.</summary>
        public const double DecayPerHour = MaxFavor * 0.01;
        /// <summary>Holding a god's relic: their favor fades this much slower.</summary>
        public const double RelicDecay = 0.5;
        /// <summary>Holding a god's relic: their blessing is this much stronger.</summary>
        public const double RelicBoost = 0.25;
        /// <summary>A god's relic turns up once per this many hours of burning for them, on average (pets: 30).</summary>
        public const double RelicAverageHours = 20;
        /// <summary>Devotion level that opens the Altar (dedicating animals).</summary>
        public const int AltarLevel = 20;
        /// <summary>A Rite runs at most this long; more dedications add time up to it.</summary>
        public const double RiteMaxSeconds = 12 * 3600;
        /// <summary>Devotion XP per point of favor a dedication gives.</summary>
        public const double DedicationXpPerFavor = 0.15;

        /// <summary>Favor needed for tiers I, II and III.</summary>
        public static readonly double[] TierFavor = { MaxFavor * 0.25, MaxFavor * 0.5, MaxFavor };
        /// <summary>Share of the full blessing each tier gives.</summary>
        public static readonly double[] TierShare = { 0.25, 0.5, 1 };

        public static double Favor(GameState s, string godId)
        {
            double f;
            return godId != null && s.Favor.TryGetValue(godId, out f) ? f : 0;
        }

        /// <summary>Blessing tier from favor: 0 (none) to 3.</summary>
        public static int Tier(double favor)
        {
            int t = 0;
            for (int i = 0; i < TierFavor.Length; i++) if (favor >= TierFavor[i] - 1e-9) t = i + 1;
            return t;
        }

        public static int Tier(GameState s, string godId) { return Tier(Favor(s, godId)); }

        /// <summary>True while a Rite runs for this god (from the Altar).</summary>
        public static bool RiteOn(GameState s, string godId) { return godId != null && s.RiteGod == godId && s.RiteSeconds > 0; }

        /// <summary>The tier a god's blessing works at: Tier III during their Rite, else their favor's tier.</summary>
        public static int BlessingTier(GameState s, string godId) { return RiteOn(s, godId) ? TierFavor.Length : Tier(s, godId); }

        public static bool HasRelic(GameContent c, GameState s, GodDef g)
        {
            return g != null && g.RelicId != null && s.Bank.Count(g.RelicId) > 0;
        }

        /// <summary>Share of a full blessing at a tier (with or without the relic): 0 at tier 0.</summary>
        static double Share(int tier, bool relic)
        {
            if (tier <= 0) return 0;
            return TierShare[Math.Min(tier, TierShare.Length) - 1] * (relic ? 1 + RelicBoost : 1);
        }

        /// <summary>A god's blessing at a tier (with or without their relic), as a fraction.</summary>
        public static double BlessingAt(GodDef g, int tier, bool relic)
        {
            return g == null ? 0 : g.Value * Share(tier, relic);
        }

        /// <summary>A god's second blessing at a tier (with or without their relic), as a fraction; 0 without one.</summary>
        public static double SecondaryAt(GodDef g, int tier, bool relic)
        {
            return g == null || g.SecondaryKind == null ? 0 : g.SecondaryValue * Share(tier, relic);
        }

        /// <summary>The patron's blessing now, as a fraction.</summary>
        public static double Blessing(GameContent c, GameState s, GodDef g)
        {
            return BlessingAt(g, BlessingTier(s, g == null ? null : g.Id), HasRelic(c, s, g));
        }

        public static GodDef Patron(GameContent c, GameState s) { return s.Patron == null ? null : c.God(s.Patron); }

        /// <summary>The offering a god's pyres burn now: the player's pick, else the best one the bank holds, else the
        /// worst (so the pyre shows what it needs). Null without a god.</summary>
        public static OfferingDef Offering(GameState s, GodDef g)
        {
            if (g == null || g.Offerings.Count == 0) return null;
            string id;
            if (s.Offerings.TryGetValue(g.Id, out id))
            {
                var picked = g.Offering(id);
                if (picked != null) return picked;
            }
            for (int i = g.Offerings.Count - 1; i >= 0; i--)
                if (s.Bank.Count(g.Offerings[i].ItemId) > 0) return g.Offerings[i];
            return g.Offerings[0];
        }

        /// <summary>The art behind Devotion's node list (Art/Backdrops): the bare temple with no patron, else the temple
        /// dressed for that god ("devotion_&lt;god id&gt;", Tools/ArtGen backdrop_devotion.py).</summary>
        public static string BackdropId(GodDef patron) { return patron == null ? SkillId : SkillId + "_" + patron.Id; }

        /// <summary>
        /// The patron's blessing of this kind, for this skill (null for kinds that aren't per skill): 0 when the patron
        /// gives another kind or helps other skills.
        /// </summary>
        public static double Bonus(GameContent c, GameState s, BlessingKind kind, string skillId)
        {
            var g = Patron(c, s);
            if (g == null) return 0;
            if (g.SecondaryKind == kind) return SecondaryAt(g, BlessingTier(s, g.Id), HasRelic(c, s, g)); // never per skill
            if (g.Blessing != kind) return 0;
            if (g.Skills.Count > 0 && (skillId == null || !g.Skills.Contains(skillId))) return 0;
            return Blessing(c, s, g);
        }

        /// <summary>Favor this god loses per hour now.</summary>
        public static double Decay(GameContent c, GameState s, GodDef g) { return DecayPerHour * (HasRelic(c, s, g) ? RelicDecay : 1); }

        /// <summary>"+10% Farming & Foraging yield" for a blessing value (a fraction).</summary>
        public static string Describe(GameContent c, GodDef g, double value) { return Describe(c, g, g.Blessing, value); }

        /// <summary>"+10% coins when selling items" for the god's second blessing; null without one.</summary>
        public static string DescribeSecondary(GameContent c, GodDef g, double value)
        {
            return g.SecondaryKind == null ? null : Describe(c, g, g.SecondaryKind.Value, value);
        }

        static string Describe(GameContent c, GodDef g, BlessingKind kind, double value)
        {
            string pct = "+" + Util.Format.Percent(value);
            switch (kind)
            {
                case BlessingKind.Yield: return pct + " extra resource chance in " + SkillNames(c, g);
                case BlessingKind.Speed: return pct + " " + SkillNames(c, g) + " speed";
                case BlessingKind.Luck: return Util.Format.Percent(value) + " less chance of getting caught while Thieving";
                case BlessingKind.Damage: return pct + " max hit in Combat";
                case BlessingKind.Loot: return pct + " chance of double loot in Combat";
                case BlessingKind.Coins: return pct + " coins when selling items";
            }
            return pct;
        }

        static string SkillNames(GameContent c, GodDef g)
        {
            var names = new List<string>();
            foreach (var id in g.Skills) { var s = c.Skill(id); names.Add(s != null ? s.Name : id); }
            return string.Join(" & ", names.ToArray());
        }
    }
}
