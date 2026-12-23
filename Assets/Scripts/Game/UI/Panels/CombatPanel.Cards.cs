using System;
using System.Collections.Generic;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The Combat panel's parts around the fight: the Gear popup (the 3 loadouts of the style you fight with, Core
    /// <see cref="GearSets"/>: tabs, Wear, stats, the doll with a slot picker from the bank), your nameplate on the scene
    /// (HP with the eat line, swing, ward/Barrage) and the Rotation popup's body (the ability rotation with its
    /// cooldowns, Core <see cref="Abilities"/>).
    /// </summary>
    public sealed partial class CombatPanel
    {
        // ---- Equipment: loadout tabs, the "Wearing / Editing" line, the Wear button ----
        readonly Button[] loadoutTabs = new Button[GearSets.PresetCount];
        readonly VisualElement[] loadoutTabIcons = new VisualElement[GearSets.PresetCount];
        Label loadoutTitle, loadoutNote, loadoutLine;
        VisualElement loadoutIcon;
        Button wearBtn;
        /// <summary>The loadout tab shown; -1 = the style's active one. Back to -1 when the style changes.</summary>
        int viewPreset = -1;
        string viewStyle;
        long loadoutStamp;
        readonly Action<string> openSkill;

        // ---- Your bar: the rotation strip ----
        const int RotationCells = 5;
        VisualElement rotationBox;
        readonly VisualElement[] rotCells = new VisualElement[RotationCells], rotIcons = new VisualElement[RotationCells];
        readonly Label[] rotTimes = new Label[RotationCells], rotNames = new Label[RotationCells];
        Label dpsText, rotNextText, stanceTitle;
        long rotationStamp;
        readonly List<AbilityDef> rotation = new List<AbilityDef>();

        // ---- Your bar: HP, swing, your state ----
        Bar youHp, youSwing;
        VisualElement youEat; // the auto-eat line on your HP bar (Watchful moves it)
        double youEatAt = -1;
        Label youHpText, youTag, eatText;
        VisualElement eatIcon;
        Button eatBtn;
        long youStamp, eatStamp;

        // ---- The Gear popup (opened from the loadout bar) ----
        VisualElement gearBody;

        string CombatKey { get { return game.CombatSet; } }
        int ViewPreset { get { return viewPreset >= 0 ? viewPreset : game.GearSet(CombatKey).Active; } }

        /// <summary>"⚔ MELEE LOADOUTS · 3 per style", three tabs (weapon icon, name, ◆ on the one you fight in), then
        /// "Wearing Melee Loadout 1" or "Editing Loadout 2 · you wear Loadout 1 [Wear]".</summary>
        void BuildLoadoutTabs(VisualElement gear)
        {
            var head = Ui.Div("row", "loadout-head", "min-body");
            loadoutIcon = Art.Slot(0, "loadout-head-icon");
            head.Add(loadoutIcon);
            loadoutTitle = Ui.Text("", "loadout-head-title");
            head.Add(loadoutTitle);
            loadoutNote = Ui.Text(GearSets.PresetCount + " per style  ·  the style bar picks the style", "loadout-head-note");
            head.Add(loadoutNote);
            gear.Add(head);
            var tabs = Ui.Div("row", "loadout-tabs", "min-body");
            for (int i = 0; i < GearSets.PresetCount; i++)
            {
                int index = i;
                var tab = Ui.Btn("", () => { viewPreset = index; loadoutStamp = 0; gearStamp = 0; combatSetStamp = 0; }, "loadout-tab");
                tab.Add(Banner.Diamond());
                loadoutTabIcons[i] = Art.Slot(0, "loadout-tab-icon");
                tab.Add(loadoutTabIcons[i]);
                var label = Ui.Text(GearSets.PresetName(i), "loadout-tab-label");
                label.pickingMode = PickingMode.Ignore;
                tab.Add(label);
                loadoutTabs[i] = tab;
                tabs.Add(tab);
            }
            Ui.MarkEnds(tabs);
            gear.Add(tabs);
            var line = Ui.Div("row", "loadout-line-row", "min-body");
            loadoutLine = Ui.Text("", "loadout-wear-line");
            line.Add(loadoutLine);
            wearBtn = Ui.Btn("Wear", WearViewed, "btn-small", "loadout-wear-btn");
            line.Add(wearBtn);
            gear.Add(line);
        }

        /// <summary>Wear the loadout tab shown (or, with another skill's gear on, fight in it next time).</summary>
        void WearViewed()
        {
            string key = CombatKey;
            int preset = ViewPreset;
            bool worn = game.WornGearSet == key;
            var missing = game.SetActiveLoadout(key, preset);
            if (missing.Count > 0) toasts.Show(GearWindow.MissingText(game, missing), "toast-danger");
            else toasts.Show((worn ? "Wearing " : "You'll fight in ") + GearSets.Name(game.Content, key) + " " + GearSets.PresetName(preset).ToLowerInvariant(), "toast-info", null, Art.Skill(key));
            viewPreset = -1;
            loadoutStamp = 0;
        }

        void RefreshLoadouts()
        {
            var c = game.Content;
            string key = CombatKey;
            if (key != viewStyle) { viewStyle = key; viewPreset = -1; }
            var set = game.GearSet(key);
            int view = ViewPreset, active = set.Active;
            bool worn = game.WornGearSet == key;
            var s = new Stamp().Add(key).Add((long)view).Add((long)active).Add(worn).Add((long)gearVersion);
            for (int i = 0; i < GearSets.PresetCount; i++) s = s.Add(Weapon(set, i));
            if (!s.Changed(ref loadoutStamp)) return;
            string name = GearSets.Name(c, key);
            Art.Set(loadoutIcon, Art.Skill(key));
            Ui.SetText(loadoutTitle, (name + " loadouts").ToUpperInvariant());
            for (int i = 0; i < GearSets.PresetCount; i++)
            {
                loadoutTabs[i].EnableInClassList("selected", i == view);
                loadoutTabs[i].EnableInClassList("equipped", i == active);
                var weapon = c.Item(Weapon(set, i));
                Art.Set(loadoutTabIcons[i], weapon != null ? Art.Item(weapon.Id) : Art.Load("Ui", "slot_weapon"));
                loadoutTabIcons[i].EnableInClassList("empty", weapon == null);
                HoverCard.Hint(loadoutTabs[i], name + " " + GearSets.PresetName(i) + (weapon != null ? ": " + weapon.Name : ": no weapon")
                    + (i == active ? (worn ? "\nWearing it now" : "\nYou fight " + name + " in this one") : "\nClick to look at it and change it"));
            }
            bool editing = view != active;
            Ui.SetText(loadoutLine, editing
                ? "Editing " + name + " " + GearSets.PresetName(view) + "  ·  you " + (worn ? "wear " : "fight in ") + GearSets.PresetName(active)
                : (worn ? "Wearing " : "You fight in ") + name + " " + GearSets.PresetName(view) + "  ·  worn when you fight " + name);
            loadoutLine.EnableInClassList("editing", editing);
            Ui.Show(wearBtn, editing);
            Ui.SetText(wearBtn, worn ? "Wear" : "Use");
            HoverCard.Hint(wearBtn, worn ? "Put this loadout on now" : "Fight " + name + " in this loadout");
        }

        static string Weapon(GearSet set, int preset)
        {
            string id;
            return set.Presets[preset].TryGetValue(EquipSlot.Weapon, out id) ? id : null;
        }

        // ---------------- Slot picker ----------------

        /// <summary>A slot in the Gear popup: a taken slot shows what it holds (Remove sends it to the bank); an empty
        /// one lists the bank's pieces that fit (Equip), with why one can't. Pockets are shared: the Gear window.</summary>
        void OpenSlotPicker(EquipSlot slot, Action<EquipSlot> openGear)
        {
            if (!GearSets.InSet(slot)) { if (openGear != null) openGear(slot); return; }
            var c = game.Content;
            var st = game.State;
            string key = CombatKey, name = GearSets.Name(c, key);
            int preset = ViewPreset;
            var body = Ui.Div("slot-picker");
            VisualElement layer = null;
            Action done = () => { gearVersion++; loadoutStamp = 0; if (layer != null) Popup.Dismiss(layer); };
            string held;
            game.GearSet(key).Presets[preset].TryGetValue(slot, out held);
            if (game.IsWornLoadout(key, preset)) held = Gear.Worn(st, slot);
            var now = c.Item(held);
            body.Add(Banner.Section(Gear.SlotName(slot), name + " " + GearSets.PresetName(preset)
                + (slot == EquipSlot.Weapon ? "  ·  " + StyleWeapons(key) + " from your bank" : "  ·  from your bank"), "slot-picker-section"));
            if (now != null)
            {
                VisualElement col;
                var row = PickerRow(now, "in this loadout", out col);
                row.AddToClassList("current");
                row.Add(Ui.Btn("Remove", () =>
                {
                    string reason;
                    if (!game.SetLoadoutItem(key, preset, slot, null, out reason)) toasts.Show(reason, "toast-danger");
                    done();
                }, "btn-ghost", "btn-small"));
                body.Add(row);
                layer = Popup.Open(gearDoll.Root, Gear.SlotName(slot), body, "slot-picker-popup");
                return;
            }
            int listed = 0;
            var seen = new HashSet<string>();
            foreach (var stack in st.Bank.Items)
            {
                var it = c.Item(stack.ItemId);
                if (it == null || it.Equip == null || stack.Count <= 0 || !seen.Add(it.Id) || it.Id == held) continue;
                if (!Gear.Fits(it.Equip, slot) || Outfits.WrongSet(c, it.Id, key) != null) continue;
                string why = game.IsWornLoadout(key, preset) ? game.CanEquip(it.Id, slot) : game.CanSetLoadoutItem(key, it.Id, slot);
                VisualElement col;
                var row = PickerRow(it, "×" + Format.Compact(stack.Count) + " in bank", out col);
                var item = it;
                var equip = Ui.Btn("Equip", () =>
                {
                    string reason;
                    if (!game.SetLoadoutItem(key, preset, slot, item.Id, out reason)) toasts.Show(reason, "toast-danger");
                    done();
                }, "btn-small");
                equip.SetEnabled(why == null);
                if (why != null) { col.Add(Ui.Text(why, "small", "slot-picker-why")); row.AddToClassList("locked"); }
                row.Add(equip);
                body.Add(row);
                listed++;
            }
            if (listed == 0) body.Add(Ui.Text("Nothing in your bank goes here.", "dim", "small", "slot-picker-empty"));
            if (slot == EquipSlot.Weapon) body.Add(Ui.Text(OtherWeapons(key), "dim", "small", "slot-picker-note"));
            layer = Popup.Open(gearDoll.Root, Gear.SlotName(slot), body, "slot-picker-popup");
        }

        /// <summary>A dim banner row: well, name, the item's stats and where it is.</summary>
        VisualElement PickerRow(ItemDef item, string where, out VisualElement col)
        {
            var row = Banner.DimCard("row", "slot-picker-row");
            row.Add(Banner.Well(ItemIcon.Make(item, item.Id, "icon-large"), "slot-picker-well"));
            col = Ui.Div("slot-picker-col");
            col.Add(Ui.Text(item.Name, "slot-picker-name"));
            col.Add(Ui.Text(Gear.ItemLine(game.Content, item, game.State) + "  ·  " + where, "dim", "small", "slot-picker-line"));
            row.Add(col);
            return row;
        }

        static string StyleWeapons(string style)
        {
            return style == SkillIds.Ranged ? "bows" : style == SkillIds.Magic ? "staves" : "swords";
        }

        string OtherWeapons(string style)
        {
            var parts = new List<string>();
            foreach (var id in CombatStyle.Skills)
                if (id != style) parts.Add(Upper(StyleWeapons(id)) + " go in the " + game.Content.Skill(id).Name + " loadouts");
            return string.Join("  ·  ", parts.ToArray());
        }

        static string Upper(string s) { return s.Length == 0 ? s : char.ToUpperInvariant(s[0]) + s.Substring(1); }

        // ---------------- Gear popup ----------------

        /// <summary>The Gear popup: the style's loadouts (the body is built once and moved into each popup).</summary>
        void OpenGear(VisualElement from)
        {
            string key = CombatKey;
            viewPreset = -1;
            loadoutStamp = 0;
            gearStamp = 0;
            combatSetStamp = 0;
            Popup.Open(from, Art.Skill(key), GearSets.Name(game.Content, key) + " gear", null, gearBody, "combat-gear-popup");
        }

        // ---------------- Your bar ----------------

        /// <summary>Your nameplate at the scene's top left (the enemy's is at the right): "YOU 37 / 40" with a ward or
        /// Barrage tag, the HP bar with the gold line where food is eaten, the swing bar, then your food and Eat.</summary>
        VisualElement BuildYouPlate()
        {
            var plate = Banner.Card("row", "combat-plate", "combat-you-plate");
            var you = Ui.Div("combat-you");
            var line = Ui.Div("row", "combat-plate-row", "combat-you-line");
            line.Add(Ui.Text("YOU", "combat-plate-name"));
            youTag = Banner.Tag("", "combat-you-tag");
            Ui.Show(youTag, false);
            line.Add(youTag);
            line.Add(Ui.Div("combat-you-spacer"));
            youHpText = Ui.Text("", "combat-plate-hp");
            line.Add(youHpText);
            you.Add(line);
            youHp = new Bar("combat-plate-bar", "tone-danger").Ease(true);
            youHp.AddToClassList("combat-you-bar");
            youEat = Ui.Div("food-eat-tick");
            youHp.Add(youEat);
            you.Add(youHp);
            youSwing = new Bar("bar-thin", "combat-plate-swing", "tone-gold");
            you.Add(youSwing);
            // Under the bars: the food (icon, "Shrimp ×8") and Eat, which eats one now.
            var food = Ui.Div("row", "combat-you-food");
            eatIcon = Art.Slot(0, "combat-you-food-icon");
            food.Add(eatIcon);
            eatText = Ui.Text("", "combat-you-food-text");
            food.Add(eatText);
            eatBtn = Ui.Btn("Eat", () =>
            {
                var why = game.EatFood();
                if (why != null) toasts.Show(why, "toast-danger");
            }, "btn-small", "combat-eat-btn");
            food.Add(eatBtn);
            you.Add(food);
            plate.Add(you);
            return plate;
        }

        /// <summary>The plate's food line and Eat (enabled with food left and HP below max).</summary>
        void RefreshEat(double max)
        {
            var st = game.State;
            var food = game.Content.Item(st.FoodItemId);
            long have = food != null ? st.Bank.Count(food.Id) : 0;
            bool full = PlayerHealth.Current(game.Content, st) >= max;
            if (!new Stamp().Add(food).Add(have).Add(full).Changed(ref eatStamp)) return;
            Art.Set(eatIcon, food != null ? Art.Item(food.Id) : Art.Skill("food"));
            Ui.SetText(eatText, food != null ? food.Name + " ×" + Format.Compact(have) : "No food");
            eatText.EnableInClassList("warn", food == null || have == 0);
            eatBtn.SetEnabled(food != null && have > 0 && !full);
            HoverCard.Hint(eatBtn, food == null ? "Choose a food first (the Food button)" : have == 0 ? "No " + food.Name + " left"
                : full ? "You're at full HP" : "Eat one " + food.Name + " now: heals " + Format.Whole(PlayerHealth.FoodHeal(game.Content, st, food)));
        }

        void RefreshVitals(CombatAction ca)
        {
            var st = game.State;
            double max = PlayerHealth.Max(game.Content, st);
            youHp.Set(PlayerHealth.Current(game.Content, st) / max);
            youHp.EnableInClassList("low", PlayerHealth.IsLow(game.Content, st));
            youSwing.Set(ca != null && ca.MonsterAlive ? ca.PlayerSwing01 : 0);
            double eatAt = PlayerHealth.AutoEatAt(game.Content, st);
            if (eatAt != youEatAt)
            {
                youEatAt = eatAt;
                youEat.style.left = Length.Percent((float)(eatAt * 100));
                HoverCard.Hint(youHp, "Your HP. Food is eaten below the line (" + (int)Math.Round(eatAt * 100) + "%)");
            }
            RefreshEat(max);
            int ward = ca != null && ca.MonsterAlive ? ca.WardHits : 0, haste = ca != null && ca.MonsterAlive ? ca.HasteShots : 0;
            if (!new Stamp().Add(PlayerHealth.Shown(game.Content, st)).Add(max).Add((long)ward).Add((long)haste).Changed(ref youStamp)) return;
            Ui.SetText(youHpText, Ui.HpText(game.Content, st));
            string tag = null;
            if (ward > 0) tag = "WARD  ·  " + ward + (ward == 1 ? " HIT" : " HITS");
            if (haste > 0) tag = (tag != null ? tag + "  ·  " : "") + "BARRAGE  ·  " + haste + " LEFT";
            if (tag != null) Ui.SetText(youTag, tag);
            Ui.Show(youTag, tag != null);
        }

        // ---------------- Rotation ----------------

        /// <summary>"ROTATION", five slots (icon with its cooldown; shut ones show the proficiency that opens them), what
        /// fires next with the DPS it adds, and Edit (the style's page).</summary>
        void BuildRotation(VisualElement bar)
        {
            rotationBox = Ui.Div("row", "rotation-box");
            rotationBox.Add(Ui.Text("ROTATION", "combat-bar-label"));
            for (int i = 0; i < RotationCells; i++)
            {
                var cell = Ui.Div("banner-well", "rotation-cell");
                rotIcons[i] = Art.Slot(0, "rotation-icon");
                cell.Add(rotIcons[i]);
                cell.Add(Art.Sprite(Art.Load("Ui", "lock"), 0, "Locked", "rotation-lock"));
                rotNames[i] = Ui.Text("", "rotation-name"); // "P50" under a shut slot's lock
                cell.Add(rotNames[i]);
                rotTimes[i] = Ui.Text("", "rotation-time");
                cell.Add(rotTimes[i]);
                rotCells[i] = cell;
                rotationBox.Add(cell);
            }
            var info = Ui.Div("rotation-info");
            rotNextText = Ui.Text("", "rotation-next");
            info.Add(rotNextText);
            dpsText = Ui.Text("", "rotation-dps");
            info.Add(dpsText);
            HoverCard.Hint(info, "The first ready ability fires on your next attack, else a plain attack. The DPS is about how much your switched-on abilities add");
            rotationBox.Add(info);
            var edit = Ui.Btn("Edit", () => { if (barPopup != null) Popup.Dismiss(barPopup); if (openSkill != null) openSkill(CombatStyle.Of(game.Content, game.State)); }, "btn-small", "rotation-edit");
            HoverCard.Hint(edit, "Switch abilities on and off, and set their order, on the style's page");
            rotationBox.Add(edit);
            bar.Add(rotationBox);
        }

        /// <summary>The rotation of the style you fight with: cooldowns tick in a fight, shut slots show where they open.
        /// Hidden for a style without abilities.</summary>
        void RefreshRotation(CombatAction ca)
        {
            var c = game.Content;
            var st = game.State;
            string style = CombatStyle.Of(c, st);
            bool has = c.AbilitiesFor(style).Count > 0;
            Abilities.Rotation(c, st, style, rotation);
            int level = Abilities.Level(st, style), slots = Abilities.Slots(level);
            var next = ca != null && ca.MonsterAlive ? ca.NextAbility : null;
            var s = new Stamp().Add(style).Add((long)level).Add((long)rotation.Count).Add(next).Add((long)gearVersion).Add((long)game.StatVersion);
            foreach (var a in rotation) s = s.Add(a).Add(ca != null ? (long)Math.Ceiling(ca.CooldownLeft(a.Id)) : 0);
            if (!s.Changed(ref rotationStamp)) return;
            Ui.Show(rotationBox, has);
            if (!has) return;
            for (int i = 0; i < RotationCells; i++)
            {
                var cell = rotCells[i];
                bool open = i < slots;
                var ab = i < rotation.Count ? rotation[i] : null;
                cell.EnableInClassList("locked", !open);
                cell.EnableInClassList("empty", open && ab == null);
                cell.EnableInClassList("next", ab != null && ab == next);
                Art.Set(rotIcons[i], ab != null ? Art.Ability(ab.Id) : null);
                double left = ab != null && ca != null ? ca.CooldownLeft(ab.Id) : 0;
                Ui.SetText(rotTimes[i], left > 0 ? Math.Ceiling(left) + "s" : "");
                cell.EnableInClassList("cooling", left > 0);
                Ui.SetText(rotNames[i], !open ? "P" + Abilities.SlotLevels[i] : "");
                HoverCard.Hint(cell, !open ? "Opens at " + c.Skill(style).Name + " proficiency " + Abilities.SlotLevels[i]
                    : ab == null ? "An empty slot: switch an ability on (Edit)"
                    : ab.Name + ": " + ab.Description + "\n" + Format.Seconds(ab.Cooldown) + " cooldown");
            }
            double swing = CombatFormulas.AttackSeconds(c, st);
            int bonus = (int)Math.Round(Abilities.DamageBonus(c, st, style, swing) * 100);
            Ui.SetText(rotNextText, rotation.Count == 0 ? "No abilities on" : next != null ? next.Name + " next" : ca != null && ca.MonsterAlive ? "Cooling down" : "Ready");
            AbilityDef coming = null;
            foreach (var a in c.AbilitiesFor(style)) if (a.Proficiency > level && (coming == null || a.Proficiency < coming.Proficiency)) coming = a;
            Ui.SetText(dpsText, (rotation.Count > 0 ? "+" + bonus + "% DPS  ·  " : "") + "Prof " + level
                + (rotation.Count == 0 && coming != null ? "  ·  " + coming.Name + " at " + coming.Proficiency : ""));
        }
    }
}
