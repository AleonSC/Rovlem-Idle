using System.Collections.Generic;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// A skill's About window (the About icon in the skill header): what the skill is in broad strokes
    /// (<see cref="SkillDef.About"/> and <see cref="SkillDef.Flavor"/>), the skills it uses and feeds as icon chips
    /// (<see cref="GameContent.SkillsFeeding"/>, <see cref="SkillDef.Feeds"/>), then "Your bonuses": work speed, bonus
    /// yield and (recipes) material saver as plain percentages, each with a bar split by source and the sources under it
    /// (<see cref="SkillBonuses"/>). The detailed rules are on the skill's wiki page (<see cref="SkillDef.HowTo"/>).
    /// </summary>
    public sealed class SkillAbout
    {
        readonly Game game;
        readonly SkillDef skill;
        /// <summary>The window's contents; kept between openings so <see cref="Refresh"/> can keep it current.</summary>
        readonly VisualElement body;
        readonly Tile speed, yield, keep;

        public SkillAbout(Game game, SkillDef skill)
        {
            this.game = game;
            this.skill = skill;
            body = Ui.Div("about-body");
            body.Add(Ui.Text(skill.About ?? "", "about-text"));
            if (!string.IsNullOrEmpty(skill.Flavor)) body.Add(Ui.Text(skill.Flavor, "about-text", "about-flavor"));

            var uses = game.Content.SkillsFeeding(skill.Id);
            if (uses.Count > 0) Links("Uses", uses);
            if (skill.Feeds.Count > 0) Links("Feeds into", skill.Feeds);

            if (skill.Nodes.Count == 0) return; // combat styles, Hitpoints, Questing: no node bonuses
            bool recipes = skill.Kind == SkillKind.Processing;
            body.Add(Banner.Section("Your bonuses", null, "about-section"));
            speed = new Tile(body, "icon_time", "Work speed", "How quickly each action finishes", "FASTER", "Base speed",
                "Shop upgrades, proficiency and gear make you faster.", null);
            yield = new Tile(body, "icon_plus", "Bonus yield", recipes ? "Chance a recipe makes double" : "Chance of extra resources each action",
                "CHANCE", "None yet", recipes ? "Surplus in the Shop, proficiency, gloves, blessings and potions raise it."
                    : "Proficiency, gloves, blessings and potions raise it (your level doesn't).",
                recipes ? null : "Each node's own proficiency adds more on top.");
            if (recipes)
                keep = new Tile(body, "icon_success", "Material saver", "Chance a recipe uses no materials", "CHANCE", "None yet",
                    "Thrift in the Shop raises it.", "Each recipe's own proficiency adds more on top.");
        }

        void Links(string title, List<SkillLink> links)
        {
            body.Add(Banner.Section(title, null, "about-section"));
            var row = Ui.Div("about-links");
            foreach (var l in links)
            {
                var other = game.Content.Skill(l.SkillId);
                if (other == null) continue;
                var chip = Ui.Div("about-link");
                chip.Add(Art.Sprite(Art.Skill(other.Id), 0, other.Name, "about-link-icon"));
                chip.Add(Ui.Text(other.Name, "about-link-name"));
                chip.Add(Ui.Text(l.What, "about-link-what"));
                row.Add(HoverCard.Attach(chip, WikiKind.Skill, other.Id));
            }
            body.Add(row);
        }

        /// <summary>Opens the window from <paramref name="from"/> (the About icon).</summary>
        public void Open(VisualElement from)
        {
            Refresh();
            // Under the title: "◆ GATHERING SKILL ◆" in gold caps (the font has no ◆: Banner.Gem draws them).
            var kicker = Ui.Div("row", "about-kicker");
            kicker.Add(Banner.Gem("about-kicker-gem"));
            kicker.Add(Ui.Text(KindName(skill.Kind), "about-kicker-text"));
            kicker.Add(Banner.Gem("about-kicker-gem"));
            Popup.Open(from, Art.Skill(skill.Id), "About " + skill.Name, kicker, body, "about-popup");
        }

        static string KindName(SkillKind k)
        {
            return k == SkillKind.Processing ? "PROCESSING SKILL" : k == SkillKind.Combat ? "COMBAT SKILL" : k == SkillKind.Quest ? "QUEST SKILL" : "GATHERING SKILL";
        }

        /// <summary>Redraws the bonuses (when stats change; cheap enough to run while closed).</summary>
        public void Refresh()
        {
            if (speed == null) return;
            var b = SkillBonuses.Of(game, skill.Id);
            speed.Set("+" + Format.Percent(b.SpeedTotal), b.Speed, b.SpeedTotal, System.Math.Max(1, b.SpeedTotal));
            yield.Set(Format.Percent(b.ExtraTotal), b.Extra, b.ExtraTotal, System.Math.Max(1, b.ExtraTotal));
            if (keep != null) keep.Set(Format.Percent(b.KeepTotal), b.Keep, b.KeepTotal, 1);
        }

        /// <summary>One bonus: icon well, name and what it means, the total big on the right (or a dim "Base speed"),
        /// a bar split by source and the sources under it, and an optional note.</summary>
        sealed class Tile
        {
            readonly VisualElement root, bar, sources;
            readonly Label value, unit, empty;
            readonly string emptyText;

            public Tile(VisualElement parent, string icon, string name, string what, string unitText, string emptyValue, string emptyHint, string note)
            {
                root = Ui.Div("about-stat-tile");
                var top = Ui.Div("row", "about-stat-top");
                top.Add(Banner.Well(Art.Sprite(Art.Load("Ui", icon), 0, name), "about-stat-well"));
                var col = Ui.Div("about-stat-col");
                col.Add(Ui.Text(name, "h2", "about-stat-name"));
                col.Add(Ui.Text(what, "about-stat-what"));
                top.Add(col);
                var val = Ui.Div("about-stat-value-col");
                value = Ui.Text("", "about-stat-value");
                unit = Ui.Text(unitText, "about-stat-unit");
                val.Add(value);
                val.Add(unit);
                top.Add(val);
                root.Add(top);
                bar = Ui.Div("row", "about-stat-bar");
                root.Add(bar);
                sources = Ui.Div("row", "about-stat-sources");
                root.Add(sources);
                emptyText = emptyValue;
                empty = Ui.Text(emptyHint, "about-stat-note");
                root.Add(empty);
                if (note != null) root.Add(Ui.Text(note, "about-stat-note", "about-stat-extra-note"));
                parent.Add(root);
            }

            /// <summary>Shows <paramref name="total"/> (a fraction) as <paramref name="text"/>; the bar's full width is
            /// <paramref name="scale"/>, each part's segment its share of the total.</summary>
            public void Set(string text, List<BonusPart> parts, double total, double scale)
            {
                bool any = parts.Count > 0;
                root.EnableInClassList("active", any);
                Ui.SetText(value, any ? text : emptyText);
                Ui.Show(unit, any);
                Ui.Show(bar, any);
                Ui.Show(sources, any);
                Ui.Show(empty, !any);
                bar.Clear();
                sources.Clear();
                double sum = 0;
                foreach (var p in parts) sum += p.Value;
                foreach (var p in parts)
                {
                    string tone = Tone(p.Source);
                    var seg = Ui.Div("about-stat-seg", tone);
                    seg.style.width = Length.Percent((float)(100 * (sum > 0 ? p.Value / sum : 0) * total / scale));
                    bar.Add(seg);
                    var src = Ui.Div("row", "about-stat-source");
                    src.Add(Ui.Div("about-stat-dot", tone));
                    src.Add(Ui.Text(p.Source, "about-stat-source-name"));
                    src.Add(Ui.Text("+" + Format.Percent(p.Value), "about-stat-source-value"));
                    sources.Add(src);
                }
            }

            /// <summary>Colour group of a source: proficiency (blue), blessing (violet), gear and potions (pale),
            /// the shop and quests (gold).</summary>
            static string Tone(string source)
            {
                if (source == "Proficiency") return "src-prof";
                if (source == "Blessing") return "src-blessing";
                if (source == "Gloves" || source == "Jewellery" || source == "Potion") return "src-gear";
                return "src-shop";
            }
        }
    }
}
