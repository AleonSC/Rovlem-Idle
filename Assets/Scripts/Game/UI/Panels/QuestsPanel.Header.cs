using System;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The Questing page's header, drawn like a skill page's (<see cref="SkillPanel"/>): the badge with the level and
    /// name, the xp line and bar, the proficiency bar and line (from finished quests, <see cref="Quests.Percent"/>), the
    /// About and Proficiency buttons, and the fold button that shrinks it to name, level and xp bar.
    /// </summary>
    public sealed partial class QuestsPanel
    {
        Label levelText, miniLevelText, xpText, xpToText, xpNextText, profText;
        Bar xpBar, miniXpBar, profBar;
        SkillAbout aboutWindow;
        long headStamp;
        int shownTier = -1;

        VisualElement BuildHeader()
        {
            var skill = game.Content.Skill(SkillIds.Questing);
            var color = Theme.Skill(skill.Id);
            var header = Ui.Div("panel-header", "skill-header");
            var main = Ui.Div("row", "skill-header-main", "min-body");
            header.Add(main);
            // Folded: name, level and the xp bar.
            var mini = Ui.Div("row", "skill-header-mini");
            mini.Add(Banner.Tag(skill.Name.ToUpperInvariant(), "skill-header-mini-name"));
            miniLevelText = Ui.Text("", "skill-header-mini-level");
            mini.Add(miniLevelText);
            miniXpBar = new Bar("bar-xp", "skill-header-mini-bar").Ease();
            miniXpBar.SetColor(color);
            mini.Add(miniXpBar);
            header.Add(mini);

            var badge = Banner.Portrait(Art.Sprite(Art.Skill(skill.Id), 0, skill.Name), "", out levelText, "skill-badge");
            badge.style.borderTopColor = color;
            badge.style.borderRightColor = color;
            badge.style.borderBottomColor = color;
            badge.style.borderLeftColor = color;
            badge.Insert(0, SkillPanel.Glow("tier-glow-ring"));
            badge.Insert(2, SkillPanel.Corners("tier-corners-badge")); // over the art, under the LV and name tags
            var nameRow = Ui.Div("framed-portrait-tag-row", "skill-badge-name-row");
            nameRow.pickingMode = PickingMode.Ignore;
            nameRow.Add(Banner.Tag(skill.Name.ToUpperInvariant(), "skill-badge-name"));
            badge.Add(nameRow);
            main.Add(HoverCard.Attach(badge, WikiKind.Skill, skill.Id));

            var col = Ui.Div("header-col");
            // "412 / 1,358 XP · 946 to LV 13".
            var xpRow = Ui.Div("row", "skill-xp-row");
            xpRow.Add(Art.Sprite(Art.Load("Ui", "icon_xp"), 0, "XP", "skill-xp-icon"));
            xpText = Ui.Text("", "skill-xp-nums");
            xpRow.Add(xpText);
            xpRow.Add(Ui.Text("XP", "skill-xp-word"));
            xpRow.Add(Ui.Text("·", "skill-xp-sep"));
            xpToText = Ui.Text("", "skill-xp-to");
            xpRow.Add(xpToText);
            xpNextText = Ui.Text("", "skill-xp-next");
            xpRow.Add(xpNextText);
            col.Add(xpRow);
            var barsRow = Ui.Div("row", "skill-bars-row");
            var bars = Ui.Div("skill-bars");
            xpBar = new Bar("bar-xp").Ease();
            xpBar.SetColor(color);
            bars.Add(xpBar);
            profBar = new Bar("bar-skill-prof").Ease();
            bars.Add(profBar);
            barsRow.Add(bars);
            barsRow.Add(HeaderIcons(skill));
            col.Add(barsRow);
            // "Questing proficiency 2%".
            var profRow = Ui.Div("row", "skill-prof-row");
            profRow.Add(Art.Sprite(Art.Load("Ui", "icon_proficiency"), 0, "Proficiency", "skill-prof-icon"));
            profText = Ui.Text("", "skill-prof-text");
            profRow.Add(profText);
            HoverCard.Hint(profRow, "Every quest you finish adds its share, more for longer quests with higher requirements. Reaching a step unlocks bonus Questing XP.");
            col.Add(profRow);
            main.Add(col);
            SkillPanel.Halo(badge, "tier-halo-badge", 40, false);
            SkillPanel.Halo(xpBar, "tier-halo-bar", 16, true);
            header.Add(SkillPanel.HeaderFoldButton(header, "min.skill.header/" + skill.Id));
            // Master: the glows breathe, as on a skill page.
            Root.schedule.Execute(() => { if (shownTier == LevelTier.Master) Root.ToggleInClassList("tier-glow-dim"); }).Every(1600);
            return header;
        }

        VisualElement HeaderIcons(SkillDef skill)
        {
            var icons = Ui.Div("skill-header-icons");
            aboutWindow = new SkillAbout(game, skill);
            Button aBtn = null;
            aBtn = Ui.Btn("", () => aboutWindow.Open(aBtn), "btn-ghost", "header-icon-btn");
            aBtn.Add(Art.Sprite(Art.Load("Ui", "icon_about"), 0, "About", "header-icon"));
            HoverCard.Hint(aBtn, "About " + skill.Name);
            icons.Add(aBtn);
            Button pBtn = null;
            pBtn = Ui.Btn("", () => SkillProficiencyWindow.Open(pBtn, game, skill), "btn-ghost", "header-icon-btn", "header-skill-prof-btn");
            pBtn.Add(Art.Sprite(Art.Load("Ui", "icon_proficiency"), 0, "Proficiency", "header-icon", "header-prof-icon"));
            HoverCard.Hint(pBtn, skill.Name + " proficiency: its unlocks and your quests");
            icons.Add(pBtn);
            return icons;
        }

        void RefreshHeader()
        {
            var ss = game.State.Skill(SkillIds.Questing);
            int lvl = ss.Level, pct = game.SkillProficiency(SkillIds.Questing);
            int tier = Settings.LevelTiers ? LevelTier.For(lvl) : 0;
            if (tier != shownTier) { shownTier = tier; SkillPanel.ShowTier(Root, tier); }
            if (!new Stamp().Add(Math.Floor(ss.Xp)).Add(lvl).Add(pct).Changed(ref headStamp)) return;
            xpBar.Set(XpTable.ProgressToNext(ss.Xp));
            miniXpBar.Set(XpTable.ProgressToNext(ss.Xp));
            profBar.Set(pct / 100.0);
            bool max = lvl >= XpTable.MaxLevel;
            Ui.SetText(levelText, "LV " + lvl);
            Ui.SetText(miniLevelText, "LV " + lvl);
            Ui.SetText(xpText, max ? Format.Whole(ss.Xp) : Format.Whole(ss.Xp) + " / " + Format.Whole(XpTable.XpForLevel(lvl + 1)));
            Ui.SetText(xpToText, max ? "max level" : Format.Whole(XpTable.XpForLevel(lvl + 1) - ss.Xp) + " to");
            Ui.SetText(xpNextText, max ? "" : "LV " + (lvl + 1));
            Ui.SetText(profText, "Questing proficiency " + pct + "%");
        }
    }
}
