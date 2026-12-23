using System;
using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>How risky a fight is at your current stats (<see cref="CombatFormulas.ThreatOf"/>).</summary>
    public enum Threat { Trivial, Easy, Fair, Hard, Deadly }

    /// <summary>A monster's combat level against yours (<see cref="CombatFormulas.MatchupOf"/>): at or below you, a
    /// little above, or well above.</summary>
    public enum Matchup { Within, Stretch, Beyond }

    /// <summary>
    /// What your gear gives a fight right now, read once: the style (the weapon's), its stance, the gear totals for
    /// that style and the ammo the next attack uses. <see cref="CombatFormulas"/> takes one so a fight (or a panel of
    /// monster cards) reads the gear once instead of once per formula. Levels, talents and the shop are read live.
    /// </summary>
    public struct CombatLoadout
    {
        public string Style;
        /// <summary>The stance picked for <see cref="Style"/>, or null (plain attacks).</summary>
        public StanceDef Stance;
        public GearTotals Gear;
        /// <summary>The spell the next attack casts (Sorcery, picked, glyphs in the bank), or null.</summary>
        public SpellDef Spell;
        /// <summary>The arrow the next shot fires (Archery, in the bank), or null.</summary>
        public ItemDef Arrow;
        /// <summary>Chance an attack uses no ammo (the weapon's <see cref="EquipStats.FreeAmmo"/>, a set's <see cref="GearEffect.Thrift"/>).</summary>
        public double FreeAmmo;
        /// <summary>Your armour tier (<see cref="ArmourTiers.Of"/>).</summary>
        public int ArmourTier;
        /// <summary>What your gear adds (<see cref="GearEffects"/>): critical chance, bleeding, a harder first hit, slower monsters.</summary>
        public double Crit, Bleed, Ambush, Chill;

        public static CombatLoadout Of(GameContent c, GameState s) { return Of(c, s, true); }

        /// <param name="ammo">False leaves out what only your own attacks need: Spell, Arrow and what gear adds to a hit (for a monster's swing at you).</param>
        internal static CombatLoadout Of(GameContent c, GameState s, bool ammo)
        {
            var lo = new CombatLoadout { Style = CombatStyle.Of(c, s) };
            lo.Stance = Stances.Picked(s, lo.Style);
            lo.Gear = Lemrov.Gear.Totals(c, s, lo.Style);
            lo.ArmourTier = ArmourTiers.Of(c, s);
            lo.Chill = GearEffects.Of(c, s, GearEffect.Chill);
            if (ammo)
            {
                lo.Spell = Spells.Casting(c, s, lo.Style);
                lo.Arrow = Arrows.Firing(c, s);
                var held = c.Item(Lemrov.Gear.Worn(s, EquipSlot.Weapon));
                lo.FreeAmmo = (held != null && held.Equip != null ? held.Equip.FreeAmmo : 0) + GearEffects.Of(c, s, GearEffect.Thrift);
                lo.Crit = GearEffects.Of(c, s, GearEffect.Crit);
                lo.Bleed = GearEffects.Of(c, s, GearEffect.Bleed) + (lo.Arrow != null ? lo.Arrow.Arrow.Bleed : 0);
                lo.Ambush = GearEffects.Of(c, s, GearEffect.Ambush);
            }
            return lo;
        }
    }

    /// <summary>Player and monster stats derived from levels and worn gear (<see cref="Gear"/>). Each formula that reads
    /// your gear also takes a <see cref="CombatLoadout"/> read once by the caller.</summary>
    public static class CombatFormulas
    {
        public static int PlayerMaxHp(int hitpointsLevel) { return GameRules.StartingHp + (Math.Max(1, hitpointsLevel) - 1) * GameRules.HpPerHitpointsLevel; }
        public static int PlayerMaxHit(int meleeLevel, int gearStrength = 0) { return 10 + (int)Math.Floor(meleeLevel * 1.3) + gearStrength; }
        /// <summary>Accuracy or evasion rating: level, scaled by a gear bonus (+64 doubles it). Monsters have no bonus.</summary>
        public static double Rating(int level, int bonus = 0) { return (level + 8) * (64.0 + bonus); }

        public static double HitChance(double accuracy, double evasion)
        {
            if (accuracy > evasion) return 1 - (evasion + 2) / (2 * (accuracy + 1));
            return accuracy / (2 * (evasion + 1));
        }

        static double Talent(GameContent c, GameState s, string style, TalentEffect effect) { return Talents.Bonus(c, s, style, effect); }

        /// <summary>Your max hit now: the style's level plus gear (plus the spell cast or arrow fired, if any), times the style's damage and its skill tree
        /// (and the weakness bonus against <c>vs</c>, if it is weak to your style).</summary>
        public static int PlayerMaxHit(GameContent c, GameState s) { return PlayerMaxHit(c, s, CombatLoadout.Of(c, s)); }

        public static int PlayerMaxHit(GameContent c, GameState s, CombatLoadout lo, MonsterDef vs = null)
        {
            string style = lo.Style;
            var sp = lo.Spell;
            var ar = lo.Arrow;
            int flat = PlayerMaxHit(s.Level(style), lo.Gear.Strength) + (sp != null ? sp.MaxHit : 0) + (ar != null ? ar.Arrow.MaxHit : 0);
            double blessed = (1 + Devotion.Bonus(c, s, BlessingKind.Damage, null)) // Korrath's blessing
                * (1 + Potions.Bonus(c, s, PotionEffect.MaxHit)); // a combat potion
            return (int)Math.Floor(flat * CombatStyle.DamageMultiplier(style) * Stances.DamageOf(lo.Stance) * (1 + Talent(c, s, style, TalentEffect.MaxHit))
                * CombatStyle.WeaknessMultiplier(vs, style) * blessed * (1 + Home.RibbonBonus(c, s, vs)) * (1 + Slayer.CharmBonus(c, s, vs)) + 1e-9);
        }

        /// <summary>Seconds between your attacks on this monster: your speed, or its speed in the Cautious stance
        /// (you only strike back after it attacks).</summary>
        public static double AttackSecondsVs(GameContent c, GameState s, MonsterDef m)
        {
            string style = CombatStyle.Of(c, s);
            var stance = Stances.Picked(s, style);
            return Stances.CounterOf(stance) ? MonsterAttackSeconds(c, s, m) : AttackSeconds(c, s, style, stance);
        }

        public static double AttackSecondsVs(GameContent c, GameState s, MonsterDef m, CombatLoadout lo)
        {
            return Stances.CounterOf(lo.Stance) ? MonsterAttackSeconds(m, lo) : AttackSeconds(c, s, lo);
        }

        /// <summary>Seconds between this monster's attacks (slowed by the Sniper shot stance and gear).</summary>
        public static double MonsterAttackSeconds(GameContent c, GameState s, MonsterDef m) { return MonsterAttackSeconds(m, Stances.Active(c, s), GearEffects.Of(c, s, GearEffect.Chill)); }

        public static double MonsterAttackSeconds(MonsterDef m, CombatLoadout lo) { return MonsterAttackSeconds(m, lo.Stance, lo.Chill); }

        /// <summary>Gear doesn't slow a monster you wait for (Cautious): you'd only strike back less often.</summary>
        internal static double MonsterAttackSeconds(MonsterDef m, StanceDef stance, double chill)
        {
            return m.AttackSeconds * Stances.MonsterSlowOf(stance) * (Stances.CounterOf(stance) ? 1 : 1 + chill);
        }

        /// <summary>Seconds from a kill to the next monster: <see cref="GameRules.MonsterRespawnSeconds"/>, less what your boots save.</summary>
        public static double RespawnSeconds(GameContent c, GameState s)
        {
            return Math.Max(GameRules.MinRespawnSeconds, GameRules.MonsterRespawnSeconds - GearEffects.Of(c, s, GearEffect.Haste));
        }

        /// <summary>Chance a kill drops its loot twice: the Loot talent, Morvaine's blessing and gear.</summary>
        public static double DoubleLootChance(GameContent c, GameState s, string style)
        {
            return Talent(c, s, style, TalentEffect.Loot) + Devotion.Bonus(c, s, BlessingKind.Loot, null) + GearEffects.Of(c, s, GearEffect.Loot);
        }

        /// <summary>Chance each of your attacks hits this monster (the style's level and gear accuracy vs its Defence;
        /// more if it is weak to your style).</summary>
        public static double PlayerHitChance(GameContent c, GameState s, MonsterDef m) { return PlayerHitChance(c, s, m, CombatLoadout.Of(c, s)); }

        public static double PlayerHitChance(GameContent c, GameState s, MonsterDef m, CombatLoadout lo)
        {
            string style = lo.Style;
            var sp = lo.Spell;
            var ar = lo.Arrow;
            double acc = Rating(s.Level(style), lo.Gear.Accuracy + (sp != null ? sp.Accuracy : 0) + (ar != null ? ar.Arrow.Accuracy : 0)) * (1 + Talent(c, s, style, TalentEffect.Accuracy))
                * CombatStyle.WeaknessMultiplier(m, style) * (1 + Potions.Bonus(c, s, PotionEffect.Accuracy));
            return HitChance(acc, Rating(m.DefenceLevel));
        }

        /// <summary>Share of each of this monster's hits your armour soaks: gear defence / (defence +
        /// <see cref="GameRules.ArmourSoakPerLevel"/> x its combat level).</summary>
        public static double DamageReduction(GameContent c, GameState s, MonsterDef m) { return DamageReduction(CombatLoadout.Of(c, s, false), m); }

        public static double DamageReduction(CombatLoadout lo, MonsterDef m)
        {
            double d = Math.Max(0, lo.Gear.Defence);
            return d / (d + GameRules.ArmourSoakPerLevel * m.CombatLevel);
        }

        /// <summary>The most one of its hits does to you: its max hit less what your armour soaks
        /// (<see cref="DamageReduction"/>); at least 1.</summary>
        public static int MonsterMaxHit(GameContent c, GameState s, MonsterDef m) { return MonsterMaxHit(m, CombatLoadout.Of(c, s, false)); }

        public static int MonsterMaxHit(MonsterDef m, CombatLoadout lo)
        {
            return Math.Max(1, (int)Math.Floor(m.MaxHit * (1 - DamageReduction(lo, m)) + 1e-9));
        }

        /// <summary>Share of its max hit a monster's hit is at least: <see cref="GameRules.MinHitShareLow"/> at combat
        /// level 1, rising to <see cref="GameRules.MinHitShareHigh"/> at 99.</summary>
        public static double MinHitShare(MonsterDef m)
        {
            double t = Math.Max(0, Math.Min(1, (m.CombatLevel - 1) / (double)(XpTable.MaxLevel - 1)));
            return GameRules.MinHitShareLow + (GameRules.MinHitShareHigh - GameRules.MinHitShareLow) * t;
        }

        /// <summary>The least one of its hits does to you (a share of <see cref="MonsterMaxHit"/>); at least 1.</summary>
        public static int MonsterMinHit(GameContent c, GameState s, MonsterDef m) { return MonsterMinHit(m, CombatLoadout.Of(c, s, false)); }

        public static int MonsterMinHit(MonsterDef m, CombatLoadout lo)
        {
            int max = MonsterMaxHit(m, lo);
            return Math.Max(1, Math.Min(max, (int)Math.Floor(max * MinHitShare(m) + 1e-9)));
        }

        /// <summary>Chance each of its swings hits you (its Attack vs your combat level and gear defence).</summary>
        public static double MonsterHitChance(GameContent c, GameState s, MonsterDef m) { return MonsterHitChance(c, s, m, CombatLoadout.Of(c, s, false)); }

        public static double MonsterHitChance(GameContent c, GameState s, MonsterDef m, CombatLoadout lo)
        {
            double eva = Rating(CombatStyle.Level(s), lo.Gear.Defence) * (1 + Talent(c, s, lo.Style, TalentEffect.Evasion) + Stances.EvasionOf(lo.Stance)) * (1 + Potions.Bonus(c, s, PotionEffect.Defence));
            return HitChance(Rating(m.AttackLevel), eva) * (1 - Potions.Bonus(c, s, PotionEffect.Phase)); // Mist: some pass right through
        }

        /// <summary>Seconds between your attacks: the style's speed, cut by its skill tree and its shop training
        /// (Melee, Archery or Sorcery Training).</summary>
        public static double AttackSeconds(GameContent c, GameState s)
        {
            string style = CombatStyle.Of(c, s);
            return AttackSeconds(c, s, style, Stances.Picked(s, style));
        }

        public static double AttackSeconds(GameContent c, GameState s, CombatLoadout lo) { return AttackSeconds(c, s, lo.Style, lo.Stance); }

        /// <summary>As <see cref="AttackSeconds(GameContent, GameState)"/>, for a given style (the shop shows each style's swing).</summary>
        public static double AttackSeconds(GameContent c, GameState s, string style)
        {
            return AttackSeconds(c, s, style, Stances.Active(c, s)); // the stance of the style you fight with
        }

        /// <summary>The swing of a style with a stance (null: plain attacks).</summary>
        internal static double AttackSeconds(GameContent c, GameState s, string style, StanceDef stance)
        {
            return Math.Max(GameRules.MinAttackSeconds, CombatStyle.AttackSeconds(style, s.Level(style)) * Stances.SpeedOf(stance)
                * (1 - Math.Min(GameRules.MaxTalentSpeed, Talent(c, s, style, TalentEffect.Speed))) / SkillBoosts.Of(c, s, style).SpeedMultiplier);
        }

        /// <summary>Chance a hit is critical (skill tree and gear).</summary>
        public static double CritChance(GameContent c, GameState s) { return CritChance(c, s, CombatLoadout.Of(c, s)); }

        public static double CritChance(GameContent c, GameState s, CombatLoadout lo) { return Math.Min(1, Talent(c, s, lo.Style, TalentEffect.Crit) + lo.Crit); }

        /// <summary>Damage of a critical hit.</summary>
        public static int CritHit(GameContent c, GameState s) { return CritHit(c, s, CombatLoadout.Of(c, s)); }

        public static int CritHit(GameContent c, GameState s, CombatLoadout lo, MonsterDef vs = null) { return (int)Math.Floor(PlayerMaxHit(c, s, lo, vs) * GameRules.CritDamage + 1e-9); }

        /// <summary>Average damage of an attack that hits (before the monster's remaining HP caps it).</summary>
        public static double AverageHit(GameContent c, GameState s) { return AverageHit(c, s, CombatLoadout.Of(c, s)); }

        public static double AverageHit(GameContent c, GameState s, CombatLoadout lo, MonsterDef vs = null)
        {
            double crit = CritChance(c, s, lo);
            return (1 - crit) * (1 + PlayerMaxHit(c, s, lo, vs)) / 2.0 + crit * CritHit(c, s, lo, vs);
        }

        /// <summary>A fight to warn about: one of its hits (after armour) can knock you out from where you eat
        /// (<see cref="GameRules.AutoEatThreshold"/>), or it hits more often than not and two max hits would.</summary>
        public static bool IsDangerous(GameContent c, GameState s, MonsterDef m) { return IsDangerous(c, s, m, CombatLoadout.Of(c, s, false)); }

        public static bool IsDangerous(GameContent c, GameState s, MonsterDef m, CombatLoadout lo)
        {
            double max = PlayerHealth.Max(c, s), hit = MonsterMaxHit(m, lo) * PlayerHealth.DamageTakenSteady(c, s);
            return hit >= max * PlayerHealth.AutoEatAt(c, s) || (MonsterHitChance(c, s, m, lo) > 0.5 && hit * 2 >= max);
        }

        /// <summary>True if food can't keep you up against it: on average it hurts you more per kill than the chosen
        /// food heals at one bite every <see cref="GameRules.EatSeconds"/>, or its hits between two bites can take you
        /// from the auto-eat line to 0 too often (the line is under <see cref="BurstMargin"/> standard deviations above
        /// the damage expected in that wait). With no food chosen, only the second.</summary>
        public static bool OutpacesFood(GameContent c, GameState s, MonsterDef m) { return OutpacesFood(c, s, m, CombatLoadout.Of(c, s)); }

        public static bool OutpacesFood(GameContent c, GameState s, MonsterDef m, CombatLoadout lo)
        {
            double heal = PlayerHealth.FoodHeal(c, s, c.Item(s.FoodItemId));
            if (heal > 0 && HpLostPerKill(c, s, m, lo) > heal * SecondsPerKill(c, s, m, lo) / GameRules.EatSeconds) return true;
            double p = MonsterHitChance(c, s, m, lo), cut = PlayerHealth.DamageTakenSteady(c, s);
            double lo1 = MonsterMinHit(m, lo) * cut, hi = MonsterMaxHit(m, lo) * cut;
            double mean1 = (lo1 + hi) / 2, sq = ((hi - lo1) * (hi - lo1)) / 12 + mean1 * mean1; // one hit: uniform lo..hi
            double swings = Math.Ceiling(GameRules.EatSeconds / MonsterAttackSeconds(m, lo) - 1e-9);
            double mean = swings * p * mean1, sd = Math.Sqrt(swings * (p * sq - p * p * mean1 * mean1));
            double line = PlayerHealth.Max(c, s) * PlayerHealth.AutoEatAt(c, s);
            return sd > 0 && (line - mean) / sd < BurstMargin;
        }

        /// <summary>How many standard deviations of damage the auto-eat line must hold over one wait between bites
        /// (<see cref="OutpacesFood"/>). Under it, an hour of fighting usually ends in a death.</summary>
        public const double BurstMargin = 2.5;

        /// <summary>How many levels above yours a monster's combat level can be and still count as a <see cref="Matchup.Stretch"/>.</summary>
        public const int StretchLevels = 10;

        /// <summary>The level-only guide on a monster card: its <see cref="MonsterDef.CombatLevel"/> against your
        /// <see cref="CombatStyle.Level"/>. At or below yours you can take it on; up to <see cref="StretchLevels"/> above
        /// is a stretch (gear and food); beyond that, train first. <see cref="ThreatOf"/> is the exact read.</summary>
        public static Matchup MatchupOf(GameState s, MonsterDef m)
        {
            int gap = m.CombatLevel - CombatStyle.Level(s);
            return gap <= 0 ? Matchup.Within : gap <= StretchLevels ? Matchup.Stretch : Matchup.Beyond;
        }

        /// <summary>How risky a monster is at your current stats, for the card's tag: Deadly if <see cref="IsDangerous"/>,
        /// it <see cref="OutpacesFood"/> or you can't hurt it; otherwise by the HP food must make up per kill (<see cref="HpLostPerKill"/>) as a share
        /// of your max HP: none = Trivial, under 8% = Easy, under 35% = Fair, more = Hard.</summary>
        public static Threat ThreatOf(GameContent c, GameState s, MonsterDef m) { return ThreatOf(c, s, m, CombatLoadout.Of(c, s)); }

        public static Threat ThreatOf(GameContent c, GameState s, MonsterDef m, CombatLoadout lo)
        {
            if (IsDangerous(c, s, m, lo)) return Threat.Deadly;
            double lost = HpLostPerKill(c, s, m, lo);
            if (double.IsInfinity(lost) || OutpacesFood(c, s, m, lo)) return Threat.Deadly;
            if (lost <= 0) return Threat.Trivial;
            double share = lost / Math.Max(1, PlayerHealth.Max(c, s));
            if (share < 0.08) return Threat.Easy;
            if (share < 0.35) return Threat.Fair; // no HP regen: a fight at your level in its tier's armour costs ~25-32%
            return Threat.Hard;
        }

        /// <summary>Average seconds per kill at your current stats, respawn included (no clicks).</summary>
        public static double SecondsPerKill(GameContent c, GameState s, MonsterDef m) { return SecondsPerKill(c, s, m, CombatLoadout.Of(c, s)); }

        public static double SecondsPerKill(GameContent c, GameState s, MonsterDef m, CombatLoadout lo)
        {
            double perSwing = PlayerHitChance(c, s, m, lo) * AverageHit(c, s, lo, m)
                * (1 + Abilities.DamageBonus(c, s, lo.Style, AttackSeconds(c, s, lo))) // the rotation's extra damage
                * (1 + lo.Bleed); // barbed arrows, gear
            if (perSwing <= 0) return double.PositiveInfinity;
            double hp = Math.Max(1, m.Hitpoints - Potions.FellAt(c, s, m) - lo.Ambush * AverageHit(c, s, lo, m)); // Void: the last of it falls away; the first hit does more
            double swings = hp / perSwing;
            if (Potions.Bonus(c, s, PotionEffect.Carry) <= 0) swings = Math.Ceiling(swings); // Storm: no blow goes to waste, so no rounding up
            // Cautious: you attack once per monster attack, so its speed is yours (AttackSecondsVs).
            return swings * AttackSecondsVs(c, s, m, lo) + RespawnSeconds(c, s);
        }

        /// <summary>Average damage this monster deals you per kill at your current stats (its hits while it's alive).</summary>
        public static double DamageTakenPerKill(GameContent c, GameState s, MonsterDef m) { return DamageTakenPerKill(c, s, m, CombatLoadout.Of(c, s)); }

        public static double DamageTakenPerKill(GameContent c, GameState s, MonsterDef m, CombatLoadout lo)
        {
            double kill = SecondsPerKill(c, s, m, lo);
            if (double.IsInfinity(kill)) return double.PositiveInfinity;
            double alive = Math.Max(0, kill - RespawnSeconds(c, s));
            double swings = alive / MonsterAttackSeconds(m, lo) * (1 - Abilities.SkipShare(c, s, lo.Style, AttackSeconds(c, s, lo), MonsterAttackSeconds(m, lo)));
            return swings * MonsterHitChance(c, s, m, lo) * (MonsterMinHit(m, lo) + MonsterMaxHit(m, lo)) / 2.0 * PlayerHealth.DamageTakenSteady(c, s);
        }

        /// <summary>Average HP food must make up per kill: <see cref="DamageTakenPerKill"/> minus what a regen potion
        /// heals over the kill (respawn included). 0 if you out-heal it.</summary>
        public static double HpLostPerKill(GameContent c, GameState s, MonsterDef m) { return HpLostPerKill(c, s, m, CombatLoadout.Of(c, s)); }

        public static double HpLostPerKill(GameContent c, GameState s, MonsterDef m, CombatLoadout lo)
        {
            double taken = DamageTakenPerKill(c, s, m, lo);
            if (double.IsInfinity(taken)) return taken;
            double regen = PlayerHealth.RegenPerSecond(c, s) * SecondsPerKill(c, s, m, lo);
            return Math.Max(0, taken - regen);
        }

        /// <summary>About how many kills of <paramref name="m"/> the chosen food in the bank lasts (whole).
        /// Infinity if you don't lose HP there; 0 with no food.</summary>
        public static double KillsOnFood(GameContent c, GameState s, MonsterDef m)
        {
            var food = c.Item(s.FoodItemId);
            long n = food != null ? s.Bank.Count(food.Id) : 0;
            if (n <= 0 || food.Heal <= 0) return 0;
            double lost = HpLostPerKill(c, s, m);
            if (lost <= 0) return double.PositiveInfinity;
            return Math.Floor(n * PlayerHealth.FoodValue(c, s, food) / lost);
        }

        /// <summary>XP per point of damage dealt (HP is on the x10 scale): to the style's skill and half that to Hitpoints.</summary>
        public const double StyleXpPerDamage = 0.4;
        public const double HitpointsXpPerDamage = 0.2;

        /// <summary>Total XP (style + hitpoints) for one kill, before pets, totems and talents. Damage is capped at
        /// the monster's remaining HP (what a Void Philter fells counts as dealt), so every kill deals exactly its Hitpoints.</summary>
        public static double XpPerKill(MonsterDef m) { return m.Hitpoints * (StyleXpPerDamage + HitpointsXpPerDamage); }
    }

    /// <summary>
    /// Idle combat in the style of your weapon (<see cref="CombatStyle"/>): player and monster swing on their own timers until one dies. Killed monsters
    /// drop loot into the bank and respawn; on death the fight stops and HP refills.
    /// Ticking is exact for any dt (events are processed in time order), so offline uses it as-is.
    /// </summary>
    public sealed class CombatAction : GameAction
    {
        /// <summary>The one you fight now. A dungeon run moves on to the next as each new one shows up.</summary>
        public MonsterDef Monster { get; private set; }
        /// <summary>The dungeon this is a run of, or null.</summary>
        public readonly DungeonDef Dungeon;
        /// <summary>Which fight of the run this is, from 0 (the boss comes last); -1 = between two runs, or on the way in.</summary>
        public int Fight { get; private set; }
        /// <summary>Runs cleared since this fight started.</summary>
        public int Runs { get; private set; }
        /// <summary>The chest opened last, while you wait for the next run to start; else null.</summary>
        public DungeonRun OpenedChest { get; private set; }
        /// <summary>Started from the Slayer page: goes on to the next poster when a task is done (Game.SlayerFollow).</summary>
        public readonly bool ForSlayer;
        double playerTimer;   // seconds until the player's next swing
        double monsterTimer;  // seconds until the monster's next swing
        double respawnTimer;  // > 0 while waiting for the next spawn
        public double MonsterHp { get; private set; }
        /// <summary>This monster is a giant (Divination's Ill Omen): more health, and as many times the loot when it falls. The omen is
        /// only used up then, so leaving or dying loses nothing.</summary>
        public bool Giant { get; private set; }
        /// <summary>The health this monster came with (a giant's is several times its kind's).</summary>
        public double MonsterMaxHp { get { return Monster.Hitpoints * (Giant ? GiantHealth : 1); } }
        double GiantHealth { get { var o = IllOmen; return o == null ? 1 : o.Omen.Health; } }
        NodeDef IllOmen { get { foreach (var n in Omens.All(Game.Content)) if (n.Omen.Kind == OmenKind.Giant) return n; return null; } }
        /// <summary>Kills since this fight started (live and offline).</summary>
        public int Kills { get; private set; }

        // Abilities (Abilities.cs): seconds left on each cooldown, enemy attacks to skip (stun), the bleed running on
        // the enemy, and Battle Cry's boost. Not saved: a reloaded fight starts with every ability ready.
        readonly Dictionary<string, double> cooldowns = new Dictionary<string, double>();
        readonly List<AbilityDef> rotation = new List<AbilityDef>();
        readonly List<string> cooling = new List<string>();
        int stuns;
        double bleedLeft, bleedPerSecond, bleedCarry, cryLeft, cryPower;
        double barbs, barbPerSecond; // damage barbed arrows and gear still owe, and how fast it bleeds out
        // Hunter's Mark (more damage taken), Barrage (quicker attacks left, how much quicker) and Ward (hits absorbed).
        double markLeft, markPower, hastePower;
        int hasteShots, wardHits;
        bool hastedSwing; // the swing now running is a quicker one (for the swing bar)
        bool undyingUsed; // Undying saved you from this monster already
        // Storm Philter: between two monsters, the killing blow's leftover damage, which strikes the next; with one up, what it did
        // to that one (so your own first hit on it still counts as the first).
        int spill;
        double eatTimer; // seconds until you can take another bite (GameRules.EatSeconds); not saved

        /// <summary>Seconds until you can eat again in this fight (0 = now).</summary>
        public double EatCooldownLeft { get { return Math.Max(0, eatTimer); } }

        /// <summary>A bite was taken: the next waits <see cref="GameRules.EatSeconds"/>.</summary>
        internal void Ate() { eatTimer = GameRules.EatSeconds; }

        /// <summary>Auto-eat (and Steady Breath's after-kill bite when <paramref name="afterKill"/>), if a bite is ready.</summary>
        void TryEat(bool afterKill = false)
        {
            if (eatTimer > 0) return;
            if (PlayerHealth.AutoEat(Game) || (afterKill && PlayerHealth.RestEat(Game))) Ate();
        }

        /// <summary>Seconds until an ability can fire again (0 = ready).</summary>
        public double CooldownLeft(string abilityId)
        {
            double t;
            return abilityId != null && cooldowns.TryGetValue(abilityId, out t) ? Math.Max(0, t) : 0;
        }

        /// <summary>True while the enemy will skip its next attack (Shield Bash).</summary>
        public bool EnemyStunned { get { return stuns > 0; } }
        /// <summary>True while a bleed or burn runs on the enemy (Rend, Ignite, barbed arrows, gear).</summary>
        public bool EnemyBleeding { get { return (bleedLeft > 0 || barbs > 0) && MonsterAlive; } }
        /// <summary>True while the enemy is marked (Hunter's Mark).</summary>
        public bool EnemyMarked { get { return markLeft > 0 && MonsterAlive; } }
        /// <summary>Enemy hits your ward will still absorb (Ward).</summary>
        public int WardHits { get { return wardHits; } }
        /// <summary>Quicker attacks left (Barrage).</summary>
        public int HasteShots { get { return hasteShots; } }

        /// <summary>The ability your next swing fires, or null for a plain attack.</summary>
        public AbilityDef NextAbility { get { return PickAbility(CombatStyle.Of(Game.Content, Game.State)); } }

        public CombatAction(Game game, MonsterDef monster, double playerTimer, double monsterHp,
            double monsterTimer = -1, double respawnTimer = 0, DungeonDef dungeon = null, int fight = 0, bool slayer = false, int spill = 0, bool giant = false) : base(game)
        {
            Monster = monster;
            Dungeon = dungeon;
            Fight = dungeon != null ? fight : 0;
            ForSlayer = slayer;
            this.spill = Math.Max(0, spill);
            this.playerTimer = Math.Max(0, playerTimer);
            double monsterSwing = CombatFormulas.MonsterAttackSeconds(game.Content, game.State, monster);
            this.monsterTimer = monsterTimer >= 0 ? Math.Min(monsterTimer, monsterSwing) : monsterSwing;
            this.respawnTimer = Math.Max(0, Math.Min(respawnTimer, CombatFormulas.RespawnSeconds(game.Content, game.State)));
            Giant = giant && monsterHp > 0 && game.OmenUsesLeft(IllOmen) > 0;
            MonsterHp = monsterHp > 0 ? Math.Min(monsterHp, MonsterMaxHp) : monster.Hitpoints;
            PlayerHealth.Ensure(game.Content, game.State);
        }

        public override string Describe { get { return "Combat: " + (Dungeon != null ? Dungeon.Name : Monster.Name); } }
        public bool MonsterAlive { get { return respawnTimer <= 0; } }
        public double MaxHp { get { return PlayerHealth.Max(Game.Content, Game.State); } }
        /// <summary>Seconds between your attacks right now (style and skill tree).</summary>
        public double AttackSeconds { get { return CombatFormulas.AttackSeconds(Game.Content, Game.State); } }

        /// <summary>Seconds between the monster's attacks right now (Sniper shot slows it).</summary>
        public double MonsterAttackSeconds { get { return CombatFormulas.MonsterAttackSeconds(Game.Content, Game.State, Monster); } }

        /// <summary>0..1 through the player's swing.</summary>
        public double PlayerSwing01 { get { return Progress01; } }
        /// <summary>0..1 through the monster's swing (0 while respawning).</summary>
        public double MonsterSwing01 { get { return MonsterAlive ? 1 - Math.Min(1, monsterTimer / MonsterAttackSeconds) : 0; } }
        /// <summary>0..1 through the respawn wait (1 when alive).</summary>
        public double Respawn01 { get { return MonsterAlive ? 1 : 1 - Math.Min(1, respawnTimer / CombatFormulas.RespawnSeconds(Game.Content, Game.State)); } }

        /// <summary>Cautious stance: you only strike back after the monster attacks.</summary>
        public bool Countering { get { return Stances.Counter(Game.Content, Game.State); } }

        /// <summary>0..1 to your next attack (Cautious: to the monster's attack you answer).</summary>
        public override double Progress01
        {
            get { return Countering ? MonsterSwing01 : 1 - Math.Min(1, playerTimer / (AttackSeconds * (hastedSwing ? 1 - hastePower : 1))); }
        }

        // Swing times, stance and potion regen for Tick, read once and again only when Game.StatVersion moves (gear,
        // stance, talents, upgrades): the loop below asks for them at every step.
        bool timingValid;
        int timingVersion;
        double tickAttackSeconds, tickMonsterSeconds, tickRespawnSeconds, tickRegen;
        int tickFellAt;
        bool tickCounter;

        void Timing()
        {
            if (timingValid && timingVersion == Game.StatVersion) return;
            var c = Game.Content;
            var s = Game.State;
            string style = CombatStyle.Of(c, s);
            var stance = Stances.Picked(s, style);
            tickCounter = Stances.CounterOf(stance);
            tickAttackSeconds = CombatFormulas.AttackSeconds(c, s, style, stance);
            tickMonsterSeconds = CombatFormulas.MonsterAttackSeconds(Monster, stance, GearEffects.Of(c, s, GearEffect.Chill));
            tickRespawnSeconds = CombatFormulas.RespawnSeconds(c, s);
            tickRegen = PlayerHealth.RegenPerSecond(c, s);
            tickFellAt = Potions.FellAt(c, s, Monster);
            timingVersion = Game.StatVersion;
            timingValid = true;
        }

        double TickAttackSeconds { get { Timing(); return tickAttackSeconds; } }
        double TickMonsterSeconds { get { Timing(); return tickMonsterSeconds; } }
        double TickRespawnSeconds { get { Timing(); return tickRespawnSeconds; } }
        bool TickCountering { get { Timing(); return tickCounter; } }
        /// <summary>The HP this monster falls at (Void Philter), or 0.</summary>
        int TickFellAt { get { Timing(); return tickFellAt; } }

        /// <summary>Swings due within this many seconds land together.</summary>
        const double SameMoment = 1e-6;

        public override double Tick(double dt)
        {
            double remaining = dt;
            timingValid = false; // read afresh each tick (State may have been edited between ticks)
            // A quicker weapon put on mid-swing doesn't wait out the old one's time.
            playerTimer = Math.Min(playerTimer, TickAttackSeconds);
            monsterTimer = Math.Min(monsterTimer, TickMonsterSeconds);
            respawnTimer = Math.Min(respawnTimer, TickRespawnSeconds);
            while (remaining > 0 && Game.CurrentAction == this)
            {
                if (respawnTimer > 0)
                {
                    double s = Math.Min(remaining, respawnTimer);
                    respawnTimer -= s;
                    remaining -= s;
                    Game.ReaperMarkTick(s);
                    Regen(s);
                    Cool(s);
                    if (respawnTimer <= 0) Spawn();
                    continue;
                }
                // Cautious: your own timer stands still (full), you only strike back.
                bool countering = TickCountering;
                if (countering) playerTimer = TickAttackSeconds;
                double step = Math.Min(remaining, countering ? monsterTimer : Math.Min(playerTimer, monsterTimer));
                step = Math.Min(step, BledOutIn()); // it dies when the bleed gets it, not at the next swing
                if (!countering) playerTimer -= step;
                monsterTimer -= step;
                remaining -= step;
                // Before the attacks: a Mark left by a death in this step starts whole.
                Game.ReaperMarkTick(step);
                Regen(step);
                Cool(step);
                Bleed(step);
                if (Game.CurrentAction != this || !MonsterAlive) continue;
                // Both due at once: you first, however the time was cut up (SameMoment evens out rounding).
                if (playerTimer <= SameMoment) { playerTimer += TickAttackSeconds; PlayerAttack(false); Hasten(TickAttackSeconds); }
                if (Game.CurrentAction == this && MonsterAlive && monsterTimer <= SameMoment) { monsterTimer += TickMonsterSeconds; MonsterAttack(); }
            }
            double unused = Game.CurrentAction == this ? 0 : remaining;
            Game.State.Stats.Add(Stat.CombatSeconds, dt - unused);
            return unused;
        }

        public override void ActiveClick()
        {
            if (!MonsterAlive || Countering) return; // Cautious waits for the enemy
            double swing = AttackSeconds;
            double push = GameRules.ClickPush(swing);
            playerTimer = Math.Min(playerTimer, swing) - push;
            clicked += push;
            if (playerTimer <= 0) { playerTimer += swing; PlayerAttack(true); Hasten(swing); }
        }

        /// <summary>Barrage: the swing just started comes sooner while quicker attacks are left.</summary>
        void Hasten(double swing)
        {
            hastedSwing = hasteShots > 0;
            if (!hastedSwing) return;
            hasteShots--;
            playerTimer -= swing * hastePower;
        }

        /// <summary>Swing time skipped by clicks since the last attack (not real time spent).</summary>
        double clicked;

        void Regen(double seconds)
        {
            Timing();
            PlayerHealth.Regen(Game.Content, Game.State, tickRegen, seconds);
        }

        /// <summary>Ability cooldowns and Battle Cry run down.</summary>
        void Cool(double seconds)
        {
            if (eatTimer > 0) eatTimer -= seconds;
            if (cryLeft > 0) cryLeft = Math.Max(0, cryLeft - seconds);
            if (markLeft > 0) markLeft = Math.Max(0, markLeft - seconds);
            if (cooldowns.Count == 0) return;
            cooling.Clear();
            foreach (var kv in cooldowns) cooling.Add(kv.Key);
            foreach (var id in cooling)
            {
                double left = cooldowns[id] - seconds;
                if (left <= 0) cooldowns.Remove(id); else cooldowns[id] = left;
            }
        }

        /// <summary>The first ready ability of the style's rotation for a swing (Riposte waits for a miss), or null.</summary>
        AbilityDef PickAbility(string style)
        {
            Abilities.Rotation(Game.Content, Game.State, style, rotation);
            foreach (var a in rotation)
            {
                if (a.Kind == AbilityKind.Riposte || CooldownLeft(a.Id) > 0) continue;
                if (a.Kind == AbilityKind.Execute && MonsterHp > MonsterMaxHp * GameRules.ExecuteBelow) continue;
                return a;
            }
            return null;
        }

        /// <summary>The Riposte of the style's rotation if it is ready, else null.</summary>
        AbilityDef ReadyRiposte(string style)
        {
            Abilities.Rotation(Game.Content, Game.State, style, rotation);
            foreach (var a in rotation) if (a.Kind == AbilityKind.Riposte && CooldownLeft(a.Id) <= 0) return a;
            return null;
        }

        /// <summary>Rend's bleed, barbed arrows and gear that bleeds deal their damage over time (whole points; the rest carries over).</summary>
        void Bleed(double seconds)
        {
            if ((bleedLeft <= 0 && barbs <= 0) || !MonsterAlive) return;
            double t = Math.Min(seconds, Math.Max(0, bleedLeft));
            bleedLeft -= t;
            bleedCarry += t * bleedPerSecond * (markLeft > 0 ? 1 + markPower : 1);
            double barb = Math.Min(barbs, seconds * barbPerSecond); // a share of a hit, which counted any Mark already
            barbs -= barb;
            bleedCarry += barb;
            int dmg = (int)Math.Min(MonsterHp, Math.Floor(bleedCarry));
            if (dmg <= 0 && MonsterHp > TickFellAt) return;
            string style = CombatStyle.Of(Game.Content, Game.State);
            if (dmg > 0)
            {
                bleedCarry -= dmg;
                MonsterHp -= dmg;
                Dealt(style, dmg);
                Game.RaiseHit(new CombatHitInfo { ByPlayer = true, MonsterId = Monster.Id, StyleId = style, Hit = true, Damage = dmg, Bleed = true });
            }
            Fell(style);
            if (MonsterHp <= 0) Killed(style);
        }

        /// <summary>Void Philter: a monster this low has the rest of its HP fall away. It counts as damage dealt, so a kill is worth
        /// the same XP.</summary>
        void Fell(string style)
        {
            if (MonsterHp <= 0 || MonsterHp > TickFellAt) return;
            int rest = (int)Math.Ceiling(MonsterHp);
            MonsterHp = 0;
            Dealt(style, rest);
            Game.RaiseHit(new CombatHitInfo { ByPlayer = true, MonsterId = Monster.Id, StyleId = style, Hit = true, Damage = rest, Fell = true });
        }

        /// <summary>Storm Philter: the last kill's leftover damage strikes the monster that just came. What even that one's HP doesn't
        /// take goes on to the one after.</summary>
        void Spill()
        {
            string style = CombatStyle.Of(Game.Content, Game.State);
            int dmg = (int)Math.Min(MonsterHp, spill), left = spill - dmg;
            spill = dmg;
            MonsterHp -= dmg;
            Dealt(style, dmg);
            Game.RaiseHit(new CombatHitInfo { ByPlayer = true, MonsterId = Monster.Id, StyleId = style, Hit = true, Damage = dmg, Spill = true });
            if (MonsterHp <= 0) Killed(style, left);
        }

        /// <summary>Seconds until the bleeding alone kills the enemy, or infinity if it stops first.</summary>
        double BledOutIn()
        {
            if (bleedLeft <= 0 && barbs <= 0) return double.PositiveInfinity;
            double need = MonsterHp - TickFellAt - bleedCarry;
            double a = Math.Max(0, bleedLeft), wound = bleedPerSecond * (markLeft > 0 ? 1 + markPower : 1);
            double b = barbs > 0 ? barbs / barbPerSecond : 0;
            double both = Math.Min(a, b), done = both * (wound + barbPerSecond);
            const double after = 1e-9; // just past it, so rounding can't leave a sliver
            if (done >= need) return Math.Max(0, need) / (wound + barbPerSecond) + after;
            double rate = a > b ? wound : barbPerSecond; // the one that runs longer
            return rate > 0 && done + (Math.Max(a, b) - both) * rate >= need ? both + (need - done) / rate + after : double.PositiveInfinity;
        }

        /// <summary>XP, statistics and proficiency for damage dealt.</summary>
        void Dealt(string style, int dmg)
        {
            var c = Game.Content;
            var st = Game.State;
            Game.AddXp(style, dmg * CombatFormulas.StyleXpPerDamage * (1 + Talents.Bonus(c, st, style, TalentEffect.Xp)));
            Game.AddXp(SkillIds.Hitpoints, dmg * CombatFormulas.HitpointsXpPerDamage);
            Game.AddStyleProficiency(style, dmg * GameRules.ProficiencyPerDamage);
            st.Stats.Add(Stat.DamageDealt, dmg);
        }

        void Spawn()
        {
            respawnTimer = 0;
            if (Dungeon != null)
            {
                // The next fight of the run; after the chest (or the way in), the first.
                Fight = Fight + 1 < Dungeons.FightsInRun(Game.State, Dungeon) ? Fight + 1 : 0;
                Monster = Game.Content.Monster(Dungeon.MonsterAt(Fight));
                OpenedChest = null;
                timingValid = false; // each monster swings at its own pace
            }
            Giant = Game.IllOmenFor(Monster, Dungeon) != null;
            MonsterHp = MonsterMaxHp;
            monsterTimer = TickMonsterSeconds;
            undyingUsed = false;
            if (spill > 0) Spill();
        }

        /// <summary>Uses the attack's ammo (hit or miss): the spell's glyphs or an arrow, <paramref name="times"/> over
        /// (an ability's <see cref="AbilityDef.Ammo"/>); short of it, as much as there is. A horn weapon takes none now and
        /// then (<paramref name="free"/>: the chance, rolled per arrow or cast).</summary>
        void UseAmmo(SpellDef spell, ItemDef arrow, int times, double free)
        {
            var st = Game.State;
            for (int i = 0; i < times; i++)
            {
                if (free > 0 && (spell != null || arrow != null) && Game.Rng.NextDouble() < free) { st.Stats.Add(Stat.AmmoSaved, 1); continue; }
                if (spell != null && st.Bank.TryRemoveAll(spell.Glyphs)) st.Stats.Add(Stat.SpellsCast, 1);
                if (arrow != null && st.Bank.TryRemove(arrow.Id, 1)) st.Stats.Add(Stat.ArrowsFired, 1);
            }
        }

        /// <param name="counter">A Cautious strike back after a monster attack: timed by the monster's swing.</param>
        /// <param name="forced">An ability that fires by itself (Riposte); else the rotation picks one for the swing.</param>
        void PlayerAttack(bool fromClick, bool counter = false, AbilityDef forced = null)
        {
            if (!MonsterAlive) return;
            var st = Game.State;
            var c = Game.Content;
            // Archery and Sorcery need ammo: out of it, the fight stops (and says why) instead of swinging for nothing.
            string noAmmo = Game.AmmoProblem();
            if (noAmmo != null) { Game.StopAction(noAmmo); return; }
            Game.RefillPotion(PotionKind.Combat); // a potion brewed since the last one ran out
            // Your gear, read once for the whole attack.
            var lo = CombatLoadout.Of(c, st);
            string style = lo.Style;
            // Real seconds this attack took: clicks skip time, so they don't add pet or wish orb chance (as in SkillAction).
            double swing = forced != null ? 0 : Math.Max(0, (counter ? CombatFormulas.MonsterAttackSeconds(Monster, lo) : CombatFormulas.AttackSeconds(c, st, lo)) - clicked);
            if (forced == null) clicked = 0;
            var ab = forced ?? PickAbility(style);
            if (ab != null)
            {
                cooldowns[ab.Id] = ab.Cooldown;
                st.Stats.Add(Stat.AbilitiesUsed, 1);
            }
            var kind = ab != null ? ab.Kind : AbilityKind.Strike;
            bool multiplies = ab != null && (kind == AbilityKind.Strike || kind == AbilityKind.Flurry || kind == AbilityKind.Riposte
                || kind == AbilityKind.Execute || kind == AbilityKind.SureHit || kind == AbilityKind.Drain);
            double power = multiplies ? ab.Power : 1;
            double boost = 1 + (cryLeft > 0 ? cryPower : 0); // Battle Cry: accuracy and max hit
            double marked = markLeft > 0 ? 1 + markPower : 1; // Hunter's Mark: damage only
            // Flurry: several hits; Hunter's Mark: none (it marks instead of shooting).
            int swings = ab == null ? 1 : kind == AbilityKind.Flurry ? Math.Max(1, ab.Hits) : kind == AbilityKind.Mark ? 0 : 1;
            double chance = ab != null && kind == AbilityKind.SureHit ? 1 : Math.Min(1, CombatFormulas.PlayerHitChance(c, st, Monster, lo) * boost);
            // The ammo's bonus is in chance; the max hit below still sees it, so it is used up after the damage roll.
            var spell = lo.Spell;
            var arrow = lo.Arrow;
            int left = 0; // Storm: the killing blow's damage past the monster's last HP
            for (int n = 0; n < swings && MonsterHp > 0; n++)
            {
                var hit = new CombatHitInfo { ByPlayer = true, MonsterId = Monster.Id, StyleId = style, Counter = counter, Hit = Game.Rng.NextDouble() < chance,
                    AbilityId = ab != null ? ab.Id : null };
                if (hit.Hit)
                {
                    // Talent rolls only happen once the talent is bought, so a fight without talents rolls as before.
                    double crit = CombatFormulas.CritChance(c, st, lo);
                    hit.Crit = crit > 0 && Game.Rng.NextDouble() < crit;
                    int max = CombatFormulas.PlayerMaxHit(c, st, lo, Monster);
                    int rolled = hit.Crit ? CombatFormulas.CritHit(c, st, lo, Monster) : Game.Rng.Range(1, max);
                    double first = MonsterHp >= MonsterMaxHp - spill ? 1 + lo.Ambush : 1; // unhurt (by you): your first hit on it
                    if (power * boost * marked * first != 1) rolled = Math.Max(1, (int)Math.Round(rolled * power * boost * marked * first));
                    hit.Damage = (int)Math.Min(MonsterHp, rolled);
                    MonsterHp -= hit.Damage;
                    Dealt(style, hit.Damage);
                    if (MonsterHp <= 0) left = (int)Math.Floor((rolled - hit.Damage) * Potions.Bonus(c, st, PotionEffect.Carry) + 1e-9);
                    if (lo.Bleed > 0)
                    {
                        barbs += hit.Damage * lo.Bleed;
                        barbPerSecond = barbs / GameRules.BarbSeconds;
                    }
                    if (hit.Crit) st.Stats.Add(Stat.Crits, 1);
                    double leech = Talents.Bonus(c, st, style, TalentEffect.Lifesteal) + (kind == AbilityKind.Drain && ab != null ? GameRules.DrainShare : 0)
                        + GearEffects.Of(c, st, GearEffect.Leech);
                    if (leech > 0)
                    {
                        double before = st.PlayerHp;
                        st.PlayerHp = Math.Min(PlayerHealth.Max(c, st), st.PlayerHp + hit.Damage * leech);
                        st.Stats.Add(Stat.HpLeeched, st.PlayerHp - before);
                    }
                    if (ab != null && ab.Kind == AbilityKind.Stun) stuns = 1;
                    if (ab != null && ab.Kind == AbilityKind.Bleed && ab.Duration > 0)
                    {
                        bleedLeft = ab.Duration;
                        bleedPerSecond = ab.Power * max / ab.Duration;
                    }
                }
                st.Stats.Add(hit.Hit ? Stat.Hits : Stat.Misses, 1);
                Game.RaiseHit(hit);
                if (hit.Hit) Fell(style);
            }
            if (ab != null && kind == AbilityKind.BattleCry) { cryLeft = ab.Duration; cryPower = ab.Power; }
            if (ab != null && kind == AbilityKind.Mark)
            {
                markLeft = ab.Duration;
                markPower = ab.Power;
                Game.RaiseHit(new CombatHitInfo { ByPlayer = true, MonsterId = Monster.Id, StyleId = style, Hit = true, AbilityId = ab.Id, Marked = true });
            }
            if (ab != null && kind == AbilityKind.Haste) { hasteShots = Math.Max(1, ab.Hits); hastePower = Math.Min(0.9, ab.Power); }
            if (ab != null && kind == AbilityKind.Shield) wardHits = Math.Max(1, ab.Hits);
            UseAmmo(spell, arrow, ab != null ? ab.Ammo : 1, lo.FreeAmmo);
            Game.SpendPotion(PotionKind.Combat); // a dose of the combat potion, hit or miss
            if (counter) st.Stats.Add(Stat.Counters, 1);
            // Each attack trains the style and hitpoints, so it rolls for both pets.
            st.Stats.Add(Stat.SkillActions(style), 1);
            st.Stats.Add(Stat.SkillSeconds(style), swing);
            st.Stats.Add(Stat.SkillActions(SkillIds.Hitpoints), 1);
            st.Stats.Add(Stat.SkillSeconds(SkillIds.Hitpoints), swing);
            Game.RollFinds(style, SkillIds.Hitpoints, swing);
            Game.SlayerSwing(Monster, Dungeon, swing);
            if (MonsterHp <= 0) Killed(style, left);
        }

        /// <summary>The enemy died: loot (doubled by the Loot talent, a blessing or gear), a scouting report, the kill, the respawn wait.</summary>
        /// <param name="left">Storm Philter: the damage that goes on to the next monster.</param>
        void Killed(string style, int left = 0)
        {
            spill = left;
            var st = Game.State;
            var c = Game.Content;
            bleedLeft = 0;
            bleedCarry = 0;
            barbs = 0;
            stuns = 0;
            markLeft = 0;
            double twice = CombatFormulas.DoubleLootChance(c, st, style);
            bool doubled = twice > 0 && Game.Rng.NextDouble() < twice;
            if (doubled) st.Stats.Add(Stat.DoubleLoot, 1);
            LastLoot.Clear();
            var drops = Game.HallDrops(Monster); // a Mark for Death doubles the rare ones
            var ill = Giant ? IllOmen : null;
            for (int i = ill == null ? 1 : (int)ill.Omen.Power; i > 0; i--) Game.RollDrops(drops, doubled ? 2 : 1, LastLoot);
            if (ill != null) Merge(LastLoot);
            if (style == SkillIds.Magic) Game.SiphonEnergy(LastLoot); // a staff draws more energy out of it
            // A scouting report (Cartography) rolls the drops once more, when switched on and the bank holds one:
            // all but the cargo (other skills' materials, Drop.Cargo), which stays under the skill that makes it.
            if (!st.ScoutingReportsOff && st.Bank.TryRemove(ItemIds.ScoutingReport, 1))
            {
                Game.RollDrops(Drop.WithoutCargo(drops), 1, LastLoot);
                st.Stats.Add(Stat.ReportsUsed, 1);
            }
            st.Stats.Add(Stat.Kills(Monster.Id), 1);
            Game.HallKill(Monster); // souls, the mark's count
            Game.SpendTotem(TotemKind.Combat);
            Kills++;
            Game.SlayerKill(Monster, Dungeon);
            // The last fight of a dungeon run: its chest, then a new run.
            bool cleared = Dungeon != null && Fight + 1 >= Dungeons.FightsInRun(st, Dungeon);
            if (cleared)
            {
                OpenedChest = Game.OpenChest(Dungeon, Monster.Id == Dungeon.BossId);
                Runs++;
                Fight = -1;
                Game.SlayerRun(Dungeon);
            }
            Giant = false;
            Game.RaiseKilled(Monster.Id);
            if (ill != null) Game.SpendOmen(ill, "You beat a giant " + Monster.Name + ": " + (int)ill.Omen.Power + " times the loot");
            if (cleared) Game.RaiseCleared(OpenedChest);
            TryEat(true); // auto-eat, or Steady Breath's bite
            respawnTimer = TickRespawnSeconds;
            Game.SlayerFollow(this);
        }

        /// <summary>One entry an item (a giant's many rolls).</summary>
        static void Merge(List<ItemStack> loot)
        {
            var sum = new Dictionary<string, long>();
            var order = new List<string>();
            foreach (var l in loot)
            {
                long n;
                if (!sum.TryGetValue(l.ItemId, out n)) order.Add(l.ItemId);
                sum[l.ItemId] = n + l.Count;
            }
            loot.Clear();
            foreach (var id in order) loot.Add(new ItemStack(id, sum[id]));
        }

        /// <summary>You're leaving a giant to fight on with nobody watching: if you'd lose, it shrinks back and the omen waits for you.</summary>
        internal void CalmGiant()
        {
            if (!Giant || Omens.WouldWin(Game.Content, Game.State, Monster, GiantHealth)) return;
            Giant = false;
            MonsterHp = Math.Min(MonsterHp, Monster.Hitpoints);
        }

        /// <summary>What the last kill dropped (filled before MonsterKilled fires), for the scene's loot pops.</summary>
        public readonly List<ItemStack> LastLoot = new List<ItemStack>();

        void MonsterAttack()
        {
            TryEat(); // a bite that came ready since the last swing goes in before this one
            var st = Game.State;
            var lo = CombatLoadout.Of(Game.Content, st, false);
            double chance = CombatFormulas.MonsterHitChance(Game.Content, st, Monster, lo);
            if (stuns > 0)
            {
                // Shield Bash: this attack is skipped (no counter: nothing to answer).
                stuns--;
                st.Stats.Add(Stat.Stuns, 1);
                Game.RaiseHit(new CombatHitInfo { ByPlayer = false, MonsterId = Monster.Id, Stunned = true });
                return;
            }
            var hit = new CombatHitInfo { ByPlayer = false, MonsterId = Monster.Id, Hit = Game.Rng.NextDouble() < chance };
            if (hit.Hit && wardHits > 0)
            {
                // Ward: the hit lands on the ward instead.
                wardHits--;
                hit.Warded = true;
                st.Stats.Add(Stat.HitsWarded, 1);
            }
            else if (hit.Hit)
            {
                // Survival tree: Hardy and Last Stand cut the hit (rounded up, so a hit still does at least 1).
                hit.Damage = (int)Math.Ceiling(Game.Rng.Range(CombatFormulas.MonsterMinHit(Monster, lo), CombatFormulas.MonsterMaxHit(Monster, lo)) * PlayerHealth.DamageTaken(Game.Content, st));
                PlayerHealth.Hurt(Game.Content, st, hit.Damage);
                if (st.PlayerHp <= 0) Undying(st);
                if (st.PlayerHp <= 0) Game.HallBorrowTime(); // Borrowed Time (the Reaper's Hall)
                st.Stats.Add(Stat.DamageTaken, hit.Damage);
            }
            Game.RaiseHit(hit);
            if (st.PlayerHp <= 0) { Die(); return; }
            TryEat();
            if (Game.CurrentAction != this || !MonsterAlive) return;
            // Riposte: a miss is answered at once (instead of Cautious's strike back, not as well).
            var riposte = hit.Hit ? null : ReadyRiposte(CombatStyle.Of(Game.Content, st));
            if (riposte != null) { PlayerAttack(false, false, riposte); return; }
            // Cautious: strike back after every attack, hit or miss.
            if (TickCountering) PlayerAttack(false, true);
        }

        /// <summary>Undying (Survival tree): once a fight (each monster), a chance to stay up on 1 HP.</summary>
        void Undying(GameState st)
        {
            double chance = Talents.Survival(Game.Content, st, TalentEffect.Undying);
            if (undyingUsed || chance <= 0 || Game.Rng.NextDouble() >= chance) return;
            undyingUsed = true;
            st.PlayerHp = 1;
            st.Stats.Add(Stat.Undying, 1);
        }

        /// <summary>HP hit 0 (or the dev tool's instant death): the Reaper comes, HP refills, the fight stops.</summary>
        internal void Die()
        {
            Game.ReaperVisits(); // before the stop, so the queue's next fight already sees him waiting
            PlayerHealth.KnockOut(Game, Stat.Deaths, "You were defeated by " + Monster.Name);
        }

        public override ActionSave Capture()
        {
            return new ActionSave
            {
                Kind = ActionSave.KindCombat,
                MonsterId = Monster.Id,
                Timer = playerTimer,
                MonsterHp = MonsterAlive ? MonsterHp : -1,
                MonsterTimer = monsterTimer,
                RespawnTimer = respawnTimer,
                DungeonId = Dungeon != null ? Dungeon.Id : null,
                Fight = Fight,
                Slayer = ForSlayer,
                Spill = spill,
                Giant = Giant,
            };
        }
    }
}
