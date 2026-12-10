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
    /// Gear window (top-bar breastplate): the slots laid out like a body (head, cape/amulet/ammo, weapon/body/shield,
    /// pocket/legs/pocket, gloves/boots/ring; gold edge when the bank has better),
    /// and for the picked slot what you wear plus every bank item that fits it, with Equip / Take off.
    /// Rules are in <see cref="Game.Equip"/> and <see cref="Gear"/>.
    /// </summary>
    public sealed class GearWindow : Window
    {
        readonly Game game;
        readonly Toasts toasts;
        readonly VisualElement doll, list;
        readonly Dictionary<EquipSlot, VisualElement> cells = new Dictionary<EquipSlot, VisualElement>();

        /// <summary>Where each slot sits on the 3-wide body grid (null = gap).</summary>
        static readonly EquipSlot?[][] Layout =
        {
            new EquipSlot?[] { null, EquipSlot.Head, null },
            new EquipSlot?[] { EquipSlot.Cape, EquipSlot.Amulet, EquipSlot.Ammo },
            new EquipSlot?[] { EquipSlot.Weapon, EquipSlot.Body, EquipSlot.Shield },
            new EquipSlot?[] { EquipSlot.Pocket, EquipSlot.Legs, EquipSlot.Pocket2 },
            new EquipSlot?[] { EquipSlot.Gloves, EquipSlot.Boots, EquipSlot.Ring },
        };

        /// <summary>Connector lines: HLinks[row][i] joins cells i and i+1; VLinks[row][col] joins that row to the next.</summary>
        static readonly bool[][] HLinks =
        {
            new[] { false, false }, new[] { true, true }, new[] { true, true }, new[] { false, false }, new[] { false, false },
        };
        static readonly bool[][] VLinks =
        {
            new[] { false, true, false }, new[] { false, true, false }, new[] { true, true, true }, new[] { true, true, true },
        };
        readonly Label totals;
        readonly Button bestBtn;
        EquipSlot slot = EquipSlot.Weapon;
        long stamp;
        float nextCheck;

        public GearWindow(Game game, Toasts toasts) : base(Art.Skill("gear"), "Gear", "loadout-window")
        {
            this.game = game;
            this.toasts = toasts;
            doll = Ui.Div("loadout-doll");
            for (int r = 0; r < Layout.Length; r++)
            {
                if (r > 0)
                {
                    var links = Ui.Div("row", "loadout-link-row");
                    for (int c = 0; c < 3; c++)
                    {
                        var v = Ui.Div("loadout-link-v");
                        var bar = Ui.Div("loadout-link-line");
                        bar.EnableInClassList("on", VLinks[r - 1][c]);
                        v.Add(bar);
                        links.Add(v);
                    }
                    doll.Add(links);
                }
                var row = Ui.Div("row", "loadout-doll-row");
                for (int c = 0; c < Layout[r].Length; c++)
                {
                    var cell = Layout[r][c];
                    if (c > 0)
                    {
                        var h = Ui.Div("loadout-link-h");
                        h.EnableInClassList("on", HLinks[r][c - 1]);
                        row.Add(h);
                    }
                    var box = Ui.Div(cell == null ? "loadout-slot-gap" : "loadout-slot");
                    if (cell != null)
                    {
                        var pick = cell.Value;
                        box.RegisterCallback<ClickEvent>(e => { slot = pick; Rebuild(); });
                        cells[pick] = box;
                    }
                    row.Add(box);
                }
                doll.Add(row);
            }
            Body.Add(doll);
            var head = Ui.Div("row", "loadout-head");
            totals = Ui.Text("", "dim", "small", "loadout-totals");
            head.Add(totals);
            bestBtn = Ui.Btn("Equip best", () =>
            {
                int n = game.EquipBest();
                toasts.Show(n > 0 ? "Equipped " + n + " better piece" + (n == 1 ? "" : "s") : "You're already wearing your best gear", "toast-info", null, Art.Skill("combat"));
                Rebuild();
            }, "btn-secondary", "btn-small");
            HoverCard.Hint(bestBtn, "Wear the best gear in your bank that your levels allow.");
            head.Add(bestBtn);
            Body.Add(head);
            list = Ui.Div("loadout-list");
            Body.Add(list);
        }

        public override void OnShow() { Rebuild(); }

        void Rebuild() { stamp = 0; nextCheck = 0; Refresh(); }

        public override void Refresh()
        {
            if (!IsOpen || Time.unscaledTime < nextCheck) return;
            nextCheck = Time.unscaledTime + 0.5f;
            var st = game.State;
            var s = new Stamp().Add((long)slot).Add(st.TotalLevel(game.Content));
            foreach (var sl in Gear.Slots) s = s.Add(Gear.Worn(st, sl));
            foreach (var stack in st.Bank.Items)
            {
                var it = game.Content.Item(stack.ItemId);
                if (it != null && it.Equip != null) s = s.Add(it.Id);
            }
            if (!s.Changed(ref stamp)) return;
            Build();
        }

        void Build()
        {
            var c = game.Content;
            var st = game.State;
            var t = Gear.Totals(c, st);
            Ui.SetText(Subtitle, "Accuracy +" + t.Accuracy + "  ·  max hit +" + t.Strength + "  ·  defence +" + t.Defence);
            Ui.SetText(totals, "Max hit " + CombatFormulas.PlayerMaxHit(c, st) + "  ·  every " + Format.Seconds(CombatFormulas.AttackSeconds(c, st)));

            bool better = false;
            foreach (var sl in Gear.Slots)
            {
                VisualElement tab;
                if (!cells.TryGetValue(sl, out tab)) continue;
                tab.Clear();
                var worn = c.Item(Gear.Worn(st, sl));
                var best = game.BestFor(sl);
                bool up = best != null && (worn == null || best.Id != worn.Id);
                better |= up;
                tab.EnableInClassList("selected", sl == slot);
                tab.EnableInClassList("upgrade", up);
                tab.EnableInClassList("empty", worn == null);
                if (worn != null) tab.Add(ItemIcon.Plain(worn, worn.Id, "icon-large"));
                else tab.Add(Ui.Div("gear-slot-empty"));
                tab.Add(Ui.Text(Gear.SlotName(sl), "small", "loadout-slot-name"));
                HoverCard.Hint(tab, (worn != null ? worn.Name : "Empty") + (up ? "\nYou have a " + best.Name + " for this slot" : ""));
            }
            bestBtn.EnableInClassList("btn-primary", better);
            bestBtn.EnableInClassList("btn-secondary", !better);

            list.Clear();
            var wornItem = c.Item(Gear.Worn(st, slot));
            if (wornItem != null) list.Add(Row(wornItem, true));
            var options = new List<ItemDef>();
            foreach (var stack in st.Bank.Items)
            {
                var it = c.Item(stack.ItemId);
                if (it != null && it.Equip != null && Gear.Fits(it.Equip, slot)) options.Add(it);
            }
            string fight = CombatStyle.Of(c, st);
            options.Sort((a, b) => Gear.Score(b.Equip, fight).CompareTo(Gear.Score(a.Equip, fight)));
            foreach (var it in options) list.Add(Row(it, false));
            if (wornItem == null && options.Count == 0)
                list.Add(Ui.Text("Nothing for your " + Gear.SlotName(slot).ToLowerInvariant() + " slot yet. Smith or craft some, or find it on monsters.", "dim", "small", "loadout-hint"));
        }

        VisualElement Row(ItemDef item, bool worn)
        {
            var row = Ui.Div("card", "loadout-row");
            row.EnableInClassList("selected", worn);
            row.Add(ItemIcon.Make(item, item.Id, "icon-large"));
            var col = Ui.Div("loadout-col");
            col.Add(Ui.Text(item.Name + (worn ? "  (worn)" : ""), "loadout-name"));
            string why = worn ? null : game.CanEquip(item.Id);
            col.Add(Ui.Text(Gear.Describe(game.Content, item.Equip).Replace("\n", "  ·  ") + "  ·  " + Gear.Requirement(game.Content, item.Equip), "dim", "small"));
            if (why != null) col.Add(Ui.Text(why, "small", "loadout-why"));
            row.Add(col);
            Button btn;
            if (worn)
                btn = Ui.Btn("Take off", () => { game.Unequip(slot); Rebuild(); }, "btn-ghost", "btn-small");
            else
            {
                string id = item.Id;
                btn = Ui.Btn("Equip", () =>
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
