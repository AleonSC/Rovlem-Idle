using System;
using Lemrov.Util;

namespace Lemrov
{
    /// <summary>
    /// Temp worker: a worker rented by the hour from the Practitioner rank until the skill's first hire (Master). Adds
    /// one worker's items (no XP, like any worker). Booked in hours like overtime; the time only runs down while the skill
    /// is trained (SkillAction.Tick), so offline too. Hiring a worker for good ends it and refunds what the time left cost.
    /// </summary>
    public sealed partial class Game
    {
        /// <summary>True if the skill can ever have a temp worker: it hires workers and they work its nodes (not farm plots).</summary>
        public bool TempWorkerSkill(string skillId)
        {
            var sk = Content.Skill(skillId);
            if (sk == null || sk.HasPlots) return false;
            foreach (var u in Content.UpgradesForSkill(skillId))
                if (u.Kind == UpgradeKind.Worker) return true;
            return false;
        }

        /// <summary>True once temp workers can be booked: the Practitioner rank (level Ranks.PractitionerLevel in a
        /// skill without ranks), the skill hires workers, and nobody is hired yet.</summary>
        public bool TempWorkerOpen(string skillId)
        {
            if (!TempWorkerSkill(skillId) || Boosts(skillId).Hired > 0) return false;
            var sk = Content.Skill(skillId);
            return sk.HasRanks ? Ranks.Of(State, skillId) >= Ranks.Practitioner : State.Level(skillId) >= Ranks.PractitionerLevel;
        }

        /// <summary>Coins for one hour of a temp worker: GameRules.TempWorkerCostPerLevel per skill level.</summary>
        public long TempWorkerCost(string skillId) { return State.Level(skillId) * GameRules.TempWorkerCostPerLevel; }

        /// <summary>Null if an hour can be booked now, else why not.</summary>
        public string CanBuyTempWorker(string skillId) { string why; CheckBuyTempWorker(skillId, true, out why); return why; }

        /// <summary>True if an hour can be booked now (<see cref="CanBuyTempWorker"/> is null), without building a reason.</summary>
        public bool CanBuyTempWorkerNow(string skillId) { string why; return CheckBuyTempWorker(skillId, false, out why); }

        bool CheckBuyTempWorker(string skillId, bool explain, out string reason)
        {
            reason = null;
            if (!TempWorkerSkill(skillId)) { if (explain) reason = "No temp workers here"; return false; }
            if (Boosts(skillId).Hired > 0) { if (explain) reason = "You have hired workers"; return false; }
            if (!TempWorkerOpen(skillId))
            {
                if (explain)
                {
                    var sk = Content.Skill(skillId);
                    reason = sk.HasRanks ? "Requires " + sk.Ranks[Ranks.Practitioner].Name + " rank" : "Requires " + sk.Name + " level " + Ranks.PractitionerLevel;
                }
                return false;
            }
            if (State.TempWorkerLeft(skillId) + GameRules.OvertimeShiftSeconds > GameRules.OvertimeMaxSeconds + 1e-6)
            {
                if (explain) reason = "Up to " + (int)(GameRules.OvertimeMaxSeconds / 3600) + "h can be booked";
                return false;
            }
            long cost = TempWorkerCost(skillId);
            if (!State.Bank.Has(ItemIds.Coins, cost)) { if (explain) reason = "Need " + Format.Compact(cost - State.Coins) + " more coins"; return false; }
            return true;
        }

        public bool BuyTempWorker(string skillId, out string reason)
        {
            reason = CanBuyTempWorker(skillId);
            if (reason != null) return false;
            long cost = TempWorkerCost(skillId);
            State.Bank.TryRemove(ItemIds.Coins, cost);
            State.TempWorkers[skillId] = State.TempWorkerLeft(skillId) + GameRules.OvertimeShiftSeconds;
            State.TempWorkersPaid[skillId] = TempWorkerPaid(skillId) + cost;
            InvalidateStats();
            State.Stats.Add(Stat.CoinsSpent, cost);
            State.Stats.Add(Stat.TempWorkerCoins, cost);
            State.Stats.Add(Stat.TempWorkerHours, 1);
            return true;
        }

        /// <summary>Hours that fit under the cap and can be paid for now (the window's Max). 0 if none can.</summary>
        public int TempWorkerMaxHours(string skillId)
        {
            if (!CanBuyTempWorkerNow(skillId)) return 0;
            int room = (int)Math.Floor((GameRules.OvertimeMaxSeconds - State.TempWorkerLeft(skillId)) / GameRules.OvertimeShiftSeconds + 1e-6);
            long cost = TempWorkerCost(skillId);
            long afford = cost <= 0 ? room : State.Coins / cost;
            return (int)Math.Min(room, afford);
        }

        /// <summary>Books up to <paramref name="hours"/> hours, one at a time. False, with the reason, if not even one could be.</summary>
        public bool BuyTempWorker(string skillId, int hours, out string reason)
        {
            int bought = 0;
            reason = null;
            for (int i = 0; i < hours; i++)
            {
                string why;
                if (!BuyTempWorker(skillId, out why)) { if (bought == 0) reason = why; break; }
                bought++;
            }
            return bought > 0;
        }

        double TempWorkerPaid(string skillId)
        {
            double c;
            return State.TempWorkersPaid.TryGetValue(skillId, out c) && c > 0 ? c : 0;
        }

        /// <summary>Uses up temp worker time while the skill is trained; what it is worth shrinks with it. Raises
        /// TempWorkerEnded when it runs out.</summary>
        internal void SpendTempWorker(string skillId, double seconds)
        {
            double left = State.TempWorkerLeft(skillId);
            if (left <= 0 || seconds <= 0) return;
            double after = left - seconds;
            if (after > 1e-9)
            {
                State.TempWorkers[skillId] = after;
                State.TempWorkersPaid[skillId] = TempWorkerPaid(skillId) * after / left;
                return;
            }
            State.TempWorkers.Remove(skillId);
            State.TempWorkersPaid.Remove(skillId);
            InvalidateStats();
            if (TempWorkerEnded != null) TempWorkerEnded(skillId);
        }

        /// <summary>A worker was hired: the temp worker goes, and what its time left cost comes back. Returns the refund.</summary>
        internal long EndTempWorker(string skillId)
        {
            if (State.TempWorkerLeft(skillId) <= 0) return 0;
            long refund = (long)Math.Round(TempWorkerPaid(skillId));
            State.TempWorkers.Remove(skillId);
            State.TempWorkersPaid.Remove(skillId);
            if (refund > 0)
            {
                State.Bank.Add(ItemIds.Coins, refund);
                State.Stats.Add(Stat.CoinsSpent, -refund);
                State.Stats.Add(Stat.TempWorkerCoins, -refund);
            }
            InvalidateStats();
            return refund;
        }

        /// <summary>Timed crew time that runs down while this node is worked: overtime with hired workers, else a temp
        /// worker's time (not on farm plots or pens, where workers don't help).</summary>
        internal double CrewTimeLeft(string skillId, NodeDef node)
        {
            if (Boosts(skillId).Hired > 0) return State.OvertimeLeft(skillId);
            if (node.Plot || node.Animal) return 0;
            return State.TempWorkerLeft(skillId);
        }

        /// <summary>Spends what <see cref="CrewTimeLeft"/> measured.</summary>
        internal void SpendCrewTime(string skillId, double seconds)
        {
            if (Boosts(skillId).Hired > 0) SpendOvertime(skillId, seconds);
            else SpendTempWorker(skillId, seconds);
        }
    }
}
