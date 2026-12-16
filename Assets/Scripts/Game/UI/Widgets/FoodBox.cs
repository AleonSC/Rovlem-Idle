using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Combat panel's food card (a dim banner card): a section title with when it eats, a square well with the chosen
    /// food and its stack count, and Change (or the well) opens a picker of icon tiles, the same foods as the top-bar
    /// <see cref="FoodWindow"/>, plus "No food". Beside the well: the name with a "HEALS +12" tag, about how many fights
    /// of the current monster the food lasts (<see cref="CombatFormulas.KillsOnFood"/>), and your HP bar with a gold
    /// tick at the auto-eat line. Rules are in <see cref="Game.SetFood"/>.
    /// With <c>tea</c> it is the Thieving page's tea card instead: Stature bar, teas, <see cref="Game.SetTea"/>.
    /// </summary>
    public sealed class FoodBox
    {
        public readonly VisualElement Root;
        readonly Game game;
        readonly bool tea;
        readonly VisualElement slot, slotArt, picker, tiles;
        readonly Label slotCount, name, healTag, heal, fights, hpText, status;
        readonly Bar hpBar;
        readonly Button change;
        long stamp, hpStamp, fightsStamp;
        readonly bool row;
        float nextFights;

        /// <param name="row">A row inside another card (the Combat panel's Equipment card): no title, frame or HP bar;
        /// the status line sits under the name.</param>
        public FoodBox(Game game, bool tea = false, bool row = false)
        {
            this.game = game;
            this.tea = tea;
            if (row)
            {
                Root = Ui.Div("food-box", "food-row", "min-body");
                status = Ui.Text("", "food-status", "food-row-status");
            }
            else
            {
                Root = Banner.Card("combat-settings", tea ? "tea-box" : "combat-cell", "food-box", "dim");
                // "FOOD  Eats below 50% HP ───": the note is the status (red when not eating or out).
                Root.Add(Banner.Section(tea ? "Tea" : "Food", out status));
                status.AddToClassList("food-status");
                Root.Add(Ui.MinimizeButton(Root, tea ? "min.thieving.tea" : "min.combat.food"));
                Root.AddToClassList("min-corner");
            }
            this.row = row;

            var main = Ui.Div("row", "food-main", "min-body");
            slot = Ui.Div("banner-well", "food-slot");
            slotArt = Ui.Div("food-slot-art");
            slot.Add(slotArt);
            slotCount = Ui.Text("", "food-slot-count");
            slot.Add(slotCount);
            Ui.OnClick(slot, e => Toggle());
            HoverCard.Hint(slot, tea ? "Choose the tea you drink while thieving" : "Choose the food you eat in combat");
            main.Add(slot);
            var info = Ui.Div("food-info");
            var nameRow = Ui.Div("row", "food-name-row");
            name = Ui.Text("", "food-name");
            nameRow.Add(name);
            healTag = Banner.Tag("", "dim", "food-heal-tag");
            nameRow.Add(healTag);
            info.Add(nameRow);
            if (row) info.Add(status);
            heal = Ui.Text("", "food-heal"); // what to do with nothing chosen
            info.Add(heal);
            fights = Ui.Text("", "food-fights");
            HoverCard.Hint(fights, "About how many fights of this monster your food lasts, at your current stats");
            info.Add(fights);
            hpBar = new Bar("food-hp-bar", tea ? "tone-good" : "tone-danger").Ease(true);
            if (tea) hpBar.AddToClassList("stature-bar");
            var eatLine = Ui.Div("food-eat-tick");
            eatLine.style.left = Length.Percent((float)(Threshold * 100));
            hpBar.Add(eatLine);
            HoverCard.Hint(hpBar, tea
                ? "Your Stature. Getting caught knocks it down; at 0 you're knocked out for " + (int)GameRules.KnockoutStunSeconds + "s. Tea is drunk below the line (" + (int)(Threshold * 100) + "%)"
                : "Your HP. Food is eaten below the line (" + (int)(Threshold * 100) + "%)");
            hpText = Ui.Text("", "food-hp-text");
            if (!row) { info.Add(hpBar); info.Add(hpText); } // in a row the fight scene shows your HP
            main.Add(info);
            change = Ui.Btn("Change", Toggle, "food-change");
            main.Add(change);
            Root.Add(main);

            picker = Ui.Div("food-picker");
            if (!row) picker.AddToClassList("min-body");
            picker.Add(Ui.Text(tea ? "Choose tea" : "Choose food", "food-picker-title"));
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

        double Threshold { get { return tea ? GameRules.TeaThreshold : GameRules.AutoEatThreshold; } }

        /// <summary>What the item restores: HP for food, Stature for tea.</summary>
        int Restores(ItemDef item) { return tea ? item.Stature : item.Heal; }

        string Chosen { get { return tea ? game.State.TeaItemId : game.State.FoodItemId; } }

        void Pick(string id)
        {
            if (tea) game.SetTea(id); else game.SetFood(id);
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
            if (tea)
            {
                double smax = PlayerStature.Max(st);
                bool low = PlayerStature.IsLow(st);
                hpBar.Set(PlayerStature.Current(st) / smax);
                hpBar.EnableInClassList("tone-good", !low);
                hpBar.EnableInClassList("tone-danger", low);
                if (new Stamp().Add(PlayerStature.Shown(st)).Add(smax).Changed(ref hpStamp))
                    Ui.SetText(hpText, "Stature " + Format.Whole(PlayerStature.Shown(st)) + " / " + Format.Whole(smax));
                return;
            }
            double max = PlayerHealth.Max(st);
            hpBar.Set(PlayerHealth.Current(st) / max);
            hpBar.EnableInClassList("low", PlayerHealth.IsLow(st)); // the HP bar is red; brighter when low
            if (new Stamp().Add(PlayerHealth.Shown(st)).Add(max).Changed(ref hpStamp)) Ui.SetText(hpText, "HP " + Ui.HpText(st));
        }

        /// <summary>Fights left on food vs the monster you're fighting (hidden when not fighting or no food). Twice a second.</summary>
        void RefreshFights()
        {
            if (tea) { Ui.Show(fights, false); return; }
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
            string chosenId = Chosen;
            var s = new Stamp().Add(chosenId).Add(st.Bank.Count(chosenId)).Add(open ? 1 : 0);
            // The tile list only matters (and only costs a bank scan) while the picker is open.
            var foods = open ? (tea ? game.TeaChoices() : game.FoodChoices()) : null;
            if (foods != null) foreach (var f in foods) s = s.Add(f.Id).Add(st.Bank.Count(f.Id));
            if (!s.Changed(ref stamp)) return;

            var chosen = game.Content.Item(chosenId);
            long have = chosen != null ? st.Bank.Count(chosen.Id) : 0;
            slot.EnableInClassList("empty", chosen == null);
            slot.EnableInClassList("out", chosen != null && have == 0);
            slotArt.Clear();
            if (chosen != null) slotArt.Add(ItemIcon.Plain(chosen, chosen.Id, "icon-large"));
            Ui.SetText(slotCount, chosen != null ? "×" + Format.Compact(have) : "");
            Ui.SetText(name, (row ? "Food: " : "") + (chosen != null ? chosen.Name : tea ? "No tea" : "No food"));
            Ui.SetText(healTag, chosen != null ? (tea ? "STATURE +" : "HEALS +") + Format.Whole(Restores(chosen)) : "");
            Ui.Show(healTag, chosen != null);
            Ui.SetText(heal, chosen != null ? "" : tea ? "Brew tea (Cooking) to restore Stature" : "Pick food to heal in combat");
            Ui.Show(heal, chosen == null);
            string warn = chosen == null ? (tea ? "Not drinking" : "Not eating") : have == 0 ? "None left" : null;
            Ui.SetText(status, warn ?? (tea ? "Drinks below " : "Eats below ") + (int)(Threshold * 100) + (tea ? "% Stature" : "% HP"));
            status.EnableInClassList("warn", warn != null);
            Ui.SetText(change, chosen == null ? "Choose" : "Change");

            if (foods == null) return;
            tiles.Clear();
            tiles.Add(Tile(null, chosenId == null, 0));
            // The chosen food stays listed after it runs out, so you can see why it isn't eating.
            if (chosen != null && !foods.Contains(chosen)) tiles.Add(Tile(chosen, true, 0));
            foreach (var f in foods) tiles.Add(Tile(f, f.Id == chosenId, st.Bank.Count(f.Id)));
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
                HoverCard.Hint(t, tea ? "No tea: don't drink while thieving" : "No food: don't eat in combat");
            }
            else
            {
                t.EnableInClassList("out", count == 0);
                t.Add(ItemIcon.Plain(item, item.Id, "icon-large"));
                t.Add(Ui.Text("×" + Format.Compact(count), "food-tile-count"));
                t.Add(Ui.Text("+" + Format.Compact(Restores(item)), "food-tile-heal"));
                HoverCard.Hint(t, item.Name + (tea ? ": restores " + Format.Whole(item.Stature) + " Stature, " : ": heals " + Format.Whole(item.Heal) + ", ") + Format.Whole(count) + " in bank");
            }
            Ui.OnClick(t, e => Pick(id));
            return t;
        }
    }
}
