using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    // The cabinet: a crown with a horned skull, shelves of goods between two bone posts (Boons and Protection, Relics, then what he
    // took from you behind bars, on as many shelves as it needs), and a base that says where souls come from and buys them
    // back. The shelves share the height; those that don't fit scroll. Upright it holds lines instead (.Lines.cs). The furniture is art (Tools/ArtGen hall_pieces.py, hall.uss).
    public sealed partial class ReaperHallPanel
    {
        /// <summary>One thing on a shelf: an offer of his, or (<see cref="Offer"/> null) something of yours in his Keep.</summary>
        sealed class Good
        {
            public string Id, Name, Effect, Kicker;
            public long Price;
            public HallOffer Offer;
            public Texture2D Picture;
            public VisualElement Root;
            /// <summary>The tag's small count ("64 left", "1 / 3"; null once it's yours), or a line's words for what you hold.</summary>
            public Label Count;
            /// <summary>Nothing left to buy (<see cref="ReaperHallPanel.Yours"/>).</summary>
            public bool Yours;
        }

        VisualElement cabinet, shelfRows;
        Carousel shelves;
        Label hold, earned, ledgerText;
        Button sell100, sellAll;
        readonly List<Good> goods = new List<Good>();

        void BuildCabinet()
        {
            cabinet = Ui.Div("hall-cabinet");
            cabinet.Add(Deco("hall-crown"));
            cabinet.Add(Deco("hall-candles", "left"));
            cabinet.Add(Deco("hall-candles", "right"));
            var inside = Ui.Div("hall-inside");
            inside.Add(Deco("hall-inside-shade"));
            inside.Add(Deco("hall-web", "left"));
            inside.Add(Deco("hall-web", "right"));
            shelves = new Carousel("hall-shelves");
            shelfRows = Ui.Div("hall-shelf-rows");
            shelves.Add(shelfRows);
            inside.Add(shelves);
            inside.Add(Deco("hall-post", "left"));
            inside.Add(Deco("hall-post", "right"));
            cabinet.Add(inside);
            cabinet.Add(MakeBase());
            cabinet.Add(Deco("hall-crest"));
            Root.Add(cabinet);
        }

        /// <summary>The cabinet's foot. Wide: souls a kill, all you ever earned, and what he pays for them. Upright: the souls you
        /// hold (the head has no room) and his price; the rest is under the last shelf (<see cref="Ledger"/>).</summary>
        VisualElement MakeBase()
        {
            var foot = Ui.Div("hall-base");
            var have = Ui.Div("row", "hall-hold");
            have.Add(Art.Sprite(Art.Load("Hall", "soul"), 0, "Souls", "hall-hold-icon"));
            hold = Ui.Text("", "hall-souls-num");
            have.Add(hold);
            foot.Add(HoverCard.Hint(have, SoulsHint));
            foot.Add(HoverCard.Hint(Fact("SOULS A KILL", Kills(), "kills"), SoulsHint));
            foot.Add(Deco("hall-gem", "hall-base-gem"));
            earned = Ui.Text("", "hall-fact-value");
            foot.Add(Fact("EARNED SO FAR", earned, "earned"));
            foot.Add(Deco("hall-gem", "hall-base-gem", "earned"));
            foot.Add(Fact("TRADE BACK", Ui.Text("1 soul = " + GameRules.HallSoulSellCoins + " coins", "hall-fact-value"), "back"));
            var sells = Ui.Div("row", "hall-sells");
            sell100 = Ui.Btn("Sell 100", () => Sell(100), "btn-danger", "btn-small");
            sellAll = Ui.Btn("Sell all", () => Sell(game.State.Hall.Souls), "btn-danger", "btn-small");
            sells.Add(sell100);
            sells.Add(sellAll);
            foot.Add(sells);
            return foot;
        }

        static VisualElement Fact(string caps, VisualElement value, string kind)
        {
            var f = Ui.Div("hall-fact", kind);
            f.Add(Ui.Text(caps, "hall-fact-label"));
            f.Add(value);
            return f;
        }

        /// <summary>What a few monsters send, weakest first (tiers come from the content).</summary>
        VisualElement Kills()
        {
            var row = Ui.Div("row", "hall-kills");
            foreach (var id in new[] { "goblin", "wraith", "rift_stalker" })
            {
                var m = game.Content.Monster(id);
                if (m == null) continue;
                var k = Ui.Div("row", "hall-kill");
                k.Add(HoverCard.Attach(Art.Sprite(Art.Monster(id), 0, m.Name, "hall-kill-icon"), WikiKind.Monster, id));
                k.Add(Ui.Text(m.Name, "hall-kill-name"));
                k.Add(Ui.Text(ReaperHall.SoulsFor(m).ToString(), "hall-kill-num"));
                row.Add(k);
            }
            Ui.MarkEnds(row);
            return row;
        }

        /// <summary>Upright pages: where souls come from, under the last shelf.</summary>
        VisualElement Ledger()
        {
            var box = Ui.Div("hall-ledger");
            ledgerText = Ui.Text("", "hall-ledger-text");
            box.Add(ledgerText);
            box.Add(Kills());
            return box;
        }

        // ---------------- Shelves ----------------

        /// <summary>A shelf's least height: with one-line tags, and with two-line ones (narrow pages).</summary>
        const float ShelfLow = 156f, ShelfLowNarrow = 168f;
        /// <summary>Upright: what a press of the chevron scrolls, two lines.</summary>
        const float LineStep = 164f;
        /// <summary>Under this a shelf's art is 64 px, not 96.</summary>
        const float ShelfLargeArt = 196f;
        /// <summary>A thing in his Keep: three bars apart, or two on a narrow page, so it stands between bars (54 px a bar).</summary>
        const float KeepPitch = 162f, KeepPitchNarrow = 108f;

        float shelfHigh = 200f, shelfWide = -1f;
        int keepPerShelf = 5;
        bool slim;

        /// <summary>As many whole shelves as fit share the height, up to all three.</summary>
        void FitShelves()
        {
            float w = shelves.layout.width, h = shelves.layout.height;
            if (!(w > 0) || !(h > 0)) return;
            float high = LineStep;
            if (!portrait) high = Mathf.Floor(h / Mathf.Clamp((int)(h / (slim ? ShelfLowNarrow : ShelfLow)), 1, 3));
            shelfWide = w;
            keepPerShelf = Mathf.Max(1, (int)(KeepRoom / Pitch));
            if (high == shelfHigh) return;
            shelfHigh = high;
            shelves.Step = high;
        }

        float Pitch { get { return slim ? KeepPitchNarrow : KeepPitch; } }

        /// <summary>A shelf's width between the posts, less the Keep's first half bar.</summary>
        float KeepRoom { get { return shelfWide - (slim ? 54f : 81f); } }

        /// <summary>What stands on the shelves, and how: never what only changes a text or a button.</summary>
        Stamp GoodsStamp()
        {
            var st = game.State;
            var s = new Stamp().Add(portrait).Add(slim).Add(shelfHigh).Add(shelfWide);
            foreach (var o in ReaperHall.Offers) s = s.Add(Yours(o));
            foreach (var kv in st.Reaper.Keep) if (kv.Value > 0) s = s.Add((long)kv.Key.GetHashCode());
            return s;
        }

        /// <summary>A relic bought, or as much of a boon or ward as he lets you hold.</summary>
        bool Yours(HallOffer o)
        {
            if (o == null) return false;
            var h = game.State.Hall;
            return o.Group == HallGroup.Relic ? ReaperHall.Owns(game.State, o.Id)
                : (o.Id == ReaperHall.Ward && h.Ward) || (o.Id == ReaperHall.Borrowed && h.Borrowed >= GameRules.HallBorrowedMax);
        }

        void Stock()
        {
            goods.Clear();
            shelfRows.Clear();
            var kept = new List<Good>();
            foreach (var kv in game.State.Reaper.Keep) if (kv.Value > 0) kept.Add(Kept(kv.Key));
            kept.Sort((a, b) => string.CompareOrdinal(a.Id, b.Id));
            if (portrait) StockLines(kept); else StockShelves(kept);
            shelfRows.Add(Ledger());

            // The same pick as before; when he no longer has it, the first thing.
            var on = picked == null ? null : goods.Find(g => g.Id == picked.Id && (g.Offer == null) == (picked.Offer == null));
            if (on == null) CloseDetail();
            picked = on ?? goods[0];
            cardStamp = -1;
        }

        void StockShelves(List<Good> kept)
        {
            shelves.EnableInClassList("small-art", slim || shelfHigh < ShelfLargeArt);
            var boons = Shelf();
            boons.Add(Bay("BOONS", 3f, Offers(HallGroup.Boon)));
            boons.Add(Deco("hall-post", "between"));
            boons.Add(Bay("PROTECTION", slim ? 1.2f : 1.1f, Offers(HallGroup.Protection))); // room for its label
            var relics = Shelf();
            relics.Add(Deco("hall-claws"));
            relics.Add(Bay("RELICS", 1f, Offers(HallGroup.Relic)));
            for (int i = 0; i == 0 || i < kept.Count; i += keepPerShelf)
                Cage(kept.GetRange(i, Math.Min(keepPerShelf, kept.Count - i)), i == 0);
        }

        /// <summary>An empty shelf: its board and the shade under it.</summary>
        VisualElement Shelf()
        {
            var row = Ui.Div("hall-shelf");
            row.style.height = shelfHigh;
            row.Add(Deco("hall-board-shade"));
            row.Add(Deco("hall-board"));
            shelfRows.Add(row);
            return row;
        }

        VisualElement Bay(string caps, float share, List<Good> list)
        {
            var bay = Ui.Div("hall-bay");
            bay.style.flexGrow = share;
            var line = Ui.Div("hall-goods");
            foreach (var g in list) line.Add(MakeGood(g));
            bay.Add(line);
            if (caps == null) return bay;
            var label = Deco("hall-bay-label");
            label.Add(Ui.Div("hall-gem"));
            label.Add(Ui.Text(caps, "hall-bay-title"));
            Ui.NoPicking(label);
            bay.Add(label);
            return bay;
        }

        /// <summary>A shelf of his Keep, behind bars: what he took, then a lock and the bones of those who never paid, where there's room.</summary>
        void Cage(List<Good> kept, bool first)
        {
            var row = Shelf();
            row.AddToClassList("keep");
            row.Add(Deco("hall-rail"));
            float room = KeepRoom - kept.Count * Pitch;
            bool half = room > KeepRoom / 2f + 40f; // nothing in the middle of the shelf: the lock hangs there
            if (half) row.Add(Deco("hall-bones"));
            row.Add(Bay(first ? "HIS KEEP" : null, 1f, kept));
            if (kept.Count == 0) row.Add(Ui.Text("He holds nothing of yours.", "hall-empty"));
            var bars = Deco("hall-cage");
            bars.Add(Deco("hall-bars"));
            if (half || room > 64f) bars.Add(Deco("hall-lock", half ? "middle" : "side"));
            row.Add(bars);
        }

        static List<Good> Offers(HallGroup group)
        {
            var list = new List<Good>();
            foreach (var o in ReaperHall.Offers)
                if (o.Group == group)
                    list.Add(new Good { Id = o.Id, Name = o.Name, Effect = o.Effect, Price = o.Price, Offer = o, Picture = Art.Load("Hall", o.Id), Kicker = group.ToString().ToUpperInvariant() });
            return list;
        }

        Good Kept(string id)
        {
            var it = game.Content.Item(id);
            return new Good
            {
                Id = id, Name = game.Content.ItemName(id), Price = ReaperHall.SoulToll(it), Picture = Art.Item(id), Kicker = "HIS KEEP",
                Effect = "He took it when you fell. Or " + Format.Whole(Reaper.Toll(it)) + " coins on the Combat panel.",
            };
        }

        /// <summary>A thing on its shelf, over a toe tag that says what it costs in souls, or that it's yours.</summary>
        VisualElement MakeGood(Good g)
        {
            goods.Add(g);
            var root = g.Root = Ui.Div("hall-good");
            g.Yours = Yours(g.Offer);
            root.EnableInClassList("own", g.Yours);
            root.Add(Deco("hall-glow"));
            var art = Ui.Div("hall-art");
            Picture(art, g);
            root.Add(art);
            g.Count = g.Yours ? null : Ui.Text("", "hall-tag-count");
            root.Add(Tag(g.Name, g.Yours ? Held(g.Offer) : Format.Compact(g.Price), g.Yours, g.Count));
            Ui.OnClick(root, e => { picked = g; cardStamp = -1; });
            return root;
        }

        /// <summary>A toe tag on its nail: a name over a soul and the price, or over a tick once it's yours.</summary>
        static VisualElement Tag(string name, string price, bool yours, Label count = null)
        {
            var tag = Ui.Div("hall-tag");
            tag.Add(Deco("hall-nail"));
            tag.Add(Ui.Text(name, "hall-tag-name"));
            var line = Ui.Div("hall-tag-line");
            line.Add(yours ? Art.Sprite(Art.Load("Ui", "icon_success"), 0, "", "hall-tag-tick") : Art.Sprite(Art.Load("Hall", "soul"), 0, "Souls", "hall-tag-soul"));
            line.Add(Ui.Text(price, "hall-tag-price"));
            if (count != null) line.Add(count);
            tag.Add(line);
            return tag;
        }

        /// <summary>What a thing that's yours says: relics are owned for good, the rest is used up.</summary>
        static string Held(HallOffer o) { return o.Group == HallGroup.Relic ? "Owned" : "Held"; }

        /// <summary>A thing's art with its shadow behind it, on a shelf or on the counter; hovering says what it is.</summary>
        static void Picture(VisualElement into, Good g)
        {
            var shade = Art.Sprite(g.Picture, 0, "", "hall-icon", "shade");
            shade.pickingMode = PickingMode.Ignore;
            var icon = Art.Sprite(g.Picture, 0, g.Name, "hall-icon");
            if (g.Offer == null || g.Id == ReaperHall.Scythe) HoverCard.Attach(icon, WikiKind.Item, g.Offer == null ? g.Id : g.Offer.Gives);
            else if (g.Id == ReaperHall.Shade) HoverCard.Attach(icon, WikiKind.Pet, g.Offer.Gives);
            else HoverCard.Hint(icon, g.Effect);
            into.Add(Art.Standing(g.Picture, shade, icon));
        }

        /// <summary>Every number and button, in place.</summary>
        void RefreshCabinet()
        {
            var st = game.State;
            long have = st.Hall.Souls;
            Ui.SetText(hold, Format.Whole(have));
            string all = Format.Whole(st.Stats.Get(Stat.SoulsEarned));
            Ui.SetText(earned, all);
            Ui.SetText(ledgerText, SoulsHint + " Earned so far: " + all + ".");
            sell100.SetEnabled(have >= 100);
            sellAll.SetEnabled(have > 0);
            foreach (var g in goods)
            {
                g.Root.EnableInClassList("can", !g.Yours && have >= g.Price);
                g.Root.EnableInClassList("off", !g.Yours && have < g.Price);
                if (g.Count == null) continue;
                string has = portrait && g.Offer != null ? State(g.Offer) ?? "" : Count(g);
                Ui.SetText(g.Count, has);
                if (portrait) Ui.Show(g.Count, has != "");
            }
        }

        /// <summary>What you hold of a boon or ward, or null: the card's line, and upright the thing's.</summary>
        string State(HallOffer o)
        {
            var h = game.State.Hall;
            switch (o.Id)
            {
                case ReaperHall.Mark:
                    if (h.MarkKills <= 0) return null;
                    var m = game.Content.Monster(h.MarkMonster);
                    return "Marked: " + (m != null ? m.Name : h.MarkMonster) + " · " + h.MarkKills + " kills left";
                case ReaperHall.Hunger:
                    return h.HungerSeconds > 0 ? Format.Duration(Math.Ceiling(h.HungerSeconds)) + " of fighting left" : null;
                case ReaperHall.Borrowed:
                    return h.Borrowed > 0 ? "Held: " + h.Borrowed + " / " + GameRules.HallBorrowedMax : null;
                case ReaperHall.Ward:
                    return h.Ward ? "Held: your next death takes nothing" : null;
                default:
                    return null;
            }
        }

        /// <summary>The same in a tag's few words ("" = nothing).</summary>
        string Count(Good g)
        {
            var st = game.State;
            var h = st.Hall;
            if (g.Offer == null)
            {
                long n;
                return st.Reaper.Keep.TryGetValue(g.Id, out n) && n > 1 ? "×" + n : "";
            }
            if (g.Id == ReaperHall.Mark) return h.MarkKills > 0 ? h.MarkKills + " left" : "";
            if (g.Id == ReaperHall.Hunger) return h.HungerSeconds > 0 ? Format.Minutes((int)Math.Ceiling(h.HungerSeconds / 60)) + " left" : "";
            return g.Id == ReaperHall.Borrowed && h.Borrowed > 0 ? h.Borrowed + " / " + GameRules.HallBorrowedMax : "";
        }
    }
}
