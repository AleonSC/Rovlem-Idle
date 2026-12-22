using System;
using System.Collections.Generic;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The Reaper's Hall (ReaperHall.cs): his souls store, opened by Beyond the Tear. Left, the Reaper: how souls come
    /// in and selling them back. Right, two columns: Boons and Protection (with his Keep, bought back in souls), and
    /// Relics. Mark for Death opens a picker (<see cref="OpenMarkPicker"/>). mockups/reaper-store. With living light
    /// backdrops on, his hall shows behind it all (<see cref="PageScene"/>).
    /// </summary>
    public sealed class ReaperHallPanel : Panel
    {
        readonly Game game;
        readonly Toasts toasts;
        readonly Label souls, earned;
        readonly VisualElement closed, body, boonCol, protectCol, relicCol;
        readonly Button sell100, sellAll;
        readonly PageScene scene;
        bool portrait;
        bool dirty = true;
        long stamp = -1, soulsStamp = -1;
        /// <summary>Buttons that need souls: enabled while you have enough.</summary>
        readonly List<KeyValuePair<long, Button>> priced = new List<KeyValuePair<long, Button>>();
        readonly List<KeyValuePair<long, Bar>> progress = new List<KeyValuePair<long, Bar>>();

        public ReaperHallPanel(Game game, Toasts toasts) : base("panel", "hall-panel")
        {
            this.game = game;
            this.toasts = toasts;
            scene = new PageScene(Root, "reaperhall", false);
            VisualElement left, right, col;
            Root.Add(Banner.Head(Art.Sprite(Art.Character("reaper"), 0, "The Reaper"), "The Reaper's Hall", out left, out right, out col));
            var counter = Banner.Card("hall-souls");
            counter.Add(Art.Sprite(Art.Load("Hall", "soul"), 0, "Souls", "hall-souls-icon"));
            souls = Ui.Text("", "hall-souls-num");
            counter.Add(souls);
            counter.Add(Ui.Text("souls", "dim", "small"));
            HoverCard.Hint(counter, "Souls: every kill sends the Reaper one per armour tier of the monster.");
            left.Add(counter);
            col.Add(Ui.Text("Past the tear in the sky. He trades in souls, not coins.", "dim"));

            closed = Ui.Text("The Hall opens once you finish the quest Beyond the Tear.", "hint");
            Root.Add(closed);

            body = Ui.Div("hall-body");
            var keeper = Banner.Card("hall-keeper");
            keeper.Add(Banner.Portrait(Art.Sprite(Art.Character("reaper"), Art.Px3, "The Reaper", "hall-reaper"), "THE REAPER", "hall-portrait"));
            keeper.Add(Ui.Text("\"Souls, please. Coins are for the living.\"", "hall-quote"));
            keeper.Add(Banner.Rule());
            keeper.Add(Banner.Section("Souls", "where they come from"));
            keeper.Add(Ui.Text("Every kill sends one soul per armour tier of the monster: " + Example(game, "goblin", "a ") + ", "
                + Example(game, "wraith", "a ") + ", " + Example(game, "rift_stalker", "a ") + ".", "hall-text"));
            earned = Ui.Text("", "hall-earned");
            keeper.Add(earned);
            keeper.Add(Ui.Div("hall-fill"));
            keeper.Add(Banner.Section("Trade back", null));
            keeper.Add(Ui.Text("1 soul = " + GameRules.HallSoulSellCoins + " coins. A poor rate: he'd rather keep them.", "dim", "small"));
            var sells = Ui.Div("row", "hall-sells");
            sell100 = Ui.Btn("Sell 100", () => Sell(100), "btn-danger", "btn-small");
            sellAll = Ui.Btn("Sell all", () => Sell(game.State.Hall.Souls), "btn-danger", "btn-small");
            sells.Add(sell100);
            sells.Add(sellAll);
            keeper.Add(sells);
            body.Add(keeper);
            scene.Frost(keeper);

            var cols = Ui.Div("hall-cols");
            var stack = Ui.Div("hall-stack");
            boonCol = Column(stack, "Boons", "used up as you fight");
            protectCol = Column(stack, "Protection", "for when you come back to him");
            cols.Add(stack);
            var relics = Ui.Div("hall-stack");
            relicCol = Column(relics, "Relics", "one of each, for good");
            cols.Add(relics);
            Ui.MarkEnds(cols);
            var scroll = new Carousel("panel-scroll", "hall-scroll");
            scroll.Add(cols);
            body.Add(scroll);
            Root.Add(body);

            game.HallChanged += OnChanged;
            game.ReaperChanged += OnChanged;
        }

        /// <summary>"a Goblin 1": a monster's name and the souls it sends, from the content (tiers change).</summary>
        static string Example(Game game, string monsterId, string article)
        {
            var m = game.Content.Monster(monsterId);
            return m == null ? "" : article + m.Name + " " + ReaperHall.SoulsFor(m);
        }

        public override void Unbind() { game.HallChanged -= OnChanged; game.ReaperChanged -= OnChanged; }

        void OnChanged() { dirty = true; }

        public override void OnShow() { dirty = true; }

        public override void SetPortrait(bool p) { portrait = p; }

        /// <summary>A column: a dim banner card with a ◆ GOLD CAPS head, a dim note, then rows (returned).</summary>
        VisualElement Column(VisualElement into, string title, string note)
        {
            var c = Banner.DimCard("shop-col", "hall-col");
            var head = Ui.Div("shop-col-head");
            head.Add(Ui.Div("shop-col-diamond"));
            head.Add(Ui.Text(title.ToUpperInvariant(), "shop-col-title"));
            c.Add(head);
            c.Add(Ui.Text(note, "dim", "small", "hall-col-note"));
            var rows = Ui.Div("hall-rows");
            c.Add(rows);
            into.Add(c);
            scene.Frost(c);
            return rows;
        }

        public override void Refresh()
        {
            var st = game.State;
            var h = st.Hall;
            bool open = ReaperHall.Open(st);
            Ui.Show(closed, !open);
            Ui.Show(body, open);
            scene.Tick(open, portrait);
            if (!open) return;
            // Structure: what's held, bought or in his Keep, and the minutes of Hunger left.
            var s = new Stamp().Add(h.MarkKills).Add(h.Borrowed).Add(h.Ward ? 1 : 0).Add(h.Relics.Count)
                .Add((long)Math.Ceiling(h.HungerSeconds / 60)).Add(Reaper.KeepCount(st)).Add(st.Reaper.Keep.Count);
            if (s.Changed(ref stamp)) dirty = true;
            if (dirty) Build();
            if (new Stamp().Add(h.Souls).Changed(ref soulsStamp))
            {
                Ui.SetText(souls, Format.Whole(h.Souls));
                Ui.SetText(earned, "Earned so far: " + Format.Whole(st.Stats.Get(Stat.SoulsEarned)) + " souls");
                foreach (var kv in priced) kv.Value.SetEnabled(h.Souls >= kv.Key);
                foreach (var kv in progress) kv.Value.Set(Math.Min(1, (double)h.Souls / kv.Key));
                sell100.SetEnabled(h.Souls >= 100);
                sellAll.SetEnabled(h.Souls > 0);
            }
        }

        void Build()
        {
            dirty = false;
            soulsStamp = -1;
            priced.Clear();
            progress.Clear();
            boonCol.Clear();
            protectCol.Clear();
            relicCol.Clear();
            foreach (var o in ReaperHall.Offers)
            {
                var into = o.Group == HallGroup.Boon ? boonCol : o.Group == HallGroup.Protection ? protectCol : relicCol;
                into.Add(OfferRow(o));
            }
            // His Keep: what he took, bought back in souls (or coins on the Combat panel's Reaper card).
            var ids = new List<string>(game.State.Reaper.Keep.Keys);
            ids.Sort(StringComparer.Ordinal);
            foreach (var id in ids) protectCol.Add(KeepRow(id));
            if (ids.Count == 0) protectCol.Add(Ui.Text("He holds nothing of yours.", "dim", "small", "hall-note"));
        }

        VisualElement OfferRow(HallOffer o)
        {
            var h = game.State.Hall;
            var row = Ui.Div("hall-row");
            row.Add(Banner.Well(Art.Sprite(Art.Load("Hall", o.Id), Art.Px1, o.Name), "hall-well"));
            var text = Ui.Div("hall-row-text");
            text.Add(Ui.Text(o.Name, "hall-row-name"));
            text.Add(Ui.Text(o.Effect, "dim", "small", "hall-row-effect"));
            string state = State(o);
            if (state != null) text.Add(Ui.Text(state, "small", "hall-row-state"));
            bool owned = o.Group == HallGroup.Relic && ReaperHall.Owns(game.State, o.Id);
            if (o.Group == HallGroup.Relic && !owned)
            {
                var bar = new Bar("bar-thin", "hall-progress");
                text.Add(bar);
                progress.Add(new KeyValuePair<long, Bar>(o.Price, bar));
            }
            row.Add(text);
            var side = Ui.Div("hall-row-side");
            bool held = (o.Id == ReaperHall.Ward && h.Ward) || (o.Id == ReaperHall.Borrowed && h.Borrowed >= GameRules.HallBorrowedMax);
            if (owned || held)
            {
                side.Add(Banner.Tag(owned ? "OWNED" : "HELD", "hall-tag"));
            }
            else
            {
                side.Add(Price(o.Price));
                var id = o.Id;
                var btn = Ui.Btn(id == ReaperHall.Mark ? "Mark…" : "Buy", () => Buy(id), "btn-primary", "btn-small");
                side.Add(btn);
                priced.Add(new KeyValuePair<long, Button>(o.Price, btn));
            }
            row.Add(side);
            return row;
        }

        /// <summary>What you hold of a boon now, or null.</summary>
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

        VisualElement KeepRow(string id)
        {
            var it = game.Content.Item(id);
            long toll = ReaperHall.SoulToll(it);
            var row = Ui.Div("hall-row");
            row.Add(Banner.Well(ItemIcon.Make(it, id, "icon-small"), "hall-well"));
            var text = Ui.Div("hall-row-text");
            text.Add(Ui.Text("Buy back: " + (it != null ? it.Name : id), "hall-row-name"));
            text.Add(Ui.Text("He took it when you fell. Or " + Format.Whole(Reaper.Toll(it)) + " coins on the Combat panel.", "dim", "small", "hall-row-effect"));
            row.Add(text);
            var side = Ui.Div("hall-row-side");
            side.Add(Price(toll));
            var btn = Ui.Btn("Buy back", () =>
            {
                var why = game.ReclaimWithSouls(id);
                if (why != null) toasts.Show(why, "toast-danger");
                else toasts.Show((it != null ? it.Name : id) + " is back in your bank", "toast-info", null, Art.Character("reaper"));
            }, "btn-primary", "btn-small");
            side.Add(btn);
            priced.Add(new KeyValuePair<long, Button>(toll, btn));
            row.Add(side);
            return row;
        }

        static VisualElement Price(long souls)
        {
            var p = Ui.Div("row", "hall-price");
            p.Add(Art.Sprite(Art.Load("Hall", "soul"), 0, "Souls", "hall-price-icon"));
            p.Add(Ui.Text(Format.Whole(souls), "hall-price-num"));
            return p;
        }

        void Buy(string id)
        {
            if (id == ReaperHall.Mark) { OpenMarkPicker(); return; }
            var o = ReaperHall.Offer(id);
            var why = game.BuyFromHall(id);
            if (why != null) { toasts.Show(why, "toast-danger"); return; }
            string done = o.Group != HallGroup.Relic ? o.Name + ": yours" :
                id == ReaperHall.Hood ? "Gravecloth is in Appearance → Outfit" :
                id == ReaperHall.Frame ? "Grave Edges is in Appearance → Frames" :
                o.Name + " is yours";
            toasts.Show(done, "toast-info", null, Art.Character("reaper"));
        }

        void Sell(long n)
        {
            var why = game.SellSouls(n);
            if (why != null) toasts.Show(why, "toast-danger");
            else toasts.Show("Sold " + Format.Whole(n) + " souls for " + Format.Whole(n * GameRules.HallSoulSellCoins) + " coins", "toast-info", null, Art.Character("reaper"));
        }

        /// <summary>Mark for Death: the monsters you have fought that drop something rare, each with its rarest drop
        /// before and after; pick one, then Mark (replacing any mark held).</summary>
        void OpenMarkPicker()
        {
            var c = game.Content;
            var st = game.State;
            var offer = ReaperHall.Offer(ReaperHall.Mark);
            var pop = Ui.Div("hall-mark");
            pop.Add(Ui.Text("Pick one monster. For your next " + GameRules.HallMarkKills + " kills of it, its rare drops are twice as likely. One mark at a time.", "dim", "hall-mark-hint"));
            pop.Add(Banner.Section("Monsters you have fought", "its rarest drop"));
            var list = Ui.Div("hall-mark-list");
            pop.Add(list);
            string picked = null;
            var rows = new List<KeyValuePair<string, VisualElement>>();
            var mons = new List<MonsterDef>(c.MonsterList);
            mons.Reverse(); // strongest first
            foreach (var m in mons)
            {
                double kills = st.Stats.Get(Stat.Kills(m.Id));
                var rare = ReaperHall.Rarest(m);
                if (kills < 1 || rare == null) continue;
                var id = m.Id;
                var row = Ui.Div("hall-mark-row");
                row.Add(Banner.Well(Art.Sprite(Art.Monster(m.Id), Art.Px1, m.Name), "hall-well"));
                var text = Ui.Div("hall-row-text");
                text.Add(Ui.Text(m.Name, "hall-row-name"));
                text.Add(Ui.Text("Tier " + m.ArmourTier + " · " + Format.Whole(kills) + " kills", "dim", "small"));
                row.Add(text);
                var drop = rare.Value;
                row.Add(Banner.Well(ItemIcon.Make(c.Item(drop.ItemId), drop.ItemId, "icon-small"), "hall-well", "small"));
                var dropText = Ui.Div("hall-mark-drop");
                dropText.Add(Ui.Text(c.ItemName(drop.ItemId), "small"));
                dropText.Add(Ui.Text(Format.Percent(drop.Chance) + " to " + Format.Percent(Math.Min(1, drop.Chance * GameRules.HallMarkDropFactor)), "good-text", "small"));
                row.Add(dropText);
                Ui.OnClick(row, e =>
                {
                    picked = id;
                    foreach (var kv in rows) kv.Value.EnableInClassList("selected", kv.Key == id);
                });
                rows.Add(new KeyValuePair<string, VisualElement>(id, row));
                list.Add(row);
            }
            if (rows.Count == 0) list.Add(Ui.Text("Fight something that drops a rare item first.", "dim"));
            var foot = Ui.Div("row", "hall-mark-foot");
            var h = st.Hall;
            var m0 = h.MarkKills > 0 ? c.Monster(h.MarkMonster) : null;
            foot.Add(Ui.Text(m0 != null ? "Replaces your mark on the " + m0.Name + " (" + h.MarkKills + " kills left)." : "", "dim", "small", "hall-mark-note"));
            foot.Add(Price(offer.Price));
            VisualElement layer = null;
            var mark = Ui.Btn("MARK", () =>
            {
                if (picked == null) { toasts.Show("Pick a monster first", "toast-danger"); return; }
                var why = game.MarkForDeath(picked);
                if (why != null) { toasts.Show(why, "toast-danger"); return; }
                toasts.Show("Marked: " + c.Monster(picked).Name + " · " + GameRules.HallMarkKills + " kills", "toast-info", null, Art.Character("reaper"));
                Popup.Dismiss(layer);
            }, "btn-primary");
            mark.SetEnabled(h.Souls >= offer.Price);
            foot.Add(Banner.Ribbon(mark, "hall-mark-ribbon"));
            pop.Add(foot);
            if (rows.Count > 0) { picked = rows[0].Key; rows[0].Value.AddToClassList("selected"); }
            layer = Popup.Open(Root, Art.Load("Hall", ReaperHall.Mark), "Mark for Death", null, pop, "hall-mark-popup");
        }
    }
}
