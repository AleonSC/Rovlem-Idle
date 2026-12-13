using System;
using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>How risky a fight is at your current stats (<see cref="CombatFormulas.ThreatOf"/>).</summary>
    public enum Threat { Trivial, Easy, Fair, Hard, Deadly }

    /// <summary>A monster's combat level against yours (<see cref="CombatFormulas.MatchupOf"/>): at or below you, a
    /// little above, or well above.</summary>
    public enum Matchup { Within, Stretch, Beyond }

    /// <summary>Player and monster stats derived from levels and worn gear (<see cref="Gear"/>).</summary>
    public static class CombatFormulas
    {
        public static int PlayerMaxHp(int hitpointsLevel) { return hitpointsLevel * GameRules.HpPerHitpointsLevel; }
        public static int PlayerMaxHit(int meleeLevel, int gearStrength = 0) { return 10 + (int)Math.Floor(meleeLevel * 1.3) + gearStrength; }
        /// <summary>Accuracy or evasion rating: level, scaled by a gear bonus (+64 doubles it). Monsters have no bonus.</summary>
        public static double Rating(int level, int bonus = 0) { return (level + 8) * (64.0 + bonus); }

        public static double HitChance(double accuracy, double evasion)
        {
            if (accuracy > evasion) return 1 - (evasion + 2) / (2 * (accuracy + 1));
            return accuracy / (2 * (evasion + 1));
        }

        static double Talent(GameContent c, GameState s, string style, TalentEffect effect) { return Talents.Bonus(c, s, style, effect); }

        /// <summary>Your max hit now: the style's level plus gear (plus the spell cast or arrow fired, if any), times the style's damage and its skill tree.</summary>
        public static int PlayerMaxHit(GameContent c, GameState s)
        {
            string style = CombatStyle.Of(c, s);
            var sp = Spells.Casting(c, s);
            var ar = Arrows.Firing(c, s);
            int flat = PlayerMaxHit(s.Level(style), Gear.Totals(c, s).Strength) + (sp != null ? sp.MaxHit : 0) + (ar != null ? ar.Arrow.MaxHit : 0);
            return (int)Math.Floor(flat * CombatStyle.DamageMultiplier(style) * Stances.Damage(c, s) * (1 + Talent(c, s, style, TalentEffect.MaxHit)) + 1e-9);
        }

        /// <summary>Seconds between your attacks on this monster: your speed, or its speed in the Cautious stance
        /// (you only strike back after it attacks).</summary>
        public static double AttackSecondsVs(GameContent c, GameState s, MonsterDef m)
        {
            return Stances.Counter(c, s) ? MonsterAttackSeconds(c, s, m) : AttackSeconds(c, s);
        }

        /// <summary>Seconds between this monster's attacks (slowed by the Sniper shot stance).</summary>
        public static double MonsterAttackSeconds(GameContent c, GameState s, MonsterDef m) { return m.AttackSeconds * Stances.MonsterSlow(c, s); }

        /// <summary>Chance each of your attacks hits this monster (the style's level and gear accuracy vs its Defence).</summary>
        public static double PlayerHitChance(GameContent c, GameState s, MonsterDef m)
        {
            string style = CombatStyle.Of(c, s);
            var sp = Spells.Casting(c, s);
            var ar = Arrows.Firing(c, s);
            double acc = Rating(s.Level(style), Gear.Totals(c, s).Accuracy + (sp != null ? sp.Accuracy : 0) + (ar != null ? ar.Arrow.Accuracy : 0)) * (1 + Talent(c, s, style, TalentEffect.Accuracy));
            return HitChance(acc, Rating(m.DefenceLevel));
        }

        /// <summary>Share of each monster hit your armour soaks: gear defence / (defence + <see cref="GameRules.ArmourSoak"/>).</summary>
        public static double DamageReduction(GameContent c, GameState s)
        {
            double d = Math.Max(0, Gear.Totals(c, s).Defence);
            return d / (d + GameRules.ArmourSoak);
        }

        /// <summary>The most one of its hits does to you after your armour (<see cref="DamageReduction"/>), at least 1.</summary>
        public static int MonsterMaxHit(GameContent c, GameState s, MonsterDef m)
        {
            return Math.Max(1, (int)Math.Floor(m.MaxHit * (1 - DamageReduction(c, s)) + 1e-9));
        }

        /// <summary>Chance each of its swings hits you (its Attack vs your combat level and gear defence).</summary>
        public static double MonsterHitChance(GameContent c, GameState s, MonsterDef m)
        {
            double eva = Rating(CombatStyle.Level(s), Gear.Totals(c, s).Defence) * (1 + Talent(c, s, CombatStyle.Of(c, s), TalentEffect.Evasion) + Stances.Evasion(c, s));
            return HitChance(Rating(m.AttackLevel), eva);
        }

        /// <summary>Seconds between your attacks: the style's speed, cut by its skill tree and its shop training
        /// (Melee, Ranged or Magic Training).</summary>
        public static double AttackSeconds(GameContent c, GameState s) { return AttackSeconds(c, s, CombatStyle.Of(c, s)); }

        /// <summary>As <see cref="AttackSeconds(GameContent, GameState)"/>, for a given style (the shop shows each style's swing).</summary>
        public static double AttackSeconds(GameContent c, GameState s, string style)
        {
            return CombatStyle.AttackSeconds(style) * Stances.Speed(c, s) * (1 - Math.Min(GameRules.MaxTalentSpeed, Talent(c, s, style, TalentEffect.Speed)))
                / SkillBoosts.Of(c, s, style).SpeedMultiplier;
        }

        /// <summary>Chance a hit is critical (skill tree).</summary>
        public static double CritChance(GameContent c, GameState s)
        {
            return Math.Min(1, Talent(c, s, CombatStyle.Of(c, s), TalentEffect.Crit));
        }

        /// <summary>Damage of a critical hit.</summary>
        public static int CritHit(GameContent c, GameState s) { return (int)Math.Floor(PlayerMaxHit(c, s) * GameRules.CritDamage + 1e-9); }

        /// <summary>Average damage of an attack that hits (before the monster's remaining HP caps it).</summary>
        public static double AverageHit(GameContent c, GameState s)
        {
            double crit = CritChance(c, s);
            return (1 - crit) * (1 + PlayerMaxHit(c, s)) / 2.0 + crit * CritHit(c, s);
        }

        /// <summary>A fight to warn about: one of its hits (after armour) can knock you out from where you eat
        /// (<see cref="GameRules.AutoEatThreshold"/>), or it hits more often than not and two max hits would.</summary>
        public static bool IsDangerous(GameContent c, GameState s, MonsterDef m)
        {
            double max = PlayerHealth.Max(s), hit = MonsterMaxHit(c, s, m);
            return hit >= max * GameRules.AutoEatThreshold || (MonsterHitChance(c, s, m) > 0.5 && hit * 2 >= max);
        }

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

        /// <summary>How risky a monster is at your current stats, for the card's tag: Deadly if <see cref="IsDangerous"/>
        /// or you can't hurt it; otherwise by the HP food must make up per kill (<see cref="HpLostPerKill"/>) as a share
        /// of your max HP: none = Trivial, under 5% = Easy, under 25% = Fair, more = Hard.</summary>
        public static Threat ThreatOf(GameContent c, GameState s, MonsterDef m)
        {
            if (IsDangerous(c, s, m)) return Threat.Deadly;
            double lost = HpLostPerKill(c, s, m);
            if (double.IsInfinity(lost)) return Threat.Deadly;
            if (lost <= 0) return Threat.Trivial;
            double share = lost / Math.Max(1, PlayerHealth.Max(s));
            if (share < 0.05) return Threat.Easy;
            if (share < 0.25) return Threat.Fair;
            return Threat.Hard;
        }

        /// <summary>Average seconds per kill at your current stats, respawn included (no clicks).</summary>
        public static double SecondsPerKill(GameContent c, GameState s, MonsterDef m)
        {
            double perSwing = PlayerHitChance(c, s, m) * AverageHit(c, s);
            if (perSwing <= 0) return double.PositiveInfinity;
            // Cautious: you attack once per monster attack, so its speed is yours.
            if (Stances.Counter(c, s)) return Math.Ceiling(m.Hitpoints / perSwing) * AttackSecondsVs(c, s, m) + GameRules.MonsterRespawnSeconds;
            return Math.Ceiling(m.Hitpoints / perSwing) * AttackSeconds(c, s) + GameRules.MonsterRespawnSeconds;
        }

        /// <summary>Average damage this monster deals you per kill at your current stats (its hits while it's alive).</summary>
        public static double DamageTakenPerKill(GameContent c, GameState s, MonsterDef m)
        {
            double kill = SecondsPerKill(c, s, m);
            if (double.IsInfinity(kill)) return double.PositiveInfinity;
            double alive = Math.Max(0, kill - GameRules.MonsterRespawnSeconds);
            return alive / MonsterAttackSeconds(c, s, m) * MonsterHitChance(c, s, m) * (1 + MonsterMaxHit(c, s, m)) / 2.0;
        }

        /// <summary>Average HP food must make up per kill: <see cref="DamageTakenPerKill"/> minus what you regenerate
        /// over the kill (respawn included). 0 if you out-heal it.</summary>
        public static double HpLostPerKill(GameContent c, GameState s, MonsterDef m)
        {
            double taken = DamageTakenPerKill(c, s, m);
            if (double.IsInfinity(taken)) return taken;
            double regen = PlayerHealth.Max(s) * GameRules.HpRegenPerSecond * SecondsPerKill(c, s, m) * (1 + Talent(c, s, CombatStyle.Of(c, s), TalentEffect.Regen));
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
            return Math.Floor(n * (double)food.Heal / lost);
        }

        /// <summary>XP per point of damage dealt (HP is on the x10 scale): to the style's skill and half that to Hitpoints.</summary>
        public const double StyleXpPerDamage = 0.4;
        public const double HitpointsXpPerDamage = 0.2;

        /// <summary>Total XP (style + hitpoints) for one kill, before pets, totems and talents. Damage is capped at
        /// the monster's remaining HP, so every kill deals exactly its Hitpoints.</summary>
        public static double XpPerKill(MonsterDef m) { return m.Hitpoints * (StyleXpPerDamage + HitpointsXpPerDamage); }
    }

    /// <summary>
    /// Idle combat in the style of your weapon (<see cref="CombatStyle"/>): player and monster swing on their own timers until one dies. Killed monsters
    /// drop loot into the bank and respawn; on death the fight stops and HP refills.
    /// Ticking is exact for any dt (events are processed in time order), so offline uses it as-is.
    /// </summary>
    public sealed class CombatAction : GameAction
    {
        public readonly MonsterDef Monster;
        double playerTimer;   // seconds until the player's next swing
        double monsterTimer;  // seconds until the monster's next swing
        double respawnTimer;  // > 0 while waiting for the next spawn
        public double MonsterHp { get; private set; }
        /// <summary>Kills since this fight started (live and offline).</summary>
        public int Kills { get; private set; }

        public CombatAction(Game game, MonsterDef monster, double playerTimer, double monsterHp,
            double monsterTimer = -1, double respawnTimer = 0) : base(game)
        {
            Monster = monster;
            this.playerTimer = Math.Max(0, playerTimer);
            double monsterSwing = CombatFormulas.MonsterAttackSeconds(game.Content, game.State, monster);
            this.monsterTimer = monsterTimer >= 0 ? Math.Min(monsterTimer, monsterSwing) : monsterSwing;
            this.respawnTimer = Math.Max(0, Math.Min(respawnTimer, GameRules.MonsterRespawnSeconds));
            MonsterHp = monsterHp > 0 ? monsterHp : monster.Hitpoints;
            PlayerHealth.Ensure(game.State);
        }

        public override string Describe { get { return "Combat: " + Monster.Name; } }
        public bool MonsterAlive { get { return respawnTimer <= 0; } }
        public double MaxHp { get { return PlayerHealth.Max(Game.State); } }
        /// <summary>Seconds between your attacks right now (style and skill tree).</summary>
        public double AttackSeconds { get { return CombatFormulas.AttackSeconds(Game.Content, Game.State); } }

        /// <summary>Seconds between the monster's attacks right now (Sniper shot slows it).</summary>
        public double MonsterAttackSeconds { get { return CombatFormulas.MonsterAttackSeconds(Game.Content, Game.State, Monster); } }

        /// <summary>0..1 through the player's swing.</summary>
        public double PlayerSwing01 { get { return Progress01; } }
        /// <summary>0..1 through the monster's swing (0 while respawning).</summary>
        public double MonsterSwing01 { get { return MonsterAlive ? 1 - Math.Min(1, monsterTimer / MonsterAttackSeconds) : 0; } }
        /// <summary>0..1 through the respawn wait (1 when alive).</summary>
        public double Respawn01 { get { return MonsterAlive ? 1 : 1 - Math.Min(1, respawnTimer / GameRules.MonsterRespawnSeconds); } }

        /// <summary>Cautious stance: you only strike back after the monster attacks.</summary>
        public bool Countering { get { return Stances.Counter(Game.Content, Game.State); } }

        /// <summary>0..1 to your next attack (Cautious: to the monster's attack you answer).</summary>
        public override double Progress01
        {
            get { return Countering ? MonsterSwing01 : 1 - Math.Min(1, playerTimer / AttackSeconds); }
        }

        public override double Tick(double dt)
        {
            double remaining = dt;
            // A quicker weapon put on mid-swing doesn't wait out the old one's time.
            playerTimer = Math.Min(playerTimer, AttackSeconds);
            monsterTimer = Math.Min(monsterTimer, MonsterAttackSeconds);
            while (remaining > 0 && Game.CurrentAction == this)
            {
                if (respawnTimer > 0)
                {
                    double s = Math.Min(remaining, respawnTimer);
                    respawnTimer -= s;
                    remaining -= s;
                    Game.ReaperMarkTick(s);
                    Regen(s);
                    if (respawnTimer <= 0) Spawn();
                    continue;
                }
                // Cautious: your own timer stands still (full), you only strike back.
                bool countering = Countering;
                if (countering) playerTimer = AttackSeconds;
                double step = Math.Min(remaining, countering ? monsterTimer : Math.Min(playerTimer, monsterTimer));
                if (!countering) playerTimer -= step;
                monsterTimer -= step;
                remaining -= step;
                // Before the attacks: a Mark left by a death in this step starts whole.
                Game.ReaperMarkTick(step);
                Regen(step);
                if (playerTimer <= 0) { playerTimer += AttackSeconds; PlayerAttack(false); }
                if (Game.CurrentAction == this && MonsterAlive && monsterTimer <= 0) { monsterTimer += MonsterAttackSeconds; MonsterAttack(); }
            }
            double unused = Game.CurrentAction == this ? 0 : remaining;
            Game.State.Stats.Add(Stat.CombatSeconds, dt - unused);
            return unused;
        }

        public override void ActiveClick()
        {
            if (!MonsterAlive || Countering) return; // Cautious waits for the enemy
            double swing = AttackSeconds;
            playerTimer = Math.Min(playerTimer, swing) - swing * GameRules.ActiveClickFraction;
            clicked += swing * GameRules.ActiveClickFraction;
            if (playerTimer <= 0) { playerTimer += swing; PlayerAttack(true); }
        }

        /// <summary>Swing time skipped by clicks since the last attack (not real time spent).</summary>
        double clicked;

        void Regen(double seconds)
        {
            double more = Talents.Bonus(Game.Content, Game.State, CombatStyle.Of(Game.Content, Game.State), TalentEffect.Regen);
            PlayerHealth.Regen(Game.State, seconds * (1 + more));
        }

        void Spawn()
        {
            respawnTimer = 0;
            MonsterHp = Monster.Hitpoints;
            monsterTimer = MonsterAttackSeconds;
        }

        /// <summary>Uses the attack's ammo (hit or miss): the spell's glyphs or one arrow.</summary>
        void UseAmmo(SpellDef spell, ItemDef arrow)
        {
            var st = Game.State;
            if (spell != null)
            {
                st.Bank.TryRemoveAll(spell.Glyphs);
                st.Stats.Add(Stat.SpellsCast, 1);
            }
            if (arrow != null && st.Bank.TryRemove(arrow.Id, 1)) st.Stats.Add(Stat.ArrowsFired, 1);
        }

        /// <param name="counter">A Cautious strike back after a monster attack: timed by the monster's swing.</param>
        void PlayerAttack(bool fromClick, bool counter = false)
        {
            if (!MonsterAlive) return;
            var st = Game.State;
            var c = Game.Content;
            // Ranged and Magic need ammo: out of it, the fight stops (and says why) instead of swinging for nothing.
            string noAmmo = Game.AmmoProblem();
            if (noAmmo != null) { Game.StopAction(noAmmo); return; }
            string style = CombatStyle.Of(c, st);
            // Real seconds this attack took: clicks skip time, so they don't add pet or wish orb chance (as in SkillAction).
            double swing = Math.Max(0, (counter ? MonsterAttackSeconds : CombatFormulas.AttackSeconds(c, st)) - clicked);
            clicked = 0;
            double chance = CombatFormulas.PlayerHitChance(c, st, Monster);
            var hit = new CombatHitInfo { ByPlayer = true, MonsterId = Monster.Id, StyleId = style, Counter = counter, Hit = Game.Rng.NextDouble() < chance };
            // The ammo's bonus is in chance; the max hit below still sees it, so it is used up after the damage roll.
            var spell = Spells.Casting(c, st);
            var arrow = Arrows.Firing(c, st);
            if (hit.Hit)
            {
                // Talent rolls only happen once the talent is bought, so a fight without talents rolls as before.
                double crit = CombatFormulas.CritChance(c, st);
                hit.Crit = crit > 0 && Game.Rng.NextDouble() < crit;
                int rolled = hit.Crit ? CombatFormulas.CritHit(c, st) : Game.Rng.Range(1, CombatFormulas.PlayerMaxHit(c, st));
                hit.Damage = (int)Math.Min(MonsterHp, rolled);
                MonsterHp -= hit.Damage;
                Game.AddXp(style, hit.Damage * CombatFormulas.StyleXpPerDamage * (1 + Talents.Bonus(c, st, style, TalentEffect.Xp)));
                Game.AddXp(SkillIds.Hitpoints, hit.Damage * CombatFormulas.HitpointsXpPerDamage);
                st.Stats.Add(Stat.DamageDealt, hit.Damage);
                if (hit.Crit) st.Stats.Add(Stat.Crits, 1);
                double leech = Talents.Bonus(c, st, style, TalentEffect.Lifesteal);
                if (leech > 0)
                {
                    double before = st.PlayerHp;
                    st.PlayerHp = Math.Min(PlayerHealth.Max(st), st.PlayerHp + hit.Damage * leech);
                    st.Stats.Add(Stat.HpLeeched, st.PlayerHp - before);
                }
            }
            st.Stats.Add(hit.Hit ? Stat.Hits : Stat.Misses, 1);
            UseAmmo(spell, arrow);
            if (counter) st.Stats.Add(Stat.Counters, 1);
            // Each attack trains the style and hitpoints, so it rolls for both pets.
            st.Stats.Add(Stat.SkillActions(style), 1);
            st.Stats.Add(Stat.SkillSeconds(style), swing);
            st.Stats.Add(Stat.SkillActions(SkillIds.Hitpoints), 1);
            st.Stats.Add(Stat.SkillSeconds(SkillIds.Hitpoints), swing);
            Game.RollPet(style, swing);
            Game.RollPet(SkillIds.Hitpoints, swing);
            Game.RollWishOrb(swing);
            Game.RaiseHit(hit);
            if (MonsterHp <= 0)
            {
                double twice = Talents.Bonus(c, st, style, TalentEffect.Loot);
                bool doubled = twice > 0 && Game.Rng.NextDouble() < twice;
                if (doubled) st.Stats.Add(Stat.DoubleLoot, 1);
                LastLoot.Clear();
                Game.RollDrops(Monster.Drops, doubled ? 2 : 1, LastLoot);
                st.Stats.Add(Stat.Kills(Monster.Id), 1);
                Game.SpendTotem(TotemKind.Combat);
                Kills++;
                Game.RaiseKilled(Monster.Id);
                respawnTimer = GameRules.MonsterRespawnSeconds;
            }
        }

        /// <summary>What the last kill dropped (filled before MonsterKilled fires), for the scene's loot pops.</summary>
        public readonly List<ItemStack> LastLoot = new List<ItemStack>();

        void MonsterAttack()
        {
            var st = Game.State;
            double chance = CombatFormulas.MonsterHitChance(Game.Content, st, Monster);
            var hit = new CombatHitInfo { ByPlayer = false, MonsterId = Monster.Id, Hit = Game.Rng.NextDouble() < chance };
            if (hit.Hit)
            {
                hit.Damage = Game.Rng.Range(1, CombatFormulas.MonsterMaxHit(Game.Content, st, Monster));
                PlayerHealth.Hurt(st, hit.Damage);
                st.Stats.Add(Stat.DamageTaken, hit.Damage);
            }
            Game.RaiseHit(hit);
            AutoEat();
            if (st.PlayerHp <= 0) { Die(); return; }
            // Cautious: strike back after every attack, hit or miss.
            if (Game.CurrentAction == this && Countering) PlayerAttack(false, true);
        }

        void AutoEat() { PlayerHealth.AutoEat(Game); }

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
            };
        }
    }
}
