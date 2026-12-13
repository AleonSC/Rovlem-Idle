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

        /// <summary>Seconds per action for a node after mastery, shop boosts, gloves, jewellery and quest rewards. Quest nodes always take their base time.</summary>
        public double ActionSeconds(NodeDef node) { return ActionSeconds(node, true); }

        /// <summary>As <see cref="ActionSeconds(NodeDef)"/>; withOvertime false leaves out overtime (it runs out, so
        /// anything sized for a whole day, like daily tasks, uses the lasting speed).</summary>
        public double ActionSeconds(NodeDef node, bool withOvertime)
        {
            if (node.QuestId != null) return node.ActionSeconds;
            double m = Mastery.ActionTimeMultiplier(State.Skill(node.SkillId).MasteryLevel(node.Id));
            var b = Boosts(node.SkillId);
            if (!withOvertime) b.Overtime = false;
            if (node.Plot) { b.Workers = 1; b.Overtime = false; } // farmhands harvest plots (Game.Farm.cs): they don't make crops grow
            double gloves = 1 + Gloves.Value(Content, State, node.SkillId, GlovePerk.Swift);
            double band = 1 + Jewellery.Bonus(Content, State, node.SkillId, JewelKind.Speed);
            return node.ActionSeconds * m / (b.SpeedMultiplier * gloves * band * (1 + Quests.SpeedBonus(Content, State, node.SkillId)));
        }

        /// <summary>
        /// Share of a completed action's XP and mastery that is yours: hired workers (and their overtime) only add items,
        /// so each action gives 1 / <see cref="SkillBoosts.WorkerPower"/> of the node's XP. XP per hour stays what you
        /// would earn alone, while items per hour grow with the crew. 1 for quest nodes and farm plots (no workers).
        /// </summary>
        public double XpShare(NodeDef node)
        {
            if (node.QuestId != null || node.Plot) return 1;
            return 1 / Boosts(node.SkillId).WorkerPower;
        }

        /// <summary>XP one completed action of this node gives now (before pet, outfit, jewellery and totem bonuses).</summary>
        public double XpPerAction(NodeDef node) { return node.Xp * XpShare(node); }

        /// <summary>Your stealth on a Thieving mark (<see cref="Lemrov.Stealth"/>): level + mastery of it + stealth items.</summary>
        public int StealthOn(NodeDef node) { return Lemrov.Stealth.Of(Content, State, node); }

        /// <summary>Thieving success chance on a mark now, before the Slippery gloves (<see cref="TheftDef.Chance"/>).</summary>
        public double TheftChance(NodeDef node) { return node.Theft == null ? 1 : TheftDef.Chance(node, StealthOn(node)); }

        /// <summary>Chance a recipe keeps its inputs: mastery plus the shop's Thrift (0 for gathering).</summary>
        public double KeepChance(NodeDef node)
        {
            if (node.Inputs.Count == 0 || node.QuestId != null) return 0; // quest nodes ignore the shop, as for speed
            int m = State.Skill(node.SkillId).MasteryLevel(node.Id);
            return Math.Min(1, Mastery.PreserveChance(m) + Boosts(node.SkillId).KeepChance + Gloves.Value(Content, State, node.SkillId, GlovePerk.Keep));
        }

        /// <summary>Chance to double an action's output: mastery plus the shop's Surplus.</summary>
        public double DoubleChance(NodeDef node)
        {
            if (node.QuestId != null) return 0; // quest nodes ignore the shop (and have no mastery)
            int m = State.Skill(node.SkillId).MasteryLevel(node.Id);
            return Math.Min(1, Mastery.DoubleChance(m) + Boosts(node.SkillId).DoubleChance + Gloves.Value(Content, State, node.SkillId, GlovePerk.Double)
                + (node.Theft != null ? Lemrov.Stealth.DoubleBonus(node, StealthOn(node)) : 0));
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
            if (!State.Bank.Has(ItemIds.Coins, cost)) return "Need " + Util.Format.Compact(cost - State.Coins) + " more coins";
            foreach (var m in u.Materials)
            {
                long have = State.Bank.Count(m.ItemId);
                if (!State.Bank.Has(m.ItemId, m.Count)) return "Need " + Util.Format.Whole(m.Count - have) + " more " + Util.Format.Plural(Content.ItemName(m.ItemId), m.Count - have);
            }
            return null;
        }

        /// <summary>Whether the shop flags this upgrade as NEW: it can be bought now and isn't know-how (open from the start,
        /// so it would always be flagged). Other repeatables (Thrift, Surplus) are NEW only until their first level, or
        /// they would nag every time you could afford one more.</summary>
        public bool IsNewInShop(string upgradeId)
        {
            var u = Content.Upgrade(upgradeId);
            if (u == null || u.Kind == UpgradeKind.Efficiency) return false;
            if (u.Repeatable && State.UpgradeLevel(u.Id) > 0) return false;
            return CanBuy(upgradeId) == null;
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
            if (u.Requires != null && State.UpgradeLevel(u.Requires) <= 0) return "Requires " + Content.Upgrade(u.Requires).Name;
            if (State.Level(u.SkillId) < u.LevelRequired) return "Requires " + Content.Skill(u.SkillId).Name + " level " + u.LevelRequired;
            return Ranks.HireLock(Content, State, u);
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

        // ---------------- Skilling outfits ----------------

        /// <summary>Null if this outfit can be bought now, else why not.</summary>
        public string CanBuyOutfit(string itemId)
        {
            var it = Content.Item(itemId);
            if (it == null || it.Outfit == null) return "Not for sale";
            if (OutfitsOwned(itemId) > 0) return "You already have one";
            if (!State.Bank.Has(ItemIds.Coins, it.Outfit.Cost)) return "Need " + Util.Format.Compact(it.Outfit.Cost - State.Coins) + " more coins";
            return null;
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
        public string CanBuyGloves(string itemId)
        {
            var it = Content.Item(itemId);
            if (it == null || it.Glove == null) return "Not for sale";
            if (GlovesOwned(itemId) > 0) return "You already have a pair";
            if (State.Level(it.Glove.SkillId) < Gloves.Level) return "Reach level " + Gloves.Level + " " + Content.Skill(it.Glove.SkillId).Name;
            if (!State.Bank.Has(ItemIds.Coins, it.Glove.Cost)) return "Need " + Util.Format.Compact(it.Glove.Cost - State.Coins) + " more coins";
            return null;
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

        /// <summary>How many of a pair of gloves you own: in the bank, worn, or held by a loadout.</summary>
        public long GlovesOwned(string itemId)
        {
            return State.Bank.Count(itemId) + (Gear.Worn(State, EquipSlot.Gloves) == itemId ? 1 : 0) + HeldCount(itemId);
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
        public string CanBuyOvertime(string skillId)
        {
            var sk = Content.Skill(skillId);
            if (sk != null && sk.HasPlots) return "Crops grow at their own pace: no overtime";
            if (Boosts(skillId).Hired == 0) return "Hire a worker first";
            if (State.OvertimeLeft(skillId) + GameRules.OvertimeShiftSeconds > GameRules.OvertimeMaxSeconds + 1e-6)
                return "Up to " + (int)(GameRules.OvertimeMaxSeconds / 3600) + "h can be booked";
            long cost = OvertimeCost(skillId);
            if (!State.Bank.Has(ItemIds.Coins, cost)) return "Need " + Util.Format.Compact(cost - State.Coins) + " more coins";
            return null;
        }

        public bool BuyOvertime(string skillId, out string reason)
        {
            reason = CanBuyOvertime(skillId);
            if (reason != null) return false;
            long cost = OvertimeCost(skillId);
            State.Bank.TryRemove(ItemIds.Coins, cost);
            State.Overtime[skillId] = State.OvertimeLeft(skillId) + GameRules.OvertimeShiftSeconds;
            State.Stats.Add(Stat.CoinsSpent, cost);
            State.Stats.Add(Stat.OvertimeCoins, cost);
            State.Stats.Add(Stat.OvertimeShifts, 1);
            return true;
        }

        /// <summary>Uses up overtime while the skill is trained. Raises OvertimeEnded when it runs out.</summary>
        internal void SpendOvertime(string skillId, double seconds)
        {
            double left = State.OvertimeLeft(skillId);
            if (left <= 0 || seconds <= 0) return;
            left -= seconds;
            if (left > 1e-9) { State.Overtime[skillId] = left; return; }
            State.Overtime.Remove(skillId);
            if (OvertimeEnded != null) OvertimeEnded(skillId);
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
            if (c.IsDefault) State.Cosmetics.Equipped.Remove(c.Slot);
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
        public LookOption LookOf(LookPart part)
        {
            string id;
            State.Look.Picked.TryGetValue(part, out id);
            return CharacterLooks.Find(part, id) ?? CharacterLooks.Default(part);
        }

        /// <summary>Pick a colour for a part. Free; false if the id is unknown.</summary>
        public bool SetLook(LookPart part, string optionId)
        {
            var o = CharacterLooks.Find(part, optionId);
            if (o == null) return false;
            if (o == CharacterLooks.Default(part)) State.Look.Picked.Remove(part);
            else State.Look.Picked[part] = o.Id;
            return true;
        }

        /// <summary>The outfit the character wears (the default when unset or unknown).</summary>
        public Outfit OutfitOf()
        {
            return CharacterLooks.FindOutfit(State.Look.Outfit) ?? CharacterLooks.Outfits[0];
        }

        /// <summary>Wear an outfit. Free; false if the id is unknown. Colours are kept.</summary>
        public bool SetOutfit(string id)
        {
            var o = CharacterLooks.FindOutfit(id);
            if (o == null) return false;
            State.Look.Outfit = o == CharacterLooks.Outfits[0] ? null : o.Id;
            return true;
        }

        /// <summary>The weapon the character shows (the default when unset or unknown). Look only.</summary>
        public LookWeapon WeaponOf()
        {
            return CharacterLooks.FindWeapon(State.Look.Weapon) ?? CharacterLooks.Weapons[0];
        }

        /// <summary>Show a weapon ("none": empty-handed). Free, look only; false if the id is unknown.</summary>
        public bool SetWeapon(string id)
        {
            var w = CharacterLooks.FindWeapon(id);
            if (w == null) return false;
            State.Look.Weapon = w == CharacterLooks.Weapons[0] ? null : w.Id;
            return true;
        }

        /// <summary>Back to the default outfit, weapon and colours.</summary>
        public void ResetLook() { State.Look.Picked.Clear(); State.Look.Outfit = null; State.Look.Weapon = null; }
    }
}
