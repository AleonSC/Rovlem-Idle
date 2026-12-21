using System;
using System.Collections.Generic;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The compost bin: a <see cref="SlotButton"/> top right of Farming's scene (<see cref="Root"/>; full colour with the
    /// compost count while you have any, grey when not; "ready" with a gold pulse and "!" while your bank holds junk for a
    /// whole batch). It opens the Compost bin window: the compost ready, an Add junk box (<see cref="ChooseBox"/>: a popup
    /// of the junk in your bank, "5→1" on each; pick one, then Add 1 or Add all), Compost all, and the Auto-compost toggle
    /// (planting uses one compost while it's on). Rules are in <see cref="Composting"/>.
    /// </summary>
    public sealed class CompostBar
    {
        public readonly Button Root;
        readonly Game game;
        readonly Toasts toasts;
        readonly SlotButton slot;
        readonly VisualElement body;
        readonly Label ready;
        readonly Button all, autoOn, autoOff;
        readonly ChooseBox choose;
        VisualElement layer;
        long stamp;

        static UnityEngine.Texture2D Icon { get { return Art.Load("Ui", "icon_compost_bin"); } }

        public CompostBar(Game game, Toasts toasts)
        {
            this.game = game;
            this.toasts = toasts;
            slot = new SlotButton(Icon, "Compost bin", Open, "compost-btn");
            Root = slot.Root;

            // The window's body, built once and shown each time the bin is opened.
            body = Ui.Div("compost-popup-body");
            var top = Banner.DimCard("row", "compost-bar");
            top.Add(Banner.Well(Art.Sprite(Art.Item(Composting.ItemId), 0, "Compost"), "compost-well"));
            var col = Ui.Div("compost-col");
            col.Add(Ui.Text("COMPOST", "card-title", "compost-title"));
            var line = Ui.Div("row", "compost-line");
            ready = Ui.Text("", "compost-count");
            line.Add(ready);
            line.Add(Ui.Text("ready  ·  +" + Format.Percent(GameRules.CompostBonus) + " harvest each", "small", "compost-note"));
            col.Add(line);
            top.Add(col);
            HoverCard.Attach(col, WikiKind.Item, Composting.ItemId);
            body.Add(top);

            var make = Ui.Div("row", "compost-make");
            choose = new ChooseBox("Add junk", OpenPicker, "compost-choose");
            HoverCard.Hint(choose.Root, "Put junk from your bank in the bin for compost");
            make.Add(choose.Root);
            all = Ui.Btn("", () => Made(game.CompostAll()), "btn-small", "compost-all");
            HoverCard.Hint(all, "Put every whole batch of junk in the bin");
            make.Add(all);
            body.Add(make);

            var auto = Ui.Div("row", "compost-auto");
            auto.Add(Ui.Text("Auto-compost", "compost-auto-label"));
            var seg = Banner.Seg("compost-seg");
            autoOn = Ui.Btn("On", () => SetAuto(true), "seg-btn");
            autoOff = Ui.Btn("Off", () => SetAuto(false), "seg-btn");
            seg.Add(autoOn);
            seg.Add(autoOff);
            HoverCard.Hint(seg, "Auto-compost: each planting (yours, a farmhand's, a tree fruiting again) uses one compost while you have any, for "
                + Format.Percent(GameRules.CompostBonus) + " more crops at its harvest.");
            auto.Add(seg);
            body.Add(auto);
        }

        void Open()
        {
            if (layer != null && layer.parent != null) Popup.Dismiss(layer);
            body.RemoveFromHierarchy();
            stamp = 0;
            Refresh();
            layer = Popup.Open(Root, Icon, "Compost bin", Ui.Text("Junk from your bank becomes compost: +"
                + Format.Percent(GameRules.CompostBonus) + " crops on the harvest of a planting that uses one."), body, "compost-popup");
        }

        /// <summary>The Add junk popup: a tile per junk in your bank (count, "5→1"); the picked one's row under them with
        /// Add 1 and Add all (gold while it makes any). Stays open so you can add more.</summary>
        void OpenPicker()
        {
            var body = Ui.Div("choose-popup-body");
            body.Add(Ui.Text("Pick junk from your bank to put in the bin.", "choose-popup-sub"));
            var tiles = Ui.Div("food-tiles", "choose-tiles");
            body.Add(tiles);
            var pick = Ui.Div("row", "compost-pick");
            body.Add(pick);
            var none = Ui.Text("No junk in your bank: weeds come from farm chores, burnt food from Cooking.", "choose-popup-none");
            body.Add(none);
            string picked = null;
            Action build = null;
            build = () =>
            {
                tiles.Clear();
                pick.Clear();
                var bank = game.State.Bank;
                if (picked != null && bank.Count(picked) <= 0) picked = null;
                foreach (var r in Composting.Recipes)
                {
                    long have = bank.Count(r.ItemId);
                    var item = game.Content.Item(r.ItemId);
                    if (item == null || have <= 0) continue;
                    if (picked == null) picked = r.ItemId;
                    var id = r.ItemId;
                    tiles.Add(ChoosePicker.Tile(new ChoosePicker.Option
                    {
                        Icon = ItemIcon.Plain(item, id, "icon-large"), Have = have, Selected = id == picked, Corner = r.Count + "→1",
                        Hover = t => HoverCard.Attach(t, WikiKind.Item, id),
                    }, () => { picked = id; build(); }));
                }
                Ui.Show(none, picked == null);
                Ui.Show(pick, picked != null);
                if (picked == null) return;
                var rec = Composting.For(picked);
                var it = game.Content.Item(picked);
                long n = bank.Count(picked), batches = n / rec.Count;
                pick.Add(ItemIcon.Plain(it, picked, "icon-small"));
                var words = Ui.Div("compost-pick-col");
                words.Add(Ui.Text(rec.Count + " " + it.Name + "  →  1 Compost", "compost-pick-name"));
                words.Add(Ui.Text(Format.Compact(n) + " in bank  ·  makes up to " + Format.Compact(batches), "small", "compost-pick-have"));
                pick.Add(words);
                var id2 = picked;
                var one = Ui.Btn("Add 1", () => { Made(game.MakeCompost(id2, 1)); build(); }, "btn-small");
                one.SetEnabled(batches > 0);
                pick.Add(one);
                var max = Ui.Btn("Add all", () => { Made(game.MakeCompost(id2, batches)); build(); }, "btn-small", batches > 0 ? "btn-primary" : "btn-secondary");
                max.SetEnabled(batches > 0);
                pick.Add(max);
            };
            build();
            Popup.Open(Root, Icon, "Add junk", null, body, "food-popup", "choose-popup");
        }

        void SetAuto(bool on) { game.State.AutoCompost = on; stamp = 0; Refresh(); }

        void Made(long n)
        {
            if (n > 0) toasts.Show("+" + Format.Whole(n) + " compost", "toast-level", null, Art.Item(Composting.ItemId));
            else toasts.Show("Not enough junk for the bin", "toast-danger");
            stamp = 0;
        }

        public void Refresh()
        {
            var bank = game.State.Bank;
            var s = new Stamp().Add(bank.Count(Composting.ItemId)).Add(game.State.AutoCompost);
            foreach (var r in Composting.Recipes) s = s.Add(bank.Count(r.ItemId));
            slot.Tick(game);
            if (!s.Changed(ref stamp)) return;
            long have = bank.Count(Composting.ItemId);
            long can = game.CompostAvailable();
            Ui.SetText(ready, Format.Compact(have));
            slot.SetOn(have > 0);
            slot.SetCount(have > 0 ? Format.Compact(have) : null);
            slot.SetReady(can > 0);
            HoverCard.Hint(Root, "Compost bin: " + Format.Whole(have) + " compost ready  ·  Auto-compost " + (game.State.AutoCompost ? "on" : "off")
                + (can > 0 ? "\nYour junk makes " + Format.Whole(can) + " more. Click to add it." : "\nClick to open"));
            int kinds = 0;
            foreach (var r in Composting.Recipes) if (bank.Count(r.ItemId) > 0) kinds++;
            choose.SetNote(kinds > 0 ? kinds + (kinds == 1 ? " kind" : " kinds") + " in your bank" : "No junk in your bank", kinds == 0);
            Ui.SetText(all, can > 0 ? "Compost all (+" + Format.Compact(can) + ")" : "Compost all");
            all.SetEnabled(can > 0);
            autoOn.EnableInClassList("selected", game.State.AutoCompost);
            autoOff.EnableInClassList("selected", !game.State.AutoCompost);
        }
    }
}
