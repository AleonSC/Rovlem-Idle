using System;

namespace Rovlem
{
    /// <summary>Player and monster stats derived from levels. Gear bonuses plug in here later.</summary>
    public static class CombatFormulas
    {
        public static int PlayerMaxHp(int hitpointsLevel) { return hitpointsLevel * 10; }
        public static int PlayerMaxHit(int strengthLevel) { return 10 + (int)Math.Floor(strengthLevel * 1.3); }
        public static double Rating(int level) { return (level + 8) * 64.0; }

        public static double HitChance(double accuracy, double evasion)
        {
            if (accuracy > evasion) return 1 - (evasion + 2) / (2 * (accuracy + 1));
            return accuracy / (2 * (evasion + 1));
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

        public CombatAction(Game game, MonsterDef monster, double playerTimer, double monsterHp) : base(game)
        {
            Monster = monster;
            this.playerTimer = Math.Max(0, playerTimer);
            monsterTimer = monster.AttackSeconds;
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
            double chance = CombatFormulas.HitChance(
                CombatFormulas.Rating(st.Level(SkillIds.Attack)), CombatFormulas.Rating(Monster.DefenceLevel));
            var hit = new CombatHitInfo { ByPlayer = true, MonsterId = Monster.Id, Hit = Game.Rng.NextDouble() < chance };
            if (hit.Hit)
            {
                hit.Damage = (int)Math.Min(MonsterHp, Game.Rng.Range(1, CombatFormulas.PlayerMaxHit(st.Level(SkillIds.Strength))));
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
                Kills++;
                Game.RaiseKilled(Monster.Id);
                respawnTimer = GameRules.MonsterRespawnSeconds;
            }
        }

        void MonsterAttack()
        {
            var st = Game.State;
            double chance = CombatFormulas.HitChance(
                CombatFormulas.Rating(Monster.AttackLevel), CombatFormulas.Rating(st.Level(SkillIds.Defence)));
            var hit = new CombatHitInfo { ByPlayer = false, MonsterId = Monster.Id, Hit = Game.Rng.NextDouble() < chance };
            if (hit.Hit)
            {
                hit.Damage = Game.Rng.Range(1, Monster.MaxHit);
                st.PlayerHp -= hit.Damage;
                st.Stats.Add(Stat.DamageTaken, hit.Damage);
            }
            Game.RaiseHit(hit);
            AutoEat();
            if (st.PlayerHp <= 0)
            {
                st.PlayerHp = MaxHp;
                st.Stats.Add(Stat.Deaths, 1);
                Game.StopAction("You were defeated by " + Monster.Name);
            }
        }

        void AutoEat() { PlayerHealth.AutoEat(Game); }

        static string StyleSkill(CombatStyle style)
        {
            switch (style)
            {
                case CombatStyle.Strength: return SkillIds.Strength;
                case CombatStyle.Defence: return SkillIds.Defence;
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
            };
        }
    }
}
