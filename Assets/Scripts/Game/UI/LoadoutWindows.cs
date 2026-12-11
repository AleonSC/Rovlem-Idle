using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Rovlem.Util;

namespace Rovlem.Unity.UI
{
    /// <summary>
    /// Food window (top-bar drumstick): every food in the bank as a row (heals, how many), click Choose to make it the
    /// food auto-eaten in combat, or "No food". Rules are in <see cref="Game.SetFood"/>.
    /// </summary>
    public sealed class FoodWindow : Window
    {
        readonly Game game;
        readonly VisualElement list;
        long stamp;
        float nextCheck;

        public FoodWindow(Game game) : base(Art.Skill("food"), "Food", "loadout-window")
        {
            this.game = game;
            list = Ui.Div("loadout-list");
            Body.Add(list);
            Body.Add(Ui.Text("Food is auto-eaten in combat when your HP runs low (thieving uses tea instead). Cook fish to get more.", "dim", "small", "loadout-hint"));
        }

        public override void OnShow() { stamp = 0; nextCheck = 0; Refresh(); }

        public override void Refresh()
        {
            if (!IsOpen || Time.unscaledTime < nextCheck) return;
            nextCheck = Time.unscaledTime + 0.5f;
            var st = game.State;
            var foods = game.FoodChoices();
            var s = new Stamp().Add(st.FoodItemId).Add(st.Bank.Count(st.FoodItemId));
            foreach (var f in foods) s = s.Add(f.Id).Add(st.Bank.Count(f.Id));
            if (!s.Changed(ref stamp)) return;

            Ui.SetText(Subtitle, Ui.FoodText(game) ?? "No food chosen");
            list.Clear();
            list.Add(Row(null, "No food", "Don't eat in combat", st.FoodItemId == null));
            var chosen = game.Content.Item(st.FoodItemId);
            // The chosen food stays listed after it runs out, so you can see why it isn't eating.
            if (chosen != null && !foods.Contains(chosen)) list.Add(Row(chosen, chosen.Name, "Heals " + chosen.Heal + "  ·  none left", true));
            foreach (var f in foods)
                list.Add(Row(f, f.Name, "Heals " + f.Heal + "  ·  ×" + Format.Compact(st.Bank.Count(f.Id)), f.Id == st.FoodItemId));
        }

        VisualElement Row(ItemDef item, string name, string detail, bool selected)
        {
            var row = Ui.Div("card", "loadout-row");
            row.EnableInClassList("selected", selected);
            if (item != null) row.Add(ItemIcon.Make(item, item.Id, "icon-large"));
            else row.Add(Ui.Div("loadout-none"));
            var col = Ui.Div("loadout-col");
            col.Add(Ui.Text(name, "loadout-name"));
            col.Add(Ui.Text(detail, "dim", "small"));
            row.Add(col);
            string id = item != null ? item.Id : null;
            var btn = Ui.Btn(selected ? "Selected" : "Choose", () => { game.SetFood(id); stamp = 0; nextCheck = 0; Refresh(); },
                selected ? "btn-secondary" : "btn-primary", "btn-small");
            btn.SetEnabled(!selected);
            row.Add(btn);
            return row;
        }
    }

    /// <summary>
    /// Gear window (top-bar breastplate): a chip per gear set (Combat and each skill, <see cref="GearSets"/>) and its 3
    /// loadouts, the slots laid out like a body (<see cref="GearDoll"/>), and for the picked slot what the loadout has
    /// there, with Take off / Remove. Gear goes on from the bank, not here. It opens on the set you wear.
    /// Rules are in <see cref="Game.Equip"/>, <see cref="Game.SetLoadoutItem"/> and <see cref="Gear"/>.
    /// </summary>
    public sealed class GearWindow : Window
    {
        readonly Game game;
        readonly Toasts toasts;
        readonly GearDoll doll;
        readonly VisualElement list, setRow, presetRow;
        readonly Dictionary<string, VisualElement> setChips = new Dictionary<string, VisualElement>();
        readonly VisualElement[] presetChips = new VisualElement[GearSets.PresetCount];
        readonly Label setLine;

        readonly Label totals;
        readonly Button bestBtn;
        EquipSlot slot = EquipSlot.Weapon;
        // The set shown; null = the one you wear (follows what you're doing).
        string viewKey;
        long stamp;
        float nextCheck;

        public GearWindow(Game game, Toasts toasts) : base(Art.Skill("gear"), "Gear", "loadout-window")
        {
            this.game = game;
            this.toasts = toasts;
            var setScroll = new Carousel("gear-set-scroll");
            setScroll.SetHorizontal(true);
            setRow = Ui.Div("chip-row");
            foreach (var key in GearSets.Keys(game.Content))
            {
                var k = key;
                var chip = Ui.Div("chip", "gear-set-chip");
                chip.Add(Art.Sprite(Art.Skill(k), Art.Px1, GearSets.Name(game.Content, k), "chip-icon"));
                chip.Add(Ui.Text(GearSets.Name(game.Content, k), "chip-label"));
                chip.RegisterCallback<ClickEvent>(e => { if (!setScroll.Dragged) { viewKey = k == game.WornGearSet ? null : k; Rebuild(); } });
                setChips[k] = chip;
                setRow.Add(chip);
            }
            setScroll.Add(setRow);
            Body.Add(setScroll);
            presetRow = Ui.Div("chip-row", "gear-preset-row");
            for (int i = 0; i < GearSets.PresetCount; i++)
            {
                int index = i;
                var chip = Ui.Btn(GearSets.PresetName(i), () => PickPreset(index), "chip", "gear-preset-chip");
                presetChips[i] = chip;
                presetRow.Add(chip);
            }
            Body.Add(presetRow);
            setLine = Ui.Text("", "dim", "small", "loadout-hint", "gear-set-line");
            Body.Add(setLine);
            doll = new GearDoll(pick => { slot = pick; Rebuild(); });
            Body.Add(doll.Root);
            var head = Ui.Div("row", "loadout-head");
            totals = Ui.Text("", "dim", "small", "loadout-totals");
            head.Add(totals);
            bestBtn = Ui.Btn("Equip best", () =>
            {
                int n = game.EquipBest(Key);
                toasts.Show(n > 0 ? "Equipped " + n + " better piece" + (n == 1 ? "" : "s") : "You're already wearing your best gear", "toast-info", null, Art.Skill("combat"));
                Rebuild();
            }, "btn-secondary", "btn-small");
            HoverCard.Hint(bestBtn, "Wear the best gear in your bank that your levels allow.");
            head.Add(bestBtn);
            Body.Add(head);
            list = Ui.Div("loadout-list");
            Body.Add(list);
        }

        /// <summary>The set shown.</summary>
        string Key { get { return viewKey ?? game.WornGearSet ?? GearSets.Combat; } }
        int Preset { get { return game.GearSet(Key).Active; } }
        bool Worn { get { return Key == game.WornGearSet; } }

        public override void OnShow() { viewKey = null; Rebuild(); }

        /// <summary>Select a slot (the top bar's totem chips open their pocket).</summary>
        public void Pick(EquipSlot pick) { slot = pick; Rebuild(); }

        /// <summary>Show a set at a slot (the Combat panel's Equipment card opens the combat set).</summary>
        public void Show(string key, EquipSlot pick) { viewKey = key == game.WornGearSet ? null : key; slot = pick; Rebuild(); }

        void PickPreset(int index)
        {
            bool worn = Worn;
            var missing = game.SetActiveLoadout(Key, index);
            if (missing.Count > 0) toasts.Show(MissingText(game, missing), "toast-danger");
            else if (worn) toasts.Show("Wearing " + GearSets.Name(game.Content, Key) + " " + GearSets.PresetName(index).ToLowerInvariant(), "toast-info", null, Art.Skill(Key));
            Rebuild();
        }

        /// <summary>"Can't wear these, back to your bank: Bronze Sword, Oak Bow".</summary>
        public static string MissingText(Game game, List<string> missing)
        {
            var names = new List<string>();
            foreach (var id in missing) { var it = game.Content.Item(id); names.Add(it != null ? it.Name : id); }
            return "Can't wear these, back to your bank: " + string.Join(", ", names.ToArray());
        }

        void Rebuild() { stamp = 0; nextCheck = 0; Refresh(); }

        public override void Refresh()
        {
            if (!IsOpen || Time.unscaledTime < nextCheck) return;
            nextCheck = Time.unscaledTime + 0.5f;
            var st = game.State;
            var s = new Stamp().Add((long)slot).Add(st.TotalLevel(game.Content)).Add(Key).Add(game.WornGearSet).Add(Preset);
            foreach (var sl in Gear.Slots) s = s.Add(Gear.Worn(st, sl));
            foreach (var kv in game.GearSet(Key).Presets[Preset]) s = s.Add((long)kv.Key).Add(kv.Value);
            foreach (var sl in Totems.PocketSlots) { var t = Totems.Stack(st, sl); if (t != null) s = s.Add(t.Count).Add((long)t.Charges); }
            foreach (var stack in st.Bank.Items)
            {
                var it = game.Content.Item(stack.ItemId);
                if (it != null && (it.Equip != null || it.Totem != null)) s = s.Add(it.Id).Add(it.Totem != null ? stack.Count : 0);
            }
            if (!s.Changed(ref stamp)) return;
            Build();
        }

        void Build()
        {
            var c = game.Content;
            var st = game.State;
            string key = Key;
            int preset = Preset;
            bool worn = Worn;
            string setName = GearSets.Name(c, key);
            foreach (var kv in setChips)
            {
                kv.Value.EnableInClassList("selected", kv.Key == key);
                kv.Value.EnableInClassList("worn", kv.Key == game.WornGearSet);
                HoverCard.Hint(kv.Value, GearSets.Name(c, kv.Key) + " gear" + (kv.Key == game.WornGearSet ? " (wearing now)" : "")
                    + "\nPut on when you start " + (kv.Key == GearSets.Combat ? "a fight" : GearSets.Name(c, kv.Key)) + ".");
            }
            for (int i = 0; i < presetChips.Length; i++)
            {
                presetChips[i].EnableInClassList("selected", i == preset);
                HoverCard.Hint(presetChips[i], worn ? (i == preset ? "Wearing this loadout" : "Wear this loadout now")
                    : (i == preset ? "Put on next time you start " + setName : "Use this loadout for " + setName));
            }
            Ui.SetText(Subtitle, setName + "  ·  " + GearSets.PresetName(preset) + (worn ? "  ·  wearing" : ""));
            Ui.SetText(setLine, worn
                ? "You're wearing your " + setName + " gear. Changes here save to " + GearSets.PresetName(preset).ToLowerInvariant() + "."
                : "Saved for " + setName + ": put on when you start " + (key == GearSets.Combat ? "a fight" : "it") + ". Its items are held here, out of your bank. Pockets are shared.");

            // A set you don't wear is shown as if worn (Game.PreviewGearSet): slots, upgrade glows and combat totals.
            bool better = false;
            game.PreviewGearSet(key, () =>
            {
                var t = Gear.Totals(c, st);
                Ui.SetText(totals, "Max hit " + CombatFormulas.PlayerMaxHit(c, st) + "  ·  every " + Format.Seconds(CombatFormulas.AttackSeconds(c, st))
                    + "  ·  acc +" + t.Accuracy + "  ·  def +" + t.Defence);
                better = doll.Fill(game, slot, null);
            });
            var loadout = game.GearSet(key).Presets[preset];
            bestBtn.EnableInClassList("btn-primary", better);
            bestBtn.EnableInClassList("btn-secondary", !better);

            list.Clear();
            if (!worn && GearSets.InSet(slot)) { BuildSaved(loadout); return; }
            var wornItem = c.Item(Gear.Worn(st, slot));
            list.Add(wornItem != null ? Row(wornItem) : EmptyHint());
        }

        /// <summary>A loadout you don't wear: the item it holds (Remove sends it back to the bank).</summary>
        void BuildSaved(Dictionary<EquipSlot, string> loadout)
        {
            string savedId;
            var saved = game.Content.Item(loadout.TryGetValue(slot, out savedId) ? savedId : null);
            list.Add(saved != null ? SavedRow(saved) : EmptyHint());
        }

        VisualElement EmptyHint()
        {
            return Ui.Text("Nothing in your " + Gear.SlotName(slot).ToLowerInvariant() + " slot. Equip gear from the bank.", "dim", "small", "loadout-hint");
        }

        VisualElement SavedRow(ItemDef item)
        {
            var row = Ui.Div("card", "loadout-row", "selected");
            row.Add(ItemIcon.Make(item, item.Id, "icon-large"));
            var col = Ui.Div("loadout-col");
            col.Add(Ui.Text(item.Name + "  (in this loadout)", "loadout-name"));
            col.Add(Ui.Text(Gear.ItemLine(game.Content, item), "dim", "small"));
            row.Add(col);
            string key = Key;
            int preset = Preset;
            row.Add(Ui.Btn("Remove", () =>
            {
                string reason;
                if (!game.SetLoadoutItem(key, preset, slot, null, out reason)) toasts.Show(reason, "toast-danger");
                Rebuild();
            }, "btn-ghost", "btn-small"));
            return row;
        }

        /// <summary>What's worn in the slot (a totem pocket shows its stack and charges).</summary>
        VisualElement Row(ItemDef item)
        {
            var st = game.State;
            var stack = Totems.Stack(st, slot);
            long have = item.Totem != null ? (stack != null ? stack.Count : 1) : 0;
            var row = Ui.Div("card", "loadout-row", "selected");
            row.Add(ItemIcon.Make(item, item.Id, "icon-large"));
            var col = Ui.Div("loadout-col");
            col.Add(Ui.Text((item.Totem != null ? Format.Whole(have) + " × " : "") + item.Name + (item.Totem != null ? "  (pocketed)" : "  (worn)"), "loadout-name"));
            string desc;
            if (item.Totem == null) desc = Gear.ItemLine(game.Content, item);
            else
            {
                desc = Totems.Describe(item.Totem) + " each";
                if (stack != null)
                {
                    bool active = Totems.ActiveSlot(game.Content, st, item.Totem.Kind) == slot;
                    desc += "  ·  " + Format.Whole(stack.Charges) + " left on the current one" + (active ? "" : "  ·  waiting: pocket 1's totem goes first");
                }
            }
            col.Add(Ui.Text(desc, "dim", "small"));
            row.Add(col);
            row.Add(Ui.Btn("Take off", () => { game.Unequip(slot); Rebuild(); }, "btn-ghost", "btn-small"));
            return row;
        }
    }
}
