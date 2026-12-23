using System;
using System.Collections.Generic;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// A card for buying an item by the amount (the shop's supplies, the Trading Post's goods): its name on a small plank;
    /// the picture's well with the price (coin) and the bank count (chest) in boxes joined to its sides; <see cref="Extra"/>
    /// (a screen's own line, such as the stall's stock); the amounts (×1 to ×500 in a square seg, then a Custom bar that
    /// turns into a number box when picked); and Buy for the picked amount at the bottom ("Buy - 150g").
    /// The screen calls <see cref="Set"/> when coins, counts or the stock change; picking or typing an amount calls
    /// <c>changed</c> so the screen can call it at once.
    /// </summary>
    public sealed class BuyCard
    {
        /// <summary>The amounts offered (Custom types any other).</summary>
        public static readonly int[] Lots = { 1, 10, 50, 100, 500 };

        public readonly VisualElement Root, Extra;
        public readonly Button Buy;
        readonly VisualElement wrap;
        readonly Label priceText, bank;
        readonly VisualElement priceBox, bankBox;
        readonly List<Button> lots = new List<Button>();
        readonly Button customBtn;
        readonly TextField field;
        readonly Action changed;
        int pick;
        long shownPrice = -1, shownBank = -1;

        /// <summary><paramref name="startLot"/>: the index in <see cref="Lots"/> picked at first.</summary>
        public BuyCard(string itemId, string name, int startLot, Action<long> onBuy, Action changed, params string[] classes)
            : this(startLot, onBuy, changed, false, classes)
        {
            Root.AddToClassList("buy-card");
            int at = 0;
            Root.Insert(at++, Banner.Plank(name, true, "buy-card-plank"));
            var art = Ui.Div("buy-card-art");
            var price = priceBox = Ui.Div("buy-card-side", "left");
            price.Add(Art.Sprite(Art.Item(ItemIds.Coins), 0, "Coins", "buy-card-side-icon"));
            priceText = Ui.Text("", "buy-card-side-text", "gold-text");
            price.Add(priceText);
            art.Add(price);
            art.Add(Banner.Well(HoverCard.Attach(Art.Sprite(Art.Item(itemId), 0, name), WikiKind.Item, itemId), "buy-card-well"));
            bankBox = Ui.Div("buy-card-side", "right");
            bankBox.Add(Art.Sprite(Art.Skill("bank"), 0, "Bank", "buy-card-side-icon"));
            bank = Ui.Text("", "buy-card-side-text");
            bankBox.Add(bank);
            art.Add(bankBox);
            Root.Insert(at++, art);
            Extra = Ui.Div("buy-card-extra");
            Root.Insert(at, Extra);
        }

        /// <summary>Only the amounts and a full-size Buy, for a card that shows the item itself (the shop's counter): no name,
        /// picture, price or bank count.</summary>
        public static BuyCard Bare(int startLot, Action<long> onBuy, Action changed, params string[] classes)
        {
            return new BuyCard(startLot, onBuy, changed, true, classes);
        }

        BuyCard(int startLot, Action<long> onBuy, Action changed, bool bare, string[] classes)
        {
            this.changed = changed;
            Root = Ui.Div(classes);
            var seg = Banner.Seg("buy-card-lots");
            for (int i = 0; i < Lots.Length; i++)
            {
                int p = i;
                var b = Ui.Btn("×" + Lots[i], () => Pick(p), "seg-btn", "buy-card-lot");
                b.EnableInClassList("first", i == 0); // no separator before it
                lots.Add(b);
                seg.Add(b);
            }
            Root.Add(seg);
            customBtn = Ui.Btn("Custom", () => Pick(-1), "btn-ghost", "btn-small", "buy-card-custom");
            Root.Add(customBtn);
            field = new TextField { maxLength = 7, value = "" };
            field.AddToClassList("buy-card-amount");
            field.RegisterValueChangedCallback(e => { if (changed != null) changed(); });
            Root.Add(field);
            Root.Add(Ui.Div("buy-card-spacer"));
            Buy = Ui.Btn("", () => { long n = Amount; if (n > 0) onBuy(n); });
            wrap = bare ? Banner.Ribbon(Buy, "buy-card-buy") : Banner.Ribbon(Buy, "small", "buy-card-buy");
            Root.Add(wrap);
            pick = startLot;
            ShowPick();
        }

        /// <summary>What Buy buys: the picked amount, or the typed one (0 while the box is empty).</summary>
        public long Amount
        {
            get
            {
                if (pick >= 0) return Lots[pick];
                long v = 0;
                foreach (char ch in field.value ?? "") if (ch >= '0' && ch <= '9') v = v * 10 + (ch - '0');
                return v;
            }
        }

        /// <summary>Shows the price, bank count and Buy ("Buy - 150g"; grey with <paramref name="why"/> as its hint while
        /// it can't be bought, <paramref name="label"/> in place of the text when given, such as "Sold out").</summary>
        public void Set(long priceEach, long inBank, string why, string label = null)
        {
            // The boxes are narrow: a short number in them, the full one on hover.
            if (priceText != null && priceEach != shownPrice) { shownPrice = priceEach; Ui.SetText(priceText, Format.Short(priceEach)); HoverCard.Hint(priceBox, Format.Whole(priceEach) + "g each"); }
            if (bank != null && inBank != shownBank) { shownBank = inBank; Ui.SetText(bank, Format.Short(inBank)); HoverCard.Hint(bankBox, "In your bank: " + Format.Whole(inBank)); }
            long n = Amount;
            if (n <= 0 && why == null) why = "Type how many to buy";
            Ui.SetText(Buy, label ?? "Buy - " + Format.Compact(priceEach * n) + "g");
            bool can = why == null;
            Buy.SetEnabled(can);
            Buy.EnableInClassList("btn-primary", can);
            Buy.EnableInClassList("btn-secondary", !can);
            wrap.EnableInClassList("off", !can); // brown rolls while it can't be bought
            HoverCard.Hint(wrap, why); // on the wrapper: a disabled button gets no pointer events
        }

        void Pick(int p)
        {
            pick = p;
            ShowPick();
            if (p < 0) field.Focus();
            if (changed != null) changed();
        }

        void ShowPick()
        {
            for (int i = 0; i < lots.Count; i++) lots[i].EnableInClassList("selected", i == pick);
            Ui.Show(customBtn, pick >= 0);
            Ui.Show(field, pick < 0);
        }
    }
}
