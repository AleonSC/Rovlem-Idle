using System;
using System.Collections.Generic;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The Combat panel's two cards beside the fight: Equipment (the 3 loadouts of the style you fight with, Core
    /// <see cref="GearSets"/>: tabs, Wear, stats, the doll with a slot picker from the bank, and the food row) and Attack
    /// style (style tabs, stance, the ability rotation with its cooldowns, Core <see cref="Abilities"/>). Minimized, each
    /// is a one-line strip of the same height.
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

        // ---- Attack style: the rotation strip and the footer ----
        const int RotationCells = 5;
        VisualElement rotationBox, footer;
        readonly VisualElement[] rotCells = new VisualElement[RotationCells], rotIcons = new VisualElement[RotationCells];
        readonly Label[] rotTimes = new Label[RotationCells], rotNames = new Label[RotationCells];
        Label dpsText, profFootText, wearingStyleText, stanceTitle;
        long rotationStamp;
        readonly List<AbilityDef> rotation = new List<AbilityDef>();

        // ---- Minimized strips ----
        readonly VisualElement[] gearSumIcons = new VisualElement[GearSets.PresetCount];
        Label gearSumText, gearSumFood, styleSumText, styleSumPoints;
        readonly List<KeyValuePair<string, VisualElement>> styleSumIcons = new List<KeyValuePair<string, VisualElement>>();
        readonly VisualElement[] styleSumRot = new VisualElement[RotationCells];
        long summaryStamp;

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
            loadoutNote = Ui.Text(GearSets.PresetCount + " per style, follows the Attack style tab", "loadout-head-note");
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

        /// <summary>A slot on the Equipment card: a popup listing what can go there in the loadout shown: what it holds
        /// (Remove), then the bank's pieces that fit (Equip), with why one can't. Pockets are shared: the Gear window.</summary>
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
            if (listed == 0) body.Add(Ui.Text(now != null ? "Nothing else in your bank goes here." : "Nothing in your bank goes here.", "dim", "small", "slot-picker-empty"));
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
            col.Add(Ui.Text(Gear.ItemLine(game.Content, item) + "  ·  " + where, "dim", "small", "slot-picker-line"));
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

        // ---------------- Rotation ----------------

        /// <summary>"ROTATION · first ready fires next swing [Edit abilities]", five slots (icon with its cooldown, the
        /// name or NEXT SWING under it; shut ones show the proficiency that opens them), then the footer.</summary>
        void BuildRotation(VisualElement body)
        {
            rotationBox = Ui.Div("rotation-box");
            var head = Ui.Div("row", "rotation-head");
            head.Add(Banner.Section("Rotation", "first ready fires next swing", "rotation-section"));
            var edit = Ui.Btn("Edit abilities", () => { if (openSkill != null) openSkill(CombatStyle.Of(game.Content, game.State)); }, "btn-small", "rotation-edit");
            HoverCard.Hint(edit, "Switch abilities on and off, and set their order, on the style's page");
            head.Add(edit);
            rotationBox.Add(head);
            var strip = Ui.Div("row", "rotation-strip");
            for (int i = 0; i < RotationCells; i++)
            {
                var cell = Ui.Div("rotation-cell");
                var well = Ui.Div("banner-well", "rotation-well");
                rotIcons[i] = Art.Slot(0, "rotation-icon");
                well.Add(rotIcons[i]);
                well.Add(Art.Sprite(Art.Load("Ui", "lock"), 0, "Locked", "rotation-lock"));
                rotTimes[i] = Ui.Text("", "rotation-time");
                well.Add(rotTimes[i]);
                cell.Add(well);
                rotNames[i] = Ui.Text("", "rotation-name");
                cell.Add(rotNames[i]);
                rotCells[i] = cell;
                strip.Add(cell);
            }
            rotationBox.Add(strip);
            body.Add(rotationBox);
            footer = Ui.Div("row", "rotation-foot");
            dpsText = Ui.Text("", "rotation-dps");
            HoverCard.Hint(dpsText, "About how much more damage your switched-on abilities add over plain attacks");
            footer.Add(dpsText);
            profFootText = Ui.Text("", "rotation-prof");
            footer.Add(profFootText);
            body.Add(footer);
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
            Ui.Show(footer, has);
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
                Ui.SetText(rotNames[i], !open ? "Prof " + Abilities.SlotLevels[i] : ab == null ? "Empty" : ab == next ? (style == SkillIds.Magic ? "NEXT CAST" : style == SkillIds.Ranged ? "NEXT SHOT" : "NEXT SWING") : ab.Name);
                HoverCard.Hint(cell, !open ? "Opens at " + c.Skill(style).Name + " proficiency " + Abilities.SlotLevels[i]
                    : ab == null ? "An empty slot: switch an ability on (Edit abilities)"
                    : ab.Name + ": " + ab.Description + "\n" + Format.Seconds(ab.Cooldown) + " cooldown");
            }
            double swing = CombatFormulas.AttackSeconds(c, st);
            int bonus = (int)Math.Round(Abilities.DamageBonus(c, st, style, swing) * 100);
            Ui.SetText(dpsText, rotation.Count == 0 ? "No abilities switched on" : "Abilities this fight +" + bonus + "% DPS");
            int nextAt = 0;
            AbilityDef coming = null;
            foreach (var a in c.AbilitiesFor(style)) if (a.Proficiency > level && (coming == null || a.Proficiency < coming.Proficiency)) coming = a;
            nextAt = coming != null ? coming.Proficiency : 0;
            Ui.SetText(profFootText, "Proficiency " + level + (coming != null ? "  ·  " + coming.Name + " at " + nextAt : ""));
        }

        // ---------------- Minimized strips ----------------

        /// <summary>Equipment minimized: the three loadouts' weapons, "Melee · Loadout 1" and the food.</summary>
        void BuildGearSummary(VisualElement gear)
        {
            var strip = Ui.Div("row", "min-summary");
            for (int i = 0; i < GearSets.PresetCount; i++)
            {
                gearSumIcons[i] = Art.Slot(0, "min-summary-icon");
                strip.Add(gearSumIcons[i]);
            }
            gearSumText = Ui.Text("", "min-summary-text");
            strip.Add(gearSumText);
            gearSumFood = Ui.Text("", "min-summary-dim");
            strip.Add(gearSumFood);
            gear.Add(strip);
        }

        /// <summary>Attack style minimized: the three style icons (yours lit), the stance, the rotation and free points.</summary>
        void BuildStyleSummary(VisualElement card)
        {
            var strip = Ui.Div("row", "min-summary");
            foreach (var id in CombatStyle.Skills)
            {
                var icon = Art.Sprite(Art.Skill(id), 0, id, "min-summary-icon", "min-summary-style");
                styleSumIcons.Add(new KeyValuePair<string, VisualElement>(id, icon));
                strip.Add(icon);
            }
            styleSumText = Ui.Text("", "min-summary-text");
            strip.Add(styleSumText);
            for (int i = 0; i < RotationCells; i++)
            {
                styleSumRot[i] = Art.Slot(0, "min-summary-icon", "min-summary-rot");
                strip.Add(styleSumRot[i]);
            }
            styleSumPoints = Ui.Text("", "min-summary-points");
            strip.Add(styleSumPoints);
            card.Add(strip);
        }

        void RefreshSummaries()
        {
            var c = game.Content;
            var st = game.State;
            string key = CombatKey, style = CombatStyle.Of(c, st);
            var set = game.GearSet(key);
            var stance = Stances.Picked(st, style);
            int free = Talents.PointsFree(c, st, style);
            var s = new Stamp().Add(key).Add(style).Add((long)set.Active).Add(st.FoodItemId).Add(stance != null ? stance.Id : null)
                .Add((long)free).Add((long)gearVersion).Add((long)rotation.Count);
            foreach (var a in rotation) s = s.Add(a);
            if (!s.Changed(ref summaryStamp)) return;
            for (int i = 0; i < GearSets.PresetCount; i++)
            {
                var weapon = c.Item(Weapon(set, i));
                Art.Set(gearSumIcons[i], weapon != null ? Art.Item(weapon.Id) : Art.Load("Ui", "slot_weapon"));
                gearSumIcons[i].EnableInClassList("selected", i == set.Active);
            }
            Ui.SetText(gearSumText, GearSets.Name(c, key) + "  ·  " + GearSets.PresetName(set.Active));
            var food = c.Item(st.FoodItemId);
            Ui.SetText(gearSumFood, food != null ? food.Name + " ×" + Format.Compact(st.Bank.Count(food.Id)) : "No food");
            foreach (var kv in styleSumIcons) kv.Value.EnableInClassList("selected", kv.Key == style);
            Ui.SetText(styleSumText, stance != null ? stance.Name : style == SkillIds.Magic ? "Spells" : "Plain attacks");
            for (int i = 0; i < RotationCells; i++)
            {
                bool has = i < rotation.Count;
                Ui.Show(styleSumRot[i], has);
                if (has) Art.Set(styleSumRot[i], Art.Ability(rotation[i].Id));
            }
            Ui.SetText(styleSumPoints, free > 0 ? free + (free == 1 ? " point" : " points") : "");
            Ui.Show(styleSumPoints, free > 0);
        }
    }
}
