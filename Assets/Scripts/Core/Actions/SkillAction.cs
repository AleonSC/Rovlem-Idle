namespace Rovlem
{
    /// <summary>Repeats one node (chop a tree, smelt a bar) until stopped or out of materials.</summary>
    public sealed class SkillAction : GameAction
    {
        public readonly SkillDef Skill;
        public readonly NodeDef Node;
        double elapsed;

        public SkillAction(Game game, SkillDef skill, NodeDef node, double elapsed) : base(game)
        {
            Skill = skill;
            Node = node;
            this.elapsed = elapsed;
            // A save taken mid-knockout: a stun longer than the node's own can only be one.
            knockedOut = node.Theft != null && -elapsed > node.Theft.StunSeconds;
        }

        public override string Describe { get { return Skill.Name + ": " + Node.Name; } }

        int MasteryLevel { get { return Game.State.Skill(Skill.Id).MasteryLevel(Node.Id); } }

        /// <summary>Seconds per action after mastery and shop boosts (workers, tools, know-how).</summary>
        public double Duration
        {
            get { return Game.ActionSeconds(Node); }
        }

        public override double Progress01
        {
            get { double d = Duration; return d <= 0 || elapsed < 0 ? 0 : System.Math.Min(1, elapsed / d); }
        }

        /// <summary>Thieving: seconds of stun left after getting caught (the timer runs below zero).</summary>
        public double StunLeft { get { return elapsed < 0 ? -elapsed : 0; } }

        bool knockedOut;
        /// <summary>Thieving: the stun is a knockout (Stature hit 0), not a normal one.</summary>
        public bool KnockedOut { get { return knockedOut && elapsed < 0; } }

        /// <summary>Thieving: current success chance, or 1 for normal nodes.</summary>
        public double SuccessChance
        {
            get { return Node.Theft == null ? 1 : TheftDef.Chance(Node, Game.State.Level(Skill.Id), MasteryLevel); }
        }

        public override double Tick(double dt)
        {
            // Overtime changes the speed when it runs out, so run up to that moment first: one big offline tick
            // then gives the same result as many small live ones.
            double overtime = Game.State.OvertimeLeft(Skill.Id);
            if (overtime <= 0 || Game.Boosts(Skill.Id).Hired == 0 || Node.QuestId != null) return TickAtSpeed(dt); // quest nodes ignore shop speed
            double first = System.Math.Min(dt, overtime);
            double unused = TickAtSpeed(first);
            Game.SpendOvertime(Skill.Id, first - unused);
            if (first >= dt || Game.CurrentAction != this) return unused + (dt - first);
            return TickAtSpeed(dt - first);
        }

        double TickAtSpeed(double dt)
        {
            var key = Stat.SkillSeconds(Skill.Id);
            Game.State.Stats.Add(key, dt); // before completing, so a pet found now records the time
            double rest = 0;
            if (Node.Theft != null) rest = TickTheft(dt);
            else
            {
                elapsed += dt;
                Advance(false);
            }
            // Ended part-way: whatever is past the last completed action wasn't used.
            double unused = Game.CurrentAction == this ? 0 : System.Math.Min(dt, rest + System.Math.Max(0, elapsed));
            Game.State.Stats.Add(key, -unused);
            return unused;
        }

        /// <summary>
        /// Thieving: Stature regenerates between attempts, one slice at a time, so a big offline tick
        /// restores exactly as much as many small live ones. Returns time not reached when it stopped.
        /// </summary>
        double TickTheft(double dt)
        {
            double rest = dt;
            while (rest > 0 && Game.CurrentAction == this)
            {
                double step = System.Math.Min(rest, System.Math.Max(0, Duration - elapsed));
                PlayerStature.Regen(Game.State, step);
                elapsed += step;
                rest -= step;
                Advance(false);
            }
            return rest;
        }

        public override void ActiveClick()
        {
            if (elapsed < 0) return; // stunned: clicks don't help
            elapsed += Duration * GameRules.ActiveClickFraction;
            clicked += Duration * GameRules.ActiveClickFraction;
            Advance(true);
        }

        void Advance(bool fromClick)
        {
            while (Game.CurrentAction == this && elapsed >= Duration)
            {
                elapsed -= Duration;
                Complete(fromClick);
            }
        }

        /// <summary>Action time skipped by clicks since the last completion (not real time spent).</summary>
        double clicked;

        /// <summary>
        /// Real seconds this action took, for the pet roll: the boosted time (workers, tools, mastery, overtime) less
        /// what clicks skipped. Pets come once per <see cref="GameRules.PetAverageHours"/> of training on average,
        /// however fast you work, so speed-ups don't make them more common per hour.
        /// </summary>
        double PetSeconds()
        {
            double s = System.Math.Max(0, Duration - clicked);
            clicked = 0;
            return s;
        }

        void Complete(bool fromClick)
        {
            var bank = Game.State.Bank;
            if (!Game.HasInputs(Node)) { Game.StopAction("Out of materials"); return; }

            int mastery = MasteryLevel;
            var info = new ActionCompletedInfo { SkillId = Skill.Id, NodeId = Node.Id, Xp = Node.Xp, FromClick = fromClick };

            if (Node.Theft != null && Game.Rng.NextDouble() >= TheftDef.Chance(Node, Game.State.Level(Skill.Id), mastery))
            {
                Caught(info);
                return;
            }

            if (Node.Inputs.Count > 0)
            {
                info.Preserved = Game.Rng.NextDouble() < Game.KeepChance(Node);
                if (!info.Preserved) bank.TryRemoveAll(Game.Inputs(Node));
            }

            // Foraging: a pick may turn up junk instead of the plant; the chance fades out with mastery (no roll once gone).
            var forage = Node.Forage;
            if (forage != null && forage.Clean(mastery) < 1) info.Junk = Game.Rng.NextDouble() < forage.Junk(mastery);
            if (info.Junk) Game.RollDrops(new[] { new Drop(forage.JunkItemId) }, 1, info.Gained);
            else
            {
                info.Doubled = Game.Rng.NextDouble() < Game.DoubleChance(Node);
                Game.RollDrops(Node.Outputs, (info.Doubled ? 2 : 1) * Game.Yield(Node), info.Gained);
            }

            var stats = Game.State.Stats;
            stats.Add(Stat.SkillActions(Skill.Id), 1);
            stats.Add(Stat.NodeActions(Node.Id), 1);
            if (info.Doubled) stats.Add(Stat.SkillDoubles(Skill.Id), 1);
            if (info.Preserved) stats.Add(Stat.SkillPreserved(Skill.Id), 1);
            if (info.Junk) stats.Add(Stat.SkillJunk(Skill.Id), 1);

            Game.AddXp(Skill.Id, Node.Xp);
            Game.SpendTotem(TotemKind.Skilling);
            if (Node.QuestId == null) Game.AddMasteryXp(Skill.Id, Node.Id, Node.MasteryXpPerAction);
            double petSeconds = PetSeconds();
            Game.RollPet(Skill.Id, petSeconds);
            if (Node.QuestId != null) Game.RollPet(SkillIds.Questing, petSeconds); // quest work can turn up the Questing pet
            Game.RollWishOrb(petSeconds);
            Game.RaiseCompleted(info);

            if (!Game.HasInputs(Node)) Game.StopAction("Out of materials");
        }

        /// <summary>
        /// Failed pickpocket: no loot, 25% XP (<see cref="GameRules.TheftFailXp"/>), lose Stature, get stunned. At 0
        /// Stature you're knocked out: a long stun (<see cref="GameRules.KnockoutStunSeconds"/>), then Stature refills
        /// and the action carries on.
        /// </summary>
        void Caught(ActionCompletedInfo info)
        {
            var st = Game.State;
            PlayerStature.Ensure(st);
            info.Failed = true;
            info.Xp = Node.Xp * GameRules.TheftFailXp;
            Game.AddXp(Skill.Id, info.Xp);
            info.Damage = Node.Theft.RollHit(Game.Rng.NextDouble(), Game.State.Skill(Skill.Id).MasteryLevel(Node.Id));
            PlayerStature.Hurt(st, info.Damage);
            st.Stats.Add(Stat.SkillActions(Skill.Id), 1);
            st.Stats.Add(Stat.SkillFails(Skill.Id), 1);
            st.Stats.Add(Stat.TheftDamage, info.Damage);
            elapsed -= Node.Theft.StunSeconds;
            knockedOut = false;
            PlayerStature.AutoDrink(Game);
            if (st.PlayerStature <= 0)
            {
                info.KnockedOut = true;
                knockedOut = true;
                elapsed -= GameRules.KnockoutStunSeconds - Node.Theft.StunSeconds;
                PlayerStature.Refill(st);
                st.Stats.Add(Stat.KnockedOut, 1);
            }
            double petSeconds = PetSeconds(); // every attempt counts towards the pet
            Game.RollPet(Skill.Id, petSeconds);
            if (Node.QuestId != null) Game.RollPet(SkillIds.Questing, petSeconds);
            Game.RollWishOrb(petSeconds);
            Game.RaiseCompleted(info);
        }

        public override ActionSave Capture()
        {
            return new ActionSave { Kind = ActionSave.KindSkill, SkillId = Skill.Id, NodeId = Node.Id, Timer = elapsed };
        }
    }
}
