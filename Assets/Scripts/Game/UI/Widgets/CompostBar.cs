using System.Collections.Generic;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The compost bin: a dim banner strip under Farming's field head (<see cref="FarmField"/>). The bin in a well, the
    /// compost ready, one row per junk it takes ("5 Weeds → 1 · have 143", Add makes one), Compost all, and the
    /// Auto-compost toggle (planting uses one compost while it's on). Rules are in <see cref="Composting"/>.
    /// </summary>
    public sealed class CompostBar
    {
        public readonly VisualElement Root;
        readonly Game game;
        readonly Toasts toasts;
        readonly Label ready;
        readonly Button all, autoOn, autoOff;
        readonly List<Row> rows = new List<Row>();
        long stamp;

        sealed class Row
        {
            public Composting.Recipe Recipe;
            public Label Have;
            public Button Add;
        }

        public CompostBar(Game game, Toasts toasts)
        {
            this.game = game;
            this.toasts = toasts;
            Root = Banner.DimCard("row", "compost-bar");
            Root.Add(Banner.Well(Art.Sprite(Art.Load("Ui", "icon_compost_bin"), 0, "Compost bin"), "compost-well"));
            var col = Ui.Div("compost-col");
            col.Add(Ui.Text("COMPOST BIN", "card-title", "compost-title"));
            var line = Ui.Div("row", "compost-line");
            ready = Ui.Text("", "compost-count");
            line.Add(ready);
            line.Add(Ui.Text("ready  ·  +" + Format.Percent(GameRules.CompostBonus) + " harvest each", "small", "compost-note"));
            col.Add(line);
            Root.Add(col);
            HoverCard.Attach(col, WikiKind.Item, Composting.ItemId);

            foreach (var r in Composting.Recipes)
            {
                var item = game.Content.Item(r.ItemId);
                if (item == null) continue;
                var row = new Row { Recipe = r };
                var box = Ui.Div("row", "compost-recipe");
                box.Add(HoverCard.Attach(Art.Sprite(Art.Item(r.ItemId), 0, item.Name, "compost-recipe-icon"), WikiKind.Item, r.ItemId));
                var words = Ui.Div("compost-recipe-col");
                words.Add(Ui.Text(r.Count + " " + item.Name + "  →  1", "compost-recipe-name"));
                row.Have = Ui.Text("", "small", "compost-recipe-have");
                words.Add(row.Have);
                box.Add(words);
                var id = r.ItemId;
                row.Add = Ui.Btn("Add", () => Made(game.MakeCompost(id, 1)), "btn-small", "compost-add");
                HoverCard.Hint(row.Add, "Put " + r.Count + " " + item.Name + " in the bin for 1 compost");
                box.Add(row.Add);
                rows.Add(row);
                Root.Add(box);
            }
            all = Ui.Btn("", () => Made(game.CompostAll()), "btn-small", "compost-all");
            HoverCard.Hint(all, "Put every whole batch of junk in the bin");
            Root.Add(all);
            Root.Add(Ui.Div("compost-fill"));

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
            Root.Add(auto);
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
            foreach (var r in rows) s = s.Add(bank.Count(r.Recipe.ItemId));
            if (!s.Changed(ref stamp)) return;
            Ui.SetText(ready, Format.Compact(bank.Count(Composting.ItemId)));
            foreach (var r in rows)
            {
                long have = bank.Count(r.Recipe.ItemId);
                Ui.SetText(r.Have, "have " + Format.Compact(have));
                r.Add.SetEnabled(have >= r.Recipe.Count);
            }
            long can = game.CompostAvailable();
            Ui.SetText(all, can > 0 ? "Compost all (+" + Format.Compact(can) + ")" : "Compost all");
            all.SetEnabled(can > 0);
            autoOn.EnableInClassList("selected", game.State.AutoCompost);
            autoOff.EnableInClassList("selected", !game.State.AutoCompost);
        }
    }
}
