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
            // The count goes on the icon; the "In your bank" row becomes the stack's worth.
            bool sells = item != null && item.Category != ItemCategory.Currency && item.SellValue > 0;
            foreach (var sec in tip.Sections)
                for (int i = sec.Lines.Count - 1; i >= 0; i--)
                    if (sec.Lines[i].Label == "In your bank")
                    {
                        if (sells && detailCount > 0) sec.Lines[i] = new WikiLine("Stack worth", Format.Compact(detailCount * item.SellValue) + "g", null, Wiki.ToneGood);
                        else sec.Lines.RemoveAt(i);
                    }
            var icon = Ui.Div("item-detail-icon");
            icon.Add(ItemIcon.Make(item, selectedId, "icon-large"));
            icon.Add(Ui.Text(Format.Compact(detailCount), "item-detail-count"));
            HoverCard.Fill(detailCard, tip, icon);
        }

        // The pocket picked for the selected totem (-1 = pick a default when it's selected).
        int pocketPick = -1;
        string pocketPickFor;

        /// <summary>
        /// A totem's pocket picker: one chip per pocket showing what's in it, a line on what pocketing does there (adds to
        /// it, swaps it out, or waits behind an earlier pocket of the same kind), and Pocket / Take out buttons.
        /// </summary>
        void BuildPockets(ItemDef item)
        {
            var st = game.State;
            var c = game.Content;
            if (pocketPickFor != item.Id || pocketPick < 0 || pocketPick >= st.Pockets.Length)
            {
                // Default: the pocket that already holds it, else the first empty one, else the first.
                pocketPickFor = item.Id;
                pocketPick = Totems.PocketOf(st, item.Id);
                for (int i = 0; pocketPick < 0 && i < st.Pockets.Length; i++) if (Totems.Def(c, st.Pockets[i]) == null) pocketPick = i;
                if (pocketPick < 0) pocketPick = 0;
            }
            var row = Ui.Div("chip-row", "bank-file-row", "pocket-row");
            row.Add(Ui.Text("Pocket", "dim", "small", "bank-file-label"));
            for (int i = 0; i < st.Pockets.Length; i++)
            {
                int index = i;
                var p = st.Pockets[i];
                var def = Totems.Def(c, p);
                var held = def != null ? c.Item(p.ItemId) : null;
                var chip = Ui.Btn((i + 1).ToString(), () => { pocketPick = index; detailDirty = true; }, "chip", "pocket-chip");
                chip.EnableInClassList("selected", i == pocketPick);
                chip.EnableInClassList("empty", held == null);
                if (held != null)
                {
                    chip.Add(ItemIcon.Plain(held, held.Id, "icon-small"));
                    chip.Add(Ui.Text("×" + Format.Compact(p.Count), "small", "pocket-count"));
                    HoverCard.Hint(chip, Totems.PocketName(i) + ": " + Format.Whole(p.Count) + " × " + held.Name + "\n" + Format.Whole(p.Charges) + " "
                        + Totems.Unit(def.Kind) + " left on the current one" + (Totems.ActiveIndex(c, st, def.Kind) == i ? "" : " (waiting)"));
                }
                else
                {
                    chip.Add(Ui.Text("Empty", "dim", "small", "pocket-count"));
                    HoverCard.Hint(chip, Totems.PocketName(i) + ": empty");
                }
                row.Add(chip);
            }
            detail.Add(row);

            var pk = st.Pockets[pocketPick];
            var pkDef = Totems.Def(c, pk);
            var pkItem = pkDef != null ? c.Item(pk.ItemId) : null;
            string name = Totems.PocketName(pocketPick);
            string line;
            if (pkItem == null) line = name + " is empty.";
            else if (pk.ItemId == item.Id) line = name + " holds " + Format.Whole(pk.Count) + " of these (" + Format.Whole(pk.Charges) + " " + Totems.Unit(pkDef.Kind) + " left on the current one). Pocketing adds to it.";
            else
            {
                long back = Totems.Refund(c, pk);
                line = name + " holds " + Format.Whole(pk.Count) + " × " + pkItem.Name + ". Pocketing sends " + (back == pk.Count ? "them" : Format.Whole(back))
                    + " back to the bank" + (back < pk.Count ? " (the started one is used up)" : "") + ".";
            }
            // An earlier pocket of the same kind is used first.
            int first = -1;
            for (int i = 0; i < pocketPick && first < 0; i++) { var d = Totems.Def(c, st.Pockets[i]); if (d != null && d.Kind == item.Totem.Kind) first = i; }
            if (first >= 0) line += " " + Totems.PocketName(first) + "'s totem goes first.";
            detail.Add(Ui.Text(line, "dim", "small", "detail-line"));

            var buttons = Ui.Div("row", "pocket-buttons");
            long have = st.Bank.Count(item.Id);
            string why = game.CanPocketTotem(item.Id, pocketPick);
            var put = Ui.Btn(why == null ? "Pocket all (" + Format.Compact(have) + ")" : why, () =>
            {
                string reason;
                int at = pocketPick;
                if (game.PocketTotem(item.Id, at, out reason))
                    toasts.Show(Format.Whole(have) + " × " + item.Name + " in " + Totems.PocketName(at).ToLowerInvariant() + ": " + Totems.Describe(item.Totem), "toast-level", null, Art.Item(item.Id));
                else toasts.Show(reason, "toast-danger");
                dirty = detailDirty = true;
            }, why == null ? "btn-primary" : "btn-ghost", "btn-small");
            put.SetEnabled(why == null);
            buttons.Add(put);
            if (pkItem != null)
            {
                buttons.Add(Ui.Btn("Take out", () =>
                {
                    long back = game.EmptyPocket(pocketPick);
                    toasts.Show(back > 0 ? Format.Whole(back) + " × " + pkItem.Name + " back to the bank" : "Emptied " + name.ToLowerInvariant() + " (the started totem was used up)", "toast-info", null, Art.Item(pkItem.Id));
                    dirty = detailDirty = true;
                }, "btn-ghost", "btn-small"));
            }
            detail.Add(buttons);
        }

        void BuildDetail()
        {
            detail.Clear();
            detailCard = null;
            var item = game.Content.Item(selectedId);
            if (item == null)
            {
                detail.Add(Ui.Text("Select an item", "dim"));
                return;
            }
            // Same simple card as on hover (category, sell price, bank count, sources, uses), then the buttons.
            detailCard = Ui.Div("item-detail-card");
            detail.Add(detailCard);
            FillDetailCard();
            if (item.Contents != null && game.State.Bank.Count(item.Id) > 0)
            {
                // Searching is the default use (no skill needed, worth more than selling), so it comes first.
                var search = Ui.Div("row", "sell-row", "detail-search-row");
                search.Add(Ui.Btn("Search 1", () => { toasts.Search(game, item.Id, 1); dirty = detailDirty = true; }, "btn-primary"));
                search.Add(Ui.Btn("Search all", () => { toasts.Search(game, item.Id, game.State.Bank.Count(item.Id)); dirty = detailDirty = true; }, "btn-primary"));
                detail.Add(search);
            }
            if (openWiki != null) detail.Add(Ui.Btn("Open in wiki", () => openWiki(item.Id), "btn-ghost", "btn-small"));
            if (game.IsBankPlaceholder(item.Id))
            {
                detail.Add(Ui.Text("Placeholder: this slot waits for the item to come back.", "dim", "small", "detail-line"));
                detail.Add(Ui.Btn("Remove placeholder", () => { game.RemoveBankPlaceholder(item.Id); selectedId = null; dirty = detailDirty = true; }, "btn-ghost", "btn-small"));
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
                    var chip = Ui.Btn(i < 0 ? "None" : tabsList[i].Name, () => { game.SetItemBankTab(item.Id, index); dirty = detailDirty = true; }, "chip");
                    if (i >= 0 && tabsList[i].IconId != null) chip.Insert(0, ItemIcon.Plain(game.Content.Item(tabsList[i].IconId), tabsList[i].IconId, "icon-small"));
                    chip.EnableInClassList("selected", i == filed);
                    row.Add(chip);
                }
                detail.Add(row);
            }
            bool locked = game.State.LockedItems.Contains(item.Id);
            if (item.Category != ItemCategory.Currency)
            {
                var lockBtn = Ui.Btn(locked ? "Locked: won't sell" : "Lock (keep from selling)",
                    () => { game.SetLocked(item.Id, !locked); dirty = detailDirty = true; }, locked ? "btn-primary" : "btn-ghost", "btn-small", "bank-lock");
                lockBtn.Insert(0, LockIcon("btn-icon"));
                detail.Add(lockBtn);
            }
            if (item.Heal > 0)
            {
                bool isFood = game.State.FoodItemId == item.Id;
                detail.Add(Ui.Btn(isFood ? "Equipped as food" : "Use as combat food",
                    () => { game.SetFood(isFood ? null : item.Id); dirty = detailDirty = true; }, isFood ? "btn-ghost" : "btn-secondary"));
            }
            if (item.Equip != null)
            {
                string why = game.CanEquip(item.Id);
                var equip = Ui.Btn(why == null ? "Equip" : why, () =>
                {
                    string reason;
                    if (game.Equip(item.Id, out reason)) toasts.Show("Equipped " + item.Name, "toast-info", null, Art.Item(item.Id));
                    else toasts.Show(reason, "toast-danger");
                    dirty = detailDirty = true;
                }, why == null ? "btn-primary" : "btn-ghost", "btn-small");
                equip.SetEnabled(why == null);
                detail.Add(equip);
            }
            if (item.Totem != null) BuildPockets(item);
        }
    }
}
