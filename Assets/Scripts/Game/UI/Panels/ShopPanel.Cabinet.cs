using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    // The cabinet and the counter (mockups/shop-rework). The cabinet: a crown, the tab's strip of chips, shelves of goods
    // between two posts (they share the height; more shelves than fit scroll), a base with the tab's line. The counter: the
    // picked thing lies on it by the shopkeeper, and its card is the counter's front (upright phones: the counter is under
    // the cabinet). Furniture is art (Tools/ArtGen store_pieces.py, Styles/shop.uss).
    public sealed partial class ShopPanel : Panel
    {
        /// <summary>One thing on a shelf, and what its card says. Made again whenever its state changes (<see cref="Stock"/>); only
        /// whether it can be bought changes in place.</summary>
        sealed class Good
        {
            /// <summary>What a pick is remembered by: "tools", "workers", "held", or the upgrade's, item's or cosmetic's id.</summary>
            public string Key;
            /// <summary>The price tag: a short name, then the price, the level it needs or "Owned", and a dim "3 / 5".</summary>
            public string Name, Status, Count;
            /// <summary>The card: kicker, full name, what it does (and more on hover), a line of its story.</summary>
            public string Kicker, Title, Text, Note, Story;
            public Texture2D Picture;
            /// <summary>Its picture is this cosmetic's preview instead.</summary>
            public CosmeticDef Cosmetic;
            public WikiKind Wiki;
            public string WikiId;
            /// <summary>Why it can't be had yet (null = open), the level it needs when that is why, and "OWNED", "MAXED", ...
            /// once there is nothing left to buy. <see cref="Early"/>: it can be bought, but not used yet, and why.</summary>
            public string Lock, Done, Early;
            public int Level;
            /// <summary>It is yours: a tick on its tag.</summary>
            public bool Owned;
            /// <summary>The upgrade it buys (a tier line's next one): NEW tags. Null for the rest.</summary>
            public UpgradeDef Upgrade;
            public long Cost;
            public Func<bool> Can;
            public Func<string> Why;
            public Action Buy;
            /// <summary>The button's words when it doesn't say "BUY 50Kg".</summary>
            public string BuyText;
            /// <summary>Fills the card between the effect and Buy (tiers, levels, bars, facts), or null.</summary>
            public Action<VisualElement> Middle;
            /// <summary>Sold by the amount: the card has amounts over Buy, from ×1 when <see cref="Single"/>, else ×10.</summary>
            public ItemDef Lots;
            public bool Single;
            public VisualElement Root;
        }

        /// <summary>Goods that stand together, with a label over them ("UPGRADES"; null = none).</summary>
        sealed class Bay
        {
            public readonly string Title;
            public readonly List<Good> Goods = new List<Good>();
            public Bay(string title) { Title = title; }
        }

        VisualElement body, left, cabinet, cabinetInside, cabinetBase, shelfRows, counterSide, counterGap;
        Carousel shelfScroll;
        readonly List<Good> goods = new List<Good>();
        /// <summary>Each labelled bay's "N NEW" tag and its goods.</summary>
        readonly List<KeyValuePair<Label, Bay>> bayNew = new List<KeyValuePair<Label, Bay>>();
        /// <summary>What is picked per tab and chip (<see cref="PickKey"/>), until the shop is opened again.</summary>
        readonly Dictionary<string, string> picks = new Dictionary<string, string>();
        const string SuppliesKey = "supplies";
        bool scrollToPick;

        void BuildCabinet(VisualElement tabs)
        {
            body = Ui.Div("shop-body");
            left = Ui.Div("shop-left");
            left.Add(tabs);
            cabinet = Ui.Div("shop-cabinet");
            cabinet.Add(Ui.Div("shop-crown"));
            cabinetInside = Ui.Div("shop-inside");
            cabinetInside.Add(Deco("shop-inside-shade"));
            cabinetInside.Add(searchNote);
            shelfScroll = new Carousel("shop-shelves");
            shelfRows = Ui.Div("shop-rows");
            shelfScroll.Add(shelfRows);
            shelfScroll.RegisterCallback<GeometryChangedEvent>(e => { shelfWidth = e.newRect.width; shelfHeight = e.newRect.height; FitShelves(); });
            cabinetInside.Add(shelfScroll);
            cabinetInside.Add(Deco("shop-post", "left"));
            cabinetInside.Add(Deco("shop-post", "right"));
            cabinet.Add(cabinetInside);
            cabinetBase = Ui.Div("shop-base");
            cabinet.Add(cabinetBase);
            left.Add(cabinet);
            body.Add(left);

            counterSide = Ui.Div("shop-counter-side");
            counterGap = Deco("shop-counter-gap");
            counterSide.Add(counterGap); // upright: the store's counter shows through here
            pickCard = Banner.Card("shop-card");
            // Little height for the card (Large text): it packs closer.
            counterSide.RegisterCallback<GeometryChangedEvent>(e => pickCard.EnableInClassList("tight", !portrait && e.newRect.height < 425f));
            pickBody = Ui.Div("shop-card-body");
            pickCard.Add(pickBody);
            counterSide.Add(pickCard);
            body.Add(counterSide);
            Root.Add(body);
            stand = Deco("shop-stand");
            Ui.Show(stand, false);
            Root.Add(stand);
        }

        // ---------------- Shelves ----------------

        float shelfWidth, shelfHeight, rowHeight = 200f;
        /// <summary>Goods to a shelf, and shelves on show at once.</summary>
        int perRow = 6, rowsShown = 2;

        /// <summary>How many goods a shelf holds and how high the shelves are, from the room there is and the tab: as many whole
        /// shelves as fit share the height. A phone's keep their height, so the next one peeks out from under them.</summary>
        void FitShelves()
        {
            if (!(shelfWidth > 0) || !(shelfHeight > 0)) return;
            bool supplies = view == ShopView.Supplies, sell = view == ShopView.Sell;
            // The narrowest a thing gets, the most to a shelf, and the lowest a shelf gets with large and small art (shop.uss).
            float slot = portrait ? (sell ? 82f : 100f) : supplies ? 74f : sell ? 88f : 112f;
            float large = supplies ? 200f : 188f, small = supplies ? 176f : sell ? 150f : 164f;
            float inside = shelfWidth - (portrait ? 40f : 66f);
            int per = Mathf.Clamp((int)(inside / slot), 3, supplies ? 9 : sell ? 14 : 6), rows;
            float high;
            bool less = sell || inside / per < 88f;
            if (portrait)
            {
                high = sell ? 142f : 166f;
                rows = Mathf.Max(1, (int)(shelfHeight / high));
            }
            else
            {
                rows = (int)(shelfHeight / (less ? small : large));
                if (rows < 2 && !less && shelfHeight >= 2 * small) { rows = 2; less = true; }
                rows = Mathf.Max(1, rows);
                high = Mathf.Floor(shelfHeight / rows);
            }
            shelfScroll.EnableInClassList("small-art", less && !portrait);
            left.EnableInClassList("narrow", !portrait && shelfWidth < 620f);
            left.EnableInClassList("stacked", !portrait && shelfWidth < 840f);
            shelfScroll.Step = high;
            if (per == perRow && rows == rowsShown && high == rowHeight) return;
            perRow = per;
            rowsShown = rows;
            rowHeight = high;
            Restock();
        }

        /// <summary>Stocks the shelves again when what stands on them changed (never for coins alone, which would eat clicks
        /// mid-press), then brings the prices, buttons and counts up to date a few times a second.</summary>
        void RefreshShelves()
        {
            var sig = new Stamp().Add((long)view).Add(query).Add(perRow).Add(rowsShown);
            sig = view == ShopView.Supplies ? SupplySig(sig) : view == ShopView.Upgrades ? SkillSig(sig) : CosmeticSig(sig);
            bool stocked = sig.Changed(ref stockStamp);
            if (stocked) Stock();
            if (!coinCheck.Due(0.2f) && !stocked) return;
            RefreshLots();
            var have = new Stamp().Add(game.State.Coins);
            foreach (var m in matLabels) have = have.Add(Math.Min(game.State.Bank.Count(m.ItemId), m.Need));
            if (!have.Changed(ref coinsStamp) && !stocked) return;
            RefreshMats();
            RefreshPick();
            MarkGoods();
        }

        void Stock()
        {
            foreach (var g in goods) TutorialGuide.Mark(g.Root, false, null);
            goods.Clear();
            bayNew.Clear();
            shelfRows.Clear();
            var bays = view == ShopView.Supplies ? SupplyBays() : view == ShopView.Upgrades ? SkillBays() : CosmeticBays();
            bays.RemoveAll(b => b.Goods.Count == 0);
            foreach (var b in bays) goods.AddRange(b.Goods);
            var rows = Arrange(bays);
            foreach (var r in rows) shelfRows.Add(MakeRow(r));
            for (int i = rows.Count; i < rowsShown; i++) shelfRows.Add(MakeRow(null)); // the cabinet's other shelves are empty

            // The same pick as before, or the first thing that can be bought (a search can hide the pick; it comes back).
            Good on = null;
            string key;
            if (picks.TryGetValue(PickKey(), out key)) on = goods.Find(g => g.Key == key);
            if (on == null) on = goods.Find(g => g.Lots == null && g.Can() && !g.Owned) ?? (goods.Count > 0 ? goods[0] : null);
            if (on != null && query.Length == 0) picks[PickKey()] = on.Key;
            ShowPick(on);
            newCheck.Reset(); // mark the new ones this frame
        }

        string PickKey()
        {
            return view == ShopView.Supplies ? SuppliesKey : view == ShopView.Upgrades ? "skills." + skillId : "cosmetics." + slot;
        }

        /// <summary>The bays shelf by shelf: a bay longer than a shelf goes on under itself, and bays share a shelf while they
        /// fit on it, unless there are shelves to spare.</summary>
        List<List<Bay>> Arrange(List<Bay> bays)
        {
            var pieces = new List<Bay>();
            foreach (var b in bays)
                for (int i = 0; i < b.Goods.Count; i += perRow)
                {
                    var p = new Bay(i == 0 ? b.Title : null);
                    p.Goods.AddRange(b.Goods.GetRange(i, Math.Min(perRow, b.Goods.Count - i)));
                    pieces.Add(p);
                }
            var rows = new List<List<Bay>>();
            int free = 0;
            foreach (var p in pieces)
            {
                if (rows.Count == 0 || p.Goods.Count > free) { rows.Add(new List<Bay>()); free = perRow; }
                rows[rows.Count - 1].Add(p);
                free -= p.Goods.Count;
            }
            for (int i = 0; rows.Count < rowsShown && i < rows.Count; i++)
                if (rows[i].Count > 1)
                {
                    rows.Insert(i + 1, rows[i].GetRange(1, rows[i].Count - 1));
                    rows[i].RemoveRange(1, rows[i].Count - 1);
                }
            return rows;
        }

        /// <summary>A shelf: its board, then its bays with a post between them (null: an empty shelf).</summary>
        VisualElement MakeRow(List<Bay> bays)
        {
            var row = Ui.Div("shop-row");
            row.style.height = rowHeight;
            row.Add(Deco("shop-board-shade"));
            row.Add(Deco("shop-board"));
            if (bays == null) return row;
            for (int i = 0; i < bays.Count; i++)
            {
                if (i > 0) row.Add(Deco("shop-post", "between"));
                var b = bays[i];
                var bay = Ui.Div("shop-bay");
                bay.style.flexGrow = b.Goods.Count;
                if (b.Title != null)
                {
                    var label = Ui.Div("shop-bay-label");
                    label.Add(Ui.Div("shop-bay-gem"));
                    label.Add(Ui.Text(b.Title, "shop-bay-title"));
                    if (b.Goods.Count > 1) // one thing alone says NEW itself
                    {
                        var isNew = Ui.Pip(label, "shop-bay-new");
                        isNew.AddToClassList("gold-tag");
                        isNew.AddToClassList("small");
                        bayNew.Add(new KeyValuePair<Label, Bay>(isNew, b));
                    }
                    bay.Add(label);
                }
                var line = Ui.Div("shop-goods");
                foreach (var g in b.Goods) line.Add(MakeGood(g));
                // The end of a long bay: its goods stay under the ones above.
                if (bays.Count == 1 && b.Title == null) for (int k = b.Goods.Count; k < perRow; k++) line.Add(Deco("shop-good"));
                bay.Add(line);
                row.Add(bay);
            }
            return row;
        }

        VisualElement MakeGood(Good g)
        {
            var root = g.Root = Ui.Div("shop-good");
            bool off = g.Lock != null || g.Early != null;
            root.EnableInClassList("off", off);
            root.EnableInClassList("own", g.Owned);
            root.Add(Deco("shop-glow"));
            var art = Ui.Div("shop-good-art");
            Picture(art, g);
            if (off) art.Add(Padlock());
            art.Add(NewTag());
            root.Add(art);
            root.Add(PriceTag(g.Name, off ? "lock" : g.Owned ? "icon_success" : null, g.Status, g.Count));
            Ui.OnClick(root, e => { picks[PickKey()] = g.Key; ShowPick(g); });
            return root;
        }

        /// <summary>A thing as it stands on a shelf or lies on the counter: its art with a shadow behind it, or a cosmetic's
        /// preview (frames and backgrounds as a painting in a gold frame).</summary>
        static void Picture(VisualElement into, Good g)
        {
            if (g.Cosmetic != null)
            {
                bool painting = g.Cosmetic.Slot == CosmeticSlot.Frame || g.Cosmetic.Slot == CosmeticSlot.Background;
                var box = Ui.Div(painting ? "shop-painting" : "shop-cosmetic");
                box.Add(CosmeticPreview(g.Cosmetic));
                into.Add(box);
                return;
            }
            var shade = Art.Sprite(g.Picture, 0, "", "shop-good-shade");
            shade.pickingMode = PickingMode.Ignore;
            into.Add(shade);
            into.Add(HoverCard.Attach(Art.Sprite(g.Picture, 0, g.Title, "shop-good-icon"), g.Wiki, g.WikiId));
        }

        static VisualElement Padlock()
        {
            var box = Deco("shop-padlock");
            box.Add(Art.Sprite(Art.Load("Ui", "lock"), 0, "Locked", "shop-padlock-icon"));
            return box;
        }

        /// <summary>NEW on a thing's corner: shown by USS while it is .new.</summary>
        static Label NewTag()
        {
            var l = Banner.Tag("NEW", "small", "shop-good-new");
            l.pickingMode = PickingMode.Ignore;
            return l;
        }

        /// <summary>The paper pinned to the board under a thing: its name, then an icon (Art/Ui; null = a coin), what it says
        /// beside it and a dim count.</summary>
        static VisualElement PriceTag(string name, string icon, string status, string count)
        {
            var tag = Ui.Div("shop-tag");
            tag.Add(Deco("shop-tag-pin"));
            tag.Add(Ui.Text(name, "shop-tag-name"));
            var line = Ui.Div("shop-tag-line");
            line.Add(icon == null ? Art.Sprite(Art.Item(ItemIds.Coins), 0, "Coins", "shop-tag-icon", "coins")
                : Art.Sprite(Art.Load("Ui", icon), 0, "", "shop-tag-icon", icon));
            line.Add(Ui.Text(status, "shop-tag-status"));
            if (count != null) line.Add(Ui.Text(count, "shop-tag-count"));
            tag.Add(line);
            return tag;
        }

        /// <summary>The goods that can be bought now (gold-edged tags), the NEW ones, and each bay's count of them.</summary>
        void MarkGoods()
        {
            foreach (var g in goods)
            {
                // Supplies and cosmetics can nearly always be bought: plain tags.
                bool can = g.Lots == null && g.Cosmetic == null && g.Can();
                g.Root.EnableInClassList("can", can);
                g.Root.EnableInClassList("new", can && g.Upgrade != null && game.IsNewInShop(g.Upgrade.Id));
            }
            foreach (var kv in bayNew)
            {
                int n = 0;
                foreach (var g in kv.Value.Goods) if (g.Root.ClassListContains("new")) n++;
                Ui.SetPip(kv.Key, n, " NEW");
            }
        }

        /// <summary>Brings the picked chip and the picked thing's shelf into view once they have been laid out (the shop, a tab or a
        /// chip was opened).</summary>
        void ScrollToPick()
        {
            if (!scrollToPick) return;
            VisualElement at = null;
            SellTile t;
            if (view == ShopView.Sell) at = sellPick != null && sellTiles.TryGet(sellPick, out t) ? t.Root : null;
            else at = picked != null ? picked.Root : null;
            var strip = stripScrolls[(int)view];
            if (!(strip.layout.width > 0) || !(shelfHeight > 0) || (at != null && !(at.worldBound.height > 0))) return; // not laid out yet
            scrollToPick = false;
            if (at != null) shelfScroll.ScrollIntoView(at);
            foreach (var row in strip.Content.Children())
                foreach (var chip in row.Children()) if (chip.ClassListContains("selected")) strip.ScrollIntoView(chip);
        }

        // ---------------- The counter ----------------

        VisualElement pickCard, pickBody, pickWrap, stand;
        Button pickBuy;
        Good picked;
        /// <summary>The card's amounts and Buy while the picked thing is sold by the amount, with its bank count.</summary>
        BuyCard lots;
        Label lotsHave;
        readonly List<MatLabel> matLabels = new List<MatLabel>();

        /// <summary>"12 / 25 Iron Bars" on the card: the count (green or red) updated in place as the bank fills.</summary>
        sealed class MatLabel
        {
            public Label Label;
            public string ItemId;
            public long Need;
        }

        /// <summary>Puts a thing on the counter and fills its card (null: nothing matches, no card): kicker, name, what it does,
        /// its middle, then Buy, or why it's locked, or a tag when there is nothing left to buy.</summary>
        void ShowPick(Good g)
        {
            picked = g;
            foreach (var x in goods) x.Root.EnableInClassList("selected", x == g);
            if (lots != null) TutorialGuide.Mark(lots.Buy, false, null);
            pickBody.Clear();
            matLabels.Clear();
            lots = null;
            pickBuy = null;
            pickWrap = null;
            Ui.Show(pickCard, g != null);
            stand.Clear();
            if (g == null) return;
            LayOnCounter(g);

            // Without the counter the card shows the picture itself (shop.uss); a cosmetic's card always shows its own.
            if (g.Cosmetic == null) pickBody.Add(Banner.Frame(HoverCard.Attach(Art.Sprite(g.Picture, 0, g.Title), g.Wiki, g.WikiId), "shop-card-portrait"));
            Label kick;
            pickBody.Add(Banner.Kicker(g.Kicker, out kick, "shop-card-kicker"));
            var name = Ui.Text(g.Title, "shop-card-name");
            pickBody.Add(g.Cosmetic != null ? name : HoverCard.Attach(name, g.Wiki, g.WikiId));
            if (g.Cosmetic != null)
            {
                var box = Ui.Div("shop-card-preview");
                box.Add(CosmeticPreview(g.Cosmetic));
                pickBody.Add(box);
            }
            pickBody.Add(HoverCard.Hint(Ui.Text(g.Text, "shop-card-text"), g.Note));
            if (!string.IsNullOrEmpty(g.Story)) pickBody.Add(Ui.Text(g.Story, "shop-card-story"));
            if (g.Middle != null)
            {
                pickBody.Add(Banner.Rule("shop-card-rule"));
                g.Middle(pickBody);
            }
            if (g.Early != null) pickBody.Add(Ui.Text(g.Early, "shop-card-lock"));
            pickBody.Add(Ui.Div("shop-card-spacer")); // pushes Buy to the card's bottom
            if (g.Lots != null) MakeLots(g);
            else if (g.Done != null) pickBody.Add(Banner.Tag(g.Done, "shop-card-done"));
            else if (g.Lock != null) pickBody.Add(Ui.Text(g.Lock, "shop-card-lock"));
            else
            {
                pickBuy = Ui.Btn(g.BuyText ?? "BUY " + Format.Compact(g.Cost) + "g", () => { picks[PickKey()] = g.Key; g.Buy(); });
                pickWrap = Banner.Ribbon(pickBuy, "shop-card-buy");
                pickBody.Add(pickWrap);
            }
            RefreshMats();
            RefreshPick();
        }

        void LayOnCounter(Good g)
        {
            stand.Clear();
            var thing = Ui.Div("shop-stand-thing");
            thing.EnableInClassList("painting", g.Cosmetic != null && (g.Cosmetic.Slot == CosmeticSlot.Frame || g.Cosmetic.Slot == CosmeticSlot.Background));
            thing.Add(Deco("shop-glow"));
            Picture(thing, g);
            stand.Add(thing);
        }

        /// <summary>The card's Buy: ready, or grey with the reason on hover.</summary>
        void RefreshPick()
        {
            if (pickBuy == null) return;
            string why = picked.Can() ? null : picked.Why();
            bool can = why == null;
            pickBuy.SetEnabled(can);
            pickBuy.EnableInClassList("btn-primary", can);
            pickBuy.EnableInClassList("btn-secondary", !can);
            pickWrap.EnableInClassList("off", !can); // brown rolls while it can't be bought
            HoverCard.Hint(pickWrap, why); // on the wrapper: a disabled button gets no pointer events
        }

        /// <summary>The bars something is forged from: icon, "12 / 25" (green when there's enough, red while short), "Iron Bars".
        /// The counts and colours are set by <see cref="RefreshMats"/>.</summary>
        VisualElement MatRows(IEnumerable<ItemStack> materials)
        {
            var mats = Ui.Div("shop-mats");
            foreach (var m in materials)
            {
                var row = Ui.Div("shop-mat");
                row.Add(HoverCard.Attach(Art.Sprite(Art.Item(m.ItemId), 0, game.Content.ItemName(m.ItemId), "shop-mat-icon"), WikiKind.Item, m.ItemId));
                var label = Ui.Text("", "shop-mat-count");
                matLabels.Add(new MatLabel { Label = label, ItemId = m.ItemId, Need = m.Count });
                row.Add(label);
                row.Add(Ui.Text(Format.Plural(game.Content.ItemName(m.ItemId), m.Count), "shop-mat-name"));
                mats.Add(row);
            }
            return mats;
        }

        void RefreshMats()
        {
            foreach (var m in matLabels)
            {
                long own = game.State.Bank.Count(m.ItemId);
                Ui.SetText(m.Label, Format.Compact(Math.Min(own, m.Need)) + " / " + Format.Whole(m.Need));
                m.Label.EnableInClassList("good-text", own >= m.Need);
                m.Label.EnableInClassList("danger-text", own < m.Need);
            }
        }

        /// <summary>A row of boxed facts ("SPEED NOW ×1.9 | WITH IT ×2"): fill it with <see cref="Fact"/>.</summary>
        static VisualElement Facts() { return Ui.Div("shop-facts"); }

        /// <summary>One fact: small caps over a value, led by an icon (or none). Returns the value.</summary>
        static Label Fact(VisualElement facts, string caps, Texture2D icon = null)
        {
            var cell = Ui.Div("shop-fact");
            cell.EnableInClassList("first", facts.childCount == 0);
            cell.Add(Ui.Text(caps, "shop-fact-label"));
            var row = Ui.Div("shop-fact-row");
            if (icon != null) row.Add(Art.Sprite(icon, 0, caps, "shop-fact-icon"));
            var value = Ui.Text("", "shop-fact-value");
            row.Add(value);
            cell.Add(row);
            facts.Add(cell);
            return value;
        }

        // ---------------- Where the counter is ----------------
        // In living light the card stands in front of the store's counter and the picked thing on it, wherever the scene
        // puts them at this screen size. Spots of the scenes, in scene px (living_store.py's counters; a core test compares).

        /// <summary>Wide: the counter's left end and top, the card's top, and where a thing on it stands (its left and its foot).</summary>
        const float CounterX = 364f, CounterY = 107f, CardY = CounterY + 14f, SpotX = CounterX + 8.5f, SpotY = CounterY + 5f;
        /// <summary>Upright: the counter's top, the card's, and the thing's left and foot.</summary>
        const float TallCounterY = 210f, TallCardY = TallCounterY + 12f, TallSpotX = 10.7f, TallSpotY = TallCounterY + 3.3f;
        /// <summary>The card is as wide as the counter it stands before (so the cabinet ends where the counter starts, clear of the
        /// thing on it), but never under this; and how far it stays from the page's right edge.</summary>
        const float CardLeast = 340f, CardRight = 3f;
        /// <summary>An upright page keeps this much free under its card.</summary>
        const float TallFoot = 21f;
        /// <summary>Upright: the least height between the cabinet and the card for a thing on the counter.</summary>
        const float StandRoom = 84f;

        Vector2 standAt;
        float cardWide = -1f, cardTop = -1f, cardHigh = -1f;

        /// <summary>Per frame: restyled only when something moved (another screen size, the room switched on or off).</summary>
        void PlaceByCounter()
        {
            Vector2 spot, at;
            float s, wide = -1f, top = -1f, high = -1f;
            bool lit = room.At(portrait ? TallSpotX : SpotX, portrait ? TallSpotY : SpotY, out spot, out s);
            if (lit && portrait)
            {
                // A tall card reaches over the counter: the thing stands on the card's edge then. No room for it on a short phone.
                lit = counterGap.layout.height >= StandRoom;
                spot.y = Mathf.Min(spot.y, body.layout.y + counterSide.layout.y + pickCard.layout.y + 8f);
            }
            Ui.Show(stand, lit && (view == ShopView.Sell ? sellPick != null : picked != null));
            if (lit && !portrait && room.At(CounterX, CardY, out at, out s))
            {
                wide = Mathf.Round(Mathf.Max(Root.layout.width - CardRight - at.x, CardLeast));
                top = Mathf.Round(at.y - body.layout.y);
            }
            else if (portrait && room.At(0f, TallCardY, out at, out s)) high = Mathf.Round(Mathf.Max(0f, Root.layout.height - TallFoot - at.y));
            if (lit && (Mathf.Abs(spot.x - standAt.x) > 0.5f || Mathf.Abs(spot.y - standAt.y) > 0.5f))
            {
                standAt = spot;
                stand.style.left = Mathf.Round(spot.x);
                stand.style.top = Mathf.Round(spot.y);
            }
            if (wide == cardWide && top == cardTop && high == cardHigh || float.IsNaN(wide) || float.IsNaN(top) || float.IsNaN(high)) return;
            cardWide = wide;
            cardTop = top;
            cardHigh = high;
            counterSide.style.width = wide < 0 ? StyleKeyword.Null : (StyleLength)wide;
            counterSide.style.marginTop = top < 0 ? StyleKeyword.Null : (StyleLength)top;
            pickCard.style.minHeight = high < 0 ? StyleKeyword.Null : (StyleLength)high;
        }
    }
}
