using System.Collections.Generic;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// A combat style page's Abilities card (beside its skill tree): the rotation strip (numbered slots in firing order,
    /// shut ones with the proficiency that opens them, then the plain attack), and every ability of the style with an
    /// On/Off switch. Click a rotation slot to move it one place earlier. Rules in Core <see cref="Abilities"/> and
    /// Game.Abilities.cs.
    /// </summary>
    public sealed class AbilitiesCard
    {
        public readonly VisualElement Root;
        readonly Game game;
        readonly SkillDef skill;
        readonly VisualElement strip, list;
        readonly Label slotsText, status;
        string message;
        long stamp;

        public AbilitiesCard(Game game, SkillDef skill)
        {
            this.game = game;
            this.skill = skill;
            Root = Banner.Card("card", "abilities-page-card");
            Root.Add(Banner.Section("Abilities", "from " + skill.Name + " proficiency", "abilities-page-section"));
            var rot = Banner.DimCard("ability-rotation");
            var head = Ui.Div("row", "ability-rotation-head");
            head.Add(Ui.Text("ROTATION", "ability-rotation-title"));
            head.Add(Ui.Text("left first  ·  each fires on your next attack once ready, else a plain one  ·  click one to move it earlier", "ability-rotation-note"));
            slotsText = Ui.Text("", "ability-rotation-slots");
            head.Add(slotsText);
            rot.Add(head);
            strip = Ui.Div("row", "ability-strip");
            rot.Add(strip);
            Root.Add(rot);
            list = Ui.Div("ability-list");
            Root.Add(list);
            status = Ui.Text("", "small", "ability-status");
            Root.Add(status);
            game.AbilitiesChanged += Redraw;
        }

        public void Unbind() { game.AbilitiesChanged -= Redraw; }

        void Redraw() { stamp = 0; }

        public void Refresh()
        {
            var st = game.State;
            int level = Abilities.Level(st, skill.Id);
            var s = new Stamp().Add((long)level).Add(message);
            foreach (var id in Abilities.RotationIds(st, skill.Id)) s = s.Add(id);
            if (!s.Changed(ref stamp)) return;
            Build(level);
        }

        void Build(int level)
        {
            var c = game.Content;
            var st = game.State;
            var rotation = Abilities.Rotation(c, st, skill.Id);
            int slots = Abilities.Slots(level);
            Ui.SetText(slotsText, rotation.Count + " / " + slots + " slots used");

            strip.Clear();
            for (int i = 0; i < Abilities.SlotLevels.Length; i++)
            {
                if (i > 0) strip.Add(Art.Sprite(Art.Load("Ui", "chevron_right"), 0, ">", "ability-strip-arrow"));
                var ab = i < rotation.Count ? rotation[i] : null;
                bool open = i < slots;
                var cell = Ui.Div("ability-slot");
                cell.EnableInClassList("locked", !open);
                cell.EnableInClassList("empty", open && ab == null);
                var well = Ui.Div("banner-well", "ability-slot-well");
                if (ab != null)
                {
                    well.Add(Art.Sprite(Art.Ability(ab.Id), 0, ab.Name, "ability-slot-icon"));
                    well.Add(Ui.Text(Format.Seconds(ab.Cooldown), "ability-slot-cd"));
                }
                else if (!open) well.Add(Art.Sprite(Art.Load("Ui", "lock"), 0, "Locked", "ability-slot-lock"));
                cell.Add(well);
                cell.Add(Banner.Tag(open ? (i + 1).ToString() : "P " + Abilities.SlotLevels[i], "ability-slot-num"));
                cell.Add(Ui.Text(ab != null ? ab.Name : open ? "Empty" : "Slot " + (i + 1) + " at " + Abilities.SlotLevels[i], "ability-slot-name"));
                if (ab != null)
                {
                    var a = ab;
                    int index = i;
                    HoverCard.Hint(cell, a.Name + ": " + a.Description + (index > 0 ? "\nClick to move it earlier" : "\nFirst in the rotation"));
                    Ui.OnClick(cell, e => { if (index > 0) game.MoveAbility(a.Id, index - 1); });
                }
                else HoverCard.Hint(cell, open ? "An empty slot: switch an ability on below" : "Opens at " + skill.Name + " proficiency " + Abilities.SlotLevels[i]);
                strip.Add(cell);
            }
            strip.Add(Art.Sprite(Art.Load("Ui", "chevron_right"), 0, ">", "ability-strip-arrow"));
            var plain = Ui.Div("ability-slot", "plain");
            plain.Add(Banner.Well(Art.Sprite(Art.Skill(skill.Id), 0, skill.Name, "ability-slot-icon"), "ability-slot-well"));
            string plainName = skill.Id == SkillIds.Ranged ? "Plain shot" : skill.Id == SkillIds.Magic ? "Plain cast" : "Plain attack";
            plain.Add(Ui.Text(plainName, "ability-slot-name"));
            HoverCard.Hint(plain, "When nothing in the rotation is ready, you make a " + plainName.ToLowerInvariant());
            strip.Add(plain);

            list.Clear();
            string full = null;
            AbilityDef next = null;
            var all = new List<AbilityDef>(c.AbilitiesFor(skill.Id));
            all.Sort((a, b) => a.Proficiency.CompareTo(b.Proficiency));
            foreach (var a in all) if (!Abilities.Unlocked(st, a) && next == null) next = a;
            foreach (var a in all)
            {
                var ab = a;
                bool unlocked = Abilities.Unlocked(st, a), on = Abilities.IsOn(st, a);
                int at = rotation.IndexOf(a);
                string why = unlocked && !on ? Abilities.CanSwitchOn(c, st, a) : null;
                if (why != null && full == null) full = a.Name + " is unlocked but " + char.ToLowerInvariant(why[0]) + why.Substring(1) + ".";
                var row = Banner.DimCard("row", "ability-row");
                row.EnableInClassList("locked", !unlocked);
                row.EnableInClassList("on", on);
                row.EnableInClassList("next", a == next);
                var well = Banner.Well(Art.Sprite(Art.Ability(a.Id), 0, a.Name, "ability-row-icon"), "ability-row-well");
                well.Add(Ui.Text("P " + a.Proficiency, "ability-row-prof"));
                row.Add(well);
                var col = Ui.Div("ability-row-col");
                var nameRow = Ui.Div("row", "ability-row-name-row");
                nameRow.Add(Ui.Text(a.Name, "ability-row-name"));
                if (at >= 0) nameRow.Add(Banner.Tag("#" + (at + 1), "ability-row-order"));
                col.Add(nameRow);
                col.Add(Ui.Text(a.Description, "ability-row-desc"));
                row.Add(col);
                var cd = Ui.Div("row", "ability-row-cd");
                cd.Add(Art.Sprite(Art.Load("Ui", "icon_time"), 0, "Cooldown", "ability-row-cd-icon"));
                cd.Add(Ui.Text(Format.Seconds(a.Cooldown) + " cd", "ability-row-cd-text"));
                HoverCard.Hint(cd, "Seconds before it can fire again");
                row.Add(cd);
                string uses = AmmoText(skill.Id, a);
                if (uses != null)
                {
                    var ammo = Ui.Div("row", "ability-row-cd", "ability-row-ammo");
                    ammo.Add(Art.Sprite(Art.Item(skill.Id == SkillIds.Ranged ? "arrow_steel" : "glyph_air"), 0, "Uses", "ability-row-cd-icon"));
                    ammo.Add(Ui.Text(uses, "ability-row-cd-text"));
                    HoverCard.Hint(ammo, skill.Id == SkillIds.Ranged ? "Arrows it fires" : "Casts of your picked spell's glyphs it uses");
                    row.Add(ammo);
                }
                if (unlocked)
                {
                    var seg = Banner.Seg("ability-seg");
                    var onBtn = Ui.Btn("On", () => Switch(ab, true), "seg-btn");
                    var offBtn = Ui.Btn("Off", () => Switch(ab, false), "seg-btn");
                    onBtn.EnableInClassList("selected", on);
                    offBtn.EnableInClassList("selected", !on);
                    onBtn.SetEnabled(on || why == null);
                    if (why != null) HoverCard.Hint(seg, why);
                    seg.Add(onBtn);
                    seg.Add(offBtn);
                    row.Add(seg);
                }
                else if (a == next) row.Add(Ui.Text((a.Proficiency - Abilities.Level(st, skill.Id)) + " to go", "ability-row-togo"));
                else row.Add(Art.Sprite(Art.Load("Ui", "lock"), 0, "Locked", "ability-row-lock"));
                HoverCard.Hint(well, a.Name + " (" + skill.Name + " proficiency " + a.Proficiency + ")\n" + a.Description);
                list.Add(row);
            }
            string text = message ?? full ?? (all.Count > 0 && next != null && rotation.Count == 0 && Abilities.Level(st, skill.Id) < all[0].Proficiency
                ? "Land " + skill.Name + " hits to raise proficiency: " + all[0].Name + " unlocks at " + all[0].Proficiency + "." : null);
            Ui.SetText(status, text ?? "");
            Ui.Show(status, text != null);
        }

        void Switch(AbilityDef a, bool on)
        {
            string reason;
            message = game.SetAbilityOn(a.Id, on, out reason) ? null : reason;
            stamp = 0;
        }

        /// <summary>"3 arrows", "2 casts", "none", or null for Melee (no ammo).</summary>
        static string AmmoText(string style, AbilityDef a)
        {
            if (style != SkillIds.Ranged && style != SkillIds.Magic) return null;
            if (a.Ammo <= 0) return "none";
            if (a.Kind == AbilityKind.Haste) return "1 per shot";
            return a.Ammo + (style == SkillIds.Ranged ? (a.Ammo == 1 ? " arrow" : " arrows") : (a.Ammo == 1 ? " cast" : " casts"));
        }
    }
}
