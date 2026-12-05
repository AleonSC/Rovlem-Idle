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
            get { double d = Duration; return d <= 0 ? 0 : System.Math.Min(1, elapsed / d); }
        }

        public override void Tick(double dt)
        {
            Game.State.Stats.Add(Stat.SkillSeconds(Skill.Id), dt);
            elapsed += dt;
            Advance(false);
        }

        public override void ActiveClick()
        {
            elapsed += Duration * GameRules.ActiveClickFraction;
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

        void Complete(bool fromClick)
        {
            var bank = Game.State.Bank;
            if (!bank.HasAll(Node.Inputs)) { Game.StopAction("Out of materials"); return; }

            int mastery = MasteryLevel;
            var info = new ActionCompletedInfo { SkillId = Skill.Id, NodeId = Node.Id, Xp = Node.Xp, FromClick = fromClick };

            if (Node.Inputs.Count > 0)
            {
                info.Preserved = Game.Rng.NextDouble() < Mastery.PreserveChance(mastery);
                if (!info.Preserved) bank.TryRemoveAll(Node.Inputs);
            }

            info.Doubled = Game.Rng.NextDouble() < Mastery.DoubleChance(mastery);
            Game.RollDrops(Node.Outputs, info.Doubled ? 2 : 1, info.Gained);

            var stats = Game.State.Stats;
            stats.Add(Stat.SkillActions(Skill.Id), 1);
            stats.Add(Stat.NodeActions(Node.Id), 1);
            if (info.Doubled) stats.Add(Stat.SkillDoubles(Skill.Id), 1);
            if (info.Preserved) stats.Add(Stat.SkillPreserved(Skill.Id), 1);

            Game.AddXp(Skill.Id, Node.Xp);
            Game.AddMasteryXp(Skill.Id, Node.Id, Node.MasteryXpPerAction);
            Game.RollPet(Skill.Id, Node.ActionSeconds);
            Game.RaiseCompleted(info);

            if (!bank.HasAll(Node.Inputs)) Game.StopAction("Out of materials");
        }

        public override ActionSave Capture()
        {
            return new ActionSave { Kind = ActionSave.KindSkill, SkillId = Skill.Id, NodeId = Node.Id, Timer = elapsed };
        }
    }
}
