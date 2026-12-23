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
        /// <summary>Extra lots this action gave (Game.RollExtra): 0 for a plain action.</summary>
        public int Extra;
        /// <summary>The action gave extra resources (sound and popup flair).</summary>
        public bool Doubled { get { return Extra > 0; } }
        public bool Preserved;
        /// <summary>Devotion: favor this burn won for the patron (0 for other actions).</summary>
        public double Favor;
        /// <summary>True when the completion was triggered by a click (active play).</summary>
        public bool FromClick;
        /// <summary>Who landed it: 0 you, then each hired worker and a temp worker (SkillAction's crew).</summary>
        public int Member;
        /// <summary>Thieving: the pickpocket failed (no loot, 25% XP).</summary>
        public bool Failed;
        /// <summary>Thieving: Stature lost on a failed attempt.</summary>
        public int Damage;
        /// <summary>Thieving: that failure took Stature to 0 (a long stun follows).</summary>
        public bool KnockedOut;
        /// <summary>Foraging: the pick turned up junk instead of the plant.</summary>
        public bool Junk;
        /// <summary>Cooking: the dish burnt (Burnt Food instead, half XP). Also counted as junk.</summary>
        public bool Burnt;
        /// <summary>Cooking's Butchery: the meat came double (Butchery.cs).</summary>
        public bool DoubleMeat;
        /// <summary>Your reflection did this one, for nothing (Mirror Philter), right after your own.</summary>
        public bool Mirrored;
        /// <summary>Farming: a hired farmhand harvested this plot (not you).</summary>
        public bool Farmhand;
        /// <summary>Farming: which plot (index in field order) was harvested; -1 for other actions.</summary>
        public int Plot = -1;
        /// <summary>Farming: the plot was composted (its crop came with the bonus).</summary>
        public bool Composted;
        /// <summary>Husbandry: which pen slot's animal was harvested; -1 for other actions.</summary>
        public int Pen = -1;
        /// <summary>Husbandry: a baby born in the breeding pen (<see cref="RareBirth"/>: its kind's rare variant).</summary>
        public bool Bred, RareBirth;
        /// <summary>Cartography: the map tile this action surveyed (Cartography.NoTile when patrolling charted land).</summary>
        public int SurveyedTile = Cartography.NoTile;
        /// <summary>Cartography: the point of interest this action explored on (else null), and whether that finished it.</summary>
        public PoiDef Poi;
        public bool PoiExplored;
        /// <summary>Construction: this action was a repair of the Abandoned Shack (Shack.cs); ShackRepairs moved on.</summary>
        public bool Repaired;
        /// <summary>Cartography: that survey charted the tile.</summary>
        public bool Charted;
        /// <summary>Cartography: the hidden node charting that tile turned up (NodeDef.HiddenTile), else null.</summary>
        public NodeDef FoundNode;
        /// <summary>Sailing: charting this sea tile reached land across the water (a landfall): that land tile, else NoTile.</summary>
        public int Landfall = Cartography.NoTile;
        /// <summary>The edge of the world (WorldEdge): what the player said on trying the wall or the firmament (else
        /// null), and whether this was the first try there (its item came with it).</summary>
        public string Remark;
        public bool EdgeFirst;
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
        /// <summary>Player attacks: the ability that made it (Abilities.cs), or null; Rend's bleed damage.</summary>
        public string AbilityId;
        public bool Bleed;
        /// <summary>Monster attacks: skipped to a stun (Shield Bash), or a hit your ward took (Ward).</summary>
        public bool Stunned, Warded;
        /// <summary>Player: Hunter's Mark put on the enemy (no attack, no damage).</summary>
        public bool Marked;
        /// <summary>Player, philters: the last kill's leftover damage striking the next monster (Storm), or the last of a monster's HP
        /// falling away (Void). No attack of their own.</summary>
        public bool Spill, Fell;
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
        /// <summary>Ribbon drops (Home.cs) roll on their own stream, so adding them moved no other roll.</summary>
        public readonly IRng RibbonRng;

        GameAction current;

        /// <summary>True while offline progress is being simulated; visuals should ignore events then.</summary>
        public bool IsSimulating { get; internal set; }

        public event Action<ActionCompletedInfo> ActionCompleted;
        /// <summary>(skillId, newLevel)</summary>
        public event Action<string, int> LevelUp;
        /// <summary>(skillId, nodeId, newProficiencyLevel)</summary>
        public event Action<string, string, int> ProficiencyLevelUp;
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
        /// <summary>A skill's temp worker time ran out (skill id). Not raised when a hire replaces the temp worker.</summary>
        public event Action<string> TempWorkerEnded;
        /// <summary>A cosmetic was unlocked or equipped (the UI re-skins on its own; this is for toasts).</summary>
        public event Action<CosmeticDef> CosmeticsChanged;
        /// <summary>The queue moved on, skipped a step or finished: a message for the player.</summary>
        public event Action<string> QueueMessage;
        public event Action<AchievementDef> AchievementUnlocked;
        /// <summary>Auto-eat used one of the chosen food (combat), or auto-drink one of the chosen tea (thieving).</summary>
        public event Action<ItemDef> FoodEaten;
        /// <summary>A new day: new daily tasks. The coins paid for the old day's finished tasks that weren't claimed (0 for none).</summary>
        public event Action<long> DailyRolled;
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
            RibbonRng = rng == null ? new SystemRng() : new SystemRng(0x51bb);
            SlayerRng = rng == null ? new SystemRng() : new SystemRng(0x51a4);
            Areas.Refresh(content, state);
            NormalizeUpgrades(content, state);
            if (state.SeedRanks) { Ranks.SeedOldSave(content, state); state.SeedRanks = false; }
            Totems.Normalize(content, state);
            Potions.Normalize(content, state);
            Bait.Normalize(content, state);
            Omens.Normalize(content, state);
            Incense.Normalize(content, state);
            if (state.RiteGod != null && content.God(state.RiteGod) == null) { state.RiteGod = null; state.RiteSeconds = 0; }
            RestoreAction();
            NormalizeGearSets();
            Home.Normalize(content, state);
            Slayer.Normalize(content, state);
            SlayerCheck();
            // Saves from before burning that can no longer burn anything get the one Burnt Food the completion log needs.
            if (!Completion.HasItem(state, Burning.ItemId) && content.Item(Burning.ItemId) != null && Burning.AllMastered(content, state))
            {
                state.Bank.Add(Burning.ItemId, 1);
                state.Stats.Add(Stat.ItemGained(Burning.ItemId), 1);
            }
        }

        /// <summary>
        /// Moves on whenever something that changes action times, XP or combat stats may have changed: gear, gear sets,
        /// upgrades, overtime, levels, proficiency levels, ranks, quests, pets, talents, stances, spells, foremen, the map.
        /// Not bumped by ticks that change none of them, so the UI can use it as a cheap stamp ("re-read stats when it
        /// moves"). Core caches (<see cref="ActionSeconds(NodeDef)"/>) key on it. Code that edits <see cref="State"/>
        /// directly (tests, dev tools) calls <see cref="InvalidateStats"/>.
        /// </summary>
        public int StatVersion { get; private set; }

        /// <summary>Drop every cache keyed on <see cref="StatVersion"/> (after changing State directly).</summary>
        public void InvalidateStats() { StatVersion++; }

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
            if (node.Animal) return node.Name + " lives in a pen: buy one in the shop and put it in a pen slot";
            var locked = Ranks.NodeLock(Content, State, node);
            if (locked != null) return locked;
            if (node.Pyre != null && Devotion.Patron(Content, State) == null) return "Choose a patron god first";
            if (!HasInputs(node)) return "Missing materials";
            var full = FullReason(node); // Arcana: a full store has no room for another cast; Divination: a charged omen waits
            if (full != null) return full;
            return Tutorial.NodeFull(Content, State, node);
        }

        public bool StartSkill(string skillId, string nodeId, out string reason)
        {
            reason = CanStartSkill(skillId, nodeId);
            if (reason != null) return false;
            if (!fromQueue) State.QueueActive = null; // doing something by hand pauses the queue
            var skill = Content.Skill(skillId);
            SetOutBait(skill.Node(nodeId)); // Hunter: a ticked bait goes in the trap first
            SetAction(new SkillAction(this, skill, skill.Node(nodeId), 0));
            return true;
        }

        public bool StartCombat(string monsterId, out string reason) { return StartMonster(monsterId, false, 0, out reason); }

        /// <param name="slayer">Started from the Slayer page: the fight goes on to the next poster.</param>
        /// <param name="wait">Seconds until the monster shows up (0: it's there).</param>
        bool StartMonster(string monsterId, bool slayer, double wait, out string reason)
        {
            var m = Content.Monster(monsterId);
            reason = m == null ? "Unknown monster " + monsterId : Areas.Locked(Content, State, m);
            return reason == null && BeginFight(m, null, slayer, wait, out reason);
        }

        /// <summary>Start a fight in an open area or dungeon, unless the Reaper waits, the ammo is out or it is a quest foe.</summary>
        bool BeginFight(MonsterDef m, DungeonDef dungeon, bool slayer, double wait, out string reason)
        {
            reason = null;
            if (Reaper.Awaits(State)) reason = "The Reaper awaits: give him one of your items before you fight again";
            if (reason == null && Content.IsQuestBoss(m) && Quests.BossQuest(Content, State, m) == null)
                reason = m.Name + " is a quest foe: you can only fight it on its quest step";
            if (reason != null) return false;
            // The combat set's weapon decides the style, and so what ammo is needed. Looked at before it goes on: a fight
            // that can't start leaves you in the gear of what you're doing.
            string ammo = null;
            PreviewGearSet(CombatSet, () => ammo = AmmoProblem());
            reason = ammo;
            if (reason != null) return false;
            WearSetFor(CombatSet);
            if (!fromQueue) State.QueueActive = null;
            SetAction(new CombatAction(this, m, CombatFormulas.AttackSeconds(Content, State), -1, -1, wait, dungeon, wait > 0 ? -1 : 0, slayer));
            return true;
        }

        /// <summary>The player pressed Stop: also pauses the queue.</summary>
        public void StopAction() { State.QueueActive = null; StopAction(null); }

        /// <summary>Tell the UI the current action changed in place (tending moved on to another need).</summary>
        internal void RaiseActionChanged() { if (ActionChanged != null) ActionChanged(null); }

        internal void StopAction(string reason)
        {
            if (current == null) return;
            current = null;
            State.CurrentAction = null;
            if (ActionChanged != null) ActionChanged(reason);
        }

        void SetAction(GameAction action)
        {
            WearSetFor(GearSets.For(State, action));
            current = action;
            State.CurrentAction = action.Capture();
            State.LastAction = State.CurrentAction.Again();
            if (ActionChanged != null) ActionChanged(null);
        }

        /// <summary>True when idle and there is a last action to go back to.</summary>
        public bool CanResume { get { return current == null && State.LastAction != null; } }

        /// <summary>Start the last action again (the idle bar's click). Pauses the queue like any start by hand.</summary>
        public bool ResumeLast(out string reason)
        {
            var a = State.LastAction;
            if (current != null) { reason = "Already busy"; return false; }
            if (a == null) { reason = "Nothing to resume yet"; return false; }
            if (a.Kind == ActionSave.KindCombat && a.Slayer && State.Slayer.Current != null) return StartSlayer(out reason);
            if (a.Kind == ActionSave.KindCombat) return a.DungeonId != null ? StartDungeon(a.DungeonId, out reason) : StartCombat(a.MonsterId, out reason);
            if (a.PenSlot >= 0)
            {
                var animal = PenAnimal(a.PenSlot);
                if (animal == null || animal.Id != a.NodeId) { reason = "That animal is no longer in its pen"; return false; }
                return StartTending(a.PenSlot, (CareKind)Math.Max(0, Math.Min(2, a.Care)), out reason);
            }
            return StartSkill(a.SkillId, a.NodeId, out reason);
        }

        /// <summary>Advance the game by dt seconds. Safe with large dt (exact event ordering).</summary>
        public void Tick(double dt)
        {
            // Divination's surge changes what a draw gives (and may move you to another wisp): run up to each change first.
            while (dt > State.SurgeLeft)
            {
                double first = State.SurgeLeft;
                Run(first);
                TickSurge(first);
                dt -= first;
            }
            Run(dt);
            if (dt > 0) TickSurge(dt);
        }

        void Run(double dt)
        {
            if (dt <= 0) return;
            if (!IsSimulating) State.PlayTimeSeconds += dt;
            foremanJobsValid = false; // foremen's jobs are worked out again once per tick (State may have been edited)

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
                queueCounting = q != null;
                double used;
                try { used = step - action.Tick(step); }
                finally { queueCounting = false; }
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
            TickPens(dt); // Husbandry: needs fall, and the pens are harvested on their clock
            TickExchange(dt);
            TickFavor(dt); // Devotion: favor fades for all of dt
            TickRite(dt); // Devotion: the Altar's Rite runs down

            // After the time has run, so samples and checks see this tick's progress (the last
            // offline chunk's achievements land in the report, not as live toasts).
            State.History.Tick(dt, State, Content, IsSimulating);
            XpRates.Tick(dt);
            sinceAchievementCheck += dt;
            if (sinceAchievementCheck >= 1) { sinceAchievementCheck = 0; CheckAchievements(); CheckDailies(); CheckTutorial(); SlayerCheck(); }
        }

        /// <summary>Safety net: queue steps one tick may run through.</summary>
        const int MaxStepsPerTick = 100000;

        // ---------------- Achievements ----------------

        double sinceAchievementCheck;

        /// <summary>Unlock (and pay for) every achievement whose target is met. Checked once a second of game time.</summary>
        public void CheckAchievements()
        {
            var list = Content.AchievementList;
            // Values many achievements share (total level, best proficiency, kills) are read once per pass; the
            // completion log is memoized (Completion.Of). Paying rewards changes none of them.
            Achievements.BeginPass(State);
            try
            {
                for (int i = 0; i < list.Count; i++)
                {
                    var a = list[i];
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
            finally { Achievements.EndPass(); }
        }

        // ---------------- Daily tasks ----------------

        /// <summary>Roll a new day's tasks if the date changed, and announce tasks that just finished.</summary>
        public void CheckDailies()
        {
            long paid;
            if (Dailies.Roll(this, Now(), out paid) && DailyRolled != null) DailyRolled(paid);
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
            queueCounting = State.QueueActive != null;
            try { current.ActiveClick(); }
            finally { queueCounting = false; }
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
            if (a.Kind == ActionSave.KindSkill && a.PenSlot >= 0)
            {
                // Husbandry tending: carry on with the same animal while it's still there to tend.
                var animal = PenAnimal(a.PenSlot);
                var care = (CareKind)Math.Max(0, Math.Min(2, a.Care));
                if (animal != null && animal.Id == a.NodeId && (CanTend(a.PenSlot, care) == null || NextTendCare(a.PenSlot, care) >= 0))
                    current = new SkillAction(this, PenSkill, animal, a.Timer, a.PenSlot, CanTend(a.PenSlot, care) == null ? care : (CareKind)NextTendCare(a.PenSlot, care));
                else State.CurrentAction = null;
            }
            else if (a.Kind == ActionSave.KindSkill && CanStartSkill(a.SkillId, a.NodeId) == null)
            {
                var skill = Content.Skill(a.SkillId);
                var sa = new SkillAction(this, skill, skill.Node(a.NodeId), a.Timer);
                sa.RestoreCrew(a.CrewTimers);
                sa.RestoreStay(a.Stayed);
                current = sa;
            }
            else
            {
                var m = a.Kind == ActionSave.KindCombat ? Content.Monster(a.MonsterId) : null;
                var d = Content.Dungeon(a.DungeonId);
                if (a.Kind == ActionSave.KindCombat && a.DungeonId != null)
                {
                    // A dungeon run goes on where it was; if the run changed since, from its first fight.
                    bool same = d != null && m != null && (a.Fight == -1 ? a.RespawnTimer > 0 : a.Fight >= 0 && a.Fight <= d.Fights.Count && d.MonsterAt(a.Fight) == m.Id);
                    if (d == null || !Dungeons.IsOpen(State, d)) State.CurrentAction = null;
                    else if (same) current = new CombatAction(this, m, a.Timer, a.MonsterHp, a.MonsterTimer, a.RespawnTimer, d, a.Fight, a.Slayer, a.Spill);
                    else current = new CombatAction(this, Content.Monster(d.MonsterAt(0)), a.Timer, -1, -1, 0, d, 0, a.Slayer);
                }
                else if (m != null && (!Content.IsQuestBoss(m) || Quests.BossQuest(Content, State, m) != null))
                    current = new CombatAction(this, m, a.Timer, a.MonsterHp, a.MonsterTimer, a.RespawnTimer, null, 0, a.Slayer, a.Spill, a.Giant);
                else State.CurrentAction = null; // content changed or materials gone: go idle
            }
        }

        // ---------------- Rewards (used by actions) ----------------

        /// <summary>1 + the skill pet's XP bonus when the player owns it, else 1.</summary>
        public double PetXpMultiplier(string skillId)
        {
            var pet = Content.PetForSkill(skillId);
            PetRecord rec;
            double m = pet != null && State.Pets.TryGetValue(pet.Id, out rec) ? 1 + PetTraining.Bonus(pet, rec) : 1;
            // The Lantern Shade (the Reaper's Hall): every combat style's XP too.
            if (CombatStyle.IsStyle(skillId))
                foreach (var p in Content.PetList) if (p.AllCombat && State.Pets.TryGetValue(p.Id, out rec)) m += PetTraining.Bonus(p, rec);
            return m;
        }

        /// <summary>Recent XP per hour per skill (not saved): the skill page's time to the next level.</summary>
        public readonly XpRate XpRates = new XpRate();

        public void AddXp(string skillId, double amount) { AddXp(skillId, amount, XpCharges.Both); }

        /// <summary>XP with only the totem and potion bonuses whose charge the caller spends (<paramref name="charges"/>):
        /// a pen harvest, the Altar or a point of interest uses none, so it gets neither.</summary>
        public void AddXp(string skillId, double amount, XpCharges charges)
        {
            if (amount <= 0) return;
            amount *= PetXpMultiplier(skillId);
            // Each bonus counts the extra XP it gave (outfit, pendant, totem), in that order.
            amount = XpBonus(amount, Outfits.Bonus(Content, State, skillId), Stat.OutfitXp);
            amount = XpBonus(amount, Jewellery.Bonus(Content, State, skillId, JewelKind.Xp), Stat.JewelleryXp);
            if ((charges & XpCharges.Totem) != 0) amount = XpBonus(amount, Totems.Bonus(Content, State, skillId), Stat.TotemXp);
            amount = XpBonus(amount, Proficiency.SkillBonus(Proficiency.UnlocksFor(skillId), SkillProficiency(skillId), SkillUnlockKind.Xp), Stat.ProficiencyXp);
            if ((charges & XpCharges.Potion) != 0) amount = XpBonus(amount, Potions.SkillBonus(Content, State, skillId, PotionEffect.Xp), Stat.PotionXp);
            amount = XpBonus(amount, ReaperHall.HungerBonus(Content, State, skillId), Stat.HungerXp);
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
            if (after <= before) return;
            InvalidateStats();
            if (LevelUp != null) LevelUp(skillId, after);
        }

        /// <summary>XP after one bonus: counts the extra under <paramref name="stat"/>.</summary>
        double XpBonus(double amount, double bonus, string stat)
        {
            if (bonus <= 0) return amount;
            State.Stats.Add(stat, amount * bonus);
            return amount * (1 + bonus);
        }

        public void AddProficiencyXp(string skillId, string nodeId, double amount)
        {
            if (amount <= 0) return;
            var s = State.Skill(skillId);
            int before = s.ProficiencyLevel(nodeId);
            var def = Content.Skill(skillId);
            var node = def != null ? def.Node(nodeId) : null;
            // The skill's percent moves with XP, not only on a level-up: while this node is short of its share, a new
            // percent may reach an unlock (cached speed and bonuses must see it).
            bool counting = node != null && Proficiency.CountsForSkill(node) && Proficiency.NodeShareFilled(def, s, node) < 1;
            int pct = counting ? SkillProficiency(skillId) : 0;
            s.ProficiencyXp[nodeId] = s.GetProficiencyXp(nodeId) + amount;
            if (counting && Proficiency.SkillPercent(def, s) != pct) InvalidateStats();
            int after = s.ProficiencyLevel(nodeId);
            if (after <= before) return;
            InvalidateStats();
            if (ProficiencyLevelUp != null) ProficiencyLevelUp(skillId, nodeId, after);
        }

        /// <summary>Roll a drop list into the bank. multiplier doubles counts on a proficiency proc.</summary>
        public void RollDrops(IList<Drop> drops, int multiplier, List<ItemStack> gained)
        {
            RollDrops(drops, multiplier, gained, Rng);
        }

        void RollDrops(IList<Drop> drops, int multiplier, List<ItemStack> gained, IRng rng)
        {
            for (int i = 0; i < drops.Count; i++) RollDrop(drops[i], multiplier, gained, rng);
        }

        /// <summary>Roll one drop into the bank (as one entry of <see cref="RollDrops(IList{Drop}, int, List{ItemStack})"/>, same rolls).</summary>
        void RollDrop(Drop d, int multiplier, List<ItemStack> gained, IRng rng)
        {
            if (d.OneOf == null && d.ItemId != null && d.ItemId.StartsWith(Home.RibbonPrefix))
            {
                // A ribbon: its own stream, and no roll once you own it.
                if (OwnedCount(d.ItemId) > 0) return;
                rng = RibbonRng;
            }
            if (d.Chance < 1 && rng.NextDouble() >= d.Chance) return;
            long n = (long)rng.Range(d.Min, d.Max) * multiplier;
            if (n <= 0) return;
            string id = d.OneOf != null ? d.OneOf[rng.Range(0, d.OneOf.Length - 1)] : d.ItemId;
            n = Math.Min(n, Tutorial.Room(Content, State, id)); // the tutorial: only what the step needs
            if (n <= 0) return;
            GainItem(id, n);
            if (gained != null) gained.Add(new ItemStack(id, n));
        }

        /// <summary>A sure drop of <paramref name="count"/> (a proc's bird nest, junk, coins): what rolling a one-drop
        /// list of it did, without building the list.</summary>
        internal void GainDrop(string itemId, int count, List<ItemStack> gained, IRng rng)
        {
            RollDrop(new Drop(itemId, count, count), 1, gained, rng);
        }

        /// <summary>
        /// Foraging: a pick may turn up junk instead of the plant (the chance fades out with proficiency: no roll once gone).
        /// True if it did; the junk is then in the bank and <paramref name="gained"/>.
        /// </summary>
        internal bool RollJunk(NodeDef node, int proficiency, bool noJunk, List<ItemStack> gained, IRng rng)
        {
            var forage = node.Forage;
            if (forage == null || forage.Clean(proficiency) >= 1 || noJunk) return false;
            if (rng.NextDouble() >= forage.Junk(proficiency)) return false;
            GainDrop(forage.JunkItemId, 1, gained, rng);
            return true;
        }

        /// <summary>
        /// Cooking: the dish may burn (Burning.cs): Burnt Food in the bank and <paramref name="gained"/> instead. True if it did.
        /// </summary>
        internal bool RollBurn(NodeDef node, List<ItemStack> gained, IRng rng)
        {
            var forced = Tutorial.ForcedBurn(Content, State, node); // the tutorial: the first shrimp burns, the rest don't
            if (forced.HasValue && !forced.Value) return false;
            double chance = forced.HasValue ? 1 : Burning.Chance(Content, State, node);
            if (chance <= 0 || (!forced.HasValue && rng.NextDouble() >= chance)) return false;
            GainDrop(Burning.ItemId, 1, gained, rng);
            return true;
        }

        /// <summary>Count one completed action of a node: actions, the node's actions, a double, junk.</summary>
        internal void CountAction(NodeDef node, bool doubled, bool junk)
        {
            var stats = State.Stats;
            stats.Add(Stat.SkillActions(node.SkillId), 1);
            stats.Add(Stat.NodeActions(node.Id), 1);
            if (doubled) stats.Add(Stat.SkillDoubles(node.SkillId), 1);
            if (junk) stats.Add(Stat.SkillJunk(node.SkillId), 1);
        }

        /// <summary>
        /// The rare finds after one action or attack of <paramref name="seconds"/>: the skill's pet, then
        /// <paramref name="alsoSkillId"/>'s pet if given (the Questing pet on quest work, Hitpoints' in a fight), then a
        /// wish orb.
        /// </summary>
        internal void RollFinds(string skillId, string alsoSkillId, double seconds)
        {
            RollPet(skillId, seconds);
            if (alsoSkillId != null) RollPet(alsoSkillId, seconds);
            RollWishOrb(seconds);
        }

        // ---------------- Dev tools ----------------

        /// <summary>Dev tool: open every fighting area.</summary>
        public void DevOpenAllAreas()
        {
            foreach (var a in Content.AreaList)
                if (State.Areas.Add(a.Id) && AreaOpened != null) AreaOpened(a);
            SlayerCheck();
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
            InvalidateStats();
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

        /// <summary>
        /// Dev tool: give or take a pet, as if found (no event, not counted in the PetsFound statistic). Returns
        /// false for an unknown pet or when it is already in the wanted state.
        /// </summary>
        public bool DevSetPet(string petId, bool owned)
        {
            if (Content.Pet(petId) == null || State.Pets.ContainsKey(petId) == owned) return false;
            if (owned) State.Pets[petId] = new PetRecord { FoundUtc = Now() };
            else State.Pets.Remove(petId);
            InvalidateStats();
            return true;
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
            InvalidateStats();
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
            if (State.PlayerHp > PlayerHealth.Max(Content, State)) State.PlayerHp = PlayerHealth.Max(Content, State); // Hitpoints level or Thick Hide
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
            if (def != null && def.Unique) count = Math.Min(count, 1 - OwnedCount(itemId)); // one at most (worn or held counts)
            if (count <= 0) return;
            var q = queueCounting ? State.QueueActive : null;
            long ownedBefore = q != null && q.Limit == QueueLimit.Found && q.OnlyNew ? OwnedCount(itemId) : 0;
            State.Bank.Add(itemId, count);
            if (q != null) QueueGained(itemId, count, ownedBefore);
            State.Stats.Add(Stat.ItemGained(itemId), count);
            RaiseItemGained(itemId, count);
        }

        /// <summary>
        /// Roll for the skill's pet after one action/attack of actionSeconds. Returns the pet if found.
        /// Never drops a pet that is already owned.
        /// </summary>
        public PetDef RollPet(string skillId, double actionSeconds) { return RollPet(skillId, actionSeconds, Rng); }

        PetDef RollPet(string skillId, double actionSeconds, IRng rng)
        {
            var pet = Content.PetForSkill(skillId);
            if (pet == null || State.Pets.ContainsKey(pet.Id)) return null;
            if (rng.NextDouble() >= PetChance.PerAction(actionSeconds)) return null;
            State.Pets[pet.Id] = new PetRecord
            {
                FoundUtc = Now(),
                SkillSeconds = State.Stats.Get(Stat.SkillSeconds(skillId)),
                SkillActions = (long)State.Stats.Get(Stat.SkillActions(skillId)),
                FoundOffline = IsSimulating,
            };
            State.Stats.Add(Stat.PetsFound, 1);
            InvalidateStats();
            if (PetFound != null) PetFound(pet);
            return pet;
        }

        /// <summary>
        /// Roll for a wish orb after one action/attack of actionSeconds (same time-based odds as pets, so fast actions
        /// aren't favoured). Gives a random orb you don't hold; null when none drops or you hold all seven.
        /// </summary>
        public ItemDef RollWishOrb(double actionSeconds)
        {
            var orbs = Content.WishOrbList;
            int missing = 0;
            for (int i = 0; i < orbs.Count; i++) if (State.Bank.Count(orbs[i].Id) == 0) missing++;
            if (missing == 0) return null;
            if (Rng.NextDouble() >= WishOrbChance(actionSeconds)) return null;
            // The k-th orb you don't hold, in list order (no list built: this runs every action).
            int k = Rng.Range(0, missing - 1);
            ItemDef orb = null;
            for (int i = 0; i < orbs.Count; i++)
                if (State.Bank.Count(orbs[i].Id) == 0 && k-- == 0) { orb = orbs[i]; break; }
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
            if (!info.Failed && current is SkillAction && Tutorial.Active(State)) TutorialNodeWorked(((SkillAction)current).Node);
            var q = State.QueueActive;
            CountForQueue(q != null && !q.IsCombat && q.SkillId == info.SkillId && q.NodeId == info.NodeId);
        }
        internal void RaiseFoodEaten(ItemDef food) { if (FoodEaten != null) FoodEaten(food); }
        internal void RaiseHit(CombatHitInfo info) { if (CombatHit != null) CombatHit(info); }
        internal void RaiseKilled(string monsterId)
        {
            if (MonsterKilled != null) MonsterKilled(monsterId);
            QuestBossKilled(monsterId);
            var opened = Areas.RefreshOpened(Content, State);
            if (opened != null) { SlayerCheck(); foreach (var a in opened) if (AreaOpened != null) AreaOpened(a); }
            var q = State.QueueActive;
            CountForQueue(q != null && q.IsCombat && q.DungeonId == null && q.MonsterId == monsterId);
        }
    }

    /// <summary>Which charged XP bonuses a gain gets: only those whose totem charge or potion dose it spends.</summary>
    [System.Flags]
    public enum XpCharges { None = 0, Totem = 1, Potion = 2, Both = 3 }
}
