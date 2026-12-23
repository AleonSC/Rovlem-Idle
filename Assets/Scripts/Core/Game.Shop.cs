using System;
using System.Collections.Generic;
using Lemrov.Util;

namespace Lemrov
{
    /// <summary>Shop upgrades (and the speed, keep and double chances they give) and cosmetics.</summary>
    public sealed partial class Game
    {
        // ---------------- Shop ----------------

        public SkillBoosts Boosts(string skillId) { return SkillBoosts.Of(Content, State, skillId); }

        /// <summary>Seconds per action for a node after proficiency, shop boosts, gloves, jewellery and quest rewards. Quest nodes always take their base time.</summary>
        public double ActionSeconds(NodeDef node) { return ActionSeconds(node, true); }

        /// <summary>As <see cref="ActionSeconds(NodeDef)"/>; withOvertime false leaves out overtime and a temp worker (they run out, so
        /// anything sized for a whole day, like daily tasks, uses the lasting speed).</summary>
        public double ActionSeconds(NodeDef node, bool withOvertime)
        {
            if (node.QuestId != null) return node.ActionSeconds;
            // Cached per node: this runs several times per action, per foreman, per plot and per frame. The entry holds
            // while StatVersion, the node's proficiency level and whether the skill has overtime left are unchanged.
            int proficiency = State.Skill(node.SkillId).ProficiencyLevel(node.Id);
            if (previewing > 0) return ComputeActionSeconds(node, withOvertime, proficiency); // gear swapped in for a moment
            bool overtime = State.OvertimeLeft(node.SkillId) > 0 || State.TempWorkerLeft(node.SkillId) > 0;
            SpeedCache e;
            if (!speedCache.TryGetValue(node, out e)) speedCache[node] = e = new SpeedCache();
            if (e.Version != StatVersion || e.Proficiency != proficiency || e.Overtime != overtime)
            {
                e.Version = StatVersion;
                e.Proficiency = proficiency;
                e.Overtime = overtime;
                e.With = e.Without = double.NaN;
            }
            if (withOvertime)
            {
                if (double.IsNaN(e.With)) e.With = ComputeActionSeconds(node, true, proficiency);
                return e.With;
            }
            if (double.IsNaN(e.Without)) e.Without = ComputeActionSeconds(node, false, proficiency);
            return e.Without;
        }

        sealed class SpeedCache
        {
            public int Version, Proficiency;
            public bool Overtime;
            public double With, Without;
        }

        readonly Dictionary<NodeDef, SpeedCache> speedCache = new Dictionary<NodeDef, SpeedCache>();

        double ComputeActionSeconds(NodeDef node, bool withOvertime, int proficiency)
        {
            double m = Proficiency.ActionTimeMultiplier(proficiency);
            var b = Boosts(node.SkillId);
            if (!withOvertime) { b.Overtime = false; b.Temp = false; }
            if (node.Plot || node.Animal) { b.Workers = 1; b.Overtime = false; b.Temp = false; } // farmhands harvest plots (Game.Farm.cs): they don't make crops grow
            double gloves = 1 + Gloves.Value(Content, State, node.SkillId, GlovePerk.Swift);
            double band = 1 + Jewellery.Bonus(Content, State, node.SkillId, JewelKind.Speed);
            double blessed = 1 + Devotion.Bonus(Content, State, BlessingKind.Speed, node.SkillId);
            if (node.Pyre != null) blessed *= 1 + LitIncense().Speed; // Devotion: Thyme incense
            double skillProf = 1 + Proficiency.SkillBonus(SkillProficiency(node.SkillId), SkillUnlockKind.Speed);
            if (!node.Plot && !node.Animal) skillProf *= 1 + Potions.SkillBonus(Content, State, node.SkillId, PotionEffect.Speed); // a skilling potion (crops grow on their own)
            double wells = 1 + Wells.SpeedBonus(Content, State, node); // Arcana: a well holding some (Kindle the Forge, Fair Winds...)
            return node.ActionSeconds * m / (b.SpeedMultiplier * gloves * band * blessed * skillProf * wells * (1 + Quests.SpeedBonus(Content, State, node.SkillId)));
        }

        /// <summary>Hired and temp workers work this node with you (not quest nodes, farm plots or animals).</summary>
        public static bool Crewed(NodeDef node) { return node.QuestId == null && !node.Plot && !node.Animal; }

        /// <summary>
        /// Share of the crew's actions that are yours: only those give XP and proficiency (all of the node's), hired workers
        /// (and their overtime) only add items. So the crew's actions average 1 / <see cref="SkillBoosts.WorkerPower"/> of
        /// the node's XP: XP per hour stays what you would earn alone, while items per hour grow with the crew. 1 for quest
        /// nodes and farm plots (no workers).
        /// </summary>
        public double XpShare(NodeDef node)
        {
            if (!Crewed(node)) return 1;
            double own = OwnPace(Baited(node)); // Hunter: bait quickens only your own catches
            return own / (Boosts(node.SkillId).WorkerPower - 1 + own);
        }

        /// <summary>XP one of the crew's actions on this node gives now on average (before pet, outfit, jewellery and totem
        /// bonuses): goes with <see cref="CrewSeconds(NodeDef)"/>, the time the crew takes for one.</summary>
        public double XpPerAction(NodeDef node) { return node.Xp * XpShare(node); }

        /// <summary>Your stealth on a Thieving mark (<see cref="Lemrov.Stealth"/>): level + proficiency of it + stealth items.</summary>
        public int StealthOn(NodeDef node) { return Lemrov.Stealth.Of(Content, State, node); }

        /// <summary>Thieving success chance on a mark now, before the Slippery gloves (<see cref="TheftDef.Chance"/>).</summary>
        public double TheftChance(NodeDef node) { return node.Theft == null ? 1 : TheftDef.Chance(node, StealthOn(node)); }

        /// <summary>The real success chance on a mark: <see cref="TheftChance"/> with the Slippery gloves and Pellwick's
        /// blessing cutting the chance of getting caught (what a try rolls; quest nodes get no gloves).</summary>
        public double TheftChanceWorn(NodeDef node)
        {
            double c = TheftChance(node);
            double slip = node.QuestId == null ? Gloves.Value(Content, State, node.SkillId, GlovePerk.Slippery) : 0;
            return 1 - (1 - c) * (1 - slip) * (1 - Devotion.Bonus(Content, State, BlessingKind.Luck, null));
        }

        /// <summary>Foraging: the junk chance on a node now (none while the Foraging gloves' NoJunk perk is worn).</summary>
        public double ForageJunk(NodeDef node)
        {
            if (node.Forage == null) return 0;
            if (node.QuestId == null && Gloves.Has(Content, State, node.SkillId, GlovePerk.NoJunk)) return 0;
            return node.Forage.Junk(State.Skill(node.SkillId).ProficiencyLevel(node.Id));
        }

        /// <summary>A skill's overall proficiency in percent (<see cref="Proficiency.SkillPercent"/>), cached per
        /// StatVersion (a node's proficiency level-up bumps it). Questing's comes from finished quests
        /// (<see cref="Quests.Percent"/>).</summary>
        public int SkillProficiency(string skillId)
        {
            SkillProfCache e;
            if (skillProfCache.TryGetValue(skillId, out e) && e.Version == StatVersion) return e.Percent;
            var def = Content.Skill(skillId);
            int pct = skillId == SkillIds.Questing ? Quests.Percent(Content, State) : def == null ? 0 : Proficiency.SkillPercent(def, State.Skill(skillId));
            skillProfCache[skillId] = new SkillProfCache { Version = StatVersion, Percent = pct };
            return pct;
        }

        struct SkillProfCache { public int Version, Percent; }
        readonly Dictionary<string, SkillProfCache> skillProfCache = new Dictionary<string, SkillProfCache>();

        /// <summary>Chance a recipe keeps its inputs: proficiency plus the shop's Thrift (0 for gathering).</summary>
        public double KeepChance(NodeDef node)
        {
            if (node.Inputs.Count == 0 || node.QuestId != null) return 0; // quest nodes ignore the shop, as for speed
            int m = State.Skill(node.SkillId).ProficiencyLevel(node.Id);
            return Math.Min(GameRules.PreserveCap, Proficiency.PreserveChance(m) + Boosts(node.SkillId).KeepChance + Gloves.Value(Content, State, node.SkillId, GlovePerk.Keep)
                + Potions.SkillBonus(Content, State, node.SkillId, PotionEffect.Keep));
        }

        /// <summary>True for a node that gathers (no inputs, or a farm plot): its proficiency gives it extra
        /// resources. Recipes get keep-materials from proficiency instead.</summary>
        public static bool Gathers(NodeDef node) { return node.Inputs.Count == 0 || node.Plot || node.Animal; }

        /// <summary>
        /// Extra resource chance, with no cap (<see cref="RollExtra"/>): on gathering nodes the node's proficiency
        /// (GameRules.ExtraPerProficiency; skill level gives none), then for any node the shop's Surplus, the skill's proficiency unlocks, gloves, devotion and
        /// thieving stealth. A new source of extra resources adds here, so the balance tests see it.
        /// </summary>
        public double ExtraChance(NodeDef node) { return ExtraChance(node, true); }

        /// <summary>As <see cref="ExtraChance(NodeDef)"/>; withPotion false leaves out the skilling potion (a foreman
        /// drinks no dose).</summary>
        public double ExtraChance(NodeDef node, bool withPotion)
        {
            if (node.QuestId != null) return 0; // quest nodes ignore the shop (and have no proficiency)
            double e = 0;
            if (Gathers(node)) e += Proficiency.ExtraChance(State.Skill(node.SkillId).ProficiencyLevel(node.Id));
            // The shop's Surplus is for recipes: Cartography's Drafting Table helps the Map table, not its surveys.
            double surplus = node.Inputs.Count > 0 || Content.Skill(node.SkillId).Kind == SkillKind.Processing ? Boosts(node.SkillId).ExtraChance : 0;
            return e + surplus + Gloves.Value(Content, State, node.SkillId, GlovePerk.Double)
                + Devotion.Bonus(Content, State, BlessingKind.Yield, node.SkillId)
                + Proficiency.SkillBonus(SkillProficiency(node.SkillId), SkillUnlockKind.Yield)
                + (withPotion ? Potions.SkillBonus(Content, State, node.SkillId, PotionEffect.Extra) : 0)
                + (node.Theft != null ? Lemrov.Stealth.DoubleBonus(node, StealthOn(node)) : 0)
                + SurgeBonus(node); // Divination: this wisp's energy surges
        }

        /// <summary>How many extra lots one action gives: the whole part of <see cref="ExtraChance"/> for sure, plus one
        /// more on a roll of the rest (130%: 1, or 2 three times in ten).</summary>
        public int RollExtra(NodeDef node, IRng rng) { return RollExtra(node, rng, true); }

        /// <summary>As <see cref="RollExtra(NodeDef, IRng)"/>; withPotion false leaves out the skilling potion.</summary>
        public int RollExtra(NodeDef node, IRng rng, bool withPotion)
        {
            double e = ExtraChance(node, withPotion);
            int n = (int)Math.Floor(e + 1e-9); // 98 × (0.5 / 98) is a hair under 0.5
            if (rng.NextDouble() < e - n) n++;
            return n;
        }

        /// <summary>Null if it can be bought now, else why not (maxed, locked, too expensive). <see cref="CanBuyNow"/>
        /// answers the same without building the text.</summary>
        public string CanBuy(string upgradeId) { string why; CheckBuy(upgradeId, true, out why); return why; }

        /// <summary>True if the upgrade can be bought now (<see cref="CanBuy"/> is null), without building a reason.</summary>
        public bool CanBuyNow(string upgradeId) { string why; return CheckBuy(upgradeId, false, out why); }

        /// <summary>The rules behind CanBuy and CanBuyNow. explain false leaves reason null (nothing is built).</summary>
        bool CheckBuy(string upgradeId, bool explain, out string reason)
        {
            reason = null;
            var u = Content.Upgrade(upgradeId);
            if (u == null) { if (explain) reason = "Unknown upgrade"; return false; }
            int lvl = State.UpgradeLevel(u.Id);
            if (lvl >= u.MaxLevel) { if (explain) reason = u.MaxLevel == 1 ? "Owned" : "Maxed"; return false; }
            if (!CheckUpgradeLock(u, explain, out reason)) return false;
            long cost = u.CostAt(lvl);
            if (!State.Bank.Has(ItemIds.Coins, cost)) { if (explain) reason = "Need " + Util.Format.Compact(cost - State.Coins) + " more coins"; return false; }
            for (int i = 0; i < u.Materials.Count; i++)
            {
                var m = u.Materials[i];
                if (State.Bank.Has(m.ItemId, m.Count)) continue;
                long have = State.Bank.Count(m.ItemId);
                if (explain) reason = "Need " + Util.Format.Whole(m.Count - have) + " more " + Util.Format.Plural(Content.ItemName(m.ItemId), m.Count - have);
                return false;
            }
            return true;
        }

        /// <summary>Whether the shop flags this upgrade as NEW: it can be bought now and isn't encyclopedia (open from the start,
        /// so it would always be flagged). Other repeatables (Thrift, Surplus) are NEW only until their first level, or
        /// they would nag every time you could afford one more.</summary>
        public bool IsNewInShop(string upgradeId)
        {
            var u = Content.Upgrade(upgradeId);
            if (u == null || u.Kind == UpgradeKind.Efficiency) return false;
            if (u.Repeatable && State.UpgradeLevel(u.Id) > 0) return false;
            return CanBuyNow(upgradeId);
        }

        /// <summary>
        /// Puts loaded upgrades back inside what the content allows: unknown ids (removed content) are dropped and
        /// levels above MaxLevel are cut to it, so a hand-edited or stale save can't give more workers or speed than
        /// the shop sells.
        /// </summary>
        internal static void NormalizeUpgrades(GameContent content, GameState state)
        {
            var ids = new List<string>(state.Upgrades.Keys);
            foreach (var id in ids)
            {
                var u = content.Upgrade(id);
                if (u == null) state.Upgrades.Remove(id);
                else if (state.Upgrades[id] > u.MaxLevel) state.Upgrades[id] = u.MaxLevel;
            }
        }

        /// <summary>Why an upgrade is locked (previous tier or skill level missing), or null. Ignores cost.</summary>
        public string UpgradeLockReason(string upgradeId)
        {
            var u = Content.Upgrade(upgradeId);
            if (u == null) return "Unknown upgrade";
            string why;
            CheckUpgradeLock(u, true, out why);
            return why;
        }

        /// <summary>True if the upgrade is locked (<see cref="UpgradeLockReason"/> isn't null), without building a reason.</summary>
        public bool UpgradeLocked(string upgradeId)
        {
            var u = Content.Upgrade(upgradeId);
            string why;
            return u == null || !CheckUpgradeLock(u, false, out why);
        }

        bool CheckUpgradeLock(UpgradeDef u, bool explain, out string reason)
        {
            reason = null;
            if (u.Requires != null && State.UpgradeLevel(u.Requires) <= 0) { if (explain) reason = "Requires " + Content.Upgrade(u.Requires).Name; return false; }
            if (u.RequiresMaxed && u.Requires != null)
            {
                var req = Content.Upgrade(u.Requires);
                if (State.UpgradeLevel(req.Id) < req.MaxLevel) { if (explain) reason = "Requires " + req.Name + " level " + req.MaxLevel; return false; }
            }
            if (State.Level(u.SkillId) < u.LevelRequired) { if (explain) reason = "Requires " + Content.Skill(u.SkillId).Name + " level " + u.LevelRequired; return false; }
            if (!Ranks.HireOpen(Content, State, u)) { if (explain) reason = Ranks.HireLock(Content, State, u); return false; }
            return true;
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
            InvalidateStats();
            State.Stats.Add(Stat.CoinsSpent, cost);
            State.Stats.Add(Stat.Bought(u.Id), 1);
            if (u.Kind == UpgradeKind.Worker) EndTempWorker(u.SkillId); // a hired worker replaces the temp worker
            if (UpgradeBought != null) UpgradeBought(u);
            return true;
        }

        // ---------------- Skilling outfits ----------------

        /// <summary>Null if this outfit can be bought now, else why not.</summary>
        public string CanBuyOutfit(string itemId) { string why; CheckBuyOutfit(itemId, true, out why); return why; }

        /// <summary>True if this outfit can be bought now (<see cref="CanBuyOutfit"/> is null), without building a reason.</summary>
        public bool CanBuyOutfitNow(string itemId) { string why; return CheckBuyOutfit(itemId, false, out why); }

        bool CheckBuyOutfit(string itemId, bool explain, out string reason)
        {
            reason = null;
            var it = Content.Item(itemId);
            if (it == null || it.Outfit == null) { if (explain) reason = "Not for sale"; return false; }
            if (OutfitsOwned(itemId) > 0) { if (explain) reason = "You already have one"; return false; }
            if (!State.Bank.Has(ItemIds.Coins, it.Outfit.Cost)) { if (explain) reason = "Need " + Util.Format.Compact(it.Outfit.Cost - State.Coins) + " more coins"; return false; }
            return true;
        }

        /// <summary>Buy a skilling outfit (<see cref="Outfits"/>) into the bank; it counts as obtained. Nothing is put
        /// on or saved in a loadout: equip it from the bank or the Gear window.</summary>
        public bool BuyOutfit(string itemId, out string reason)
        {
            reason = CanBuyOutfit(itemId);
            if (reason != null) return false;
            var it = Content.Item(itemId);
            State.Bank.TryRemove(ItemIds.Coins, it.Outfit.Cost);
            State.Stats.Add(Stat.CoinsSpent, it.Outfit.Cost);
            GainItem(it.Id, 1);
            return true;
        }

        // ---------------- Skill gloves ----------------

        /// <summary>Null if these gloves can be bought now, else why not (level 99 in their skill, coins).</summary>
        public string CanBuyGloves(string itemId) { string why; CheckBuyGloves(itemId, true, out why); return why; }

        /// <summary>True if these gloves can be bought now (<see cref="CanBuyGloves"/> is null), without building a reason.</summary>
        public bool CanBuyGlovesNow(string itemId) { string why; return CheckBuyGloves(itemId, false, out why); }

        bool CheckBuyGloves(string itemId, bool explain, out string reason)
        {
            reason = null;
            var it = Content.Item(itemId);
            if (it == null || it.Glove == null) { if (explain) reason = "Not for sale"; return false; }
            if (GlovesOwned(itemId) > 0) { if (explain) reason = "You already have a pair"; return false; }
            if (State.Level(it.Glove.SkillId) < Gloves.Level) { if (explain) reason = "Reach level " + Gloves.Level + " " + Content.Skill(it.Glove.SkillId).Name; return false; }
            if (!State.Bank.Has(ItemIds.Coins, it.Glove.Cost)) { if (explain) reason = "Need " + Util.Format.Compact(it.Glove.Cost - State.Coins) + " more coins"; return false; }
            return true;
        }

        /// <summary>Buy skill gloves (<see cref="Gloves"/>) into the bank (not put on or saved in a loadout).</summary>
        public bool BuyGloves(string itemId, out string reason)
        {
            reason = CanBuyGloves(itemId);
            if (reason != null) return false;
            var it = Content.Item(itemId);
            State.Bank.TryRemove(ItemIds.Coins, it.Glove.Cost);
            State.Stats.Add(Stat.CoinsSpent, it.Glove.Cost);
            GainItem(it.Id, 1);
            return true;
        }

        // ---------------- Held tools (Cartography's spyglass) ----------------

        /// <summary>Null if this held tool can be bought now, else why not (have one, level, coins, bars).</summary>
        public string CanBuyHeldTool(string itemId) { string why; CheckBuyHeldTool(itemId, true, out why); return why; }

        /// <summary>True if this held tool can be bought now (<see cref="CanBuyHeldTool"/> is null), without building a reason.</summary>
        public bool CanBuyHeldToolNow(string itemId) { string why; return CheckBuyHeldTool(itemId, false, out why); }

        bool CheckBuyHeldTool(string itemId, bool explain, out string reason)
        {
            reason = null;
            var it = Content.Item(itemId);
            if (it == null || it.HeldTool == null) { if (explain) reason = "Not for sale"; return false; }
            var t = it.HeldTool;
            if (OwnedCount(itemId) > 0) { if (explain) reason = "You already have one"; return false; }
            if (State.Level(t.SkillId) < it.Equip.Level) { if (explain) reason = "Needs " + Content.Skill(t.SkillId).Name + " level " + it.Equip.Level; return false; }
            if (!State.Bank.Has(ItemIds.Coins, t.Cost)) { if (explain) reason = "Need " + Util.Format.Compact(t.Cost - State.Coins) + " more coins"; return false; }
            string bar = "bar_" + t.Material;
            if (!State.Bank.Has(bar, t.Bars)) { if (explain) reason = "Need " + (t.Bars - State.Bank.Count(bar)) + " more " + Content.Item(bar).Name + "s"; return false; }
            return true;
        }

        /// <summary>Buy a held tool (<see cref="HeldTools"/>) for its coins and bars. If it beats the one its skill's gear
        /// set holds (or there is none) it goes straight into that set's weapon slot (<see cref="Equip(string, out string)"/>),
        /// else into the bank.</summary>
        public bool BuyHeldTool(string itemId, out string reason)
        {
            reason = CanBuyHeldTool(itemId);
            if (reason != null) return false;
            var it = Content.Item(itemId);
            var t = it.HeldTool;
            State.Bank.TryRemove(ItemIds.Coins, t.Cost);
            State.Bank.TryRemove("bar_" + t.Material, t.Bars);
            State.Stats.Add(Stat.CoinsSpent, t.Cost);
            GainItem(it.Id, 1);
            var had = Content.Item(GearSetItem(t.SkillId, HeldTools.Slot));
            if (had == null || had.HeldTool == null || had.HeldTool.Speed < t.Speed) { string why; Equip(it.Id, out why); }
            InvalidateStats();
            return true;
        }

        /// <summary>What a gear set's active loadout has in a slot: what you wear, for the set you wear.</summary>
        public string GearSetItem(string key, EquipSlot slot)
        {
            if (key == State.GearSetWorn) return Gear.Worn(State, slot);
            string id;
            var set = GearSet(key);
            return set.Presets[set.Active].TryGetValue(slot, out id) ? id : null;
        }

        /// <summary>How many of a pair of gloves you own: in the bank, worn, or held by a loadout.</summary>
        public long GlovesOwned(string itemId)
        {
            return State.Bank.Count(itemId) + (Gear.Worn(State, EquipSlot.Gloves) == itemId ? 1 : 0) + HeldCount(itemId);
        }

        /// <summary>How many of an item you own: in the bank, worn (a piece filling several slots once), or held by a loadout.</summary>
        public long OwnedCount(string itemId)
        {
            long n = State.Bank.Count(itemId) + HeldCount(itemId) + Home.PlacedCount(State, itemId);
            var it = Content.Item(itemId);
            foreach (var kv in State.Equipment)
                if (kv.Value == itemId && (it == null || it.Equip == null || it.Equip.Covers == null || kv.Key == it.Equip.Slot)) n++;
            return n;
        }

        /// <summary>How many of an outfit you own: in the bank, worn, or held by a loadout.</summary>
        public long OutfitsOwned(string itemId)
        {
            return State.Bank.Count(itemId) + (Gear.Worn(State, EquipSlot.Body) == itemId ? 1 : 0) + HeldCount(itemId);
        }

        // ---------------- Overtime ----------------
        // Pay a skill's hired workers for a shift of overtime: each works faster until it runs out. The time only
        // runs down while that skill is trained (SkillAction.Tick), so offline too.

        /// <summary>Coins for one shift: a share of what the skill's hired workers cost. 0 with no workers.</summary>
        public long OvertimeCost(string skillId)
        {
            long paid = 0;
            foreach (var u in Content.UpgradesForSkill(skillId))
                if (u.Kind == UpgradeKind.Worker && State.UpgradeLevel(u.Id) > 0) paid += u.CostAt(0);
            return (long)Math.Round(paid * GameRules.OvertimeCostShare);
        }

        /// <summary>Null if a shift can be bought now, else why not.</summary>
        public string CanBuyOvertime(string skillId) { string why; CheckBuyOvertime(skillId, true, out why); return why; }

        /// <summary>True if a shift can be bought now (<see cref="CanBuyOvertime"/> is null), without building a reason.</summary>
        public bool CanBuyOvertimeNow(string skillId) { string why; return CheckBuyOvertime(skillId, false, out why); }

        bool CheckBuyOvertime(string skillId, bool explain, out string reason)
        {
            reason = null;
            var sk = Content.Skill(skillId);
            if (sk != null && sk.HasPlots) { if (explain) reason = "Crops grow at their own pace: no overtime"; return false; }
            if (Boosts(skillId).Hired == 0) { if (explain) reason = "Hire a worker first"; return false; }
            if (State.OvertimeLeft(skillId) + GameRules.OvertimeShiftSeconds > GameRules.OvertimeMaxSeconds + 1e-6)
            {
                if (explain) reason = "Up to " + (int)(GameRules.OvertimeMaxSeconds / 3600) + "h can be booked";
                return false;
            }
            long cost = OvertimeCost(skillId);
            if (!State.Bank.Has(ItemIds.Coins, cost)) { if (explain) reason = "Need " + Util.Format.Compact(cost - State.Coins) + " more coins"; return false; }
            return true;
        }

        public bool BuyOvertime(string skillId, out string reason)
        {
            reason = CanBuyOvertime(skillId);
            if (reason != null) return false;
            long cost = OvertimeCost(skillId);
            State.Bank.TryRemove(ItemIds.Coins, cost);
            State.Overtime[skillId] = State.OvertimeLeft(skillId) + GameRules.OvertimeShiftSeconds;
            InvalidateStats();
            State.Stats.Add(Stat.CoinsSpent, cost);
            State.Stats.Add(Stat.OvertimeCoins, cost);
            State.Stats.Add(Stat.OvertimeShifts, 1);
            return true;
        }

        /// <summary>Shifts that fit under the cap and can be paid for now (the overtime window's Max). 0 if none can.</summary>
        public int OvertimeMaxShifts(string skillId)
        {
            if (!CanBuyOvertimeNow(skillId)) return 0;
            int room = (int)Math.Floor((GameRules.OvertimeMaxSeconds - State.OvertimeLeft(skillId)) / GameRules.OvertimeShiftSeconds + 1e-6);
            long cost = OvertimeCost(skillId);
            long afford = cost <= 0 ? room : State.Coins / cost;
            return (int)Math.Min(room, afford);
        }

        /// <summary>Books up to <paramref name="shifts"/> shifts, one at a time (each paid and counted). False, with
        /// the reason, if not even the first could be booked.</summary>
        public bool BuyOvertime(string skillId, int shifts, out string reason)
        {
            int bought = 0;
            reason = null;
            for (int i = 0; i < shifts; i++)
            {
                string why;
                if (!BuyOvertime(skillId, out why)) { if (bought == 0) reason = why; break; }
                bought++;
            }
            return bought > 0;
        }

        /// <summary>Uses up overtime while the skill is trained. Raises OvertimeEnded when it runs out.</summary>
        internal void SpendOvertime(string skillId, double seconds)
        {
            double left = State.OvertimeLeft(skillId);
            if (left <= 0 || seconds <= 0) return;
            left -= seconds;
            if (left > 1e-9) { State.Overtime[skillId] = left; return; }
            State.Overtime.Remove(skillId);
            InvalidateStats();
            if (OvertimeEnded != null) OvertimeEnded(skillId);
        }

        // ---------------- Cosmetics ----------------

        public bool OwnsCosmetic(string cosmeticId)
        {
            var c = Content.Cosmetic(cosmeticId);
            if (c == null) return false;
            if (c.Slot == CosmeticSlot.Outfit && c.HallOnly) return !ReaperHall.OutfitLocked(State, c.LookId); // Gravecloth: the hood relic
            return c.IsDefault || c.Free || State.Cosmetics.Owned.Contains(c.Id);
        }

        /// <summary>What a slot shows: the equipped cosmetic if it is still valid, else the slot's default. Null for a mix of
        /// outfits, and for the outfit and weapon a mastery outfit brings: those are no cosmetic (or one not bought).</summary>
        public CosmeticDef EquippedCosmetic(CosmeticSlot slot)
        {
            string id;
            if (CosmeticDef.IsLook(slot)) // worn through the look
            {
                var whole = OutfitOf();
                if (slot == CosmeticSlot.Outfit && whole == null) return null;
                id = slot == CosmeticSlot.Outfit ? CosmeticDef.OutfitPrefix + whole.Id : CosmeticDef.WeaponPrefix + WeaponOf().Id;
                return OwnsCosmetic(id) ? Content.Cosmetic(id) : null;
            }
            if (State.Cosmetics.Equipped.TryGetValue(slot, out id))
            {
                var c = Content.Cosmetic(id);
                if (c != null && c.Slot == slot && OwnsCosmetic(c.Id)) return c;
            }
            return Content.DefaultCosmetic(slot);
        }

        /// <summary>CanBuyCosmetic without building the reason text.</summary>
        public bool CanBuyCosmeticNow(string cosmeticId)
        {
            var c = Content.Cosmetic(cosmeticId);
            return c != null && !OwnsCosmetic(c.Id) && c.Cost > 0 && State.Bank.Has(ItemIds.Coins, c.Cost);
        }

        /// <summary>Null if it can be bought now, else why not.</summary>
        public string CanBuyCosmetic(string cosmeticId)
        {
            var c = Content.Cosmetic(cosmeticId);
            if (c == null) return "Unknown cosmetic";
            if (OwnsCosmetic(c.Id)) return "Owned";
            if (c.HallOnly) return "Bought with souls in the Reaper's Hall";
            if (c.SlayerOnly) return "Bought with " + Slayer.PointsName;
            if (c.Cost <= 0) return "Not for sale";
            if (!State.Bank.Has(ItemIds.Coins, c.Cost)) return "Need " + Util.Format.Compact(c.Cost - State.Coins) + " more coins";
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
            if (c.Slot == CosmeticSlot.Outfit) SetOutfit(c.LookId);
            else if (c.Slot == CosmeticSlot.Weapon) SetWeapon(c.LookId);
            else if (c.IsDefault) State.Cosmetics.Equipped.Remove(c.Slot);
            else State.Cosmetics.Equipped[c.Slot] = c.Id;
            if (CosmeticsChanged != null) CosmeticsChanged(c);
            return true;
        }

        // ---------------- Colour scheme ----------------

        /// <summary>The wheel pick for a part of the colour scheme; false while it keeps the default theme's colours.</summary>
        public bool ThemeColor(ThemePart part, out ThemePick pick) { return State.Cosmetics.Colors.TryGetValue(part, out pick); }

        /// <summary>Colour a part of the interface. Free; false if the pick is off the wheel.</summary>
        public bool SetThemeColor(ThemePart part, ThemePick pick)
        {
            if (!ThemeColors.Valid(pick) || !Enum.IsDefined(typeof(ThemePart), part)) return false;
            State.Cosmetics.Colors[part] = pick;
            return true;
        }

        /// <summary>Set every part from a preset (the old paid themes, now free).</summary>
        public void ApplyThemePreset(ThemePreset preset)
        {
            foreach (var part in ThemeColors.Parts) SetThemeColor(part, preset.Of(part));
        }

        /// <summary>Back to the default theme's colours.</summary>
        public void ResetThemeColors() { State.Cosmetics.Colors.Clear(); }

        // ---------------- Character look ----------------

        /// <summary>The colour a part of the character wears (its default when unset or unknown).</summary>
        public LookOption LookOf(LookPart part) { return State.Look.Of(part); }

        /// <summary>Pick a colour for a part. Free; false if the id is unknown.</summary>
        public bool SetLook(LookPart part, string optionId)
        {
            var o = CharacterLooks.Find(part, optionId);
            if (o == null) return false;
            if (o == CharacterLooks.Default(part)) State.Look.Picked.Remove(part);
            else State.Look.Picked[part] = o.Id;
            return true;
        }

        /// <summary>The outfit the character wears (the default when unset or unknown), or null in a mix of outfits.</summary>
        public Outfit OutfitOf() { return State.Look.OutfitWorn(); }

        /// <summary>The outfit a part of the character's clothes comes from.</summary>
        public Outfit OutfitOf(OutfitPart part) { return State.Look.Worn(part); }

        /// <summary>Whether the character may wear an outfit and its parts: an everyday one once bought, a mastery one from level
        /// 99 in its skill.</summary>
        public bool OwnsOutfit(Outfit o) { return o.IsMastery ? !MasteryOutfits.Locked(State, o) : OwnsCosmetic(CosmeticDef.OutfitPrefix + o.Id); }

        /// <summary>Wear a whole outfit. False if the id is unknown or it is locked (<see cref="OwnsOutfit"/>). Colours are kept.</summary>
        public bool SetOutfit(string id)
        {
            var o = CharacterLooks.FindOutfit(id);
            if (o == null || !OwnsOutfit(o)) return false;
            State.Look.Wear(o);
            return true;
        }

        /// <summary>Wear one part of an outfit, over the rest of what's worn. False if the id is unknown, it is locked, or it is a
        /// robe's legs (it has none). Colours and the weapon are kept, but a tool goes with the last part of its outfit.</summary>
        public bool SetOutfit(OutfitPart part, string id)
        {
            var o = CharacterLooks.FindOutfit(id);
            if (o == null || !OwnsOutfit(o) || (part == OutfitPart.Legs && o.Robed)) return false;
            State.Look.Wear(part, o);
            return true;
        }

        /// <summary>The weapon the character shows (the default when unset or unknown). Look only.</summary>
        public LookWeapon WeaponOf() { return State.Look.WeaponShown(); }

        /// <summary>Show a weapon ("none": empty-handed). Look only; false if the id is unknown, it isn't bought and no mastery
        /// outfit with a part worn comes with it (that one is free). In a mastery outfit the pick stands in for its own.</summary>
        public bool SetWeapon(string id)
        {
            var w = CharacterLooks.FindWeapon(id);
            if (w == null) return false;
            var whole = OutfitOf();
            bool bought = OwnsCosmetic(CosmeticDef.WeaponPrefix + w.Id);
            foreach (var o in State.Look.Bringing())
                if (o.Holds == w.Id && (!bought || o == whole)) return HoldFrom(o.Id); // back to what the outfit comes with
            if (!bought) return false;
            State.Look.Weapon = w == CharacterLooks.Weapons[0] ? null : w.Id;
            State.Look.HoldOwn();
            return true;
        }

        /// <summary>Show the tool (or weapon) a mastery outfit comes with. False unless a part of it is worn.</summary>
        public bool HoldFrom(string outfitId)
        {
            var o = CharacterLooks.FindOutfit(outfitId);
            if (o == null || o.Holds == null || !State.Look.Wears(o)) return false;
            State.Look.Hold(o);
            return true;
        }

        /// <summary>Back to the default outfit, weapon and colours.</summary>
        public void ResetLook() { State.Look.Reset(); }
    }
}
