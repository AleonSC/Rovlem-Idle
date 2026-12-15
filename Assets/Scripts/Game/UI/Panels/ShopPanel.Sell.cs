using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    // The Sell tab: sortable bank list, typed amounts, Sell all.
    public sealed partial class ShopPanel : Panel
    {
        sealed class SellRow
        {
            public VisualElement Root;
            public ItemDef Item;
            public Label Count;
            public Label Total;
            public TextField Amount;
            /// <summary>The field's text when last read, so typing is parsed only when it changes.</summary>
            public string LastText = "";
            public long Value = 1;
            public Button SellBtn;
            public VisualElement Counter;
            /// <summary>Which layout the Sell button is placed for (portrait: on the top line, before the counter).</summary>
            public bool PortraitOrder;
            public readonly List<Button> Buttons = new List<Button>();
        }

        /// <summary>Leaving the Sell tab: everything it listed has been seen, so it stops showing as new.</summary>
        void MarkListedSeen()
        {
            foreach (var r in liveRows) game.MarkSellSeen(r.Item.Id);
            newCheck.Reset();
        }

        void MarkSellSort() { Ui.MarkSelected(sellSortRow, sellSort); }

        /// <summary>Sellable stacks in the chosen order; ties keep first-found order so rows don't jump.</summary>
        void SortedSellStacks()
        {
            var c = game.Content;
            sellStacks.Clear();
            foreach (var stack in game.State.Bank.Items)
            {
                var item = c.Item(stack.ItemId);
                if (item == null || item.Category == ItemCategory.Currency || item.SellValue <= 0) continue;
                sellStacks.Add(stack);
            }
            if (sellSort == SellSort.Found) return;
            Ui.StableSort(sellStacks, (a, b) =>
            {
                var ia = c.Item(a.ItemId);
                var ib = c.Item(b.ItemId);
                int x = 0;
                switch (sellSort)
                {
                    case SellSort.Name: x = string.Compare(ia.Name, ib.Name, StringComparison.CurrentCulture); break;
                    case SellSort.Total: x = (ib.SellValue * b.Count).CompareTo(ia.SellValue * a.Count); break;
                    case SellSort.Price: x = ib.SellValue.CompareTo(ia.SellValue); break;
                    case SellSort.Count: x = b.Count.CompareTo(a.Count); break;
                    case SellSort.Category: x = ((int)ia.Category).CompareTo((int)ib.Category); break;
                }
                return x;
            });
        }

        void RefreshSell()
        {
            if (!sellDirty) return;
            sellDirty = false;
            SortedSellStacks();
            sellRows.Begin();
            liveRows.Clear();
            int lockedKinds = 0;
            foreach (var stack in sellStacks)
            {
                var item = game.Content.Item(stack.ItemId);
                var row = sellRows.Get(item.Id);
                Ui.SetText(row.Count, "×" + Format.Compact(stack.Count));
                Ui.SetText(row.Total, Format.Compact(game.SellPrice(item.Id, stack.Count)) + "g");
                bool locked = game.State.LockedItems.Contains(item.Id);
                row.Root.EnableInClassList("locked", locked);
                if (locked) lockedKinds++;
                row.Root.EnableInClassList("new", game.IsNewToSell(item.Id));
                foreach (var b in row.Buttons) b.SetEnabled(!locked);
                row.Amount.SetEnabled(!locked);
                liveRows.Add(row);
                PlaceSellButton(row);
                // Re-clamp to the new count, but leave the field alone unless it asks for more than you now have
                // (the bank changes while you type, and rewriting the field would fight the typing).
                if (ParseAmount(row.Amount.value ?? "") > Math.Max(1, stack.Count)) SetAmount(row, stack.Count);
                else row.LastText = null; // PollAmounts re-reads it against the new count
            }
            sellRows.End();
            int kinds = sellRows.Count;
            Ui.SetText(sellSummary, kinds == 0 ? "Nothing to sell yet. Gather something first."
                : kinds + (kinds == 1 ? " kind of item" : " kinds of items")
                  + (lockedKinds > 0 ? "  ·  " + lockedKinds + " locked won't be sold" : "")
                  + CoinBlessingNote());
            UpdateSellAll();
        }

        /// <summary>"  ·  +5% coins from Aurel" while the patron's blessing raises sell prices, else "".</summary>
        string CoinBlessingNote()
        {
            double bonus = Devotion.Bonus(game.Content, game.State, BlessingKind.Coins, null);
            var patron = Devotion.Patron(game.Content, game.State);
            return bonus <= 0 || patron == null ? "" : "  ·  +" + Format.Percent(bonus) + " coins from " + patron.Name;
        }

        SellRow MakeRow(ItemDef item)
        {
            // A square box: the item in a well, NEW tag and name (a link) over "5g each", ×count, gold total, the
            // counter, Max and a red Sell.
            var r = new SellRow { Root = Ui.Div("sell-row-item"), Item = item };
            var well = Ui.Div("shop-well", "sell-well");
            well.Add(ItemIcon.Make(item, item.Id, "icon-small"));
            r.Root.Add(well);
            // Pointing at a row counts as seeing it.
            r.Root.RegisterCallback<PointerEnterEvent>(e =>
            {
                if (!r.Root.ClassListContains("new")) return;
                game.MarkSellSeen(item.Id);
                r.Root.EnableInClassList("new", false);
                newCheck.Reset();
            });
            var col = Ui.Div("sell-name-col");
            var line = Ui.Div("row", "sell-name-line");
            var isNew = Banner.Tag("NEW", "small", "sell-new"); // shown by USS while the row is .new
            isNew.pickingMode = PickingMode.Ignore;
            line.Add(isNew);
            line.Add(WikiLinks.Item(game.Content, item.Id, "sell-name"));
            col.Add(line);
            col.Add(Ui.Text(item.SellValue + "g each", "sell-each"));
            r.Root.Add(col);
            r.Count = Ui.Text("", "sell-count");
            r.Root.Add(r.Count);
            r.Total = Ui.Text("", "gold-text", "sell-total");
            r.Root.Add(r.Total);

            var counter = Ui.Div("sell-counter");
            foreach (var step in new long[] { 100, 50, 10, 1 })
            {
                long d = step;
                var b = Ui.Btn("−" + d, () => SetAmount(r, r.Value - d), "btn-ghost", "btn-small", "sell-step");
                if (d == 50) b.AddToClassList("step-50"); // hidden in portrait to fit
                if (d == 100) b.AddToClassList("first"); // the counter's first button
                counter.Add(b);
                r.Buttons.Add(b);
            }
            r.Amount = new TextField { maxLength = 12, value = "1" };
            r.Amount.AddToClassList("sell-amount");
            r.LastText = "1";
            // Typing is read in PollAmounts; leaving the field tidies it (empty or junk becomes the clamped number).
            r.Amount.RegisterCallback<FocusOutEvent>(e => SetAmount(r, r.Value));
            counter.Add(r.Amount);
            foreach (var step in new long[] { 1, 10, 50, 100 })
            {
                long d = step;
                var b = Ui.Btn("+" + d, () => SetAmount(r, r.Value + d), "btn-ghost", "btn-small", "sell-step");
                if (d == 50) b.AddToClassList("step-50");
                counter.Add(b);
                r.Buttons.Add(b);
            }
            var max = Ui.Btn("Max", () => SetAmount(r, game.State.Bank.Count(item.Id)), "btn-ghost", "btn-small", "sell-max");
            counter.Add(max);
            r.Root.Add(counter);
            r.Counter = counter;
            r.SellBtn = Ui.Btn("Sell", () => SellRowAmount(r), "btn-danger", "btn-small", "sell-go"); // red: it sells
            r.Root.Add(r.SellBtn);
            r.Buttons.Add(max);
            r.Buttons.Add(r.SellBtn);
            return r;
        }

        /// <summary>Clamp to 1..bank count, write it into the field, and update the Sell button's price.</summary>
        void SetAmount(SellRow r, long v)
        {
            long have = game.State.Bank.Count(r.Item.Id);
            r.Value = Math.Max(1, Math.Min(v, Math.Max(1, have)));
            string text = r.Value.ToString();
            if (r.Amount.value != text) r.Amount.value = text;
            r.LastText = text;
            UpdateSellBtn(r);
        }

        void UpdateSellBtn(SellRow r)
        {
            Ui.SetText(r.SellBtn, "Sell · " + Format.Compact(game.SellPrice(r.Item.Id, r.Value)) + "g");
        }

        /// <summary>Read typed amounts (digits only). Clamping waits for focus-out or Sell, so typing isn't fought.</summary>
        void PollAmounts()
        {
            foreach (var r in liveRows)
            {
                string t = r.Amount.value ?? "";
                if (t == r.LastText) continue;
                r.LastText = t;
                long v = ParseAmount(t);
                long have = game.State.Bank.Count(r.Item.Id);
                r.Value = Math.Max(1, Math.Min(v, Math.Max(1, have)));
                UpdateSellBtn(r);
            }
        }

        static long ParseAmount(string t)
        {
            long v = 0;
            foreach (char ch in t)
            {
                if (ch < '0' || ch > '9') continue;
                if (v > long.MaxValue / 10 - 9) return long.MaxValue;
                v = v * 10 + (ch - '0');
            }
            return v;
        }

        void SellRowAmount(SellRow r)
        {
            PollAmounts();
            toasts.Sell(game, r.Item.Id, r.Value);
            sellDirty = true;
        }

        void UpdateSellAll()
        {
            long v = game.ValueOfSellAll();
            sellAllBtn.SetEnabled(v > 0);
            Ui.SetText(sellAllLabel, confirmUntil > 0 ? "Sure? Sell for " + Format.Compact(v) + "g" : v > 0 ? "Sell all unlocked  ·  " + Format.Compact(v) + "g" : "Sell all unlocked");
            sellAllBtn.EnableInClassList("confirming", confirmUntil > 0);
        }

        void SellAllClicked()
        {
            // A double-click mustn't answer its own "Sure?": the confirming click has to come a moment later.
            if (Settings.ConfirmSellAll && confirmUntil > 0 && Ui.TooSoon(confirmUntil - 4f)) return;
            if (Settings.ConfirmSellAll && confirmUntil < 0)
            {
                confirmUntil = Time.unscaledTime + 4f;
                UpdateSellAll();
                return;
            }
            confirmUntil = -1;
            long coins = game.SellAllUnlocked();
            if (coins > 0) toasts.Show("Sold everything unlocked for " + Format.Compact(coins) + " coins", "toast-info", null, Art.Item(ItemIds.Coins));
            sellDirty = true;
        }
    }
}
