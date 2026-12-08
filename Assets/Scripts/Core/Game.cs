using System;
using System.Collections.Generic;
using Rovlem.Util;

namespace Rovlem
{
    public sealed class ActionCompletedInfo
    {
        public string SkillId;
        public string NodeId;
        public readonly List<ItemStack> Gained = new List<ItemStack>();
        public double Xp;
        public bool Doubled;
        public bool Preserved;
        /// <summary>True when the completion was triggered by a click (active play).</summary>
        public bool FromClick;
        /// <summary>Thieving: the pickpocket failed (no loot or XP).</summary>
        public bool Failed;
        /// <summary>Thieving: damage taken on a failed attempt.</summary>
        public int Damage;
    }

    public sealed class CombatHitInfo
    {
        public bool ByPlayer;
        public bool Hit;
        public int Damage;
        public string MonsterId;
        /// <summary>Player attacks: the style used (a combat style skill id) and whether it was a critical hit.</summary>
        public string StyleId;
        public bool Crit;
    }

    /// <summary>
    /// The runtime for one loaded profile: owns the current action, applies XP and loot, and
    /// raises events the Unity layer turns into visuals (tree shakes, hit splats, level-up popups).
    /// Time only moves through <see cref="Tick"/>, so offline progress is the same code path.
    /// </summary>
    public sealed class Game
    {
        public readonly GameContent Content;
        public readonly GameState State;
        public readonly IRng Rng;

        GameAction current;

        /// <summary>True while offline progress is being simulated; visuals should ignore events then.</summary>
        public bool IsSimulating { get; internal set; }

        public event Action<ActionCompletedInfo> ActionCompleted;
        /// <summary>(skillId, newLevel)</summary>
        public event Action<string, int> LevelUp;
        /// <summary>(skillId, nodeId, newMasteryLevel)</summary>
        public event Action<string, string, int> MasteryLevelUp;
        public event Action<CombatHitInfo> CombatHit;
        /// <summary>(monsterId)</summary>
        public event Action<string> MonsterKilled;
        /// <summary>Fires when an action starts or stops; argument is the stop reason or null.</summary>
        public event Action<string> ActionChanged;
        /// <summary>Fires on every click that hit the current action (for click feedback).</summary>
        public event Action ActiveClicked;
        public event Action<PetDef> PetFound;
        public event Action<UpgradeDef> UpgradeBought;
        /// <summary>A cosmetic was unlocked or equipped (the UI re-skins on its own; this is for toasts).</summary>
        public event Action<CosmeticDef> CosmeticsChanged;
        /// <summary>The queue moved on, skipped a step or finished: a message for the player.</summary>
        public event Action<string> QueueMessage;
        public event Action<AchievementDef> AchievementUnlocked;
        /// <summary>A new day: new daily tasks (and the streak moved).</summary>
        public event Action DailyRolled;
        /// <summary>A daily task just reached its goal (ready to claim).</summary>
        public event Action<DailyTask> DailyTaskDone;

        /// <summary>Clock for dates (achievements, pets, the daily reset). Offline catch-up points it at simulated time.</summary>
        public Func<DateTime> Now = () => DateTime.UtcNow;

        public Game(GameContent content, GameState state, IRng rng = null)
        {
            Content = content;
            State = state;
            Rng = rng ?? new SystemRng();
            RestoreAction();
        }

        public GameAction CurrentAction { get { return current; } }
        public bool IsIdle { get { return current == null; } }

        // ---------------- Actions ----------------

        /// <summary>Null when it can start, else the reason it can't.</summary>
        public string CanStartSkill(string skillId, string nodeId)
        {
            var skill = Content.Skill(skillId);
            var node = skill == null ? null : skill.Node(nodeId);
            if (node == null) return "Unknown node " + skillId + "/" + nodeId;
            if (State.Level(skillId) < node.LevelRequired) return "Requires " + skill.Name + " level " + node.LevelRequired;
            if (!State.Bank.HasAll(node.Inputs)) return "Missing materials";
            return null;
        }

        public bool StartSkill(string skillId, string nodeId, out string reason)
        {
            reason = CanStartSkill(skillId, nodeId);
            if (reason != null) return false;
            if (!fromQueue) State.QueueActive = null; // doing something by hand pauses the queue
            var skill = Content.Skill(skillId);
            SetAction(new SkillAction(this, skill, skill.Node(nodeId), 0));
            return true;
        }

        public bool StartCombat(string monsterId, out string reason)
        {
            var m = Content.Monster(monsterId);
            reason = m == null ? "Unknown monster " + monsterId : null;
            if (reason != null) return false;
            if (!fromQueue) State.QueueActive = null;
            SetAction(new CombatAction(this, m, CombatFormulas.AttackSeconds(Content, State), -1));
            return true;
        }

        /// <summary>The player pressed Stop: also pauses the queue.</summary>
        public void StopAction() { State.QueueActive = null; StopAction(null); }

        internal void StopAction(string reason)
        {
            if (current == null) return;
            current = null;
            State.CurrentAction = null;
            if (ActionChanged != null) ActionChanged(reason);
        }

        void SetAction(GameAction action)
        {
            current = action;
            State.CurrentAction = action.Capture();
            if (ActionChanged != null) ActionChanged(null);
        }

        /// <summary>Advance the game by dt seconds. Safe with large dt (exact event ordering).</summary>
        public void Tick(double dt)
        {
            if (dt <= 0) return;
            if (!IsSimulating) State.PlayTimeSeconds += dt;

            // When a queue step ends part-way through dt, the rest goes to the next step, so one
            // big tick (offline chunks) gives the same result as many small ones.
            double left = dt;
            for (int guard = 0; guard < MaxStepsPerTick; guard++)
            {
                ProcessQueue();
                if (current == null || left <= 0) break;
                var action = current;
                var q = State.QueueActive;
                double step = left;
                bool clipped = false;
                if (q != null)
                {
                    double toLimit = q.SecondsLeft;
                    if (toLimit < step) { step = toLimit; clipped = true; }
                }
                double used = step - action.Tick(step);
                if (q != null) q.Elapsed = clipped && used >= step ? q.Minutes * 60.0 : q.Elapsed + used;
                left -= used;
                if (current == action && !clipped) break; // still running: all of dt was used
            }

            // After the time has run, so samples and checks see this tick's progress (the last
            // offline chunk's achievements land in the report, not as live toasts).
            State.History.Tick(dt, State, Content);
            sinceAchievementCheck += dt;
            if (sinceAchievementCheck >= 1) { sinceAchievementCheck = 0; CheckAchievements(); CheckDailies(); }
        }

        /// <summary>Safety net: queue steps one tick may run through.</summary>
        const int MaxStepsPerTick = 10000;

        // ---------------- Achievements ----------------

        double sinceAchievementCheck;

        /// <summary>Unlock (and pay for) every achievement whose target is met. Checked once a second of game time.</summary>
        public void CheckAchievements()
        {
            foreach (var a in Content.AchievementList)
            {
                if (State.Achievements.ContainsKey(a.Id) || a.Value(State) < a.Target) continue;
                State.Achievements[a.Id] = Now();
                if (a.RewardCoins > 0)
                {
                    State.Bank.Add(ItemIds.Coins, a.RewardCoins);
                    State.Stats.Add(Stat.CoinsFromAchievements, a.RewardCoins);
                }
                if (AchievementUnlocked != null) AchievementUnlocked(a);
            }
        }

        // ---------------- Daily tasks ----------------

        /// <summary>Roll a new day's tasks if the date changed, and announce tasks that just finished.</summary>
        public void CheckDailies()
        {
            if (Dailies.Roll(this, Now()) && DailyRolled != null) DailyRolled();
            foreach (var t in State.Daily.Tasks)
            {
                if (t.Announced || !t.Complete(State)) continue;
                t.Announced = true;
                if (DailyTaskDone != null) DailyTaskDone(t);
            }
        }

        // ---------------- Action queue ----------------

        bool fromQueue;

        public bool QueueRunning { get { return State.QueueActive != null; } }

        /// <summary>Seconds the queue has planned: what's left of the running step plus every waiting one.</summary>
        public double QueueSecondsPlanned
        {
            get
            {
                double t = State.QueueActive != null ? State.QueueActive.SecondsLeft : 0;
                foreach (var e in State.Queue) t += e.Minutes * 60.0;
                return t;
            }
        }

        /// <summary>Whole minutes still free in the 24-hour queue.</summary>
        public int QueueMinutesFree
        {
            get { return Math.Max(0, (int)Math.Floor((QueueEntry.MaxTotalMinutes * 60.0 - QueueSecondsPlanned) / 60.0 + 1e-9)); }
        }

        /// <summary>Add a step, shortened to fit the 24 hours if needed. False (with why) when the queue is full.</summary>
        public bool Enqueue(QueueEntry e, out string why)
        {
            int free = QueueMinutesFree;
            if (free < 1) { why = "The queue is full (24 hours planned)"; return false; }
            e.Minutes = Math.Max(1, Math.Min(e.Minutes, free));
            State.Queue.Add(e);
            why = null;
            if (QueueChanged != null) QueueChanged();
            return true;
        }

        public bool Enqueue(QueueEntry e) { string why; return Enqueue(e, out why); }

        /// <summary>
        /// About how many seconds a skill step needs to reach its early stop (N actions or level N) at
        /// today's speed: shop boosts, mastery, pet, and for theft the success chance and stuns. -1 when
        /// there is no early stop or no estimate (combat, unknown node). Ignores speed-ups along the way.
        /// </summary>
        public double QueueStopSeconds(QueueEntry e)
        {
            if (e.IsCombat || e.Limit == QueueLimit.UntilStops) return -1;
            var s = Content.Skill(e.SkillId);
            var n = s != null ? s.Node(e.NodeId) : null;
            if (n == null) return -1;
            double perAttempt = ActionSeconds(n), win = 1;
            if (n.Theft != null)
            {
                win = TheftDef.Chance(n, State.Level(n.SkillId), State.Skill(n.SkillId).MasteryLevel(n.Id));
                perAttempt += (1 - win) * n.Theft.StunSeconds;
            }
            if (e.Limit == QueueLimit.Actions) return Math.Max(0, e.Amount - e.Done) * perAttempt;
            double need = XpTable.XpForLevel(e.Amount) - State.Skill(e.SkillId).Xp;
            if (need <= 0) return 0;
            double xp = n.Xp * win * PetXpMultiplier(e.SkillId);
            return xp > 0 ? need / xp * perAttempt : -1;
        }

        /// <summary>"Level 80 needs about 2d 4h; this step ends after 3h", or null when its time is enough.</summary>
        public string QueueStopWarning(QueueEntry e)
        {
            double need = QueueStopSeconds(e);
            if (need < 0 || need <= e.SecondsLeft) return null;
            string goal = e.Limit == QueueLimit.Level ? "Level " + e.Amount : e.Amount + " actions";
            return goal + " needs about " + Format.Duration(need) + "; this step ends after " + Format.Minutes(e.Minutes);
        }

        public void RemoveQueued(int index)
        {
            if (index < 0 || index >= State.Queue.Count) return;
            State.Queue.RemoveAt(index);
            if (QueueChanged != null) QueueChanged();
        }

        public void MoveQueued(int index, int delta)
        {
            int to = index + delta;
            if (index < 0 || index >= State.Queue.Count || to < 0 || to >= State.Queue.Count) return;
            var e = State.Queue[index];
            State.Queue.RemoveAt(index);
            State.Queue.Insert(to, e);
            if (QueueChanged != null) QueueChanged();
        }

        /// <summary>Queued step: switch to the next kind of early stop (none → actions → level).</summary>
        public void CycleQueuedLimit(int index)
        {
            if (index < 0 || index >= State.Queue.Count) return;
            State.Queue[index].CycleLimit(State);
            if (QueueChanged != null) QueueChanged();
        }

        /// <summary>Queued step: raise (dir &gt; 0) or lower its time by one step (15 min under an hour, then 1 h),
        /// never past the 24 hours. Fill (dir = 0) gives it all the free time.</summary>
        public void StepQueuedMinutes(int index, int dir)
        {
            if (index < 0 || index >= State.Queue.Count) return;
            var e = State.Queue[index];
            int free = QueueMinutesFree;
            int m = dir == 0 ? e.Minutes + free : e.Minutes + Math.Sign(dir) * QueueEntry.MinuteStep(e.Minutes, dir);
            if (dir < 0 && e.Minutes > 60 && m < 60) m = 60;
            m = Math.Max(Math.Min(15, e.Minutes), Math.Min(e.Minutes + free, m));
            if (m == e.Minutes) return;
            e.Minutes = m;
            if (QueueChanged != null) QueueChanged();
        }

        /// <summary>Queued step: raise (dir &gt; 0) or lower its early-stop amount by one step.</summary>
        public void StepQueuedAmount(int index, int dir)
        {
            if (index < 0 || index >= State.Queue.Count) return;
            State.Queue[index].StepAmount(dir);
            if (QueueChanged != null) QueueChanged();
        }

        public void ClearQueue()
        {
            State.Queue.Clear();
            if (QueueChanged != null) QueueChanged();
        }

        /// <summary>Start the next queued step now (replaces whatever is running).</summary>
        public void StartQueue()
        {
            if (State.Queue.Count == 0) return;
            NextInQueue();
        }

        /// <summary>Stop following the queue; the current action keeps running.</summary>
        public void PauseQueue()
        {
            State.QueueActive = null;
            if (QueueChanged != null) QueueChanged();
        }

        public event Action QueueChanged;

        /// <summary>After a tick or click: move on when the running step hit its limit or stopped.</summary>
        void ProcessQueue()
        {
            var q = State.QueueActive;
            if (q == null) return;
            if (current == null || q.Reached(State)) NextInQueue();
        }

        void NextInQueue()
        {
            var finished = State.QueueActive;
            State.QueueActive = null;
            while (State.Queue.Count > 0)
            {
                var e = State.Queue[0];
                State.Queue.RemoveAt(0);
                e.Done = 0;
                e.Elapsed = 0;
                if (e.Reached(State)) { Say("Skipped " + e.What(Content) + ": already done"); continue; }
                string why;
                fromQueue = true;
                bool ok = e.IsCombat ? StartCombat(e.MonsterId, out why) : StartSkill(e.SkillId, e.NodeId, out why);
                fromQueue = false;
                if (!ok) { Say("Skipped " + e.What(Content) + ": " + why); continue; }
                State.QueueActive = e;
                Say("Queue: " + e.What(Content) + " (" + e.LimitText() + ")");
                if (QueueChanged != null) QueueChanged();
                return;
            }
            if (finished != null)
            {
                if (current != null && finished.Reached(State)) StopAction(null);
                else if (current == null && ActionChanged != null) ActionChanged(null);
                Say("Queue finished");
            }
            if (QueueChanged != null) QueueChanged();
        }

        void Say(string msg) { if (QueueMessage != null) QueueMessage(msg); }

        /// <summary>Count an action towards the running step; stop the action once the limit is hit.</summary>
        void CountForQueue(bool matches)
        {
            var q = State.QueueActive;
            if (q == null || !matches) return;
            if (q.Limit == QueueLimit.Actions) q.Done++;
            if (q.Reached(State) && current != null)
            {
                current = null; // ends the action's loop; ProcessQueue starts the next step
                State.CurrentAction = null;
            }
        }

        /// <summary>
        /// Active play: the player clicked the thing they're working on (tree, rock, monster).
        /// Returns false if there is nothing to click.
        /// </summary>
        public bool ActiveClick()
        {
            if (current == null) return false;
            if (ActiveClicked != null) ActiveClicked();
            var sa = current as SkillAction;
            State.Stats.Add(sa != null ? Stat.SkillClicks(sa.Skill.Id) : Stat.CombatClicks, 1);
            current.ActiveClick();
            ProcessQueue();
            return true;
        }

        /// <summary>Copy the live action's timers into State before saving.</summary>
        public void SyncState()
        {
            State.CurrentAction = current == null ? null : current.Capture();
        }

        void RestoreAction()
        {
            var a = State.CurrentAction;
            if (a == null) return;
            if (a.Kind == ActionSave.KindSkill && CanStartSkill(a.SkillId, a.NodeId) == null)
            {
                var skill = Content.Skill(a.SkillId);
                current = new SkillAction(this, skill, skill.Node(a.NodeId), a.Timer);
            }
            else if (a.Kind == ActionSave.KindCombat && Content.Monster(a.MonsterId) != null)
            {
                current = new CombatAction(this, Content.Monster(a.MonsterId), a.Timer, a.MonsterHp, a.MonsterTimer, a.RespawnTimer);
            }
            else State.CurrentAction = null; // content changed or materials gone: go idle
        }

        // ---------------- Rewards (used by actions) ----------------

        /// <summary>1 + the skill pet's XP bonus when the player owns it, else 1.</summary>
        public double PetXpMultiplier(string skillId)
        {
            var pet = Content.PetForSkill(skillId);
            return pet != null && State.Pets.ContainsKey(pet.Id) ? 1 + pet.XpBonus : 1;
        }

        public void AddXp(string skillId, double amount)
        {
            if (amount <= 0) return;
            amount *= PetXpMultiplier(skillId);
            double totem = Totems.Bonus(Content, State, skillId);
            if (totem > 0)
            {
                State.Stats.Add(Stat.TotemXp, amount * totem); // the extra XP the totem gave
                amount *= 1 + totem;
            }
            var s = State.Skill(skillId);
            int before = s.Level;
            s.Xp += amount;
            State.Stats.Add(Stat.SkillXp(skillId), amount);
            int after = s.Level;
            if (after > before && LevelUp != null) LevelUp(skillId, after);
        }

        public void AddMasteryXp(string skillId, string nodeId, double amount)
        {
            if (amount <= 0) return;
            var s = State.Skill(skillId);
            int before = s.MasteryLevel(nodeId);
            s.MasteryXp[nodeId] = s.GetMasteryXp(nodeId) + amount;
            int after = s.MasteryLevel(nodeId);
            if (after > before && MasteryLevelUp != null) MasteryLevelUp(skillId, nodeId, after);
        }

        /// <summary>Roll a drop list into the bank. multiplier doubles counts on a mastery proc.</summary>
        public void RollDrops(IList<Drop> drops, int multiplier, List<ItemStack> gained)
        {
            for (int i = 0; i < drops.Count; i++)
            {
                var d = drops[i];
                if (d.Chance < 1 && Rng.NextDouble() >= d.Chance) continue;
                long n = (long)Rng.Range(d.Min, d.Max) * multiplier;
                if (n <= 0) continue;
                GainItem(d.ItemId, n);
                if (gained != null) gained.Add(new ItemStack(d.ItemId, n));
            }
        }

        /// <summary>Sell up to count of an item for its SellValue in coins. Returns coins gained.</summary>
        public long SellItem(string itemId, long count)
        {
            var item = Content.Item(itemId);
            if (item == null || item.Category == ItemCategory.Currency || count <= 0 || State.LockedItems.Contains(itemId)) return 0;
            count = Math.Min(count, State.Bank.Count(itemId));
            if (count <= 0 || !State.Bank.TryRemove(itemId, count)) return 0;
            long coins = count * item.SellValue;
            GainItem(ItemIds.Coins, coins);
            State.Stats.Add(Stat.ItemSold(itemId), count);
            State.Stats.Add(Stat.CoinsFromSales, coins);
            if (State.FoodItemId == itemId && !State.Bank.Has(itemId)) State.FoodItemId = null;
            return coins;
        }

        public void SetLocked(string itemId, bool locked)
        {
            if (locked) State.LockedItems.Add(itemId);
            else State.LockedItems.Remove(itemId);
        }

        /// <summary>
        /// What "Sell all unlocked" would sell: every unlocked item except coins and your combat food.
        /// </summary>
        public bool SellsWithAll(string itemId)
        {
            var item = Content.Item(itemId);
            return item != null && item.Category != ItemCategory.Currency && item.SellValue > 0
                && !State.LockedItems.Contains(itemId) && itemId != State.FoodItemId;
        }

        /// <summary>Used by something: a recipe input (ores, raw food) or a shop upgrade's cost (bars).</summary>
        public bool IsMaterial(string itemId) { return Content.IsMaterial(itemId); }

        /// <summary>Coins <see cref="SellAllUnlocked"/> would earn; <paramref name="category"/> limits it to one category (a bank tab).</summary>
        public long ValueOfSellAll(ItemCategory? category = null)
        {
            long v = 0;
            foreach (var st in State.Bank.Items) if (SellsWithAll(st.ItemId, category)) v += st.Count * Content.Item(st.ItemId).SellValue;
            return v;
        }

        /// <summary>Sell everything <see cref="SellsWithAll"/> allows, optionally only in one category; returns coins earned.</summary>
        public long SellAllUnlocked(ItemCategory? category = null)
        {
            var ids = new List<string>();
            foreach (var st in State.Bank.Items) if (SellsWithAll(st.ItemId, category)) ids.Add(st.ItemId);
            long coins = 0;
            foreach (var id in ids) coins += SellItem(id, State.Bank.Count(id));
            return coins;
        }

        bool SellsWithAll(string itemId, ItemCategory? category)
        {
            if (!SellsWithAll(itemId)) return false;
            return category == null || Content.Item(itemId).Category == category.Value;
        }

        // ---------------- Custom bank tabs ----------------

        public const int MaxBankTabs = 10;
        public const int MaxBankTabName = 16;

        /// <summary>Trimmed, at most <see cref="MaxBankTabName"/> characters; blank becomes "Tab N".</summary>
        public static string CleanBankTabName(string name, int number)
        {
            name = (name ?? "").Trim();
            if (name.Length > MaxBankTabName) name = name.Substring(0, MaxBankTabName).TrimEnd();
            return name.Length == 0 ? "Tab " + number : name;
        }

        /// <summary>Add a tab; returns its index, or -1 when there are already <see cref="MaxBankTabs"/>.</summary>
        public int AddBankTab(string name, string iconId)
        {
            if (State.BankTabs.Count >= MaxBankTabs) return -1;
            State.BankTabs.Add(new BankTab { Name = CleanBankTabName(name, State.BankTabs.Count + 1), IconId = Content.Item(iconId) != null ? iconId : null });
            return State.BankTabs.Count - 1;
        }

        public bool EditBankTab(int index, string name, string iconId)
        {
            if (index < 0 || index >= State.BankTabs.Count) return false;
            var t = State.BankTabs[index];
            t.Name = CleanBankTabName(name, index + 1);
            t.IconId = Content.Item(iconId) != null ? iconId : null;
            return true;
        }

        /// <summary>Delete a tab; its items (and placeholders) go to the end of the untabbed slots.</summary>
        public bool RemoveBankTab(int index)
        {
            if (index < 0 || index >= State.BankTabs.Count) return false;
            State.BankOrder.AddRange(State.BankTabs[index].Items);
            State.BankTabs.RemoveAt(index);
            return true;
        }

        /// <summary>Move a tab from one place to another (drag and drop).</summary>
        public bool MoveBankTabTo(int from, int to)
        {
            var list = State.BankTabs;
            if (from < 0 || from >= list.Count || to < 0 || to >= list.Count) return false;
            if (from == to) return true;
            var t = list[from];
            list.RemoveAt(from);
            list.Insert(to, t);
            return true;
        }

        /// <summary>Swap a tab with its neighbour (<paramref name="dir"/> -1 = left, 1 = right).</summary>
        public bool MoveBankTab(int index, int dir)
        {
            int j = index + dir;
            if (index < 0 || index >= State.BankTabs.Count || j < 0 || j >= State.BankTabs.Count) return false;
            var t = State.BankTabs[index];
            State.BankTabs[index] = State.BankTabs[j];
            State.BankTabs[j] = t;
            return true;
        }

        /// <summary>The custom tab an item is filed in, or -1.</summary>
        public int BankTabOf(string itemId)
        {
            for (int i = 0; i < State.BankTabs.Count; i++) if (State.BankTabs[i].Items.Contains(itemId)) return i;
            return -1;
        }

        /// <summary>File an item at the end of a tab, or -1 for the untabbed slots.</summary>
        public void SetItemBankTab(string itemId, int index) { MoveBankItem(itemId, index, -1); }

        /// <summary>The slot list of a custom tab, or of the untabbed items for -1 (read <see cref="BankSlots"/> instead).</summary>
        List<string> SlotList(int tab)
        {
            return tab >= 0 && tab < State.BankTabs.Count ? State.BankTabs[tab].Items : State.BankOrder;
        }

        /// <summary>
        /// Put an item in a tab's slots (-1 = untabbed) before position <paramref name="index"/> of that list as it
        /// is now (-1 or past the end = last). Takes it out of wherever it was. Drag and drop in the bank uses this.
        /// </summary>
        public void MoveBankItem(string itemId, int tab, int index)
        {
            if (Content.Item(itemId) == null) return;
            NormalizeBank();
            var target = SlotList(tab);
            int old = target.IndexOf(itemId);
            foreach (var t in State.BankTabs) t.Items.Remove(itemId);
            State.BankOrder.Remove(itemId);
            if (old >= 0 && index > old) index--;
            if (index < 0 || index > target.Count) index = target.Count;
            target.Insert(index, itemId);
        }

        /// <summary>
        /// Bring the slot lists in line with the bank: every item you have gets a slot (new ones at the end of the
        /// untabbed slots); a slot whose item ran out stays as a placeholder while <see cref="GameState.BankPlaceholders"/>
        /// is on, else it goes; duplicates and unknown items are dropped.
        /// </summary>
        public void NormalizeBank()
        {
            var seen = new HashSet<string>();
            var lists = new List<List<string>>();
            foreach (var t in State.BankTabs) lists.Add(t.Items);
            lists.Add(State.BankOrder);
            foreach (var list in lists)
                for (int i = 0; i < list.Count; i++)
                {
                    var id = list[i];
                    bool keep = id != null && Content.Item(id) != null && !seen.Contains(id)
                        && (State.Bank.Count(id) > 0 || State.BankPlaceholders);
                    if (keep) seen.Add(id);
                    else list.RemoveAt(i--);
                }
            foreach (var st in State.Bank.Items)
                if (st.Count > 0 && !seen.Contains(st.ItemId) && Content.Item(st.ItemId) != null)
                {
                    seen.Add(st.ItemId);
                    State.BankOrder.Add(st.ItemId);
                }
        }

        /// <summary>A tab's slots in order (-1 = untabbed), placeholders included (count 0).</summary>
        public List<string> BankSlots(int tab)
        {
            NormalizeBank();
            return new List<string>(SlotList(tab));
        }

        /// <summary>The All view: every custom tab's slots in tab order, then the untabbed ones.</summary>
        public List<string> BankAllSlots()
        {
            NormalizeBank();
            var all = new List<string>();
            foreach (var t in State.BankTabs) all.AddRange(t.Items);
            all.AddRange(State.BankOrder);
            return all;
        }

        public bool IsBankPlaceholder(string itemId)
        {
            return State.Bank.Count(itemId) <= 0 && (BankTabOf(itemId) >= 0 || State.BankOrder.Contains(itemId));
        }

        /// <summary>Clear a placeholder's slot. Returns false if the item isn't a placeholder.</summary>
        public bool RemoveBankPlaceholder(string itemId)
        {
            if (!IsBankPlaceholder(itemId)) return false;
            foreach (var t in State.BankTabs) t.Items.Remove(itemId);
            State.BankOrder.Remove(itemId);
            return true;
        }

        /// <summary>Placeholders on or off; turning them off clears every placeholder.</summary>
        public void SetBankPlaceholders(bool on)
        {
            State.BankPlaceholders = on;
            NormalizeBank();
        }

        /// <summary>Coins <see cref="SellAllInBankTab"/> would earn.</summary>
        public long ValueOfSellAllInBankTab(int index)
        {
            long v = 0;
            if (index < 0 || index >= State.BankTabs.Count) return 0;
            foreach (var id in State.BankTabs[index].Items) if (SellsWithAll(id)) v += State.Bank.Count(id) * Content.Item(id).SellValue;
            return v;
        }

        /// <summary>"Sell all" on a custom tab: everything in it that <see cref="SellsWithAll"/> allows.</summary>
        public long SellAllInBankTab(int index)
        {
            if (index < 0 || index >= State.BankTabs.Count) return 0;
            long coins = 0;
            foreach (var id in new List<string>(State.BankTabs[index].Items))
                if (SellsWithAll(id)) coins += SellItem(id, State.Bank.Count(id));
            return coins;
        }

        // ---------------- Combat settings ----------------

        /// <summary>Items that can be combat food right now: they heal and are in the bank.</summary>
        public List<ItemDef> FoodChoices()
        {
            var list = new List<ItemDef>();
            foreach (var it in Content.ItemList)
                if (it.Heal > 0 && State.Bank.Has(it.Id)) list.Add(it);
            return list;
        }

        /// <summary>Choose the food auto-eaten in combat and thieving (null = none). False if it can't be eaten.</summary>
        public bool SetFood(string itemId)
        {
            if (itemId != null)
            {
                var it = Content.Item(itemId);
                if (it == null || it.Heal <= 0) return false;
            }
            State.FoodItemId = itemId;
            return true;
        }

        /// <summary>Step through none → each owned food → none.</summary>
        public void CycleFood()
        {
            var foods = FoodChoices();
            int i = foods.FindIndex(f => f.Id == State.FoodItemId);
            SetFood(i + 1 < foods.Count ? foods[i + 1].Id : null);
        }

        // ---------------- Equipment ----------------

        /// <summary>Raised when gear is put on or taken off.</summary>
        public event Action EquipmentChanged;

        /// <summary>Null if this item can be put on now (in the bank and your levels allow it), else why not.</summary>
        public string CanEquip(string itemId)
        {
            string why = Gear.CanWear(Content, State, itemId);
            if (why != null) return why;
            if (!State.Bank.Has(itemId)) return "Not in your bank";
            return null;
        }

        /// <summary>Wear an item from the bank; whatever was in its slot goes back to the bank.</summary>
        public bool Equip(string itemId, out string reason)
        {
            reason = CanEquip(itemId);
            if (reason != null) return false;
            var slot = Content.Item(itemId).Equip.Slot;
            State.Bank.TryRemove(itemId, 1);
            string old = Gear.Worn(State, slot);
            if (old != null) State.Bank.Add(old, 1);
            State.Equipment[slot] = itemId;
            if (EquipmentChanged != null) EquipmentChanged();
            return true;
        }

        public bool Equip(string itemId) { string why; return Equip(itemId, out why); }

        /// <summary>Take off what's in a slot and put it back in the bank. False if the slot was empty.</summary>
        public bool Unequip(EquipSlot slot)
        {
            string old = Gear.Worn(State, slot);
            if (old == null) return false;
            State.Equipment.Remove(slot);
            State.Bank.Add(old, 1);
            if (EquipmentChanged != null) EquipmentChanged();
            return true;
        }

        /// <summary>The best item for a slot among what you wear and what's in the bank (by <see cref="Gear.Score"/>), or null.
        /// A worn weapon is only replaced by one of its own style, so "Equip best" never switches how you fight.</summary>
        public ItemDef BestFor(EquipSlot slot)
        {
            var worn = Content.Item(Gear.Worn(State, slot));
            ItemDef best = worn != null && worn.Equip != null && Gear.CanWear(Content, State, worn.Id) == null ? worn : null;
            string style = slot == EquipSlot.Weapon && worn != null && worn.Equip != null ? worn.Equip.SkillId : null;
            foreach (var st in State.Bank.Items)
            {
                var it = Content.Item(st.ItemId);
                if (it == null || it.Equip == null || it.Equip.Slot != slot || Gear.CanWear(Content, State, it.Id) != null) continue;
                if (style != null && it.Equip.SkillId != style) continue;
                if (best == null || Gear.Score(it.Equip) > Gear.Score(best.Equip)) best = it;
            }
            return best;
        }

        /// <summary>Wear the best item you can for every slot. Returns how many slots changed.</summary>
        public int EquipBest()
        {
            int changed = 0;
            foreach (var slot in Gear.Slots)
            {
                var best = BestFor(slot);
                if (best != null && best.Id != Gear.Worn(State, slot) && Equip(best.Id)) changed++;
            }
            return changed;
        }

        // ---------------- Skill trees ----------------

        /// <summary>Raised when a talent rank is bought or a tree is reset.</summary>
        public event Action TalentsChanged;

        /// <summary>Null if a rank of this talent can be bought now, else why not.</summary>
        public string CanLearnTalent(string talentId) { return Talents.CanLearn(Content, State, talentId); }

        /// <summary>Spend one of the style's skill points on a rank.</summary>
        public bool LearnTalent(string talentId, out string reason)
        {
            reason = CanLearnTalent(talentId);
            if (reason != null) return false;
            State.Talents[talentId] = Talents.Rank(State, talentId) + 1;
            State.Stats.Add(Stat.TalentRanks, 1);
            if (TalentsChanged != null) TalentsChanged();
            return true;
        }

        public bool LearnTalent(string talentId) { string why; return LearnTalent(talentId, out why); }

        /// <summary>Take every point back out of one style's tree (free). Returns the points refunded.</summary>
        public int ResetTalents(string skillId)
        {
            int refunded = 0;
            foreach (var t in Content.TalentsFor(skillId))
            {
                refunded += Talents.Rank(State, t.Id);
                State.Talents.Remove(t.Id);
            }
            if (refunded > 0 && TalentsChanged != null) TalentsChanged();
            return refunded;
        }

        // ---------------- Totems ----------------

        /// <summary>Raised when a totem is used, runs out, or its charges change (UI refresh).</summary>
        public event Action TotemsChanged;

        /// <summary>Null if this item can be used as a totem now, else why not.</summary>
        public string CanUseTotem(string itemId)
        {
            var it = Content.Item(itemId);
            if (it == null || it.Totem == null) return "Not a totem";
            if (!State.Bank.Has(itemId)) return "Not in your bank";
            return null;
        }

        /// <summary>
        /// Use a totem from the bank. The same totem adds its charges to the active one; a different one replaces it
        /// (the old one's charges are lost).
        /// </summary>
        public bool UseTotem(string itemId, out string reason)
        {
            reason = CanUseTotem(itemId);
            if (reason != null) return false;
            var def = Content.Item(itemId).Totem;
            State.Bank.TryRemove(itemId, 1);
            var cur = Totems.Active(State, def.Kind);
            if (cur != null && cur.ItemId == itemId) cur.Charges += def.Charges;
            else State.Totems[def.Kind] = new ActiveTotem { ItemId = itemId, Charges = def.Charges };
            State.Stats.Add(Stat.TotemsUsed, 1);
            if (TotemsChanged != null) TotemsChanged();
            return true;
        }

        public bool UseTotem(string itemId) { string why; return UseTotem(itemId, out why); }

        /// <summary>One successful action (skilling) or kill (combat): the active totem of that kind loses a charge.</summary>
        internal void SpendTotem(TotemKind kind)
        {
            var a = Totems.Active(State, kind);
            if (a == null) return;
            a.Charges--;
            if (a.Charges <= 0) State.Totems.Remove(kind);
            if (a.Charges <= 0 && TotemsChanged != null) TotemsChanged();
        }

        // ---------------- Dev tools ----------------

        /// <summary>
        /// Dev tool: put items straight in the bank. Not counted as obtained (completion log, statistics);
        /// tracked under "dev.spawned.&lt;id&gt;" instead. Negative counts remove.
        /// </summary>
        public long DevGive(string itemId, long count)
        {
            if (Content.Item(itemId) == null || count == 0) return 0;
            if (count < 0)
            {
                long take = Math.Min(-count, State.Bank.Count(itemId));
                State.Bank.TryRemove(itemId, take);
                return -take;
            }
            State.Bank.Add(itemId, count);
            State.Stats.Add(Stat.DevSpawned(itemId), count);
            return count;
        }

        // ---------------- Shop ----------------

        public SkillBoosts Boosts(string skillId) { return SkillBoosts.Of(Content, State, skillId); }

        /// <summary>Seconds per action for a node after mastery and shop boosts.</summary>
        public double ActionSeconds(NodeDef node)
        {
            double m = Mastery.ActionTimeMultiplier(State.Skill(node.SkillId).MasteryLevel(node.Id));
            return node.ActionSeconds * m / Boosts(node.SkillId).SpeedMultiplier;
        }

        /// <summary>Chance a recipe keeps its inputs: mastery plus the shop's Thrift (0 for gathering).</summary>
        public double KeepChance(NodeDef node)
        {
            if (node.Inputs.Count == 0) return 0;
            int m = State.Skill(node.SkillId).MasteryLevel(node.Id);
            return Math.Min(1, Mastery.PreserveChance(m) + Boosts(node.SkillId).KeepChance);
        }

        /// <summary>Chance to double an action's output: mastery plus the shop's Surplus.</summary>
        public double DoubleChance(NodeDef node)
        {
            int m = State.Skill(node.SkillId).MasteryLevel(node.Id);
            return Math.Min(1, Mastery.DoubleChance(m) + Boosts(node.SkillId).DoubleChance);
        }

        /// <summary>Null if it can be bought now, else why not (maxed, locked, too expensive).</summary>
        public string CanBuy(string upgradeId)
        {
            var u = Content.Upgrade(upgradeId);
            if (u == null) return "Unknown upgrade";
            int lvl = State.UpgradeLevel(u.Id);
            if (lvl >= u.MaxLevel) return u.MaxLevel == 1 ? "Owned" : "Maxed";
            var locked = UpgradeLockReason(upgradeId);
            if (locked != null) return locked;
            long cost = u.CostAt(lvl);
            if (State.Coins < cost) return "Need " + Util.Format.Compact(cost - State.Coins) + " more coins";
            foreach (var m in u.Materials)
            {
                long have = State.Bank.Count(m.ItemId);
                if (have < m.Count) return "Need " + Util.Format.Whole(m.Count - have) + " more " + Content.ItemName(m.ItemId);
            }
            return null;
        }

        /// <summary>Why an upgrade is locked (previous tier or skill level missing), or null. Ignores cost.</summary>
        public string UpgradeLockReason(string upgradeId)
        {
            var u = Content.Upgrade(upgradeId);
            if (u == null) return "Unknown upgrade";
            if (u.Requires != null && State.UpgradeLevel(u.Requires) <= 0) return "Requires " + Content.Upgrade(u.Requires).Name;
            if (State.Level(u.SkillId) < u.LevelRequired) return "Requires " + Content.Skill(u.SkillId).Name + " level " + u.LevelRequired;
            return null;
        }

        public bool Buy(string upgradeId, out string reason)
        {
            reason = CanBuy(upgradeId);
            if (reason != null) return false;
            var u = Content.Upgrade(upgradeId);
            long cost = u.CostAt(State.UpgradeLevel(u.Id));
            State.Bank.TryRemove(ItemIds.Coins, cost);
            foreach (var m in u.Materials) State.Bank.TryRemove(m.ItemId, m.Count);
            State.Upgrades[u.Id] = State.UpgradeLevel(u.Id) + 1;
            State.Stats.Add(Stat.CoinsSpent, cost);
            State.Stats.Add(Stat.Bought(u.Id), 1);
            if (UpgradeBought != null) UpgradeBought(u);
            return true;
        }

        // ---------------- Cosmetics ----------------

        public bool OwnsCosmetic(string cosmeticId)
        {
            var c = Content.Cosmetic(cosmeticId);
            return c != null && (c.IsDefault || State.Cosmetics.Owned.Contains(c.Id));
        }

        /// <summary>What a slot shows: the equipped cosmetic if it is still valid, else the slot's default.</summary>
        public CosmeticDef EquippedCosmetic(CosmeticSlot slot)
        {
            string id;
            if (State.Cosmetics.Equipped.TryGetValue(slot, out id))
            {
                var c = Content.Cosmetic(id);
                if (c != null && c.Slot == slot && OwnsCosmetic(c.Id)) return c;
            }
            return Content.DefaultCosmetic(slot);
        }

        /// <summary>Null if it can be bought now, else why not.</summary>
        public string CanBuyCosmetic(string cosmeticId)
        {
            var c = Content.Cosmetic(cosmeticId);
            if (c == null) return "Unknown cosmetic";
            if (OwnsCosmetic(c.Id)) return "Owned";
            if (c.Cost <= 0) return "Not for sale";
            if (State.Coins < c.Cost) return "Need " + Util.Format.Compact(c.Cost - State.Coins) + " more coins";
            return null;
        }

        public bool BuyCosmetic(string cosmeticId, out string reason)
        {
            reason = CanBuyCosmetic(cosmeticId);
            if (reason != null) return false;
            var c = Content.Cosmetic(cosmeticId);
            State.Bank.TryRemove(ItemIds.Coins, c.Cost);
            State.Stats.Add(Stat.CoinsSpent, c.Cost);
            State.Stats.Add(Stat.CosmeticBought(c.Id), 1);
            UnlockCosmetic(c.Id);
            return true;
        }

        /// <summary>Grant a cosmetic for free (hook for achievements, events, ...). False if unknown or already owned.</summary>
        public bool UnlockCosmetic(string cosmeticId)
        {
            var c = Content.Cosmetic(cosmeticId);
            if (c == null || OwnsCosmetic(c.Id)) return false;
            State.Cosmetics.Owned.Add(c.Id);
            if (CosmeticsChanged != null) CosmeticsChanged(c);
            return true;
        }

        /// <summary>Wear an owned cosmetic in its slot.</summary>
        public bool EquipCosmetic(string cosmeticId)
        {
            var c = Content.Cosmetic(cosmeticId);
            if (c == null || !OwnsCosmetic(c.Id)) return false;
            if (c.IsDefault) State.Cosmetics.Equipped.Remove(c.Slot);
            else State.Cosmetics.Equipped[c.Slot] = c.Id;
            if (CosmeticsChanged != null) CosmeticsChanged(c);
            return true;
        }

        /// <summary>Put items in the bank and count them for the statistics and completion logs.</summary>
        public void GainItem(string itemId, long count)
        {
            if (count <= 0) return;
            State.Bank.Add(itemId, count);
            State.Stats.Add(Stat.ItemGained(itemId), count);
        }

        /// <summary>
        /// Roll for the skill's pet after one action/attack of actionSeconds. Returns the pet if found.
        /// Never drops a pet that is already owned.
        /// </summary>
        public PetDef RollPet(string skillId, double actionSeconds)
        {
            var pet = Content.PetForSkill(skillId);
            if (pet == null || State.Pets.ContainsKey(pet.Id)) return null;
            if (Rng.NextDouble() >= PetChance.PerAction(actionSeconds)) return null;
            State.Pets[pet.Id] = new PetRecord
            {
                FoundUtc = Now(),
                SkillSeconds = State.Stats.Get(Stat.SkillSeconds(skillId)),
                SkillActions = (long)State.Stats.Get(Stat.SkillActions(skillId)),
                FoundOffline = IsSimulating,
            };
            State.Stats.Add(Stat.PetsFound, 1);
            if (PetFound != null) PetFound(pet);
            return pet;
        }

        internal void RaiseCompleted(ActionCompletedInfo info)
        {
            if (ActionCompleted != null) ActionCompleted(info);
            var q = State.QueueActive;
            CountForQueue(q != null && !q.IsCombat && q.SkillId == info.SkillId && q.NodeId == info.NodeId);
        }
        internal void RaiseHit(CombatHitInfo info) { if (CombatHit != null) CombatHit(info); }
        internal void RaiseKilled(string monsterId)
        {
            if (MonsterKilled != null) MonsterKilled(monsterId);
            var q = State.QueueActive;
            CountForQueue(q != null && q.IsCombat && q.MonsterId == monsterId);
        }
    }
}
