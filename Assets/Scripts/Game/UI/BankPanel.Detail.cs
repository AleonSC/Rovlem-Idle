using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Rovlem.Util;

namespace Rovlem.Unity.UI
{
    /// <summary>The bank's detail card for the selected item: its simple card (as on hover) with the item's buttons under it.</summary>
    public sealed partial class BankPanel
    {
        /// <summary>
        /// The selected item's count changed: rebuild the card part (its "In your bank" row). When it ran out or
        /// came back, rebuild the buttons too ("Remove placeholder" appears, and running out of your food
        /// un-equips it).
        /// </summary>
        void UpdateDetailCounts()
        {
            if (selectedId == null || detailCard == null) return;
            long now = game.State.Bank.Count(selectedId);
            if (now == detailCount) return;
            if ((now > 0) != (detailCount > 0)) detailDirty = true;
            else FillDetailCard();
        }

        void FillDetailCard()
        {
            detailCard.Clear();
            detailCount = game.State.Bank.Count(selectedId);
            var item = game.Content.Item(selectedId);
            var tip = HoverCard.Tip(WikiKind.Item, selectedId);
            if (tip == null) return;
            // The count goes on the icon instead of the bank chip; the stack's worth gets a row.
            bool sells = item != null && item.Category != ItemCategory.Currency && item.SellValue > 0;
            tip.Chips.RemoveAll(ch => ch.Icon == WikiIcons.Bank);
            if (sells && detailCount > 0)
            {
                var top = tip.Sections.Count > 0 && tip.Sections[0].Title == "Overview" ? tip.Sections[0] : null;
                if (top == null) tip.Sections.Insert(0, top = new WikiSection("Overview"));
                top.Add("Stack worth", Format.Compact(detailCount * item.SellValue) + "g", null, Wiki.ToneGood);
            }
            var icon = Ui.Div("item-detail-icon");
            icon.Add(ItemIcon.Make(item, selectedId, "icon-large"));
            icon.Add(Ui.Text(Format.Compact(detailCount), "item-detail-count"));
            HoverCard.Fill(detailCard, tip, icon);
        }

        // The set and loadout the selected gear goes in (reset to the worn one when another item is selected).
        string equipKey, equipFor;
        int equipPreset;

        /// <summary>
        /// Gear's Equip with a set and loadout picker: a chip per set it can go in (Combat and each skill; a skilling
        /// outfit or skill gloves only their own) and per loadout. It opens on the set you wear, or the outfit's own.
        /// On the worn loadout Equip wears it now; on another it's saved there. Rules are in <see cref="Game.EquipTo"/>.
        /// </summary>
        void BuildEquip(ItemDef item)
        {
            var c = game.Content;
            if (equipFor != item.Id || equipKey == null)
            {
                equipFor = item.Id;
                equipKey = Outfits.SkillOf(item) ?? game.WornGearSet ?? GearSets.Combat;
                equipPreset = game.GearSet(equipKey).Active;
            }
            bool shared = !GearSets.InSet(item.Equip.Slot);
            if (shared) { equipKey = game.WornGearSet ?? GearSets.Combat; equipPreset = game.GearSet(equipKey).Active; }
            else
            {
                var setScroll = new Carousel("bank-equip-sets");
                setScroll.SetHorizontal(true);
                var sets = Ui.Div("chip-row", "bank-file-row");
                sets.Add(Ui.Text("Set", "dim", "small", "bank-file-label"));
                foreach (var setKey in GearSets.Keys(c))
                {
                    if (Outfits.WrongSet(c, item.Id, setKey) != null) continue;
                    var k = setKey;
                    var chip = Ui.Div("chip", "bank-equip-set");
                    chip.Add(Art.Sprite(Art.Skill(k), Art.Px1, GearSets.Name(c, k), "icon-small"));
                    chip.Add(Ui.Text(GearSets.Name(c, k), "chip-label"));
                    chip.EnableInClassList("selected", k == equipKey);
                    chip.EnableInClassList("worn", k == game.WornGearSet);
                    HoverCard.Hint(chip, GearSets.Name(c, k) + " gear" + (k == game.WornGearSet ? " (wearing now)" : ""));
                    chip.RegisterCallback<ClickEvent>(e =>
                    {
                        if (setScroll.Dragged) return;
                        equipKey = k;
                        equipPreset = game.GearSet(k).Active;
                        detailDirty = true;
                    });
                    sets.Add(chip);
                }
                setScroll.Add(sets);
                detailBody.Add(setScroll);
                var presets = Ui.Div("chip-row", "bank-file-row");
                presets.Add(Ui.Text("Loadout", "dim", "small", "bank-file-label"));
                for (int i = 0; i < GearSets.PresetCount; i++)
                {
                    int index = i;
                    var chip = Ui.Btn((i + 1).ToString(), () => { equipPreset = index; detailDirty = true; }, "chip");
                    chip.EnableInClassList("selected", i == equipPreset);
                    bool wearing = game.IsWornLoadout(equipKey, i);
                    string there;
                    var held = c.Item(game.GearSet(equipKey).Presets[i].TryGetValue(item.Equip.Slot, out there) ? there : null);
                    HoverCard.Hint(chip, GearSets.PresetName(i) + (wearing ? " (wearing now)" : "")
                        + "\n" + Gear.SlotName(item.Equip.Slot) + ": " + (held != null ? held.Name : "empty"));
                    presets.Add(chip);
                }
                detailBody.Add(presets);
            }

            string key = equipKey;
            int preset = equipPreset;
            bool worn = game.IsWornLoadout(key, preset);
            string set = GearSets.Name(c, key) + " " + GearSets.PresetName(preset).ToLowerInvariant();
            string why = game.CanEquipTo(key, preset, item.Id);
            var equip = Ui.Btn(why == null ? (worn ? "Equip" : "Save to " + set) : why, () =>
            {
                string reason;
                if (game.EquipTo(key, preset, item.Id, out reason))
                    toasts.Show((worn ? "Equipped " : "Saved ") + item.Name + " in your " + set + (worn ? "" : " (put on when you wear it)"), "toast-info", null, Art.Item(item.Id));
                else toasts.Show(reason, "toast-danger");
                dirty = detailDirty = true;
            }, why == null ? "btn-primary" : "btn-ghost", "btn-small", "bank-equip-btn");
            equip.SetEnabled(why == null);
            detailBody.Add(equip);
        }

        // The gear pocket picked for the selected totem (null = pick a default when it's selected).
        EquipSlot? pocketPick;
        string pocketPickFor;

        /// <summary>
        /// A totem's pocket picker over the two gear pockets: a chip per pocket showing what's worn there (gear or a
        /// totem stack), a line on what pocketing does (adds to it, swaps it out, or waits behind the other pocket), and
        /// Pocket / Take out buttons. Rules are in <see cref="Game.Equip(string, EquipSlot, out string)"/>.
        /// </summary>
        void BuildPockets(ItemDef item)
        {
            var st = game.State;
            var c = game.Content;
            if (pocketPickFor != item.Id || pocketPick == null)
            {
                pocketPickFor = item.Id;
                pocketPick = Totems.SlotFor(st, item.Id);
            }
            var pick = pocketPick.Value;
            var row = Ui.Div("chip-row", "bank-file-row", "pocket-row");
            row.Add(Ui.Text("Pocket", "dim", "small", "bank-file-label"));
            foreach (var slot in Totems.PocketSlots)
            {
                var sl = slot;
                var worn = c.Item(Gear.Worn(st, sl));
                var stack = Totems.Stack(st, sl);
                var chip = Ui.Btn(sl == EquipSlot.Pocket2 ? "2" : "1", () => { pocketPick = sl; detailDirty = true; }, "chip", "pocket-chip");
                chip.EnableInClassList("selected", sl == pick);
                chip.EnableInClassList("empty", worn == null);
                if (worn != null)
                {
                    chip.Add(ItemIcon.Plain(worn, worn.Id, "icon-small"));
                    if (stack != null) chip.Add(Ui.Text("×" + Format.Compact(stack.Count), "small", "pocket-count"));
                    HoverCard.Hint(chip, Totems.PocketName(sl) + ": " + (stack != null ? Format.Whole(stack.Count) + " × " : "") + worn.Name
                        + (stack != null ? "\n" + Format.Whole(stack.Charges) + " " + Totems.Unit(worn.Totem.Kind) + " left on the current one"
                            + (Totems.ActiveSlot(c, st, worn.Totem.Kind) == sl ? "" : " (waiting)") : ""));
                }
                else
                {
                    chip.Add(Ui.Text("Empty", "dim", "small", "pocket-count"));
                    HoverCard.Hint(chip, Totems.PocketName(sl) + ": empty");
                }
                row.Add(chip);
            }
            detailBody.Add(row);

            var pkItem = c.Item(Gear.Worn(st, pick));
            var pk = Totems.Stack(st, pick);
            string name = Totems.PocketName(pick);
            string line;
            if (pkItem == null) line = name + " is empty.";
            else if (pk != null && pkItem.Id == item.Id) line = name + " holds " + Format.Whole(pk.Count) + " of these (" + Format.Whole(pk.Charges) + " " + Totems.Unit(item.Totem.Kind) + " left on the current one). Pocketing adds to it.";
            else if (pk != null)
            {
                long back = Totems.Refund(c, st, pick);
                line = name + " holds " + Format.Whole(pk.Count) + " × " + pkItem.Name + ". Pocketing sends " + (back == pk.Count ? "them" : Format.Whole(back))
                    + " back to the bank" + (back < pk.Count ? " (the started one is used up)" : "") + ".";
            }
            else line = name + " holds your " + pkItem.Name + ". Pocketing sends it back to the bank.";
            // The first pocket's totem of the same kind is used first.
            if (pick == EquipSlot.Pocket2)
            {
                var d = Totems.Def(c, st, EquipSlot.Pocket);
                if (d != null && d.Kind == item.Totem.Kind) line += " Pocket 1's totem goes first.";
            }
            detailBody.Add(Ui.Text(line, "dim", "small", "detail-line"));

            var buttons = Ui.Div("row", "pocket-buttons");
            long have = st.Bank.Count(item.Id);
            string why = game.CanEquip(item.Id, pick);
            var put = Ui.Btn(why == null ? "Pocket all (" + Format.Compact(have) + ")" : why, () =>
            {
                string reason;
                if (game.Equip(item.Id, pick, out reason))
                    toasts.Show(Format.Whole(have) + " × " + item.Name + " in " + name.ToLowerInvariant() + ": " + Totems.Describe(item.Totem), "toast-level", null, Art.Item(item.Id));
                else toasts.Show(reason, "toast-danger");
                dirty = detailDirty = true;
            }, why == null ? "btn-primary" : "btn-ghost", "btn-small");
            put.SetEnabled(why == null);
            buttons.Add(put);
            if (pkItem != null)
            {
                buttons.Add(Ui.Btn("Take out", () =>
                {
                    long before = st.Bank.Count(pkItem.Id);
                    game.Unequip(pick);
                    long back = st.Bank.Count(pkItem.Id) - before;
                    toasts.Show(back > 0 ? Format.Whole(back) + " × " + pkItem.Name + " back to the bank" : "Emptied " + name.ToLowerInvariant() + " (the started totem was used up)", "toast-info", null, Art.Item(pkItem.Id));
                    dirty = detailDirty = true;
                }, "btn-ghost", "btn-small"));
            }
            detailBody.Add(buttons);
        }

        void BuildDetail()
        {
            detailBody.Clear();
            detailCard = null;
            var item = game.Content.Item(selectedId);
            detail.EnableInClassList("empty", item == null);
            if (item == null)
            {
                detailBody.Add(Ui.Text("Select an item", "dim"));
                return;
            }
            // Same simple card as on hover (category, sell price, bank count, sources, uses), then the buttons.
            detailCard = Ui.Div("item-detail-card");
            detailBody.Add(detailCard);
            FillDetailCard();
            if (item.Contents != null && game.State.Bank.Count(item.Id) > 0)
            {
                // Searching is the default use (no skill needed, worth more than selling), so it comes first.
                var search = Ui.Div("row", "sell-row", "detail-search-row");
                search.Add(Ui.Btn("Search 1", () => { toasts.Search(game, item.Id, 1); dirty = detailDirty = true; }, "btn-primary"));
                search.Add(Ui.Btn("Search all", () => { toasts.Search(game, item.Id, game.State.Bank.Count(item.Id)); dirty = detailDirty = true; }, "btn-primary"));
                detailBody.Add(search);
            }
            if (openWiki != null) detailBody.Add(Ui.Btn("Open in wiki", () => openWiki(item.Id), "btn-ghost", "btn-small"));
            if (game.IsBankPlaceholder(item.Id))
            {
                detailBody.Add(Ui.Text("Placeholder: this slot waits for the item to come back.", "dim", "small", "detail-line"));
                detailBody.Add(Ui.Btn("Remove placeholder", () => { game.RemoveBankPlaceholder(item.Id); selectedId = null; dirty = detailDirty = true; }, "btn-ghost", "btn-small"));
            }
            var tabsList = game.State.BankTabs;
            if (tabsList.Count > 0)
            {
                // File the item in one of the player's tabs (or none). Dragging onto a tab does the same.
                int filed = game.BankTabOf(item.Id);
                var row = Ui.Div("chip-row", "bank-file-row");
                row.Add(Ui.Text("Tab", "dim", "small", "bank-file-label"));
                for (int i = -1; i < tabsList.Count; i++)
                {
                    int index = i;
                    var chip = Ui.Btn(i < 0 ? "None" : game.BankTabLabel(i), () => { game.SetItemBankTab(item.Id, index); dirty = detailDirty = true; }, "chip");
                    if (i >= 0 && tabsList[i].IconId != null) chip.Insert(0, ItemIcon.Plain(game.Content.Item(tabsList[i].IconId), tabsList[i].IconId, "icon-small"));
                    chip.EnableInClassList("selected", i == filed);
                    row.Add(chip);
                }
                detailBody.Add(row);
            }
            bool locked = game.State.LockedItems.Contains(item.Id);
            if (item.Category != ItemCategory.Currency)
            {
                var lockBtn = Ui.Btn(locked ? "Locked: won't sell" : "Lock (keep from selling)",
                    () => { game.SetLocked(item.Id, !locked); dirty = detailDirty = true; }, locked ? "btn-primary" : "btn-ghost", "btn-small", "bank-lock");
                lockBtn.Insert(0, LockIcon("btn-icon"));
                detailBody.Add(lockBtn);
            }
            if (item.Heal > 0)
            {
                bool isFood = game.State.FoodItemId == item.Id;
                detailBody.Add(Ui.Btn(isFood ? "Equipped as food" : "Use as combat food",
                    () => { game.SetFood(isFood ? null : item.Id); dirty = detailDirty = true; }, isFood ? "btn-ghost" : "btn-secondary"));
            }
            if (item.Stature > 0)
            {
                bool isTea = game.State.TeaItemId == item.Id;
                detailBody.Add(Ui.Btn(isTea ? "Drinking while thieving" : "Drink while thieving",
                    () => { game.SetTea(isTea ? null : item.Id); dirty = detailDirty = true; }, isTea ? "btn-ghost" : "btn-secondary"));
            }
            if (item.Equip != null) BuildEquip(item);
            if (item.Totem != null) BuildPockets(item);
        }
    }
}
