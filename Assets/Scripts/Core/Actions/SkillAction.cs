using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>Repeats one node (chop a tree, smelt a bar) until stopped or out of materials.</summary>
    public sealed class SkillAction : GameAction
    {
        public readonly SkillDef Skill;
        public readonly NodeDef Node;
        /// <summary>Husbandry tending (Game.StartTending): the pen slot of the animal (-1 for any other node) and what is
        /// being done to it (moves on by itself once its need is maxed).</summary>
        public readonly int PenSlot = -1;
        public CareKind Care { get; private set; }
        double elapsed;

        public SkillAction(Game game, SkillDef skill, NodeDef animal, double elapsed, int penSlot, CareKind care) : this(game, skill, animal, elapsed)
        {
            PenSlot = penSlot;
            Care = care;
        }

        public SkillAction(Game game, SkillDef skill, NodeDef node, double elapsed) : base(game)
        {
            Skill = skill;
            Node = node;
            this.elapsed = elapsed;
            // A save taken mid-knockout: a stun longer than the node's own can only be one.
            knockedOut = node.Theft != null && -elapsed > node.Theft.StunSeconds;
        }

        public override string Describe
        {
            get { return Skill.Name + ": " + (PenSlot >= 0 ? (Care == CareKind.Feed ? "Feeding " : Care == CareKind.Play ? "Playing with " : "Grooming ") + Node.Name : Node.Name); }
        }

        int ProficiencyLevel { get { return Game.State.Skill(Skill.Id).ProficiencyLevel(Node.Id); } }

        /// <summary>Seconds per action after proficiency and shop boosts (workers, tools, encyclopedia).</summary>
        public double Duration
        {
            get { return PenSlot >= 0 ? Game.TendSeconds(Node) : Game.ActionSeconds(Node); }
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
            get { return Node.Theft == null ? 1 : TheftChance(); }
        }

        /// <summary>Thieving success chance (stealth vs perception) with the Slippery gloves' cut to the chance of getting caught.</summary>
        double TheftChance()
        {
            double c = Game.TheftChance(Node);
            return 1 - (1 - c) * (1 - Gloves.Value(Game.Content, Game.State, Skill.Id, GlovePerk.Slippery))
                * (1 - Devotion.Bonus(Game.Content, Game.State, BlessingKind.Luck, null)); // Pellwick's blessing
        }

        /// <summary>The worn skill gloves' perk for this node (quest nodes get none), or null.</summary>
        GloveDef WornGloves() { return Node.QuestId == null ? Gloves.Worn(Game.Content, Game.State, Skill.Id) : null; }

        static double PerkValue(GloveDef gloves, GlovePerk perk) { return gloves != null && gloves.Perk == perk ? gloves.Value : 0; }

        public override double Tick(double dt)
        {
            // Overtime and a temp worker change the speed when they run out, so run up to that moment first: one big
            // offline tick then gives the same result as many small live ones.
            double timed = Game.CrewTimeLeft(Skill.Id, Node);
            if (timed <= 0 || Node.QuestId != null) return TickAtSpeed(dt); // quest nodes ignore shop speed
            double first = System.Math.Min(dt, timed);
            double unused = TickAtSpeed(first);
            Game.SpendCrewTime(Skill.Id, first - unused);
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
            double push = Duration * GameRules.ActiveClickFraction * (1 + PerkValue(WornGloves(), GlovePerk.Nimble));
            elapsed += push;
            clicked += push;
            Advance(true);
        }

        void Advance(bool fromClick)
        {
            while (Game.CurrentAction == this)
            {
                double d = Duration;
                if (elapsed < d) break;
                elapsed -= d;
                Complete(fromClick);
            }
        }

        /// <summary>Action time skipped by clicks since the last completion (not real time spent).</summary>
        double clicked;

        /// <summary>
        /// Real seconds this action took, for the pet roll: the boosted time (workers, tools, proficiency, overtime) less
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
            if (PenSlot >= 0) { CompleteTend(fromClick); return; }
            if (!Game.HasInputs(Node)) { Game.StopAction("Out of materials"); return; }

            int proficiency = ProficiencyLevel;
            double share = Game.XpShare(Node); // workers add items, not XP
            var info = new ActionCompletedInfo { SkillId = Skill.Id, NodeId = Node.Id, Xp = Node.Xp * share, FromClick = fromClick };

            if (Node.Theft != null && Game.Rng.NextDouble() >= TheftChance())
            {
                Caught(info);
                return;
            }

            if (Node.Pyre != null) Game.RefillIncense(); // a stick made since the last burnt out
            double favor = Node.Pyre != null ? Game.FavorPerBurn(Node) : 0; // Devotion: what this burn's offering is worth, before it burns
            if (Node.QuestId == null) Game.RefillPotion(PotionKind.Skilling); // a potion brewed since the last one ran out
            UseInputs(info);

            var gloves = WornGloves();
            info.Junk = Game.RollJunk(Node, proficiency, gloves != null && gloves.Perk == GlovePerk.NoJunk, info.Gained, Game.Rng);
            if (!info.Junk && Game.RollBurn(Node, info.Gained, Game.Rng))
            {
                info.Junk = info.Burnt = true; // the inputs went into it all the same
                info.Xp *= GameRules.BurnXpShare;
            }
            if (!info.Junk)
            {
                info.Extra = Game.RollExtra(Node, Game.Rng);
                IList<Drop> outputs = Node.SiftsSeeds ? Sifting.Loot(Game) : (IList<Drop>)Node.Outputs;
                double cooked = PerkValue(gloves, GlovePerk.Cooked);
                if (cooked > 0 && Game.Rng.NextDouble() < cooked) outputs = Gloves.Cook(Game.Content, outputs);
                // Thieving: stealth above the mark's perception makes its stealth item likelier.
                if (Node.Theft != null) outputs = Stealth.BoostItems(Game.Content, outputs, Stealth.ItemFactor(Node, Game.StealthOn(Node)));
                Game.RollDrops(outputs, (1 + info.Extra) * Game.Yield(Node), info.Gained);
                // Cooking's Butchery: now and then the meat comes double.
                if (Node.Butchers != null && Game.Rng.NextDouble() < Butchery.DoubleChance(Game.State, Node))
                {
                    Game.RollDrops(new[] { outputs[0] }, (1 + info.Extra) * Game.Yield(Node), info.Gained);
                    info.DoubleMeat = true;
                }
                // A supply (Sailing's sea charts): one per action while the bank holds any, for one more roll of the
                // coins and rare finds. Cargo (other skills' materials) isn't rolled again: it stays under their rates.
                if (Node.Supply != null && Game.State.Bank.TryRemove(Node.Supply, 1))
                {
                    Game.RollDrops(Drop.WithoutCargo(outputs), Game.Yield(Node), info.Gained);
                    Game.State.Stats.Add(Stat.SuppliesUsed, 1);
                }
                GlovePerks(gloves, info);
            }
            if (Node.Survey != null) Game.Survey(Node, info); // Cartography: count it on the map

            Game.CountAction(Node, info.Doubled, info.Junk);
            Game.AddXp(Skill.Id, info.Xp);
            Game.SpendTotem(TotemKind.Skilling, share);
            if (Node.QuestId == null) Game.SpendPotion(PotionKind.Skilling, share);
            if (Node.QuestId == null) Game.AddProficiencyXp(Skill.Id, Node.Id, Node.ProficiencyXpPerAction * share * (1 + PerkValue(gloves, GlovePerk.Proficiency)));
            double seconds = PetSeconds();
            if (Node.Pyre != null) Game.PyreBurned(Node, info, favor, seconds); // Devotion: favor and the relic roll
            RollFinds(seconds); // quest work can turn up the Questing pet too
            Game.RaiseCompleted(info);

            if (!Game.HasInputs(Node)) Game.StopAction("Out of materials");
            else if ((info.Charted || info.PoiExplored) && !Game.State.MapAutoExplore)
                Game.StopAction(info.Charted ? "Tile charted" : "Explored"); // Cartography: auto explore off
        }

        /// <summary>The pet (and on quest work the Questing pet) and wish orb rolls for the real time this action took.</summary>
        void RollFinds(double seconds) { Game.RollFinds(Skill.Id, Node.QuestId != null ? SkillIds.Questing : null, seconds); }

        /// <summary>The skill gloves' extra finds: a bird nest, a sapphire, or Inscription's coins.</summary>
        void GlovePerks(GloveDef gloves, ActionCompletedInfo info)
        {
            double nest = PerkValue(gloves, GlovePerk.Nest), gem = PerkValue(gloves, GlovePerk.Gem), stipend = PerkValue(gloves, GlovePerk.Stipend);
            if (nest > 0 && Game.Rng.NextDouble() < nest) Game.GainDrop("bird_nest", 1, info.Gained, Game.Rng);
            if (gem > 0 && Game.Rng.NextDouble() < gem) Game.GainDrop("sapphire", 1, info.Gained, Game.Rng);
            if (stipend > 0)
            {
                double worth = 0;
                foreach (var g in info.Gained)
                {
                    var it = Game.Content.Item(g.ItemId);
                    if (it != null && g.ItemId != ItemIds.Coins) worth += (double)it.SellValue * g.Count;
                }
                long coins = (long)System.Math.Round(worth * stipend);
                if (coins > 0) Game.GainDrop(ItemIds.Coins, (int)coins, info.Gained, Game.Rng);
            }
        }

        /// <summary>Dev tool: get caught now with no Stature left, so it's a knockout. False if this isn't thieving.</summary>
        internal bool DevKnockOut()
        {
            if (Node.Theft == null) return false;
            elapsed = 0; // any stun in progress ends: the knockout's stun starts from now
            Game.State.PlayerStature = 0; // a tea can't save you at 0, and any hit keeps it there
            Caught(new ActionCompletedInfo { SkillId = Skill.Id, NodeId = Node.Id, Xp = Node.Xp });
            return true;
        }

        /// <summary>Use up the node's inputs, unless a keep roll saves them. A chest's lockpick goes on every attempt, caught or not.</summary>
        void UseInputs(ActionCompletedInfo info)
        {
            if (Node.Inputs.Count == 0) return;
            info.Preserved = Game.Rng.NextDouble() < Game.KeepChance(Node);
            if (!info.Preserved)
            {
                Game.TakeInputs(Node);
                // Herblore's gloves: now and then a bought supply (the vial) comes back.
                double spare = PerkValue(WornGloves(), GlovePerk.Spare);
                if (spare > 0 && Game.Rng.NextDouble() < spare)
                    foreach (var i in Game.Inputs(Node))
                        if (Game.Content.Item(i.ItemId) != null && Game.Content.Item(i.ItemId).ShopPrice > 0) Game.State.Bank.Add(i.ItemId, i.Count);
            }
            if (info.Preserved) Game.State.Stats.Add(Stat.SkillPreserved(Skill.Id), 1);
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
            info.Xp = Game.XpPerAction(Node) * GameRules.TheftFailXp;
            Game.AddXp(Skill.Id, info.Xp);
            info.Damage = Node.Theft.RollHit(Game.Rng.NextDouble(), Game.State.Skill(Skill.Id).ProficiencyLevel(Node.Id));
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
                elapsed -= PlayerHealth.KnockoutSeconds(Game.Content, st) - Node.Theft.StunSeconds;
                PlayerStature.Refill(st);
                st.Stats.Add(Stat.KnockedOut, 1);
            }
            RollFinds(PetSeconds()); // every attempt counts towards the pet
            UseInputs(info); // the lockpick snaps even when you're caught
            Game.RaiseCompleted(info);
            if (!Game.HasInputs(Node)) Game.StopAction("Out of materials");
        }

        /// <summary>
        /// One tending action (Husbandry): its need rises (Game.TendOnce). Once maxed, tending moves on to the animal's next
        /// need that isn't, and stops when all are (or feeding runs out of crops).
        /// </summary>
        void CompleteTend(bool fromClick)
        {
            string why = Game.CanTend(PenSlot, Care);
            if (why != null && !Switch()) { Game.StopAction(why); return; }
            var info = new ActionCompletedInfo { SkillId = Skill.Id, NodeId = Node.Id, FromClick = fromClick };
            Game.TendOnce(PenSlot, Care, info);
            RollFinds(PetSeconds());
            Game.RaiseCompleted(info);
            if (Game.CanTend(PenSlot, Care) != null && !Switch())
                Game.StopAction(Game.MaxedNeeds(PenSlot) == 3 ? Node.Name + " is maxed out until the next harvest" : Game.CanTend(PenSlot, Care));
        }

        /// <summary>Move on to the animal's next need that can be tended; false if there is none.</summary>
        bool Switch()
        {
            int next = Game.NextTendCare(PenSlot, Care);
            if (next < 0) return false;
            Care = (CareKind)next;
            Game.State.CurrentAction = Capture();
            Game.RaiseActionChanged();
            return true;
        }

        public override ActionSave Capture()
        {
            return new ActionSave { Kind = ActionSave.KindSkill, SkillId = Skill.Id, NodeId = Node.Id, Timer = elapsed, PenSlot = PenSlot, Care = (int)Care };
        }
    }
}
