namespace Lemrov
{
    /// <summary>Global tuning numbers in one place. Move to a ScriptableObject once balancing starts.</summary>
    public static class GameRules
    {
        /// <summary>
        /// Farming's field (Game.Farm.cs): three tiers of five plots: vegetable beds (from level 1), herb
        /// planters (40), fruit trees (60). A crop grows only in its tier's plots (NodeDef.PlotTier). Plots
        /// open in order within their tier, at a Farming level, for coins; the first bed is open from the start.
        /// </summary>
        public const int FarmTiers = 3, FarmPlotsPerTier = 5, FarmPlotCount = FarmTiers * FarmPlotsPerTier;
        public static readonly int[] FarmPlotLevels = { 1, 5, 12, 20, 25, 40, 43, 47, 52, 58, 60, 65, 72, 80, 90 };
        public static readonly long[] FarmPlotCosts = { 0, 300, 1500, 5000, 12000, 0, 10000, 25000, 50000, 90000, 0, 100000, 200000, 350000, 600000 };
        /// <summary>The tier of a plot.</summary>
        public static int FarmPlotTier(int plot) { return plot / FarmPlotsPerTier; }

        /// <summary>
        /// Husbandry's pens (Game.Pens.cs): three pens of four slots: small (from level 1), medium
        /// (40), large (60). An animal lives only in its pen (NodeDef.PenTier). Slots open in order within
        /// their pen, at a Husbandry level, for coins; the first small slot is open from the start.
        /// </summary>
        /// After them, the breeding pen (<see cref="BreedTier"/>): <see cref="BreedSlots"/> slots for a pair of any kind.
        public const int PenTiers = 3, PenSlotsPerTier = 4, BreedTier = PenTiers, BreedSlots = 2;
        public const int PenSlotCount = PenTiers * PenSlotsPerTier + BreedSlots;
        public static readonly int[] PenSlotLevels = { 1, 5, 12, 20, 40, 44, 50, 56, 60, 66, 74, 82, 30, 30 };
        public static readonly long[] PenSlotCosts = { 0, 500, 2500, 8000, 15000, 30000, 60000, 100000, 120000, 250000, 400000, 650000, 25000, 25000 };
        /// <summary>A slot of the breeding pen.</summary>
        public static bool IsBreedSlot(int slot) { return PenTier(slot) == BreedTier; }
        /// <summary>
        /// The breeding pen: a pair of one kind (an animal and its rare count as one kind) has a baby every
        /// <see cref="BreedHours"/> hours when neglected. Full happiness adds <see cref="BreedHappySpeed"/> to that speed
        /// (times the pair's happiness) and each maxed need of the two <see cref="MaxedBonus"/>: 5 hours happy, 4 with all
        /// six maxed at every harvest. Free: nothing is used up. The baby goes to the bank as stock.
        /// </summary>
        public const double BreedHours = 12, BreedHappySpeed = 1.4;
        /// <summary>The chance a baby is its kind's rare variant: from a plain pair, with one rare parent, with two.</summary>
        public const double RareBirthChance = 0.15, RareBirthOneParent = 0.25, RareBirthTwoParents = 1;
        /// <summary>The pen of a slot; <see cref="BreedTier"/> for the breeding pen.</summary>
        public static int PenTier(int slot) { return slot / PenSlotsPerTier; }
        /// <summary>Seconds between the pens' harvests (every animal gives its produce at once).</summary>
        public const double PenHarvestSeconds = 600;
        /// <summary>Hours a need takes to fall from full to empty, by Need: fed, fun, clean. A pen tended twice a day gives
        /// about two thirds of its produce, once a day over a third (owner, 2026-12-25; before, 4/6/8: a quarter and an eighth).</summary>
        public static readonly double[] NeedEmptyHours = { 12, 18, 24 };
        /// <summary>How much one tending action (play, groom: SkillAction on the animal) raises its need (out of 100).</summary>
        public const double TendAmount = 2;
        /// <summary>How much one feeding (one crop) raises Fed: enough that five plots of its crop can feed a full pen.</summary>
        public const double FeedAmount = 6;
        /// <summary>What one action of this care raises its need by.</summary>
        public static double CareAmount(CareKind care) { return care == CareKind.Feed ? FeedAmount : TendAmount; }
        /// <summary>On a round of the pens, an animal whose needs are all this close to full counts as done (they fall a little while
        /// you go round), though the round still tops it up at the end.</summary>
        public const double RoundTopUp = 10;
        /// <summary>An animal under this happiness (0-100) needs care: a toast, a line in the Welcome back report and a phone notification say so.</summary>
        public const double UnhappyBelow = 50;
        /// <summary>Seconds per tending action before speed boosts, by pen (small, medium, large).</summary>
        public static readonly double[] TendSeconds = { 3, 3.5, 4 };
        /// <summary>Each need tended to 100 is maxed: it stops falling and the animal gives this much more produce, until the next harvest.</summary>
        public const double MaxedBonus = 0.1;
        /// <summary>An animal put in a pen for the first time starts with its needs at this (out of 100).</summary>
        public const double NewAnimalNeed = 75;
        /// <summary>XP one tending action gives, as a share of the animal's harvest XP.</summary>
        public const double TendXpShare = 0.1;

        /// <summary>Most offline time that counts on load (hours).</summary>
        public const double OfflineCapHours = 24;
        /// <summary>Offline time shorter than this is simulated silently with no report.</summary>
        public const double OfflineReportMinSeconds = 60;
        /// <summary>How often the Unity layer autosaves the active profile.</summary>
        public const double AutosaveSeconds = 30;
        /// <summary>A frame longer than this (sleep, hitch, debugger) runs as offline time: capped and reported, no live popups.</summary>
        public const double MaxLiveTickSeconds = 5;
        public const int MaxProfiles = 5;

        // Active play: one click on the current node/monster advances its timer by this share.
        public const double ActiveClickFraction = 0.15;
        /// <summary>...but never more than this many seconds, so long actions can't be tapped through in a few clicks.</summary>
        public const double ActiveClickMaxSeconds = 1;
        /// <summary>Seconds one click skips on a swing of this length (before gloves).</summary>
        public static double ClickPush(double swingSeconds) { return System.Math.Min(swingSeconds * ActiveClickFraction, ActiveClickMaxSeconds); }

        // Combat
        /// <summary>Seconds between Melee attacks (also bare hands) at about level 50. Archery and Sorcery have their own.
        /// The style's level scales it (CombatStyle.AttackSeconds): AttackLevelSlow times as long at level 1, AttackLevelFast at 99.</summary>
        public const double PlayerAttackSeconds = 2.4;
        public const double AttackLevelSlow = 1.25, AttackLevelFast = 2.0 / 2.4;
        /// <summary>No attack, however sped up (stance, talents, boosts, later gear), comes quicker than this.</summary>
        public const double MinAttackSeconds = 1.0;
        /// <summary>Archery: quicker, lighter hits. Sorcery: slow, heavy hits. Damage per second is about the same.</summary>
        public const double RangedAttackSeconds = 2.0;
        public const double RangedDamage = 0.85;
        public const double MagicAttackSeconds = 3.0;
        public const double MagicDamage = 1.25;
        /// <summary>Fighting a monster with the style it is weak to (<see cref="MonsterDef.Weakness"/>): this much more
        /// accuracy and max hit. Other styles are not penalised.</summary>
        public const double WeaknessBonus = 0.15;
        /// <summary>A critical hit (skill trees) deals this much of your max hit.</summary>
        public const double CritDamage = 1.5;
        /// <summary>Levels in a combat style per skill point for its tree.</summary>
        public const int LevelsPerSkillPoint = 3;
        /// <summary>Style proficiency XP per point of damage a landed hit deals (Abilities.cs): a little faster than the style's XP.</summary>
        public const double ProficiencyPerDamage = 0.3;
        /// <summary>Execute is only ready while the enemy is under this share of its HP.</summary>
        public const double ExecuteBelow = 0.25;
        /// <summary>Soul Siphon (AbilityKind.Drain): share of its damage that heals you.</summary>
        public const double DrainShare = 0.5;
        /// <summary>Skill tree attack speed can't cut the attack time by more than this.</summary>
        public const double MaxTalentSpeed = 0.5;
        /// <summary>Most of your shots and casts that can use no ammo (weapon, armour set and skill tree together).</summary>
        public const double MaxFreeAmmo = 0.9;
        /// <summary>A recipe that takes this many of one thing is never a daily Make goal (Dailies).</summary>
        public const int DailyMaxInput = 40;
        public const double MonsterRespawnSeconds = 2.0;
        /// <summary>However quick your boots, the next monster takes this long.</summary>
        public const double MinRespawnSeconds = 0.5;

        // The Reaper (Reaper.cs): comes when you die in combat.
        /// <summary>Buying a piece back from his Keep costs this share of its sell value...</summary>
        public const double ReaperTollShare = 0.25;
        /// <summary>...and never less than this.</summary>
        public const long ReaperTollMin = 10;
        /// <summary>Dying with no gear on: the Reaper's Mark cuts combat XP by this share...</summary>
        public const double ReaperMarkXpCut = 0.5;
        /// <summary>...for this many seconds of fighting (only combat time runs it down).</summary>
        public const double ReaperMarkSeconds = 600;

        // The Trading Post (TradingPost.cs): a stall per skill, opened by a Cartography point of interest.
        /// <summary>A stall asks this many times an item's value. Keep it above 1 + TradeSellBest (plus any coin
        /// blessing), so nothing can be bought and sold back at a profit (test: TradingPostNoProfitLoop).</summary>
        public const double TradeBuyMarkup = 2.0;
        /// <summary>Stalls restock every this many hours (local time, from midnight: 0:00, 4:00, 8:00...), each time with a
        /// new pick of their goods.</summary>
        public const int TradeRotateHours = 4;
        /// <summary>Each restock a stall offers this share of its goods (rounded up)...</summary>
        public const double TradeOfferShare = 1.0 / 3;
        /// <summary>...but at least this many (all of them in a smaller stall).</summary>
        public const int TradeOfferMin = 3;
        /// <summary>A restock's stock of an item: what its node makes in this many minutes at base speed.</summary>
        public const double TradeStockMinutes = 30;
        /// <summary>What a stall adds to the shop's price for its skill's goods from <see cref="TradeGoodLevel"/> in the
        /// skill, and from <see cref="TradeBestLevel"/>.</summary>
        public const double TradeSellGood = 0.25, TradeSellBest = 0.50;
        public const int TradeGoodLevel = 40, TradeBestLevel = 60;

        // Slayer (Slayer.cs)
        /// <summary>Slayer XP per hitpoint of a kill your poster wants.</summary>
        public const double SlayerXpPerHp = 0.2;
        /// <summary>Points a finished monster task and dungeon task pay.</summary>
        public const int SlayerPointsMonster = 10, SlayerPointsDungeon = 15;
        /// <summary>Posters up to pick the next task from.</summary>
        public const int SlayerPosters = 3;
        /// <summary>Tasks come from the toughest this many monsters you can reach, up to this far above your combat level.</summary>
        public const int SlayerPool = 5, SlayerLevelsAbove = 5;
        /// <summary>Slayer level from which posters ask for dungeon runs too.</summary>
        public const int SlayerDungeonLevel = 20;
        /// <summary>A task's size varies by this share either way.</summary>
        public const double SlayerAmountSpread = 0.2;
        /// <summary>Prices in points: fresh posters, tearing one down for good (at most <see cref="SlayerTornMax"/>), the
        /// charm and the outfit.</summary>
        public const int SlayerRerollPoints = 5, SlayerTearPoints = 40, SlayerCharmPoints = 150, SlayerOutfitPoints = 400;
        public const int SlayerTornMax = 3;
        /// <summary>How often a poster says why its target is wanted (<see cref="SlayerReasons"/>), and how often that is a line
        /// that fits any monster.</summary>
        public const double SlayerReasonChance = 0.5, SlayerReasonAny = 0.25;
        /// <summary>Slayer's Charm: extra damage to what your poster wants.</summary>
        public const double SlayerCharmDamage = 0.10;

        // The Reaper's Hall (ReaperHall.cs): his souls store, opened by the quest Beyond the Tear.
        /// <summary>Mark for Death: how many kills a mark lasts, and how much likelier its rare drops are.</summary>
        public const int HallMarkKills = 100;
        public const double HallMarkDropFactor = 2;
        /// <summary>A drop counts as rare for the mark below this chance.</summary>
        public const double HallRareBelow = 0.05;
        /// <summary>Reaper's Hunger: combat XP bonus and how many seconds of fighting it lasts.</summary>
        public const double HallHungerXp = 0.10;
        public const double HallHungerSeconds = 3600;
        /// <summary>Borrowed Time: most charges held at once.</summary>
        public const int HallBorrowedMax = 3;
        /// <summary>Coins one soul sells for (a poor rate).</summary>
        public const long HallSoulSellCoins = 40;
        /// <summary>Armour soaks part of every hit: gear defence D cuts a monster's damage by D / (D + this x its combat
        /// level), so the same armour blocks less against stronger monsters. No gear takes it all.</summary>
        public const double ArmourSoakPerLevel = 2;
        /// <summary>Food in a fight: auto-eat and Steady Breath wait this many seconds after any bite, so food can only
        /// make up so much damage a second. Under-geared, a monster outpaces it.</summary>
        public const double EatSeconds = 3;
        /// <summary>The Eat button waits only this long after any bite, so eating by hand can outdo auto-eat.</summary>
        public const double ManualEatSeconds = 1.5;
        /// <summary>A monster's hit rolls from a share of its max hit up to the max: this share at combat level 1...</summary>
        public const double MinHitShareLow = 0.1;
        /// <summary>...rising to this at level 99, so strong monsters hit steadily.</summary>
        public const double MinHitShareHigh = 0.4;
        /// <summary>Auto-eat food when HP falls below this share of max HP.</summary>
        public const double AutoEatThreshold = 0.4;
        /// <summary>Survival tree: the after-kill eat line (Steady Breath) goes no higher than this share of max HP.</summary>
        public const double MaxRestEatThreshold = 0.9;
        /// <summary>Max HP at Hitpoints level 1 (where Hitpoints starts).</summary>
        public const int StartingHp = 100;
        /// <summary>Max HP gained per Hitpoints level after the first.</summary>
        public const int HpPerHitpointsLevel = 10;
        /// <summary>Survival tree (Hitpoints): Last Stand works below this share of max HP.</summary>
        public const double LastStandFraction = 0.25;
        /// <summary>Survival tree: damage taken is cut by at most this share (Hardy + Last Stand).</summary>
        public const double MaxDamageCut = 0.5;
        /// <summary>Survival tree: the auto-eat line goes no higher than this share of max HP (Watchful).</summary>
        public const double MaxAutoEatThreshold = 0.7;
        /// <summary>Survival tree: the knock-out is never shorter than this (Shake It Off).</summary>
        public const double MinKnockoutSeconds = 10;
        /// <summary>Hitpoints used to start at this level (10 HP each); v4 saves are shifted down by it.</summary>
        public const int OldStartingHitpointsLevel = 10;

        // Pets
        /// <summary>Average hours of training a skill to find its pet (chance per action scales with action time).</summary>
        public const double PetAverageHours = 30;
        // Foraging (ForageDef): the junk chance shrinks to nothing at this node proficiency.
        public const int ForageCleanProficiency = 50;
        /// <summary>Hunter's bait (Bait.cs): your catches take this much less time with it, and one lasts this many.</summary>
        public const double BaitCut = 0.20;
        public const int BaitCatches = 5;
        /// <summary>Barbed arrows (ArrowDef.Bleed): the seconds a hit's bleed runs over.</summary>
        public const double BarbSeconds = 3;
        /// <summary>Farming (Composting.cs): a composted plot's harvest gives this much more of its crop.</summary>
        public const double CompostBonus = 0.25;
        /// <summary>Farming (Sifting.cs): the chance a sift of weeds turns up a seed.</summary>
        public const double SiftSeedChance = 0.25;
        // Cooking (Burning.cs): a food recipe burns this often at its own level and proficiency 1. Levels past it and the
        // recipe's proficiency both wear the chance down, adding up: gone BurnCleanLevels levels later, or at
        // BurnCleanProficiency proficiency alone.
        public const double BurnStartChance = 0.30;
        public const int BurnCleanLevels = 25;
        public const int BurnCleanProficiency = 51;
        /// <summary>A burn gives this share of the recipe's XP (proficiency XP in full).</summary>
        public const double BurnXpShare = 0.5;
        /// <summary>The Smoke Ring (Burning.RingId) worn in Cooking's gear set: this much less burn chance.</summary>
        public const double SmokeRingCut = 0.25;
        /// <summary>The Charcoal Patch (Burning.PatchId): a harvest's chance of the Smoke Ring, and its grow time.</summary>
        public const double SmokeRingChance = 1 / 30.0;
        public const double CharcoalGrowSeconds = 8 * 3600;

        // Thieving: Stealth vs Perception (Stealth.cs). Success = min(1, (StealthBase + stealth) / (StealthBase + perception)).
        /// <summary>Added to both sides of the success ratio, so a stealth point matters less the higher the numbers.</summary>
        public const double StealthBase = 100;
        // A job's perception (Stealth.PerceptionFor) is what it takes to master it: your Thieving level once you're
        // PerceptionLevelsAhead levels past it (99 at most) + proficiency 99 + the gear stealth it needs,
        // GearNeeded = PerceptionGearBase + PerceptionGearTop × (level / PerceptionTopLevel)^PerceptionGearPower:
        // +1 at the Farmer (so level and proficiency alone reach 100% on it), +45 at the top heist (nearly the full set).
        // Jobs up to about level 65 reach 100% at 99/99 with no gear; the ones above need gear.
        public const int PerceptionLevelsAhead = 10;
        public const double PerceptionGearBase = 1;
        public const double PerceptionGearTop = 44;
        public const double PerceptionTopLevel = 95;
        public const double PerceptionGearPower = 2.2;
        /// <summary>Each stealth point above a mark's perception adds this much chance to double its loot...</summary>
        public const double StealthDoublePerPoint = 0.002;
        /// <summary>...up to this.</summary>
        public const double StealthDoubleMax = 0.20;
        /// <summary>Share of the NPC's XP still given when caught.</summary>
        public const double TheftFailXp = 0.25;
        /// <summary>Hit roll skew (TheftDef.HitSkew): proficiency 1 uses u^(1/3) (avg ~75% up the range), proficiency 99 u^3 (~25%).</summary>
        public const double TheftHitSkew = 3.0;
        /// <summary>Max Stature: base plus this per Thieving level (PlayerStature.Max).</summary>
        public const int StatureBase = 90;
        public const int StaturePerThievingLevel = 10;
        /// <summary>Auto-drink tea when Stature falls below this share of max.</summary>
        public const double TeaThreshold = 0.4;
        /// <summary>Stun at 0 Stature (knocked out): Stature refills and the action carries on after it.</summary>
        public const double KnockoutStunSeconds = 60;

        /// <summary>A place that settles (Settling.cs, the Wild Hive): this much faster for each minute you stay...</summary>
        public const double SettlePerMinute = 0.05;
        /// <summary>...up to this.</summary>
        public const double SettleMax = 0.25;

        /// <summary>XP bonus in its skill while a pet is owned.</summary>
        public const double PetXpBonus = 0.03;
        /// <summary>Pet training (Pets panel): coins for each level, in order. Each level adds <see cref="PetTrainingXp"/>
        /// to that pet's XP bonus (+3% → +6%). It never makes pets come faster.</summary>
        public static readonly long[] PetTrainingCosts = { 10000, 50000, 250000 };
        public const double PetTrainingXp = 0.01;

        // Home (Home.cs)
        /// <summary>Extra damage against a monster while its ribbon hangs on a Display at home.</summary>
        public const double RibbonDamage = 0.05;
        /// <summary>Chance per kill that a monster drops its ribbon (one each, at most).</summary>
        public const double RibbonChance = 1.0 / 500;

        // Wish orbs (Game.RollWishOrb)
        /// <summary>Average hours of any action (skilling or combat) to find one wish orb you don't hold yet.</summary>
        public const double WishOrbAverageHours = 40;

        // Gathering yield (ContentDb.GatherYields): every guaranteed material drop of a Woodcutting, Mining, Fishing or
        // Foraging node is multiplied by this, by the node's level (and its raw price divided to match). Off for now:
        // one action gathers one item (one log, one ore). Raise these to make gathering give more per action.
        public const double GatherYieldLow = 1.0, GatherYieldHigh = 1.0, GatherYieldCurve = 1.5;
        /// <summary>Coal on top of GatherYield (off for now: one coal per action).</summary>
        public const double GatherYieldCoal = 1.0;
        /// <summary>Yield multiplier for a gathering node of this level: GatherYieldLow at 1 easing down to GatherYieldHigh at 99.</summary>
        public static double GatherYield(int level)
        {
            double t = System.Math.Max(0, System.Math.Min(1, (99 - level) / 98.0));
            return GatherYieldHigh + (GatherYieldLow - GatherYieldHigh) * System.Math.Pow(t, GatherYieldCurve);
        }

        // Extra resources (Game.ExtraChance): gathering's chance of more items per action. It has no cap: 130% is one
        // more item for sure and a 30% chance of a second. Skill level gives none: at base it comes from node proficiency
        // (+9.8% at 99) and the skill's proficiency unlocks (+10% at 100%), so with recipes keeping 5% at proficiency 99 an
        // hour of gathering feeds about 1.4 hours of processing (1.25 at level 1). Upgrades, gear and devotion stack on top.
        /// <summary>Extra chance per node proficiency level above 1 on gathering nodes (+9.8% at 99).</summary>
        public const double ExtraPerProficiency = 0.001;
        /// <summary>Recipes' keep-materials chance per node proficiency level from 50 (+5% at 99).</summary>
        public const double PreservePerProficiency = 0.001;
        /// <summary>Most a recipe's keep-materials chance can reach: at 100% materials would never run out.</summary>
        public const double PreserveCap = 0.8;
        /// <summary>Hours of work (at base speed) that take a skill's overall proficiency to 100%, the same in every skill:
        /// split evenly over its nodes, each counting up to its share (Proficiency.SkillPercent).</summary>
        public const double SkillProficiencyHours = 400;
        /// <summary>Hours of work (at base speed) on one node that take its proficiency from 1 to 99, the same on every
        /// node: proficiency XP comes per second of action time (NodeDef.ProficiencyXpPerAction), so slow and fast
        /// actions earn it alike.</summary>
        public const double NodeProficiencyHours = 100;
        /// <summary>Proficiency XP per second of action time before <see cref="NodeProficiencyHours"/> (save v25 and
        /// older): the save migration scales old XP by the new rate over this.</summary>
        public const double OldProficiencyXpPerSecond = 3;
        /// <summary>Proficiency XP per second of action time: level 99 in <see cref="NodeProficiencyHours"/>.</summary>
        public static double ProficiencyXpPerSecond { get { return ProficiencyCurve.XpForLevel(ProficiencyCurve.MaxLevel) / (NodeProficiencyHours * 3600.0); } }

        // Recipe pace (ContentDb.RecipePace): a recipe that uses gathered materials takes this many times as long as
        // gathering its inputs at the best base node open at its level, so at base an hour of gathering feeds this many
        // hours of processing (gathering stays a bit ahead). Compared at base: speed-ups are balanced on top of it.
        public const double GatherAhead = 1.25;

        // Kitchen pace (ContentDb.KitchenPace): a Cooking dish takes DishSeconds at its level (4.9s at 1, like shrimp,
        // up to 15.2s at 99, rising fastest early like the fish; 13/9 of its first curve, with the fish), a Herblore potion PotionSeconds (10s at 1 up to 30s at 95).
        public static double DishSeconds(int level)
        {
            return System.Math.Round(4.9 + 10.3 * System.Math.Sqrt(System.Math.Max(0, level - 1) / 98.0), 1);
        }

        /// <summary>A dish's XP an hour of cooking, by its level like the time: 21.6K at 1 rising to 48K at 99, fastest early.</summary>
        public static double DishXpPerHour(int level)
        {
            return 21600 + 26400 * System.Math.Pow(System.Math.Max(0, level - 1) / 98.0, 0.4);
        }

        public static double PotionSeconds(int level)
        {
            return System.Math.Round(10 + 20 * System.Math.Min(1.0, System.Math.Max(0, level - 1) / 94.0), 1);
        }

        // Forge pace (ContentDb.ForgePace): a Smithing recipe made from bars takes ForgeTime times the time to smelt all
        // its bars (a 5-bar platebody 5x a sword), so every piece of a metal gives the same XP per hour.
        public const double ForgeTime = 1.5;

        // XP pace (the HoursToNinetyNine test): a skill takes this many hours to 99 at base speed, from nothing, gathering and
        // making every material yourself (combat: the fighting alone, and for Archery and Sorcery also with their ammo made by
        // you and the skill tree's side node saving some). Skills whose goods other skills keep using (Crafting,
        // Smithing, Herblore...) sit near the top.
        public const double HoursTo99Min = 250, HoursTo99Max = 500;

        // Overtime (Game.BuyOvertime): pay a skill's hired workers to work harder for a while.
        /// <summary>Each hired worker (not you) works this much faster during overtime: 5 workers → ×7 instead of ×5.</summary>
        public const double OvertimeWorkerBonus = 0.5;
        /// <summary>One purchase buys this much overtime. It only runs down while the skill is being trained.</summary>
        public const double OvertimeShiftSeconds = 3600;
        /// <summary>Most overtime a skill can have banked.</summary>
        public const double OvertimeMaxSeconds = 8 * 3600;
        /// <summary>A shift costs this share of what the skill's hired workers cost to hire (all four: ~158K).</summary>
        public const double OvertimeCostShare = 0.03;

        /// <summary>The level a skill's first worker (and its foreman) can be hired from.</summary>
        public const int WorkerLevel = 60;

        // Temp worker (Game.TempWorker.cs): a worker rented by the hour from TempWorkerLevel until the first hire.
        public const int TempWorkerLevel = 40;
        /// <summary>An hour of a temp worker costs this many coins per level of its skill (675 at 45, 900 at 60).
        /// Booked in OvertimeShiftSeconds, up to OvertimeMaxSeconds, like overtime.</summary>
        public const long TempWorkerCostPerLevel = 15;

        // Foreman (Game.Foreman.cs): keeps a gathering skill's crew working on one node while you train something else.
        /// <summary>The foreman gathers at this share of your speed on that node (workers, tools, encyclopedia, overtime
        /// counted). Overtime runs down at the same share while only the foreman uses it.</summary>
        public const double ForemanRate = 0.25;
        public const long ForemanCost = 50000;
        public const int ForemanLevel = WorkerLevel;

        // Action queue hours (Game.Queue.cs): the queue holds QueueBaseHours, and each hour bought adds one, up to
        // QueueMaxHours (the offline limit).
        public const int QueueBaseHours = 4;
        public const int QueueMaxHours = 24;
        /// <summary>Coins for the <paramref name="n"/>th hour bought (1-based): 500 × n² (500, 2,000 ... 200,000; 1.435M for all 20).</summary>
        public static long QueueHourCost(int n) { return n < 1 ? 0 : 500L * n * n; }

        // Endless upgrades (ContentDb.Endless): late-game coin sinks with no level cap, priced against the balance bots'
        // late earnings (0.2-1M coins an hour at levels 85-90 with a full crew: Tools/Balance/run.sh 96). Each first
        // level costs about 1-5 hours of that; a level's payback is ~100 h, so they sink coins without printing them.
        /// <summary>Stands in for "no cap" in MaxLevel (UpgradeDef.Endless): far past what any price lets you reach.</summary>
        public const int EndlessMaxLevel = 1000000;
        /// <summary>Highest price any upgrade level can have (endless lines stop growing here).</summary>
        public const double MaxUpgradeCost = 1e15;
        /// <summary>Treatise: +speed per level, opens at Encyclopedia (or Training) 20.</summary>
        public const double TreatiseSpeed = 0.02;
        public const long TreatiseCost = 1000000;
        public const double TreatiseGrowth = 1.18;
        /// <summary>Crew drills: each hired worker's extra output per level, opens with the last worker.</summary>
        public const double DrillBonus = 0.05;
        public const long DrillCost = 2000000;
        public const double DrillGrowth = 1.25;
        /// <summary>Abundance: processing skills' Surplus past level 10, + extra output chance per level.</summary>
        public const double AbundanceChance = 0.01;
        public const long AbundanceCost = 2000000;
        public const double AbundanceGrowth = 1.2;
    }
}
