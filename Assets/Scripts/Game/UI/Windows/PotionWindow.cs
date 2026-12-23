using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Potion belt (top-bar flask): under the head a gold rule, then one combat and one skilling slot, each a banner row with the open potion, its doses
    /// left as a bar, an Auto-drink toggle, Choose as a small ribbon (a popup of icon tiles: every potion of that kind in your bank, plus Empty, then Arcana's philters) and Clear as a red trash diamond. Rules are in <see cref="Game.UsePotion"/> and <see cref="Potions"/>.
    /// </summary>
    public sealed class PotionWindow : Window
    {
        readonly Game game;
        readonly VisualElement slots;
        VisualElement popup; // the open Choose popup
        long stamp;
        float nextCheck;

        public PotionWindow(Game game) : base(Art.Skill("herblore"), "Potion belt", "loadout-window")
        {
            this.game = game;
            Card.AddToClassList("potion-window");
            Ui.Show(Subtitle, false);
            Body.Add(Banner.Rule("potion-rule"));
            slots = Ui.Div("loadout-list");
            Body.Add(slots);
            game.PotionsChanged += Dirty;
        }

        void Dirty() { stamp = 0; nextCheck = 0; }

        public override void OnShow() { Dirty(); Refresh(); }

        public override void Refresh()
        {
            if (!IsOpen || Time.unscaledTime < nextCheck) return;
            nextCheck = Time.unscaledTime + 0.5f;
            var st = game.State;
            var s = new Stamp();
            foreach (var k in Potions.Kinds)
            {
                var slot = Potions.Slot(st, k);
                s = s.Add(slot != null ? slot.ItemId : null).Add(slot != null ? (long)slot.Doses : -1L).Add(slot == null || slot.Auto ? 1L : 0L);
            }
            if (!s.Changed(ref stamp)) return;

            slots.Clear();
            foreach (var k in Potions.Kinds) slots.Add(SlotRow(k));
        }

        List<ItemDef> BankPotions()
        {
            var r = new List<ItemDef>();
            foreach (var it in game.Content.ItemList)
                if (it.Potion != null && game.State.Bank.Count(it.Id) > 0) r.Add(it);
            return r;
        }

        VisualElement SlotRow(PotionKind kind)
        {
            var c = game.Content;
            var slot = Potions.Slot(game.State, kind);
            var item = slot != null && slot.ItemId != null ? c.Item(slot.ItemId) : null;
            var p = item != null ? item.Potion : null;
            var row = Banner.Card("loadout-row", "potion-slot");
            row.Add(item != null ? Banner.Well(ItemIcon.Make(item, item.Id, "icon-large"), "loadout-well") : Loadouts.EmptyWell());
            var col = Ui.Div("loadout-col");
            var head = Ui.Div("row", "loadout-name-row");
            head.Add(Ui.Text(item != null ? item.Name : "Empty", "loadout-name"));
            head.Add(Banner.Tag(Potions.KindName(kind).ToUpperInvariant(), "dim", "loadout-tag", kind == PotionKind.Combat ? "tone-danger" : "tone-good"));
            col.Add(head);
            if (p != null)
            {
                col.Add(Ui.Text(Potions.Effect(p) + "  ·  " + Format.Whole(slot.Doses) + " / " + Format.Whole(p.Doses) + " " + Potions.Unit(kind) + " left", "dim", "small", "loadout-line"));
                var bar = new Bar("potion-doses", kind == PotionKind.Combat ? "potion-doses-combat" : "potion-doses-skilling");
                bar.Set(p.Doses > 0 ? (double)slot.Doses / p.Doses : 0);
                col.Add(bar);
            }
            else col.Add(Ui.Text("Use a " + Potions.KindName(kind).ToLowerInvariant() + " potion: Choose one from your bank.", "dim", "small", "loadout-line"));
            row.Add(col);

            var side = Ui.Div("potion-side");
            bool auto = slot == null || slot.Auto;
            var seg = Banner.Seg("potion-auto");
            seg.Add(AutoBtn(kind, true, auto));
            seg.Add(AutoBtn(kind, false, !auto));
            HoverCard.Hint(seg, "Auto-drink: when this runs out, drink the next one from your bank.");
            side.Add(seg);
            var btns = Ui.Div("row", "potion-btns");
            // Choose/Change: the row's main action as a small gold ribbon. Clear: a small red trash diamond (dim when empty).
            Button choose = null;
            choose = Ui.Btn(p != null ? "CHANGE" : "CHOOSE", () => OpenPicker(kind, choose), "btn-primary");
            HoverCard.Hint(choose, "Pick a " + Potions.KindName(kind).ToLowerInvariant() + " potion from your bank");
            btns.Add(Banner.Ribbon(choose, "small", "potion-ribbon"));
            var clear = Ui.Div("potion-clear");
            clear.Add(Art.Sprite(Art.Load("Ui", "icon_trash"), 0, "Clear", "potion-clear-icon"));
            clear.EnableInClassList("off", p == null);
            HoverCard.Hint(clear, p != null ? "Clear this slot. An untouched potion goes back to your bank; a started one is used up." : "Nothing to clear");
            Ui.OnClick(clear, e => { if (p == null) return; game.ClearPotion(kind); Dirty(); Refresh(); });
            btns.Add(clear);
            side.Add(btns);
            row.Add(side);
            return row;
        }

        /// <summary>The Choose popup: Empty, then every potion of this kind in your bank as an icon tile (like the food picker), and
        /// Arcana's philters in a row of their own under a second heading (no headings while there are none).
        /// Picking one uses it (<see cref="Game.UsePotion"/>) and closes the popup.</summary>
        void OpenPicker(PotionKind kind, VisualElement from)
        {
            var slot = Potions.Slot(game.State, kind);
            string openId = slot != null && slot.Doses > 0 ? slot.ItemId : null;
            var body = Ui.Div("food-popup-body");
            body.Add(Ui.Text("Pick a " + Potions.KindName(kind).ToLowerInvariant() + " potion to drink, or Empty.", "food-picker-title"));
            var tiles = Ui.Div("food-tiles");
            var philters = Ui.Div("food-tiles");
            tiles.Add(EmptyTile(kind, openId == null));
            foreach (var it in BankPotions())
                if (it.Potion.Kind == kind) (it.Potion.Philter ? philters : tiles).Add(PotionTile(it, it.Id == openId));
            Label caps;
            if (philters.childCount > 0) body.Add(Banner.Kicker("POTIONS", out caps, "potion-pick-kicker"));
            body.Add(tiles);
            if (philters.childCount > 0)
            {
                body.Add(Banner.Kicker("PHILTERS", out caps, "potion-pick-kicker", "second"));
                body.Add(philters);
            }
            else if (tiles.childCount == 1) body.Add(Ui.Text("No " + Potions.KindName(kind).ToLowerInvariant() + " potions in your bank. Brew them with Herblore, or turn one into a philter with Arcana.", "dim", "small", "potion-pick-hint"));
            popup = Popup.Open(from, "Choose " + Potions.KindName(kind).ToLowerInvariant() + " potion", body, "food-popup");
        }

        VisualElement EmptyTile(PotionKind kind, bool selected)
        {
            var t = Ui.Div("food-tile", "none");
            t.EnableInClassList("selected", selected);
            var ring = Ui.Div("food-tile-none");
            ring.Add(Ui.Div("food-tile-slash"));
            t.Add(ring);
            HoverCard.Hint(t, "Empty: no " + Potions.KindName(kind).ToLowerInvariant() + " potion. An untouched potion goes back to your bank; a started one is used up.");
            Ui.OnClick(t, e => { game.ClearPotion(kind); ClosePicker(); });
            return t;
        }

        VisualElement PotionTile(ItemDef item, bool selected)
        {
            long have = game.State.Bank.Count(item.Id);
            var t = Ui.Div("food-tile");
            t.EnableInClassList("selected", selected);
            t.Add(ItemIcon.Plain(item, item.Id, "icon-large"));
            t.Add(Ui.Text("×" + Format.Compact(have), "food-tile-count"));
            HoverCard.Hint(t, item.Name + ": " + Potions.Describe(item.Potion) + ", " + Format.Whole(have) + " in bank" + (selected ? " (open on your belt)" : ""));
            Ui.OnClick(t, e => { string r; game.UsePotion(item.Id, out r); ClosePicker(); });
            return t;
        }

        void ClosePicker()
        {
            if (popup != null) { Popup.Dismiss(popup); popup = null; }
            Dirty();
            Refresh();
        }

        Button AutoBtn(PotionKind kind, bool on, bool selected)
        {
            var b = new Button(() => { game.SetPotionAuto(kind, on); Dirty(); Refresh(); }) { text = on ? "Auto" : "Off" };
            b.AddToClassList("seg-btn");
            b.EnableInClassList("selected", selected);
            return b;
        }
    }
}
