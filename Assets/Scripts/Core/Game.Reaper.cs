using System;
using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>How a visit from the Reaper went (<see cref="Game.ReaperCame"/>).</summary>
    public enum ReaperVisit
    {
        /// <summary>You wore gear: he waits for you to give him one piece.</summary>
        Awaits,
        /// <summary>You wore nothing: he left the Reaper's Mark.</summary>
        Mark,
        /// <summary>A Soul Ward (the Reaper's Hall) spared you: he took nothing, left no Mark.</summary>
        Warded,
    }

    /// <summary>The Reaper (<see cref="ReaperState"/>): who comes when you die in combat, and what he takes.</summary>
    public sealed partial class Game
    {
        /// <summary>The Reaper came after a combat death (offline too: visuals check <see cref="IsSimulating"/>).</summary>
        public event Action<ReaperVisit> ReaperCame;
        /// <summary>He took an item, gave one back, or a Mark started or ran out (UI refresh).</summary>
        public event Action ReaperChanged;

        void RaiseReaperChanged() { InvalidateStats(); if (ReaperChanged != null) ReaperChanged(); }

        /// <summary>Death in combat: with gear on he waits for a piece of it, with none he leaves his Mark.</summary>
        internal void ReaperVisits()
        {
            var r = State.Reaper;
            var worn = Reaper.WornGear(State);
            State.Stats.Add(Stat.ReaperVisits, 1);
            ReaperVisit visit;
            if (HallWard()) visit = ReaperVisit.Warded;
            else if (worn.Count > 0)
            {
                r.Offer.Clear();
                r.Offer.AddRange(worn);
                r.ArrivedUtc = Now();
                visit = ReaperVisit.Awaits;
            }
            else
            {
                Mark();
                visit = ReaperVisit.Mark;
            }
            if (ReaperCame != null) ReaperCame(visit);
            RaiseReaperChanged();
        }

        void Mark()
        {
            State.Reaper.MarkSeconds = GameRules.ReaperMarkSeconds; // a new Mark starts over, it doesn't stack
            State.Stats.Add(Stat.ReaperMarks, 1);
        }

        /// <summary>What he'll take now: the pieces worn at death that you still have (worn, in the bank, or held by a
        /// loadout: starting a skill leaves your combat gear in its own set).</summary>
        public List<string> ReaperChoices()
        {
            var list = new List<string>();
            foreach (var id in State.Reaper.Offer)
                if (Content.Item(id) != null && (WornSlot(id) != null || State.Bank.Count(id) > 0 || HeldCount(id) > 0)) list.Add(id);
            return list;
        }

        EquipSlot? WornSlot(string itemId)
        {
            foreach (var kv in State.Equipment) if (kv.Value == itemId && !Totems.IsPocket(kv.Key)) return kv.Key;
            return null;
        }

        /// <summary>Give him one of <see cref="ReaperChoices"/>: it leaves you (taken off if worn, else from
        /// the bank, else out of the loadout holding it) for his Keep, and
        /// combat opens again. Null if done, else why not.</summary>
        public string GiveToReaper(string itemId)
        {
            if (!Reaper.Awaits(State)) return "The Reaper isn't waiting for anything";
            if (!ReaperChoices().Contains(itemId)) return "He wants something you wore when you fell";
            var slot = WornSlot(itemId);
            if (slot != null) Unequip(slot.Value);
            else if (State.Bank.Count(itemId) <= 0) ReleaseFromLoadout(itemId);
            if (State.Bank.Take(itemId, 1) < 1) return "He wants something you wore when you fell";
            long had;
            State.Reaper.Keep.TryGetValue(itemId, out had);
            State.Reaper.Keep[itemId] = had + 1;
            State.Reaper.Offer.Clear();
            State.Stats.Add(Stat.ReaperTaken, 1);
            RaiseReaperChanged();
            return null;
        }

        /// <summary>Nothing he was offered is left (sold or used since): he settles for his Mark. Null if done, else why not.</summary>
        public string AcceptReaperMark()
        {
            if (!Reaper.Awaits(State)) return "The Reaper isn't waiting for anything";
            if (ReaperChoices().Count > 0) return "He wants one of the items you wore";
            State.Reaper.Offer.Clear();
            Mark();
            RaiseReaperChanged();
            return null;
        }

        /// <summary>Buy one item back from his Keep for its toll (<see cref="Reaper.Toll"/>). Null if done, else why not.</summary>
        public string ReclaimFromReaper(string itemId)
        {
            long held;
            if (itemId == null || !State.Reaper.Keep.TryGetValue(itemId, out held) || held < 1) return "The Reaper doesn't hold that";
            long toll = Reaper.Toll(Content.Item(itemId));
            if (!State.Bank.TryRemove(ItemIds.Coins, toll)) return "The toll is " + toll + " coins";
            if (held > 1) State.Reaper.Keep[itemId] = held - 1;
            else State.Reaper.Keep.Remove(itemId);
            State.Bank.Add(itemId, 1); // a return, not a new find: not counted as obtained
            State.Stats.Add(Stat.ReaperTolls, 1);
            State.Stats.Add(Stat.ReaperCoins, toll);
            RaiseReaperChanged();
            return null;
        }

        /// <summary>Fighting runs the Mark down (CombatAction.Tick).</summary>
        internal void ReaperMarkTick(double combatSeconds)
        {
            HallTick(combatSeconds); // the Hunger runs down with fighting too
            var r = State.Reaper;
            if (r.MarkSeconds <= 0 || combatSeconds <= 0) return;
            r.MarkSeconds = Math.Max(0, r.MarkSeconds - combatSeconds);
            if (r.MarkSeconds <= 0) RaiseReaperChanged();
        }
    }
}
