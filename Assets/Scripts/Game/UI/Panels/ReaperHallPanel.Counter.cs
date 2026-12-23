using System;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    // The counter: the picked thing lies on it by the Reaper, and its card is the counter's front (upright phones: under the
    // cabinet). Where everything goes follows his room (living_crypt.py) at this page size, lit or not.
    public sealed partial class ReaperHallPanel
    {
        VisualElement card, cardBody, stand, still, stillPic, pickWrap;
        Good picked;
        long cardStamp = -1;
        Label pickState, pickAfterCaps, pickAfter;
        VisualElement pickAfterCell;
        Bar pickBar;
        Button pickBuy;

        void BuildCounter()
        {
            still = Deco("hall-still");
            stillPic = Deco("hall-still-pic");
            still.Add(stillPic);
            Root.Add(still);
            card = Banner.Card("hall-card");
            cardBody = Ui.Div("hall-card-body");
            card.Add(cardBody);
            Root.Add(card);
            stand = Ui.Div("hall-stand");
            Root.Add(stand);
        }

        /// <summary>What decides which lines the card has (their texts change in place).</summary>
        Stamp CardStamp()
        {
            var h = game.State.Hall;
            var o = picked.Offer;
            return new Stamp().Add(portrait).Add((long)picked.Id.GetHashCode()).Add(o == null).Add(Yours(o)).Add(o != null && State(o) != null)
                .Add(o != null && o.Id == ReaperHall.Mark && h.MarkKills > 0 ? (h.MarkMonster ?? "").GetHashCode() : 0L);
        }

        /// <summary>Puts a thing on the counter and fills its card: kicker, name, what it does; what you hold of it, or how far off a
        /// relic is; the price and what's left; then his words and the ribbon, or a tag when it's yours.</summary>
        void ShowPick(Good g)
        {
            foreach (var x in goods) x.Root.EnableInClassList("selected", x == g);
            stand.Clear();
            stand.Add(Deco("hall-glow"));
            Picture(stand, g);

            cardBody.Clear();
            pickState = pickAfterCaps = pickAfter = null;
            pickAfterCell = pickWrap = null;
            pickBar = null;
            pickBuy = null;
            bool yours = Yours(g.Offer);
            Label _;
            if (!portrait) cardBody.Add(Banner.Kicker(g.Kicker, out _, "hall-card-kicker"));
            cardBody.Add(Ui.Text(g.Name, "hall-card-name"));
            cardBody.Add(Ui.Text(g.Effect, "hall-card-text"));
            var has = Has(g, yours);
            if (has != null)
            {
                if (!portrait) cardBody.Add(Banner.Rule("hall-card-rule"));
                cardBody.Add(has);
            }
            if (!yours)
            {
                if (!portrait) cardBody.Add(Banner.Rule("hall-card-rule"));
                var pair = Ui.Div("hall-pair");
                Label caps, num;
                pair.Add(Cell("PRICE", out caps, out num, "first"));
                Ui.SetText(num, Format.Whole(g.Price));
                pickAfterCell = Cell("", out pickAfterCaps, out pickAfter);
                pair.Add(pickAfterCell);
                cardBody.Add(pair);
            }
            cardBody.Add(Ui.Div("hall-card-spacer")); // pushes the ribbon to the card's foot
            if (!portrait || has == null) cardBody.Add(Ui.Text(Says, "hall-quote", "hall-card-quote"));
            if (yours)
            {
                cardBody.Add(Banner.Tag(g.Offer.Group == HallGroup.Relic ? "OWNED" : "HELD", "hall-card-done"));
                return;
            }
            var id = g.Id;
            if (g.Offer == null) pickBuy = Ui.Btn("BUY BACK", () => BuyBack(id));
            else pickBuy = Ui.Btn(id == ReaperHall.Mark ? "MARK" : "BUY", () => Buy(id));
            pickWrap = Banner.Ribbon(pickBuy, "hall-card-buy");
            cardBody.Add(pickWrap);
        }

        /// <summary>The marked monster, the time or charges held, or a bar towards a relic; null when there is nothing to say.</summary>
        VisualElement Has(Good g, bool yours)
        {
            var o = g.Offer;
            if (o == null || (yours && o.Group == HallGroup.Relic)) return null;
            pickState = Ui.Text("", "hall-has-state");
            if (o.Group == HallGroup.Relic)
            {
                var far = Ui.Div("hall-far");
                pickBar = new Bar("hall-far-bar");
                far.Add(pickBar);
                far.Add(pickState);
                return far;
            }
            if (State(o) == null) { pickState = null; return null; }
            if (portrait || o.Id != ReaperHall.Mark) return pickState;
            var m = game.Content.Monster(game.State.Hall.MarkMonster);
            if (m == null) return pickState;
            var row = Ui.Div("row", "hall-has");
            row.Add(Banner.Well(HoverCard.Attach(Art.Sprite(Art.Monster(m.Id), 0, m.Name), WikiKind.Monster, m.Id), "hall-has-well"));
            var col = Ui.Div();
            col.Add(Ui.Text(m.Name, "hall-has-name"));
            col.Add(pickState);
            row.Add(col);
            return row;
        }

        static VisualElement Cell(string text, out Label caps, out Label num, params string[] classes)
        {
            var c = Ui.Div(classes);
            c.AddToClassList("hall-pair-cell");
            caps = Ui.Text(text, "hall-pair-label");
            num = Ui.Text("", "hall-pair-num");
            c.Add(caps);
            c.Add(num);
            return c;
        }

        /// <summary>The card's numbers and its ribbon: ready, or grey with what's missing on hover.</summary>
        void RefreshPick()
        {
            var h = game.State.Hall;
            var o = picked.Offer;
            bool can = h.Souls >= picked.Price;
            string need = Format.Whole(picked.Price - h.Souls);
            if (pickBar != null)
            {
                pickBar.Set(Math.Min(1, (double)h.Souls / picked.Price));
                Ui.SetText(pickState, can ? "You have enough" : need + " souls to go");
            }
            else if (pickState != null)
                Ui.SetText(pickState, o.Id == ReaperHall.Mark && !portrait ? "marked, " + h.MarkKills + " kills left" : State(o) ?? "");
            if (pickBuy == null) return;
            Ui.SetText(pickAfterCaps, can ? "LEFT AFTER" : "YOU HAVE");
            Ui.SetText(pickAfter, Format.Whole(can ? h.Souls - picked.Price : h.Souls));
            pickAfterCell.EnableInClassList("short", !can);
            pickBuy.SetEnabled(can);
            pickBuy.EnableInClassList("btn-primary", can);
            pickBuy.EnableInClassList("btn-secondary", !can);
            pickWrap.EnableInClassList("off", !can);
            HoverCard.Hint(pickWrap, can ? null : "Needs " + need + " more souls"); // on the ribbon: a disabled button gets no pointer events
        }

        // ---------------- Where the counter is ----------------
        // The page is laid out round his room: it covers the page (hung from the top right; upright, from the top), the card stands in
        // front of the counter and the thing on it. Spots of the scenes, in scene px (living_crypt.py's Lay; a core test compares).

        /// <summary>Wide: the scene, the card's left and right, the counter's front edge (the card's top), and where a thing lies
        /// (from the card's left to its middle, and its foot over that edge).</summary>
        const float SceneW = 650f, SceneH = 290f, CardL = 504f, CardR = 641f, Lip = 126f, SpotX = 16.5f, SpotY = 8f;
        /// <summary>Upright: the scene, the counter's edge, the thing's middle and foot, and where the cabinet ends (over his hood).</summary>
        const float TallW = 160f, TallH = 287f, TallLip = 222f, TallSpotX = 27f, TallSpotY = 6f, TallHood = 147f;
        /// <summary>The page's margins inside the content area (.content, skills.uss and portrait.uss): the room covers them too.</summary>
        const float MarginX = 24f, MarginTop = 20f, TallMarginX = 10f, TallMarginTop = 12f;
        /// <summary>The card: its width, the least height it needs, and what stays free under it.</summary>
        const float CardLeast = 340f, CardMost = 440f, CardLow = 372f, CardFoot = 30f, TallCardLow = 160f, TallCardFoot = 8f;
        /// <summary>A thing on the counter: its size (.hall-stand), and the least height between cabinet and card for it.</summary>
        const float Thing = 96f, TallThing = 80f, StandRoom = 88f;
        /// <summary>Under this page width the shelves' words are packed closer (.slim).</summary>
        const float SlimWidth = 1102f;

        Vector2 placedFor;
        bool placedTall, placedLit, placed, standFits;
        Rect room;

        /// <summary>Per frame: everything is put again only when the page's size or the room changed.</summary>
        void Place()
        {
            float w = Root.layout.width, h = Root.layout.height;
            if (!(w > 0) || !(h > 0)) return;
            bool lit = scene.Lit;
            if (!placed || placedFor.x != w || placedFor.y != h || placedTall != portrait || placedLit != lit)
            {
                placed = true;
                placedFor = new Vector2(w, h);
                placedTall = portrait;
                placedLit = lit;
                slim = !portrait && w < SlimWidth;
                Root.EnableInClassList("slim", slim);
                if (portrait) PlaceTall(w, h); else PlaceWide(w, h);
                Ui.Show(stand, standFits);
                Ui.Show(still, !lit && standFits);
            }
            scene.Hang(new Rect(room.x + (portrait ? TallMarginX : MarginX), room.y + (portrait ? TallMarginTop : MarginTop), room.width, room.height));
        }

        void PlaceWide(float w, float h)
        {
            float k = Mathf.Max((w + 2 * MarginX) / SceneW, (h + MarginTop) / SceneH);
            room = new Rect(w + MarginX - SceneW * k, -MarginTop, SceneW * k, SceneH * k);
            float top = Raise(Lip * k, h, h - CardFoot - CardLow);
            float wide = Mathf.Clamp((CardR - CardL) * k, CardLeast, CardMost), left = Mathf.Min(room.x + CardL * k, room.x + CardR * k - wide);
            Put(card, left, top, wide, h - CardFoot - top);
            float head = h < 780f ? 80f : 88f;
            Put(cabinet, 9f, head, left - 38f, h - 24f - head);
            float q = Mathf.Max(k, wide / (CardR - CardL)); // the still picture is as wide as the card
            Put(stand, left + SpotX * q - Thing / 2f, top - SpotY * k - Thing, Thing, Thing);
            Put(still, left, 62f, wide, top - 61f);
            Put(stillPic, 0f, top - 61f - Lip * q, (CardR - CardL) * q, Lip * q);
            standFits = true;
        }

        void PlaceTall(float w, float h)
        {
            float k = Mathf.Max((w + 2 * TallMarginX) / TallW, (h + TallMarginTop) / TallH);
            room = new Rect((w - TallW * k) / 2f, -TallMarginTop, TallW * k, TallH * k);
            float top = Raise(TallLip * k, h, h - TallCardFoot - TallCardLow);
            Put(card, 0f, top, w, h - TallCardFoot - top);
            // The cabinet ends over his hood, but shows a whole shelf first; on a short screen it hides the counter.
            const float head = 54f, least = 230f;
            float foot = Mathf.Max(room.y + TallHood * k, Mathf.Min(head + least, top - 2f));
            Put(cabinet, 0f, head, w, foot - head);
            standFits = top - foot >= StandRoom;
            Put(stand, room.x + TallSpotX * k - TallThing / 2f, top - TallSpotY * k - TallThing, TallThing, TallThing);
            Put(still, 0f, foot + 6f, w, top - foot - 5f);
            Put(stillPic, room.x, top - foot - 5f - TallLip * k, TallW * k, TallLip * k);
        }

        /// <summary>The card's top: the counter's edge, <paramref name="lip"/> down the room. Too low for the card, and the whole room
        /// moves up (as far as it still reaches the page's foot).</summary>
        float Raise(float lip, float h, float most)
        {
            float up = Mathf.Min(0f, Mathf.Max(most - (room.y + lip), h - room.yMax));
            room.y += up;
            return Mathf.Round(room.y + lip);
        }

        static void Put(VisualElement e, float x, float y, float w, float h)
        {
            e.style.left = Mathf.Round(x);
            e.style.top = Mathf.Round(y);
            e.style.width = Mathf.Round(w);
            e.style.height = Mathf.Round(h);
        }
    }
}
