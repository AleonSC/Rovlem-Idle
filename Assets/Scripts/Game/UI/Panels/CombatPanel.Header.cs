using System;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The Combat panel's header, drawn like a skill page's (<see cref="SkillPanel"/>) for the style you fight with: the
    /// style's badge (its art in a frame edged in its colour, "LV 34" on top, its name below), the xp line and bar, the
    /// proficiency bar and line, and the proficiency button. It follows the style bar (Melee, Archery or Sorcery).
    /// </summary>
    public sealed partial class CombatPanel
    {
        VisualElement headBadge, headBadgeArt;
        Label headLevel, headName, headXp, headXpTo, headXpNext, headCombat, headProf, headProfNote;
        Bar headXpBar, headProfBar;
        string headStyle;
        long headStamp;

        VisualElement BuildHeader()
        {
            var header = Ui.Div("panel-header", "skill-header", "combat-header");
            var main = Ui.Div("row", "skill-header-main");
            header.Add(main);
            headBadgeArt = Art.Sprite(Art.Skill(SkillIds.Melee), 0, "Style");
            headBadge = Banner.Portrait(headBadgeArt, "", out headLevel, "skill-badge");
            var nameRow = Ui.Div("framed-portrait-tag-row", "skill-badge-name-row");
            nameRow.pickingMode = PickingMode.Ignore;
            headName = Banner.Tag("", "skill-badge-name");
            nameRow.Add(headName);
            headBadge.Add(nameRow);
            HoverCard.Hint(headBadge, "The style you fight with: pick another in the style bar");
            main.Add(headBadge);
            var col = Ui.Div("header-col");
            // "412 / 1,358 XP · 946 to LV 13", then the combat and hitpoints levels, dim.
            var xpRow = Ui.Div("row", "skill-xp-row");
            xpRow.Add(Art.Sprite(Art.Load("Ui", "icon_xp"), 0, "XP", "skill-xp-icon"));
            headXp = Ui.Text("", "skill-xp-nums");
            xpRow.Add(headXp);
            xpRow.Add(Ui.Text("XP", "skill-xp-word"));
            xpRow.Add(Ui.Text("·", "skill-xp-sep"));
            headXpTo = Ui.Text("", "skill-xp-to");
            xpRow.Add(headXpTo);
            headXpNext = Ui.Text("", "skill-xp-next");
            xpRow.Add(headXpNext);
            headCombat = Ui.Text("", "skill-xp-eta");
            xpRow.Add(headCombat);
            col.Add(xpRow);
            var barsRow = Ui.Div("row", "skill-bars-row");
            var bars = Ui.Div("skill-bars");
            headXpBar = new Bar("bar-xp").Ease();
            bars.Add(headXpBar);
            headProfBar = new Bar("bar-skill-prof").Ease();
            bars.Add(headProfBar);
            barsRow.Add(bars);
            var icons = Ui.Div("skill-header-icons");
            Button profBtn = null;
            profBtn = Ui.Btn("", () => { var sk = game.Content.Skill(headStyle); if (sk != null) StyleProficiencyWindow.Open(profBtn, game, sk); },
                "btn-ghost", "header-icon-btn", "header-skill-prof-btn");
            profBtn.Add(Art.Sprite(Art.Load("Ui", "icon_proficiency"), 0, "Proficiency", "header-icon", "header-prof-icon"));
            HoverCard.Hint(profBtn, "The style's proficiency: what each level unlocks");
            icons.Add(profBtn);
            barsRow.Add(icons);
            col.Add(barsRow);
            // "Melee proficiency 34 · next ability at 45: Riposte".
            var profRow = Ui.Div("row", "skill-prof-row");
            profRow.Add(Art.Sprite(Art.Load("Ui", "icon_proficiency"), 0, "Proficiency", "skill-prof-icon"));
            headProf = Ui.Text("", "skill-prof-text");
            profRow.Add(headProf);
            headProfNote = Ui.Text("", "skill-prof-note");
            profRow.Add(headProfNote);
            HoverCard.Hint(profRow, "Every hit you land raises the style's proficiency. It unlocks abilities for your rotation and more rotation slots.");
            col.Add(profRow);
            main.Add(col);
            return header;
        }

        /// <summary>The header for <paramref name="style"/> (the combat set's, read inside its preview).</summary>
        void RefreshHeader(string style)
        {
            var c = game.Content;
            var st = game.State;
            var sk = c.Skill(style);
            if (sk == null) return;
            var ss = st.Skill(style);
            double profXp = Abilities.ProficiencyXp(st, style);
            int prof = Abilities.Level(st, style);
            headXpBar.Set(XpTable.ProgressToNext(ss.Xp));
            headProfBar.Set(prof >= XpTable.MaxLevel ? 1 : XpTable.ProgressToNext(profXp));
            if (style != headStyle)
            {
                headStyle = style;
                var color = Theme.Skill(style);
                Art.Set(headBadgeArt, Art.Skill(style));
                headBadge.style.borderTopColor = color;
                headBadge.style.borderRightColor = color;
                headBadge.style.borderBottomColor = color;
                headBadge.style.borderLeftColor = color;
                headXpBar.SetColor(color);
                Ui.SetText(headName, sk.Name.ToUpperInvariant());
                headStamp = 0;
            }
            if (!new Stamp().Add(Math.Floor(ss.Xp)).Add((long)prof).Add((long)CombatStyle.Level(st)).Add((long)st.Level(SkillIds.Hitpoints)).Changed(ref headStamp)) return;
            int lvl = ss.Level;
            bool max = lvl >= XpTable.MaxLevel;
            Ui.SetText(headLevel, "LV " + lvl);
            Ui.SetText(headXp, max ? Format.Whole(ss.Xp) : Format.Whole(ss.Xp) + " / " + Format.Whole(XpTable.XpForLevel(lvl + 1)));
            Ui.SetText(headXpTo, max ? "max level" : Format.Whole(XpTable.XpForLevel(lvl + 1) - ss.Xp) + " to");
            Ui.SetText(headXpNext, max ? "" : "LV " + (lvl + 1));
            Ui.SetText(headCombat, "Combat " + CombatStyle.Level(st) + "  ·  Hitpoints " + st.Level(SkillIds.Hitpoints));
            Ui.SetText(headProf, sk.Name + " proficiency " + prof);
            AbilityDef next = null;
            foreach (var a in c.AbilitiesFor(style)) if (a.Proficiency > prof && (next == null || a.Proficiency < next.Proficiency)) next = a;
            Ui.SetText(headProfNote, next != null ? "next ability at " + next.Proficiency + ": " + next.Name : "every ability unlocked");
        }
    }
}
