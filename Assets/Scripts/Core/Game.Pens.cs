using System;
using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>
    /// Husbandry: a career in three ranks, each with a pen of its own (<see cref="GameRules.PenTier"/>): a Stablehand
    /// does barn chores (plain gathering nodes) and keeps a small pen, a Herder adds a medium pen, a Rancher a large one.
    /// Each pen has <see cref="GameRules.PenSlotsPerTier"/> slots (<see cref="GameState.Pens"/>); the first small slot
    /// is open and the rest are unlocked in order within their pen at a Husbandry level for coins
    /// (<see cref="UnlockPenSlot"/>). The skill's animal nodes (<see cref="NodeDef.Animal"/>) are bought in the shop as
    /// their <see cref="NodeDef.Stock"/> item and put in an empty slot of their pen (<see cref="PlaceAnimal"/>; back to
    /// the bank with <see cref="RemoveAnimal"/>). An animal's three needs (<see cref="Need"/>) fall over time; tending
    /// (<see cref="StartTending"/>: the player works the animal like a node; feed uses one of its <see cref="NodeDef.Feed"/>
    /// crop an action, play, groom) slowly raises one; a round (<see cref="StartRound"/>) tends every animal in turn. A need tended to 100 is maxed: it stays full and adds
    /// <see cref="GameRules.MaxedBonus"/> produce until the next harvest. Its happiness
    /// is the average of its needs, and a pen's happiness the average of its animals'. Every
    /// <see cref="GameRules.PenHarvestSeconds"/> every animal gives its outputs' Min and its XP times its pen's happiness
    /// (rounded down), straight to the bank. All of it runs in <see cref="Tick"/>, so offline time counts too.
    /// </summary>
    public sealed partial class Game
    {
        SkillDef penSkill;
        bool penSkillKnown;

        /// <summary>The skill whose nodes include animals (Husbandry), or null.</summary>
        public SkillDef PenSkill
        {
            get
            {
                if (!penSkillKnown)
                {
                    penSkillKnown = true;
                    foreach (var s in Content.SkillList) if (s.HasPens) { penSkill = s; break; }
                }
                return penSkill;
            }
        }

        public int PenSlotCount { get { return State.Pens.Length; } }

        static bool InPens(int slot) { return slot >= 0 && slot < GameRules.PenSlotCount; }

        public bool PenSlotUnlocked(int slot) { return InPens(slot) && State.Pens[slot].Open; }

        /// <summary>Open slots in a pen.</summary>
        public int PenSlotsOpen(int tier)
        {
            int n = 0;
            for (int i = tier * GameRules.PenSlotsPerTier; i < (tier + 1) * GameRules.PenSlotsPerTier; i++) if (PenSlotUnlocked(i)) n++;
            return n;
        }

        /// <summary>Animals living in a pen.</summary>
        public int PenAnimals(int tier)
        {
            int n = 0;
            for (int i = tier * GameRules.PenSlotsPerTier; i < (tier + 1) * GameRules.PenSlotsPerTier; i++) if (PenAnimal(i) != null) n++;
            return n;
        }

        /// <summary>True if your Husbandry rank is too low for this slot's pen.</summary>
        public bool PenRankBlocked(int slot)
        {
            var skill = PenSkill;
            if (!InPens(slot) || skill == null || !skill.HasRanks) return false;
            return Ranks.Of(State, skill.Id) < PenRankNeeded(slot);
        }

        /// <summary>Null if your Husbandry rank works this slot's pen, else which rank it needs.</summary>
        public string PenRankLock(int slot)
        {
            return PenRankBlocked(slot) ? Ranks.Lock(PenSkill.Ranks[PenRankNeeded(slot)]) : null;
        }

        int PenRankNeeded(int slot)
        {
            return GameRules.IsBreedSlot(slot) ? 0 : Math.Min(GameRules.PenTier(slot), PenSkill.Ranks.Count - 1); // breeding: any rank, a level
        }

        /// <summary>Null if you can unlock the slot now (the one before it in its pen open, your rank and level, the coins), else why not.</summary>
        public string CanUnlockPenSlot(int slot)
        {
            if (!InPens(slot)) return "No such slot";
            if (PenSlotUnlocked(slot)) return "Already unlocked";
            if (slot % GameRules.PenSlotsPerTier != 0 && !PenSlotUnlocked(slot - 1)) return "Unlock the slot before it first";
            var rank = PenRankLock(slot);
            if (rank != null) return rank;
            var skill = PenSkill;
            int level = GameRules.PenSlotLevels[slot];
            if (skill != null && State.Level(skill.Id) < level) return "Requires " + skill.Name + " level " + level;
            long cost = GameRules.PenSlotCosts[slot];
            if (!State.Bank.Has(ItemIds.Coins, cost)) return "Needs " + Util.Format.Whole(cost) + " coins";
            return null;
        }

        /// <summary>Pay for a pen slot and open it.</summary>
        public bool UnlockPenSlot(int slot, out string reason)
        {
            reason = CanUnlockPenSlot(slot);
            if (reason != null) return false;
            long cost = GameRules.PenSlotCosts[slot];
            if (cost > 0) State.Bank.TryRemove(ItemIds.Coins, cost);
            State.Pens[slot].Open = true;
            return true;
        }

        /// <summary>The animal living in the slot, or null.</summary>
        public NodeDef PenAnimal(int slot)
        {
            if (!PenSlotUnlocked(slot) || PenSkill == null) return null;
            var id = State.Pens[slot].AnimalId;
            var n = id != null ? PenSkill.Node(id) : null;
            return n != null && n.Animal ? n : null;
        }

        /// <summary>A need of the animal in the slot, 0..100 (0 when empty).</summary>
        public double AnimalNeed(int slot, Need need)
        {
            return PenAnimal(slot) != null ? State.Pens[slot].Needs[(int)need] : 0;
        }

        /// <summary>0..100: the average of the animal's needs (0 when empty).</summary>
        public double AnimalHappiness(int slot)
        {
            if (PenAnimal(slot) == null) return 0;
            var n = State.Pens[slot].Needs;
            return (n[0] + n[1] + n[2]) / 3;
        }

        /// <summary>0..100: the average happiness of the animals in a pen (empty slots don't count; 0 with none).</summary>
        public double PenHappiness(int tier)
        {
            double sum = 0;
            int n = 0;
            for (int i = tier * GameRules.PenSlotsPerTier; i < (tier + 1) * GameRules.PenSlotsPerTier; i++)
                if (PenAnimal(i) != null) { sum += AnimalHappiness(i); n++; }
            return n == 0 ? 0 : sum / n;
        }

        /// <summary>0..1: what each animal in the pen gives of its produce at a harvest (its happiness).</summary>
        public double PenProduce(int tier) { return PenHappiness(tier) / 100; }

        /// <summary>What the animal in the slot gives of an output (0, 1, ...) at the next harvest, at its pen's happiness now.</summary>
        public long AnimalYield(int slot, int output)
        {
            var node = PenAnimal(slot);
            if (node == null || GameRules.IsBreedSlot(slot)) return 0; // the breeding pen breeds instead
            double left;
            return Whole(node.Outputs[output].PerHarvest * PenProduce(GameRules.PenTier(slot)) * (1 + AnimalBonus(slot)) + State.Pens[slot].Grown[output], out left) * Yield(node);
        }

        /// <summary>0..1: how far the animal's next one of an output that takes several harvests (Drop.Harvests) has grown.</summary>
        public double AnimalGrown(int slot, int output) { return PenAnimal(slot) != null ? State.Pens[slot].Grown[output] : 0; }

        /// <summary>The whole items in an amount; the part of one left over goes into the next harvest.</summary>
        static long Whole(double amount, out double left)
        {
            double n = Math.Floor(amount + 1e-9);
            left = Math.Max(0, amount - n);
            return (long)n;
        }

        /// <summary>Seconds until the pens are harvested next.</summary>
        public double PenSecondsLeft { get { return Math.Max(0, GameRules.PenHarvestSeconds - State.PenClock); } }

        /// <summary>0..1: how far it is to the next harvest.</summary>
        public double PenClock01 { get { return Math.Min(1, State.PenClock / GameRules.PenHarvestSeconds); } }

        /// <summary>Animals of this kind in the bank (bought, not in a pen).</summary>
        public long AnimalsInStock(NodeDef animal)
        {
            return animal != null && animal.Stock != null ? State.Bank.Count(animal.Stock) : 0;
        }

        /// <summary>Null if you can put this animal in the slot now (open and empty, its pen, level and rank, one in stock), else why not.</summary>
        public string CanPlaceAnimal(int slot, string animalId)
        {
            if (!PenSlotUnlocked(slot)) return "That slot is locked";
            if (PenAnimal(slot) != null) return "An animal already lives there";
            if (PenRankBlocked(slot)) return PenRankLock(slot);
            var node = PenSkill != null && animalId != null ? PenSkill.Node(animalId) : null;
            if (node == null || !node.Animal) return "That isn't an animal";
            if (GameRules.IsBreedSlot(slot))
            {
                // The breeding pen takes any animal, but the pair must be one kind (an animal and its rare count as one).
                var other = PenAnimal(slot ^ 1);
                if (other != null && Kind(other) != Kind(node)) return "A pair must be one kind: " + PenSkill.Node(Kind(other)).Name + "s";
            }
            else if (node.PenTier != GameRules.PenTier(slot)) return node.Name + " lives in " + PenName(node.PenTier);
            var why = Ranks.NodeLock(Content, State, node);
            if (why != null) return why;
            if (AnimalsInStock(node) <= 0) return "No " + Content.ItemName(node.Stock) + ": buy one in the shop";
            return null;
        }

        /// <summary>Put an animal from the bank in an empty slot; a new one's needs start at
        /// <see cref="GameRules.NewAnimalNeed"/>, one that lived in a pen before keeps the needs and part-grown produce it had.</summary>
        public bool PlaceAnimal(int slot, string animalId, out string reason)
        {
            reason = CanPlaceAnimal(slot, animalId);
            if (reason != null) return false;
            var node = PenSkill.Node(animalId);
            var kept = State.Stocked.TakeOut(node.Stock);
            State.Bank.TryRemove(node.Stock, 1);
            var p = State.Pens[slot];
            p.AnimalId = node.Id;
            unhappyKnown = false; // one put back unhappy is no news: you can see it
            for (int i = 0; i < p.Needs.Length; i++) 
            {
                p.Needs[i] = kept != null ? kept.Needs[i] : GameRules.NewAnimalNeed;
                p.Maxed[i] = kept != null && kept.Maxed[i];
            }
            for (int i = 0; i < p.Grown.Length; i++) p.Grown[i] = kept != null ? kept.Grown[i] : 0;
            return true;
        }

        /// <summary>Take the animal out of its slot, back to the bank. Its needs wait as they are until it goes back in.</summary>
        public bool RemoveAnimal(int slot, out string reason)
        {
            var node = PenAnimal(slot);
            reason = node == null ? "No animal lives there" : null;
            if (reason != null) return false;
            if (TendingSlot == slot) StopAction(node.Name + " went back to stock");
            GainItem(node.Stock, 1);
            State.Stocked.Keep(node.Stock, State.Pens[slot].Needs, State.Pens[slot].Maxed, State.Pens[slot].Grown);
            State.Pens[slot].AnimalId = null;
            if (GameRules.IsBreedSlot(slot)) State.BreedProgress = 0; // a new pair starts over
            for (int k = 0; k < 3; k++) State.Pens[slot].Maxed[k] = false;
            for (int k = 0; k < State.Pens[slot].Grown.Length; k++) State.Pens[slot].Grown[k] = 0;
            return true;
        }

        /// <summary>"a small pen": what a pen of the tier is, for messages.</summary>
        public static string PenName(int tier)
        {
            return tier == 0 ? "a small pen" : tier == 1 ? "a medium pen" : tier == 2 ? "a large pen" : "the breeding pen";
        }

        /// <summary>The need a tending care raises (feed: fed, play: fun, groom: clean).</summary>
        public static Need CareNeed(CareKind care) { return (Need)(int)care; }

        /// <summary>The need is maxed: tended to 100, it stays full until the next harvest.</summary>
        public bool NeedMaxed(int slot, Need need) { return PenAnimal(slot) != null && State.Pens[slot].Maxed[(int)need]; }

        /// <summary>How many of the animal's needs are maxed.</summary>
        public int MaxedNeeds(int slot)
        {
            int n = 0;
            for (int k = 0; k < 3; k++) if (NeedMaxed(slot, (Need)k)) n++;
            return n;
        }

        /// <summary>The animal's extra produce at the next harvest from its maxed needs (0.1 a need).</summary>
        public double AnimalBonus(int slot) { return MaxedNeeds(slot) * GameRules.MaxedBonus; }

        /// <summary>Null if you can tend the animal in the slot with this care now (its need isn't maxed, and for feed you
        /// have its crop), else why not.</summary>
        public string CanTend(int slot, CareKind care)
        {
            var node = PenAnimal(slot);
            if (node == null) return "No animal lives there";
            var need = CareNeed(care);
            if (NeedMaxed(slot, need)) return node.Name + "'s " + NeedName(need) + " is maxed until the next harvest";
            if (care == CareKind.Feed && !State.Bank.Has(node.Feed)) return "No " + Content.ItemName(node.Feed) + " to feed " + node.Name;
            return null;
        }

        public static string NeedName(Need need) { return need == Need.Fed ? "Fed" : need == Need.Fun ? "Fun" : "Clean"; }

        /// <summary>
        /// Tend the animal in the slot: the player works it like any node (a <see cref="SkillAction"/> on the animal),
        /// each action raising one need by <see cref="GameRules.CareAmount"/> (feed uses one of its crop) for a little XP.
        /// At 100 the need is maxed and tending moves on to its next need that isn't.
        /// </summary>
        public bool StartTending(int slot, CareKind care, out string reason)
        {
            reason = CanTend(slot, care);
            if (reason != null) return false;
            if (!fromQueue) State.QueueActive = null;
            var node = PenAnimal(slot);
            SetAction(new SkillAction(this, PenSkill, node, 0, slot, care));
            return true;
        }

        /// <summary>Stands for a round of the pens (<see cref="StartRound"/>) where a node's id goes: a queue step's node.</summary>
        public const string PenRoundId = "tend_all";

        /// <summary>The player is on a round of the pens (<see cref="StartRound"/>).</summary>
        public bool OnRound { get { var a = current as SkillAction; return a != null && a.Round; } }

        /// <summary>Null if a round has something to do now, else why not.</summary>
        public string CanStartRound()
        {
            if (PenAnimalCount == 0) return "No animals in your pens";
            if (NextOnRound() >= 0) return null;
            for (int i = 0; i < PenSlotCount; i++)
                if (PenAnimal(i) != null && MaxedNeeds(i) < 3) return CanTend(i, CareKind.Feed) ?? "Nothing to tend";
            return "Every animal is maxed until the next harvest";
        }

        /// <summary>You have animals, and every need of every one is maxed until the next harvest.</summary>
        public bool EveryAnimalMaxed
        {
            get
            {
                for (int i = 0; i < PenSlotCount; i++) if (PenAnimal(i) != null && MaxedNeeds(i) < 3) return false;
                return PenAnimalCount > 0;
            }
        }

        /// <summary>
        /// Tend every animal, in every pen: the unhappiest first, each until all its needs are maxed (or only feeding is
        /// left and its crop is out), then the next. Stops when nothing is left to raise.
        /// </summary>
        public bool StartRound(out string reason)
        {
            reason = CanStartRound();
            if (reason != null) return false;
            if (!fromQueue) State.QueueActive = null;
            GoOnRound();
            return true;
        }

        /// <summary>On a round: go to the next animal; false when nothing is left to raise.</summary>
        internal bool GoOnRound()
        {
            int slot = NextOnRound();
            if (slot < 0) return false;
            SetAction(new SkillAction(this, PenSkill, PenAnimal(slot), 0, slot, LowestCare(slot).Value) { Round = true });
            return true;
        }

        /// <summary>The unhappiest animal with a need that can be raised now, or -1.</summary>
        int NextOnRound()
        {
            int next = -1;
            for (int i = 0; i < PenSlotCount; i++)
                if (LowestCare(i) != null && (next < 0 || AnimalHappiness(i) < AnimalHappiness(next) - 1e-9)) next = i;
            return next;
        }

        /// <summary>Animals still to visit on a round: the one being tended, and each with a need you could raise by more than
        /// <see cref="GameRules.RoundTopUp"/>.</summary>
        public int RoundLeft
        {
            get
            {
                int n = 0, at = OnRound ? TendingSlot : -1;
                for (int i = 0; i < PenSlotCount; i++)
                {
                    var low = LowestCare(i);
                    if (i == at || low != null && AnimalNeed(i, CareNeed(low.Value)) < 100 - GameRules.RoundTopUp) n++;
                }
                return n;
            }
        }

        /// <summary>The care for the animal's lowest need that can be raised now, or null.</summary>
        CareKind? LowestCare(int slot)
        {
            CareKind? low = null;
            for (int k = 0; k < 3; k++)
                if (CanTend(slot, (CareKind)k) == null && (low == null || AnimalNeed(slot, (Need)k) < AnimalNeed(slot, (Need)(int)low.Value))) low = (CareKind)k;
            return low;
        }

        /// <summary>The tending a save was in the middle of, or null if there is nothing left of it to do.</summary>
        SkillAction RestoreTending(ActionSave a)
        {
            var animal = PenAnimal(a.PenSlot);
            int care = Math.Max(0, Math.Min(2, a.Care));
            if (animal != null && animal.Id == a.NodeId)
            {
                if (CanTend(a.PenSlot, (CareKind)care) != null) care = NextTendCare(a.PenSlot, (CareKind)care);
                if (care >= 0) return new SkillAction(this, PenSkill, animal, a.Timer, a.PenSlot, (CareKind)care) { Round = a.Round };
            }
            int next = a.Round ? NextOnRound() : -1;
            return next < 0 ? null : new SkillAction(this, PenSkill, PenAnimal(next), 0, next, LowestCare(next).Value) { Round = true };
        }

        /// <summary>Animals living in all the pens.</summary>
        public int PenAnimalCount
        {
            get
            {
                int n = 0;
                for (int i = 0; i < PenSlotCount; i++) if (PenAnimal(i) != null) n++;
                return n;
            }
        }

        /// <summary>Animals under <see cref="GameRules.UnhappyBelow"/> happiness, and the unhappiest one's slot (-1: none).</summary>
        public int UnhappyAnimals(out int worst)
        {
            int n = 0;
            worst = -1;
            for (int i = 0; i < PenSlotCount; i++)
            {
                if (PenAnimal(i) == null || AnimalHappiness(i) >= GameRules.UnhappyBelow) continue;
                n++;
                if (worst < 0 || AnimalHappiness(i) < AnimalHappiness(worst) - 1e-9) worst = i;
            }
            return n;
        }

        /// <summary>"Your Hen is hungry", "Your Hen is hungry and 2 more animals need care"; null while every animal is happy enough.</summary>
        public string UnhappyText()
        {
            int worst, n = UnhappyAnimals(out worst);
            if (n == 0) return null;
            int low = 0;
            for (int k = 1; k < 3; k++) if (AnimalNeed(worst, (Need)k) < AnimalNeed(worst, (Need)low)) low = k;
            return "Your " + PenAnimal(worst).Name + " is " + (low == (int)Need.Fed ? "hungry" : low == (int)Need.Fun ? "bored" : "dirty")
                + (n == 1 ? "" : " and " + (n - 1) + (n == 2 ? " more animal needs care" : " more animals need care"));
        }

        /// <summary>An animal fell under <see cref="GameRules.UnhappyBelow"/> while none was; the text is <see cref="UnhappyText"/>.</summary>
        public event Action<string> AnimalsUnhappy;
        bool anyUnhappy, unhappyKnown;

        void WatchHappiness()
        {
            int worst;
            bool any = UnhappyAnimals(out worst) > 0;
            bool news = any && !anyUnhappy && unhappyKnown;
            anyUnhappy = any;
            unhappyKnown = true;
            if (news && AnimalsUnhappy != null) AnimalsUnhappy(UnhappyText());
        }

        /// <summary>The pen slot the player is tending, or -1.</summary>
        public int TendingSlot { get { var a = current as SkillAction; return a != null ? a.PenSlot : -1; } }

        /// <summary>What the player is doing to the animal they're tending.</summary>
        public CareKind TendingCare { get { var a = current as SkillAction; return a != null ? a.Care : CareKind.Feed; } }

        /// <summary>Seconds per tending action on this animal (its pen's base, sped up like the skill's nodes).</summary>
        public double TendSeconds(NodeDef animal)
        {
            double base_ = GameRules.TendSeconds[Math.Max(0, Math.Min(GameRules.PenTiers - 1, animal.PenTier))];
            return animal.ActionSeconds > 0 ? base_ * ActionSeconds(animal) / animal.ActionSeconds : base_;
        }

        /// <summary>One tending action's effect (SkillAction): feed uses a crop, the need rises (maxed at 100), XP. Your
        /// reflection's (<see cref="ActionCompletedInfo.Mirrored"/>) uses no crop, totem charge or dose.</summary>
        internal void TendOnce(int slot, CareKind care, ActionCompletedInfo info)
        {
            var node = PenAnimal(slot);
            if (care == CareKind.Feed && !info.Mirrored) State.Bank.TryRemove(node.Feed, 1);
            var p = State.Pens[slot];
            int k = (int)CareNeed(care);
            p.Needs[k] = Math.Min(100, p.Needs[k] + GameRules.CareAmount(care));
            if (p.Needs[k] >= 100 - 1e-9) { p.Needs[k] = 100; p.Maxed[k] = true; }
            info.Xp = node.Xp * GameRules.TendXpShare;
            AddXp(node.SkillId, info.Xp, info.Mirrored ? XpCharges.None : XpCharges.Both);
            if (!info.Mirrored)
            {
                SpendTotem(TotemKind.Skilling); // tending is an action like any other: it uses what boosts it
                SpendPotion(PotionKind.Skilling);
            }
            AddProficiencyXp(node.SkillId, node.Id, node.ProficiencyXpPerAction * GameRules.TendXpShare);
            State.Stats.Add(Stat.AnimalCare, 1);
        }

        /// <summary>The care to tend next once this one's need is maxed: the animal's next need that isn't, or -1.</summary>
        internal int NextTendCare(int slot, CareKind from)
        {
            for (int i = 1; i <= 3; i++)
            {
                var c = (CareKind)(((int)from + i) % 3);
                if (CanTend(slot, c) == null) return (int)c;
            }
            return -1;
        }

        /// <summary>How much slower needs fall (the Husbandry gloves): 0.25 = a quarter slower.</summary>
        double NeedSlowdown()
        {
            var skill = PenSkill;
            return skill == null ? 0 : Math.Min(0.9, Gloves.Value(Content, State, skill.Id, GlovePerk.Calm));
        }

        /// <summary>Needs fall for dt seconds.</summary>
        void FallNeeds(double dt)
        {
            double slow = 1 - NeedSlowdown();
            for (int i = 0; i < PenSlotCount; i++)
            {
                if (PenAnimal(i) == null) continue;
                var needs = State.Pens[i].Needs;
                for (int k = 0; k < needs.Length; k++)
                    if (!State.Pens[i].Maxed[k]) needs[k] = Math.Max(0, needs[k] - dt * slow * 100 / (GameRules.NeedEmptyHours[k] * 3600));
            }
        }

        /// <summary>
        /// The pens' time runs for dt: needs fall, and each time the clock reaches <see cref="GameRules.PenHarvestSeconds"/>
        /// every animal gives its produce at the happiness its pen has at that moment.
        /// </summary>
        void TickPens(double dt)
        {
            var skill = PenSkill;
            if (skill == null || dt <= 0) return;
            bool any = false;
            for (int i = 0; i < PenSlotCount && !any; i++) if (PenAnimal(i) != null) any = true;
            if (!any) { State.PenClock = Math.Min(State.PenClock + dt, GameRules.PenHarvestSeconds); return; }
            // "Time trained" counts the pens' time, and the pet rolls on it once however many animals there are, but not
            // twice while you work this skill (the action counts and rolls it). Wish orbs come from what you're doing.
            var working = current as SkillAction;
            if (working == null || working.Skill != skill)
            {
                State.Stats.Add(Stat.SkillSeconds(skill.Id), dt);
                RollPet(skill.Id, dt);
            }
            double left = dt;
            for (int guard = 0; left > 1e-12 && guard < MaxHarvestsPerTick; guard++)
            {
                double step = Math.Min(left, Math.Max(0, GameRules.PenHarvestSeconds - State.PenClock));
                FallNeeds(step);
                State.PenClock += step;
                left -= step;
                if (State.PenClock >= GameRules.PenHarvestSeconds - 1e-9)
                {
                    State.PenClock = 0;
                    HarvestPens();
                }
            }
            WatchHappiness();
        }

        /// <summary>The plain animal of a kind: itself, or the animal a rare is a variant of.</summary>
        string Kind(NodeDef animal) { return animal.RareOf ?? animal.Id; }

        /// <summary>The breeding pen's pair (both slots, one kind), or false.</summary>
        public bool BreedingPair(out NodeDef a, out NodeDef b)
        {
            int first = GameRules.BreedTier * GameRules.PenSlotsPerTier;
            a = PenAnimal(first);
            b = PenAnimal(first + 1);
            return a != null && b != null && Kind(a) == Kind(b);
        }

        /// <summary>How much of a baby the pair makes by the next harvest at its happiness now (0 without a pair).</summary>
        double BreedStep()
        {
            NodeDef a, b;
            if (!BreedingPair(out a, out b)) return 0;
            int first = GameRules.BreedTier * GameRules.PenSlotsPerTier;
            double speed = 1 + GameRules.BreedHappySpeed * PenHappiness(GameRules.BreedTier) / 100 + GameRules.MaxedBonus * (MaxedNeeds(first) + MaxedNeeds(first + 1));
            return speed * GameRules.PenHarvestSeconds / (GameRules.BreedHours * 3600);
        }

        /// <summary>0..1: how far the breeding pair is to its next baby, the time since the last harvest included (0 without a pair).</summary>
        public double BreedProgress01()
        {
            double step = BreedStep();
            return step <= 0 ? 0 : Math.Min(1, State.BreedProgress + step * PenClock01);
        }

        /// <summary>Seconds until the pair's next baby (born at a harvest) if it stays as happy as it is now; -1 without a pair.</summary>
        public double BreedSecondsLeft()
        {
            double step = BreedStep();
            if (step <= 0) return -1;
            double harvests = Math.Max(1, Math.Ceiling((1 - State.BreedProgress) / step - 1e-6));
            return (harvests - 1) * GameRules.PenHarvestSeconds + PenSecondsLeft;
        }

        /// <summary>0..1: the chance a baby of the pair is its kind's rare (more with rare parents).</summary>
        public double RareBirthChance()
        {
            NodeDef a, b;
            if (!BreedingPair(out a, out b)) return 0;
            int rares = (a.RareOf != null ? 1 : 0) + (b.RareOf != null ? 1 : 0);
            return rares == 2 ? GameRules.RareBirthTwoParents : rares == 1 ? GameRules.RareBirthOneParent : GameRules.RareBirthChance;
        }

        /// <summary>The breeding pen at a harvest: the pair gets on, and once it's time a baby (its kind, or its rare) goes to
        /// the bank as stock, with XP.</summary>
        void Breed()
        {
            NodeDef a, b;
            if (!BreedingPair(out a, out b)) return;
            State.BreedProgress += BreedStep();
            if (State.BreedProgress < 1 - 1e-6) return;
            State.BreedProgress = 0;
            var plain = PenSkill.Node(Kind(a));
            bool rare = plain.Rare != null && Rng.NextDouble() < RareBirthChance();
            var baby = rare ? PenSkill.Node(plain.Rare) : plain;
            var info = new ActionCompletedInfo { SkillId = baby.SkillId, NodeId = baby.Id, Xp = baby.Xp, Pen = GameRules.BreedTier * GameRules.PenSlotsPerTier, Bred = true, RareBirth = rare };
            GainItem(baby.Stock, 1);
            info.Gained.Add(new ItemStack(baby.Stock, 1));
            AddXp(baby.SkillId, info.Xp, XpCharges.None);
            State.Stats.Add(Stat.AnimalsBred, 1);
            if (rare) State.Stats.Add(Stat.RaresBred, 1);
            if (ActionCompleted != null) ActionCompleted(info);
        }

        /// <summary>Every animal gives its produce and XP times its pen's happiness (nothing at 0).</summary>
        void HarvestPens()
        {
            var produce = new double[GameRules.PenTiers + 1]; // the breeding pen's stays 0: it breeds instead
            for (int t = 0; t < GameRules.PenTiers; t++) produce[t] = PenProduce(t);
            for (int i = 0; i < PenSlotCount; i++)
            {
                var node = PenAnimal(i);
                double share = node != null ? produce[GameRules.PenTier(i)] : 0;
                if (share > 0) HarvestAnimal(i, node, share * (1 + AnimalBonus(i)));
            }
            Breed();
            // The maxed needs' lock ends with the harvest: they fall again until tended back to 100.
            foreach (var p in State.Pens) for (int k = 0; k < p.Maxed.Length; k++) p.Maxed[k] = false;
            State.Stocked.EndMaxed();
        }

        /// <summary>One animal's harvest: each output's PerHarvest times share, whole ones only (the part left over goes into its
        /// next harvest; doubled on a proficiency proc), XP, proficiency.</summary>
        void HarvestAnimal(int slot, NodeDef node, double share)
        {
            var info = new ActionCompletedInfo { SkillId = node.SkillId, NodeId = node.Id, Xp = node.Xp * share, Pen = slot };
            info.Extra = RollExtra(node, Rng);
            long mult = (1 + info.Extra) * (long)Yield(node);
            var grown = State.Pens[slot].Grown;
            for (int i = 0; i < node.Outputs.Count; i++)
            {
                var d = node.Outputs[i];
                long n = Whole(d.PerHarvest * share + grown[i], out grown[i]) * mult;
                if (n <= 0) continue;
                GainItem(d.ItemId, n);
                info.Gained.Add(new ItemStack(d.ItemId, n));
            }
            CountAction(node, info.Doubled, false);
            AddXp(node.SkillId, info.Xp, XpCharges.None); // the pens' own clock: no totem or potion is used
            AddProficiencyXp(node.SkillId, node.Id, node.ProficiencyXpPerAction * share);
            if (ActionCompleted != null) ActionCompleted(info);
        }
    }

    /// <summary>Husbandry tending (Game.StartTending): each raises one <see cref="Need"/> (same order).</summary>
    public enum CareKind { Feed, Play, Groom }
}
