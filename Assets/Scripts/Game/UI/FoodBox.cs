using UnityEngine;
using UnityEngine.UIElements;
using Rovlem.Util;

namespace Rovlem.Unity.UI
{
    /// <summary>
    /// Combat panel's food card: a big slot with the chosen food (sprite, stack count, heal), and Change (or the slot)
    /// opens a picker of icon tiles, the same foods as the top-bar <see cref="FoodWindow"/>, plus "No food".
    /// Under the name: your HP bar (tick at the auto-eat line) and about how many fights of the current monster the
    /// food lasts (<see cref="CombatFormulas.KillsOnFood"/>). Rules are in <see cref="Game.SetFood"/>.
    /// </summary>
    public sealed class FoodBox
    {
        public readonly VisualElement Root;
        readonly Game game;
        readonly VisualElement slot, slotArt, picker, tiles;
        readonly Label slotCount, name, heal, fights, hpText, status;
        readonly Bar hpBar;
        readonly Button change;
        long stamp, hpStamp, fightsStamp;
        float nextFights;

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
            var line = Ui.Div("row", "food-line");
            line.Add(heal);
            fights = Ui.Text("", "food-fights");
            HoverCard.Hint(fights, "About how many fights of this monster your food lasts, at your current stats");
            line.Add(fights);
            info.Add(line);
            hpBar = new Bar("food-hp-bar", "tone-good");
            var eatLine = Ui.Div("food-eat-tick");
            eatLine.style.left = Length.Percent((float)(GameRules.AutoEatThreshold * 100));
            hpBar.Add(eatLine);
            HoverCard.Hint(hpBar, "Your HP. Food is eaten below the line (" + (int)(GameRules.AutoEatThreshold * 100) + "%)");
            info.Add(hpBar);
            hpText = Ui.Text("", "food-hp-text");
            info.Add(hpText);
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
            RefreshHp();
            RefreshFights();
            RefreshFood();
        }

        void RefreshHp()
        {
            var st = game.State;
            double max = PlayerHealth.Max(st);
            hpBar.Set(PlayerHealth.Current(st) / max);
            hpBar.EnableInClassList("tone-good", !PlayerHealth.IsLow(st));
            hpBar.EnableInClassList("tone-danger", PlayerHealth.IsLow(st));
            if (new Stamp().Add(PlayerHealth.Shown(st)).Add(max).Changed(ref hpStamp)) Ui.SetText(hpText, "HP " + Ui.HpText(st));
        }

        /// <summary>Fights left on food vs the monster you're fighting (hidden when not fighting or no food). Twice a second.</summary>
        void RefreshFights()
        {
            if (Time.unscaledTime < nextFights) return;
            nextFights = Time.unscaledTime + 0.5f;
            var c = game.Content;
            var st = game.State;
            var ca = game.CurrentAction as CombatAction;
            bool food = c.Item(st.FoodItemId) != null && st.Bank.Count(st.FoodItemId) > 0;
            double kills = ca != null && food ? CombatFormulas.KillsOnFood(c, st, ca.Monster) : -1;
            if (!new Stamp().Add(kills).Add(ca != null ? ca.Monster : null).Changed(ref fightsStamp)) return;
            Ui.Show(fights, kills >= 0);
            if (kills < 0) return;
            Ui.SetText(fights, double.IsInfinity(kills) ? "Regen keeps up vs " + ca.Monster.Name
                : "~" + Format.Compact(kills) + (kills == 1 ? " fight" : " fights") + " left vs " + ca.Monster.Name);
            fights.EnableInClassList("warn", !double.IsInfinity(kills) && kills < 10);
        }

        void RefreshFood()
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
