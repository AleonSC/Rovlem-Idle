using System;
using System.Collections.Generic;
using Lemrov.Util;

namespace Lemrov
{
    /// <summary>
    /// The action queue's goals: setting a step's goal (time only, level, a count of actions or items gained/used,
    /// or until an item is found), counting items while the step runs, and estimating how long a goal takes.
    /// </summary>
    public sealed partial class Game
    {
        /// <summary>True while the queue's running action ticks or is clicked: items it gains or uses then count.</summary>
        bool queueCounting;

        /// <summary>Queued step: switch its goal. Amounts start sensible: 100 actions (50 kills), level +5, 100 items, 1 find.
        /// A one-of-a-kind item can only be found once, so its find is "only if new".</summary>
        public void SetQueuedGoal(int index, QueueLimit limit, string itemId = null)
        {
            if (index < 0 || index >= State.Queue.Count) return;
            var e = State.Queue[index];
            if (limit == QueueLimit.Level && e.IsCombat) return;
            e.Limit = limit;
            e.ItemId = e.CountsItems ? itemId ?? DefaultGoalItem(e) : null;
            if (e.CountsItems && e.ItemId == null) { e.Limit = QueueLimit.Actions; }
            e.OnlyNew = false;
            switch (e.Limit)
            {
                case QueueLimit.Actions: e.Amount = e.DefaultCount; break;
                case QueueLimit.Level: e.Amount = Math.Min(XpTable.MaxLevel, State.Level(e.SkillId) + 5); break;
                case QueueLimit.Gained: case QueueLimit.Used: e.Amount = 100; break;
                case QueueLimit.Found: e.Amount = 1; e.OnlyNew = IsUnique(e.ItemId); break;
                default: e.Amount = 0; break;
            }
            if (QueueChanged != null) QueueChanged();
        }

        /// <summary>Queued step: set its goal amount (clamped).</summary>
        public void SetQueuedAmount(int index, int amount)
        {
            if (index < 0 || index >= State.Queue.Count) return;
            var e = State.Queue[index];
            if (e.Limit == QueueLimit.Found && e.OnlyNew) amount = 1;
            e.SetAmount(amount);
            if (QueueChanged != null) QueueChanged();
        }

        /// <summary>Queued Found step: count only pieces you don't own yet (one find), or any.</summary>
        public void SetQueuedOnlyNew(int index, bool onlyNew)
        {
            if (index < 0 || index >= State.Queue.Count) return;
            var e = State.Queue[index];
            if (e.Limit != QueueLimit.Found || IsUnique(e.ItemId)) return;
            e.OnlyNew = onlyNew;
            if (onlyNew) e.Amount = 1;
            if (QueueChanged != null) QueueChanged();
        }

        /// <summary>Queued step: set its time to fit its goal: the estimate plus 10% (a find: a 90% chance), in 15-minute
        /// steps, within the free time. False when there is no estimate.</summary>
        public bool FitQueuedTime(int index)
        {
            if (index < 0 || index >= State.Queue.Count) return false;
            var e = State.Queue[index];
            double sec = e.Limit == QueueLimit.Found ? QueueFindSeconds(e, 0.9) : QueueStopSeconds(e) * 1.1;
            if (sec < 0 || double.IsInfinity(sec) || double.IsNaN(sec)) return false;
            int m = (int)Math.Ceiling(Math.Min(sec / 60.0, QueueCapMinutes) / 15.0 - 1e-9) * 15;
            m = Math.Max(15, Math.Min(e.Minutes + QueueMinutesFree, m));
            if (m != e.Minutes) { e.Minutes = m; if (QueueChanged != null) QueueChanged(); }
            return true;
        }

        bool IsUnique(string itemId) { var it = itemId != null ? Content.Item(itemId) : null; return it != null && it.Unique; }

        /// <summary>The item a new goal starts on: Gained, the node's or monster's first output; Used, its first input
        /// (the picked material);
        /// Found, its rarest drop (a Thieving job's stealth gear piece).</summary>
        string DefaultGoalItem(QueueEntry e)
        {
            if (e.Limit == QueueLimit.Used)
            {
                var n = QueueNode(e);
                return n != null && n.Inputs.Count > 0 ? Input(n, 0).ItemId : null;
            }
            var drops = QueueDrops(e);
            if (drops == null || drops.Count == 0) return null;
            if (e.Limit != QueueLimit.Found) return drops[0].ItemId;
            var rarest = drops[0];
            foreach (var d in drops) if (d.Chance < rarest.Chance) rarest = d;
            return rarest.ItemId;
        }

        NodeDef QueueNode(QueueEntry e)
        {
            if (e.IsCombat) return null;
            var s = Content.Skill(e.SkillId);
            return s != null ? s.Node(e.NodeId) : null;
        }

        /// <summary>What the step can give, one entry per item with its chance per action or kill (thieving: per success,
        /// stealth gear boosted by your stealth; rare drops by a Star Philter). Null when unknown.</summary>
        public List<Drop> QueueDrops(QueueEntry e)
        {
            IList<Drop> drops;
            if (e.DungeonId != null)
            {
                var d = Content.Dungeon(e.DungeonId);
                return d == null ? null : Dungeons.RunDrops(Content, State, d);
            }
            if (e.IsCombat)
            {
                var m = Content.Monster(e.MonsterId);
                if (m == null) return null;
                drops = m.Drops;
            }
            else
            {
                var n = QueueNode(e);
                if (n == null) return null;
                drops = n.SiftsSeeds ? Sifting.Loot(this) : (IList<Drop>)n.Outputs;
                double star = n.QuestId == null ? Potions.SkillBonus(Content, State, n.SkillId, PotionEffect.Star) : 0;
                if (star > 0) drops = Gloves.Likelier(drops, star, GameRules.HallRareBelow);
                if (n.Theft != null) drops = Stealth.BoostItems(Content, drops, Stealth.ItemFactor(n, StealthOn(n)));
            }
            return Drop.Listed(drops);
        }

        /// <summary>What a step's Used goal can count: the node's inputs (none in combat).</summary>
        public IList<ItemStack> QueueInputs(QueueEntry e)
        {
            var n = QueueNode(e);
            return n != null ? Inputs(n) : new List<ItemStack>();
        }

        /// <summary>
        /// Seconds crew member i (0 = you) takes per action at today's speed. Theft: per attempt, the average stun for getting
        /// caught included, and the average knockout for whoever drinks no tea (workers; you without any left).
        /// </summary>
        double MemberActionSeconds(NodeDef n, int i)
        {
            var b = Boosts(n.SkillId);
            double swing = ActionSeconds(n) * (Crewed(n) ? b.WorkerPower / b.MemberPower(i) : 1);
            if (i == 0 && Baited(n)) swing /= OwnPace(true); // Hunter: your own bait
            if (n.Settles) swing /= 1 + GameRules.SettleMax; // a step is long enough to settle in
            if (n.Theft == null) return swing;
            double stun = n.Theft.StunSeconds;
            var tea = Content.Item(State.TeaItemId);
            if (i > 0 || tea == null || tea.Stature <= 0 || !State.Bank.Has(tea.Id))
            {
                // One catch in this many takes the last of their Stature (half a hit goes to waste on average).
                double catches = Math.Max(1, PlayerStature.Max(State) / n.Theft.AverageHit(State.Skill(n.SkillId).ProficiencyLevel(n.Id)) + 0.5);
                stun += (PlayerHealth.KnockoutSeconds(Content, State) - stun) / catches;
            }
            return swing + (1 - TheftChanceWorn(n)) * stun;
        }

        /// <summary>Seconds per action of the whole crew (theft: per attempt, stuns included) or per kill at today's speed; -1
        /// when unknown.</summary>
        public double QueueSecondsPerAction(QueueEntry e)
        {
            if (e.DungeonId != null)
            {
                var d = Content.Dungeon(e.DungeonId);
                double run = d == null ? -1 : Dungeons.RunSeconds(Content, State, d);
                return double.IsInfinity(run) || double.IsNaN(run) ? -1 : run;
            }
            if (e.IsCombat)
            {
                var m = Content.Monster(e.MonsterId);
                if (m == null) return -1;
                double k = CombatFormulas.SecondsPerKill(Content, State, m);
                return double.IsInfinity(k) || double.IsNaN(k) ? -1 : k;
            }
            var n = QueueNode(e);
            if (n == null) return -1;
            if (n.Theft == null) return CrewSeconds(n) / (n.Settles ? 1 + GameRules.SettleMax : 1);
            // A caught thief is stunned alone, so each member keeps their own pace and the paces add up.
            double rate = 0;
            for (int i = 0, crew = Crewed(n) ? Boosts(n.SkillId).Crew : 1; i < crew; i++) rate += 1 / MemberActionSeconds(n, i);
            return 1 / rate;
        }

        /// <summary>Chance an attempt succeeds and gives loot (thieving; 1 otherwise).</summary>
        double QueueWin(QueueEntry e)
        {
            var n = QueueNode(e);
            return n != null && n.Theft != null ? TheftChanceWorn(n) : 1;
        }

        /// <summary>Found: chance one action or kill gives at least one counted item (0 when it can't).</summary>
        public double QueueFindChance(QueueEntry e)
        {
            var drops = QueueDrops(e);
            if (drops == null) return 0;
            double none = 1;
            foreach (var d in drops) if (e.Matches(Content, d.ItemId)) none *= 1 - Math.Min(1, d.Chance);
            return (1 - none) * QueueWin(e);
        }

        /// <summary>Gained: items of the counted kind one action or kill gives on average.</summary>
        double QueueYield(QueueEntry e)
        {
            var drops = QueueDrops(e);
            if (drops == null) return 0;
            double y = 0;
            foreach (var d in drops) if (e.Matches(Content, d.ItemId)) y += Math.Min(1, d.Chance) * (d.Min + d.Max) / 2.0;
            var n = QueueNode(e);
            if (n != null) y *= Yield(n);
            return y * QueueWin(e);
        }

        /// <summary>Used: items of the counted kind one action uses up on average (keep rolls save some).</summary>
        double QueueUse(QueueEntry e)
        {
            var n = QueueNode(e);
            if (n == null) return 0;
            double u = 0;
            foreach (var i in Inputs(n)) if (i.ItemId == e.ItemId) u += i.Count;
            return u * (1 - KeepChance(n));
        }

        /// <summary>
        /// About how many seconds a step needs to reach its goal (N actions, level N, N items gained or used; a find: the
        /// average wait) at today's speed: shop boosts, proficiency, pet, and for theft the success chance and stuns.
        /// -1 when there is no goal or no estimate. Ignores speed-ups along the way.
        /// </summary>
        public double QueueStopSeconds(QueueEntry e)
        {
            if (e.Limit == QueueLimit.UntilStops) return -1;
            double per = QueueSecondsPerAction(e);
            if (per < 0) return -1;
            double left = Math.Max(0, e.Amount - e.Done);
            switch (e.Limit)
            {
                case QueueLimit.Actions: return left * per;
                case QueueLimit.Gained: { double y = QueueYield(e); return y > 0 ? left / y * per : -1; }
                case QueueLimit.Used: { double u = QueueUse(e); return u > 0 ? left / u * per : -1; }
                case QueueLimit.Found: { double p = QueueFindChance(e); return p > 0 ? left / p * per : -1; }
            }
            var n = QueueNode(e);
            if (n == null) return -1;
            double need = XpTable.XpForLevel(e.Amount) - State.Skill(e.SkillId).Xp;
            if (need <= 0) return 0;
            double win = QueueWin(e);
            // Only your own actions give XP, at your own pace.
            double xp = n.Xp * (win + (1 - win) * GameRules.TheftFailXp) * PetXpMultiplier(e.SkillId) * (1 + Outfits.Bonus(Content, State, e.SkillId)) * (1 + Jewellery.Bonus(Content, State, e.SkillId, JewelKind.Xp));
            return xp > 0 ? need / xp * MemberActionSeconds(n, 0) : -1;
        }

        /// <summary>Found: chance to find what is still needed within <paramref name="seconds"/> (Poisson). -1 when unknown.</summary>
        public double QueueFindOdds(QueueEntry e, double seconds)
        {
            double per = QueueSecondsPerAction(e), p = QueueFindChance(e);
            if (per <= 0 || p <= 0) return -1;
            int need = Math.Max(0, (int)Math.Ceiling(e.Amount - e.Done - 1e-9));
            if (need == 0) return 1;
            double lambda = Math.Max(0, seconds) / per * p, term = Math.Exp(-lambda), below = 0;
            for (int k = 0; k < need; k++) { below += term; term *= lambda / (k + 1); }
            return Math.Max(0, Math.Min(1, 1 - below));
        }

        /// <summary>Found: seconds for a <paramref name="chance"/> of finding what is still needed. -1 when unknown.</summary>
        public double QueueFindSeconds(QueueEntry e, double chance)
        {
            double mean = QueueStopSeconds(e);
            if (mean < 0) return -1;
            if (mean == 0) return 0;
            double lo = 0, hi = mean;
            for (int i = 0; i < 40 && QueueFindOdds(e, hi) < chance; i++) hi *= 2;
            for (int i = 0; i < 50; i++) { double mid = (lo + hi) / 2; if (QueueFindOdds(e, mid) < chance) lo = mid; else hi = mid; }
            return hi;
        }

        /// <summary>How much of a step's count goal your materials cover now: actions, items used or items gained (processing
        /// only; -1 when it needs no materials).</summary>
        public long QueueAllMaterials(QueueEntry e)
        {
            var n = QueueNode(e);
            if (n == null || n.Inputs.Count == 0) return -1;
            long actions = long.MaxValue;
            foreach (var i in Inputs(n)) if (i.Count > 0) actions = Math.Min(actions, State.Bank.Count(i.ItemId) / i.Count);
            if (actions == long.MaxValue) return -1;
            switch (e.Limit)
            {
                case QueueLimit.Used:
                    long per = 0;
                    foreach (var i in Inputs(n)) if (i.ItemId == e.ItemId) per += i.Count;
                    return actions * per;
                case QueueLimit.Gained: return (long)Math.Floor(actions * QueueYield(e) + 1e-9);
                default: return actions;
            }
        }

        /// <summary>A Found step whose item you already own and that wants a new one: skipped.</summary>
        bool QueueAlreadyOwned(QueueEntry e)
        {
            return e.Limit == QueueLimit.Found && e.OnlyNew && e.ItemId != QueueEntry.AnyGear && e.ItemId != null && OwnedCount(e.ItemId) > 0;
        }

        /// <summary>From <see cref="GainItem"/>: count an item the queue's action gained (Found "only new": only if you had none).</summary>
        void QueueGained(string itemId, long count, long ownedBefore)
        {
            var q = State.QueueActive;
            if (!queueCounting || q == null || count <= 0) return;
            if (q.Limit != QueueLimit.Gained && q.Limit != QueueLimit.Found) return;
            if (!q.Matches(Content, itemId)) return;
            if (q.Limit == QueueLimit.Found && q.OnlyNew) { if (ownedBefore == 0) q.Done++; }
            else q.Done += count;
        }

        /// <summary>From <see cref="TakeInputs"/>: count an item the queue's action used up.</summary>
        void QueueUsed(string itemId, long count)
        {
            var q = State.QueueActive;
            if (queueCounting && q != null && q.Limit == QueueLimit.Used && q.ItemId == itemId) q.Done += count;
        }
    }
}
