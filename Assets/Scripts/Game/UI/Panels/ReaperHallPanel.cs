using System;
using System.Collections.Generic;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The Reaper's Hall (ReaperHall.cs): his souls shop, opened by Beyond the Tear (mockups/reaper-shop). The Shop's layout in
    /// black wood, bone and iron: his goods stand on a cabinet's shelves (ReaperHallPanel.Cabinet.cs: Boons and Protection, Relics,
    /// and his Keep behind bars), and the picked one lies on his counter over its card (ReaperHallPanel.Counter.cs). With living
    /// light backdrops on the page is his room (<see cref="PageScene"/>); off, a still picture of the counter hangs over the card.
    /// Upright phones have a list and no Reaper (ReaperHallPanel.Lines.cs). Mark for Death opens a picker (<see cref="OpenMarkPicker"/>).
    /// </summary>
    public sealed partial class ReaperHallPanel : Panel
    {
        const string Says = "\"Souls, please. Coins are for the living.\"";
        const string SoulsHint = "Every kill sends the Reaper one soul per armour tier of the monster.";

        readonly Game game;
        readonly Toasts toasts;
        readonly Label closed, souls;
        readonly PageScene scene;
        bool portrait;
        long goodsStamp = -1, valueStamp = -1;

        public ReaperHallPanel(Game game, Toasts toasts) : base("panel", "hall-panel")
        {
            this.game = game;
            this.toasts = toasts;
            // Back to front: the room, the cabinet, the counter's picture, the card, what lies on the counter, the head.
            scene = new PageScene(Root, "reaperhall", false, true);
            BuildCabinet();
            BuildCounter();

            VisualElement left, right, col;
            Root.Add(Banner.Head(Art.Sprite(Art.Character("reaper"), 0, "The Reaper"), "The Reaper's Hall", out left, out right, out col));
            var counter = Banner.Card("hall-souls");
            counter.Add(Art.Sprite(Art.Load("Hall", "soul"), 0, "Souls", "hall-souls-icon"));
            souls = Ui.Text("", "hall-souls-num");
            counter.Add(souls);
            counter.Add(Ui.Text("souls", "dim", "small"));
            HoverCard.Hint(counter, SoulsHint);
            left.Add(counter);

            closed = Ui.Text("The Hall opens once you finish the quest Beyond the Tear.", "hint");
            Root.Add(closed);
        }

        public override void SetPortrait(bool p)
        {
            portrait = p;
            if (p) return;
            CloseDetail();
            if (cardBody.parent != card) card.Add(cardBody);
        }

        public override void Refresh()
        {
            bool open = ReaperHall.Open(game.State);
            Ui.Show(closed, !open);
            Ui.Show(cabinet, open);
            Ui.Show(card, open && !portrait);
            scene.Tick(open, portrait);
            if (!open) { Ui.Show(still, false); Ui.Show(stand, false); placed = false; return; }
            Place();
            FitShelves();
            // Souls, kills left and minutes only change text in place: stocking again would eat a click mid-press.
            bool stocked = GoodsStamp().Changed(ref goodsStamp);
            if (stocked) Stock();
            if (CardStamp().Changed(ref cardStamp)) { ShowPick(picked); stocked = true; }
            var h = game.State.Hall;
            var values = new Stamp().Add(h.Souls).Add(h.MarkKills).Add((long)Math.Ceiling(h.HungerSeconds)).Add(h.Borrowed).Add(Reaper.KeepCount(game.State));
            if (!values.Changed(ref valueStamp) && !stocked) return;
            Ui.SetText(souls, Format.Whole(h.Souls));
            RefreshCabinet();
            RefreshPick();
        }

        /// <summary>Something the page only shows: clicks go through it.</summary>
        static VisualElement Deco(params string[] classes)
        {
            var e = Ui.Div(classes);
            e.pickingMode = PickingMode.Ignore;
            return e;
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

        /// <summary>One thing back from his Keep, for souls.</summary>
        void BuyBack(string id)
        {
            var why = game.ReclaimWithSouls(id);
            if (why != null) toasts.Show(why, "toast-danger");
            else toasts.Show(game.Content.ItemName(id) + " is back in your bank", "toast-info", null, Art.Character("reaper"));
        }

        static VisualElement Price(long souls)
        {
            var p = Ui.Div("row", "hall-price");
            p.Add(Art.Sprite(Art.Load("Hall", "soul"), 0, "Souls", "hall-price-icon"));
            p.Add(Ui.Text(Format.Whole(souls), "hall-price-num"));
            return p;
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
