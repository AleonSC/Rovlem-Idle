using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    // The Sell tab: everything in the bank that sells, a thing per kind on the shelves with its count and what the stack is
    // worth on its tag, in the order of the picked sort chip. The card sells the picked one: have, each and all worth, an amount
    // field with −/+, a slider, quick picks, one red Sell button and a lock toggle (compact on upright phones: no slider, the lock
    // is an icon). On the cabinet's base what the unlocked items are worth, and "Sell all unlocked", which asks first unless
    // turned off in Settings. Things update in place as the bank changes.
    public sealed partial class ShopPanel : Panel
    {
        sealed class SellTile
        {
            public VisualElement Root;
            public ItemDef Item;
            public Label Count, Worth;
        }

        enum SellSort { Found, Name, Worth, Count, Category }
        SellSort sellSort;
        /// <summary>The shelves' boards, and the things over them in a wrapping grid.</summary>
        VisualElement sellShelves, sellBoards, sellGrid, sellSortRow;
        KeyedRows<SellTile> sellTiles;
        readonly List<ItemStack> sellStacks = new List<ItemStack>();
        readonly List<SellTile> liveTiles = new List<SellTile>();
        Label sellEmpty, sellWorth, sellSummary, sellAllLabel;
        Button sellAllBtn;
        bool sellDirty = true;
        /// <summary>"Sell all" was pressed once and asks "Sure?" until then (-1: not asking).</summary>
        float confirmUntil = -1;

        // The sell card.
        string sellPick;
        /// <summary>When the card last moved to another item by itself (the pick sold out).</summary>
        float sellPickMoved = -1;
        long sellAmount = 1;
        string sellLastText = "1";
        VisualElement sellBody, sellPicture, sellNameSlot, sellSliderFill, sellSliderKnob, sellSlider;
        Label sellKicker, sellHave, sellEach, sellAllWorth, sellStory, sellLockedNote;
        TextField sellAmountField;
        Button sellGo;
        Label sellLockLabel;
        readonly List<Button> sellControls = new List<Button>();
        readonly List<KeyValuePair<Button, Func<long, long>>> sellQuick = new List<KeyValuePair<Button, Func<long, long>>>();

        void BuildSell()
        {
            // The strip: sort chips (the header's search box filters), then "27 kinds · 4 locked".
            sellSortRow = Ui.Div();
            sellSortRow.Add(Ui.Text("Sort", "shop-chips-label"));
            foreach (SellSort ss in Enum.GetValues(typeof(SellSort)))
            {
                var mode = ss;
                sellSortRow.Add(Chip(null, ss.ToString(), mode, () => { sellSort = mode; Ui.MarkSelected(sellSortRow, mode); sellDirty = true; }));
            }
            Ui.MarkSelected(sellSortRow, sellSort);
            HoverCard.Hint(sellSortRow, "Found: the order you first got them. Worth: what the whole stack sells for.");
            Strip(ShopView.Sell, sellSortRow);
            strips[(int)ShopView.Sell].AddToClassList("left");
            sellSummary = Ui.Text("", "shop-strip-note");
            strips[(int)ShopView.Sell].Add(sellSummary);

            sellShelves = Ui.Div("shop-sell-shelves");
            sellBoards = Deco("shop-sell-boards");
            sellShelves.Add(sellBoards);
            sellGrid = Ui.Div("shop-sell-grid");
            sellTiles = new KeyedRows<SellTile>(sellGrid, id => MakeSellTile(game.Content.Item(id)), t => t.Root);
            sellShelves.Add(sellGrid);
            sellEmpty = Ui.Text("Nothing to sell yet. Gather something first.", "shop-sell-empty");
            sellShelves.Add(sellEmpty);
            shelfScroll.Add(sellShelves);
            BuildSellCard();

            // The base: what the unlocked items are worth, and the red "◆ Sell all unlocked".
            var line = bases[(int)ShopView.Sell] = Ui.Div("shop-base-line", "sell");
            line.Add(Ui.Text("UNLOCKED WORTH", "shop-base-label"));
            line.Add(Art.Sprite(Art.Item(ItemIds.Coins), 0, "Coins", "shop-base-coins"));
            sellWorth = Ui.Text("", "shop-base-value");
            line.Add(sellWorth);
            line.Add(Ui.Div("shop-base-spacer"));
            sellAllBtn = Ui.Btn("", SellAllClicked, "btn-danger", "sell-all");
            sellAllBtn.Add(Ui.Div("sell-all-diamond"));
            sellAllLabel = Ui.Text("Sell all unlocked", "sell-all-label");
            sellAllBtn.Add(sellAllLabel);
            HoverCard.Hint(sellAllBtn, "Sells every unlocked item. Locked items and your combat food are kept.");
            line.Add(sellAllBtn);
        }

        void BuildSellCard()
        {
            sellBody = Ui.Div("shop-card-body", "sell-card-body");
            pickCard.Add(sellBody);
            sellPicture = Art.Slot(0);
            sellBody.Add(Banner.Frame(sellPicture, "shop-card-portrait"));
            sellBody.Add(Banner.Kicker("", out sellKicker, "shop-card-kicker"));
            sellNameSlot = Ui.Div("sell-name-slot");
            sellBody.Add(sellNameSlot);

            var facts = Facts();
            sellHave = Fact(facts, "YOU HAVE");
            sellEach = Fact(facts, "EACH", Art.Item(ItemIds.Coins));
            sellAllWorth = Fact(facts, "ALL WORTH", Art.Item(ItemIds.Coins));
            sellAllWorth.AddToClassList("gold-text");
            sellBody.Add(facts);

            var amountRow = Ui.Div("sell-amount-row");
            var minus = Ui.IconBtn("icon_minus", () => SetSellAmount(sellAmount - 1), "One less", "sell-step");
            amountRow.Add(minus);
            sellAmountField = new TextField { maxLength = 12, value = "1" };
            sellAmountField.AddToClassList("sell-amount");
            // Typing is read in PollSell; leaving the field tidies it (empty or junk becomes the clamped number).
            sellAmountField.RegisterCallback<FocusOutEvent>(e => SetSellAmount(sellAmount));
            amountRow.Add(sellAmountField);
            var plus = Ui.IconBtn("icon_plus", () => SetSellAmount(sellAmount + 1), "One more", "sell-step");
            amountRow.Add(plus);
            sellBody.Add(amountRow);
            sellControls.Add(minus);
            sellControls.Add(plus);

            // Slider: drag or click along the track to pick a share of the stack.
            sellSlider = Ui.Div("sell-slider");
            sellSliderFill = Deco("sell-slider-fill");
            sellSlider.Add(sellSliderFill);
            sellSliderKnob = Deco("sell-slider-knob");
            sellSlider.Add(sellSliderKnob);
            sellSlider.RegisterCallback<PointerDownEvent>(e =>
            {
                if (!SellPickable()) return;
                sellSlider.CapturePointer(e.pointerId);
                SlideTo(e.localPosition.x);
            });
            sellSlider.RegisterCallback<PointerMoveEvent>(e => { if (sellSlider.HasPointerCapture(e.pointerId)) SlideTo(e.localPosition.x); });
            sellSlider.RegisterCallback<PointerUpEvent>(e => sellSlider.ReleasePointer(e.pointerId));
            sellBody.Add(sellSlider);

            var quick = Banner.Seg("buy-card-lots", "sell-quick");
            QuickPick(quick, "1", h => 1);
            QuickPick(quick, "10", h => 10);
            QuickPick(quick, "100", h => 100);
            QuickPick(quick, "Half", h => h / 2);
            QuickPick(quick, "Keep 1", h => h - 1);
            QuickPick(quick, "All", h => h);
            sellBody.Add(quick);
            sellStory = Ui.Text("", "shop-card-story");
            sellBody.Add(sellStory);

            sellBody.Add(Ui.Div("shop-card-spacer")); // pushes Sell to the card's bottom
            var foot = Ui.Div("sell-card-foot");
            sellGo = Ui.Btn("", SellPicked, "btn-danger", "sell-go"); // red: it sells
            foot.Add(sellGo);
            sellLockedNote = Ui.Text("Locked: Sell all keeps it, and it can't be sold.", "sell-locked-note");
            foot.Add(sellLockedNote);
            var sellLock = Ui.Btn("", ToggleSellLock, "btn-ghost", "btn-icon-text", "sell-lock");
            sellLock.Add(Art.Sprite(Art.Load("Ui", "unlock"), 0, "Lock", "sell-lock-img", "open"));
            sellLock.Add(Art.Sprite(Art.Load("Ui", "lock"), 0, "Unlock", "sell-lock-img", "shut"));
            sellLockLabel = Ui.Text("", "btn-icon-label");
            sellLock.Add(sellLockLabel);
            HoverCard.Hint(sellLock, "Lock: Sell all keeps it, and it can't be sold."); // portrait shows the icon only
            foot.Add(sellLock);
            sellBody.Add(foot);
            sellControls.Add(sellGo);
        }

        void QuickPick(VisualElement row, string label, Func<long, long> amount)
        {
            var b = Ui.Btn(label, () => SetSellAmount(amount(game.State.Bank.Count(sellPick ?? ""))), "seg-btn", "buy-card-lot");
            b.EnableInClassList("first", row.childCount == 0); // no separator before it
            row.Add(b);
            sellControls.Add(b);
            sellQuick.Add(new KeyValuePair<Button, Func<long, long>>(b, amount));
        }

        SellTile MakeSellTile(ItemDef item)
        {
            // A thing on a shelf: its count over its left shoulder, its name and what the stack is worth on its tag (a padlock
            // in place of the coins when locked), NEW top right while unseen. Click to pick it for the sell card.
            var t = new SellTile { Root = Ui.Div("shop-good", "sell-good"), Item = item };
            t.Root.userData = item.Id;
            t.Root.Add(Deco("shop-glow"));
            var art = Ui.Div("shop-good-art");
            var picture = Art.Item(item.Id);
            art.Add(Art.Standing(picture, HoverCard.Attach(Art.Sprite(picture, 0, item.Name, "shop-good-icon"), WikiKind.Item, item.Id)));
            t.Count = Ui.Text("", "shop-good-count");
            t.Count.pickingMode = PickingMode.Ignore;
            art.Add(t.Count);
            art.Add(NewTag());
            t.Root.Add(art);
            var tag = Ui.Div("shop-tag");
            tag.Add(Deco("shop-tag-pin"));
            tag.Add(Ui.Text(item.Name, "shop-tag-name"));
            var line = Ui.Div("shop-tag-line");
            line.Add(Art.Sprite(Art.Item(ItemIds.Coins), 0, "Coins", "shop-tag-icon", "coins"));
            line.Add(Art.Sprite(Art.Load("Ui", "lock"), 0, "Locked", "shop-tag-icon", "lock"));
            t.Worth = Ui.Text("", "shop-tag-status");
            line.Add(t.Worth);
            tag.Add(line);
            t.Root.Add(tag);
            // Pointing at one counts as seeing it.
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

        static bool Sellable(ItemDef item, long count)
        {
            return item != null && item.Category != ItemCategory.Currency && item.SellValue > 0 && count > 0;
        }

        /// <summary>Sellable stacks in the chosen order; ties keep first-found order so things don't jump.</summary>
        void SortedSellStacks()
        {
            var c = game.Content;
            sellStacks.Clear();
            foreach (var stack in game.State.Bank.Items)
            {
                var item = c.Item(stack.ItemId);
                if (!Sellable(item, stack.Count)) continue;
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
                if (!Hit(item.Name)) continue;
                var t = sellTiles.Get(item.Id);
                Ui.SetText(t.Count, Format.Compact(stack.Count));
                Ui.SetText(t.Worth, Format.Compact(game.SellPrice(item.Id, stack.Count)));
                t.Root.EnableInClassList("locked", locked);
                t.Root.EnableInClassList("new", game.IsNewToSell(item.Id));
                t.Root.EnableInClassList("selected", item.Id == sellPick);
                if (item.Id == sellPick) pickShown = true;
                liveTiles.Add(t);
            }
            sellTiles.End();
            LaySellShelves();
            // The pick sold out or was filtered away: pick the first thing on show (or none).
            if (!pickShown)
            {
                sellPick = liveTiles.Count > 0 ? liveTiles[0].Item.Id : null;
                sellAmount = 1;
                sellPickMoved = Time.unscaledTime;
                if (sellPick != null) liveTiles[0].Root.EnableInClassList("selected", true);
                ShowSellPick();
            }
            else UpdateSellCard();
            Ui.Show(pickCard, sellPick != null);

            Ui.Show(sellEmpty, kinds == 0 && query.Length == 0); // a search with no match: the note over the shelves
            Ui.SetText(sellWorth, Money(game.ValueOfSellAll()) + "g");
            Ui.SetText(sellSummary, kinds + (kinds == 1 ? " kind" : " kinds") + (lockedKinds > 0 ? "  ·  " + lockedKinds + " locked" : "") + CoinBlessingNote());
            UpdateSellAll();
        }

        int sellPer;
        float sellRowHeight;

        /// <summary>Enough boards behind the things (at least the shelves on show), and each thing as wide and high as its place.</summary>
        void LaySellShelves()
        {
            int rows = Math.Max(rowsShown, (liveTiles.Count + perRow - 1) / perRow);
            while (sellBoards.childCount > rows) sellBoards.RemoveAt(sellBoards.childCount - 1);
            while (sellBoards.childCount < rows) sellBoards.Add(MakeRow(null));
            if (sellPer != perRow || sellRowHeight != rowHeight)
            {
                sellPer = perRow;
                sellRowHeight = rowHeight;
                foreach (var r in sellBoards.Children()) r.style.height = rowHeight;
            }
            foreach (var t in liveTiles)
            {
                t.Root.style.width = Length.Percent(99.9f / perRow);
                t.Root.style.height = rowHeight;
            }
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

        /// <summary>The pick changed: the item goes on the counter, its picture, name, kind and story on the card, then its numbers.</summary>
        void ShowSellPick()
        {
            var item = sellPick != null ? game.Content.Item(sellPick) : null;
            stand.Clear();
            if (item == null) return;
            LayOnCounter(new Good { Title = item.Name, Picture = Art.Item(item.Id), Wiki = WikiKind.Item, WikiId = item.Id });
            Art.Set(sellPicture, Art.Item(item.Id));
            Ui.SetText(sellKicker, item.Category.ToString().ToUpperInvariant());
            sellNameSlot.Clear();
            sellNameSlot.Add(WikiLinks.Item(game.Content, item.Id, "shop-card-name"));
            Ui.SetText(sellStory, item.Description ?? "");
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
            Ui.SetText(sellHave, Money(have));
            Ui.SetText(sellEach, Money(game.SellPrice(sellPick, 1)));
            Ui.SetText(sellAllWorth, Money(game.SellPrice(sellPick, have)));
            float f = have > 0 ? Mathf.Clamp01((float)sellAmount / have) : 0;
            sellSliderFill.style.width = Length.Percent(f * 100);
            sellSliderKnob.style.left = Length.Percent(f * 100);
            Ui.SetText(sellGo, "Sell " + Money(sellAmount) + " for " + Money(game.SellPrice(sellPick, sellAmount)) + "g");
            bool marked = false; // the quick pick this amount is, if any
            foreach (var kv in sellQuick)
            {
                bool on = !marked && kv.Value(have) == sellAmount;
                kv.Key.EnableInClassList("selected", on);
                marked |= on;
            }
            bool locked = game.State.LockedItems.Contains(sellPick);
            pickCard.EnableInClassList("locked", locked);
            foreach (var b in sellControls) b.SetEnabled(!locked);
            sellAmountField.SetEnabled(!locked);
            Ui.Show(sellGo, !locked);
            Ui.Show(sellLockedNote, locked);
            Ui.SetText(sellLockLabel, locked ? "Unlock" : "Lock");
        }

        /// <summary>A whole number while it is short enough for the card ("4,182"), else "1.2M".</summary>
        static string Money(long n) { return n < 1000000 ? Format.Whole(n) : Format.Compact(n); }

        /// <summary>Read the typed amount (digits only). Clamping waits for focus-out or Sell, so typing isn't fought.</summary>
        void PollSell()
        {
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
            // The second half of a double-click on the last of a stack mustn't sell the item picked in its place.
            if (!SellPickable() || Ui.TooSoon(sellPickMoved)) return;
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
            Ui.SetText(sellAllLabel, confirmUntil > 0 ? "Sure? Sell for " + Format.Compact(v) + "g" : "Sell all unlocked");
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
