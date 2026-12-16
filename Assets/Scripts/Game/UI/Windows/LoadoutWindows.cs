using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Food window (top-bar drumstick): every food in the bank as a dim banner row (well, name, heals and how many), click
    /// Choose to make it the food auto-eaten in combat, or "No food". The chosen row gets the gold edge.
    /// Rules are in <see cref="Game.SetFood"/>.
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
            Body.Add(Banner.Section("Your food", "auto-eaten in combat", "loadout-section"));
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
            if (chosen != null && !foods.Contains(chosen)) list.Add(Row(chosen, chosen.Name, "Heals " + Format.Whole(PlayerHealth.FoodHeal(game.Content, st, chosen)) + "  ·  none left", true));
            foreach (var f in foods)
                list.Add(Row(f, f.Name, "Heals " + Format.Whole(PlayerHealth.FoodHeal(game.Content, st, f)) + "  ·  ×" + Format.Compact(st.Bank.Count(f.Id)), f.Id == st.FoodItemId));
        }

        VisualElement Row(ItemDef item, string name, string detail, bool selected)
        {
            var row = Banner.DimCard("loadout-row");
            // The chosen one: the full gold edge (a plain banner card) instead of the dim one.
            row.EnableInClassList("muted", !selected);
            row.Add(item != null ? Banner.Well(ItemIcon.Make(item, item.Id, "icon-large"), "loadout-well") : Loadouts.EmptyWell());
            var col = Ui.Div("loadout-col");
            var head = Ui.Div("row", "loadout-name-row");
            head.Add(Ui.Text(name, "loadout-name"));
            if (selected) head.Add(Banner.Tag("EATING", "dim", "loadout-tag"));
            col.Add(head);
            col.Add(Ui.Text(detail, "dim", "small", "loadout-line"));
            row.Add(col);
            string id = item != null ? item.Id : null;
            var btn = Ui.Btn(selected ? "Selected" : "Choose", () => { game.SetFood(id); stamp = 0; nextCheck = 0; Refresh(); },
                selected ? "btn-secondary" : "btn-primary", "btn-small");
            btn.SetEnabled(!selected);
            row.Add(btn);
            return row;
        }
    }

    /// <summary>Parts the two loadout windows share.</summary>
    static class Loadouts
    {
        /// <summary>An empty well with a faint mark (no food, an empty slot).</summary>
        public static VisualElement EmptyWell()
        {
            var w = Ui.Div("banner-well", "loadout-well", "empty");
            w.Add(Ui.Div("loadout-empty-mark"));
            return w;
        }
    }

    /// <summary>
    /// Gear window (top-bar breastplate): square chips per gear set (Combat and each skill, <see cref="GearSets"/>; a gold ◆
    /// on the worn one), a segmented control for its 3 loadouts, the slots laid out like a body in a deep well
    /// (<see cref="GearDoll"/>), four stat boxes, and for the picked slot what the loadout has there
    /// (a dim banner row with WORN / IN LOADOUT / POCKETED, Take off / Remove, and "You have a better X"); an empty slot
    /// also lists every bank item that fits it (best first) with Equip. It opens on the shown skill's set, else the last skill visited or equipped into (GameScreen.OpenGear).
    /// Rules are in <see cref="Game.Equip"/>, <see cref="Game.SetLoadoutItem"/> and <see cref="Gear"/>.
    /// </summary>
    public sealed class GearWindow : Window
    {
        readonly Game game;
        readonly Toasts toasts;
        readonly GearDoll doll;
        readonly VisualElement list, setRow;
        readonly Dictionary<string, VisualElement> setChips = new Dictionary<string, VisualElement>();
        readonly Button[] presetChips = new Button[GearSets.PresetCount];

        readonly Label maxHit, speed, accuracy, defence;
        EquipSlot slot = EquipSlot.Weapon;
        // The set shown; null = the one you wear (follows what you're doing).
        string viewKey;
        long stamp;
        float nextCheck;

        public GearWindow(Game game, Toasts toasts) : base(Art.Skill("gear"), "Gear", "loadout-window")
        {
            this.game = game;
            this.toasts = toasts;
            Card.AddToClassList("gear-window");

            // Sets: square icon-only chips (the skill's icon, its name on hover); the worn one has a gold ◆ on its top edge.
            var setScroll = new Carousel("gear-set-scroll");
            setScroll.SetHorizontal(true);
            setRow = Ui.Div("gear-set-row");
            foreach (var key in GearSets.Keys(game.Content))
            {
                var k = key;
                var chip = Ui.Div("banner-chip", "gear-set-chip");
                chip.Add(Banner.Diamond());
                chip.Add(Art.Sprite(Art.Skill(k), Art.Px1, GearSets.Name(game.Content, k), "gear-set-icon"));
                HoverCard.Hint(chip, GearSets.Name(game.Content, k));
                Ui.OnClick(chip, e => { if (!setScroll.Dragged) { viewKey = k == game.WornGearSet ? null : k; Rebuild(); } });
                setChips[k] = chip;
                setRow.Add(chip);
            }
            setScroll.Add(setRow);
            Body.Add(setScroll);

            // [Loadout 1|Loadout 2|Loadout 3], centred
            var presetRow = Ui.Div("row", "gear-loadout-row");
            var seg = Banner.Seg("gear-presets");
            for (int i = 0; i < GearSets.PresetCount; i++)
            {
                int index = i;
                var chip = new Button(() => PickPreset(index)) { text = GearSets.PresetName(i) };
                chip.AddToClassList("seg-btn");
                chip.AddToClassList("gear-preset-chip");
                presetChips[i] = chip;
                seg.Add(chip);
            }
            presetRow.Add(seg);
            Body.Add(presetRow);

            doll = new GearDoll(pick => { slot = pick; Rebuild(); });
            Body.Add(doll.Root);

            // Totals: four stat boxes.
            var totals = Ui.Div("row", "gear-totals");
            maxHit = Stat(totals, "MAX HIT", "Your biggest hit with this gear.");
            speed = Stat(totals, "SPEED", "Time between your attacks.");
            accuracy = Stat(totals, "ACCURACY", "Accuracy bonus from your gear.");
            defence = Stat(totals, "DEFENCE", "Defence bonus from your gear.");
            Body.Add(totals);

            list = Ui.Div("loadout-list");
            Body.Add(list);
        }

        /// <summary>A stat box (value over caps label); also the Combat panel's Gear popup.</summary>
        internal static Label Stat(VisualElement parent, string caps, string hint)
        {
            var box = Ui.Div("gear-stat");
            var value = Ui.Text("", "gear-stat-value");
            box.Add(value);
            box.Add(Ui.Text(caps, "gear-stat-label"));
            HoverCard.Hint(box, hint);
            parent.Add(box);
            return value;
        }

        /// <summary>The set shown.</summary>
        string Key { get { return viewKey ?? game.WornGearSet ?? game.CombatSet; } }
        int Preset { get { return game.GearSet(Key).Active; } }
        bool Worn { get { return Key == game.WornGearSet; } }

        public override void OnShow() { viewKey = null; Rebuild(); }

        /// <summary>Select a slot (the top bar's totem chips open their pocket).</summary>
        public void Pick(EquipSlot pick) { slot = pick; Rebuild(); }

        /// <summary>Show a set's loadouts (the top-bar Gear button opens the shown skill's, or the last one used).</summary>
        public void ShowSet(string key) { viewKey = key == game.WornGearSet ? null : key; Rebuild(); }

        /// <summary>Show a set at a slot (the Combat panel's Gear popup opens the combat set).</summary>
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
                if (it != null && (it.Equip != null || it.Totem != null)) s = s.Add(it.Id).Add(stack.Count);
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
                kv.Value.EnableInClassList("equipped", kv.Key == game.WornGearSet);
                HoverCard.Hint(kv.Value, GearSets.Name(c, kv.Key) + " gear" + (kv.Key == game.WornGearSet ? " (wearing now)" : "")
                    + "\nPut on when you start " + (GearSets.IsCombat(kv.Key) ? "a " + GearSets.Name(c, kv.Key) + " fight" : GearSets.Name(c, kv.Key)) + ".");
            }
            for (int i = 0; i < presetChips.Length; i++)
            {
                presetChips[i].EnableInClassList("selected", i == preset);
                HoverCard.Hint(presetChips[i], worn ? (i == preset ? "Wearing this loadout" : "Wear this loadout now")
                    : (i == preset ? "Put on next time you start " + setName : "Use this loadout for " + setName));
            }
            Ui.SetText(Subtitle, worn ? "Wearing " + setName + " " + GearSets.PresetName(preset)
                : setName + " " + GearSets.PresetName(preset) + "  ·  not worn");
            string setText = worn
                ? "You're wearing your " + setName + " gear. Changes here save to " + GearSets.PresetName(preset).ToLowerInvariant() + "."
                : "Saved for " + setName + ": put on when you start " + (GearSets.IsCombat(key) ? "a " + setName + " fight" : "it") + ". Its items are held here, out of your bank. Pockets are shared.";
            HoverCard.Hint(Subtitle, setText);

            // A set you don't wear is shown as if worn (Game.PreviewGearSet): slots, upgrade marks, totals and the
            // "you have a better one" line.
            ItemDef upgrade = null;
            game.PreviewGearSet(key, () =>
            {
                var t = Gear.Totals(c, st);
                Ui.SetText(maxHit, CombatFormulas.PlayerMaxHit(c, st).ToString());
                Ui.SetText(speed, Format.Seconds(CombatFormulas.AttackSeconds(c, st)));
                Ui.SetText(accuracy, "+" + t.Accuracy);
                Ui.SetText(defence, "+" + t.Defence);
                doll.Fill(game, slot, null);
                var best = game.BestFor(slot);
                var now = c.Item(Gear.Worn(st, slot));
                if (best != null && (now == null || best.Id != now.Id)) upgrade = best;
            });
            var loadout = game.GearSet(key).Presets[preset];

            list.Clear();
            bool inSet = GearSets.InSet(slot);
            // A set you don't wear: say which skill's loadouts you're editing (the full why is the subtitle's hover text).
            if (!worn && inSet) list.Add(Ui.Text("Currently editing " + setName + " skill's loadouts", "gear-set-box"));
            Label _;
            list.Add(Banner.Kicker((Gear.SlotName(slot) + " slot").ToUpperInvariant(), out _, "loadout-section"));
            if (!worn && inSet) { BuildSaved(loadout, upgrade); return; }
            var wornItem = c.Item(Gear.Worn(st, slot));
            if (wornItem != null) { list.Add(Row(wornItem, upgrade)); return; }
            list.Add(EmptyHint(upgrade));
            BankChoices(upgrade);
        }

        /// <summary>An empty slot: every bank item that fits it (best first), with Equip, or why it can't go on yet.</summary>
        void BankChoices(ItemDef best)
        {
            var c = game.Content;
            var st = game.State;
            string key = Key;
            int preset = Preset;
            bool held = !Worn && GearSets.InSet(slot);
            var choices = new List<ItemDef>();
            var counts = new Dictionary<string, long>();
            foreach (var stack in st.Bank.Items)
            {
                var it = c.Item(stack.ItemId);
                if (it == null || stack.Count <= 0 || counts.ContainsKey(it.Id)) continue;
                bool fits = it.Totem != null ? Totems.IsPocket(slot) : it.Equip != null && Gear.Fits(it.Equip, slot);
                if (!fits || (it.Equip != null && GearSets.InSet(slot) && Outfits.WrongSet(c, it.Id, key) != null)) continue;
                counts[it.Id] = stack.Count;
                choices.Add(it);
            }
            if (best != null) { int i = choices.FindIndex(x => x.Id == best.Id); if (i > 0) { choices.RemoveAt(i); choices.Insert(0, best); } }
            Label _;
            list.Add(Banner.Kicker("IN YOUR BANK", out _, "loadout-section"));
            if (choices.Count == 0) { list.Add(Ui.Text("Nothing in your bank goes here.", "dim", "small", "loadout-bank-empty")); return; }
            foreach (var it in choices)
            {
                var item = it;
                string why = item.Totem != null ? game.CanPocketTotem(item.Id, slot)
                    : held ? game.CanSetLoadoutItem(key, item.Id, slot) : game.CanEquip(item.Id, slot);
                string line = item.Totem != null ? Totems.Describe(item.Totem) + " each" : Gear.ItemLine(c, item);
                VisualElement col;
                var row = ItemRow(item, best != null && best.Id == item.Id ? "BEST" : "IN BANK", counts[item.Id], line, out col);
                if (why != null) { col.Add(Ui.Text(why, "small", "slot-picker-why")); row.AddToClassList("locked"); }
                var equip = Ui.Btn("Equip", () =>
                {
                    string reason;
                    bool ok = item.Totem != null ? game.PocketTotem(item.Id, slot, out reason) : held ? game.SetLoadoutItem(key, preset, slot, item.Id, out reason) : game.Equip(item.Id, slot, out reason);
                    if (!ok) toasts.Show(reason, "toast-danger");
                    Rebuild();
                }, "btn-small");
                equip.SetEnabled(why == null);
                row.Add(equip);
                list.Add(row);
            }
        }

        /// <summary>A loadout you don't wear: the item it holds (Remove sends it back to the bank).</summary>
        void BuildSaved(Dictionary<EquipSlot, string> loadout, ItemDef upgrade)
        {
            string savedId;
            var saved = game.Content.Item(loadout.TryGetValue(slot, out savedId) ? savedId : null);
            if (saved != null) { list.Add(SavedRow(saved, upgrade)); return; }
            list.Add(EmptyHint(upgrade));
            BankChoices(upgrade);
        }

        /// <summary>An empty slot: an empty well and where gear comes from.</summary>
        VisualElement EmptyHint(ItemDef upgrade)
        {
            var box = Ui.Div("loadout-row", "loadout-empty");
            box.Add(Loadouts.EmptyWell());
            var col = Ui.Div("loadout-col");
            col.Add(Ui.Text(("Nothing equipped in " + Gear.SlotName(slot) + " slot").ToUpperInvariant(), "dim", "loadout-empty-text"));
            AddUpgrade(col, upgrade);
            box.Add(col);
            return box;
        }

        /// <summary>A dim banner row: well, name with its tag, the item line, then the action.</summary>
        static VisualElement ItemRow(ItemDef item, string tag, long count, string line, out VisualElement col)
        {
            var row = Banner.DimCard("loadout-row");
            var well = Banner.Well(ItemIcon.Make(item, item.Id, "icon-large"), "loadout-well");
            if (count > 1) well.Add(Ui.Text("×" + Format.Compact(count), "loadout-well-count"));
            row.Add(well);
            col = Ui.Div("loadout-col");
            var head = Ui.Div("row", "loadout-name-row");
            head.Add(Ui.Text(item.Name, "loadout-name"));
            head.Add(Banner.Tag(tag, "dim", "loadout-tag"));
            col.Add(head);
            col.Add(Ui.Text(line, "dim", "small", "loadout-line"));
            row.Add(col);
            return row;
        }

        /// <summary>"◆ You have an Iron sword for this slot" (the bank has better; the bank puts it on).</summary>
        static void AddUpgrade(VisualElement col, ItemDef upgrade)
        {
            if (upgrade == null) return;
            var up = Ui.Div("row", "loadout-upgrade");
            up.Add(Banner.Gem("loadout-upgrade-gem"));
            up.Add(Ui.Text("You have " + ("aeiouAEIOU".IndexOf(upgrade.Name[0]) >= 0 ? "an " : "a ") + upgrade.Name + " for this slot", "loadout-upgrade-text"));
            col.Add(up);
        }

        VisualElement SavedRow(ItemDef item, ItemDef upgrade)
        {
            VisualElement col;
            var row = ItemRow(item, "IN LOADOUT", 0, Gear.ItemLine(game.Content, item), out col);
            AddUpgrade(col, upgrade);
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
        VisualElement Row(ItemDef item, ItemDef upgrade)
        {
            var st = game.State;
            var stack = Totems.Stack(st, slot);
            long have = item.Totem != null ? (stack != null ? stack.Count : 1) : 0;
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
            VisualElement col;
            var row = ItemRow(item, item.Totem != null ? "POCKETED" : "WORN", have, desc, out col);
            AddUpgrade(col, upgrade);
            var off = Ui.Btn("Take off", () => { game.Unequip(slot); Rebuild(); }, "btn-ghost", "btn-small");
            HoverCard.Hint(off, "Back to your bank");
            row.Add(off);
            return row;
        }
    }
}
