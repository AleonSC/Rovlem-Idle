using System;

namespace Rovlem
{
    /// <summary>Player and monster stats derived from levels and worn gear (<see cref="Gear"/>).</summary>
    public static class CombatFormulas
    {
        public static int PlayerMaxHp(int hitpointsLevel) { return hitpointsLevel * 10; }
        public static int PlayerMaxHit(int strengthLevel, int gearStrength = 0) { return 10 + (int)Math.Floor(strengthLevel * 1.3) + gearStrength; }
        /// <summary>Accuracy or evasion rating: level, scaled by a gear bonus (+64 doubles it). Monsters have no bonus.</summary>
        public static double Rating(int level, int bonus = 0) { return (level + 8) * (64.0 + bonus); }

        public static double HitChance(double accuracy, double evasion)
        {
            if (accuracy > evasion) return 1 - (evasion + 2) / (2 * (accuracy + 1));
            return accuracy / (2 * (evasion + 1));
        }

        /// <summary>The spell each swing casts, or null when fighting in melee.</summary>
        public static SpellDef Casting(GameContent c, GameState s)
        {
            return s.CombatStyle == CombatStyle.Magic ? Spells.Active(c, s) : null;
        }

        /// <summary>Your max hit now: the spell's in Magic style (plus staff % damage), else Strength level plus gear.</summary>
        public static int PlayerMaxHit(GameContent c, GameState s)
        {
            var sp = Casting(c, s);
            if (sp != null) return (int)Math.Floor(sp.MaxHit * (1 + Gear.Totals(c, s).MagicDamage / 100.0));
            return PlayerMaxHit(s.Level(SkillIds.Strength), Gear.Totals(c, s).Strength);
        }

        /// <summary>Chance each of your swings hits this monster: Attack level and gear accuracy (Magic: Magic level and
        /// the spell's accuracy) vs its Defence.</summary>
        public static double PlayerHitChance(GameContent c, GameState s, MonsterDef m)
        {
            var sp = Casting(c, s);
            double acc = sp != null ? Rating(s.Level(SkillIds.Magic), sp.Accuracy + Gear.Totals(c, s).MagicAccuracy) : Rating(s.Level(SkillIds.Attack), Gear.Totals(c, s).Accuracy);
            return HitChance(acc, Rating(m.DefenceLevel));
        }

        /// <summary>Chance each of its swings hits you (its Attack vs your Defence level and gear defence).</summary>
        public static double MonsterHitChance(GameContent c, GameState s, MonsterDef m)
        {
            return HitChance(Rating(m.AttackLevel), Rating(s.Level(SkillIds.Defence), Gear.Totals(c, s).Defence));
        }

        /// <summary>Average seconds per kill at your current stats, respawn included (no clicks).</summary>
        public static double SecondsPerKill(GameContent c, GameState s, MonsterDef m)
        {
            double perSwing = PlayerHitChance(c, s, m) * (1 + PlayerMaxHit(c, s)) / 2.0;
            if (perSwing <= 0) return double.PositiveInfinity;
            return Math.Ceiling(m.Hitpoints / perSwing) * GameRules.PlayerAttackSeconds + GameRules.MonsterRespawnSeconds;
        }

        /// <summary>XP per point of damage dealt (HP is on the x10 scale).</summary>
        public const double StyleXpPerDamage = 0.4;
        public const double HitpointsXpPerDamage = 0.133;

        /// <summary>Total XP (style skill + hitpoints) for one kill. Damage is capped at the monster's remaining HP,
        /// so every kill deals exactly its Hitpoints.</summary>
        public static double XpPerKill(MonsterDef m) { return m.Hitpoints * (StyleXpPerDamage + HitpointsXpPerDamage); }
    }

    /// <summary>
    /// Idle melee: player and monster swing on their own timers until one dies. Killed monsters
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
            this.monsterTimer = monsterTimer >= 0 ? Math.Min(monsterTimer, monster.AttackSeconds) : monster.AttackSeconds;
            this.respawnTimer = Math.Max(0, Math.Min(respawnTimer, GameRules.MonsterRespawnSeconds));
            MonsterHp = monsterHp > 0 ? monsterHp : monster.Hitpoints;
            PlayerHealth.Ensure(game.State);
        }

        public override string Describe { get { return "Combat: " + Monster.Name; } }
        public bool MonsterAlive { get { return respawnTimer <= 0; } }
        public double MaxHp { get { return PlayerHealth.Max(Game.State); } }

        /// <summary>0..1 through the player's swing.</summary>
        public double PlayerSwing01 { get { return Progress01; } }
        /// <summary>0..1 through the monster's swing (0 while respawning).</summary>
        public double MonsterSwing01 { get { return MonsterAlive ? 1 - Math.Min(1, monsterTimer / Monster.AttackSeconds) : 0; } }
        /// <summary>0..1 through the respawn wait (1 when alive).</summary>
        public double Respawn01 { get { return MonsterAlive ? 1 : 1 - Math.Min(1, respawnTimer / GameRules.MonsterRespawnSeconds); } }

        public override double Progress01
        {
            get { return 1 - Math.Min(1, playerTimer / GameRules.PlayerAttackSeconds); }
        }

        public override double Tick(double dt)
        {
            double remaining = dt;
            while (remaining > 0 && Game.CurrentAction == this)
            {
                if (respawnTimer > 0)
                {
                    double s = Math.Min(remaining, respawnTimer);
                    respawnTimer -= s;
                    remaining -= s;
                    Regen(s);
                    if (respawnTimer <= 0) Spawn();
                    continue;
                }
                double step = Math.Min(remaining, Math.Min(playerTimer, monsterTimer));
                playerTimer -= step;
                monsterTimer -= step;
                remaining -= step;
                Regen(step);
                if (playerTimer <= 0) { playerTimer += GameRules.PlayerAttackSeconds; PlayerAttack(false); }
                if (Game.CurrentAction == this && MonsterAlive && monsterTimer <= 0) { monsterTimer += Monster.AttackSeconds; MonsterAttack(); }
            }
            double unused = Game.CurrentAction == this ? 0 : remaining;
            Game.State.Stats.Add(Stat.CombatSeconds, dt - unused);
            return unused;
        }

        public override void ActiveClick()
        {
            if (!MonsterAlive) return;
            playerTimer -= GameRules.PlayerAttackSeconds * GameRules.ActiveClickFraction;
            if (playerTimer <= 0) { playerTimer += GameRules.PlayerAttackSeconds; PlayerAttack(true); }
        }

        void Regen(double seconds) { PlayerHealth.Regen(Game.State, seconds); }

        void Spawn()
        {
            respawnTimer = 0;
            MonsterHp = Monster.Hitpoints;
            monsterTimer = Monster.AttackSeconds;
        }

        void PlayerAttack(bool fromClick)
        {
            if (!MonsterAlive) return;
            var st = Game.State;
            var spell = CombatFormulas.Casting(Game.Content, st);
            if (spell != null)
            {
                // Every cast uses its glyphs, hit or miss. Out of glyphs: the fight stops.
                if (!st.Bank.TryRemoveAll(spell.Glyphs)) { Game.StopAction("Out of glyphs for " + spell.Name); return; }
                st.Stats.Add(Stat.SpellsCast, 1);
            }
            double chance = CombatFormulas.PlayerHitChance(Game.Content, st, Monster);
            var hit = new CombatHitInfo { ByPlayer = true, MonsterId = Monster.Id, Hit = Game.Rng.NextDouble() < chance };
            if (hit.Hit)
            {
                hit.Damage = (int)Math.Min(MonsterHp, Game.Rng.Range(1, CombatFormulas.PlayerMaxHit(Game.Content, st)));
                MonsterHp -= hit.Damage;
                Game.AddXp(StyleSkill(st.CombatStyle), hit.Damage * CombatFormulas.StyleXpPerDamage);
                Game.AddXp(SkillIds.Hitpoints, hit.Damage * CombatFormulas.HitpointsXpPerDamage);
                st.Stats.Add(Stat.DamageDealt, hit.Damage);
            }
            st.Stats.Add(hit.Hit ? Stat.Hits : Stat.Misses, 1);
            // Each swing trains the style skill and hitpoints, so it rolls for both pets.
            string style = StyleSkill(st.CombatStyle);
            st.Stats.Add(Stat.SkillActions(style), 1);
            st.Stats.Add(Stat.SkillSeconds(style), GameRules.PlayerAttackSeconds);
            st.Stats.Add(Stat.SkillActions(SkillIds.Hitpoints), 1);
            st.Stats.Add(Stat.SkillSeconds(SkillIds.Hitpoints), GameRules.PlayerAttackSeconds);
            Game.RollPet(style, GameRules.PlayerAttackSeconds);
            Game.RollPet(SkillIds.Hitpoints, GameRules.PlayerAttackSeconds);
            Game.RaiseHit(hit);
            if (MonsterHp <= 0)
            {
                Game.RollDrops(Monster.Drops, 1, null);
                st.Stats.Add(Stat.Kills(Monster.Id), 1);
                Game.SpendTotem(TotemKind.Combat);
                Kills++;
                Game.RaiseKilled(Monster.Id);
                respawnTimer = GameRules.MonsterRespawnSeconds;
            }
        }

        void MonsterAttack()
        {
            var st = Game.State;
            double chance = CombatFormulas.MonsterHitChance(Game.Content, st, Monster);
            var hit = new CombatHitInfo { ByPlayer = false, MonsterId = Monster.Id, Hit = Game.Rng.NextDouble() < chance };
            if (hit.Hit)
            {
                hit.Damage = Game.Rng.Range(1, Monster.MaxHit);
                PlayerHealth.Hurt(st, hit.Damage);
                st.Stats.Add(Stat.DamageTaken, hit.Damage);
            }
            Game.RaiseHit(hit);
            AutoEat();
            if (st.PlayerHp <= 0) PlayerHealth.KnockOut(Game, Stat.Deaths, "You were defeated by " + Monster.Name);
        }

        void AutoEat() { PlayerHealth.AutoEat(Game); }

        static string StyleSkill(CombatStyle style)
        {
            switch (style)
            {
                case CombatStyle.Strength: return SkillIds.Strength;
                case CombatStyle.Defence: return SkillIds.Defence;
                case CombatStyle.Magic: return SkillIds.Magic;
                default: return SkillIds.Attack;
            }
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
