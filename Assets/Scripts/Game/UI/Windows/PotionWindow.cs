using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Potion belt (top-bar flask): one combat and one skilling slot, each a banner row with the open potion, its doses
    /// left as a bar, an Auto-drink toggle and Clear. Below, every potion in the bank as a dim row with Use (drinks one
    /// into its slot). Rules are in <see cref="Game.UsePotion"/> and <see cref="Potions"/>.
    /// </summary>
    public sealed class PotionWindow : Window
    {
        readonly Game game;
        readonly VisualElement slots, list;
        readonly Carousel scroll;
        long stamp;
        float nextCheck;

        public PotionWindow(Game game) : base(Art.Skill("herblore"), "Potion belt", "loadout-window", true)
        {
            this.game = game;
            Card.AddToClassList("potion-window");
            Body.Add(Banner.Section("Your belt", "one of each kind", "loadout-section"));
            slots = Ui.Div("loadout-list");
            Body.Add(slots);
            Body.Add(Banner.Section("In your bank", "use one to fill its slot", "loadout-section"));
            scroll = new Carousel("potion-scroll");
            list = Ui.Div("loadout-list");
            scroll.Add(list);
            Body.Add(scroll);
            Body.Add(Ui.Text("Combat potions count down per attack, skilling potions per action. With Auto-drink on, the next one " +
                "of the same potion is drunk from the bank when one runs out. Brew them with Herblore.", "dim", "small", "loadout-hint"));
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
            var bank = BankPotions();
            foreach (var p in bank) s = s.Add(p.Id).Add(st.Bank.Count(p.Id));
            if (!s.Changed(ref stamp)) return;

            int open = 0;
            foreach (var k in Potions.Kinds) if (Potions.Active(game.Content, st, k) != null) open++;
            Ui.SetText(Subtitle, open == 0 ? "No potions open" : open + " of 2 open");
            slots.Clear();
            foreach (var k in Potions.Kinds) slots.Add(SlotRow(k));
            list.Clear();
            if (bank.Count == 0) list.Add(Ui.Text("No potions in your bank.", "dim", "small", "loadout-hint"));
            foreach (var p in bank) list.Add(BankRow(p));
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
            else col.Add(Ui.Text("Use a " + Potions.KindName(kind).ToLowerInvariant() + " potion from your bank below.", "dim", "small", "loadout-line"));
            row.Add(col);

            var side = Ui.Div("potion-side");
            bool auto = slot == null || slot.Auto;
            var seg = Banner.Seg("potion-auto");
            seg.Add(AutoBtn(kind, true, auto));
            seg.Add(AutoBtn(kind, false, !auto));
            HoverCard.Hint(seg, "Auto-drink: when this runs out, drink the next one from your bank.");
            side.Add(seg);
            var clear = Ui.Btn("Clear", () => { game.ClearPotion(kind); Dirty(); Refresh(); }, "btn-ghost", "btn-small");
            clear.SetEnabled(p != null);
            HoverCard.Hint(clear, "Empty this slot. An untouched potion goes back to your bank; a started one is used up.");
            side.Add(clear);
            row.Add(side);
            return row;
        }

        Button AutoBtn(PotionKind kind, bool on, bool selected)
        {
            var b = new Button(() => { game.SetPotionAuto(kind, on); Dirty(); Refresh(); }) { text = on ? "Auto" : "Off" };
            b.AddToClassList("seg-btn");
            b.EnableInClassList("selected", selected);
            return b;
        }

        VisualElement BankRow(ItemDef item)
        {
            var row = Banner.DimCard("loadout-row", "muted");
            row.Add(Banner.Well(ItemIcon.Make(item, item.Id, "icon-large"), "loadout-well"));
            var col = Ui.Div("loadout-col");
            var head = Ui.Div("row", "loadout-name-row");
            head.Add(Ui.Text(item.Name, "loadout-name"));
            head.Add(Banner.Tag("×" + Format.Compact(game.State.Bank.Count(item.Id)), "dim", "loadout-tag"));
            col.Add(head);
            col.Add(Ui.Text(Potions.Describe(item.Potion), "dim", "small", "loadout-line"));
            row.Add(col);
            var open = Potions.Slot(game.State, item.Potion.Kind);
            bool inUse = open != null && open.ItemId == item.Id && open.Doses > 0;
            string why = inUse ? "Already open on your belt" : game.CanUsePotion(item.Id);
            var btn = Ui.Btn(inUse ? "In use" : "Use", () => { string r; game.UsePotion(item.Id, out r); Dirty(); Refresh(); },
                why == null ? "btn-primary" : "btn-secondary", "btn-small");
            btn.SetEnabled(why == null);
            if (why != null) HoverCard.Hint(btn, why);
            row.Add(btn);
            return row;
        }
    }
}
