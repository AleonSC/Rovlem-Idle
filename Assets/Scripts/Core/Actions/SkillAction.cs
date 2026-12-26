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
        /// <summary>Part of a round of the pens (Game.StartRound): once this animal is done, on to the next.</summary>
        public bool Round { get; internal set; }

        /// <summary>
        /// Seconds into each crew member's own swing: [0] is you, then each hired worker and a temp worker. Each works
        /// their own pace (an overtime worker faster), so a click pushes only yours and a caught thief is stunned alone.
        /// A timer runs below zero while that member is stunned. Together they make what the old shared action did.
        /// </summary>
        readonly List<double> timers = new List<double> { 0 };
        /// <summary>Thieving: whether each member's stun is a knockout (Stature hit 0), not a normal one.</summary>
        readonly List<bool> knocked = new List<bool> { false };

        public SkillAction(Game game, SkillDef skill, NodeDef animal, double elapsed, int penSlot, CareKind care) : this(game, skill, animal, elapsed)
        {
            PenSlot = penSlot;
            Care = care;
        }

        public SkillAction(Game game, SkillDef skill, NodeDef node, double elapsed) : base(game)
        {
            Skill = skill;
            Node = node;
            timers[0] = elapsed;
            knocked[0] = WasKnockedOut(elapsed);
        }

        /// <summary>Restores the workers' own timers from a save (none in saves from before they had them).</summary>
        internal void RestoreCrew(IList<double> crew)
        {
            if (crew == null) return;
            foreach (var t in crew) { timers.Add(t); knocked.Add(WasKnockedOut(t)); }
        }

        /// <summary>Seconds of this unbroken stretch at a node that settles (<see cref="Settling"/>); 0 at any other.</summary>
        public double Stayed { get; private set; }

        /// <summary>Extra speed from staying (0.10 = 10% faster).</summary>
        public double SettleBonus { get { return Node.Settles ? Settling.Bonus(Stayed) : 0; } }

        /// <summary>Restores how long you had stayed from a save.</summary>
        internal void RestoreStay(double stayed) { if (Node.Settles) Stayed = System.Math.Max(0, stayed); }

        /// <summary>A save taken mid-knockout: a stun longer than the node's own can only be one.</summary>
        bool WasKnockedOut(double t) { return Node.Theft != null && -t > Node.Theft.StunSeconds; }

        public override string Describe
        {
            get { return Skill.Name + ": " + (PenSlot >= 0 ? (Care == CareKind.Feed ? "Feeding " : Care == CareKind.Play ? "Playing with " : "Grooming ") + Node.Name : Node.Name); }
        }

        int ProficiencyLevel { get { return Game.State.Skill(Skill.Id).ProficiencyLevel(Node.Id); } }

        /// <summary>Seconds per action of the whole crew together after proficiency and shop boosts (workers, tools, encyclopedia),
        /// the bait in your trap and what staying put has earned.</summary>
        public double Duration
        {
            get { return PenSlot >= 0 ? Game.TendSeconds(Node) : Game.CrewSeconds(Node, Game.BaitSet(Node)) / (1 + SettleBonus); }
        }

        /// <summary>Hired and temp workers work this node (not quest nodes, plots or tending).</summary>
        bool Crewed { get { return PenSlot < 0 && Game.Crewed(Node); } }

        /// <summary>Workers on the job besides you: the timers follow the crew as it is hired or a temp worker leaves.</summary>
        void SyncCrew(SkillBoosts b)
        {
            int n = Crewed ? b.Crew : 1;
            if (timers.Count > n) { timers.RemoveRange(n, timers.Count - n); knocked.RemoveRange(n, knocked.Count - n); }
            while (timers.Count < n) { timers.Add(0); knocked.Add(false); }
        }

        /// <summary>Seconds one swing takes member i (0 = you): the crew's time times its power, over the member's own
        /// (a hired worker on overtime or drilled works faster). The members' rates add up to the crew's.</summary>
        double MemberSeconds(SkillBoosts b, int i)
        {
            if (!Crewed) return Duration;
            double plain = Game.ActionSeconds(Node) / (1 + SettleBonus) * b.WorkerPower / b.MemberPower(i);
            return i == 0 && Game.BaitSet(Node) ? plain * (1 - GameRules.BaitCut) : plain; // Hunter: bait is yours alone
        }

        /// <summary>Members working now: you, then each hired worker and a temp worker.</summary>
        public int CrewSize { get { return timers.Count; } }

        /// <summary>Member i's swing so far, 0-1 (0 while stunned).</summary>
        public double MemberProgress01(int i)
        {
            if (i < 0 || i >= timers.Count || timers[i] < 0) return 0;
            double d = MemberSeconds(Game.Boosts(Skill.Id), i);
            return d <= 0 ? 0 : System.Math.Min(1, timers[i] / d);
        }

        /// <summary>Seconds until member i's swing lands (a full swing's while stunned).</summary>
        public double MemberSecondsLeft(int i)
        {
            if (i < 0 || i >= timers.Count) return 0;
            return System.Math.Max(0, MemberSeconds(Game.Boosts(Skill.Id), i) - System.Math.Max(0, timers[i]));
        }

        /// <summary>Thieving: seconds of stun left for member i after getting caught.</summary>
        public double MemberStunLeft(int i) { return i >= 0 && i < timers.Count && timers[i] < 0 ? -timers[i] : 0; }

        /// <summary>Thieving: member i's stun is a knockout.</summary>
        public bool MemberKnockedOut(int i) { return MemberStunLeft(i) > 0 && knocked[i]; }

        /// <summary>Your own swing (the action bar): workers keep their own pace.</summary>
        public override double Progress01 { get { return MemberProgress01(0); } }

        /// <summary>Thieving: seconds of your stun left after getting caught (the timer runs below zero).</summary>
        public double StunLeft { get { return MemberStunLeft(0); } }

        /// <summary>Thieving: your stun is a knockout (Stature hit 0), not a normal one.</summary>
        public bool KnockedOut { get { return MemberKnockedOut(0); } }

        /// <summary>Thieving: current success chance, or 1 for normal nodes.</summary>
        public double SuccessChance
        {
            get { return Node.Theft == null ? 1 : TheftChance(); }
        }

        /// <summary>Thieving success chance (stealth vs perception) with the Slippery gloves' cut to the chance of getting caught.</summary>
        double TheftChance()
        {
            return Game.TheftChanceWorn(Node);
        }

        /// <summary>The worn skill gloves' perk for this node (quest nodes get none), or null.</summary>
        GloveDef WornGloves() { return Node.QuestId == null ? Gloves.Worn(Game.Content, Game.State, Skill.Id) : null; }

        static double PerkValue(GloveDef gloves, GlovePerk perk) { return gloves != null && gloves.Perk == perk ? gloves.Value : 0; }

        public override double Tick(double dt)
        {
            if (!Node.Settles) return TickCrew(dt);
            // It gets faster at each full minute, so run up to that moment first: one big offline tick then gives the
            // same result as many small live ones.
            double rest = dt;
            while (rest > 0 && Game.CurrentAction == this)
            {
                double step = System.Math.Min(rest, Settling.SecondsToNext(Stayed));
                double unused = TickCrew(step);
                Stayed += step - unused;
                rest -= step - unused;
                if (unused > 0) break; // it ended part-way
            }
            return rest;
        }

        double TickCrew(double dt)
        {
            // Overtime and a temp worker change the speed when they run out, so run up to that moment first: one big
            // offline tick then gives the same result as many small live ones.
            double timed = Game.CrewTimeLeft(Skill.Id, Node);
            // Only crewed work spends it: quest nodes ignore shop speed, and tending gets no workers or overtime.
            if (timed <= 0 || !Crewed) return TickAtSpeed(dt);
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
            var b = Game.Boosts(Skill.Id);
            SyncCrew(b);
            // Event by event: run everyone up to the next swing that lands, then land it, so a big offline tick gives
            // exactly what many small live ones do.
            double rest = dt;
            while (rest > 0 && Game.CurrentAction == this)
            {
                int next = 0;
                double wait = double.MaxValue;
                for (int i = 0; i < timers.Count; i++)
                {
                    double w = System.Math.Max(0, MemberSeconds(b, i) - timers[i]);
                    if (w < wait) { wait = w; next = i; }
                }
                double step = System.Math.Min(rest, wait);
                for (int i = 0; i < timers.Count; i++) timers[i] += step;
                rest -= step;
                if (step < wait) break;
                // Landed: what ran past the swing (a click, a crew that just got faster) carries on into the next one.
                timers[next] = wait > 0 ? 0 : timers[next] - MemberSeconds(b, next);
                Complete(next, false);
            }
            // Ended part-way: whatever is past the last completed action wasn't used.
            double unused = Game.CurrentAction == this ? 0 : System.Math.Min(dt, rest);
            Game.State.Stats.Add(key, -unused);
            return unused;
        }

        public override void ActiveClick()
        {
            if (timers[0] < 0) return; // stunned: clicks don't help
            var b = Game.Boosts(Skill.Id);
            SyncCrew(b);
            // A click pushes your own swing only: the workers keep their pace.
            double own = MemberSeconds(b, 0);
            double push = GameRules.ClickPush(own) * (1 + PerkValue(WornGloves(), GlovePerk.Nimble));
            timers[0] += push;
            clicked += push * Duration / own; // in the crew's time, as the pet roll counts it
            while (Game.CurrentAction == this && timers[0] >= own)
            {
                timers[0] -= own;
                Complete(0, true);
                own = MemberSeconds(b, 0);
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

        /// <summary>Member's swing landed (0 = you).</summary>
        void Complete(int member, bool fromClick)
        {
            if (PenSlot >= 0) { CompleteTend(fromClick); return; }
            if (!Game.HasInputs(Node)) { Game.StopAction("Out of materials"); return; }
            string full = Game.WellFullReason(Node); // Arcana: no room left in the store
            if (full != null) { Game.StopAction(full); return; }

            int proficiency = ProficiencyLevel;
            bool yours = member == 0; // workers add items, not XP: only your own swings give it (and use what boosts it)
            var info = new ActionCompletedInfo { SkillId = Skill.Id, NodeId = Node.Id, Xp = yours ? Node.Xp : 0, FromClick = fromClick, Member = member };

            if (Node.Theft != null && Game.Rng.NextDouble() >= TheftChance())
            {
                Caught(info, member);
                return;
            }

            bool devotion = Incense.UsesCharge(Skill.Id, Node); // Devotion actions, but not making incense
            if (devotion) Game.RefillIncense(); // a stick made since the last burnt out
            double favor = Node.Pyre != null ? Game.FavorPerBurn(Node) : 0; // Devotion: what this burn's offering is worth, before it burns
            if (Node.QuestId == null) Game.RefillPotion(PotionKind.Skilling); // a potion brewed since the last one ran out
            double star = Star; // before the dose is spent
            UseInputs(info);

            var gloves = WornGloves();
            Give(info, proficiency, gloves, star);
            if (Node.Survey != null) Game.Survey(Node, info); // Cartography: count it on the map
            if (Node.Repair > 0) Game.RepairShack(Node, info); // Construction: one of the shack's repairs
            if (Node.Edge != EdgeSite.None) Game.EdgeTry(Node, info); // the ice wall or the firmament: a remark (before CountAction)
            if (Node.Well != null) Game.FillWell(Node); // Arcana: the cast fills its store
            else Game.DrinkWells(Node); // a well helping this action gives up a unit

            Game.CountAction(Node, info.Doubled, info.Junk);
            bool reflect = yours && Node.QuestId == null && Node.Repair == 0 && Potions.ReflectionDue(Game.Content, Game.State); // a repair is done once
            if (yours)
            {
                Game.AddXp(Skill.Id, info.Xp, Node.QuestId == null ? XpCharges.Both : XpCharges.Totem); // quest work spends no potion
                Game.SpendTotem(TotemKind.Skilling);
                if (Node.QuestId == null)
                {
                    Game.SpendPotion(PotionKind.Skilling);
                    Game.AddProficiencyXp(Skill.Id, Node.Id, Node.ProficiencyXpPerAction * (1 + PerkValue(gloves, GlovePerk.Proficiency)));
                }
            }
            double seconds = PetSeconds();
            if (Node.Pyre != null) Game.PyreBurned(Node, info, favor, seconds); // Devotion: favor and the relic roll
            if (devotion) Game.SpendIncense(); // a Devotion action uses a charge of the lit stick
            if (yours && Game.BaitSet(Node)) Game.SpendBait(Node);
            RollFinds(seconds * (1 + star)); // quest work can turn up the Questing pet too
            Game.RaiseCompleted(info);
            if (reflect && Game.CurrentAction == this && Game.WellFullReason(Node) == null) Reflect(info, proficiency, gloves);

            if (info.Repaired) Game.StopAction("Repaired"); // a repair is done once
            else if (!Game.HasInputs(Node)) Game.StopAction("Out of materials");
            else if (Game.WellFullReason(Node) != null) Game.StopAction(Game.WellFullReason(Node));
            else if (info.Charted || info.PoiExplored)
                Game.MapMoveOn(Node, info.Charted); // Cartography: the tile queue, else auto explore (off: stop)
            if (yours && Game.CurrentAction == this) Game.SetOutBait(Node); // Hunter: the next catch's bait
        }

        /// <summary>What an action gives, into <paramref name="info"/> and the bank: its drops (or junk, or a burnt dish), a supply's
        /// second roll, what the gloves find and Midas's coins.</summary>
        void Give(ActionCompletedInfo info, int proficiency, GloveDef gloves, double star)
        {
            info.Junk = Game.RollJunk(Node, proficiency, gloves != null && gloves.Perk == GlovePerk.NoJunk, info.Gained, Game.Rng);
            if (!info.Junk && Game.RollBurn(Node, info.Gained, Game.Rng))
            {
                info.Junk = info.Burnt = true; // the inputs went into it all the same
                info.Xp *= GameRules.BurnXpShare;
            }
            if (info.Junk) return;
            info.Extra = Game.RollExtra(Node, Game.Rng);
            IList<Drop> outputs = Node.SiftsSeeds ? Sifting.Loot(Game) : (IList<Drop>)Node.Outputs;
            double cooked = PerkValue(gloves, GlovePerk.Cooked);
            double keen = PerkValue(gloves, GlovePerk.Keen);
            if (star > 0) outputs = Gloves.Likelier(outputs, star, GameRules.HallRareBelow); // a Star Philter: the rare ones
            if (keen > 0) outputs = Gloves.Likelier(outputs, keen);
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
            if (Node.Supply != null && !info.Mirrored && Game.State.Bank.TryRemove(Node.Supply, 1))
            {
                Game.RollDrops(Drop.WithoutCargo(outputs), Game.Yield(Node), info.Gained);
                Game.State.Stats.Add(Stat.SuppliesUsed, 1);
            }
            GlovePerks(gloves, info);
            PayMidas(info);
        }

        /// <summary>Mirror Philter: right after yours, your reflection does the same action once more for nothing. It rolls its own loot
        /// and gives the XP, but takes no time, materials, doses, totem charges or supplies, is never caught, and finds no pet
        /// (that goes by time). <paramref name="yours"/> learns if it finished charting the place, for the stop checks.</summary>
        void Reflect(ActionCompletedInfo yours, int proficiency, GloveDef gloves)
        {
            var info = new ActionCompletedInfo { SkillId = Skill.Id, NodeId = Node.Id, Xp = Node.Xp, Mirrored = true };
            double favor = Node.Pyre != null ? Game.FavorPerBurn(Node) : 0;
            Give(info, proficiency, gloves, 0);
            if (Node.Survey != null && !yours.Charted && !yours.PoiExplored)
            {
                Game.Survey(Node, info);
                yours.Charted = info.Charted;
                yours.PoiExplored = info.PoiExplored;
            }
            if (Node.Well != null) Game.FillWell(Node);
            Game.CountAction(Node, info.Doubled, info.Junk);
            Game.AddXp(Skill.Id, info.Xp, XpCharges.None);
            Game.AddProficiencyXp(Skill.Id, Node.Id, Node.ProficiencyXpPerAction * (1 + PerkValue(gloves, GlovePerk.Proficiency)));
            if (Node.Pyre != null) Game.PyreBurned(Node, info, favor, 0);
            Game.RaiseCompleted(info);
        }

        /// <summary>A Star Philter's bonus here (pets, wish orbs, rare drops), or 0. Quest work spends no dose, so it gets none.</summary>
        double Star { get { return Node.QuestId == null ? Potions.SkillBonus(Game.Content, Game.State, Skill.Id, PotionEffect.Star) : 0; } }

        /// <summary>Midas Philter: what was gathered (stolen too, but not made from materials) also pays a share of its price in coins; the
        /// odd fraction of a coin is a chance of one, so cheap goods pay their share too.</summary>
        void PayMidas(ActionCompletedInfo info)
        {
            if (Skill.Kind != SkillKind.Gathering || Node.QuestId != null || (Node.Theft == null && !Game.Gathers(Node))) return;
            double share = Potions.SkillBonus(Game.Content, Game.State, Skill.Id, PotionEffect.Midas);
            if (share <= 0) return;
            double pay = Worth(info) * share;
            long coins = (long)System.Math.Floor(pay + 1e-9);
            if (Game.Rng.NextDouble() < pay - coins) coins++;
            if (coins > 0) Game.GainDrop(ItemIds.Coins, (int)System.Math.Min(int.MaxValue, coins), info.Gained, Game.Rng);
        }

        /// <summary>What an action's goods sell for (coins it gave don't count).</summary>
        double Worth(ActionCompletedInfo info)
        {
            double worth = 0;
            foreach (var g in info.Gained)
            {
                var it = Game.Content.Item(g.ItemId);
                if (it != null && g.ItemId != ItemIds.Coins) worth += (double)it.SellValue * g.Count;
            }
            return worth;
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
                long coins = (long)System.Math.Round(Worth(info) * stipend);
                if (coins > 0) Game.GainDrop(ItemIds.Coins, (int)coins, info.Gained, Game.Rng);
            }
        }

        /// <summary>Dev tool: get caught now with no Stature left, so it's a knockout. False if this isn't thieving.</summary>
        internal bool DevKnockOut()
        {
            if (Node.Theft == null || Node.Theft.Unguarded) return false;
            timers[0] = 0; // any stun in progress ends: the knockout's stun starts from now
            Game.State.PlayerStature = 0; // a tea can't save you at 0, and any hit keeps it there
            Caught(new ActionCompletedInfo { SkillId = Skill.Id, NodeId = Node.Id, Xp = Node.Xp }, 0);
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
        /// Failed pickpocket: no loot, 25% XP (<see cref="GameRules.TheftFailXp"/>; none for a worker), and the one caught
        /// (you or a worker) loses their own Stature (a worker's is hidden) and is stunned while the rest carry on. At 0 they're knocked
        /// out: a long stun (<see cref="GameRules.KnockoutStunSeconds"/>), then their Stature refills.
        /// </summary>
        void Caught(ActionCompletedInfo info, int member)
        {
            var st = Game.State;
            PlayerStature.Ensure(st);
            info.Failed = true;
            info.Xp *= GameRules.TheftFailXp;
            Game.AddXp(Skill.Id, info.Xp);
            info.Damage = Node.Theft.RollHit(Game.Rng.NextDouble(), Game.State.Skill(Skill.Id).ProficiencyLevel(Node.Id));
            st.Stats.Add(Stat.SkillActions(Skill.Id), 1);
            st.Stats.Add(Stat.SkillFails(Skill.Id), 1);
            timers[member] -= Node.Theft.StunSeconds;
            knocked[member] = false;
            bool down;
            if (member == 0)
            {
                PlayerStature.Hurt(st, info.Damage);
                st.Stats.Add(Stat.TheftDamage, info.Damage);
                PlayerStature.AutoDrink(Game);
                down = st.PlayerStature <= 0;
            }
            else
            {
                // A worker loses their own hidden Stature (no tea), and is knocked out alone at 0.
                PlayerStature.HurtWorker(st, member - 1, info.Damage);
                down = PlayerStature.WorkerCurrent(st, member - 1) <= 0;
            }
            if (down)
            {
                info.KnockedOut = true;
                knocked[member] = true;
                // Never shorter than the job's own stun (the Dragon's Hoard's is a minute, and talents shorten a knockout).
                timers[member] -= System.Math.Max(0, PlayerHealth.KnockoutSeconds(Game.Content, st) - Node.Theft.StunSeconds);
                if (member == 0)
                {
                    PlayerStature.Refill(st);
                    st.Stats.Add(Stat.KnockedOut, 1);
                }
                else PlayerStature.RefillWorker(st, member - 1);
            }
            RollFinds(PetSeconds() * (1 + Star)); // every attempt counts towards the pet
            UseInputs(info); // the lockpick snaps even when you're caught
            Game.RaiseCompleted(info);
            if (!Game.HasInputs(Node)) Game.StopAction("Out of materials");
        }

        /// <summary>
        /// One tending action (Husbandry): its need rises (Game.TendOnce). Once maxed, tending moves on to the animal's next
        /// need that isn't, and stops when all are (or feeding runs out of crops); on a round it goes on to the next animal.
        /// </summary>
        void CompleteTend(bool fromClick)
        {
            string why = Game.CanTend(PenSlot, Care);
            if (why != null && !Switch()) { Finish(why); return; }
            var info = new ActionCompletedInfo { SkillId = Skill.Id, NodeId = Node.Id, FromClick = fromClick };
            double star = Star;
            bool reflect = Potions.ReflectionDue(Game.Content, Game.State);
            Game.TendOnce(PenSlot, Care, info);
            RollFinds(PetSeconds() * (1 + star));
            Game.RaiseCompleted(info);
            if (reflect && Game.CurrentAction == this && (Game.CanTend(PenSlot, Care) == null || Switch())) // Mirror: your reflection tends once more, on its own feed
            {
                var again = new ActionCompletedInfo { SkillId = Skill.Id, NodeId = Node.Id, Mirrored = true };
                Game.TendOnce(PenSlot, Care, again);
                Game.RaiseCompleted(again);
            }
            if (Game.CurrentAction != this) return; // a queue step's goal was reached
            if (Game.CanTend(PenSlot, Care) != null && !Switch())
                Finish(Game.MaxedNeeds(PenSlot) == 3 ? Node.Name + " is maxed out until the next harvest" : Game.CanTend(PenSlot, Care));
        }

        /// <summary>Nothing left to raise on this animal: stop, or on a round go on to the next one.</summary>
        void Finish(string why)
        {
            if (!Round) Game.StopAction(why);
            else if (!Game.GoOnRound()) Game.StopAction(Game.CanStartRound());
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
            return new ActionSave { Kind = ActionSave.KindSkill, SkillId = Skill.Id, NodeId = Node.Id, Timer = timers[0], PenSlot = PenSlot, Care = (int)Care, Round = Round,
                CrewTimers = timers.Count > 1 ? timers.GetRange(1, timers.Count - 1) : null, Stayed = Stayed };
        }
    }
}
