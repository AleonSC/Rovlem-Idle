using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The Trading Post (TradingPost.cs), opened by exploring its site on the Cartography map: a market stall per skill
    /// (mockups/trading-post-rework, option A). This file: the head, the hanging signs that pick a stall, and which good is
    /// picked. TradingPostPanel.Stall.cs: the stall, with what's for sale in crates and your items on the shelf under them.
    /// TradingPostPanel.Booth.cs: the merchant at his counter beside it. TradingPostPanel.Deal.cs: the picked good's card, to
    /// buy or sell it. TradingPostPanel.Market.cs: upright phones, which have all the stalls at once in place of the signs, and no
    /// merchant.
    /// </summary>
    public sealed partial class TradingPostPanel : Panel
    {
        sealed class Sign { public string SkillId; public VisualElement Root; public Label Tag; }

        /// <summary>Narrower than this (4:3 screens) the booth and the deal card are slimmer; under the second, only the picked sign
        /// is named.</summary>
        const float SlimWidth = 1050f, NamesWidth = 1292f;

        readonly Game game;
        readonly Toasts toasts;
        readonly Label coins, restock, restockLine;
        readonly VisualElement closed, body, side, signBox;
        readonly PageScene scene;
        readonly List<Sign> signs = new List<Sign>();
        Carousel signScroll;
        /// <summary>fitted: the page has been laid out.</summary>
        bool portrait, slim, fitted;

        /// <summary>The stall on show; the picked good, and whether it's one of yours (to sell) or one for sale.</summary>
        string stallId, pick;
        bool selling;
        /// <summary>When the pick last moved by itself (it sold out).</summary>
        float pickMoved = -1;
        long stamp = -1;
        Throttle clock;

        public TradingPostPanel(Game game, Toasts toasts) : base("panel", "trade-panel")
        {
            this.game = game;
            this.toasts = toasts;
            scene = new PageScene(Root, "trading", true);
            VisualElement left, right, col;
            Root.Add(Banner.Head(Art.Sprite(Art.Skill("trading"), 0, "Trading Post"), "Trading Post", out left, out right, out col));
            var purse = Banner.Card("trade-coins");
            purse.Add(Art.Sprite(Art.Item(ItemIds.Coins), 0, "Coins", "trade-coins-icon"));
            coins = Ui.Text("", "trade-coins-num");
            purse.Add(coins);
            left.Add(purse);
            var clockBox = Banner.DimCard("trade-restock");
            clockBox.Add(Art.Sprite(Art.Load("Ui", "icon_time"), 0, "Restock", "trade-restock-icon"));
            var clockCol = Ui.Div("trade-restock-col");
            clockCol.Add(Ui.Text("NEW STOCK IN", "trade-restock-label"));
            restock = Ui.Text("", "trade-restock-time");
            clockCol.Add(restock);
            clockBox.Add(clockCol);
            HoverCard.Hint(clockBox, "Every " + GameRules.TradeRotateHours + " hours each stall restocks with a new pick of its goods, while you're away too.");
            right.Add(clockBox);
            // Portrait: the top bar shows the coins and the head has no room for the clock box, so the restock time
            // goes on its own line under the title (USS shows one or the other).
            restockLine = Ui.Text("", "dim", "small", "trade-restock-line");
            col.Add(restockLine);

            closed = Ui.Text("Find the trading post first: survey the grassland west of camp on the Cartography map.", "hint");
            Root.Add(closed);

            body = Ui.Div("trade-body");
            var main = Ui.Div("trade-main");
            main.Add(BuildStall());
            signBox = BuildSigns();
            main.Add(signBox); // after the stall, so their tags hang over its awning (USS puts them on top)
            BuildUpright(main);
            body.Add(main);
            side = BuildBooth(BuildDeal());
            body.Add(side);
            body.RegisterCallback<GeometryChangedEvent>(e => Fit(e.newRect.width));
            Root.Add(body);
        }

        void Fit(float width)
        {
            if (!(width > 0)) return;
            fitted = true;
            slim = !portrait && width < SlimWidth;
            body.EnableInClassList("slim", slim);
            body.EnableInClassList("bare-signs", !portrait && width < NamesWidth);
        }

        public override void OnShow()
        {
            stamp = -1;
            clock.Reset();
            OpenPage(Page.ForSale); // upright, it opens on the market
        }

        public override void SetPortrait(bool p)
        {
            if (p && !portrait && stallId != null) page = Page.Stall; // turned upright while in a stall: stay there
            portrait = p;
            PlaceDeal();
            LayPage();
        }

        public override void Refresh()
        {
            var st = game.State;
            bool open = TradingPost.Open(st);
            Ui.Show(closed, !open);
            Ui.Show(body, open);
            scene.Tick(open, portrait);
            if (!open) return;
            if (stallId == null || game.Stall(stallId) == null) PickStall(game.Stalls.Count > 0 ? game.Stalls[0].SkillId : null);
            if (stallId == null) return;
            Ui.SetText(coins, Format.Whole(st.Coins));
            if (clock.Due(1f))
            {
                string left = Format.Duration(Math.Ceiling(game.TradeRestockIn().TotalSeconds));
                Ui.SetText(restock, left);
                Ui.SetText(restockLine, "New stock in " + left);
                LightLanterns();
            }
            if (InMarket) { RefreshMarket(); return; }
            KeepPick();
            // Structure: the stall, its stock, every rank (the signs' tags), which of its goods you have or keep locked, the room.
            var s = new Stamp().Add(stallId).Add(game.TradeWindow()).Add(portrait).Add(slim).Add((long)goodsWidth);
            foreach (var sl in game.Stalls) s = s.Add(TradingPost.RankOf(game.Content, st, sl.SkillId));
            foreach (var g in game.Stall(stallId).Goods) s = s.Add(st.Bank.Count(g.ItemId) > 0).Add(st.LockedItems.Contains(g.ItemId));
            if (s.Changed(ref stamp)) { MarkSigns(); FillStall(); }
            RefreshStall();
            RefreshBooth();
            RefreshDeal();
        }

        // ---------------- The signs ----------------

        /// <summary>A sign per stall, hung from a beam: the skill, and in a gold tag what the stall pays you over the shop. On
        /// narrower screens only the picked one is named (<see cref="NamesWidth"/>); upright there are none.</summary>
        VisualElement BuildSigns()
        {
            var box = Ui.Div("trade-signs");
            box.Add(Ui.Div("trade-beam"));
            signScroll = new Carousel("trade-sign-scroll");
            signScroll.SetHorizontal(true);
            foreach (var sl in game.Stalls)
            {
                var sk = game.Content.Skill(sl.SkillId);
                var id = sl.SkillId;
                var sign = new Sign { SkillId = id, Root = Ui.Div("trade-sign") };
                var chains = Ui.Div("trade-sign-chains");
                chains.Add(Ui.Div("trade-sign-chain"));
                chains.Add(Ui.Div("trade-sign-chain"));
                sign.Root.Add(chains);
                var board = Ui.Div("trade-sign-board");
                board.Add(Art.Sprite(Art.Skill(id), 0, sk.Name, "trade-sign-icon"));
                board.Add(Ui.Text(sk.Name, "trade-sign-name"));
                sign.Root.Add(board);
                sign.Tag = Banner.Tag("", "small", "trade-sign-tag");
                sign.Root.Add(sign.Tag);
                HoverCard.Hint(sign.Root, sk.Name + " stall");
                Ui.OnClick(sign.Root, e =>
                {
                    if (stallId == id) return;
                    UiSound.OnPress(UiSounds.Tab);
                    PickStall(id);
                });
                // Where only the picked sign is named it grows (its name shows): once it's laid out, bring it into view.
                sign.Root.RegisterCallback<GeometryChangedEvent>(e => { if (stallId == id) signScroll.ScrollIntoView(sign.Root); });
                signs.Add(sign);
                signScroll.Add(sign.Root);
            }
            Ui.MarkEnds(signScroll.Content);
            box.Add(signScroll);
            return box;
        }

        void MarkSigns()
        {
            foreach (var s in signs)
            {
                s.Root.EnableInClassList("selected", s.SkillId == stallId);
                ShowRate(s.Tag, s.SkillId);
            }
        }

        /// <summary>"+25%": what a stall pays you over the shop, if it does.</summary>
        void ShowRate(Label tag, string skillId)
        {
            double b = TradingPost.SellBonus(game.Content, game.State, skillId);
            Ui.SetText(tag, "+" + Format.Percent(b));
            Ui.Show(tag, b > 0);
        }

        // ---------------- The pick ----------------

        void PickStall(string id)
        {
            stallId = id;
            pick = null;
            selling = false;
            confirmUntil = -1;
            goods.ScrollToStart();
            stamp = -1;
        }

        /// <summary>Moves the pick on by itself once it's gone: after your last of an item, your next one; after a restock (or with none of
        /// your items left), the first good that's still in stock.</summary>
        void KeepPick()
        {
            if (pick != null && (selling ? game.State.Bank.Count(pick) > 0 : game.TradeOnOffer(pick))) return;
            string next = null;
            if (selling && pick != null)
            {
                // The one after it on the shelf, or the last one before it.
                bool past = false;
                foreach (var g in game.Stall(stallId).Goods)
                {
                    if (g.ItemId == pick) { past = true; continue; }
                    if (game.State.Bank.Count(g.ItemId) <= 0) continue;
                    next = g.ItemId;
                    if (past) break;
                }
            }
            bool sell = next != null;
            if (next == null)
                foreach (var g in game.TradeOffer(stallId))
                    if (next == null || game.TradeStockLeft(next) <= 0 && game.TradeStockLeft(g.ItemId) > 0) next = g.ItemId;
            if (pick != null) pickMoved = Time.unscaledTime;
            PickGood(next, sell);
        }

        void PickGood(string id, bool sell)
        {
            if (id != null && id == pick && sell == selling) return;
            pick = id;
            selling = sell;
            MarkPick();
            ShowDeal();
        }
    }
}
