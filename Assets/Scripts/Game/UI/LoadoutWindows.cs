using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Rovlem.Util;

namespace Rovlem.Unity.UI
{
    /// <summary>
    /// Food window (top-bar drumstick): every food in the bank as a row (heals, how many), click Choose to make it the
    /// food auto-eaten in combat and thieving, or "No food". Rules are in <see cref="Game.SetFood"/>.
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
            Body.Add(Ui.Text("Food is auto-eaten in combat and thieving when your HP runs low. Cook fish to get more.", "dim", "small", "loadout-hint"));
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
    /// plus every item that fits it. It opens on the set you wear (the one of what you're doing). On the worn loadout
    /// Equip / Take off move gear; on any other they only note it, and it comes out of the bank when that loadout is put on.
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

        /// <summary>"Not in your bank, dropped from the loadout: Bronze Sword, Oak Bow".</summary>
        public static string MissingText(Game game, List<string> missing)
        {
            var names = new List<string>();
            foreach (var id in missing) { var it = game.Content.Item(id); names.Add(it != null ? it.Name : id); }
            return "Not in your bank, dropped from the loadout: " + string.Join(", ", names.ToArray());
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
                : "Saved for " + setName + ": put on when you start " + (key == GearSets.Combat ? "a fight" : "it") + ". Items stay in your bank until then. Pockets are shared.");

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
            if (wornItem != null) list.Add(Row(wornItem, true));
            var options = new List<ItemDef>();
            foreach (var stack in st.Bank.Items)
            {
                var it = c.Item(stack.ItemId);
                if (it != null && (it.Equip != null ? Gear.Fits(it.Equip, slot) : it.Totem != null && Totems.IsPocket(slot))) options.Add(it);
            }
            string fight = CombatStyle.Of(c, st);
            // Gear by score, then totems by bonus (pockets take both).
            options.Sort((a, b) => a.Equip != null && b.Equip != null ? Gear.Score(b.Equip, fight).CompareTo(Gear.Score(a.Equip, fight))
                : a.Equip != null ? -1 : b.Equip != null ? 1 : b.Totem.XpBonus.CompareTo(a.Totem.XpBonus));
            foreach (var it in options) list.Add(Row(it, false));
            if (wornItem == null && options.Count == 0)
                list.Add(Ui.Text("Nothing for your " + Gear.SlotName(slot).ToLowerInvariant() + " slot yet. " + (Totems.IsPocket(slot)
                    ? "Craft totems (Crafting): the whole stack goes in a pocket and boosts your XP." : "Smith or craft some, or find it on monsters."), "dim", "small", "loadout-hint"));
        }

        /// <summary>A loadout you don't wear: the noted item and every item you own (bank or worn) that fits the slot.</summary>
        void BuildSaved(Dictionary<EquipSlot, string> loadout)
        {
            var c = game.Content;
            var st = game.State;
            string savedId;
            var saved = c.Item(loadout.TryGetValue(slot, out savedId) ? savedId : null);
            if (saved != null) list.Add(SavedRow(saved, true));
            var options = new List<ItemDef>();
            var seen = new HashSet<string>();
            if (saved != null) seen.Add(saved.Id);
            foreach (var kv in st.Equipment) Consider(c.Item(kv.Value), options, seen);
            foreach (var stack in st.Bank.Items) Consider(c.Item(stack.ItemId), options, seen);
            string fight = CombatStyle.Of(c, st);
            options.Sort((a, b) => Gear.Score(b.Equip, fight).CompareTo(Gear.Score(a.Equip, fight)));
            foreach (var it in options) list.Add(SavedRow(it, false));
            if (saved == null && options.Count == 0)
                list.Add(Ui.Text("Nothing for your " + Gear.SlotName(slot).ToLowerInvariant() + " slot yet. Smith or craft some, or find it on monsters.", "dim", "small", "loadout-hint"));
        }

        void Consider(ItemDef it, List<ItemDef> options, HashSet<string> seen)
        {
            if (it == null || it.Equip == null || !Gear.Fits(it.Equip, slot) || !seen.Add(it.Id)) return;
            options.Add(it);
        }

        VisualElement SavedRow(ItemDef item, bool saved)
        {
            var row = Ui.Div("card", "loadout-row");
            row.EnableInClassList("selected", saved);
            row.Add(ItemIcon.Make(item, item.Id, "icon-large"));
            var col = Ui.Div("loadout-col");
            col.Add(Ui.Text(item.Name + (saved ? "  (in this loadout)" : ""), "loadout-name"));
            col.Add(Ui.Text(Gear.Describe(game.Content, item.Equip).Replace("\n", "  ·  ") + "  ·  " + Gear.Requirement(game.Content, item.Equip), "dim", "small"));
            string why = saved ? null : game.CanSetLoadoutItem(item.Id, slot);
            if (why != null) col.Add(Ui.Text(why, "small", "loadout-why"));
            row.Add(col);
            string key = Key, id = saved ? null : item.Id;
            int preset = Preset;
            var btn = Ui.Btn(saved ? "Remove" : "Save", () =>
            {
                string reason;
                if (!game.SetLoadoutItem(key, preset, slot, id, out reason)) toasts.Show(reason, "toast-danger");
                Rebuild();
            }, saved ? "btn-ghost" : "btn-primary", "btn-small");
            btn.SetEnabled(why == null);
            row.Add(btn);
            return row;
        }

        VisualElement Row(ItemDef item, bool worn)
        {
            var st = game.State;
            var stack = worn ? Totems.Stack(st, slot) : null;
            long have = item.Totem != null ? (worn ? (stack != null ? stack.Count : 1) : st.Bank.Count(item.Id)) : 0;
            var row = Ui.Div("card", "loadout-row");
            row.EnableInClassList("selected", worn);
            row.Add(ItemIcon.Make(item, item.Id, "icon-large"));
            var col = Ui.Div("loadout-col");
            col.Add(Ui.Text((item.Totem != null ? Format.Whole(have) + " × " : "") + item.Name + (worn ? (item.Totem != null ? "  (pocketed)" : "  (worn)") : ""), "loadout-name"));
            string why = worn ? null : game.CanEquip(item.Id, slot);
            string desc;
            if (item.Totem == null) desc = Gear.Describe(game.Content, item.Equip).Replace("\n", "  ·  ") + "  ·  " + Gear.Requirement(game.Content, item.Equip);
            else
            {
                desc = Totems.Describe(item.Totem) + " each";
                if (stack != null)
                {
                    bool active = Totems.ActiveSlot(game.Content, st, item.Totem.Kind) == slot;
                    desc += "  ·  " + Format.Whole(stack.Charges) + " left on the current one" + (active ? "" : "  ·  waiting: pocket 1's totem goes first");
                }
                else if (!worn)
                {
                    var here = game.Content.Item(Gear.Worn(st, slot));
                    var hereStack = Totems.Stack(st, slot);
                    if (here != null && here.Id == item.Id) desc += "  ·  adds to this pocket";
                    else if (hereStack != null && Totems.Refund(game.Content, st, slot) < hereStack.Count) desc += "  ·  swaps out the " + here.Name + " (the started one is used up)";
                }
            }
            col.Add(Ui.Text(desc, "dim", "small"));
            if (why != null) col.Add(Ui.Text(why, "small", "loadout-why"));
            row.Add(col);
            Button btn;
            if (worn)
                btn = Ui.Btn("Take off", () => { game.Unequip(slot); Rebuild(); }, "btn-ghost", "btn-small");
            else
            {
                string id = item.Id;
                btn = Ui.Btn(item.Totem != null ? "Pocket all" : "Equip", () =>
                {
                    string reason;
                    if (!game.Equip(id, slot, out reason)) toasts.Show(reason, "toast-danger");
                    Rebuild();
                }, "btn-primary", "btn-small");
                btn.SetEnabled(why == null);
            }
            row.Add(btn);
            return row;
        }
    }
}
