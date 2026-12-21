using System.Collections.Generic;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Popup from the proficiency button of a combat style's page: the style's proficiency (Core <see cref="Abilities"/>:
    /// 1-99, from landing hits), its bar, and what each level unlocks (abilities and rotation slots), reached ones lit.
    /// </summary>
    public static class StyleProficiencyWindow
    {
        sealed class Unlock { public int Level; public string Name, Text; public UnityEngine.Texture2D Icon; }

        public static void Open(VisualElement from, Game game, SkillDef skill)
        {
            var body = Ui.Div("skill-prof", "style-prof");
            Fill(body, game, skill);
            var layer = Popup.Open(from, Art.Skill(skill.Id), skill.Name + " proficiency", null, body, "skill-prof-popup");
            Popup.Live(layer, body, () =>
            {
                double xp = Abilities.ProficiencyXp(game.State, skill.Id);
                return Abilities.Level(game.State, skill.Id) * 1000L + (int)(XpTable.ProgressToNext(xp) * 100);
            }, b => Fill(b, game, skill));
        }

        static void Fill(VisualElement body, Game game, SkillDef skill)
        {
            var c = game.Content;
            var st = game.State;
            int level = Abilities.Level(st, skill.Id);
            double xp = Abilities.ProficiencyXp(st, skill.Id);

            var intro = Ui.Div("row", "skill-prof-intro");
            intro.Add(Banner.Frame(Art.Sprite(Art.Load("Ui", "icon_proficiency"), 0, "Proficiency"), "skill-prof-frame"));
            intro.Add(Ui.Text("Every " + skill.Name + " hit you land raises it. It unlocks abilities for your rotation and more rotation slots.", "skill-prof-sub"));
            body.Add(intro);

            var top = Ui.Div("row", "skill-prof-top");
            top.Add(Ui.Text(level.ToString(), "skill-prof-big"));
            var topCol = Ui.Div("skill-prof-top-col");
            var bar = new Bar("skill-prof-bar");
            bar.Set(XpTable.ProgressToNext(xp));
            topCol.Add(bar);
            var line = Ui.Div("row", "skill-prof-line");
            line.Add(Ui.Text(level >= XpTable.MaxLevel ? "Max proficiency" : Format.Whole(XpTable.XpForLevel(level + 1) - xp) + " to " + (level + 1), "skill-prof-count"));
            line.Add(Ui.Text(Abilities.Slots(level) + " rotation slots", "skill-prof-next"));
            topCol.Add(line);
            top.Add(topCol);
            body.Add(top);

            var unlocks = new List<Unlock>();
            foreach (var a in c.AbilitiesFor(skill.Id))
                unlocks.Add(new Unlock { Level = a.Proficiency, Name = a.Name, Text = a.Description, Icon = Art.Ability(a.Id) });
            int prev = 0;
            for (int i = 0; i < Abilities.SlotLevels.Length; i++)
            {
                int at = Abilities.SlotLevels[i];
                if (at > 1 && at != prev) unlocks.Add(new Unlock { Level = at, Name = "Rotation slot " + (i + 1), Text = "One more ability in your rotation", Icon = Art.Load("Ui", "unlock") });
                prev = at;
            }
            unlocks.Sort((a, b) => a.Level.CompareTo(b.Level));
            Unlock next = null;
            foreach (var u in unlocks) if (u.Level > level && next == null) next = u;

            body.Add(Banner.Section("Unlocks", "switch abilities on in the Abilities card", "skill-prof-section"));
            foreach (var u in unlocks)
            {
                bool active = level >= u.Level, isNext = u == next;
                var row = Banner.DimCard("row", "skill-prof-unlock", "style-prof-unlock");
                row.EnableInClassList("active", active);
                row.EnableInClassList("next", isNext);
                row.EnableInClassList("locked", !active && !isNext);
                row.Add(Banner.Tag("P " + u.Level, "skill-prof-unlock-pct"));
                row.Add(Banner.Well(Art.Sprite(u.Icon, 0, u.Name, "style-prof-icon"), "style-prof-well"));
                var col = Ui.Div("style-prof-col");
                col.Add(Ui.Text(u.Name, "style-prof-name"));
                col.Add(Ui.Text(u.Text, "skill-prof-unlock-text"));
                row.Add(col);
                var state = Ui.Div("row", "skill-prof-unlock-state");
                if (active)
                {
                    state.Add(Banner.Gem("skill-prof-gem"));
                    state.Add(Ui.Text("UNLOCKED", "skill-prof-active"));
                }
                else if (isNext) state.Add(Ui.Text((u.Level - level) + " to go", "skill-prof-togo"));
                else state.Add(Art.Sprite(Art.Load("Ui", "lock"), 0, "Locked", "skill-prof-lock"));
                row.Add(state);
                body.Add(row);
            }
        }
    }
}
