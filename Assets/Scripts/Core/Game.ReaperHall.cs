using System;
using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>The Reaper's Hall (<see cref="SoulState"/>, <see cref="ReaperHall"/>): souls from kills and what they buy.</summary>
    public sealed partial class Game
    {
        /// <summary>Souls came in, were spent, or a boon started, ran out or was used (UI refresh).</summary>
        public event Action HallChanged;

        void RaiseHallChanged() { InvalidateStats(); if (HallChanged != null) HallChanged(); }

        /// <summary>A kill (CombatAction.Killed): once the Hall is open, souls by the monster's tier; a mark counts down.</summary>
        internal void HallKill(MonsterDef m)
        {
            var h = State.Hall;
            if (!ReaperHall.Open(State)) return;
            int souls = ReaperHall.SoulsFor(m);
            h.Souls += souls;
            State.Stats.Add(Stat.SoulsEarned, souls);
            if (h.MarkKills > 0 && h.MarkMonster == m.Id && --h.MarkKills <= 0) h.MarkMonster = null;
            if (!IsSimulating) RaiseHallChanged();
        }

        /// <summary>The drops a kill of <paramref name="m"/> rolls: the rare ones doubled while it is marked.</summary>
        internal IList<Drop> HallDrops(MonsterDef m)
        {
            var h = State.Hall;
            return h.MarkKills > 0 && h.MarkMonster == m.Id ? ReaperHall.Marked(m.Drops) : m.Drops;
        }

        /// <summary>Fighting runs the Hunger down (CombatAction.Tick, with the Reaper's Mark).</summary>
        internal void HallTick(double combatSeconds)
        {
            var h = State.Hall;
            if (h.HungerSeconds <= 0 || combatSeconds <= 0) return;
            h.HungerSeconds = Math.Max(0, h.HungerSeconds - combatSeconds);
            if (h.HungerSeconds <= 0) RaiseHallChanged();
        }

        /// <summary>A killing blow landed (HP 0 after Undying): Borrowed Time keeps you up on 1 HP. True if it did.</summary>
        internal bool HallBorrowTime()
        {
            var h = State.Hall;
            if (h.Borrowed <= 0 || State.PlayerHp > 0) return false;
            h.Borrowed--;
            State.PlayerHp = 1;
            State.Stats.Add(Stat.BorrowedSaves, 1);
            RaiseHallChanged();
            return true;
        }

        /// <summary>A death (ReaperVisits): a Soul Ward spares you, used up. True if it did.</summary>
        internal bool HallWard()
        {
            if (!State.Hall.Ward) return false;
            State.Hall.Ward = false;
            State.Stats.Add(Stat.WardSaves, 1);
            RaiseHallChanged();
            return true;
        }

        /// <summary>Why this offer can't be bought now (null: it can). Mark for Death needs <see cref="MarkForDeath"/>.</summary>
        public string CanBuyFromHall(string offerId)
        {
            var o = ReaperHall.Offer(offerId);
            if (o == null) return "He doesn't sell that";
            if (!ReaperHall.Open(State)) return "Finish Beyond the Tear first";
            var h = State.Hall;
            if (o.Group == HallGroup.Relic && ReaperHall.Owns(State, o.Id)) return "Already yours";
            if (o.Id == ReaperHall.Borrowed && h.Borrowed >= GameRules.HallBorrowedMax) return "You hold " + GameRules.HallBorrowedMax + " already";
            if (o.Id == ReaperHall.Ward && h.Ward) return "You hold one already";
            if (h.Souls < o.Price) return "Needs " + o.Price + " souls";
            return null;
        }

        /// <summary>Buy a boon, the ward or a relic (not the mark: <see cref="MarkForDeath"/>). Null if done, else why not.</summary>
        public string BuyFromHall(string offerId)
        {
            if (offerId == ReaperHall.Mark) return "Pick a monster to mark";
            string why = CanBuyFromHall(offerId);
            if (why != null) return why;
            var o = ReaperHall.Offer(offerId);
            var h = State.Hall;
            Spend(o.Price);
            switch (o.Id)
            {
                case ReaperHall.Hunger: h.HungerSeconds += GameRules.HallHungerSeconds; break;
                case ReaperHall.Borrowed: h.Borrowed++; break;
                case ReaperHall.Ward: h.Ward = true; break;
                default:
                    h.Relics.Add(o.Id);
                    if (Content.Item(o.Gives) != null) GainItem(o.Gives, 1);
                    else if (Content.Pet(o.Gives) != null && !State.Pets.ContainsKey(o.Gives))
                        State.Pets[o.Gives] = new PetRecord { FoundUtc = Now() };
                    else if (Content.Cosmetic(o.Gives) != null) State.Cosmetics.Owned.Add(o.Gives);
                    break;
            }
            RaiseHallChanged();
            return null;
        }

        /// <summary>Mark a monster you have fought: its rare drops twice as likely for the next 100 kills of it. Replaces
        /// any mark held. Null if done, else why not.</summary>
        public string MarkForDeath(string monsterId)
        {
            string why = CanBuyFromHall(ReaperHall.Mark);
            if (why != null) return why;
            var m = Content.Monster(monsterId);
            if (m == null || Content.IsQuestBoss(m)) return "Not a monster he can mark";
            if (State.Stats.Get(Stat.Kills(m.Id)) < 1) return "Fight it first";
            if (ReaperHall.Rarest(m) == null) return "It drops nothing rare";
            Spend(ReaperHall.Offer(ReaperHall.Mark).Price);
            State.Hall.MarkMonster = m.Id;
            State.Hall.MarkKills = GameRules.HallMarkKills;
            RaiseHallChanged();
            return null;
        }

        /// <summary>Sell souls to him for coins at a poor rate. Null if done, else why not.</summary>
        public string SellSouls(long count)
        {
            if (count <= 0) return "Sell at least one";
            if (State.Hall.Souls < count) return "You have " + State.Hall.Souls + " souls";
            State.Hall.Souls -= count;
            State.Stats.Add(Stat.SoulsSold, count);
            GainItem(ItemIds.Coins, count * GameRules.HallSoulSellCoins);
            RaiseHallChanged();
            return null;
        }

        /// <summary>Buy one item back from his Keep with souls (<see cref="ReaperHall.SoulToll"/>). Null if done, else why not.</summary>
        public string ReclaimWithSouls(string itemId)
        {
            long held;
            if (!ReaperHall.Open(State)) return "Finish Beyond the Tear first";
            if (itemId == null || !State.Reaper.Keep.TryGetValue(itemId, out held) || held < 1) return "The Reaper doesn't hold that";
            long toll = ReaperHall.SoulToll(Content.Item(itemId));
            if (State.Hall.Souls < toll) return "Needs " + toll + " souls";
            Spend(toll);
            if (held > 1) State.Reaper.Keep[itemId] = held - 1;
            else State.Reaper.Keep.Remove(itemId);
            State.Bank.Add(itemId, 1); // a return, not a new find
            State.Stats.Add(Stat.ReaperTolls, 1);
            RaiseReaperChanged();
            RaiseHallChanged();
            return null;
        }

        void Spend(long souls)
        {
            State.Hall.Souls -= souls;
            State.Stats.Add(Stat.SoulsSpent, souls);
        }

        /// <summary>Dev tool: finish Beyond the Tear (its steps and reward), so the Hall opens and kills give souls.</summary>
        public void DevOpenHall()
        {
            var q = Content.Quest(ReaperHall.QuestId);
            for (int i = 0; q != null && i <= q.Steps.Count + 1 && !ReaperHall.Open(State); i++) DevQuestStep(ReaperHall.QuestId);
            RaiseHallChanged();
        }

        /// <summary>Dev tool: add souls (not counted as earned).</summary>
        public void DevGiveSouls(long n)
        {
            State.Hall.Souls += n;
            RaiseHallChanged();
        }
    }
}
