using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>Combat potions help Melee, Archery and Sorcery fights; skilling potions every gathering and processing skill.</summary>
    public enum PotionKind { Combat, Skilling }

    /// <summary>What a potion does while it's open on the belt (<see cref="PotionDef.Value"/> is the size).</summary>
    public enum PotionEffect
    {
        /// <summary>Combat: accuracy rating ×(1 + Value).</summary>
        Accuracy,
        /// <summary>Combat: max hit ×(1 + Value).</summary>
        MaxHit,
        /// <summary>Combat: defence (evasion) rating ×(1 + Value).</summary>
        Defence,
        /// <summary>Combat: regain Value × max HP a second (the only HP regen there is).</summary>
        Regen,
        /// <summary>Combat: accuracy, max hit and defence, each ×(1 + Value).</summary>
        AllCombat,
        /// <summary>Skilling: XP ×(1 + Value) in every gathering and processing skill.</summary>
        Xp,
        /// <summary>Skilling: speed ×(1 + Value).</summary>
        Speed,
        /// <summary>Skilling: + Value extra resource chance.</summary>
        Extra,
        /// <summary>Skilling: + Value chance a recipe keeps its materials.</summary>
        Keep,

        // Arcana's philters bend a rule instead of adding a boost.
        /// <summary>Combat (Storm): Value of the killing blow's leftover damage strikes the next monster (CombatAction.Spill).</summary>
        Carry,
        /// <summary>Combat (Mist): Value fewer enemy attacks hit you (CombatFormulas.MonsterHitChance).</summary>
        Phase,
        /// <summary>Combat (Void): monsters fall once Value or less of their HP is left (CombatAction.Fell).</summary>
        Fell,
        /// <summary>Skilling (Mirror): a Value share of what's done is your reflection's, for nothing (SkillAction.Reflect).</summary>
        Mirror,
        /// <summary>Skilling (Midas): what you gather also pays Value of its price in coins (SkillAction.PayMidas).</summary>
        Midas,
        /// <summary>Skilling (Star): pets, wish orbs and rare drops ×(1 + Value) as likely while you work.</summary>
        Star,
    }

    /// <summary>A Herblore potion or Arcana philter (<see cref="ItemDef.Potion"/>): one is drunk from the bank onto the belt and lasts
    /// <see cref="Doses"/> attacks (combat) or actions (skilling).</summary>
    public sealed class PotionDef
    {
        public PotionKind Kind;
        public PotionEffect Effect;
        public double Value;
        public int Doses;
        /// <summary>Made with Arcana from a finished potion (ContentDb.PhilterRows).</summary>
        public bool Philter { get { return Potions.IsPhilter(Effect); } }
    }

    /// <summary>One belt slot (saved): the potion picked, the doses left on the open one (0 = none open), and whether a
    /// new one is drunk from the bank when it runs out.</summary>
    public sealed class PotionSlot
    {
        public string ItemId;
        public int Doses;
        public bool Auto = true;
    }

    /// <summary>
    /// The potion belt: one combat and one skilling potion at a time (<see cref="GameState.Potions"/>). Each attack
    /// (combat) or action of yours (skilling) uses a dose of the open potion; when it runs out, the next one is drunk
    /// from the bank if Auto-drink is on. Rules for using doses are in Game.Potions.cs.
    /// </summary>
    public static class Potions
    {
        public static readonly PotionKind[] Kinds = { PotionKind.Combat, PotionKind.Skilling };

        public static bool IsCombat(PotionEffect e)
        {
            return e == PotionEffect.Accuracy || e == PotionEffect.MaxHit || e == PotionEffect.Defence || e == PotionEffect.Regen || e == PotionEffect.AllCombat
                || e == PotionEffect.Carry || e == PotionEffect.Phase || e == PotionEffect.Fell;
        }

        /// <summary>The effects only Arcana's philters have.</summary>
        public static bool IsPhilter(PotionEffect e) { return e >= PotionEffect.Carry; }

        /// <summary>The HP a monster falls at with a Void Philter open; 0 without one.</summary>
        public static int FellAt(GameContent c, GameState s, MonsterDef m) { return (int)System.Math.Floor(m.Hitpoints * Bonus(c, s, PotionEffect.Fell) + 1e-9); }

        /// <summary>"Every Nth": 1 in this many for a share (Mist's attacks, Mirror's actions).</summary>
        public static int OneIn(double share) { return share > 0 ? System.Math.Max(1, (int)System.Math.Round(1 / share)) : 0; }

        /// <summary>True if the skilling dose you're about to use earns your reflection's action (Mirror): with 1 in 12, you do 11
        /// and it does the 12th. Counted from the doses gone from the open bottle, so nothing more is saved.</summary>
        public static bool ReflectionDue(GameContent c, GameState s)
        {
            var d = Active(c, s, PotionKind.Skilling);
            return d != null && d.Effect == PotionEffect.Mirror && (d.Doses - Slot(s, PotionKind.Skilling).Doses + 1) % (OneIn(d.Value) - 1) == 0;
        }

        public static PotionSlot Slot(GameState s, PotionKind kind)
        {
            PotionSlot p;
            return s.Potions.TryGetValue(kind, out p) ? p : null;
        }

        /// <summary>The open potion of a kind (doses left), or null.</summary>
        public static PotionDef Active(GameContent c, GameState s, PotionKind kind)
        {
            var p = Slot(s, kind);
            if (p == null || p.Doses <= 0) return null;
            var it = c.Item(p.ItemId);
            return it != null && it.Potion != null && it.Potion.Kind == kind ? it.Potion : null;
        }

        /// <summary>The open potion's bonus for this effect (AllCombat counts for accuracy, max hit and defence); 0 without one.</summary>
        public static double Bonus(GameContent c, GameState s, PotionEffect effect)
        {
            var d = Active(c, s, IsCombat(effect) ? PotionKind.Combat : PotionKind.Skilling);
            if (d == null) return 0;
            if (d.Effect == effect) return d.Value;
            bool all = d.Effect == PotionEffect.AllCombat && (effect == PotionEffect.Accuracy || effect == PotionEffect.MaxHit || effect == PotionEffect.Defence);
            return all ? d.Value : 0;
        }

        /// <summary>A skilling potion's bonus for a skill: only gathering and processing skills (not quest work).</summary>
        public static double SkillBonus(GameContent c, GameState s, string skillId, PotionEffect effect)
        {
            var sk = c.Skill(skillId);
            if (sk == null || (sk.Kind != SkillKind.Gathering && sk.Kind != SkillKind.Processing)) return 0;
            return Bonus(c, s, effect);
        }

        /// <summary>"attacks" / "actions": what a dose lasts.</summary>
        public static string Unit(PotionKind kind) { return kind == PotionKind.Combat ? "attacks" : "actions"; }

        public static string KindName(PotionKind kind) { return kind == PotionKind.Combat ? "Combat" : "Skilling"; }

        /// <summary>"+4% max hit".</summary>
        public static string Effect(PotionDef p)
        {
            string pct = "+" + Util.Format.Percent(p.Value);
            switch (p.Effect)
            {
                case PotionEffect.Accuracy: return pct + " accuracy";
                case PotionEffect.MaxHit: return pct + " max hit";
                case PotionEffect.Defence: return pct + " defence";
                case PotionEffect.Regen: return "Regain " + Util.Format.Percent(p.Value) + " of max HP a second";
                case PotionEffect.AllCombat: return pct + " accuracy, max hit and defence";
                case PotionEffect.Xp: return pct + " skilling XP";
                case PotionEffect.Speed: return pct + " skilling speed";
                case PotionEffect.Extra: return pct + " extra resource chance";
                case PotionEffect.Keep: return pct + " chance to keep materials";
                case PotionEffect.Carry: return "Leftover damage from a kill strikes the next monster";
                case PotionEffect.Phase: return "1 in " + OneIn(p.Value) + " enemy attacks passes through you";
                case PotionEffect.Fell: return "Monsters fall at " + Util.Format.Percent(p.Value) + " HP";
                case PotionEffect.Mirror: return "Your reflection does every " + OneIn(p.Value) + "th action free";
                case PotionEffect.Midas: return "What you gather also pays " + Util.Format.Percent(p.Value) + " of its price in coins";
                case PotionEffect.Star: return "Pets, wish orbs and rare drops are " + Util.Format.Percent(p.Value) + " likelier";
            }
            return p.Effect.ToString();
        }

        /// <summary>"+4% max hit for 300 attacks"; a philter's sentence takes a comma: "Monsters fall at 10% HP, for 400 attacks".</summary>
        public static string Describe(PotionDef p) { return Effect(p) + (p.Philter ? ", for " : " for ") + p.Doses + " " + Unit(p.Kind); }

        /// <summary>Load fix-up: a slot whose potion is gone from the game, or of the wrong kind, is dropped. An empty slot
        /// (no potion, only its Auto-drink choice) stays, with no doses.</summary>
        public static void Normalize(GameContent c, GameState s)
        {
            foreach (var kind in new List<PotionKind>(s.Potions.Keys))
            {
                var p = s.Potions[kind];
                if (p.ItemId == null) { p.Doses = 0; continue; }
                var it = c.Item(p.ItemId);
                if (it == null || it.Potion == null || it.Potion.Kind != kind) { s.Potions.Remove(kind); continue; }
                if (p.Doses < 0) p.Doses = 0;
                if (p.Doses > it.Potion.Doses) p.Doses = it.Potion.Doses;
            }
        }
    }
}
