using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The food you eat in combat or the tea you drink while thieving: a square well with the chosen item and its stack
    /// count, the name with a "HEALS +12" tag and when it eats, and a picker of icon tiles (every food in the bank,
    /// plus "No food"). Rules are in <see cref="Game.SetFood"/> / <see cref="Game.SetTea"/>.
    /// Card mode (the Thieving page's tea card): a dim banner card with your Stature bar, Change and the picker inline.
    /// Window mode (<c>window</c>: the Tea window, <see cref="TeaBar"/>): the same card without its "TEA" header and
    /// minimize button (the window has its own head); the status goes under the name.
    /// Plate mode (the Combat panel): <see cref="Well"/> (tagged FOOD) and <see cref="Line"/> may be placed by the panel;
    /// the well, or <see cref="OpenPicker"/> (the panel's Food button), opens the picker as a <see cref="Popup"/>; the line shows about how many fights of the current
    /// monster the food lasts (<see cref="CombatFormulas.KillsOnFood"/>) while fighting.
    /// </summary>
    public sealed class FoodBox
    {
        /// <summary>Card mode: the card. Plate mode: null (place <see cref="Well"/> and <see cref="Line"/>).</summary>
        public readonly VisualElement Root;
        /// <summary>Plate mode: the clickable well and the "Shrimp HEALS +60 · Eats below 40% HP" line.</summary>
        public readonly VisualElement Well, Line;
        readonly Game game;
        readonly bool tea, plate;
        readonly VisualElement slot, slotArt, picker, tiles;
        readonly Label slotCount, name, healTag, heal, fights, hpText, status;
        readonly Bar hpBar;
        readonly Button change;
        VisualElement popup; // plate mode: the open picker popup
        long stamp, hpStamp, fightsStamp;
        string fightsText; // "~12 fights left" vs the monster you fight; null when not fighting or out of food
        bool fightsWarn;
        float nextFights;

        public FoodBox(Game game, bool tea = false, bool plate = false, bool window = false)
        {
            this.game = game;
            this.tea = tea;
            this.plate = plate;

            slot = Ui.Div("banner-well", "food-slot");
            slotArt = Ui.Div("food-slot-art");
            slot.Add(slotArt);
            slotCount = Ui.Text("", "food-slot-count");
            slot.Add(slotCount);
            Ui.OnClick(slot, e => Toggle());
            name = Ui.Text("", "food-name");
            healTag = Banner.Tag("", "dim", "food-heal-tag");

            if (plate)
            {
                Well = Ui.Div("food-plate-slot");
                Well.Add(slot);
                Well.Add(Banner.Tag("FOOD", "food-plate-tag"));
                HoverCard.Hint(slot, "Choose the food you eat in combat");
                Line = Ui.Div("row", "food-plate-line");
                Line.Add(name);
                Line.Add(healTag);
                status = Ui.Text("", "food-status", "food-plate-status");
                Line.Add(status);
                return;
            }

            Root = Banner.Card("combat-settings", tea ? "tea-box" : "combat-cell", "food-box", "dim");
            if (window)
            {
                Root.AddToClassList("food-box-window");
                status = Ui.Text("", "food-status", "food-window-status");
            }
            else
            {
                // "FOOD  Eats below 50% HP ───": the note is the status (red when not eating or out).
                Root.Add(Banner.Section(tea ? "Tea" : "Food", out status));
                status.AddToClassList("food-status");
                Root.Add(Ui.MinimizeButton(Root, tea ? "min.thieving.tea" : "min.combat.food"));
                Root.AddToClassList("min-corner");
            }

            var main = Ui.Div("row", "food-main", "min-body");
            HoverCard.Hint(slot, tea ? "Choose the tea you drink while thieving" : "Choose the food you eat in combat");
            main.Add(slot);
            var info = Ui.Div("food-info");
            var nameRow = Ui.Div("row", "food-name-row");
            nameRow.Add(name);
            nameRow.Add(healTag);
            info.Add(nameRow);
            if (window) info.Add(status);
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
                ? "Your Stature. Getting caught knocks it down; at 0 you're knocked out for " + (int)PlayerHealth.KnockoutSeconds(game.Content, game.State) + "s. Tea is drunk below the line (" + (int)(Threshold * 100) + "%)"
                : "Your HP. Food is eaten below the line (" + (int)(Threshold * 100) + "%)");
            info.Add(hpBar);
            hpText = Ui.Text("", "food-hp-text");
            info.Add(hpText);
            main.Add(info);
            change = Ui.Btn("Change", Toggle, "food-change");
            main.Add(change);
            Root.Add(main);

            picker = Ui.Div("food-picker", "min-body");
            picker.Add(Ui.Text(tea ? "Choose tea" : "Choose food", "food-picker-title"));
            tiles = Ui.Div("food-tiles");
            picker.Add(tiles);
            Root.Add(picker);
        }

        void Toggle()
        {
            if (plate) { OpenPopup(); return; }
            bool open = !picker.ClassListContains("open");
            picker.EnableInClassList("open", open);
            UiSound.Fold(open);
            change.EnableInClassList("open", open);
            stamp = 0;
            Refresh();
        }

        double Threshold { get { return tea ? GameRules.TeaThreshold : PlayerHealth.AutoEatAt(game.Content, game.State); } }

        /// <summary>What the item restores: HP for food, Stature for tea.</summary>
        int Restores(ItemDef item) { return tea ? item.Stature : item.Heal; }

        string Chosen { get { return tea ? game.State.TeaItemId : game.State.FoodItemId; } }

        /// <summary>Plate mode: the picker as a popup (a snapshot of the bank; picking closes it).</summary>
        void OpenPopup() { OpenPicker(slot); }

        /// <summary>Plate mode: opens the picker popup from <paramref name="from"/> (the Combat panel's Food button).</summary>
        public void OpenPicker(VisualElement from)
        {
            var body = Ui.Div("food-popup-body");
            body.Add(Ui.Text("Eaten below " + (int)(Threshold * 100) + "% HP. Pick one, or No food.", "food-picker-title"));
            var t = Ui.Div("food-tiles");
            FillTiles(t, game.FoodChoices());
            body.Add(t);
            popup = Popup.Open(from, "Choose food", body, "food-popup");
        }

        void Pick(string id)
        {
            if (tea) game.SetTea(id); else game.SetFood(id);
            if (popup != null) { Popup.Dismiss(popup); popup = null; }
            if (picker != null) picker.RemoveFromClassList("open");
            if (change != null) change.RemoveFromClassList("open");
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
            if (plate) return; // the panel's nameplate shows your HP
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
            double max = PlayerHealth.Max(game.Content, st);
            hpBar.Set(PlayerHealth.Current(game.Content, st) / max);
            hpBar.EnableInClassList("low", PlayerHealth.IsLow(game.Content, st)); // the HP bar is red; brighter when low
            if (new Stamp().Add(PlayerHealth.Shown(game.Content, st)).Add(max).Changed(ref hpStamp)) Ui.SetText(hpText, "HP " + Ui.HpText(game.Content, st));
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
            fightsText = kills < 0 ? null : double.IsInfinity(kills) ? "No food needed"
                : "~" + Format.Compact(kills) + (kills == 1 ? " fight" : " fights") + " left";
            fightsWarn = kills >= 0 && !double.IsInfinity(kills) && kills < 10;
            if (plate) return; // RefreshFood puts it in the status line
            Ui.Show(fights, kills >= 0);
            if (kills < 0) return;
            Ui.SetText(fights, fightsText + " vs " + ca.Monster.Name);
            fights.EnableInClassList("warn", fightsWarn);
        }

        void RefreshFood()
        {
            var st = game.State;
            bool open = picker != null && picker.ClassListContains("open");
            string chosenId = Chosen;
            var s = new Stamp().Add(chosenId).Add(st.Bank.Count(chosenId)).Add(open ? 1 : 0).Add(fightsText).Add(fightsWarn);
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
            Ui.SetText(name, chosen != null ? chosen.Name : tea ? "No tea" : "No food");
            Ui.SetText(healTag, chosen != null ? (tea ? "STATURE +" : "HEALS +") + Format.Whole(Restores(chosen)) : "");
            Ui.Show(healTag, chosen != null);
            string warn = chosen == null ? (tea ? "Not drinking" : "Not eating") : have == 0 ? "None left" : null;
            string eats = (tea ? "Drinks below " : "Eats below ") + (int)(Threshold * 100) + (tea ? "% Stature" : "% HP");
            if (plate)
            {
                // "·  ~12 fights left" while fighting with food, else when it eats; red when not eating or running low.
                Ui.SetText(status, "·  " + (warn ?? fightsText ?? eats));
                status.EnableInClassList("warn", warn != null || fightsText != null && fightsWarn);
                return;
            }
            Ui.SetText(heal, chosen != null ? "" : tea ? "Brew tea (Cooking) to restore Stature" : "Pick food to heal in combat");
            Ui.Show(heal, chosen == null);
            Ui.SetText(status, warn ?? eats);
            status.EnableInClassList("warn", warn != null);
            Ui.SetText(change, chosen == null ? "Choose" : "Change");

            if (foods != null) FillTiles(tiles, foods);
        }

        /// <summary>"No food", the chosen one if it ran out (so you can see why it isn't eating), then every food.</summary>
        void FillTiles(VisualElement into, List<ItemDef> foods)
        {
            var st = game.State;
            string chosenId = Chosen;
            var chosen = game.Content.Item(chosenId);
            into.Clear();
            into.Add(Tile(null, chosenId == null, 0));
            if (chosen != null && !foods.Contains(chosen)) into.Add(Tile(chosen, true, 0));
            foreach (var f in foods) into.Add(Tile(f, f.Id == chosenId, st.Bank.Count(f.Id)));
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
                HoverCard.Hint(t, item.Name + (tea ? ": restores " + Format.Whole(item.Stature) + " Stature, " : ": heals " + Format.Whole(PlayerHealth.FoodHeal(game.Content, game.State, item)) + ", ") + Format.Whole(count) + " in bank");
            }
            Ui.OnClick(t, e => Pick(id));
            return t;
        }
    }
}
