using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Lifetime statistics, "Hall of records" layout: a banner (total level crest, profile, completion, played/away),
    /// four record tiles, the stats graphs (<see cref="StatsGraphs"/>), the skills (time split bar + one card per skill, most trained first), then Settings-style
    /// cards for economy, gathering, combat, thieving and items. Values are read twice a second; a text is rebuilt only
    /// when its number changed. The body is built once; the items list is rebuilt when an item is obtained for the first
    /// time, and the skills (sorted by time spent) each time the panel opens.
    /// </summary>
    public sealed class StatisticsPanel : Panel
    {
        const int LegendSkills = 6;
        readonly Game game;
        readonly VisualElement body;
        readonly StatsGraphs graphs;
        /// <summary>A live value: its number read each refresh, its text rebuilt only when the number moved.</summary>
        sealed class LiveText
        {
            public Label Label;
            public Func<double> Value;
            public Func<double, string> Text;
            /// <summary>Dim the value while it reads as nothing ("0", "-").</summary>
            public bool MarkZero;
            public long Stamp;
        }

        readonly List<LiveText> rows = new List<LiveText>();
        /// <summary>The items list's rows (rebuilt with it).</summary>
        readonly List<LiveText> itemRows = new List<LiveText>();
        readonly List<KeyValuePair<Label, VisualElement>> folds = new List<KeyValuePair<Label, VisualElement>>(); // count label, body
        readonly List<Action> live = new List<Action>();
        /// <summary>The skills' live parts (rebuilt with the skills section).</summary>
        readonly List<Action> skillLive = new List<Action>();
        VisualElement skillsBody, itemsCard;
        Throttle refreshCheck;
        bool built, skillsDirty = true;
        int builtItems = -1;
        static readonly Func<double, string> Whole = Format.Whole;

        public StatisticsPanel(Game game) : base("panel", "stats-panel")
        {
            this.game = game;
            var scroll = new Carousel("panel-scroll");
            body = Ui.Div("log-body", "stats-body");
            scroll.Add(body);
            Root.Add(scroll);
            graphs = new StatsGraphs(game);
        }

        // The skills are re-sorted by time spent on each opening; the rest keeps (it updates in place).
        public override void OnShow() { skillsDirty = true; refreshCheck.Reset(); graphs.Invalidate(); }

        public override void Refresh()
        {
            if (!refreshCheck.Due(0.5f)) return;
            if (!built) Build();
            bool marks = false;
            if (skillsDirty) { skillsDirty = false; Skills(); marks = true; }
            int items = Completion.Of(game.Content, game.State).Items.Found;
            if (items != builtItems) { builtItems = items; Items(); marks = true; }
            if (marks) MarkEnds();
            Update(rows);
            Update(itemRows);
            foreach (var a in live) a();
            foreach (var a in skillLive) a();
            graphs.Refresh();
        }

        static void Update(List<LiveText> list)
        {
            foreach (var r in list)
            {
                double v = r.Value();
                if (!new Stamp().Add(v).Changed(ref r.Stamp)) continue;
                string t = r.Text(v);
                Ui.SetText(r.Label, t);
                if (r.MarkZero) r.Label.EnableInClassList("stats-zero", t == "0" || t == "0h" || t == "0s" || t == "-");
            }
        }

        void Build()
        {
            built = true;
            var st = game.State;
            var s = st.Stats;
            var c = game.Content;

            HallBanner();

            // ---- Record tiles ----
            var tiles = Ui.Div("stats-tiles");
            body.Add(tiles);
            Tile(tiles, Art.Load("Ui", "icon_hit"), "Clicks", () => Sum("skill.clicks.") + s.Get(Stat.CombatClicks), null);
            Tile(tiles, Art.Skill("pets"), "Pets found", () => st.Pets.Count, "/ " + c.PetList.Count);
            Tile(tiles, Art.Item("wish_orb_1"), "Wish orbs found", () => s.Get(Stat.WishOrbsFound), null);
            Tile(tiles, Art.Skill("achievements"), "Achievements", () => st.Achievements.Count, "/ " + c.AchievementList.Count);

            Fold(body, "Graphs", "graphs").Add(graphs.Root);

            skillsBody = Fold(body, "Skills  ·  Time spent", "skills");

            // ---- Settings-style cards, two per row ----
            var pair = Pair();
            var eco = Section(pair, "Economy");
            Row(eco, "Coins from selling", () => s.Get(Stat.CoinsFromSales));
            Row(eco, "Coins paid for overtime", () => s.Get(Stat.OvertimeCoins));
            Row(eco, "Overtime booked", () => s.Get(Stat.OvertimeShifts), v => Format.Whole(v) + "h");
            Row(eco, "Coins paid for temp workers", () => s.Get(Stat.TempWorkerCoins));
            Row(eco, "Coins paid for pet training", () => s.Get(Stat.PetTrainingCoins));
            Row(eco, "Coins paid for queue hours", () => s.Get(Stat.QueueHourCoins));
            Row(eco, "Coins paid for home decor", () => s.Get(Stat.DecorCoins));
            Row(eco, "Temp workers booked", () => s.Get(Stat.TempWorkerHours), v => Format.Whole(v) + "h");
            Row(eco, "Foreman trips", () => s.Get(Stat.ForemanTripsTotal));
            var gat = Section(pair, "Gathering");
            Row(gat, "Items obtained", () => Sum("item.gained."));
            Row(gat, "Foraging junk", () => Sum("skill.junk."));
            Row(gat, "Total XP", TotalXp);
            Row(gat, "Profile created", () => 0, v => st.CreatedUtc.ToLocalTime().ToString("d MMM yyyy"));

            pair = Pair();
            var cb = Section(pair, "Combat");
            Row(cb, "Time fighting", () => Math.Floor(s.Get(Stat.CombatSeconds)), Format.Duration);
            Row(cb, "Monsters killed", () => Sum("combat.kills."));
            Row(cb, "Hit rate", () =>
            {
                double h = s.Get(Stat.Hits), total = h + s.Get(Stat.Misses);
                return total == 0 ? -1 : h / total;
            }, v => v < 0 ? "-" : Format.PercentDone(v));
            Row(cb, "Damage dealt", () => s.Get(Stat.DamageDealt));
            Row(cb, "Damage taken", () => s.Get(Stat.DamageTaken));
            Row(cb, "Critical hits", () => s.Get(Stat.Crits));
            Row(cb, "Abilities used", () => s.Get(Stat.AbilitiesUsed));
            Row(cb, "Enemies stunned", () => s.Get(Stat.Stuns));
            Row(cb, "Hits your ward took", () => s.Get(Stat.HitsWarded));
            Row(cb, "Counter-attacks", () => s.Get(Stat.Counters));
            Row(cb, "Spells cast", () => s.Get(Stat.SpellsCast));
            Row(cb, "Arrows fired", () => s.Get(Stat.ArrowsFired));
            Row(cb, "HP healed by lifesteal", () => s.Get(Stat.HpLeeched));
            Row(cb, "Double loot kills", () => s.Get(Stat.DoubleLoot));
            Row(cb, "Scouting reports used", () => s.Get(Stat.ReportsUsed));
            Row(cb, "Sea charts used on voyages", () => s.Get(Stat.SuppliesUsed));
            Row(cb, "Skill points spent", () => s.Get(Stat.TalentRanks));
            Row(cb, "Food eaten", () => s.Get(Stat.FoodEaten));
            Row(cb, "Bites saved by Light Eater", () => s.Get(Stat.FoodSaved));
            Row(cb, "Killing blows lived through", () => s.Get(Stat.Undying));
            Row(cb, "Deaths", () => s.Get(Stat.Deaths));
            Row(cb, "Totems used", () => s.Get(Stat.TotemsUsed));
            Row(cb, "Potions drunk", () => s.Get(Stat.PotionsDrunk));
            Row(cb, "Potion doses used", () => s.Get(Stat.PotionDoses));
            Row(cb, "Incense sticks lit", () => s.Get(Stat.IncenseLit));
            Row(cb, "Devotion actions with incense", () => s.Get(Stat.IncenseActions));
            Row(cb, "Animals dedicated", () => s.Get(Stat.AnimalsDedicated));
            Row(cb, "Hours of Rites", () => s.Get(Stat.RiteSeconds) / 3600.0);
            Row(cb, "XP from outfits", () => s.Get(Stat.OutfitXp));
            Row(cb, "XP from skill proficiency", () => s.Get(Stat.ProficiencyXp));
            Row(cb, "XP from jewellery", () => s.Get(Stat.JewelleryXp));
            Row(cb, "XP from potions", () => s.Get(Stat.PotionXp));

            var right = Ui.Div("stats-col");
            pair.Add(right);
            var kills = Section(right, "Monsters killed");
            foreach (var m in c.MonsterList)
            {
                var id = m.Id;
                Row(kills, m.Name, () => s.Get(Stat.Kills(id)), null, Art.Monster(id));
            }
            var tb = Section(right, "Thieving");
            Row(tb, "Times caught", () => s.Get(Stat.SkillFails("thieving")));
            Row(tb, "Stature lost", () => s.Get(Stat.TheftDamage));
            Row(tb, "Knocked out", () => s.Get(Stat.KnockedOut));
            Row(tb, "Tea drunk", () => s.Get(Stat.TeaDrunk));
            Row(tb, "Stature restored by tea", () => s.Get(Stat.StatureRestored));
            var hb = Section(right, "Husbandry");
            Row(hb, "Animals cared for", () => s.Get(Stat.AnimalCare));
            var fb = Section(right, "Farming");
            Row(fb, "Compost made", () => s.Get(Stat.CompostMade));
            Row(fb, "Plantings composted", () => s.Get(Stat.CompostUsed));

            itemsCard = Section(body, "Items obtained");
        }

        /// <summary>One row per item obtained so far (rebuilt when there's a new one).</summary>
        void Items()
        {
            var st = game.State;
            var s = st.Stats;
            var c = game.Content;
            itemsCard.Clear();
            itemRows.Clear();
            bool any = false;
            foreach (var item in c.ItemList)
            {
                var id = item.Id;
                if (!Completion.HasItem(st, id)) continue;
                any = true;
                var row = Ui.Div("stats-row");
                var name = Ui.Div("stats-row-name");
                name.Add(Art.Sprite(Art.Item(id), 0, item.Name, "inline-icon", "stats-row-icon"));
                name.Add(WikiLinks.Item(c, id));
                row.Add(name);
                var v = Ui.Text("", "stats-row-value");
                row.Add(v);
                itemRows.Add(new LiveText { Label = v, Value = () => s.Get(Stat.ItemGained(id)), Text = Whole });
                itemsCard.Add(row);
            }
            if (!any) itemsCard.Add(Ui.Text("Nothing obtained yet.", "stats-empty"));
        }

        /// <summary>The crest (total level), profile name, summary line, completion bar, and played / away wells.</summary>
        void HallBanner()
        {
            var st = game.State;
            var c = game.Content;
            var banner = Banner.Card("stats-banner");
            body.Add(banner);

            var crest = Ui.Div("stats-crest");
            crest.Add(Ui.Text("TOTAL", "stats-crest-cap"));
            var lvl = Ui.Text("", "stats-crest-level");
            crest.Add(lvl);
            crest.Add(Ui.Text("LEVEL", "stats-crest-cap"));
            banner.Add(crest);
            rows.Add(new LiveText { Label = lvl, Value = () => st.TotalLevel(c), Text = Whole });

            var mid = Ui.Div("stats-banner-mid");
            Label kickerText;
            mid.Add(Banner.Kicker("STATISTICS", out kickerText, "stats-kicker"));
            mid.Add(Banner.Plank(st.ProfileName, false, "stats-plank"));
            var subLine = Ui.Text("", "stats-banner-sub");
            mid.Add(subLine);
            long subStamp = 0;
            live.Add(() =>
            {
                double xp = TotalXp(), items = Sum("item.gained.");
                if (!new Stamp().Add(Math.Floor(xp)).Add(items).Changed(ref subStamp)) return;
                Ui.SetText(subLine, "Adventuring since " + st.CreatedUtc.ToLocalTime().ToString("d MMM yyyy")
                    + "  ·  " + Format.Whole(xp) + " total xp  ·  " + Format.Whole(items) + " items obtained");
            });
            var comp = Ui.Div("stats-completion");
            var bar = new Bar("stats-completion-bar", "tone-gold").Ease();
            comp.Add(bar);
            var pct = Ui.Text("", "stats-completion-text");
            comp.Add(pct);
            mid.Add(comp);
            banner.Add(mid);
            rows.Add(new LiveText
            {
                Label = pct, Value = () => Completion.Of(c, st).Overall.Fraction,
                Text = f => { bar.Set(Math.Max(f, 0.01)); return Format.PercentDone(f) + " complete"; },
            });

            var wells = Ui.Div("stats-wells");
            Well(wells, "PLAYED", () => Math.Floor(st.PlayTimeSeconds));
            Well(wells, "AWAY (OFFLINE)", () => Math.Floor(st.Stats.Get(Stat.OfflineSeconds)));
            Ui.MarkEnds(wells);
            banner.Add(wells);
        }

        /// <summary>A played / away well: a duration in whole seconds.</summary>
        void Well(VisualElement parent, string label, Func<double> seconds)
        {
            var w = Ui.Div("stats-well");
            w.Add(Ui.Text(label, "stats-well-label"));
            Live(w, "stats-well-value", seconds, Format.Duration);
            parent.Add(w);
        }

        void Tile(VisualElement parent, Texture2D icon, string label, Func<double> value, string of)
        {
            var t = Ui.Div("stats-tile");
            t.Add(Art.Sprite(icon, Art.Px1, label, "stats-tile-icon"));
            var col = Ui.Div("stats-tile-col");
            col.Add(Ui.Text(label.ToUpperInvariant(), "stats-tile-label"));
            var line = Ui.Div("stats-tile-line");
            Live(line, "stats-tile-value", value, Whole);
            if (of != null) line.Add(Ui.Text(of, "stats-tile-of"));
            col.Add(line);
            t.Add(col);
            parent.Add(t);
        }

        /// <summary>Time split bar and legend, then one card per skill, most time spent first.</summary>
        void Skills()
        {
            skillsBody.Clear();
            skillLive.Clear();
            var st = game.State;
            var s = st.Stats;
            var list = new List<SkillDef>(game.Content.SkillList);
            var order = new Dictionary<string, int>();
            for (int i = 0; i < list.Count; i++) order[list[i].Id] = i;
            list.Sort((a, b) =>
            {
                int t = s.Get(Stat.SkillSeconds(b.Id)).CompareTo(s.Get(Stat.SkillSeconds(a.Id)));
                if (t != 0) return t;
                t = st.Skill(b.Id).Xp.CompareTo(st.Skill(a.Id).Xp);
                return t != 0 ? t : order[a.Id].CompareTo(order[b.Id]);
            });

            var skills = skillsBody;
            double total = Sum("skill.seconds.");
            var split = Ui.Div("stats-split");
            skills.Add(split);
            var strip = Ui.Div("stats-split-bar");
            var legend = Ui.Div("stats-legend");
            split.Add(strip);
            split.Add(legend);
            int shown = 0;
            foreach (var sk in list)
            {
                double sec = s.Get(Stat.SkillSeconds(sk.Id));
                if (sec <= 0) break;
                var seg = Ui.Div("stats-split-seg");
                seg.style.flexGrow = (float)sec;
                seg.style.backgroundColor = Theme.Skill(sk.Id);
                HoverCard.Hint(seg, sk.Name + ": " + Format.Duration(sec));
                strip.Add(seg);
                if (shown++ >= LegendSkills) continue;
                var key = Ui.Div("stats-legend-key");
                var sw = Ui.Div("stats-legend-swatch");
                sw.style.backgroundColor = Theme.Skill(sk.Id);
                key.Add(sw);
                key.Add(Ui.Text(sk.Name, "stats-legend-text"));
                key.Add(Ui.Text(Format.PercentDone(sec / total + 0.005), "stats-legend-pct"));
                legend.Add(key);
            }
            if (shown == 0)
            {
                strip.Add(Ui.Div("stats-split-empty"));
                legend.Add(Ui.Text("Train a skill and its share of your time shows here.", "stats-legend-text"));
            }

            var grid = Ui.Div("stats-skills");
            skills.Add(grid);
            foreach (var sk in list)
            {
                var id = sk.Id;
                var color = Theme.Skill(id);
                var card = Banner.Card("dim", "stats-skill");
                var head = Ui.Div("stats-skill-head");
                var badge = Ui.Div("stats-skill-icon");
                badge.style.borderTopColor = color;
                badge.style.borderRightColor = color;
                badge.style.borderBottomColor = color;
                badge.style.borderLeftColor = color;
                badge.Add(Art.Sprite(Art.Skill(id), 0, sk.Name, "stats-skill-sprite"));
                head.Add(badge);
                head.Add(Ui.Text(sk.Name, "stats-skill-name"));
                var lvl = Banner.Tag("", "stats-skill-level");
                head.Add(lvl);
                card.Add(head);
                var bar = new Bar("stats-skill-bar").Ease();
                bar.SetColor(color);
                card.Add(bar);
                var foot = Ui.Div("stats-skill-foot");
                var actions = Ui.Text("", "stats-skill-meta");
                var time = Ui.Text("", "stats-skill-meta");
                foot.Add(actions);
                foot.Add(time);
                card.Add(foot);
                var cell = Ui.Div("stats-skill-cell"); // a quarter of the row; its padding is the gap between cards
                cell.Add(card);
                grid.Add(cell);
                long stamp = 0;
                skillLive.Add(() =>
                {
                    var ss = st.Skill(id);
                    double n = s.Get(Stat.SkillActions(id)), secs = Math.Floor(s.Get(Stat.SkillSeconds(id)));
                    bar.Set(XpTable.ProgressToNext(ss.Xp));
                    if (!new Stamp().Add((long)ss.Level).Add(n).Add(secs).Add(ss.Xp <= 0).Changed(ref stamp)) return;
                    Ui.SetText(lvl, ss.Level.ToString());
                    Ui.SetText(actions, Format.Compact(n) + (n == 1 ? " action" : " actions"));
                    Ui.SetText(time, Format.Duration(secs));
                    card.EnableInClassList("stats-untrained", ss.Xp <= 0 && n <= 0);
                });
                HoverCard.Attach(card, WikiKind.Skill, id);
            }
        }

        void Live(VisualElement parent, string cls, Func<double> value, Func<double, string> text)
        {
            var l = Ui.Text("", cls);
            parent.Add(l);
            rows.Add(new LiveText { Label = l, Value = value, Text = text });
        }

        double TotalXp()
        {
            double t = 0;
            foreach (var kv in game.State.Skills) t += kv.Value.Xp;
            return t;
        }

        double Sum(string prefix) { return game.State.Stats.SumPrefix(prefix); }

        VisualElement Pair()
        {
            var p = Ui.Div("stats-pair");
            body.Add(p);
            return p;
        }

        /// <summary>A record card: a fold title over a dim banner card of "label … value" rows split by thin lines.
        /// Returns the box to add rows to.</summary>
        VisualElement Section(VisualElement parent, string title)
        {
            var col = parent.ClassListContains("stats-col") || parent == body ? parent : Ui.Div("stats-col");
            if (col != parent) parent.Add(col);
            var card = Banner.Card("dim", "stats-card");
            var rowsBox = Ui.Div("stats-card-rows"); // the rows sit in their own box, so Clear and MarkEnds skip the card's frame line
            card.Add(rowsBox);
            Fold(col, title, title.ToLowerInvariant()).Add(card);
            return rowsBox;
        }

        /// <summary>A gold section title that folds what follows it (open until toggled; saved per profile).
        /// Returns the body to add the section's content to.</summary>
        VisualElement Fold(VisualElement parent, string title, string key)
        {
            var box = Ui.Div("stats-fold");
            // Chevron, then a kit section title: gold caps, dim count (filled by MarkEnds: how much the section holds,
            // seen while folded) and a fading rule.
            Label count;
            var head = Banner.Section(title, out count, "stats-fold-head");
            count.AddToClassList("stats-fold-count");
            var caret = Ui.Div("stats-fold-caret");
            Art.Set(caret, Art.Load("Ui", "chevron_down"));
            head.Insert(0, caret);
            HoverCard.Hint(head, "Show or hide " + title);
            var foldBody = Ui.Div("stats-fold-body");
            box.Add(head);
            box.Add(foldBody);
            parent.Add(box);
            folds.Add(new KeyValuePair<Label, VisualElement>(count, foldBody));
            FoldMotion.Bind(box, head, foldBody, "fold.stats/" + key, true);
            return foldBody;
        }

        /// <summary>"first" / "last" on rows, tiles and columns: no line above a card's first row, no gap after the last.</summary>
        void MarkEnds()
        {
            body.Query(className: "stats-card-rows").ForEach(Ui.MarkEnds);
            body.Query(className: "stats-pair").ForEach(Ui.MarkEnds);
            body.Query(className: "stats-tiles").ForEach(Ui.MarkEnds);
            foreach (var f in folds)
            {
                int n = 0;
                f.Value.Query(className: "stats-row").ForEach(_ => n++);
                f.Value.Query(className: "stats-skill").ForEach(_ => n++);
                Ui.SetText(f.Key, n > 0 ? n.ToString() : "");
            }
        }

        /// <summary>A "label  value" row; <paramref name="text"/> formats the value (default: a whole number).</summary>
        void Row(VisualElement card, string label, Func<double> value, Func<double, string> text = null, Texture2D icon = null)
        {
            var row = Ui.Div("stats-row");
            var name = Ui.Div("stats-row-name");
            if (icon != null) name.Add(Art.Sprite(icon, 0, label, "inline-icon", "stats-row-icon"));
            name.Add(Ui.Text(label, "stats-row-label"));
            row.Add(name);
            var v = Ui.Text("", "stats-row-value");
            row.Add(v);
            rows.Add(new LiveText { Label = v, Value = value, Text = text ?? Whole, MarkZero = true });
            card.Add(row);
        }
    }
}
