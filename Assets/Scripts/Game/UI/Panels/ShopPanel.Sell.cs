using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    // The Sell tab (mockups/shop-sell, option A): a filter box and sort chips over a grid of item tiles; the picked
    // tile's sell card (big portrait, have / each / all worth, amount field with −/+, a slider, quick picks, one red
    // SELL button and a lock toggle) at the right; under the grid in portrait, compacted (no slider, lock beside SELL); then a footer with what the unlocked items are worth and
    // "Sell all unlocked".
    public sealed partial class ShopPanel : Panel
    {
        sealed class SellTile
        {
            public VisualElement Root;
            public ItemDef Item;
            public Label Count, Worth;
            public VisualElement Lock;
        }

        enum SellSort { Found, Name, Worth, Count, Category }
        SellSort sellSort;
        VisualElement sellSortRow;
        TextField sellFilter;
        string sellFilterText = "";
        KeyedRows<SellTile> sellTiles;
        readonly List<ItemStack> sellStacks = new List<ItemStack>();
        readonly List<SellTile> liveTiles = new List<SellTile>();
        Label sellEmpty, sellWorth, sellSummary, sellAllLabel;
        Button sellAllBtn;

        // The sell card.
        string sellPick;
        long sellAmount = 1;
        string sellLastText = "1";
        VisualElement sellCard, sellCardBody, sellPortraitSprite, sellNameSlot, sellSliderFill, sellSliderKnob, sellSlider;
        Label sellCardEmpty, sellCategory, sellHave, sellEach, sellAllWorth, sellLockedNote;
        TextField sellAmountField;
        Button sellGo, sellLockBtn;
        Label sellLockLabel;
        readonly List<Button> sellControls = new List<Button>();

        void BuildSell(VisualElement view)
        {
            var body = Ui.Div("sell-body");
            var left = Ui.Div("sell-left");

            // Tools: filter box (the bank's look) and sort chips.
            var tools = Ui.Div("row", "sell-tools");
            var searchBox = Ui.Div("bank-search", "sell-search");
            sellFilter = new TextField { value = "" };
            sellFilter.AddToClassList("bank-search-input");
            sellFilter.textEdition.placeholder = "Filter items…";
            sellFilter.textEdition.hidePlaceholderOnFocus = true;
            searchBox.Add(sellFilter);
            var glass = Art.Sprite(Art.Skill("magnifier"), 0, "Filter", "bank-search-icon");
            glass.pickingMode = PickingMode.Ignore;
            searchBox.Add(glass);
            tools.Add(searchBox);
            sellSortRow = Ui.Div("chip-row", "bank-sort", "sell-sort");
            sellSortRow.Add(Ui.Text("Sort", "dim", "bank-sort-label", "sell-sort-label"));
            foreach (SellSort ss in Enum.GetValues(typeof(SellSort)))
            {
                var mode = ss;
                var chip = Ui.Btn(ss.ToString(), () => { sellSort = mode; MarkSellSort(); sellDirty = true; }, "chip", "sell-sort-chip");
                chip.userData = mode;
                sellSortRow.Add(chip);
            }
            HoverCard.Hint(sellSortRow, "Found: the order you first got them. Worth: what the whole stack sells for.");
            var sortScroll = new Carousel("sell-sort-scroll");
            sortScroll.SetHorizontal(true);
            sortScroll.Add(sellSortRow);
            tools.Add(sortScroll);
            left.Add(tools);
            MarkSellSort();

            var scroll = new Carousel("panel-scroll", "sell-scroll");
            var grid = Ui.Div("sell-grid");
            sellTiles = new KeyedRows<SellTile>(grid, id => MakeSellTile(game.Content.Item(id)), t => t.Root);
            scroll.Add(grid);
            sellEmpty = Ui.Text("", "dim", "sell-empty");
            scroll.Add(sellEmpty);
            left.Add(scroll);
            body.Add(left);

            body.Add(BuildSellCard());
            view.Add(body);

            // Footer: what the unlocked items are worth, kinds and locks, and the red "◆ Sell all unlocked · 44.3Kg".
            var bar = Banner.Card("sell-bar", "dim");
            var worthCol = Ui.Div("sell-worth-col");
            worthCol.Add(Ui.Text("UNLOCKED WORTH", "sell-worth-label"));
            var worthRow = Ui.Div("row", "sell-worth-row");
            worthRow.Add(Art.Sprite(Art.Item(ItemIds.Coins), 0, "Coins", "sell-worth-icon"));
            sellWorth = Ui.Text("", "sell-worth");
            worthRow.Add(sellWorth);
            worthCol.Add(worthRow);
            bar.Add(worthCol);
            sellSummary = Ui.Text("", "sell-summary");
            bar.Add(sellSummary);
            sellAllBtn = Ui.Btn("", SellAllClicked, "btn-danger", "sell-all");
            sellAllBtn.Add(Ui.Div("sell-all-diamond"));
            sellAllLabel = Ui.Text("Sell all unlocked", "sell-all-label");
            sellAllBtn.Add(sellAllLabel);
            HoverCard.Hint(sellAllBtn, "Sells every unlocked item. Locked items and your combat food are kept.");
            bar.Add(sellAllBtn);
            view.Add(bar);
        }

        VisualElement BuildSellCard()
        {
            sellCard = Banner.Card("sell-card");
            sellCardEmpty = Ui.Text("Pick an item to sell it.", "dim", "sell-card-empty");
            sellCard.Add(sellCardEmpty);
            sellCardBody = Ui.Div("sell-card-body");
            sellCard.Add(sellCardBody);

            Label kick;
            sellCardBody.Add(Banner.Kicker("SELLING", out kick, "sell-kicker"));
            sellPortraitSprite = Art.Slot(0);
            sellCardBody.Add(Banner.Frame(sellPortraitSprite, "sell-portrait"));
            sellNameSlot = Ui.Div("sell-name-slot");
            sellCardBody.Add(sellNameSlot);
            sellCategory = Banner.Tag("", "small", "sell-category");
            sellCardBody.Add(sellCategory);

            var stats = Ui.Div("sell-stats");
            sellHave = SellStat(stats, "YOU HAVE");
            sellEach = SellStat(stats, "EACH");
            sellAllWorth = SellStat(stats, "ALL WORTH");
            sellAllWorth.AddToClassList("gold-text");
            sellCardBody.Add(stats);

            sellCardBody.Add(Banner.Section("Amount", null, "sell-amount-title"));
            var amountRow = Ui.Div("row", "sell-amount-row");
            var minus = Ui.IconBtn("icon_minus", () => SetSellAmount(sellAmount - 1), "One less", "sell-step");
            amountRow.Add(minus);
            sellAmountField = new TextField { maxLength = 12, value = "1" };
            sellAmountField.AddToClassList("sell-amount");
            // Typing is read in PollSell; leaving the field tidies it (empty or junk becomes the clamped number).
            sellAmountField.RegisterCallback<FocusOutEvent>(e => SetSellAmount(sellAmount));
            amountRow.Add(sellAmountField);
            var plus = Ui.IconBtn("icon_plus", () => SetSellAmount(sellAmount + 1), "One more", "sell-step");
            amountRow.Add(plus);
            sellCardBody.Add(amountRow);
            sellControls.Add(minus);
            sellControls.Add(plus);

            // Slider: drag or click along the track to pick a share of the stack.
            sellSlider = Ui.Div("sell-slider");
            sellSliderFill = Ui.Div("sell-slider-fill");
            sellSliderFill.pickingMode = PickingMode.Ignore;
            sellSlider.Add(sellSliderFill);
            sellSliderKnob = Ui.Div("sell-slider-knob");
            sellSliderKnob.pickingMode = PickingMode.Ignore;
            sellSlider.Add(sellSliderKnob);
            sellSlider.RegisterCallback<PointerDownEvent>(e =>
            {
                if (!SellPickable()) return;
                sellSlider.CapturePointer(e.pointerId);
                SlideTo(e.localPosition.x);
            });
            sellSlider.RegisterCallback<PointerMoveEvent>(e => { if (sellSlider.HasPointerCapture(e.pointerId)) SlideTo(e.localPosition.x); });
            sellSlider.RegisterCallback<PointerUpEvent>(e => sellSlider.ReleasePointer(e.pointerId));
            sellCardBody.Add(sellSlider);

            var quick = Ui.Div("row", "sell-quick");
            QuickPick(quick, "1", h => 1);
            QuickPick(quick, "10", h => 10);
            QuickPick(quick, "100", h => 100);
            QuickPick(quick, "Half", h => h / 2);
            QuickPick(quick, "Keep 1", h => h - 1);
            QuickPick(quick, "All", h => h);
            sellCardBody.Add(quick);

            sellCardBody.Add(Ui.Div("sell-card-spacer")); // pushes the Sell button to the card's bottom
            var foot = Ui.Div("sell-card-foot");
            sellGo = Ui.Btn("", SellPicked, "btn-danger", "sell-go"); // red: it sells
            foot.Add(sellGo);
            sellLockedNote = Ui.Text("Locked: Sell all keeps it, and it can't be sold.", "dim", "sell-locked-note");
            foot.Add(sellLockedNote);
            sellLockBtn = Ui.Btn("", ToggleSellLock, "btn-ghost", "btn-small", "btn-icon-text", "sell-lock");
            sellLockBtn.Add(Art.Sprite(Art.Load("Ui", "unlock"), 0, "Lock", "btn-icon-img", "sell-lock-open"));
            sellLockBtn.Add(Art.Sprite(Art.Load("Ui", "lock"), 0, "Unlock", "btn-icon-img", "sell-lock-shut"));
            sellLockLabel = Ui.Text("", "btn-icon-label");
            sellLockBtn.Add(sellLockLabel);
            HoverCard.Hint(sellLockBtn, "Lock: Sell all keeps it, and it can't be sold."); // portrait shows the icon only
            foot.Add(sellLockBtn);
            sellCardBody.Add(foot);
            sellControls.Add(sellGo);
            return sellCard;
        }

        static Label SellStat(VisualElement row, string caps)
        {
            var cell = Ui.Div("sell-stat");
            cell.Add(Ui.Text(caps, "sell-stat-label"));
            var v = Ui.Text("", "sell-stat-value");
            cell.Add(v);
            row.Add(cell);
            return v;
        }

        void QuickPick(VisualElement row, string label, Func<long, long> amount)
        {
            var b = Ui.Btn(label, () => SetSellAmount(amount(game.State.Bank.Count(sellPick ?? ""))), "btn-ghost", "btn-small", "sell-quick-btn");
            row.Add(b);
            sellControls.Add(b);
        }

        SellTile MakeSellTile(ItemDef item)
        {
            // A square tile: count top left, the item in a well, its name and gold worth under it, a padlock top right when
            // locked, NEW top right while unseen. Click to pick it for the sell card.
            var t = new SellTile { Root = Ui.Div("sell-tile"), Item = item };
            t.Root.userData = item.Id;
            var well = Ui.Div("shop-well", "sell-tile-well");
            well.Add(ItemIcon.Make(item, item.Id, "icon-large"));
            t.Root.Add(well);
            t.Count = Ui.Text("", "sell-tile-count");
            t.Count.pickingMode = PickingMode.Ignore;
            t.Root.Add(t.Count);
            t.Root.Add(Ui.Text(item.Name, "sell-tile-name"));
            t.Worth = Ui.Text("", "sell-tile-worth");
            t.Root.Add(t.Worth);
            t.Lock = Art.Sprite(Art.Load("Ui", "lock"), 0, "Locked", "sell-tile-lock");
            t.Lock.pickingMode = PickingMode.Ignore;
            t.Root.Add(t.Lock);
            var isNew = Banner.Tag("NEW", "small", "sell-new"); // shown by USS while the tile is .new
            isNew.pickingMode = PickingMode.Ignore;
            t.Root.Add(isNew);
            // Pointing at a tile counts as seeing it.
            t.Root.RegisterCallback<PointerEnterEvent>(e =>
            {
                if (!t.Root.ClassListContains("new")) return;
                game.MarkSellSeen(item.Id);
                t.Root.EnableInClassList("new", false);
                newCheck.Reset();
            });
            Ui.OnClick(t.Root, e => PickSell(item.Id));
            return t;
        }

        /// <summary>Leaving the Sell tab: everything it listed has been seen, so it stops showing as new.</summary>
        void MarkListedSeen()
        {
            foreach (var t in liveTiles) game.MarkSellSeen(t.Item.Id);
            newCheck.Reset();
        }

        void MarkSellSort() { Ui.MarkSelected(sellSortRow, sellSort); }

        /// <summary>Sellable stacks in the chosen order; ties keep first-found order so tiles don't jump.</summary>
        void SortedSellStacks()
        {
            var c = game.Content;
            sellStacks.Clear();
            foreach (var stack in game.State.Bank.Items)
            {
                var item = c.Item(stack.ItemId);
                if (item == null || item.Category == ItemCategory.Currency || item.SellValue <= 0 || stack.Count <= 0) continue;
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
                    case SellSort.Worth: x = game.SellPrice(b.ItemId, b.Count).CompareTo(game.SellPrice(a.ItemId, a.Count)); break;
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
            string q = sellFilterText.Trim().ToLowerInvariant();
            sellTiles.Begin();
            liveTiles.Clear();
            int lockedKinds = 0, kinds = 0;
            bool pickShown = false;
            foreach (var stack in sellStacks)
            {
                var item = game.Content.Item(stack.ItemId);
                kinds++;
                bool locked = game.State.LockedItems.Contains(item.Id);
                if (locked) lockedKinds++;
                if (q.Length > 0 && !item.Name.ToLowerInvariant().Contains(q)) continue;
                var t = sellTiles.Get(item.Id);
                Ui.SetText(t.Count, Format.Compact(stack.Count));
                Ui.SetText(t.Worth, Format.Compact(game.SellPrice(item.Id, stack.Count)) + "g");
                t.Root.EnableInClassList("locked", locked);
                Ui.Show(t.Lock, locked);
                t.Root.EnableInClassList("new", game.IsNewToSell(item.Id));
                t.Root.EnableInClassList("selected", item.Id == sellPick);
                if (item.Id == sellPick) pickShown = true;
                liveTiles.Add(t);
            }
            sellTiles.End();
            // The pick sold out or was filtered away: pick the first tile on show (or none).
            if (!pickShown)
            {
                sellPick = liveTiles.Count > 0 ? liveTiles[0].Item.Id : null;
                sellAmount = 1;
                if (sellPick != null) liveTiles[0].Root.EnableInClassList("selected", true);
                ShowSellPick();
            }
            else UpdateSellCard();

            Ui.Show(sellEmpty, liveTiles.Count == 0);
            Ui.SetText(sellEmpty, kinds == 0 ? "Nothing to sell yet. Gather something first." : "Nothing matches \"" + sellFilterText.Trim() + "\".");
            Ui.SetText(sellWorth, Format.Whole(game.ValueOfSellAll()) + "g");
            Ui.SetText(sellSummary, kinds + (kinds == 1 ? " kind" : " kinds")
                + (lockedKinds > 0 ? "  ·  " + lockedKinds + " locked (kept)" : "") + CoinBlessingNote());
            UpdateSellAll();
        }

        /// <summary>"  ·  +5% coins from Aurel" while the patron's blessing raises sell prices, else "".</summary>
        string CoinBlessingNote()
        {
            double bonus = Devotion.Bonus(game.Content, game.State, BlessingKind.Coins, null);
            var patron = Devotion.Patron(game.Content, game.State);
            return bonus <= 0 || patron == null ? "" : "  ·  +" + Format.Percent(bonus) + " coins from " + patron.Name;
        }

        void PickSell(string id)
        {
            if (id == sellPick) return;
            SellTile t;
            if (sellPick != null && sellTiles.TryGet(sellPick, out t)) t.Root.EnableInClassList("selected", false);
            sellPick = id;
            if (sellTiles.TryGet(id, out t)) t.Root.EnableInClassList("selected", true);
            sellAmount = 1;
            ShowSellPick();
        }

        /// <summary>The pick changed: swap the card's portrait, name and category, then its numbers.</summary>
        void ShowSellPick()
        {
            var item = sellPick != null ? game.Content.Item(sellPick) : null;
            Ui.Show(sellCardEmpty, item == null);
            Ui.Show(sellCardBody, item != null);
            if (item == null) return;
            Art.Set(sellPortraitSprite, Art.Item(item.Id));
            sellNameSlot.Clear();
            sellNameSlot.Add(WikiLinks.Item(game.Content, item.Id, "sell-card-name"));
            Ui.SetText(sellCategory, item.Category.ToString().ToUpperInvariant());
            SetSellAmount(sellAmount);
        }

        bool SellPickable() { return sellPick != null && !game.State.LockedItems.Contains(sellPick); }

        /// <summary>Clamp to 1..bank count, write it into the field, and update the card.</summary>
        void SetSellAmount(long v)
        {
            long have = sellPick != null ? game.State.Bank.Count(sellPick) : 0;
            sellAmount = Math.Max(1, Math.Min(v, Math.Max(1, have)));
            string text = sellAmount.ToString();
            if (sellAmountField.value != text) sellAmountField.value = text;
            sellLastText = text;
            UpdateSellCard();
        }

        void SlideTo(float x)
        {
            float w = sellSlider.resolvedStyle.width;
            if (w <= 0) return;
            long have = game.State.Bank.Count(sellPick);
            float f = Mathf.Clamp01(x / w);
            SetSellAmount((long)Math.Round(f * have));
        }

        /// <summary>The card's numbers, slider, Sell label and lock state (the bank or the amount changed).</summary>
        void UpdateSellCard()
        {
            if (sellPick == null) return;
            long have = game.State.Bank.Count(sellPick);
            if (sellAmount > have && have > 0) { sellAmount = have; sellAmountField.value = sellLastText = have.ToString(); }
            Ui.SetText(sellHave, "×" + Format.Whole(have));
            Ui.SetText(sellEach, Format.Whole(game.SellPrice(sellPick, 1)) + "g");
            Ui.SetText(sellAllWorth, Format.Whole(game.SellPrice(sellPick, have)) + "g");
            float f = have > 0 ? Mathf.Clamp01((float)sellAmount / have) : 0;
            sellSliderFill.style.width = Length.Percent(f * 100);
            sellSliderKnob.style.left = Length.Percent(f * 100);
            Ui.SetText(sellGo, "SELL " + Format.Whole(sellAmount) + "  ·  " + Format.Whole(game.SellPrice(sellPick, sellAmount)) + "g");
            bool locked = game.State.LockedItems.Contains(sellPick);
            sellCard.EnableInClassList("locked", locked);
            foreach (var b in sellControls) b.SetEnabled(!locked);
            sellAmountField.SetEnabled(!locked);
            Ui.Show(sellGo, !locked);
            Ui.Show(sellLockedNote, locked);
            Ui.SetText(sellLockLabel, locked ? "Unlock" : "Lock so Sell all keeps it");
        }

        /// <summary>Read the filter and the typed amount (digits only). Clamping waits for focus-out or Sell, so typing isn't fought.</summary>
        void PollSell()
        {
            string f = sellFilter.value ?? "";
            if (f != sellFilterText) { sellFilterText = f; sellDirty = true; }
            if (sellPick == null) return;
            string t = sellAmountField.value ?? "";
            if (t == sellLastText) return;
            sellLastText = t;
            long have = game.State.Bank.Count(sellPick);
            sellAmount = Math.Max(1, Math.Min(ParseAmount(t), Math.Max(1, have)));
            UpdateSellCard();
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

        void SellPicked()
        {
            if (!SellPickable()) return;
            PollSell();
            toasts.Sell(game, sellPick, sellAmount);
            sellDirty = true;
        }

        void ToggleSellLock()
        {
            if (sellPick == null) return;
            game.SetLocked(sellPick, !game.State.LockedItems.Contains(sellPick));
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
