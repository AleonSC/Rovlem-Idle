using UnityEngine.UIElements;
using Rovlem.Util;

namespace Rovlem.Unity.UI
{
    /// <summary>
    /// Combat panel's food card: a big slot with the chosen food (sprite, stack count, heal), and Change (or the slot)
    /// opens a picker of icon tiles, the same foods as the top-bar <see cref="FoodWindow"/>, plus "No food".
    /// Rules are in <see cref="Game.SetFood"/>.
    /// </summary>
    public sealed class FoodBox
    {
        public readonly VisualElement Root;
        readonly Game game;
        readonly VisualElement slot, slotArt, picker, tiles;
        readonly Label slotCount, name, heal, status;
        readonly Button change;
        long stamp;

        public FoodBox(Game game)
        {
            this.game = game;
            Root = Ui.Div("card", "combat-settings", "combat-cell", "food-box");

            var head = Ui.Div("row", "food-head");
            head.Add(Art.Sprite(Art.Skill("food"), Art.Px1, "Food", "food-head-icon"));
            head.Add(Ui.Text("Food", "food-title"));
            status = Ui.Text("", "food-status");
            head.Add(status);
            head.Add(Ui.MinimizeButton(Root, "min.combat.food"));
            Root.Add(head);

            var main = Ui.Div("row", "food-main", "min-body");
            slot = Ui.Div("food-slot");
            slotArt = Ui.Div("food-slot-art");
            slot.Add(slotArt);
            slotCount = Ui.Text("", "food-slot-count");
            slot.Add(slotCount);
            slot.RegisterCallback<ClickEvent>(e => Toggle());
            HoverCard.Hint(slot, "Choose the food you eat in combat");
            main.Add(slot);
            var info = Ui.Div("food-info");
            name = Ui.Text("", "food-name");
            heal = Ui.Text("", "food-heal");
            info.Add(name);
            info.Add(heal);
            main.Add(info);
            change = Ui.Btn("Change", Toggle, "btn-secondary", "btn-small", "food-change");
            main.Add(change);
            Root.Add(main);

            picker = Ui.Div("food-picker", "min-body");
            picker.Add(Ui.Text("Choose food", "food-picker-title"));
            tiles = Ui.Div("food-tiles");
            picker.Add(tiles);
            Root.Add(picker);
        }

        void Toggle()
        {
            bool open = !picker.ClassListContains("open");
            picker.EnableInClassList("open", open);
            change.EnableInClassList("open", open);
            stamp = 0;
            Refresh();
        }

        void Pick(string id)
        {
            game.SetFood(id);
            picker.RemoveFromClassList("open");
            change.RemoveFromClassList("open");
            stamp = 0;
            Refresh();
        }

        public void Refresh()
        {
            var st = game.State;
            bool open = picker.ClassListContains("open");
            var s = new Stamp().Add(st.FoodItemId).Add(st.Bank.Count(st.FoodItemId)).Add(open ? 1 : 0);
            // The tile list only matters (and only costs a bank scan) while the picker is open.
            var foods = open ? game.FoodChoices() : null;
            if (foods != null) foreach (var f in foods) s = s.Add(f.Id).Add(st.Bank.Count(f.Id));
            if (!s.Changed(ref stamp)) return;

            var chosen = game.Content.Item(st.FoodItemId);
            long have = chosen != null ? st.Bank.Count(chosen.Id) : 0;
            slot.EnableInClassList("empty", chosen == null);
            slot.EnableInClassList("out", chosen != null && have == 0);
            slotArt.Clear();
            if (chosen != null) slotArt.Add(ItemIcon.Plain(chosen, chosen.Id, "icon-large"));
            Ui.SetText(slotCount, chosen != null ? "×" + Format.Compact(have) : "");
            Ui.SetText(name, chosen != null ? chosen.Name : "No food");
            Ui.SetText(heal, chosen != null ? "Heals +" + Format.Whole(chosen.Heal) : "Pick food to heal in combat");
            heal.EnableInClassList("good", chosen != null);
            string warn = chosen == null ? "Not eating" : have == 0 ? "None left" : null;
            Ui.SetText(status, warn ?? "Eats below " + (int)(GameRules.AutoEatThreshold * 100) + "% HP");
            status.EnableInClassList("warn", warn != null);
            Ui.SetText(change, chosen == null ? "Choose" : "Change");

            if (foods == null) return;
            tiles.Clear();
            tiles.Add(Tile(null, st.FoodItemId == null, 0));
            // The chosen food stays listed after it runs out, so you can see why it isn't eating.
            if (chosen != null && !foods.Contains(chosen)) tiles.Add(Tile(chosen, true, 0));
            foreach (var f in foods) tiles.Add(Tile(f, f.Id == st.FoodItemId, st.Bank.Count(f.Id)));
        }

        VisualElement Tile(ItemDef item, bool selected, long count)
        {
            var t = Ui.Div("food-tile");
            t.EnableInClassList("selected", selected);
            string id = item != null ? item.Id : null;
            if (item == null)
            {
                t.AddToClassList("none");
                var ring = Ui.Div("food-tile-none");
                ring.Add(Ui.Div("food-tile-slash"));
                t.Add(ring);
                HoverCard.Hint(t, "No food: don't eat in combat");
            }
            else
            {
                t.EnableInClassList("out", count == 0);
                t.Add(ItemIcon.Plain(item, item.Id, "icon-large"));
                t.Add(Ui.Text("×" + Format.Compact(count), "food-tile-count"));
                t.Add(Ui.Text("+" + Format.Compact(item.Heal), "food-tile-heal"));
                HoverCard.Hint(t, item.Name + ": heals " + Format.Whole(item.Heal) + ", " + Format.Whole(count) + " in bank");
            }
            t.RegisterCallback<ClickEvent>(e => Pick(id));
            return t;
        }
    }
}
