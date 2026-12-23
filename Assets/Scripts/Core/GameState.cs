using System;
using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>What the player was doing when saved, so it resumes (and runs offline) on load.</summary>
    public sealed class ActionSave
    {
        public const string KindSkill = "skill";
        public const string KindCombat = "combat";

        public string Kind;
        public string SkillId;
        public string NodeId;
        public string MonsterId;
        /// <summary>Skill: seconds into the current action. Combat: seconds until the player's next attack.</summary>
        public double Timer;
        /// <summary>Combat only: monster HP left (-1 = fresh spawn).</summary>
        public double MonsterHp = -1;
        /// <summary>Combat only: seconds until the monster's next swing (-1 = a full swing, as in saves before it was kept).</summary>
        public double MonsterTimer = -1;
        /// <summary>Combat only: seconds until the monster respawns (0 = alive).</summary>
        public double RespawnTimer;
        /// <summary>Combat only: the Storm Philter's leftover damage (CombatAction.spill).</summary>
        public int Spill;
        /// <summary>The monster is a giant (Divination's Ill Omen).</summary>
        public bool Giant;
        /// <summary>Combat only: the dungeon this fight is part of (null: none), which fight of the run it is (-1 = between
        /// two runs), and whether the Slayer page started it (the fight then follows the posters).</summary>
        public string DungeonId;
        public int Fight;
        public bool Slayer;
        /// <summary>Husbandry tending (a skill action on an animal): the pen slot (-1 = not tending) and the care (CareKind).</summary>
        public int PenSlot = -1;
        public int Care;
        /// <summary>Skill only: seconds into each worker's own swing (hired, then temp), below zero while stunned. Null = none.</summary>
        public List<double> CrewTimers;
        /// <summary>Skill only: seconds of this unbroken stretch at a node that settles (Settling.cs).</summary>
        public double Stayed;

        /// <summary>What to go back to when it's resumed: the action without its timers.</summary>
        public ActionSave Again()
        {
            return new ActionSave { Kind = Kind, SkillId = SkillId, NodeId = NodeId, MonsterId = MonsterId, PenSlot = PenSlot, Care = Care, DungeonId = DungeonId, Slayer = Slayer };
        }
    }

    /// <summary>A skill's foreman: the node they work and how far into the current trip (Game.Foreman.cs).</summary>
    public sealed class ForemanState
    {
        public string NodeId;
        /// <summary>Seconds into the current trip.</summary>
        public double Timer;
    }

    /// <summary>
    /// Everything saved for one profile. Plain data: rules live in <see cref="Game"/>.
    /// Add new fields here and in <see cref="Save.SaveSerializer"/> (with a migration if needed).
    /// </summary>
    public sealed class GameState
    {
        public string ProfileId;
        public string ProfileName;
        public DateTime CreatedUtc;
        public DateTime LastSavedUtc;
        /// <summary>Latest wall-clock time any save has seen. Offline time counts from here, so turning the
        /// clock forward and back again can't be repeated for another 24 hours.</summary>
        public DateTime ClockHighUtc;
        /// <summary>Latest time the Exchange has shown prices for; it never goes back (see <see cref="Game.MarketNow"/>).</summary>
        public DateTime MarketUtc;
        /// <summary>Offline seconds still owed after the clock went back (see <see cref="OfflineProgress.Claim"/>).</summary>
        public double ClockDebtSeconds;
        /// <summary>Goes up by one every time the profile is written. A save that finds a higher number on disk was
        /// overtaken by another copy of the game (a second window) and refuses to overwrite it.</summary>
        public long SaveSerial;
        /// <summary>When the player last copied or downloaded this profile as a save code (MinValue: never).
        /// Drives the backup reminder (<see cref="Save.Backups.ShouldRemind"/>).</summary>
        public DateTime LastExportUtc;
        public double PlayTimeSeconds;

        public readonly Bank Bank = new Bank();
        public readonly Dictionary<string, SkillState> Skills = new Dictionary<string, SkillState>();
        /// <summary>Lifetime counters (statistics log; also drives the completion log).</summary>
        public readonly Statistics Stats = new Statistics();
        /// <summary>Completion.Of's last answer for this state (not saved).</summary>
        internal Completion.Memo CompletionMemo;
        /// <summary>Pets found, by pet id.</summary>
        public readonly Dictionary<string, PetRecord> Pets = new Dictionary<string, PetRecord>();
        /// <summary>Shop upgrades owned: id -> level (1 for one-off upgrades).</summary>
        public readonly Dictionary<string, int> Upgrades = new Dictionary<string, int>();
        /// <summary>Interface cosmetics unlocked and equipped.</summary>
        public readonly CosmeticState Cosmetics = new CosmeticState();
        /// <summary>The character customizer's colours (Appearance → Character).</summary>
        public readonly CharacterLook Look = new CharacterLook();
        /// <summary>Skills whose mastery outfit was announced (<see cref="MasteryOutfits.Unseen"/>).</summary>
        public readonly HashSet<string> MasterySeen = new HashSet<string>();

        public int UpgradeLevel(string upgradeId)
        {
            int l;
            return upgradeId != null && Upgrades.TryGetValue(upgradeId, out l) ? l : 0;
        }

        public long Coins { get { return Bank.Count(ItemIds.Coins); } }

        /// <summary>Action queue: steps waiting to run, and the step running now (null = queue paused/idle).</summary>
        public readonly List<QueueEntry> Queue = new List<QueueEntry>();
        public QueueEntry QueueActive;
        /// <summary>This run of the queue (since it last started from a stop): steps finished and the seconds they took.
        /// For the sidebar's "step 3/5" and progress fill.</summary>
        public int QueueRunDone;
        public double QueueRunSeconds;
        /// <summary>Queue hours bought with coins, on top of <see cref="GameRules.QueueBaseHours"/>.</summary>
        public int QueueHoursBought;

        /// <summary>Recipes with a material choice (NodeDef.Materials): node id -> the material picked. No entry = first option.</summary>
        public readonly Dictionary<string, string> NodeMaterials = new Dictionary<string, string>();

        /// <summary>Hunter: beasts whose bait the player ticked (node ids; Bait.cs). None to start with.</summary>
        public readonly HashSet<string> BaitOn = new HashSet<string>();
        /// <summary>Hunter: catches left on the bait in each beast's trap. No entry = none set out.</summary>
        public readonly Dictionary<string, int> BaitLeft = new Dictionary<string, int>();

        /// <summary>Divination: readings done towards each omen not yet charged (node ids; Omens.cs).</summary>
        public readonly Dictionary<string, int> OmenReadings = new Dictionary<string, int>();
        /// <summary>Divination: charged omens and the uses each has left. No entry = not charged.</summary>
        public readonly Dictionary<string, int> OmenLeft = new Dictionary<string, int>();
        /// <summary>Divination: charged omens the player holds back.</summary>
        public readonly HashSet<string> OmensHeld = new HashSet<string>();
        /// <summary>Divination: the energy that surges now, and the seconds until the next one does (<see cref="Surge"/>).</summary>
        public string SurgeEnergy = Surge.Vital;
        public double SurgeLeft = GameRules.SurgeSeconds;
        /// <summary>Divination: move to the surging energy's best wisp at each change. Off to start with.</summary>
        public bool FollowSurge;

        /// <summary>Devotion: favor per god (0..Devotion.MaxFavor). No entry = none.</summary>
        public readonly Dictionary<string, double> Favor = new Dictionary<string, double>();
        /// <summary>Devotion: the god the pyres burn for (one at a time). Null = none chosen yet.</summary>
        public string Patron;
        /// <summary>Devotion: god id -> the offering picked for them. No entry = the best one the bank holds.</summary>
        public readonly Dictionary<string, string> Offerings = new Dictionary<string, string>();
        /// <summary>Devotion: the censer (Incense.cs): the incense picked, burns left on the lit stick, Auto-light.</summary>
        public readonly CenserState Censer = new CenserState();
        /// <summary>Devotion: the god a Rite runs for (from the Altar), and seconds left. Null / 0 = none.</summary>
        public string RiteGod;
        public double RiteSeconds;

        /// <summary>Cartography (Cartography.cs): map tiles charted (town is always charted and isn't stored).</summary>
        public readonly HashSet<int> MapCharted = new HashSet<int>();
        /// <summary>Sailing: sea tiles charted (Cartography.SeaTerrain); kept apart from the land count.</summary>
        public readonly HashSet<int> SeaCharted = new HashSet<int>();
        /// <summary>Cartography: surveys done on tiles not yet charted, by tile.</summary>
        public readonly Dictionary<int, int> MapSurveys = new Dictionary<int, int>();
        /// <summary>Cartography: the tile each survey node was told to work (node id -> tile). No entry = nearest in reach.</summary>
        public readonly Dictionary<string, int> SurveyTargets = new Dictionary<string, int>();
        /// <summary>Cartography: after charting a tile, go on to the next one of that terrain (else the survey stops).</summary>
        public bool MapAutoExplore;
        /// <summary>Cartography: tiles the player queued, worked in order (Game.MapQueue.cs); done ones drop off.</summary>
        public readonly List<int> MapQueue = new List<int>();
        /// <summary>Cartography: points of interest explored (PoiDef ids).</summary>
        public readonly HashSet<string> PoisExplored = new HashSet<string>();
        /// <summary>Hidden nodes (NodeDef.HiddenTile) this save opened before they were hidden, when charting enough of their
        /// land did it (save v29): they stay open. Finds since are read off <see cref="MapCharted"/> (Cartography.Known).</summary>
        public readonly HashSet<string> HiddenKept = new HashSet<string>();
        /// <summary>Cartography: surveys done on points of interest not yet explored, by id.</summary>
        public readonly Dictionary<string, int> PoiProgress = new Dictionary<string, int>();

        /// <summary>Bank items the player locked: never sold (protects them from Sell all).</summary>
        public readonly HashSet<string> LockedItems = new HashSet<string>();
        /// <summary>Items already looked at in the shop's Sell tab; any other sellable bank item shows as new there.</summary>
        public readonly HashSet<string> SellSeen = new HashSet<string>();
        /// <summary>Items already looked at in the bank; any other item in it shows as new there.</summary>
        public readonly HashSet<string> BankSeen = new HashSet<string>();
        /// <summary>The player's own bank tabs, in order (Game.AddBankTab and friends).</summary>
        public readonly List<BankTab> BankTabs = new List<BankTab>();
        /// <summary>Slot order of the items in no custom tab (placeholders included). Game.NormalizeBank keeps it whole.</summary>
        public readonly List<string> BankOrder = new List<string>();
        /// <summary>Items whose slot stays as a ghost when they run out, so they come back in the same place
        /// (toggled per item in the bank's item card).</summary>
        public readonly HashSet<string> BankPlaceholderItems = new HashSet<string>();

        /// <summary>Unlocked achievements: id -> when.</summary>
        public readonly Dictionary<string, DateTime> Achievements = new Dictionary<string, DateTime>();
        /// <summary>Today's daily tasks (Dailies.cs).</summary>
        public readonly DailyState Daily = new DailyState();
        /// <summary>The tutorial's progress and the tips already shown (Tutorial.cs). Finished unless Tutorial.Begin ran.</summary>
        public readonly TutorialState Tutorial = new TutorialState();
        /// <summary>Which phone notifications this profile wants (Notifications.cs). Not asked yet on a new profile.</summary>
        public readonly NotifyPrefs Notify = new NotifyPrefs();
        /// <summary>Samples for the stats graphs (History.cs).</summary>
        public readonly History History = new History();

        /// <summary>Quests started or done, by quest id (Quests.cs).</summary>
        public readonly Dictionary<string, QuestProgress> Quests = new Dictionary<string, QuestProgress>();

        /// <summary>Null when idle.</summary>
        public ActionSave CurrentAction;
        /// <summary>The last action started (what, not how far in), so the idle bar can resume it. Null = none yet.</summary>
        public ActionSave LastAction;

        /// <summary>Food auto-eaten in combat; null = none.</summary>
        public string FoodItemId;
        /// <summary>Spell the Sorcery style casts (<see cref="Spells"/>); null for none.</summary>
        public string SpellId;
        /// <summary>Arrow the player picked for the bow (<see cref="Arrows.Picked"/>); null: always the best one held.</summary>
        public string ArrowId;
        /// <summary>The player switched scouting reports off: kills keep them in the bank (Combat panel toggle).</summary>
        public bool ScoutingReportsOff;
        /// <summary>Stance picked per combat style (Stances.cs): style skill id → stance id. Missing = plain attacks.</summary>
        public readonly Dictionary<string, string> Stances = new Dictionary<string, string>();
        /// <summary>Current HP; negative = full.</summary>
        public double PlayerHp = -1;
        /// <summary>What the Reaper waits for, holds, or marked you with (Reaper.cs).</summary>
        public readonly ReaperState Reaper = new ReaperState();
        /// <summary>The Reaper's Hall: souls, boons held, relics bought (ReaperHall.cs).</summary>
        public readonly SoulState Hall = new SoulState();
        /// <summary>Slayer's posters, points and what they bought (Slayer.cs).</summary>
        public readonly SlayerState Slayer = new SlayerState();
        /// <summary>The Trading Post: what was bought from its stalls today (TradingPost.cs).</summary>
        public readonly TradeState Trade = new TradeState();
        /// <summary>Arcana's well stores (Wells.cs): store id ("water") -> amount held. No entry = empty.</summary>
        public readonly Dictionary<string, double> Wells = new Dictionary<string, double>();
        /// <summary>The house: furniture placed in each room and ribbons hung (Home.cs).</summary>
        public readonly HomeState Home = new HomeState();
        /// <summary>Home decor bought with coins and where it's used (Decor.cs).</summary>
        public readonly DecorState HomeDecor = new DecorState();
        /// <summary>Repairs done to the Abandoned Shack (0..Shack.RepairCount; Shack.cs).</summary>
        public int ShackRepairs;
        /// <summary>Current Stature (thieving's composure bar, <see cref="PlayerStature"/>); negative = full.</summary>
        public double PlayerStature = -1;
        /// <summary>Each hired or temp thieving worker's own hidden Stature, by crew slot (0 = the first worker); a
        /// missing or negative entry = full. See <see cref="Lemrov.PlayerStature.HurtWorker"/>.</summary>
        public List<double> WorkerStature = new List<double>();
        /// <summary>Tea auto-drunk while thieving; null = none.</summary>
        public string TeaItemId;
        /// <summary>The tea button's hint (arrow and highlight, once you've been caught thieving) was clicked: it never shows again.</summary>
        public bool TeaHintDone;
        /// <summary>The potion belt (Potions.cs): one combat and one skilling slot. Missing = empty.</summary>
        public readonly Dictionary<PotionKind, PotionSlot> Potions = new Dictionary<PotionKind, PotionSlot>();
        /// <summary>Gear worn, by slot. Worn items are out of the bank (they can't be sold) until taken off.</summary>
        public readonly Dictionary<EquipSlot, string> Equipment = new Dictionary<EquipSlot, string>();
        /// <summary>Saved gear per skill (and one for combat), each with its loadouts (GearSets.cs). Missing = not used yet.</summary>
        public readonly Dictionary<string, GearSet> GearSets = new Dictionary<string, GearSet>();
        /// <summary>The set worn now (a GearSets key). Its active loadout matches <see cref="Equipment"/>.</summary>
        public string GearSetWorn;
        /// <summary>The set last opened or equipped into (<see cref="Game.LastGearSet"/>): the Gear window opens on it.</summary>
        public string GearSetLast;
        /// <summary>The combat style picked on the Combat panel: fights wear its gear set (<see cref="GearSets.CombatKey"/>). Null = Melee.</summary>
        public string CombatStyle;
        /// <summary>Skill tree ranks bought, by talent id (Talents.cs).</summary>
        public readonly Dictionary<string, int> Talents = new Dictionary<string, int>();
        /// <summary>Proficiency XP per combat style (Abilities.cs): style skill id → XP.</summary>
        public readonly Dictionary<string, double> StyleProficiency = new Dictionary<string, double>();
        /// <summary>Switched-on abilities per combat style, in rotation order: style skill id → ability ids.</summary>
        public readonly Dictionary<string, List<string>> Rotation = new Dictionary<string, List<string>>();
        /// <summary>Stacks behind totems worn in the gear pockets (Totems.cs): count and charges, by pocket slot.</summary>
        public readonly Dictionary<EquipSlot, TotemStack> TotemStacks = new Dictionary<EquipSlot, TotemStack>();
        /// <summary>Fighting areas opened (Areas.cs). Never close.</summary>
        public readonly HashSet<string> Areas = new HashSet<string>();
        /// <summary>Farming's plots (Game.Farm.cs), <see cref="GameRules.FarmPlotCount"/> of them in field order.</summary>
        public readonly FarmPlot[] FarmPlots = FarmPlot.NewField();
        /// <summary>Farming: use one compost on each planting while you have any (Composting.cs). On by default.</summary>
        public bool AutoCompost = true;
        /// <summary>Husbandry's pen slots (Game.Pens.cs), <see cref="GameRules.PenSlotCount"/> of them in pen order.</summary>
        public readonly PenSlot[] Pens = PenSlot.NewPens();
        /// <summary>The needs of animals taken out of a pen, by stock item, oldest first: the next one put in gets the last.</summary>
        public readonly StockedAnimals Stocked;
        /// <summary>Husbandry: seconds since the pens were last harvested (0..GameRules.PenHarvestSeconds).</summary>
        public double PenClock;
        /// <summary>Husbandry: how far the breeding pen's pair is to its next baby (0..1, moved at each harvest). Starts over
        /// when a parent is taken out.</summary>
        public double BreedProgress;
        /// <summary>Overtime paid for, by skill id: seconds left (Game.BuyOvertime).</summary>
        public readonly Dictionary<string, double> Overtime = new Dictionary<string, double>();
        /// <summary>Temp worker time paid for, by skill id: seconds left (Game.BuyTempWorker).</summary>
        public readonly Dictionary<string, double> TempWorkers = new Dictionary<string, double>();
        /// <summary>Coins the temp worker time left is worth (what was paid for it), by skill id: refunded on the first hire.</summary>
        public readonly Dictionary<string, double> TempWorkersPaid = new Dictionary<string, double>();

        /// <summary>Rank claimed in skills with a career (Ranks.cs), by skill id. Missing = 0, the first rank.</summary>
        public readonly Dictionary<string, int> Ranks = new Dictionary<string, int>();
        /// <summary>Loaded from a save made before careers (v8 and older): Game seeds the ranks once (Ranks.SeedOldSave). Not saved.</summary>
        public bool SeedRanks;

        /// <summary>Foremen given a node, by skill id (Game.AssignForeman). Owning one is the "_foreman" upgrade.</summary>
        public readonly Dictionary<string, ForemanState> Foremen = new Dictionary<string, ForemanState>();
        /// <summary>Exchange: your recent trades' pull on each item's price, in units (+ sold, - bought). Fades over time.</summary>
        public readonly Dictionary<string, double> ExchangePressure = new Dictionary<string, double>();
        /// <summary>Exchange: units bought that haven't restocked yet, by item. Refills over time.</summary>
        public readonly Dictionary<string, double> ExchangeTaken = new Dictionary<string, double>();

        public double OvertimeLeft(string skillId)
        {
            double s;
            return skillId != null && Overtime.TryGetValue(skillId, out s) && s > 0 ? s : 0;
        }

        public double TempWorkerLeft(string skillId)
        {
            double s;
            return skillId != null && TempWorkers.TryGetValue(skillId, out s) && s > 0 ? s : 0;
        }

        public SkillState Skill(string skillId)
        {
            SkillState s;
            if (!Skills.TryGetValue(skillId, out s))
            {
                s = new SkillState(skillId);
                Skills[skillId] = s;
            }
            return s;
        }

        public int Level(string skillId) { return Skill(skillId).Level; }

        public int TotalLevel(GameContent content)
        {
            int total = 0;
            foreach (var s in content.SkillList) total += Level(s.Id);
            return total;
        }

        public GameState() { Stocked = new StockedAnimals(Bank); }

        public static GameState CreateNew(string profileId, string name, DateTime nowUtc)
        {
            var s = new GameState
            {
                ProfileId = profileId,
                ProfileName = name,
                CreatedUtc = nowUtc,
                LastSavedUtc = nowUtc,
                ClockHighUtc = nowUtc,
                MarketUtc = nowUtc,
            };
            s.Skill(SkillIds.Hitpoints);
            return s;
        }
    }

    /// <summary>
    /// One farming plot (Game.Farm.cs): the crop (a plot node) last planted in it, kept after a harvest so the plot
    /// can be replanted with it (Plant all, farmhands); whether something is growing; seconds grown.
    /// </summary>
    public sealed class FarmPlot
    {
        public string CropId;
        public bool Planted;
        public double Grown;
        /// <summary>Unlocked (Game.UnlockPlot). The first plot always is.</summary>
        public bool Open;
        /// <summary>Planted with compost: the next harvest gives GameRules.CompostBonus more (then it's used up).</summary>
        public bool Composted;

        public static FarmPlot[] NewField()
        {
            var a = new FarmPlot[GameRules.FarmPlotCount];
            for (int i = 0; i < a.Length; i++) a[i] = new FarmPlot();
            a[0].Open = true;
            return a;
        }
    }

    /// <summary>
    /// One Husbandry pen slot (Game.Pens.cs): the animal (an animal node) living in it, or null, and its needs
    /// (0..100, by <see cref="Need"/>).
    /// </summary>
    public sealed class PenSlot
    {
        public string AnimalId;
        public readonly double[] Needs = new double[3];
        /// <summary>Needs tended to 100: they stay full and add <see cref="GameRules.MaxedBonus"/> produce until the next harvest.</summary>
        public readonly bool[] Maxed = new bool[3];
        /// <summary>Unlocked (Game.UnlockPenSlot). The first slot always is.</summary>
        public bool Open;

        public static PenSlot[] NewPens()
        {
            var a = new PenSlot[GameRules.PenSlotCount];
            for (int i = 0; i < a.Length; i++) a[i] = new PenSlot();
            a[0].Open = true;
            return a;
        }
    }

    /// <summary>One animal's needs while it waits in the bank (they don't fall there), and which are maxed.</summary>
    public sealed class AnimalNeeds
    {
        public readonly double[] Needs = new double[3];
        public readonly bool[] Maxed = new bool[3];
    }

    /// <summary>
    /// The needs animals had when they were taken out of a pen (<see cref="Game.RemoveAnimal"/>). In the bank animals of
    /// a kind are only a count, so the ones with needs kept here are the first to go back in and the last to be sold or
    /// used: more entries than animals left drops the oldest.
    /// </summary>
    public sealed class StockedAnimals
    {
        readonly Bank bank;
        public readonly Dictionary<string, List<AnimalNeeds>> ByItem = new Dictionary<string, List<AnimalNeeds>>();

        public StockedAnimals(Bank bank)
        {
            this.bank = bank;
            bank.Changed += (id, delta) => { if (delta < 0) Trim(id); };
        }

        /// <summary>Remember an animal's needs; call once it is in the bank.</summary>
        public void Keep(string itemId, double[] needs, bool[] maxed)
        {
            var a = new AnimalNeeds();
            for (int k = 0; k < 3; k++) { a.Needs[k] = needs[k]; a.Maxed[k] = maxed[k]; }
            List<AnimalNeeds> list;
            if (!ByItem.TryGetValue(itemId, out list)) ByItem[itemId] = list = new List<AnimalNeeds>();
            list.Add(a);
            Trim(itemId);
        }

        /// <summary>The needs of the animal that goes into a pen next, forgotten here; null for one that never lived in a
        /// pen. Call before it leaves the bank.</summary>
        public AnimalNeeds TakeOut(string itemId)
        {
            List<AnimalNeeds> list;
            if (!ByItem.TryGetValue(itemId, out list)) return null;
            var a = list[list.Count - 1];
            list.RemoveAt(list.Count - 1);
            if (list.Count == 0) ByItem.Remove(itemId);
            return a;
        }

        /// <summary>A harvest ends every maxed need, in a pen or not.</summary>
        public void EndMaxed()
        {
            foreach (var list in ByItem.Values)
                foreach (var a in list) for (int k = 0; k < 3; k++) a.Maxed[k] = false;
        }

        void Trim(string itemId)
        {
            List<AnimalNeeds> list;
            if (itemId == null || !ByItem.TryGetValue(itemId, out list)) return;
            long have = bank.Count(itemId);
            while (list.Count > have) list.RemoveAt(0);
            if (list.Count == 0) ByItem.Remove(itemId);
        }
    }

    /// <summary>An animal's needs (PenSlot.Needs), each raised by tending it (Game.StartTending).</summary>
    public enum Need { Fed, Fun, Clean }
}
