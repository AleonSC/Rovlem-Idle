using System;
using System.Collections.Generic;
using System.Globalization;
using Lemrov.Util;

namespace Lemrov
{
    // Full pages, one builder per kind, and the topic pages.
    public sealed partial class Wiki
    {
        NodeDef FindNode(string id)
        {
            foreach (var s in c.SkillList) { var n = s.Node(id); if (n != null) return n; }
            return null;
        }

        /// <summary>A "Current …" row (yours, with level, proficiency and shop) with the base value under it.</summary>
        static void AddCurrent(WikiSection sec, string label, string current, string baseValue)
        {
            sec.Add(label, current);
            sec.Lines[sec.Lines.Count - 1].Base = baseValue;
        }

        /// <summary>"×2–4  ·  30% chance  ·  Common", or "×3  ·  always".</summary>
        static string DropText(Drop d)
        {
            var r = Rarity.Of(d);
            return Format.Qty(d) + (r == DropRarity.Always ? "  ·  always" : "  ·  " + Format.Percent(d.Chance) + " chance  ·  " + Rarity.Name(r));
        }

        /// <summary>The item page's lines for anything you wear: outfits, gloves, stealth gear, jewellery and combat gear.</summary>
        void GearLines(WikiSection o, ItemDef it, Game g)
        {
            var st = g.State;
            if (it.Outfit != null)
            {
                bool on = Gear.Worn(st, EquipSlot.Body) == it.Id;
                o.Add("Outfit", Outfits.Describe(c, it.Outfit) + (on ? "  ·  you're wearing it" : ""), Find(WikiKind.Skill, it.Outfit.SkillId), on ? ToneGood : 0);
                o.Add("Price", Format.Compact(it.Outfit.Cost) + "g in the shop");
            }
            else if (it.Glove != null)
            {
                bool on = Gear.Worn(st, EquipSlot.Gloves) == it.Id;
                o.Add("Perk", Gloves.Describe(it.Glove) + "  ·  " + c.Skill(it.Glove.SkillId).Name + (on ? "  ·  you're wearing them" : ""), Find(WikiKind.Skill, it.Glove.SkillId), on ? ToneGood : 0);
                o.Add("Price", Format.Compact(it.Glove.Cost) + "g in the shop at level " + Gloves.Level, null, st.Level(it.Glove.SkillId) >= Gloves.Level ? 0 : ToneBad);
            }
            else if (it.HeldTool != null)
            {
                bool on = g.GearSetItem(it.HeldTool.SkillId, HeldTools.Slot) == it.Id;
                o.Add("While worn", HeldTools.Describe(c, it.HeldTool) + (on ? "  ·  in your " + c.Skill(it.HeldTool.SkillId).Name + " gear set" : ""), Find(WikiKind.Skill, it.HeldTool.SkillId), on ? ToneGood : 0);
                o.Add("Price", Format.Compact(it.HeldTool.Cost) + "g and " + it.HeldTool.Bars + " " + c.ItemName("bar_" + it.HeldTool.Material) + "s in the shop at level " + it.Equip.Level,
                    null, st.Level(it.HeldTool.SkillId) >= it.Equip.Level ? 0 : ToneBad);
            }
            else if (it.Stealth > 0)
            {
                bool on = Stealth.Wearing(st, it.Id);
                o.Add("Stealth", Stealth.Describe(it) + (on ? "  ·  you're wearing it" : ""), Find(WikiKind.Skill, Stealth.SkillId), on ? ToneGood : 0);
                o.Add("Worn on", Gear.SlotName(it.Equip.Slot) + "  ·  " + Gear.Requirement(c, it.Equip), null, Gear.CanWear(c, st, it.Id) == null ? 0 : ToneBad);
            }
            else if (it.Jewel != null)
            {
                bool on = Gear.Worn(st, it.Equip.Slot) == it.Id;
                o.Add("Bonus", Jewellery.Describe(c, it.Jewel) + (on ? "  ·  you're wearing it" : ""), null, on ? ToneGood : 0);
                o.Add("Worn on", Gear.SlotName(it.Equip.Slot) + ", in any gear set");
            }
            else if (it.Equip != null)
            {
                var e = it.Equip;
                o.Add("Worn on", Gear.SlotName(e.Slot) + (Gear.Worn(st, e.Slot) == it.Id ? "  ·  you're wearing it" : ""), null, Gear.Worn(st, e.Slot) == it.Id ? ToneGood : 0);
                o.Add("Bonuses", Gear.Describe(e));
                if (e.Set != null)
                {
                    bool full = ArmourSet.Full(c, st) == e.Set;
                    o.Add("Set bonus", e.Set.Describe(st) + ", while you fight with " + c.Skill(e.SkillId).Name, null, full ? ToneGood : 0);
                    foreach (var p in e.Set.Pieces) if (p != it.Id) o.Add("Set piece", c.Item(p).Name + (Gear.Worn(st, c.Item(p).Equip.Slot) == p ? "  ·  you're wearing it" : ""), Find(WikiKind.Item, p));
                }
                if (e.ArmourTier > 0)
                    o.Add("Armour tier", e.ArmourTier + ": your helmet, body and legs tiers, averaged, against the tier a monster suggests (yours: "
                        + ArmourTiers.Of(c, st) + ")");
                string armourStyle = Gear.ArmourStyle(e);
                if (armourStyle != null) o.Add("Made for", (c.Skill(armourStyle) != null ? c.Skill(armourStyle).Name : armourStyle) + ": its accuracy and max hit only count with that style; its defence always does", Find(WikiKind.Skill, armourStyle));
                if (e.Slot == EquipSlot.Weapon && c.Skill(e.SkillId) != null)
                    o.Add("Combat style", c.Skill(e.SkillId).Name + ": " + Format.Seconds(CombatStyle.AttackSeconds(e.SkillId, st.Level(e.SkillId))) + " attacks at your level, ×"
                        + CombatStyle.DamageMultiplier(e.SkillId).ToString("0.##", CultureInfo.InvariantCulture) + " max hit", Find(WikiKind.Skill, e.SkillId));
                if (e.NoAmmo)
                    o.Add("Tier 0", e.SkillId == SkillIds.Melee ? "a starter weapon: one of each, dropped by Training Yard dummies, never crafted"
                        : "needs no " + (e.SkillId == SkillIds.Magic ? "glyphs" : "arrows") + ", but gets no ammo bonus, so it hits weaker. Dropped by Training Yard dummies, one of each");
                o.Add("Requires", Gear.Requirement(c, e), e.SkillId != null ? Find(WikiKind.Skill, e.SkillId) : null, Gear.CanWear(c, st, it.Id) == null ? 0 : ToneBad);
            }
        }

        void ItemPage(WikiPage p, ItemDef it, Game g)
        {
            var st = g.State;
            p.Summary = it.Id == ItemIds.Coins
                ? "The currency. Earned by selling items and spent in the shop."
                : it.Outfit != null ? it.Name + " is a skilling outfit from the " + c.Skill(it.Outfit.SkillId).Name + " shop: one item that fills your head, body and legs slots."
                : it.Glove != null ? it.Name + " are skill gloves from the " + c.Skill(it.Glove.SkillId).Name + " shop, sold once you reach level " + Gloves.Level + " " + c.Skill(it.Glove.SkillId).Name + "."
                : it.HeldTool != null ? it.Name + " is a " + c.Skill(it.HeldTool.SkillId).Name + " tool from its shop: wear it in the weapon slot of your " + c.Skill(it.HeldTool.SkillId).Name + " gear set. Only the one you wear counts."
                : it.Id == Burning.RingId ? it.Name + " is a rare find in a Charcoal Patch: wear it in the ring slot of your Cooking gear set and dishes burn less often."
                : it.Jewel != null ? it.Name + " is skilling jewellery made in Crafting: wear it in the " + Gear.SlotName(it.Equip.Slot).ToLowerInvariant() + " slot of any gear set."
                : it.Stealth > 0 ? it.Name + " is stealth gear: worn " + (Totems.IsPocket(it.Equip.Slot) ? "in a pocket" : "in the " + Gear.SlotName(it.Equip.Slot).ToLowerInvariant() + " slot of your Thieving gear set") + ", it adds " + it.Stealth + " stealth on every Thieving job. A rare find, one at most."
                : it.Equip != null ? it.Name + " is gear you can wear in combat (" + Gear.SlotName(it.Equip.Slot).ToLowerInvariant() + " slot)."
                : it.Name + " is " + Format.Article(it.Category.ToString().ToLowerInvariant()) + " item" + (it.Heal > 0 ? " you can eat in combat." : it.Stature > 0 ? ": a tea you drink while thieving to restore Stature." : ".");

            p.Flavour = it.Description;
            p.PlainSummary = it.Id != ItemIds.Coins && it.Outfit == null && it.Glove == null && it.HeldTool == null && it.Id != Burning.RingId
                && it.Jewel == null && it.Stealth <= 0 && it.Equip == null && it.Heal <= 0 && it.Stature <= 0;
            var o = p.NewSection("Overview");
            o.Add("Category", it.Category.ToString());
            if (it.Category != ItemCategory.Currency) o.Add("Sells for", it.SellValue + "g each");
            if (it.Heal > 0) AddCurrent(o, "Heals", Format.Whole(PlayerHealth.FoodHeal(c, st, it)) + " HP when eaten in combat", it.Heal + " HP");
            if (it.Stature > 0) o.Add("Restores", it.Stature + " Stature when drunk while thieving");
            if (it.Totem != null)
            {
                var pi = Totems.PocketOf(st, it.Id);
                var pk = pi != null ? Totems.Stack(st, pi.Value) : null;
                bool on = pk != null && Totems.ActiveSlot(g.Content, st, it.Totem.Kind) == pi;
                o.Add("Totem", Totems.Describe(it.Totem) + (pk != null ? "  ·  " + Format.Whole(pk.Count) + " in " + Totems.PocketName(pi.Value).ToLowerInvariant()
                    + (on ? ", active, " + Format.Whole(pk.Charges) + " left" : ", waiting") : ""), null, on ? ToneGood : 0);
            }
            if (it.Potion != null)
            {
                var slot = Potions.Slot(st, it.Potion.Kind);
                bool open = slot != null && slot.ItemId == it.Id && slot.Doses > 0;
                o.Add(it.Potion.Philter ? "Philter" : "Potion", Potions.Describe(it.Potion) + (open ? "  ·  on your belt, " + Format.Whole(slot.Doses) + " left" : ""), null, open ? ToneGood : 0);
            }
            if (it.Incense != null)
            {
                bool lit = st.Censer.ItemId == it.Id && st.Censer.Actions > 0;
                o.Add("Incense", Incense.Describe(it.Incense) + (lit ? "  ·  burning, " + Format.Whole(st.Censer.Actions) + " left" : ""), Find(WikiKind.Skill, Devotion.SkillId), lit ? ToneGood : 0);
            }
            if (it.ShopPrice > 0 && c.Skill(it.ShopSkill) != null) o.Add("Price", it.ShopPrice + "g each in the " + c.Skill(it.ShopSkill).Name + " shop", Find(WikiKind.Skill, it.ShopSkill));
            if (it.Arrow != null)
            {
                bool firing = Arrows.Firing(g.Content, st) == it;
                o.Add("Arrow", Arrows.Describe(it.Arrow) + "  ·  Archery Lv " + it.Arrow.Level + (firing ? "  ·  your bow is firing these" : ""), null,
                    firing ? ToneGood : st.Level(SkillIds.Ranged) >= it.Arrow.Level ? 0 : ToneBad);
            }
            GearLines(o, it, g);
            long owned = st.Bank.Count(it.Id);
            o.Add("In your bank", Format.Whole(owned) + (owned > 0 && it.SellValue > 0 && it.Category != ItemCategory.Currency ? "  (worth " + Format.Compact(owned * it.SellValue) + "g)" : ""), null, owned > 0 ? ToneGood : 0);
            o.Add("Obtained in total", Format.Whole(st.Stats.Get(Stat.ItemGained(it.Id))));
            double sold = st.Stats.Get(Stat.ItemSold(it.Id));
            if (sold > 0) o.Add("Sold in total", Format.Whole(sold));
            double searched = st.Stats.Get(Stat.ItemSearched(it.Id));
            if (searched > 0) o.Add("Searched in total", Format.Whole(searched));
            bool found = Completion.HasItem(st, it.Id);
            o.Add("Completion log", found ? "Found" : "Not found yet", null, found ? ToneGood : ToneBad);

            SourcesSection(p, it, g);

            var uses = new WikiSection("Used for");
            foreach (var s in c.SkillList)
                foreach (var n in s.Nodes)
                {
                    foreach (var i in n.Inputs)
                        if (i.ItemId == it.Id && !UsesMaterial(n, it.Id))
                            uses.Add(s.Name + ": " + n.Name, "needs " + i.Count + " per action  ·  Lv " + n.LevelRequired, Find(WikiKind.Node, n.Id));
                    foreach (var mo in n.Materials)
                        if (mo.ItemId == it.Id)
                            uses.Add(s.Name + ": " + n.Name, n.Inputs[0].Count + " per action, makes " + mo.Yield + "x  ·  Lv " + n.LevelRequired, Find(WikiKind.Node, n.Id));
                    if (n.Seed == it.Id)
                        uses.Add(s.Name + ": " + n.Name, "planted in a plot, 1 per crop  ·  Lv " + n.LevelRequired, Find(WikiKind.Node, n.Id));
                }
            foreach (var beast in Bait.Beasts(c, it.Id))
                uses.Add("Hunter: bait for " + beast.Name, BaitText() + "  ·  Lv " + beast.LevelRequired, Find(WikiKind.Node, beast.Id), st.BaitOn.Contains(beast.Id) ? ToneGood : 0);
            var bin = Composting.For(it.Id);
            if (bin != null) uses.Add("Compost bin", bin.Count + " make 1 compost  ·  the strip under Farming's field", Find(WikiKind.Item, Composting.ItemId));
            if (it.Id == Composting.ItemId)
                uses.Add("Farming: plots", "with Auto-compost on, each planting takes 1 and that harvest gives +" + Format.Percent(GameRules.CompostBonus) + " crops", Find(WikiKind.Skill, "farming"));
            foreach (var god in c.GodList)
            {
                var off = god.Offering(it.Id);
                if (off != null)
                    uses.Add("Devotion: offering to " + god.Name, "+" + Format.Whole(off.Favor) + " favor a burn on a Kindling Pyre (more on bigger pyres)  ·  one per burn  ·  Devotion Lv " + god.Level,
                        Find(WikiKind.Skill, Devotion.SkillId), st.Level(Devotion.SkillId) >= god.Level ? 0 : ToneBad);
            }
            foreach (var u in c.UpgradeList)
                foreach (var m in u.Materials)
                    if (m.ItemId == it.Id)
                        uses.Add("Shop: " + u.Name, m.Count + " needed  ·  " + c.Skill(u.SkillId).Name + " Lv " + u.LevelRequired,
                            Find(WikiKind.Upgrade, u.Id), st.UpgradeLevel(u.Id) > 0 ? ToneGood : 0);
            foreach (var sp in c.SpellList)
                foreach (var gl in sp.Glyphs)
                    if (gl.ItemId == it.Id)
                        uses.Add("Sorcery: " + sp.Name, gl.Count + " per cast  ·  Sorcery Lv " + sp.Level, Find(WikiKind.Skill, SkillIds.Magic),
                            st.Level(SkillIds.Magic) >= sp.Level ? 0 : ToneBad);
            RankUses(uses, it.Id, g);
            foreach (var q in c.QuestList)
                foreach (var step in q.Steps)
                {
                    var ql = Find(WikiKind.Quest, q.Id);
                    int qTone = Quests.IsDone(st, q.Id) ? ToneGood : 0;
                    foreach (var i in step.Items)
                        if (i.ItemId == it.Id) uses.Add("Quest: " + q.Name, "hand in " + Format.Whole(i.Count) + "  ·  " + step.Objective, ql, qTone);
                    if (step.Node != null)
                        foreach (var i in step.Node.Inputs)
                            if (i.ItemId == it.Id) uses.Add("Quest: " + q.Name, "needs " + i.Count + " per action at " + step.Node.Name + "  ·  " + step.Count + " actions", ql, qTone);
                }
            if (it.Arrow != null) uses.Add("Archery: ammo", "a bow fires the arrow you picked, or the best you have, one per shot  ·  Archery Lv " + it.Arrow.Level, Find(WikiKind.Skill, SkillIds.Ranged),
                st.Level(SkillIds.Ranged) >= it.Arrow.Level ? 0 : ToneBad);
            if (it.Potion != null) uses.Add(Potions.KindName(it.Potion.Kind) + (it.Potion.Philter ? " philter" : " potion"), "put it on the potion belt (top bar): " + Potions.Describe(it.Potion));
            if (it.Dedication != null) uses.Add("Altar", "dedicate it to your patron in Devotion (level " + Devotion.AltarLevel + "): +" + Format.Whole(it.Dedication.Favor)
                + " favor and a " + Format.Duration(it.Dedication.RiteHours * 3600) + " Rite (blessing at Tier III)", Find(WikiKind.Skill, Devotion.SkillId));
            if (it.Incense != null) uses.Add("Incense", "light it in Devotion's censer: " + Incense.Describe(it.Incense), Find(WikiKind.Skill, Devotion.SkillId));
            if (it.Totem != null) uses.Add("XP boost", "wear the stack in a gear pocket (Gear window or bank): " + Totems.Describe(it.Totem));
            if (it.Outfit != null) uses.Add("Skilling outfit", Outfits.Describe(c, it.Outfit) + "  ·  wear it in your " + c.Skill(it.Outfit.SkillId).Name + " gear set (Gear window or bank)", Find(WikiKind.Skill, it.Outfit.SkillId));
            else if (it.Glove != null) uses.Add("Skill gloves", Gloves.Describe(it.Glove) + "  ·  wear them in your " + c.Skill(it.Glove.SkillId).Name + " gear set (Gear window or bank)", Find(WikiKind.Skill, it.Glove.SkillId));
            else if (it.HeldTool != null) uses.Add("Held tool", HeldTools.Describe(c, it.HeldTool) + "  ·  wear it in your " + c.Skill(it.HeldTool.SkillId).Name + " gear set's weapon slot (Gear window or bank)", Find(WikiKind.Skill, it.HeldTool.SkillId));
            else if (it.Jewel != null) uses.Add("Skilling jewellery", Jewellery.Describe(c, it.Jewel) + "  ·  wear it in the gear set of a skill it helps (Gear window or bank)");
            else if (it.Stealth > 0) uses.Add("Stealth gear", Stealth.Describe(it) + " (Gear window or bank; Sell all keeps it)",
                Find(WikiKind.Skill, Stealth.SkillId), Stealth.Wearing(st, it.Id) ? ToneGood : 0);
            else if (it.Equip != null) uses.Add("Combat gear", Gear.Describe(it.Equip) + "  ·  Gear window, bank or Combat → Gear");
            if (it.Stature > 0) uses.Add("Thieving tea", "restores " + it.Stature + " Stature" + (st.TeaItemId == it.Id ? "  ·  your current tea" : "  ·  drunk below " + (int)(GameRules.TeaThreshold * 100) + "% Stature"),
                Find(WikiKind.Skill, "thieving"), st.TeaItemId == it.Id ? ToneGood : 0);
            if (it.Heal > 0) uses.Add("Combat food", "heals " + Format.Whole(PlayerHealth.FoodHeal(c, st, it)) + " HP" + (st.FoodItemId == it.Id ? "  ·  your current food" : ""), null, st.FoodItemId == it.Id ? ToneGood : 0);
            if (it.Id == ItemIds.Coins)
                uses.Add("Shop upgrades", c.UpgradeList.Count + " upgrades: workers, tools, encyclopedias, thrift, surplus and foremen");
            if (it.Contents != null) uses.Add("Search it", "from the bank: no skill or level needed, each one is used up");
            if (uses.Lines.Count > 0) p.Sections.Add(uses);

            if (it.Contents != null)
            {
                var inside = new WikiSection("Searching one gives");
                foreach (var d in it.Contents) inside.Add(ItemName(d.ItemId), DropText(d), Find(WikiKind.Item, d.ItemId));
                p.Sections.Add(inside);
            }
        }

        // "Where to get it" on an item page.
        void SourcesSection(WikiPage p, ItemDef it, Game g)
        {
            var c = g.Content;
            var st = g.State;
            var from = new WikiSection("Where to get it");
            bool unfound = false; // a hidden node gives it, and this player hasn't found that node
            if (it.Outfit != null) from.Add("Shop: " + c.Skill(it.Outfit.SkillId).Name, Format.Compact(it.Outfit.Cost) + "g", Find(WikiKind.Skill, it.Outfit.SkillId));
            if (it.Glove != null) from.Add("Shop: " + c.Skill(it.Glove.SkillId).Name, Format.Compact(it.Glove.Cost) + "g at level " + Gloves.Level, Find(WikiKind.Skill, it.Glove.SkillId));
            if (it.HeldTool != null) from.Add("Shop: " + c.Skill(it.HeldTool.SkillId).Name, Format.Compact(it.HeldTool.Cost) + "g and " + it.HeldTool.Bars + " bars at level " + it.Equip.Level, Find(WikiKind.Skill, it.HeldTool.SkillId));
            bool burnt = it.Id == Burning.ItemId;
            if (burnt) from.Add("Cooking: any dish that burns", "the burn chance shrinks with your Cooking level and the recipe's proficiency", Find(WikiKind.Skill, "cooking"));
            foreach (var s in c.SkillList)
                foreach (var n in s.Nodes)
                {
                    if (!Cartography.Known(st, n)) // hidden, not found yet
                    {
                        if (n.Outputs.Exists(d => d.Gives(it.Id))) unfound = true;
                        continue;
                    }
                    if (n.SiftsSeeds) { SiftSource(from, s, n, it, g); continue; }
                    if (burnt && n.Burns) continue; // one row above, not one per dish
                    // Your chances: foraging with the junk at your proficiency (ForageDef.Loot), dishes after burning.
                    var loot = n.Burns ? Burning.Loot(n, n.Outputs, Burning.Chance(st, n)) : ForageDef.Loot(n, st.Skill(s.Id).ProficiencyLevel(n.Id));
                    foreach (var d in loot)
                        if (d.ItemId == it.Id && d.Label == null) // a labelled random drop ("Random fish") isn't a source of its icon item
                            from.Add(s.Name + ": " + n.Name, "Lv " + n.LevelRequired + "  ·  " + DropText(d) + (n.Forage != null || n.Burns ? " for you" : "") + "  ·  " + Format.Seconds(n.ActionSeconds),
                                Find(WikiKind.Node, n.Id), st.Level(s.Id) >= n.LevelRequired ? 0 : ToneBad);
                }
            foreach (var m in c.MonsterList)
                foreach (var d in m.Drops)
                    if (d.ItemId == it.Id) from.Add("Dropped by " + m.Name, DropText(d), Find(WikiKind.Monster, m.Id));
            foreach (var dn in c.DungeonList)
                foreach (var full in new[] { true, false })
                    foreach (var d in full ? dn.Chest : dn.SmallChest)
                        if (d.ItemId == it.Id) from.Add(dn.Name + (full ? " chest" : " small chest"), DropText(d) + "  ·  " + (full ? "a run with its boss" : "a run without its boss"), null, Dungeons.IsOpen(st, dn) ? 0 : ToneBad);
            if (it.Id == Slayer.Charm) from.Add("Slayer page", GameRules.SlayerCharmPoints + " " + Slayer.PointsName, Find(WikiKind.Skill, SkillIds.Slayer), g.OwnsSlayerCharm ? ToneGood : 0);
            foreach (var box in c.ItemList)
                if (box.Contents != null)
                    foreach (var d in box.Contents)
                        if (d.ItemId == it.Id) from.Add("Searching a " + box.Name, DropText(d) + "  ·  from the bank", Find(WikiKind.Item, box.Id));
            foreach (var q in c.QuestList)
            {
                var ql = Find(WikiKind.Quest, q.Id);
                int qTone = Quests.IsDone(st, q.Id) ? ToneGood : 0;
                foreach (var i in q.Reward.Items)
                    if (i.ItemId == it.Id) from.Add("Quest: " + q.Name, Format.Whole(i.Count) + "x  ·  reward for finishing it", ql, qTone);
                var qp = Quests.Progress(st, q.Id);
                foreach (var step in q.Steps)
                {
                    foreach (var ch in step.Choices)
                        foreach (var i in ch.Reward.Items)
                            if (i.ItemId == it.Id)
                                from.Add("Quest: " + q.Name, Format.Whole(i.Count) + "x  ·  only if you choose \"" + ch.Label + "\"", ql,
                                    qp != null && qp.Choice != null ? (qp.Choice == ch.Id ? ToneGood : ToneBad) : 0);
                    if (step.Boss != null)
                        foreach (var d in step.Boss.Drops)
                            if (d.ItemId == it.Id) from.Add("Quest: " + q.Name, "dropped by " + step.Boss.Name + "  ·  " + DropText(d), ql, qTone);
                    if (step.Node != null)
                        foreach (var qo in step.Node.Outputs)
                            if (qo.ItemId == it.Id) from.Add("Quest: " + q.Name, step.Node.Name + "  ·  " + DropText(qo), ql, qTone);
                }
            }
            if (it.Id == Composting.ItemId)
                foreach (var cr in Composting.Recipes)
                    from.Add("Compost bin: " + cr.Count + " × " + ItemName(cr.ItemId), "makes 1 at once, no XP  ·  the strip under Farming's field", Find(WikiKind.Item, cr.ItemId));
            if (it.Id == ItemIds.Coins) from.Add("Selling items", "Shop → Sell, or from the bank");
            // Only a hidden place gives it (honeycomb): say how to look for it, not where it is.
            if (from.Lines.Count == 0 && unfound) from.Add("A hidden place", "chart the map to find it", Find(WikiKind.Skill, Cartography.SkillId));
            if (from.Lines.Count > 0) p.Sections.Add(from);
        }

        // Sift Weeds splits its seed chance over the crops you can plant, so the static share is wrong:
        // show your chance now, or when the seed's crop isn't open yet, that it comes once it is.
        void SiftSource(WikiSection from, SkillDef s, NodeDef n, ItemDef it, Game g)
        {
            NodeDef crop = null;
            foreach (var cn in Sifting.Crops(g.Content)) if (cn.Seed == it.Id) crop = cn;
            if (crop == null) return;
            string head = s.Name + ": " + n.Name, tail = "  ·  " + Format.Seconds(n.ActionSeconds);
            var link = Find(WikiKind.Node, n.Id);
            bool canSift = g.State.Level(s.Id) >= n.LevelRequired;
            foreach (var d in Sifting.Loot(g))
                if (d.ItemId == it.Id)
                {
                    from.Add(head, "Lv " + n.LevelRequired + "  ·  " + DropText(d) + " for you" + tail, link, canSift ? 0 : ToneBad);
                    return;
                }
            from.Add(head, "Lv " + n.LevelRequired + "  ·  once you can plant " + crop.Name + tail, link, ToneBad);
        }

        // ---------------- Topics ----------------

        void TopicPage(WikiPage p, string id, Game g)
        {
            if (id == ProficiencyTopic) { ProficiencyTopicPage(p, g); return; }
            SkillKind kind;
            try { kind = (SkillKind)Enum.Parse(typeof(SkillKind), id, true); }
            catch (ArgumentException) { return; }
            var st = g.State;
            var how = p.NewSection("How it works");
            switch (kind)
            {
                case SkillKind.Gathering:
                    p.Summary = "Gathering skills take resources from nodes (trees, rocks, fishing spots) without using anything up. Everything goes to the bank.";
                    how.Add("Nodes", "pick one on the skill's page; it repeats until you stop it");
                    how.Add("Levels", "higher-level nodes give rarer resources and more XP");
                    how.Add("Proficiency", "each node has its own proficiency: faster actions and a chance of double output", Find(WikiKind.Topic, ProficiencyTopic));
                    how.Add("Used for", "processing skills turn what you gather into bars, food and gear");
                    break;
                case SkillKind.Processing:
                    p.Summary = "Processing skills turn items from your bank into new items (bars, food, gear). Each recipe uses up its inputs every action.";
                    how.Add("Recipes", "each one lists its inputs; it stops when the bank runs out");
                    how.Add("Inputs", "come from gathering, combat drops, or other recipes");
                    how.Add("Proficiency", "faster actions, double output, and from proficiency 50 a chance to keep the inputs", Find(WikiKind.Topic, ProficiencyTopic));
                    break;
                case SkillKind.Combat:
                    p.Summary = "Combat is idle: you and a monster attack on your own timers until one falls. The damage you deal trains your combat style and Hitpoints; kills drop loot into the bank.";
                    how.Add("Style", "your weapon picks the style: Melee, Archery or Sorcery (no weapon: Melee)");
                    how.Add("Gear", "accuracy and defence change your hit and dodge odds; strength raises your max hit");
                    how.Add("Food", "eaten automatically below " + Format.Percent(PlayerHealth.AutoEatAt(c, st)) + " HP"
                        + (PlayerHealth.AutoEatAt(c, st) > GameRules.AutoEatThreshold ? " (" + Format.Percent(GameRules.AutoEatThreshold) + " base; Watchful raises it)" : ""));
                    how.Add("Defeat", "the fight stops and your HP refills. Then the Reaper comes");
                    how.Add("The Reaper", "dressed for battle: give him one piece you wore (no fighting until you do); buy it back for "
                        + (int)(GameRules.ReaperTollShare * 100) + "% of its value");
                    how.Add("Reaper's Mark", "wearing nothing: −" + (int)(GameRules.ReaperMarkXpCut * 100) + "% combat xp for your next "
                        + (int)(GameRules.ReaperMarkSeconds / 60) + " minutes of fighting");
                    how.Add("Areas", "start in town; each new area opens after enough kills in the one before");
                    how.Add("Dungeons", "found on the Cartography map: a run is a row of fights and a chest at the end, over and over. Leave or fall and that run's chest is lost");
                    how.Add("Skill trees", "each style earns 1 skill point every " + GameRules.LevelsPerSkillPoint + " levels");
                    break;
                default:
                    p.Summary = kind + " skills.";
                    break;
            }
            var sk = p.NewSection(kind + " skills");
            foreach (var s in c.SkillList)
                if (s.Kind == kind)
                    sk.Add(s.Name, "Lv " + st.Level(s.Id), Find(WikiKind.Skill, s.Id));
            if (kind == SkillKind.Combat)
            {
                var ar = p.NewSection("Areas");
                foreach (var a in c.AreaList)
                {
                    var names = new List<string>();
                    foreach (var m in a.MonsterIds) { var md = c.Monster(m); names.Add(md != null ? md.Name : m); }
                    bool open = Areas.IsOpen(st, a);
                    ar.Add(a.Name, string.Join(", ", names.ToArray()) + (open ? "" : "  ·  locked"), null, open ? 0 : ToneBad);
                }
                var ds = p.NewSection("Dungeons");
                foreach (var d in c.DungeonList)
                {
                    bool open = Dungeons.IsOpen(st, d);
                    ds.Add(d.Name, d.Fights.Count + " fights, then " + c.Monster(d.BossId).Name + " (Slayer level " + d.BossSlayerLevel + ") and a chest"
                        + (open ? "" : "  ·  locked: explore it on the Cartography map"), Find(WikiKind.Monster, d.BossId), open ? 0 : ToneBad);
                }
            }
        }

        void ProficiencyTopicPage(WikiPage p, Game g)
        {
            var st = g.State;
            p.Summary = "Every node and recipe has its own proficiency level (1 to 99). Each action there gives proficiency XP, and higher proficiency makes that node better.";
            var how = p.NewSection("How it works");
            how.Add("Earning", "every action on a node gives proficiency XP for that node only");
            how.Add("Extra resources", "gathering: +" + Format.Percent(GameRules.ExtraPerProficiency) + " per level  (" + Format.Percent(Proficiency.ExtraChance(99)) + " at 99)");
            how.Add("Action time", "−5% at proficiency 25, 50 and 75; −20% at 99");
            how.Add("Keep materials", "recipes and chests: from proficiency 50, up to " + Format.Percent(Proficiency.PreserveChance(99)) + " at 99 (" + Format.Percent(GameRules.PreserveCap) + " most with every bonus)");
            how.Add("Foraging", "the junk chance shrinks to nothing at proficiency " + GameRules.ForageCleanProficiency);
            how.Add("Cooking", "a dish's burn chance shrinks with proficiency (and Cooking level): gone at proficiency " + GameRules.BurnCleanProficiency);
            how.Add("Thieving", "+1 stealth on that mark per level");
            how.Add("Proficiency tree", "the medal next to a node's proficiency shows every step");
            var ms = p.NewSection("Milestones");
            foreach (int m in Proficiency.Milestones)
                ms.Add("Proficiency " + m, Proficiency.Benefits(m, true));
            var best = new List<KeyValuePair<int, NodeDef>>();
            foreach (var s in c.SkillList)
                foreach (var n in s.Nodes)
                {
                    int lv = st.Skill(s.Id).ProficiencyLevel(n.Id);
                    if (lv > 1) best.Add(new KeyValuePair<int, NodeDef>(lv, n));
                }
            best.Sort((a, b) => b.Key.CompareTo(a.Key));
            var yours = p.NewSection("Your highest proficiency");
            if (best.Count == 0) yours.Add("Nothing yet", "train any node to start");
            for (int i = 0; i < best.Count && i < 10; i++)
            {
                var n = best[i].Value;
                var sk = c.Skill(n.SkillId);
                yours.Add((sk != null ? sk.Name + ": " : "") + n.Name, "proficiency " + best[i].Key + "  ·  " + Proficiency.Benefits(best[i].Key, n.Inputs.Count > 0),
                    Find(WikiKind.Node, n.Id), best[i].Key >= 99 ? ToneGood : 0);
            }
        }

        void SkillPage(WikiPage p, SkillDef s, Game g)
        {
            var st = g.State;
            var ss = st.Skill(s.Id);
            p.Summary = s.Kind == SkillKind.Processing ? s.Name + " turns materials from your bank into new items."
                : s.Kind == SkillKind.Combat ? s.Name + " trains by fighting."
                : s.Kind == SkillKind.Quest ? s.Name + " trains by doing quest steps. It has no nodes of its own."
                : s.Name + " gathers resources from nodes.";
            if (!string.IsNullOrEmpty(s.HowTo)) p.Summary = s.HowTo; // the rules in detail (the About window keeps to broad strokes)
            var o = p.NewSection("Overview");
            o.Add("Type", s.Kind.ToString(), Find(WikiKind.Topic, s.Kind.ToString().ToLowerInvariant()));
            o.Add("Your level", ss.Level + " / " + XpTable.MaxLevel);
            o.Add("XP", Format.Whole(ss.Xp) + (ss.Level < XpTable.MaxLevel ? "  ·  " + Format.Whole(XpTable.XpForLevel(ss.Level + 1) - ss.Xp) + " to next level" : ""));
            o.Add("Actions done", Format.Whole(st.Stats.Get(Stat.SkillActions(s.Id))));
            o.Add("Time trained", Format.Duration(st.Stats.Get(Stat.SkillSeconds(s.Id))));
            if (c.UpgradesForSkill(s.Id).Count > 0) o.Add("Shop speed", "×" + g.Boosts(s.Id).SpeedMultiplier.ToString("0.##", CultureInfo.InvariantCulture));
            var pet = c.PetForSkill(s.Id);
            if (pet != null) o.Add("Pet", pet.Name + (st.Pets.ContainsKey(pet.Id) ? "  ·  found" : "  ·  not found yet"), Find(WikiKind.Pet, pet.Id), st.Pets.ContainsKey(pet.Id) ? ToneGood : 0);

            if (CombatStyle.IsStyle(s.Id))
            {
                if (string.IsNullOrEmpty(s.HowTo)) p.Summary = s.Name + " is a combat style: wear a " + s.Name + " weapon to fight with it. It trains by fighting.";
                o.Add("Attacks every", Format.Seconds(CombatStyle.AttackSeconds(s.Id, st.Level(s.Id))) + " at your level (" + Format.Seconds(CombatStyle.AttackSeconds(s.Id, 1))
                    + " at 1, " + Format.Seconds(CombatStyle.AttackSeconds(s.Id, XpTable.MaxLevel)) + " at 99)  ·  ×" + CombatStyle.DamageMultiplier(s.Id).ToString("0.##", CultureInfo.InvariantCulture) + " max hit");
                o.Add("Skill points", Talents.PointsFree(c, st, s.Id) + " to spend  ·  " + Talents.PointsSpent(c, st, s.Id) + " spent  ·  1 every "
                    + GameRules.LevelsPerSkillPoint + " levels", null, Talents.PointsFree(c, st, s.Id) > 0 ? ToneGood : 0);
                var ws = p.NewSection("Weapons");
                foreach (var it in c.ItemList)
                    if (it.Equip != null && it.Equip.Slot == EquipSlot.Weapon && it.Equip.SkillId == s.Id)
                        ws.Add(it.Name, "Lv " + it.Equip.Level + "  ·  " + Gear.Describe(it.Equip), Find(WikiKind.Item, it.Id), ss.Level >= it.Equip.Level ? 0 : ToneBad);
                var weakTo = p.NewSection("Monsters weak to " + s.Name + " (+" + Format.Percent(GameRules.WeaknessBonus) + " accuracy and max hit)");
                foreach (var m in c.MonsterList)
                    if (CombatStyle.IsWeakTo(m, s.Id)) weakTo.Add(m.Name, "Combat level " + m.CombatLevel, Find(WikiKind.Monster, m.Id));
                var ts = p.NewSection("Skill tree (Combat → Skill trees)");
                foreach (var t in c.TalentsFor(s.Id))
                {
                    int rank = Talents.Rank(st, t.Id);
                    var req = c.Talent(t.Requires);
                    ts.Add(t.Name + "  " + rank + "/" + t.MaxRank, t.Describe(1) + " per rank" + (req != null ? "  ·  needs " + req.Name + " " + t.RequiresRank : ""), null, rank > 0 ? ToneGood : 0);
                }
                if (s.Id == SkillIds.Ranged && c.ArrowList.Count > 0)
                {
                    var firing = Arrows.Firing(c, st);
                    var ars = p.NewSection("Arrows (made in Fletching; a bow fires the one you picked, or the best you have, no arrows, no Archery; a starter bow needs none)");
                    foreach (var a in c.ArrowList)
                        ars.Add(a.Name + (a == firing ? "  (firing)" : ""), "Lv " + a.Arrow.Level + "  ·  " + Arrows.Describe(a.Arrow) + "  ·  " + Format.Whole(st.Bank.Count(a.Id)) + " in the bank",
                            Find(WikiKind.Item, a.Id), ss.Level >= a.Arrow.Level ? (a == firing ? ToneGood : 0) : ToneBad);
                }
                if (s.Id == SkillIds.Magic && c.SpellList.Count > 0)
                {
                    var picked = Spells.Picked(c, st);
                    var sps = p.NewSection("Spells (Combat → Spell, uses glyphs from Inscription; no glyphs, no Sorcery; a starter wand needs none)");
                    foreach (var sp in c.SpellList)
                    {
                        bool ok = ss.Level >= sp.Level;
                        sps.Add(sp.Name + (sp == picked ? "  (picked)" : ""), "Lv " + sp.Level + "  ·  " + Spells.Describe(c, sp), null, ok ? (sp == picked ? ToneGood : 0) : ToneBad);
                    }
                }
            }

            if (s.Id == SkillIds.Slayer)
            {
                o.Add("XP", Format.Percent(GameRules.SlayerXpPerHp) + " of the hitpoints of every kill your poster wants");
                o.Add("Bounty points", Format.Whole(st.Slayer.Points) + "  ·  " + GameRules.SlayerPointsMonster + " a task, " + GameRules.SlayerPointsDungeon + " a dungeon task");
                var un = p.NewSection("Unlocks");
                foreach (var u in Slayer.Unlocks(c)) un.Add(u.Name, "Lv " + u.Level + "  ·  " + u.Note, null, ss.Level >= u.Level ? ToneGood : ToneBad);
                var sh = p.NewSection("What " + Slayer.PointsName + " buy (the Slayer page)");
                sh.Add("Fresh posters", GameRules.SlayerRerollPoints + " points  ·  a new board to pick from");
                sh.Add("Tear one down", GameRules.SlayerTearPoints + " points  ·  that target is never posted again (at most " + GameRules.SlayerTornMax + "; put one back up any time)");
                sh.Add(ItemName(Slayer.Charm), GameRules.SlayerCharmPoints + " points  ·  " + Gear.Describe(c.Item(Slayer.Charm).Equip), Find(WikiKind.Item, Slayer.Charm));
                sh.Add(CharacterLooks.FindOutfit(Slayer.HunterOutfit).Name + " outfit", GameRules.SlayerOutfitPoints + " points  ·  only a look");
            }

            if (s.Id == SkillIds.Hitpoints)
            {
                // The Survival tree: always on, whatever style you fight with.
                o.Add("Max HP", Format.Whole(PlayerHealth.Max(c, st)) + "  ·  " + GameRules.StartingHp + " +" + GameRules.HpPerHitpointsLevel + " a level");
                o.Add("Skill points", Talents.PointsFree(c, st, s.Id) + " to spend  ·  " + Talents.PointsSpent(c, st, s.Id) + " spent  ·  1 every "
                    + GameRules.LevelsPerSkillPoint + " levels", null, Talents.PointsFree(c, st, s.Id) > 0 ? ToneGood : 0);
                var hs = p.NewSection("Survival tree (always on; the Hitpoints page)");
                foreach (var t in c.TalentsFor(s.Id))
                {
                    int rank = Talents.Rank(st, t.Id);
                    var req = c.Talent(t.Requires);
                    hs.Add(t.Name + "  " + rank + "/" + t.MaxRank, t.Describe(1) + " per rank" + (req != null ? "  ·  needs " + req.Name + " " + t.RequiresRank : ""), null, rank > 0 ? ToneGood : 0);
                }
            }
            if (s.Kind == SkillKind.Quest && c.QuestList.Count > 0)
            {
                o.Add("Proficiency", g.SkillProficiency(s.Id) + "%");
                var qs = p.NewSection("Quests");
                foreach (var q in c.QuestList)
                    qs.Add(q.Name, Format.Whole(q.TotalXp) + " xp  ·  +" + q.Proficiency + "% proficiency  ·  " + Quests.Status(c, st, q), Find(WikiKind.Quest, q.Id), Quests.IsDone(st, q.Id) ? ToneGood : 0);
            }
            if (s.HasRanks)
            {
                // Careers (Ranks.cs): apprentice, practitioner, master (or the skill's own names). Claimed on the skill page with a workplace.
                int at = Ranks.Of(st, s.Id);
                var rs = p.NewSection("Ranks (claim the next on the skill page)");
                foreach (var r in s.Ranks)
                    rs.Add(r.Name + (r.Index == at ? "  (you)" : ""),
                        (r.Index == 0 ? "where everyone starts" : "Lv " + r.Level + (r.WorkplaceId != null ? "  ·  needs a " + ItemName(r.WorkplaceId) : "")
                            + (r.Fee > 0 ? "  ·  " + Format.Whole(r.Fee) + "g guild fee" : "")) + "  ·  " + r.About,
                        r.WorkplaceId != null ? Find(WikiKind.Item, r.WorkplaceId) : null, r.Index <= at ? ToneGood : 0);
            }
            if (s.Nodes.Count > 0)
            {
                var ns = p.NewSection(s.Kind == SkillKind.Processing ? "Recipes" : "Nodes");
                foreach (var n in s.Nodes)
                {
                    if (!Cartography.Known(st, n)) continue;
                    bool ok = Ranks.NodeOpen(c, st, n);
                    var rank = Ranks.Needed(c, n);
                    ns.Add(n.Name, "Lv " + n.LevelRequired + (rank != null ? " " + rank.Name : "") + "  ·  " + Format.Seconds(n.ActionSeconds) + "  ·  " + Format.Whole(n.Xp) + " xp", Find(WikiKind.Node, n.Id), ok ? 0 : ToneBad);
                }
            }
            if (c.UpgradesForSkill(s.Id).Count > 0)
            {
                var us = p.NewSection("Shop upgrades");
                foreach (var u in c.UpgradesForSkill(s.Id))
                {
                    int lvl = st.UpgradeLevel(u.Id);
                    us.Add(u.Name, lvl >= u.MaxLevel ? (u.MaxLevel == 1 ? "owned" : "maxed") : u.CostAt(lvl) + "g  ·  Lv " + u.LevelRequired, Find(WikiKind.Upgrade, u.Id), lvl > 0 ? ToneGood : 0);
                }
            }
        }

        /// <summary>What bait does: "your catches take 20% less time, one lasts 5".</summary>
        static string BaitText() { return "your catches take " + Format.Percent(GameRules.BaitCut) + " less time, one lasts " + GameRules.BaitCatches + " catches"; }

        void NodePage(WikiPage p, NodeDef n, Game g)
        {
            var st = g.State;
            var s = c.Skill(n.SkillId);
            var ss = st.Skill(n.SkillId);
            int m = ss.ProficiencyLevel(n.Id);
            p.Summary = (n.Inputs.Count > 0 ? "A " + s.Name + " recipe." : "A " + s.Name + " node.") + " Every action gives XP and proficiency for this " + (n.Inputs.Count > 0 ? "recipe." : "node.");
            p.Flavour = n.Description;
            p.PlainSummary = !n.Plot && !n.Animal && n.Theft == null;
            // Skill, level needed and xp per action sit in a row of chips under the name, not in Overview.
            bool ok = ss.Level >= n.LevelRequired;
            p.Chips.Add(new WikiChip(null, s.Name, 0, Find(WikiKind.Skill, s.Id)));
            p.Chips.Add(new WikiChip(null, "Lv " + n.LevelRequired, ok ? ToneGood : ToneBad));
            p.Chips.Add(new WikiChip(WikiIcons.Xp, Format.Whole(n.Xp) + " xp"));
            p.Chips.Add(new WikiChip(WikiIcons.Proficiency, Format.Whole(n.ProficiencyXpPerAction) + " xp"));
            var o = p.NewSection("Overview");
            // "Current" rows are yours (level, proficiency, shop); Base is the same with none of that, for comparison.
            if (n.Plot)
            {
                p.Summary = "A " + s.Name + " crop. Plant a " + ItemName(n.Seed) + " (seeds are loot, or sift them from Weeds) in an empty plot from " + s.Name + " level " + n.LevelRequired + ": it grows on its own and waits ripe for you to harvest. Each harvest gives XP and proficiency.";
                o.Add("Growing now", g.CropsGrowing(n) + " of your plots");
                foreach (var d in n.Outputs)
                    if (d.ItemId != null && d.Label == null && d.Min > 0)
                    {
                        o.Add("With compost", Composting.Boosted(d.Min) + (d.Max != d.Min ? "–" + Composting.Boosted(d.Max) : "") + " × " + ItemName(d.ItemId) + " (+" + Format.Percent(GameRules.CompostBonus) + ")",
                            Find(WikiKind.Item, Composting.ItemId), g.State.AutoCompost ? ToneGood : 0);
                        break;
                    }
                AddCurrent(o, "Current grow time", Format.Duration(g.ActionSeconds(n)), Format.Duration(n.ActionSeconds));
            }
            else if (n.Animal)
            {
                p.Summary = "A " + s.Name + " animal. Buy a " + ItemName(n.Stock) + " in the shop and put it in an empty slot of " + Game.PenName(n.PenTier) + " from " + s.Name + " level " + n.LevelRequired + ". Tend it (feeding uses " + ItemName(n.Feed) + "; play; groom) to raise its needs, and max them for more produce: every " + Format.Duration(GameRules.PenHarvestSeconds) + " it gives its produce and XP times its pen's happiness.";
                int kept = 0;
                for (int i = 0; i < g.PenSlotCount; i++) if (g.PenAnimal(i) == n) kept++;
                o.Add("In your pens", kept.ToString());
                o.Add("Eats", ItemName(n.Feed), Find(WikiKind.Item, n.Feed));
            }
            else AddCurrent(o, "Current action time", Format.Seconds(g.CrewSeconds(n)), Format.Seconds(n.ActionSeconds));
            if (n.Bait != null)
                o.Add("Bait", ItemName(n.Bait) + ": " + BaitText() + "  ·  " + (g.BaitOn(n) ? "on" : "off: tick it on the beast's card") + (g.BaitLeft(n) > 0 ? ", " + g.BaitLeft(n) + " catches left on this one" : ""),
                    Find(WikiKind.Item, n.Bait), g.Baited(n) ? ToneGood : 0);
            if (n.Omen != null)
            {
                p.Summary = "An omen. Each reading gives XP and proficiency; after " + n.Omen.Readings + " it is charged and waits, then comes true once, away too. " + Omens.MaxWaiting + " can wait at once. Hold it on its card to keep it for later.";
                int left = g.OmenUsesLeft(n);
                o.Add("Comes true as", n.Omen.Does);
                o.Add("Readings", left > 0 ? "charged" + (n.Omen.Uses > 1 && left < n.Omen.Uses ? "  ·  " + left + " " + n.Omen.UsesWord + " left" : "") + (g.OmenHeld(n) ? "  ·  held back" : "")
                    : g.OmenReadings(n) + " / " + n.Omen.Readings, null, left > 0 ? ToneGood : 0);
                if (n.Omen.Kind == OmenKind.Giant) o.Add("Where", "Any monster but quest foes and a dungeon's. Away, only one you'd beat; it is used up when the giant falls");
            }
            if (Surge.EnergyOf(n) != null)
            {
                string e = Surge.EnergyOf(n);
                double wait = g.SurgeIn(e);
                o.Add("Surge", wait <= 0 ? "now: +" + Format.Percent(g.SurgePower) + " energy for " + Format.Duration(st.SurgeLeft)
                    : double.IsInfinity(wait) ? "from level " + Surge.LevelOf(c, e) : "+" + Format.Percent(g.SurgePower) + " energy in " + Format.Duration(wait), null, wait <= 0 ? ToneGood : 0);
            }
            if (n.RareFind != null)
                o.Add("Rare find", ItemName(n.RareFind) + "  ·  about 1 in " + Format.Whole(1 / n.Outputs[n.Outputs.Count - 1].Chance) + " catches", Find(WikiKind.Item, n.RareFind));
            if (n.Settles) o.Add("Settling in", Settling.Describe() + ". Leave and it starts over; a foreman gets none of it");
            var needRank = Ranks.Needed(c, n);
            if (needRank != null)
            {
                bool have = Ranks.Of(st, s.Id) >= needRank.Index;
                o.Add("Rank needed", needRank.Name + (have ? "" : "  ·  you are " + Ranks.Current(c, st, s.Id).Name), Find(WikiKind.Skill, s.Id), have ? ToneGood : ToneBad);
            }
            AddCurrent(o, "Current extra resource chance", Format.Percent(g.ExtraChance(n)), Format.Percent(0));
            if (n.Inputs.Count > 0) AddCurrent(o, "Current keep materials chance", Format.Percent(g.KeepChance(n)), Format.Percent(Proficiency.PreserveChance(1)));
            if (n.Butchers != null) AddCurrent(o, "Current double meat chance", Format.Percent(Butchery.DoubleChance(st, n)), Format.Percent(Butchery.StartChance));
            o.Add("Times done", Format.Whole(st.Stats.Get(Stat.NodeActions(n.Id))));
            if (n.Theft != null && n.Theft.Unguarded)
            {
                p.Summary = "A " + TheftDef.Noun(n.Theft.Kind) + " for " + s.Name + ". Nobody guards it, so you're never caught: every try gives loot and XP.";
                var t = p.NewSection("Thieving");
                t.Add("Current success chance", "100%, whatever your stealth", null, ToneGood);
                t.Add("Guards", "none: you're never caught", null, ToneGood);
            }
            else if (n.Theft != null)
            {
                p.Summary = "A " + TheftDef.Noun(n.Theft.Kind) + " for " + s.Name + ". Success gives loot and XP; getting caught gives a quarter of the XP but costs Stature and stuns you. At 0 Stature you're knocked out for " + Format.Seconds(PlayerHealth.KnockoutSeconds(c, st)) + "; tea restores it."
                    + (n.Inputs.Count > 0 ? " Each attempt uses up a " + g.Content.ItemName(n.Inputs[0].ItemId) + ", caught or not (unless you keep it)." : "");
                var t = p.NewSection("Thieving");
                AddCurrent(t, "Current success chance", Format.Percent(g.TheftChanceWorn(n)), Format.Percent(TheftDef.Chance(n, n.LevelRequired + 1)));
                int stealth = g.StealthOn(n), items = Stealth.FromItems(g.Content, st);
                t.Add("Perception", Format.Whole(n.Theft.Perception) + " (fixed): success = (100 + stealth) / (100 + perception), 100% once your stealth reaches it");
                t.Add("Your stealth", Format.Whole(stealth) + " = level " + ss.Level + " + proficiency " + m + " + gear " + items);
                var own = Stealth.ItemOf(g.Content, n);
                if (own != null) t.Add("Stealth gear", own.Name + " (" + Gear.SlotName(own.Equip.Slot).ToLowerInvariant() + ", +" + own.Stealth + " stealth, rare; likelier once your stealth passes its perception)", Find(WikiKind.Item, own.Id));
                t.Add("When caught", n.Theft.MinHit + "–" + n.Theft.MaxHit + " Stature (about " + Format.Whole(n.Theft.AverageHit(m)) + " for you; lower with proficiency) and stunned for " + Format.Seconds(n.Theft.StunSeconds));
                t.Add("Times caught", Format.Whole(st.Stats.Get(Stat.SkillFails(s.Id))) + " (all " + s.Name + ")");
            }
            if (n.Forage != null)
            {
                var f = p.NewSection("Picking");
                AddCurrent(f, "Current success chance", Format.Percent(1 - g.ForageJunk(n)), Format.Percent(n.Forage.Clean(1)));
                f.Add("Junk chance", Format.Percent(g.ForageJunk(n)) + " for you: " + ItemName(n.Forage.JunkItemId) + " instead of the plant",
                    Find(WikiKind.Item, n.Forage.JunkItemId));
                f.Add("Junk so far", Format.Whole(st.Stats.Get(Stat.SkillJunk(s.Id))) + " (all " + s.Name + "); every pick gives XP and proficiency");
            }

            if (n.Burns)
            {
                var b = p.NewSection("Burning");
                double kept = Burning.Kept(c, st, n);
                AddCurrent(b, "Current burn chance", Format.Percent(Burning.Chance(c, st, n)), Format.Percent(GameRules.BurnStartChance));
                b.Add(ItemName(Burning.RingId), kept < 1 ? "worn: burns " + Format.Percent(1 - kept) + " less often"
                    : "not worn: a ring for the Cooking gear set, burns " + Format.Percent(GameRules.SmokeRingCut) + " less often (grows in a Charcoal Patch)",
                    Find(WikiKind.Item, Burning.RingId), kept < 1 ? ToneGood : 0);
                b.Add("Burns", ItemName(Burning.ItemId) + " instead of the dish, half the XP (full proficiency); the ingredients are used",
                    Find(WikiKind.Item, Burning.ItemId));
                b.Add("Stops burning", "at Cooking level " + Burning.CleanLevel(n, m) + " with your proficiency here (" + m + "), or at proficiency " + GameRules.BurnCleanProficiency);
                b.Add("Burnt so far", Format.Whole(st.Stats.Get(Stat.SkillJunk(s.Id))) + " (all " + s.Name + ")");
            }

            if (n.Inputs.Count > 0)
            {
                var ins = p.NewSection("Needs");
                if (n.Materials.Count > 0)
                {
                    // Any one of the options (picked on the recipe's card); better ones make more per action.
                    var picked = g.Material(n);
                    foreach (var mo in n.Materials)
                        ins.Add(ItemName(mo.ItemId), n.Inputs[0].Count + " per action, makes " + mo.Yield + "x" + (mo == picked ? "  ·  in use" : ""),
                            Find(WikiKind.Item, mo.ItemId), st.Bank.Count(mo.ItemId) >= n.Inputs[0].Count ? ToneGood : ToneBad);
                }
                for (int k = n.Materials.Count > 0 ? 1 : 0; k < n.Inputs.Count; k++)
                {
                    var i = n.Inputs[k];
                    ins.Add(ItemName(i.ItemId), i.Count + " per action", Find(WikiKind.Item, i.ItemId), st.Bank.Count(i.ItemId) >= i.Count ? ToneGood : ToneBad);
                }
            }
            if (n.Seed != null)
            {
                var ins = p.NewSection("Needs");
                ins.Add(ItemName(n.Seed), "1 per crop  ·  " + Format.Whole(st.Bank.Count(n.Seed)) + " in the bank", Find(WikiKind.Item, n.Seed),
                    st.Bank.Count(n.Seed) > 0 || g.CropsGrowing(n) > 0 ? ToneGood : ToneBad);
            }
            // Each output as "amount × name" with its chance per action (foraging: at your proficiency, junk included).
            var outs = p.NewSection(n.Theft != null ? TheftDef.LootHeading(n.Theft.Kind) : "Gives");
            if (n.SiftsSeeds) outs.Add("A seed", Format.Percent(GameRules.SiftSeedChance) + " a sift, from the crops you can plant now (higher crops rarer; never a sapling)");
            foreach (var d in n.SiftsSeeds ? Sifting.Loot(g) : n.Burns ? Burning.Loot(n, n.Outputs, Burning.Chance(c, st, n)) : ForageDef.Loot(n, m))
            {
                string chance = d.Chance >= 1 ? "100%" : Format.Percent(d.Chance);
                string qty = Format.Qty(d).Substring(1) + " × ";
                if (d.Label != null) { outs.Add(qty + d.Label, chance); continue; }
                outs.Add(qty + ItemName(d.ItemId), chance, Find(WikiKind.Item, d.ItemId));
            }
            if (n.Materials.Count > 0) outs.Add("Per action", g.Yield(n) + "x with " + ItemName(g.Material(n).ItemId) + " (pick the material on the recipe's card)");
            // A recipe that makes a workplace says which rank it claims, so the page answers "what is this for?".
            var rankUses = new WikiSection("Used for");
            foreach (var d in n.Outputs) if (d.ItemId != null) RankUses(rankUses, d.ItemId, g);
            if (rankUses.Lines.Count > 0) p.Sections.Add(rankUses);
        }

        /// <summary>"Used for" lines for an item a rank is claimed with (a workplace): one per rank it claims.</summary>
        void RankUses(WikiSection uses, string itemId, Game g)
        {
            foreach (var s in c.SkillList)
                foreach (var r in s.Ranks)
                    if (r.WorkplaceId == itemId)
                        uses.Add(s.Name + ": become " + r.Name, "used up to claim the rank  ·  " + s.Name + " Lv " + r.Level + "  ·  " + r.About, Find(WikiKind.Skill, s.Id),
                            Ranks.Of(g.State, s.Id) >= r.Index ? ToneGood : 0);
        }

        void MonsterPage(WikiPage p, MonsterDef m, Game g)
        {
            var st = g.State;
            var area = c.AreaOf(m.Id);
            var dungeon = c.DungeonOf(m.Id);
            p.Summary = m.Name + " is a monster you can fight in Combat" + (area != null ? ", in the " + area.Name + "." : dungeon != null ? ", only in the " + dungeon.Name + " dungeon." : ".");
            p.Flavour = m.Description;
            p.PlainSummary = true;
            var o = p.NewSection("Stats");
            if (area != null)
            {
                string lockedWhy = Areas.Locked(c, st, m);
                o.Add("Area", area.Name + (area.Leagues > 0 ? " (" + area.Leagues + " league" + (area.Leagues == 1 ? "" : "s") + " from town)" : " (in town)"),
                    null, lockedWhy == null ? 0 : ToneBad);
                if (lockedWhy != null) o.Add("Locked", lockedWhy.Substring(lockedWhy.IndexOf(':') + 2), null, ToneBad);
            }
            if (dungeon != null)
            {
                o.Add("Dungeon", dungeon.Name, null, Dungeons.IsOpen(st, dungeon) ? 0 : ToneBad);
                if (!Dungeons.IsOpen(st, dungeon)) o.Add("Locked", "explore it on the Cartography map", null, ToneBad);
                if (m.Id == dungeon.BossId) o.Add("Boss", "waits at the end of a run once your Slayer level is " + dungeon.BossSlayerLevel, Find(WikiKind.Skill, SkillIds.Slayer), Dungeons.BossOpen(st, dungeon) ? ToneGood : ToneBad);
            }
            var match = CombatFormulas.MatchupOf(st, m);
            o.Add("Combat level", m.CombatLevel + " (yours: " + CombatStyle.Level(st) + ")", null,
                match == Matchup.Within ? ToneGood : match == Matchup.Beyond ? ToneBad : 0);
            o.Add("Hitpoints", m.Hitpoints.ToString());
            double taken = PlayerHealth.DamageTakenSteady(c, st);
            o.Add("Max hit", m.MaxHit + "  ·  " + Format.Whole(CombatFormulas.MonsterMinHit(c, st, m) * taken) + " to " + Format.Whole(CombatFormulas.MonsterMaxHit(c, st, m) * taken)
                + " on you (after your armour, gear and skill tree; armour soaks " + Format.Percent(CombatFormulas.DamageReduction(c, st, m)) + ")", null,
                CombatFormulas.IsDangerous(c, st, m) || CombatFormulas.OutpacesFood(c, st, m) ? ToneBad : 0);
            string armour = ArmourTiers.Describe(m, ArmourTiers.Of(c, st));
            if (armour != null) o.Add("Suggested armour", armour, null, ArmourTiers.Behind(m, ArmourTiers.Of(c, st)) > 0 ? ToneBad : ToneGood);
            AddCurrent(o, "Attacks every", Format.Seconds(CombatFormulas.MonsterAttackSeconds(c, st, m)), Format.Seconds(m.AttackSeconds));
            o.Add("Attack level", m.AttackLevel.ToString());
            o.Add("Defence level", m.DefenceLevel.ToString());
            var lo = CombatLoadout.Of(c, st);
            var style = c.Skill(lo.Style);
            var weak = m.Weakness != null ? c.Skill(m.Weakness) : null;
            if (weak != null)
                o.Add("Weak to", weak.Name + " (+" + Format.Percent(GameRules.WeaknessBonus) + " accuracy and max hit)", Find(WikiKind.Skill, weak.Id),
                    CombatStyle.IsWeakTo(m, lo.Style) ? ToneGood : 0);
            o.Add("You hit it", Format.Percent(CombatFormulas.PlayerHitChance(c, st, m, lo)) + " of attacks, up to " + CombatFormulas.PlayerMaxHit(c, st, lo, m)
                + (style != null ? " with " + style.Name : ""));
            o.Add("It hits you", Format.Percent(CombatFormulas.MonsterHitChance(c, st, m)) + " of swings");
            o.Add("Time per kill", "about " + Format.Seconds(CombatFormulas.SecondsPerKill(c, st, m)) + " at your levels and gear");
            double kills = st.Stats.Get(Stat.Kills(m.Id));
            o.Add("Your kills", Format.Whole(kills), null, kills > 0 ? ToneGood : 0);
            var dr = p.NewSection("Drops");
            foreach (var d in m.Drops) dr.Add(ItemName(d.ItemId), DropText(d), Find(WikiKind.Item, d.ItemId));
        }

        /// <summary>Requirements, what each step asks (no story spoilers) and the rewards.</summary>
        void QuestPage(WikiPage p, QuestDef q, Game g)
        {
            var st = g.State;
            var giver = c.Npc(q.Giver);
            var area = c.Area(q.AreaId);
            p.Summary = q.Summary;
            var o = p.NewSection("Overview");
            o.Add("Given by", giver != null ? giver.Name + (giver.Title != null ? ", " + giver.Title : "") : q.Giver);
            o.Add("Where", area != null ? area.Name : q.AreaId);
            var status = Quests.Status(c, st, q);
            o.Add("Status", status == QuestStatus.Done ? "Done" : status == QuestStatus.InProgress ? "In progress" : status == QuestStatus.Ready ? "Ready to start" : "Locked",
                null, status == QuestStatus.Locked ? ToneBad : status == QuestStatus.Done ? ToneGood : 0);
            o.Add("Questing XP", Format.Whole(q.TotalXp));
            o.Add("Questing proficiency", "+" + q.Proficiency + "%");
            var req = p.NewSection("Requirements");
            foreach (var r in q.Requires)
            {
                string have = r.Have(st);
                WikiEntry link = r.Kind == RequirementKind.Skill ? Find(WikiKind.Skill, r.Id) : r.Kind == RequirementKind.Quest ? Find(WikiKind.Quest, r.Id) : null;
                req.Add(r.Describe(c), r.Met(c, st) ? "met" : have != null ? "you have " + have : "not yet", link, r.Met(c, st) ? ToneGood : ToneBad);
            }
            var steps = p.NewSection("Steps");
            for (int i = 0; i < q.Steps.Count; i++)
            {
                var s = q.Steps[i];
                string what = s.Kind == QuestStepKind.Node ? Format.Whole(s.Count) + " × " + s.Node.Name + " (" + Format.Duration(s.Count * s.Node.ActionSeconds) + "+)"
                    : s.Kind == QuestStepKind.Boss ? "Defeat " + s.Boss.Name
                    : s.Kind == QuestStepKind.Bring ? "Hand in items"
                    : s.Kind == QuestStepKind.Choice ? "Make a choice" : "Talk";
                var pr = Quests.Progress(st, q.Id);
                bool done = pr != null && (pr.Done || pr.Step > i);
                steps.Add((i + 1) + ". " + s.Objective, what, null, done ? ToneGood : 0);
            }
            var rw = p.NewSection("Rewards");
            foreach (var line in q.Reward.Describe(c)) rw.Add(line, "");
            foreach (var s in q.Steps)
                foreach (var ch in s.Choices)
                    foreach (var line in ch.Reward.Describe(c)) rw.Add(line, "if you " + ch.Label.ToLowerInvariant());
        }

        void PetPage(WikiPage p, PetDef pet, Game g)
        {
            var st = g.State;
            var s = c.Skill(pet.SkillId);
            p.Summary = p.Flavour = pet.Flavour;
            p.PlainSummary = true;
            var o = p.NewSection("Overview");
            o.Add("Skill", s != null ? s.Name : pet.SkillId, Find(WikiKind.Skill, pet.SkillId));
            PetRecord rec;
            bool has = st.Pets.TryGetValue(pet.Id, out rec);
            o.Add("Bonus", "+" + Format.Percent(PetTraining.Bonus(pet, rec)) + " " + (s != null ? s.Name : "") + " XP");
            o.Add("Training", (has ? rec.Training : 0) + " / " + PetTraining.MaxLevel + "  ·  +" + Format.Percent(GameRules.PetTrainingXp)
                + " XP a level, bought with coins on the Pets panel (up to +" + Format.Percent(PetTraining.Bonus(pet, PetTraining.MaxLevel)) + ")");
            o.Add("Drop rate", "about 1 per " + GameRules.PetAverageHours + "h of training " + (s != null ? s.Name : "") + " (rolled every action, also offline)");
            if (has)
                o.Add("Found", rec.FoundUtc.ToString("d MMM yyyy", CultureInfo.InvariantCulture) + " after " + Format.Duration(rec.SkillSeconds) + " of training" + (rec.FoundOffline ? " (offline)" : ""), null, ToneGood);
            else
                o.Add("Found", "Not yet  ·  " + Format.Duration(st.Stats.Get(Stat.SkillSeconds(pet.SkillId))) + " trained so far", null, ToneBad);
        }

        void UpgradePage(WikiPage p, UpgradeDef u, Game g)
        {
            var st = g.State;
            var s = c.Skill(u.SkillId);
            int lvl = st.UpgradeLevel(u.Id);
            p.Summary = u.Description + ".";
            var o = p.NewSection("Overview");
            o.Add("Skill", s.Name, Find(WikiKind.Skill, s.Id));
            o.Add("Type", UpgradeDef.KindName(u.Kind) + (u.Kind == UpgradeKind.Tool ? " (every tier you own stacks)" : u.Endless ? " (no level cap)" : u.Repeatable ? " (repeatable)" : ""));
            o.Add("Level needed", s.Name + " " + u.LevelRequired, null, st.Level(s.Id) >= u.LevelRequired ? ToneGood : ToneBad);
            var master = Ranks.Top(s);
            if (master != null && (u.Kind == UpgradeKind.Worker || u.Kind == UpgradeKind.Foreman))
                o.Add("Rank needed", master.Name + ": only a master hires", Find(WikiKind.Skill, s.Id),
                    Ranks.Of(st, s.Id) >= master.Index ? ToneGood : ToneBad);
            if (u.Requires != null)
            {
                var req = c.Upgrade(u.Requires);
                int needLvl = u.RequiresMaxed ? req.MaxLevel : 1;
                o.Add("Requires", req.Name + (u.RequiresMaxed ? " level " + req.MaxLevel : ""), Find(WikiKind.Upgrade, req.Id), st.UpgradeLevel(req.Id) >= needLvl ? ToneGood : ToneBad);
            }
            o.Add("Owned", u.MaxLevel == 1 ? (lvl > 0 ? "Yes" : "No") : u.Endless ? "Level " + lvl : lvl + " / " + u.MaxLevel, null, lvl > 0 ? ToneGood : 0);
            if (lvl < u.MaxLevel) o.Add(u.MaxLevel > 1 ? "Next level costs" : "Costs", Format.Whole(u.CostAt(lvl)) + "g");
            foreach (var m in u.Materials)
            {
                long own = st.Bank.Count(m.ItemId);
                o.Add("Also costs", Format.Whole(m.Count) + " " + Format.Plural(ItemName(m.ItemId), m.Count),
                    Find(WikiKind.Item, m.ItemId), lvl > 0 ? 0 : own >= m.Count ? ToneGood : ToneBad);
            }
            if (u.Endless)
            {
                long ten = 0;
                for (int i = lvl; i < lvl + 10; i++) ten += u.CostAt(i);
                o.Add("Next 10 levels cost", Format.Whole(ten) + "g");
            }
            else if (u.MaxLevel > 1)
            {
                long all = 0;
                for (int i = lvl; i < u.MaxLevel; i++) all += u.CostAt(i);
                o.Add("Cost to max", Format.Whole(all) + "g");
            }
            var b = g.Boosts(s.Id);
            if (u.Kind == UpgradeKind.Thrift) o.Add("Your shop keep chance", Format.Percent(b.KeepChance));
            else if (u.Kind == UpgradeKind.Surplus) o.Add("Your shop extra resource chance", Format.Percent(b.ExtraChance));
            else if (u.Kind == UpgradeKind.Drill) o.Add("Each hired worker makes", "×" + (1 + b.DrillBonus).ToString("0.##", CultureInfo.InvariantCulture));
            else if (u.Kind == UpgradeKind.Foreman)
            {
                var node = g.ForemanNode(s.Id);
                o.Add("Your " + s.ForemanWord, g.ForemanStatus(s.Id), node == null ? null : Find(WikiKind.Node, node.Id), g.ForemanWorking(s.Id) ? ToneGood : 0);
                if (node != null && g.ForemanWorking(s.Id))
                    o.Add("Trip time", Format.Seconds(g.ForemanSeconds(node)));
            }
            else o.Add("Your " + s.Name + " speed", "×" + b.SpeedMultiplier.ToString("0.##", CultureInfo.InvariantCulture));
        }
    }
}
