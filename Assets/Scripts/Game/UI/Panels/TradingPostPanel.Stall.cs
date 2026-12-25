using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    // The stall (art: Tools/ArtGen stall.py): an awning in the skill's colour over two shelves. For sale, in crates (the fuller the stock,
    // the fuller the crate) with a price on paper; your items, standing on the shelf with a name tag hung from its board. The shelves
    // scroll when they don't fit. In front, the counter with your rank and what it earns you here.
    public sealed partial class TradingPostPanel
    {
        sealed class Crate { public StallGood Good; public VisualElement Root; public Label Left; public long Shown = -1; }
        sealed class Item { public string Id; public VisualElement Root; public Label Count, Worth; public long Shown = -1; }

        /// <summary>The narrowest a big crate, a small one and one of your items get, and what a row's ends take.</summary>
        const float BigCrate = 184f, SmallCrate = 96f, ItemWide = 102f, ItemTall = 82f, RowEnds = 20f;
        /// <summary>How bright the lanterns glow at night, dawn, day and dusk (DayLight's looks).</summary>
        static readonly float[] LanternGlow = { 1f, 0.75f, 0.55f, 0.85f };

        readonly List<Crate> crates = new List<Crate>();
        readonly List<Item> items = new List<Item>();
        readonly List<VisualElement> glows = new List<VisualElement>();
        Carousel goods;
        VisualElement stall, back, saleRows, itemRows, awningDye, pennantDye, rankIcon;
        Label stallName, itemsNote, rankName, rankLevel, rankPays, rankNext;
        Bar rankBar;
        Button sellAll;
        float goodsWidth;
        /// <summary>Until when a second click sells it all, and to which stall.</summary>
        float confirmUntil = -1;
        string asking;
        int shownLevel = -1;
        long shownRate = -1, shownAll = -1;
        string shownSure;

        VisualElement BuildStall()
        {
            stall = Ui.Div("trade-stall");
            Scenery(stall, "trade-shadow");
            Scenery(stall, "trade-wall");

            goods = new Carousel("trade-goods");
            goods.RegisterCallback<GeometryChangedEvent>(e => { if (e.newRect.width > 0) goodsWidth = e.newRect.width; });
            var saleHead = Ui.Div("trade-shelf-head");
            saleHead.Add(Ui.Text("FOR SALE", "trade-shelf-title"));
            saleHead.Add(HoverCard.Hint(Ui.Text("new goods every " + GameRules.TradeRotateHours + " hours, same price for everyone", "trade-shelf-note", "trade-sale-note"),
                "Bought goods give no XP and don't count as gathered."));
            goods.Add(saleHead);
            saleRows = Ui.Div("trade-rows");
            goods.Add(saleRows);
            var itemHead = Ui.Div("trade-shelf-head", "second");
            itemHead.Add(Ui.Text("YOUR ITEMS", "trade-shelf-title"));
            itemsNote = Ui.Text("", "trade-shelf-note");
            itemHead.Add(itemsNote);
            sellAll = Ui.Btn("", () => SellAll(stallId), "btn-danger", "btn-small", "trade-sell-all");
            HoverCard.Hint(sellAll, "Sells everything this stall buys. Locked items and your combat food are kept.");
            itemHead.Add(sellAll);
            goods.Add(itemHead);
            itemRows = Ui.Div("trade-rows");
            goods.Add(itemRows);
            stall.Add(goods);

            Scenery(stall, "trade-post", "left");
            Scenery(stall, "trade-post", "right");
            foreach (var side in new[] { "left", "right" })
            {
                var lantern = Scenery(stall, "trade-lantern", side);
                glows.Add(Scenery(lantern, "trade-lantern-glow"));
                Scenery(lantern, "trade-lantern-lamp");
            }
            stall.Add(BuildCounter());

            var awning = Ui.Div("trade-awning"); // takes the pointer: goods scrolled under it aren't clicked through it
            stall.Add(awning);
            awningDye = Scenery(awning, "trade-awning-dye");
            Scenery(awning, "trade-awning-cloth");
            var plate = Scenery(stall, "trade-nameplate");
            plate.Add(Banner.Plank("", false, out stallName, "trade-name"));
            Ui.NoPicking(plate);
            back = Ui.IconTextBtn("chevron_left", "All stalls", () => OpenPage(Page.ForSale), "btn-ghost", "btn-small", "back-btn", "trade-back"); // upright
            stall.Add(back);
            return stall;
        }

        static VisualElement Scenery(VisualElement into, params string[] classes)
        {
            var e = Ui.Div(classes);
            e.pickingMode = PickingMode.Ignore;
            into.Add(e);
            return e;
        }

        /// <summary>The counter, with your rank in the stall's skill: what it pays you, and the next rank's bonus with a bar toward it.</summary>
        VisualElement BuildCounter()
        {
            var counter = Ui.Div("trade-counter");
            Scenery(counter, "trade-counter-front");
            Scenery(counter, "trade-counter-top");
            var pennant = Scenery(counter, "trade-pennant");
            pennantDye = Scenery(pennant, "trade-pennant-dye");
            Scenery(pennant, "trade-pennant-trim");
            var plate = Banner.DimCard("trade-rank");
            rankIcon = Art.Slot(0);
            plate.Add(Banner.Frame(rankIcon, "trade-rank-icon"));
            var col = Ui.Div("trade-rank-col");
            var line = Ui.Div("row", "trade-rank-line");
            rankName = Ui.Text("", "trade-rank-name");
            line.Add(rankName);
            rankLevel = Ui.Text("", "trade-rank-level");
            line.Add(rankLevel);
            rankPays = Ui.Text("", "trade-rank-pays");
            line.Add(rankPays);
            col.Add(line);
            rankBar = new Bar("bar-thin", "trade-rank-bar");
            col.Add(rankBar);
            rankNext = Ui.Text("", "trade-rank-next");
            col.Add(rankNext);
            plate.Add(col);
            HoverCard.Hint(plate, "A stall pays you more for its skill's goods as you rank up: +" + Format.Percent(GameRules.TradeSellPractitioner) + " at level "
                + Ranks.PractitionerLevel + ", +" + Format.Percent(GameRules.TradeSellMaster) + " at level " + Ranks.MasterLevel + ". Claim the rank in the skill's Ranks if it has them.");
            counter.Add(plate);
            return counter;
        }

        static string RankName(SkillDef sk, int rank)
        {
            return sk.HasRanks ? sk.Ranks[Math.Min(rank, sk.Ranks.Count - 1)].Name : Ranks.Names[rank];
        }

        // ---------------- Filling it ----------------

        void FillStall()
        {
            var sk = game.Content.Skill(stallId);
            var colour = Theme.Skill(stallId);
            awningDye.style.unityBackgroundImageTintColor = colour;
            boothDye.style.unityBackgroundImageTintColor = colour;
            pennantDye.style.unityBackgroundImageTintColor = colour;
            Ui.SetText(stallName, (portrait ? sk.Name : sk.Name + " stall").ToUpperInvariant());

            int rank = TradingPost.RankOf(game.Content, game.State, stallId);
            double bonus = TradingPost.SellBonusAt(rank);
            Art.Set(rankIcon, Art.Skill(stallId));
            Ui.SetText(rankName, RankName(sk, rank));
            Ui.SetText(rankPays, bonus > 0 ? "pays you +" + Format.Percent(bonus) : "pays the shop's price");
            rankPays.EnableInClassList("good", bonus > 0);
            rankBar.SetColor(colour);
            Ui.SetText(rankNext, rank >= Ranks.Master ? "The best price there is"
                : "+" + Format.Percent(TradingPost.SellBonusAt(rank + 1)) + " as " + RankName(sk, rank + 1) + " (level " + NextRankLevel(rank) + ")");
            shownLevel = -1;
            Ui.SetText(itemsNote, bonus > 0 ? "they pay " + Format.Percent(bonus) + " over the shop" : "they pay the shop's price");
            itemsNote.EnableInClassList("good", bonus > 0);

            float width = goodsWidth > 0 ? goodsWidth : 900f; // laid out next frame: filled again then
            crates.Clear();
            saleRows.Clear();
            var offer = game.TradeOffer(stallId);
            int n = offer.Count;
            bool big = !portrait && n <= 6 && width / Math.Max(1, n) >= BigCrate;
            int perRow = big ? n : Mathf.Clamp((int)(width / SmallCrate), 1, Math.Max(1, n));
            if (portrait) perRow = Math.Min(perRow, 4);
            Shelves(saleRows, n, perRow, i => MakeCrate(offer[i], big), big ? "big" : "small");

            items.Clear();
            itemRows.Clear();
            var held = game.Stall(stallId).Goods.FindAll(g => game.State.Bank.Count(g.ItemId) > 0);
            int fit = Math.Max(1, (int)((width - RowEnds) / (portrait ? ItemTall : ItemWide)));
            if (held.Count == 0) itemRows.Add(Ui.Text("Nothing here yet: this stall buys what " + sk.Name + " makes.", "trade-none"));
            Shelves(itemRows, held.Count, fit, i => MakeItem(held[i].ItemId, items, id => PickGood(id, true)), "tagged");
            shownRate = shownAll = -1;
            MarkPick();
        }

        static int NextRankLevel(int rank) { return rank >= Ranks.Practitioner ? Ranks.MasterLevel : Ranks.PractitionerLevel; }

        /// <summary>Boards with <paramref name="perRow"/> things on each. Crates share out the row's width (a last row that isn't
        /// full keeps the others' columns), as items do in portrait; else items stand side by side from the left.</summary>
        void Shelves(VisualElement into, int n, int perRow, Func<int, VisualElement> make, string kind)
        {
            for (int i = 0; i < n; i += perRow)
            {
                var shelf = Ui.Div("trade-shelf", kind);
                Scenery(shelf, "trade-board"); // first: what stands on it and hangs from it is drawn over it (USS puts it at the bottom)
                var row = Ui.Div("trade-on-shelf");
                for (int k = i; k < n && k < i + perRow; k++)
                {
                    var e = make(k);
                    if (kind != "tagged" || portrait) e.style.width = Length.Percent(100f / perRow);
                    row.Add(e);
                }
                shelf.Add(row);
                into.Add(shelf);
            }
        }

        VisualElement MakeCrate(StallGood g, bool big)
        {
            var id = g.ItemId;
            var name = game.Content.ItemName(id);
            var c = new Crate { Good = g, Root = Ui.Div("trade-crate") };
            var heap = Scenery(c.Root, "trade-heap");
            foreach (var at in new[] { "left", "right", "front" }) // back to front
            {
                var icon = Art.Sprite(Art.Item(id), 0, name, "trade-heap-item", at);
                icon.pickingMode = PickingMode.Ignore;
                heap.Add(icon);
            }
            heap.Add(Ui.Text("SOLD OUT", "trade-sold-out"));
            var front = Ui.Div("trade-crate-front");
            front.Add(Ui.Text(name, "trade-crate-name"));
            if (big) { c.Left = Ui.Text("", "trade-crate-left"); front.Add(c.Left); }
            Scenery(front, "trade-crate-edge");
            c.Root.Add(front);
            var tags = Ui.Div("trade-price-row");
            var price = Ui.Div("trade-price");
            price.Add(Ui.Text(Format.Whole(g.Price) + "g", "trade-price-text"));
            tags.Add(price);
            c.Root.Add(tags);
            Ui.NoPicking(c.Root);
            c.Root.pickingMode = PickingMode.Position;
            HoverCard.Attach(c.Root, WikiKind.Item, id);
            Ui.OnClick(c.Root, e => PickGood(id, false));
            crates.Add(c);
            return c.Root;
        }

        VisualElement MakeItem(string id, List<Item> into, Action<string> picks)
        {
            var name = game.Content.ItemName(id);
            var it = new Item { Id = id, Root = Ui.Div("trade-item") };
            var art = Ui.Div("trade-item-art");
            art.Add(Ui.Div("trade-item-glow"));
            var picture = Art.Item(id);
            art.Add(Art.Standing(picture, Art.Sprite(picture, 0, name, "trade-item-shadow"), Art.Sprite(picture, 0, name, "trade-item-icon")));
            it.Root.Add(art);
            it.Count = Ui.Text("", "trade-item-count");
            it.Root.Add(it.Count);
            if (game.State.LockedItems.Contains(id)) it.Root.Add(Art.Sprite(Art.Load("Ui", "lock"), 0, "Locked", "trade-item-lock"));
            var tag = Ui.Div("trade-tag");
            tag.Add(Ui.Div("trade-tag-paper"));
            tag.Add(Ui.Div("trade-tag-pin"));
            tag.Add(Ui.Text(name, "trade-tag-name"));
            var worth = Ui.Div("row", "trade-tag-worth");
            worth.Add(Art.Sprite(Art.Item(ItemIds.Coins), 0, "Coins", "trade-tag-coin"));
            it.Worth = Ui.Text("", "trade-tag-num");
            worth.Add(it.Worth);
            tag.Add(worth);
            it.Root.Add(tag);
            Ui.NoPicking(it.Root);
            it.Root.pickingMode = tag.pickingMode = PickingMode.Position; // the tag hangs out of the item's box
            HoverCard.Attach(it.Root, WikiKind.Item, id);
            Ui.OnClick(it.Root, e => picks(id));
            into.Add(it);
            return it.Root;
        }

        void MarkPick()
        {
            foreach (var c in crates) c.Root.EnableInClassList("selected", !selling && c.Good.ItemId == pick);
            foreach (var i in items) i.Root.EnableInClassList("selected", selling && i.Id == pick);
            foreach (var i in wallItems) i.Root.EnableInClassList("selected", selling && i.Id == pick);
        }

        // ---------------- Per frame ----------------

        /// <summary>Stock left, what you have and what it's worth, your level: written only when they change.</summary>
        void RefreshStall()
        {
            foreach (var c in crates)
            {
                long left = game.TradeStockLeft(c.Good.ItemId);
                if (left == c.Shown) continue;
                c.Shown = left;
                double full = c.Good.Stock > 0 ? (double)left / c.Good.Stock : 0;
                c.Root.EnableInClassList("half", full > 0.25 && full <= 0.6);
                c.Root.EnableInClassList("low", left > 0 && full <= 0.25);
                c.Root.EnableInClassList("sold-out", left <= 0);
                if (c.Left != null) Ui.SetText(c.Left, left > 0 ? Format.Whole(left) + " left" : "back at the next restock");
            }
            ShowWorths(items, ref shownRate);
            int level = game.State.Level(stallId);
            if (level != shownLevel)
            {
                shownLevel = level;
                int rank = TradingPost.RankOf(game.Content, game.State, stallId);
                int from = rank >= Ranks.Practitioner ? Ranks.PractitionerLevel : 0, to = NextRankLevel(rank);
                Ui.SetText(rankLevel, "Lv " + level);
                rankBar.Set(rank >= Ranks.Master ? 1 : Math.Max(0, Math.Min(1, (level - from) / (double)(to - from))));
            }
            RefreshSellAll();
        }

        /// <summary>How many you have of each and what they pay for all of it. What they pay can change with nothing sold (a blessing):
        /// then every tag is written again.</summary>
        void ShowWorths(List<Item> list, ref long shown)
        {
            long rate = list.Count > 0 ? game.TradeSellPrice(list[0].Id, 1000000) : 0;
            bool again = rate != shown;
            shown = rate;
            foreach (var i in list)
            {
                long have = game.State.Bank.Count(i.Id);
                if (have == i.Shown && !again) continue;
                i.Shown = have;
                Ui.SetText(i.Count, Format.Compact(have));
                Ui.SetText(i.Worth, Format.Compact(game.TradeSellPrice(i.Id, have)));
            }
        }

        /// <summary>The lanterns and the merchant's counter follow the hour.</summary>
        void LightLanterns()
        {
            int a, b;
            float t;
            DayLight.LookNow(out a, out b, out t);
            foreach (var g in glows) g.style.opacity = Mathf.Lerp(LanternGlow[a], LanternGlow[b], t);
            LightFront(a, b, t);
        }

        // ---------------- Sell all ----------------

        /// <summary>Shown while the stall would buy more than one kind. Asks once first (Settings), as the Shop's does.</summary>
        void RefreshSellAll()
        {
            if (confirmUntil > 0 && Time.unscaledTime > confirmUntil) confirmUntil = -1;
            long v = items.Count > 1 ? game.ValueOfTradeSellAll(stallId) : 0;
            string sure = confirmUntil > 0 ? "Sure?" : "Sell all";
            if (v == shownAll && sure == shownSure) return;
            shownAll = v;
            shownSure = sure;
            Ui.Show(sellAll, v > 0);
            sellAll.EnableInClassList("confirming", confirmUntil > 0);
            Ui.SetText(sellAll, portrait ? sure : sure + (confirmUntil > 0 ? " " : "  ·  ") + Format.Compact(v) + "g");
        }

        void SellAll(string skillId)
        {
            // A double-click mustn't answer its own "Sure?": the confirming click has to come a moment later.
            bool asked = confirmUntil > 0 && asking == skillId;
            if (Settings.ConfirmSellAll && asked && Ui.TooSoon(confirmUntil - 4f)) return;
            if (Settings.ConfirmSellAll && !asked) { asking = skillId; confirmUntil = Time.unscaledTime + 4f; return; }
            confirmUntil = -1;
            long got = game.TradeSellAll(skillId);
            if (got > 0) toasts.Show("Sold your " + game.Content.Skill(skillId).Name + " goods for " + Format.Compact(got) + " coins", "toast-info", null, Art.Item(ItemIds.Coins));
        }
    }
}
