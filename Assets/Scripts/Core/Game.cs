using System;
using System.Collections.Generic;
using Lemrov.Util;

namespace Lemrov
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
        /// <summary>Thieving: the pickpocket failed (no loot, 25% XP).</summary>
        public bool Failed;
        /// <summary>Thieving: Stature lost on a failed attempt.</summary>
        public int Damage;
        /// <summary>Thieving: that failure took Stature to 0 (a long stun follows).</summary>
        public bool KnockedOut;
        /// <summary>Foraging: the pick turned up junk instead of the plant.</summary>
        public bool Junk;
        /// <summary>Farming: a hired farmhand harvested this plot (not you).</summary>
        public bool Farmhand;
        /// <summary>Farming: which plot (index in field order) was harvested; -1 for other actions.</summary>
        public int Plot = -1;
        /// <summary>Cartography: the map tile this action surveyed (Cartography.NoTile when patrolling charted land).</summary>
        public int SurveyedTile = Cartography.NoTile;
        /// <summary>Cartography: the point of interest this action explored on (else null), and whether that finished it.</summary>
        public PoiDef Poi;
        public bool PoiExplored;
        /// <summary>Cartography: that survey charted the tile.</summary>
        public bool Charted;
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
        /// <summary>A Cautious strike back after the monster's attack.</summary>
        public bool Counter;
    }

    /// <summary>
    /// The runtime for one loaded profile: owns the current action, applies XP and loot, and
    /// raises events the Unity layer turns into visuals (tree shakes, hit splats, level-up popups).
    /// Time only moves through <see cref="Tick"/>, so offline progress is the same code path.
    /// </summary>
    public sealed partial class Game
    {
        public readonly GameContent Content;
        public readonly GameState State;
        public readonly IRng Rng;
        /// <summary>Foremen roll on their own stream, so how a tick is sliced can't change what you or they roll.</summary>
        public readonly IRng ForemanRng;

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
        /// <summary>A fighting area opened (Areas.cs).</summary>
        public event Action<AreaDef> AreaOpened;
        /// <summary>Fires when an action starts or stops; argument is the stop reason or null.</summary>
        public event Action<string> ActionChanged;
        /// <summary>Fires on every click that hit the current action (for click feedback).</summary>
        public event Action ActiveClicked;
        public event Action<PetDef> PetFound;
        /// <summary>A wish orb turned up (any action, very rare).</summary>
        public event Action<ItemDef> WishOrbFound;
        public event Action<UpgradeDef> UpgradeBought;
        /// <summary>A skill's overtime ran out (skill id).</summary>
        public event Action<string> OvertimeEnded;
        /// <summary>A cosmetic was unlocked or equipped (the UI re-skins on its own; this is for toasts).</summary>
        public event Action<CosmeticDef> CosmeticsChanged;
        /// <summary>The queue moved on, skipped a step or finished: a message for the player.</summary>
        public event Action<string> QueueMessage;
        public event Action<AchievementDef> AchievementUnlocked;
        /// <summary>Auto-eat used one of the chosen food (combat), or auto-drink one of the chosen tea (thieving).</summary>
        public event Action<ItemDef> FoodEaten;
        /// <summary>A new day: new daily tasks (and the streak moved).</summary>
        public event Action DailyRolled;
        /// <summary>A daily task just reached its goal (ready to claim).</summary>
        public event Action<DailyTask> DailyTaskDone;
        /// <summary>
        /// (itemId, count) arrived in the bank from any source: drops, crafting, sales, rewards, Exchange buys.
        /// Not raised for moves (unequipping) or loading a save.
        /// </summary>
        public event Action<string, long> ItemGained;
        internal void RaiseItemGained(string itemId, long count) { if (count > 0 && ItemGained != null) ItemGained(itemId, count); }

        /// <summary>Clock for dates (achievements, pets, the daily reset). Offline catch-up points it at simulated time.</summary>
        public Func<DateTime> Now = () => DateTime.UtcNow;

        public Game(GameContent content, GameState state, IRng rng = null)
        {
            Content = content;
            State = state;
            Rng = rng ?? new SystemRng();
            // A seeded game (tests) gets a seeded foreman stream too, without drawing from the main one.
            ForemanRng = rng == null ? new SystemRng() : new SystemRng(0x5eed);
            Areas.Refresh(content, state);
            NormalizeUpgrades(content, state);
            if (state.SeedRanks) { Ranks.SeedOldSave(content, state); state.SeedRanks = false; }
            Totems.Normalize(content, state);
            RestoreAction();
            NormalizeGearSets();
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
            if (node.QuestId != null && !Quests.NodeActive(Content, State, node)) return node.Name + " is a quest step you're not on";
            if (node.Plot) return node.Name + " grows on its own once a seed is planted: harvest it when it's ripe";
            var locked = Ranks.NodeLock(Content, State, node);
            if (locked != null) return locked;
            if (!HasInputs(node)) return "Missing materials";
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
            reason = m == null ? "Unknown monster " + monsterId : Areas.Locked(Content, State, m);
            if (reason == null && Reaper.Awaits(State)) reason = "The Reaper awaits: give him one of your items before you fight again";
            if (reason == null && Content.IsQuestBoss(m) && Quests.BossQuest(Content, State, m) == null)
                reason = m.Name + " is a quest foe: you can only fight it on its quest step";
            // The combat set goes on first: its weapon decides the style, and so what ammo is needed.
            if (reason == null) { WearSetFor(GearSets.Combat); reason = AmmoProblem(); }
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
            WearSetFor(GearSets.For(action));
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
                // Stop where a foreman's next trip lands, so what they bring (food, ore to smelt) is in the bank
                // from that moment on, whether this is a frame or an offline chunk.
                var sa = action as SkillAction;
                string busy = sa == null ? null : sa.Skill.Id;
                bool atForeman = false;
                double toForeman = TimeToForemanEvent(busy);
                if (toForeman < step) { step = toForeman; clipped = false; atForeman = true; }
                double used = step - action.Tick(step);
                // Foremen work alongside, for exactly the time this step ran (resting in the skill being trained).
                TickForemen(used, busy);
                if (q != null) q.Elapsed = clipped && used >= step ? q.Minutes * 60.0 : q.Elapsed + used;
                left -= used;
                if (current == action && !clipped && !atForeman) break; // still running: all of dt was used
            }
            // Time nothing ran (idle, or the action stopped part-way): foremen still work.
            if (left > 1e-12) TickForemen(left, TrainingSkill());
            // Farming's plots grow (and farmhands harvest) for all of dt, whatever ran above.
            TickPlots(dt);
            TickExchange(dt);

            // After the time has run, so samples and checks see this tick's progress (the last
            // offline chunk's achievements land in the report, not as live toasts).
            State.History.Tick(dt, State, Content, IsSimulating);
            XpRates.Tick(dt);
            sinceAchievementCheck += dt;
            if (sinceAchievementCheck >= 1) { sinceAchievementCheck = 0; CheckAchievements(); CheckDailies(); }
        }

        /// <summary>Safety net: queue steps one tick may run through.</summary>
        const int MaxStepsPerTick = 100000;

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
                    RaiseItemGained(ItemIds.Coins, a.RewardCoins);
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
            else if (a.Kind == ActionSave.KindCombat && Content.Monster(a.MonsterId) != null
                && (!Content.IsQuestBoss(Content.Monster(a.MonsterId)) || Quests.BossQuest(Content, State, Content.Monster(a.MonsterId)) != null))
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

        /// <summary>Recent XP per hour per skill (not saved): the skill page's time to the next level.</summary>
        public readonly XpRate XpRates = new XpRate();

        public void AddXp(string skillId, double amount)
        {
            if (amount <= 0) return;
            amount *= PetXpMultiplier(skillId);
            double outfit = Outfits.Bonus(Content, State, skillId);
            if (outfit > 0)
            {
                State.Stats.Add(Stat.OutfitXp, amount * outfit); // the extra XP the outfit gave
                amount *= 1 + outfit;
            }
            double jewel = Jewellery.Bonus(Content, State, skillId, JewelKind.Xp);
            if (jewel > 0)
            {
                State.Stats.Add(Stat.JewelleryXp, amount * jewel); // the extra XP the pendant gave
                amount *= 1 + jewel;
            }
            double totem = Totems.Bonus(Content, State, skillId);
            if (totem > 0)
            {
                State.Stats.Add(Stat.TotemXp, amount * totem); // the extra XP the totem gave
                amount *= 1 + totem;
            }
            double mark = Reaper.XpMultiplier(Content, State, skillId);
            if (mark < 1)
            {
                State.Stats.Add(Stat.ReaperXpLost, amount * (1 - mark));
                amount *= mark;
            }
            var s = State.Skill(skillId);
            int before = s.Level;
            s.Xp += amount;
            State.Stats.Add(Stat.SkillXp(skillId), amount);
            XpRates.Add(skillId, amount);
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
            RollDrops(drops, multiplier, gained, Rng);
        }

        void RollDrops(IList<Drop> drops, int multiplier, List<ItemStack> gained, IRng rng)
        {
            for (int i = 0; i < drops.Count; i++)
            {
                var d = drops[i];
                if (d.Chance < 1 && rng.NextDouble() >= d.Chance) continue;
                long n = (long)rng.Range(d.Min, d.Max) * multiplier;
                if (n <= 0) continue;
                string id = d.OneOf != null ? d.OneOf[rng.Range(0, d.OneOf.Length - 1)] : d.ItemId;
                GainItem(id, n);
                if (gained != null) gained.Add(new ItemStack(id, n));
            }
        }

        // ---------------- Dev tools ----------------

        /// <summary>Dev tool: open every fighting area.</summary>
        public void DevOpenAllAreas()
        {
            foreach (var a in Content.AreaList)
                if (State.Areas.Add(a.Id) && AreaOpened != null) AreaOpened(a);
        }

        /// <summary>Dev tool: die now, as if a monster hit you to 0 HP (the Reaper comes, the fight stops). Works
        /// outside a fight too, to test the Reaper.</summary>
        public void DevDie()
        {
            var fight = current as CombatAction;
            if (fight != null) { fight.Die(); return; }
            ReaperVisits();
            PlayerHealth.KnockOut(this, Stat.Deaths, "You dropped dead (dev)");
        }

        /// <summary>Dev tool: get caught with no Stature left: a thieving knockout. Null if done, else why not.</summary>
        public string DevStatureKnockOut()
        {
            var sa = current as SkillAction;
            return sa != null && sa.DevKnockOut() ? null : "Start pickpocketing first: Stature only drops while thieving";
        }

        /// <summary>Dev tool: every skill at Master rank (no workplace or fee).</summary>
        public void DevMasterAll()
        {
            foreach (var sk in Content.SkillList)
                if (sk.HasRanks && Ranks.Of(State, sk.Id) < sk.Ranks.Count - 1)
                {
                    State.Ranks[sk.Id] = sk.Ranks.Count - 1;
                    if (RankClaimed != null) RankClaimed(sk.Id, sk.Ranks[sk.Ranks.Count - 1]);
                }
        }

        /// <summary>
        /// Dev tool: put items straight in the bank. Not counted as obtained (completion log, statistics);
        /// tracked under "dev.spawned.&lt;id&gt;" instead. Negative counts remove.
        /// </summary>
        public long DevGive(string itemId, long count)
        {
            if (Content.Item(itemId) == null || count == 0) return 0;
            if (count < 0)
            {
                return -State.Bank.Take(itemId, -count);
            }
            State.Bank.Add(itemId, count);
            State.Stats.Add(Stat.DevSpawned(itemId), count);
            return count;
        }

        /// <summary>Dev tool: checks for items and coins always pass and nothing is spent. Not saved.</summary>
        public bool DevInfiniteResources
        {
            get { return State.Bank.Infinite; }
            set { State.Bank.Infinite = value; }
        }

        /// <summary>
        /// Dev tool: set a skill to a level (1 resets it, <see cref="XpTable.MaxLevel"/> maxes it) without level-up
        /// events. The rank follows: the highest one the new level reaches (max = Master, reset = Apprentice), with no
        /// workplace or fee. Skill points spent beyond what the new level gives are refunded; HP is kept within the new max.
        /// </summary>
        public void DevSetLevel(string skillId, int level)
        {
            var skill = Content.Skill(skillId);
            if (skill == null) return;
            level = Math.Max(1, Math.Min(XpTable.MaxLevel, level));
            State.Skill(skillId).Xp = level <= 1 ? 0 : XpTable.XpForLevel(level);
            if (skill.HasRanks)
            {
                int rank = 0;
                foreach (var r in skill.Ranks) if (r.Level <= level) rank = Math.Max(rank, r.Index);
                int was = Ranks.Of(State, skillId);
                if (rank == 0) State.Ranks.Remove(skillId); else State.Ranks[skillId] = rank;
                if (rank > was && RankClaimed != null) RankClaimed(skillId, skill.Ranks[rank]);
            }
            if (Talents.PointsSpent(Content, State, skillId) > Talents.PointsEarned(level))
                foreach (var t in Content.TalentsFor(skillId)) State.Talents.Remove(t.Id);
            if (skillId == SkillIds.Hitpoints && State.PlayerHp > PlayerHealth.Max(State)) State.PlayerHp = PlayerHealth.Max(State);
            if (skillId == "thieving" && State.PlayerStature > PlayerStature.Max(State)) State.PlayerStature = PlayerStature.Max(State);
        }

        /// <summary>Dev tool: <see cref="DevSetLevel"/> for every skill.</summary>
        public void DevSetAllLevels(int level)
        {
            foreach (var s in Content.SkillList) DevSetLevel(s.Id, level);
        }

        /// <summary>Put items in the bank and count them for the statistics and completion logs.</summary>
        public void GainItem(string itemId, long count)
        {
            var def = Content.Item(itemId);
            if (def != null && def.Unique) count = Math.Min(count, 1 - State.Bank.Count(itemId)); // one at most
            if (count <= 0) return;
            State.Bank.Add(itemId, count);
            State.Stats.Add(Stat.ItemGained(itemId), count);
            RaiseItemGained(itemId, count);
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

        /// <summary>
        /// Roll for a wish orb after one action/attack of actionSeconds (same time-based odds as pets, so fast actions
        /// aren't favoured). Gives a random orb you don't hold; null when none drops or you hold all seven.
        /// </summary>
        public ItemDef RollWishOrb(double actionSeconds)
        {
            var missing = new List<ItemDef>();
            foreach (var o in Content.WishOrbList) if (State.Bank.Count(o.Id) == 0) missing.Add(o);
            if (missing.Count == 0) return null;
            if (Rng.NextDouble() >= WishOrbChance(actionSeconds)) return null;
            var orb = missing[Rng.Range(0, missing.Count - 1)];
            GainItem(orb.Id, 1);
            State.Stats.Add(Stat.WishOrbsFound, 1);
            if (WishOrbFound != null) WishOrbFound(orb);
            return orb;
        }

        /// <summary>Chance per action of actionSeconds to find a wish orb.</summary>
        public static double WishOrbChance(double actionSeconds)
        {
            return Math.Max(0, actionSeconds) / (GameRules.WishOrbAverageHours * 3600.0);
        }

        internal void RaiseCompleted(ActionCompletedInfo info)
        {
            if (ActionCompleted != null) ActionCompleted(info);
            if (!info.Failed && current is SkillAction && ((SkillAction)current).Node.QuestId != null) QuestNodeWorked(info.NodeId);
            var q = State.QueueActive;
            CountForQueue(q != null && !q.IsCombat && q.SkillId == info.SkillId && q.NodeId == info.NodeId);
        }
        internal void RaiseFoodEaten(ItemDef food) { if (FoodEaten != null) FoodEaten(food); }
        internal void RaiseHit(CombatHitInfo info) { if (CombatHit != null) CombatHit(info); }
        internal void RaiseKilled(string monsterId)
        {
            if (MonsterKilled != null) MonsterKilled(monsterId);
            QuestBossKilled(monsterId);
            foreach (var a in Areas.Refresh(Content, State)) if (AreaOpened != null) AreaOpened(a);
            var q = State.QueueActive;
            CountForQueue(q != null && q.IsCombat && q.MonsterId == monsterId);
        }
    }
}
