using System.Collections.Generic;
using System.Text.RegularExpressions;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// A combat style page's Abilities tab (<see cref="StylePage"/>): the rotation strip (numbered slots in firing order,
    /// shut ones with the proficiency that opens them, then the plain attack), and every ability of the style as a tall
    /// tile: big icon, name, kind, description, cooldown/ammo and an On/Off switch. Drag an ability's icon onto a slot
    /// to put it there (AbilitiesCard.Drag.cs). Rules in Core <see cref="Abilities"/> and Game.Abilities.cs.
    /// </summary>
    public sealed partial class AbilitiesCard
    {
        public readonly VisualElement Root;
        readonly Game game;
        readonly SkillDef skill;
        readonly VisualElement strip, grid;
        readonly Label slotsText, status;
        readonly List<VisualElement> slotCells = new List<VisualElement>();
        string message;
        long stamp;

        static readonly Regex Numbers = new Regex(@"[+]?\d+(\.\d+)?%?");

        public AbilitiesCard(Game game, SkillDef skill, System.Action cancelScroll)
        {
            this.game = game;
            this.skill = skill;
            this.cancelScroll = cancelScroll;
            Root = Ui.Div("abilities-tab");
            var rot = Banner.DimCard("ability-rotation");
            var head = Ui.Div("row", "ability-rotation-head");
            head.Add(Ui.Text("ROTATION", "ability-rotation-title"));
            head.Add(Ui.Text("drag an ability onto a slot  ·  drag it off to remove  ·  left fires first, else a plain attack", "ability-rotation-note"));
            slotsText = Ui.Text("", "ability-rotation-slots");
            head.Add(slotsText);
            rot.Add(head);
            strip = Ui.Div("row", "ability-strip");
            rot.Add(strip);
            Root.Add(rot);
            grid = Ui.Div("row", "ability-grid");
            Root.Add(grid);
            status = Ui.Text("", "small", "ability-status");
            Root.Add(status);
            game.AbilitiesChanged += Redraw;
            HookDrag();
        }

        public void Unbind() { game.AbilitiesChanged -= Redraw; CancelDrag(); }

        void Redraw() { stamp = 0; }

        public void Refresh()
        {
            if (dragging) return; // don't rebuild the tiles out from under a drag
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
            slotCells.Clear();
            for (int i = 0; i < Abilities.SlotLevels.Length; i++)
            {
                if (i > 0) strip.Add(Art.Sprite(Art.Load("Ui", "chevron_right"), 0, ">", "ability-strip-arrow"));
                var ab = i < rotation.Count ? rotation[i] : null;
                bool open = i < slots;
                var cell = Ui.Div("ability-slot");
                cell.userData = i;
                cell.EnableInClassList("locked", !open);
                cell.EnableInClassList("empty", open && ab == null);
                var well = Ui.Div("banner-well", "ability-slot-well");
                if (ab != null)
                {
                    var icon = Art.Sprite(Art.Ability(ab.Id), 0, ab.Name, "ability-slot-icon");
                    well.Add(icon);
                    well.Add(Ui.Text(Format.Seconds(ab.Cooldown), "ability-slot-cd"));
                    well.AddToClassList("ability-drag");
                    well.userData = new DragFrom(ab, i);
                }
                else if (!open) well.Add(Art.Sprite(Art.Load("Ui", "lock"), 0, "Locked", "ability-slot-lock"));
                cell.Add(well);
                cell.Add(Banner.Tag(open ? (i + 1).ToString() : "P " + Abilities.SlotLevels[i], "ability-slot-num"));
                cell.Add(Ui.Text(ab != null ? ab.Name : open ? "Empty" : "Opens at " + Abilities.SlotLevels[i], "ability-slot-name"));
                if (ab != null) HoverCard.Hint(cell, ab.Name + ": " + ab.Description + "\nDrag onto another slot to swap, or off the strip to remove");
                else HoverCard.Hint(cell, open ? "An empty slot: drag an ability here, or switch one on" : "Opens at " + skill.Name + " proficiency " + Abilities.SlotLevels[i]);
                if (open) slotCells.Add(cell);
                strip.Add(cell);
            }
            strip.Add(Art.Sprite(Art.Load("Ui", "chevron_right"), 0, ">", "ability-strip-arrow"));
            var plain = Ui.Div("ability-slot", "plain");
            plain.Add(Banner.Well(Art.Sprite(Art.Skill(skill.Id), 0, skill.Name, "ability-slot-icon"), "ability-slot-well"));
            string plainName = skill.Id == SkillIds.Ranged ? "Plain shot" : skill.Id == SkillIds.Magic ? "Plain cast" : "Plain attack";
            plain.Add(Ui.Text(plainName, "ability-slot-name"));
            HoverCard.Hint(plain, "When nothing in the rotation is ready, you make a " + plainName.ToLowerInvariant());
            strip.Add(plain);

            grid.Clear();
            string full = null;
            AbilityDef next = null;
            var all = new List<AbilityDef>(c.AbilitiesFor(skill.Id));
            all.Sort((a, b) => a.Proficiency.CompareTo(b.Proficiency));
            foreach (var a in all) if (!Abilities.Unlocked(st, a) && next == null) next = a;
            foreach (var a in all)
            {
                string why = Abilities.Unlocked(st, a) && !Abilities.IsOn(st, a) ? Abilities.CanSwitchOn(c, st, a) : null;
                if (why != null && full == null) full = a.Name + " is unlocked but " + char.ToLowerInvariant(why[0]) + why.Substring(1) + ".";
                grid.Add(Cell(Tile(a, rotation.IndexOf(a), a == next, why, level)));
            }
            int nextSlot = Abilities.NextSlotLevel(level);
            if (nextSlot > 0)
            {
                var more = Ui.Div("ability-tile", "ability-tile-more");
                more.Add(Banner.Well(Art.Sprite(Art.Load("Ui", "lock"), 0, "Locked", "ability-more-lock"), "ability-more-well"));
                more.Add(Ui.Text("Slot " + (slots + 1) + " at " + nextSlot, "ability-tile-name"));
                more.Add(Ui.Text(skill.Name + " proficiency " + nextSlot + " opens rotation slot " + (slots + 1), "ability-tile-desc"));
                grid.Add(Cell(more));
            }
            string text = message ?? full ?? (all.Count > 0 && next != null && rotation.Count == 0 && level < all[0].Proficiency
                ? "Land " + skill.Name + " hits to raise proficiency: " + all[0].Name + " unlocks at " + all[0].Proficiency + "." : null);
            Ui.SetText(status, text ?? "");
            Ui.Show(status, text != null);
        }

        /// <summary>A grid cell (a quarter of the row, with the gap) around a tile.</summary>
        static VisualElement Cell(VisualElement tile) { var cell = Ui.Div("ability-cell"); cell.Add(tile); return cell; }

        VisualElement Tile(AbilityDef a, int at, bool isNext, string why, int level)
        {
            bool unlocked = level >= a.Proficiency, on = at >= 0;
            var tile = Ui.Div("ability-tile");
            tile.EnableInClassList("on", on);
            tile.EnableInClassList("locked", !unlocked && !isNext);
            tile.EnableInClassList("next", isNext);
            if (on) tile.Add(Banner.Tag("#" + (at + 1), "ability-tile-order"));
            var prof = Banner.Tag("P " + a.Proficiency, "ability-tile-prof");
            prof.EnableInClassList("off", !unlocked);
            tile.Add(prof);
            var frame = Banner.Frame(Art.Sprite(Art.Ability(a.Id), 0, a.Name, "ability-tile-icon"), "ability-tile-frame");
            if (!unlocked && !isNext) frame.Add(Art.Sprite(Art.Load("Ui", "lock"), 0, "Locked", "ability-tile-lock"));
            if (unlocked)
            {
                frame.AddToClassList("ability-drag");
                frame.userData = new DragFrom(a, at);
                HoverCard.Hint(frame, on ? "Drag onto another slot to swap, or off the strip to remove" : "Drag onto a rotation slot");
            }
            else HoverCard.Hint(frame, a.Name + " unlocks at " + skill.Name + " proficiency " + a.Proficiency);
            tile.Add(frame);
            tile.Add(Ui.Text(a.Name, "ability-tile-name"));
            tile.Add(Ui.Text(KindText(a), "ability-tile-kind"));
            var desc = Ui.Text("", "ability-tile-desc");
            RichColour.Set(desc, Numbers.Replace(a.Description, "<color=#{c}><b>$0</b></color>"), RichColour.Gold);
            tile.Add(desc);
            var foot = Ui.Div("ability-tile-foot");
            if (unlocked)
            {
                var chips = Ui.Div("row", "ability-tile-chips");
                var cd = Ui.Div("row", "ability-chip");
                cd.Add(Art.Sprite(Art.Load("Ui", "icon_time"), 0, "Cooldown", "ability-chip-icon"));
                cd.Add(Ui.Text(Format.Seconds(a.Cooldown), "ability-chip-text"));
                HoverCard.Hint(cd, "Seconds before it can fire again");
                chips.Add(cd);
                string uses = AmmoText(skill.Id, a);
                if (uses != null)
                {
                    var ammo = Ui.Div("row", "ability-chip");
                    ammo.Add(Art.Sprite(Art.Item(skill.Id == SkillIds.Ranged ? "arrow_steel" : "glyph_fire"), 0, "Uses", "ability-chip-icon"));
                    ammo.Add(Ui.Text(uses, "ability-chip-text"));
                    HoverCard.Hint(ammo, skill.Id == SkillIds.Ranged ? "Arrows it fires" : "Casts of your picked spell's glyphs it uses");
                    chips.Add(ammo);
                }
                foot.Add(chips);
                var seg = Banner.Seg("ability-seg");
                var onBtn = Ui.Btn("On", () => Switch(a, true), "seg-btn");
                var offBtn = Ui.Btn("Off", () => Switch(a, false), "seg-btn");
                onBtn.EnableInClassList("selected", on);
                offBtn.EnableInClassList("selected", !on);
                onBtn.SetEnabled(on || why == null);
                if (why != null) HoverCard.Hint(seg, why);
                seg.Add(onBtn);
                seg.Add(offBtn);
                foot.Add(seg);
            }
            else if (isNext)
            {
                var line = Ui.Div("row", "ability-next-line");
                line.Add(Ui.Text("Proficiency " + level + " / " + a.Proficiency, "ability-next-text"));
                line.Add(Ui.Text((a.Proficiency - level) + " to go", "ability-next-text", "right"));
                foot.Add(line);
                var bar = new Bar("bar-skill-prof", "ability-next-bar");
                bar.Set(a.Proficiency > 0 ? (double)level / a.Proficiency : 0);
                foot.Add(bar);
            }
            else
            {
                var line = Ui.Div("row", "ability-locked-line");
                line.Add(Art.Sprite(Art.Load("Ui", "lock"), 0, "Locked", "ability-chip-icon"));
                line.Add(Ui.Text("Proficiency " + a.Proficiency, "ability-locked-text"));
                foot.Add(line);
            }
            tile.Add(foot);
            return tile;
        }

        void Switch(AbilityDef a, bool on)
        {
            string reason;
            message = game.SetAbilityOn(a.Id, on, out reason) ? null : reason;
            stamp = 0;
        }

        /// <summary>The small caps under an ability's name: what kind of effect it is.</summary>
        string KindText(AbilityDef a)
        {
            switch (a.Kind)
            {
                case AbilityKind.Bleed: return skill.Id == SkillIds.Magic ? "BURN" : "BLEED";
                case AbilityKind.Riposte: return "COUNTER";
                case AbilityKind.Execute: return "FINISHER";
                case AbilityKind.BattleCry: return "BUFF";
                case AbilityKind.SureHit: return "SURE HIT";
                default: return a.Kind.ToString().ToUpperInvariant();
            }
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
