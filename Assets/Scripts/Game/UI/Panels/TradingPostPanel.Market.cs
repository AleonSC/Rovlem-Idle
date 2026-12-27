using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    // Upright phones (mockups/trading-post-skills): no signs and no merchant. For sale: the market, a small stall per skill with its
    // dearest goods, a tap opens it (TradingPostPanel.Stall.cs, with a way back over its awning). Your items: everything of yours the
    // stalls buy on one wall, the best rate first, over the deal card; what they buy at the shop's price is folded away.
    public sealed partial class TradingPostPanel
    {
        enum Page { ForSale, Yours, Stall }

        sealed class Kiosk { public string SkillId; public VisualElement Goods; public Label Rate; }
        /// <summary>A stall's part of the wall: its Sell all.</summary>
        sealed class WallBay { public string SkillId; public Button Sell; public bool Sure; }

        /// <summary>Crates in a small stall (with more goods the last one says how many), and your items to a shelf of the wall.</summary>
        const int KioskCrates = 4, WallShelf = 5;

        readonly List<Kiosk> kiosks = new List<Kiosk>();
        readonly List<Crate> kioskCrates = new List<Crate>();
        readonly List<Item> wallItems = new List<Item>();
        readonly List<WallBay> wallBays = new List<WallBay>();
        VisualElement pages, worthTag, wall, wallRows, fold, foldTip, foldChevron;
        Carousel street, wallGoods;
        Label worth, foldText, foldWho;
        Page page = Page.ForSale;
        /// <summary>The stalls down the wall. Kept while the page is open, so selling doesn't move things under your thumb.</summary>
        List<string> wallOrder;
        bool foldOpen, foldShown;
        long streetStamp = -1, wallStamp = -1, wallRate = -1;
        Throttle worthClock;

        /// <summary>One of the upright pages is on show, not a stall.</summary>
        bool InMarket { get { return portrait && page != Page.Stall; } }

        void BuildUpright(VisualElement into)
        {
            pages = Ui.Div("page-toggle", "trade-pages");
            PageHalf("For sale", Page.ForSale);
            var yours = PageHalf("Your items", Page.Yours);
            worthTag = Ui.Div("gold-tag", "small", "page-half-tag", "trade-worth");
            worthTag.Add(Art.Sprite(Art.Item(ItemIds.Coins), 0, "Coins", "trade-worth-coin"));
            worth = Ui.Text("", "trade-worth-num");
            worthTag.Add(worth);
            Ui.NoPicking(worthTag);
            Ui.Show(worthTag, false);
            yours.Add(worthTag);
            into.Add(pages);

            street = new Carousel("trade-street");
            var sides = Ui.Div("trade-street-sides");
            sides.Add(StreetSide("GATHERING", true));
            sides.Add(StreetSide("MAKING", false));
            street.Add(sides);
            into.Add(street);
            into.Add(BuildWall());
        }

        Button PageHalf(string label, Page to)
        {
            var b = Ui.Btn("", () => OpenPage(to), "page-half");
            b.userData = to;
            b.Add(Ui.Text(label, "page-half-label"));
            pages.Add(b);
            return b;
        }

        // ---------------- Which page ----------------

        void OpenPage(Page to)
        {
            page = to;
            confirmUntil = -1;
            if (to == Page.Yours)
            {
                wallOrder = null;
                foldOpen = false;
                wallGoods.ScrollToStart();
                PickGood(null, true);
            }
            LayPage();
        }

        void OpenStall(string id)
        {
            PickStall(id);
            OpenPage(Page.Stall);
        }

        /// <summary>Shows what the page and the way up of the screen call for. Wide: always the signs, a stall and the merchant.</summary>
        void LayPage()
        {
            Ui.Show(pages, InMarket);
            foreach (var b in pages.Children()) b.EnableInClassList("selected", Equals(b.userData, page));
            Ui.Show(street, InMarket && page == Page.ForSale);
            Ui.Show(wall, InMarket && page == Page.Yours);
            Ui.Show(stall, !InMarket);
            Ui.Show(signBox, !portrait);
            Ui.Show(back, portrait);
            Ui.Show(side, !InMarket || page == Page.Yours);
            stamp = streetStamp = wallStamp = -1;
            worthClock.Reset();
        }

        void RefreshMarket()
        {
            if (worthClock.Due(0.5f))
            {
                // What the stalls that pay more than the shop would give for all of it.
                long v = 0;
                foreach (var s in game.Stalls) if (Bonus(s.SkillId) > 0) v += game.ValueOfTradeSellAll(s.SkillId);
                Ui.Show(worthTag, v > 0);
                Ui.SetText(worth, Format.Compact(v));
                foreach (var b in wallBays) Ui.Show(b.Sell, Held(b.SkillId).Count > 1 && game.ValueOfTradeSellAll(b.SkillId) > 0);
            }
            if (page == Page.ForSale) RefreshStreet();
            else RefreshWall();
        }

        double Bonus(string skillId) { return TradingPost.SellBonus(game.Content, game.State, skillId); }

        /// <summary>A stall's goods that you have, in the stall's order.</summary>
        List<StallGood> Held(string skillId) { return game.Stall(skillId).Goods.FindAll(g => game.State.Bank.Count(g.ItemId) > 0); }

        // ---------------- For sale: the market ----------------

        VisualElement StreetSide(string title, bool gathering)
        {
            var col = Ui.Div("trade-street-side");
            var head = Ui.Div("trade-street-head");
            head.Add(Ui.Div("trade-street-gem"));
            head.Add(Ui.Text(title, "trade-street-title"));
            head.Add(Ui.Div("trade-street-gem"));
            col.Add(head);
            foreach (var s in game.Stalls)
                if (game.Content.Skill(s.SkillId).Kind == SkillKind.Gathering == gathering) col.Add(MakeKiosk(s.SkillId));
            return col;
        }

        /// <summary>A small stall: an awning in the skill's colour with its sign, over a shelf of crates.</summary>
        VisualElement MakeKiosk(string id)
        {
            var name = game.Content.Skill(id).Name;
            var root = Ui.Div("trade-kiosk");
            root.Add(Ui.Div("trade-kiosk-wall"));
            root.Add(Ui.Div("trade-kiosk-post", "left"));
            root.Add(Ui.Div("trade-kiosk-post", "right"));
            var shelf = Ui.Div("trade-kiosk-shelf");
            shelf.Add(Ui.Div("trade-board"));
            var row = Ui.Div("trade-kiosk-goods");
            shelf.Add(row);
            root.Add(shelf);
            var awning = Ui.Div("trade-kiosk-awning");
            var dye = Ui.Div("trade-awning-dye");
            dye.style.unityBackgroundImageTintColor = Theme.Skill(id);
            awning.Add(dye);
            awning.Add(Ui.Div("trade-awning-cloth"));
            root.Add(awning);
            var sign = Ui.Div("trade-kiosk-sign");
            sign.Add(Art.Sprite(Art.Skill(id), 0, name, "trade-kiosk-icon"));
            sign.Add(Ui.Text(name, "trade-kiosk-name"));
            root.Add(sign);
            var rate = Banner.Tag("", "small", "trade-kiosk-rate");
            root.Add(rate);
            Ui.NoPicking(root);
            root.pickingMode = PickingMode.Position;
            Ui.OnClick(root, e => { UiSound.OnPress(UiSounds.Tab); OpenStall(id); });
            kiosks.Add(new Kiosk { SkillId = id, Goods = row, Rate = rate });
            return root;
        }

        void RefreshStreet()
        {
            var s = new Stamp().Add(game.TradeWindow());
            foreach (var k in kiosks) s = s.Add(Bonus(k.SkillId));
            if (s.Changed(ref streetStamp)) FillStreet();
            foreach (var c in kioskCrates)
            {
                long left = game.TradeStockLeft(c.Good.ItemId);
                if (left == c.Shown) continue;
                c.Shown = left;
                c.Root.EnableInClassList("sold-out", left <= 0);
            }
        }

        /// <summary>Each small stall's crates: all it has in when that's four or fewer, else the three dearest and how many more.</summary>
        void FillStreet()
        {
            kioskCrates.Clear();
            foreach (var k in kiosks)
            {
                ShowRate(k.Rate, k.SkillId);
                k.Goods.Clear();
                var offer = new List<StallGood>(game.TradeOffer(k.SkillId));
                Ui.StableSort(offer, (a, b) => b.Price.CompareTo(a.Price));
                int show = offer.Count > KioskCrates ? KioskCrates - 1 : offer.Count;
                for (int i = 0; i < show; i++)
                {
                    var c = new Crate { Good = offer[i], Root = Ui.Div("trade-kiosk-crate") };
                    c.Root.Add(Art.Sprite(Art.Item(offer[i].ItemId), 0, game.Content.ItemName(offer[i].ItemId), "trade-kiosk-good"));
                    c.Root.Add(Ui.Div("trade-kiosk-front"));
                    k.Goods.Add(c.Root);
                    kioskCrates.Add(c);
                }
                if (show < offer.Count)
                {
                    var more = Ui.Div("trade-kiosk-crate");
                    var front = Ui.Div("trade-kiosk-front");
                    front.Add(Ui.Text("+" + (offer.Count - show), "trade-kiosk-more"));
                    more.Add(front);
                    k.Goods.Add(more);
                }
                Ui.NoPicking(k.Goods);
            }
        }

        // ---------------- Your items: the wall ----------------

        VisualElement BuildWall()
        {
            wall = Ui.Div("trade-stall", "trade-yours");
            Scenery(wall, "trade-shadow");
            Scenery(wall, "trade-wall");
            wallGoods = new Carousel("trade-goods");
            wallRows = Ui.Div("trade-rows");
            wallGoods.Add(wallRows);
            wall.Add(wallGoods);
            Scenery(wall, "trade-post", "left");
            Scenery(wall, "trade-post", "right");
            Scenery(wall, "trade-beam");
            var counter = Ui.Div("trade-counter");
            Scenery(counter, "trade-counter-front");
            Scenery(counter, "trade-counter-top");
            fold = Banner.DimCard("trade-fold");
            foldText = Ui.Text("", "trade-fold-text");
            fold.Add(foldText);
            foldWho = Ui.Text("", "trade-fold-who");
            fold.Add(foldWho);
            foldChevron = Art.Slot(0, "trade-fold-chevron");
            fold.Add(foldChevron);
            Ui.NoPicking(fold);
            fold.pickingMode = PickingMode.Position;
            Ui.OnClick(fold, e => { foldOpen = !foldOpen; });
            counter.Add(fold);
            foldTip = Banner.DimCard("trade-fold");
            foldTip.Add(Ui.Text("Stalls pay more as you level their skill: +" + Format.Percent(GameRules.TradeSellGood) + " at " + GameRules.TradeGoodLevel + ", +"
                + Format.Percent(GameRules.TradeSellBest) + " at " + GameRules.TradeBestLevel, "trade-fold-who"));
            counter.Add(foldTip);
            wall.Add(counter);
            return wall;
        }

        void RefreshWall()
        {
            string next = NextOnWall();
            var s = new Stamp().Add(foldOpen);
            foreach (var st in game.Stalls)
            {
                s = s.Add(Bonus(st.SkillId));
                foreach (var g in st.Goods) s = s.Add(game.State.Bank.Count(g.ItemId) > 0).Add(game.State.LockedItems.Contains(g.ItemId));
            }
            if (s.Changed(ref wallStamp)) FillWall();
            if (next == null && wallItems.Count > 0) next = wallItems[0].Id;
            if (next != pick)
            {
                if (pick != null) pickMoved = Time.unscaledTime;
                PickYours(next);
            }
            ShowWorths(wallItems, ref wallRate);
            if (confirmUntil > 0 && Time.unscaledTime > confirmUntil) confirmUntil = -1;
            foreach (var b in wallBays)
            {
                bool sure = confirmUntil > 0 && asking == b.SkillId;
                if (sure == b.Sure) continue;
                b.Sure = sure;
                b.Sell.EnableInClassList("confirming", sure);
                Ui.SetText(b.Sell, sure ? "Sure?" : "Sell all");
            }
            RefreshDeal();
        }

        /// <summary>The pick, or once it's all sold the one after it on the wall, or the last one before it.</summary>
        string NextOnWall()
        {
            if (pick == null || game.State.Bank.Count(pick) > 0) return pick;
            string next = null;
            bool past = false;
            foreach (var i in wallItems)
            {
                if (i.Id == pick) { past = true; continue; }
                if (game.State.Bank.Count(i.Id) <= 0) continue;
                next = i.Id;
                if (past) break;
            }
            return next;
        }

        /// <summary>Picks one of yours, and its stall with it (the deal card's price is that stall's).</summary>
        void PickYours(string id)
        {
            if (id != null) stallId = game.StallSkill(id);
            PickGood(id, true);
        }

        void FillWall()
        {
            if (wallOrder == null) wallOrder = new List<string>();
            // Best rate first, then the most worth; a stall that joins later goes last.
            var joining = new List<string>();
            foreach (var st in game.Stalls) if (!wallOrder.Contains(st.SkillId) && Held(st.SkillId).Count > 0) joining.Add(st.SkillId);
            Ui.StableSort(joining, (a, b) =>
            {
                int byRate = Bonus(b).CompareTo(Bonus(a));
                return byRate != 0 ? byRate : game.ValueOfTradeSellAll(b).CompareTo(game.ValueOfTradeSellAll(a));
            });
            wallOrder.AddRange(joining);

            wallItems.Clear();
            wallBays.Clear();
            wallRows.Clear();
            var better = wallOrder.FindAll(id => Bonus(id) > 0 && Held(id).Count > 0);
            var same = wallOrder.FindAll(id => !(Bonus(id) > 0) && Held(id).Count > 0);
            bool folds = better.Count > 0 && same.Count > 0;
            foreach (var id in better) FillBay(id);
            int unfolded = wallRows.childCount;
            if (!folds || foldOpen) foreach (var id in same) FillBay(id);
            if (folds && foldOpen && !foldShown && wallRows.childCount > unfolded + 1)
            {
                // Just unfolded, at the end of the list: once it's laid out, bring its first shelf into view.
                var shelf = wallRows[unfolded + 1];
                shelf.RegisterCallback<GeometryChangedEvent>(e => { if (!foldShown) { foldShown = true; wallGoods.ScrollIntoView(shelf, 60f); } });
            }
            if (!foldOpen) foldShown = false;
            if (better.Count + same.Count == 0) wallRows.Add(Ui.Text("Nothing here yet: the stalls buy what you gather and make.", "trade-none"));

            Ui.Show(fold, folds);
            Ui.Show(foldTip, !folds);
            if (folds)
            {
                int kinds = 0;
                string who = "";
                foreach (var id in same)
                {
                    kinds += Held(id).Count;
                    who += (who.Length > 0 ? ", " : "") + game.Content.Skill(id).Name;
                }
                Ui.SetText(foldText, kinds + (foldOpen ? "" : " more") + " at the shop's price");
                Ui.SetText(foldWho, who);
                Art.Set(foldChevron, Art.Load("Ui", foldOpen ? "chevron_up" : "chevron_down"));
            }
            wallRate = -1;
            worthClock.Reset(); // the Sell all buttons, next frame
            MarkPick();
        }

        /// <summary>A stall's part of the wall: whose it is, what it pays and Sell all, over the shelves.</summary>
        void FillBay(string id)
        {
            var sk = game.Content.Skill(id);
            double bonus = Bonus(id);
            var held = Held(id);
            var head = Ui.Div("trade-shelf-head", "trade-bay-head");
            head.Add(Art.Sprite(Art.Skill(id), 0, sk.Name, "trade-bay-icon"));
            head.Add(Ui.Text(sk.Name.ToUpperInvariant(), "trade-shelf-title"));
            var note = Ui.Text(bonus > 0 ? "+" + Format.Percent(bonus) + " over the shop" : "the shop's price", "trade-shelf-note");
            note.EnableInClassList("good", bonus > 0);
            head.Add(note);
            var sell = Ui.Btn("Sell all", () => SellAll(id), "btn-danger", "btn-small", "trade-sell-all");
            Ui.Show(sell, false);
            head.Add(sell);
            wallRows.Add(head);
            wallBays.Add(new WallBay { SkillId = id, Sell = sell });
            Shelves(wallRows, held.Count, WallShelf, i => MakeItem(held[i].ItemId, wallItems, PickYours), "tagged");
        }
    }
}
