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
        /// came back, rebuild the buttons too: Sell goes or returns, "Remove placeholder" appears, and selling the
        /// last of your food un-equips it.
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

        void BuildDetail()
        {
            detail.Clear();
            detailCard = null;
            var item = game.Content.Item(selectedId);
            if (item == null)
            {
                sheet.Open(false);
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
            if (item.Totem != null)
            {
                var act = Totems.Active(game.State, item.Totem.Kind);
                var actItem = act != null ? game.Content.Item(act.ItemId) : null;
                if (actItem != null)
                    detail.Add(Ui.Text("Active now: " + actItem.Name + ", " + Format.Whole(act.Charges) + " " + Totems.Unit(item.Totem.Kind) + " left"
                        + (act.ItemId == item.Id ? " (using this adds its charges)" : " (using this replaces it)"), "dim", "small"));
                detail.Add(Ui.Btn("Use totem", () =>
                {
                    string reason;
                    if (game.UseTotem(item.Id, out reason)) toasts.Show(item.Name + ": " + Totems.Describe(item.Totem), "toast-level", null, Art.Item(item.Id));
                    else toasts.Show(reason, "toast-danger");
                    dirty = detailDirty = true;
                }, "btn-primary", "btn-small"));
            }
            if (item.Category != ItemCategory.Currency && !locked && game.State.Bank.Count(item.Id) > 0)
            {
                var sell = Ui.Div("row", "sell-row");
                sell.Add(Ui.Btn("Sell 1", () => toasts.Sell(game, item.Id, 1), "btn-secondary", "btn-small"));
                sell.Add(Ui.Btn("Sell half", () => toasts.Sell(game, item.Id, game.State.Bank.Count(item.Id) / 2), "btn-secondary", "btn-small"));
                sell.Add(Ui.Btn("Sell all", () => toasts.Sell(game, item.Id, game.State.Bank.Count(item.Id)), "btn-danger", "btn-small"));
                detail.Add(sell);
            }
        }
    }
}
