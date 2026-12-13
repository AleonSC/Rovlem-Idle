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
    /// cards for economy, gathering, combat, thieving and items. Values refresh twice a second.
    /// </summary>
    public sealed class StatisticsPanel : Panel
    {
        const int LegendSkills = 6;
        readonly Game game;
        readonly VisualElement body;
        readonly StatsGraphs graphs;
        readonly List<KeyValuePair<Label, Func<string>>> rows = new List<KeyValuePair<Label, Func<string>>>();
        readonly List<KeyValuePair<Label, VisualElement>> folds = new List<KeyValuePair<Label, VisualElement>>(); // count label, body
        readonly List<Action> live = new List<Action>();
        float nextRefresh;
        int builtItems = -1;

        public StatisticsPanel(Game game) : base("panel", "stats-panel")
        {
            this.game = game;
            var scroll = new Carousel("panel-scroll");
            body = Ui.Div("log-body", "stats-body");
            scroll.Add(body);
            Root.Add(scroll);
            graphs = new StatsGraphs(game);
        }

        public override void OnShow() { builtItems = -1; nextRefresh = 0; graphs.Invalidate(); }

        public override void Refresh()
        {
            if (UnityEngine.Time.unscaledTime < nextRefresh) return;
            nextRefresh = UnityEngine.Time.unscaledTime + 0.5f;
            int items = Completion.Of(game.Content, game.State).Items.Found;
            if (items != builtItems) { builtItems = items; Build(); }
            Update();
            graphs.Refresh();
        }

        void Update()
        {
            foreach (var r in rows) Ui.SetText(r.Key, r.Value());
            foreach (var a in live) a();
        }

        void Build()
        {
            body.Clear();
            rows.Clear();
            live.Clear();
            folds.Clear();
            var st = game.State;
            var s = st.Stats;
            var c = game.Content;

            Banner();

            // ---- Record tiles ----
            var tiles = Ui.Div("stats-tiles");
            body.Add(tiles);
            Tile(tiles, Art.Load("Ui", "icon_hit"), "Clicks", () => Format.Whole(Sum("skill.clicks.") + s.Get(Stat.CombatClicks)), null);
            Tile(tiles, Art.Skill("pets"), "Pets found", () => st.Pets.Count.ToString(), () => "/ " + c.PetList.Count);
            Tile(tiles, Art.Item("wish_orb_1"), "Wish orbs found", () => Format.Whole(s.Get(Stat.WishOrbsFound)), null);
            Tile(tiles, Art.Skill("achievements"), "Achievements", () => st.Achievements.Count.ToString(), () => "/ " + c.AchievementList.Count);

            Fold(body, "Graphs", "graphs").Add(graphs.Root); // kept across rebuilds, so the chosen tab, range and hidden lines stay

            Skills();

            // ---- Settings-style cards, two per row ----
            var pair = Pair();
            var eco = Section(pair, "Economy");
            Row(eco, "Coins from selling", () => Format.Whole(s.Get(Stat.CoinsFromSales)));
            Row(eco, "Coins paid for overtime", () => Format.Whole(s.Get(Stat.OvertimeCoins)));
            Row(eco, "Overtime booked", () => Format.Whole(s.Get(Stat.OvertimeShifts)) + "h");
            Row(eco, "Foreman trips", () => Format.Whole(s.Get(Stat.ForemanTripsTotal)));
            var gat = Section(pair, "Gathering");
            Row(gat, "Items obtained", () => Format.Whole(Sum("item.gained.")));
            Row(gat, "Foraging junk", () => Format.Whole(Sum("skill.junk.")));
            Row(gat, "Total XP", () => Format.Whole(TotalXp()));
            Row(gat, "Profile created", () => st.CreatedUtc.ToLocalTime().ToString("d MMM yyyy"));

            pair = Pair();
            var cb = Section(pair, "Combat");
            Row(cb, "Time fighting", () => Format.Duration(s.Get(Stat.CombatSeconds)));
            Row(cb, "Monsters killed", () => Format.Whole(Sum("combat.kills.")));
            Row(cb, "Hit rate", () =>
            {
                double h = s.Get(Stat.Hits), total = h + s.Get(Stat.Misses);
                return total == 0 ? "-" : Format.PercentDone(h / total);
            });
            Row(cb, "Damage dealt", () => Format.Whole(s.Get(Stat.DamageDealt)));
            Row(cb, "Damage taken", () => Format.Whole(s.Get(Stat.DamageTaken)));
            Row(cb, "Critical hits", () => Format.Whole(s.Get(Stat.Crits)));
            Row(cb, "Counter-attacks", () => Format.Whole(s.Get(Stat.Counters)));
            Row(cb, "Spells cast", () => Format.Whole(s.Get(Stat.SpellsCast)));
            Row(cb, "Arrows fired", () => Format.Whole(s.Get(Stat.ArrowsFired)));
            Row(cb, "HP healed by lifesteal", () => Format.Whole(s.Get(Stat.HpLeeched)));
            Row(cb, "Double loot kills", () => Format.Whole(s.Get(Stat.DoubleLoot)));
            Row(cb, "Skill points spent", () => Format.Whole(s.Get(Stat.TalentRanks)));
            Row(cb, "Food eaten", () => Format.Whole(s.Get(Stat.FoodEaten)));
            Row(cb, "Deaths", () => Format.Whole(s.Get(Stat.Deaths)));
            Row(cb, "Totems used", () => Format.Whole(s.Get(Stat.TotemsUsed)));
            Row(cb, "XP from outfits", () => Format.Whole(s.Get(Stat.OutfitXp)));
            Row(cb, "XP from jewellery", () => Format.Whole(s.Get(Stat.JewelleryXp)));

            var right = Ui.Div("stats-col");
            pair.Add(right);
            var kills = Section(right, "Monsters killed");
            foreach (var m in c.MonsterList)
            {
                var id = m.Id;
                Row(kills, m.Name, () => Format.Whole(s.Get(Stat.Kills(id))), Art.Monster(id));
            }
            var tb = Section(right, "Thieving");
            Row(tb, "Times caught", () => Format.Whole(s.Get(Stat.SkillFails("thieving"))));
            Row(tb, "Stature lost", () => Format.Whole(s.Get(Stat.TheftDamage)));
            Row(tb, "Knocked out", () => Format.Whole(s.Get(Stat.KnockedOut)));
            Row(tb, "Tea drunk", () => Format.Whole(s.Get(Stat.TeaDrunk)));
            Row(tb, "Stature restored by tea", () => Format.Whole(s.Get(Stat.StatureRestored)));

            // ---- Items ----
            var it = Section(body, "Items obtained");
            bool any = false;
            foreach (var item in c.ItemList)
            {
                var id = item.Id;
                if (!Completion.HasItem(st, id)) continue;
                any = true;
                var row = Ui.Div("stats-row");
                var name = Ui.Div("stats-row-name");
                name.Add(Art.Sprite(Art.Item(id), Art.Px1, item.Name, "inline-icon"));
                name.Add(WikiLinks.Item(c, id));
                row.Add(name);
                var v = Ui.Text("", "stats-row-value");
                row.Add(v);
                rows.Add(new KeyValuePair<Label, Func<string>>(v, () => Format.Whole(s.Get(Stat.ItemGained(id)))));
                it.Add(row);
            }
            if (!any) it.Add(Ui.Text("Nothing obtained yet.", "stats-empty"));
            MarkEnds();

            Update();
        }

        /// <summary>The crest (total level), profile name, summary line, completion bar, and played / away wells.</summary>
        void Banner()
        {
            var st = game.State;
            var c = game.Content;
            var banner = Ui.Div("card", "stats-banner");
            body.Add(banner);

            var crest = Ui.Div("stats-crest");
            var inner = Ui.Div("stats-crest-inner");
            inner.Add(Ui.Text("TOTAL", "stats-crest-cap"));
            var lvl = Ui.Text("", "stats-crest-level");
            inner.Add(lvl);
            inner.Add(Ui.Text("LEVEL", "stats-crest-cap"));
            crest.Add(inner);
            banner.Add(crest);
            rows.Add(new KeyValuePair<Label, Func<string>>(lvl, () => st.TotalLevel(c).ToString()));

            var mid = Ui.Div("stats-banner-mid");
            mid.Add(Ui.Text("STATISTICS", "stats-kicker"));
            mid.Add(Ui.Text(st.ProfileName, "stats-name"));
            Live(mid, "stats-banner-sub", () => "Adventuring since " + st.CreatedUtc.ToLocalTime().ToString("d MMM yyyy")
                + "  ·  " + Format.Whole(TotalXp()) + " total xp  ·  " + Format.Whole(Sum("item.gained.")) + " items obtained");
            var comp = Ui.Div("stats-completion");
            var bar = new Bar("stats-completion-bar", "tone-gold").Ease();
            comp.Add(bar);
            var pct = Ui.Text("", "stats-completion-text");
            comp.Add(pct);
            mid.Add(comp);
            banner.Add(mid);
            live.Add(() =>
            {
                double f = Completion.Of(c, st).Overall.Fraction;
                bar.Set(Math.Max(f, 0.01));
                Ui.SetText(pct, Format.PercentDone(f) + " complete");
            });

            var wells = Ui.Div("stats-wells");
            Well(wells, "PLAYED", () => Format.Duration(st.PlayTimeSeconds));
            Well(wells, "AWAY (OFFLINE)", () => Format.Duration(st.Stats.Get(Stat.OfflineSeconds)));
            banner.Add(wells);
        }

        void Well(VisualElement parent, string label, Func<string> value)
        {
            var w = Ui.Div("stats-well");
            w.Add(Ui.Text(label, "stats-well-label"));
            Live(w, "stats-well-value", value);
            parent.Add(w);
        }

        void Tile(VisualElement parent, Texture2D icon, string label, Func<string> value, Func<string> of)
        {
            var t = Ui.Div("card", "stats-tile");
            t.Add(Art.Sprite(icon, Art.Px1, label, "stats-tile-icon"));
            var col = Ui.Div("stats-tile-col");
            col.Add(Ui.Text(label, "stats-tile-label"));
            var line = Ui.Div("stats-tile-line");
            Live(line, "stats-tile-value", value);
            if (of != null) Live(line, "stats-tile-of", of);
            col.Add(line);
            t.Add(col);
            parent.Add(t);
        }

        /// <summary>Time split bar and legend, then one card per skill, most time spent first.</summary>
        void Skills()
        {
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

            var skills = Fold(body, "Skills  ·  Time spent", "skills");
            double total = Sum("skill.seconds.");
            var split = Ui.Div("card", "stats-split");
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
                key.Add(Ui.Text(sk.Name + " " + Format.PercentDone(sec / total + 0.005), "stats-legend-text"));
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
                var card = Ui.Div("card", "stats-skill");
                var head = Ui.Div("stats-skill-head");
                var badge = Ui.Div("stats-skill-icon");
                badge.style.borderBottomColor = color;
                badge.Add(Art.Sprite(Art.Skill(id), Art.Px1, sk.Name));
                head.Add(badge);
                head.Add(Ui.Text(sk.Name, "stats-skill-name"));
                var lvl = Ui.Text("", "stats-skill-level");
                head.Add(lvl);
                card.Add(head);
                var bar = new Bar("stats-skill-bar").Ease();
                bar.SetColor(color);
                card.Add(bar);
                var foot = Ui.Div("stats-skill-foot");
                var actions = Ui.Text("", "stats-skill-meta");
                var time = Ui.Text("", "stats-skill-meta", "stats-skill-time");
                foot.Add(actions);
                foot.Add(time);
                card.Add(foot);
                grid.Add(card);
                live.Add(() =>
                {
                    var ss = st.Skill(id);
                    double n = s.Get(Stat.SkillActions(id));
                    Ui.SetText(lvl, ss.Level.ToString());
                    bar.Set(XpTable.ProgressToNext(ss.Xp));
                    Ui.SetText(actions, Format.Compact(n) + (n == 1 ? " action" : " actions"));
                    Ui.SetText(time, Format.Duration(s.Get(Stat.SkillSeconds(id))));
                    card.EnableInClassList("stats-untrained", ss.Xp <= 0 && n <= 0);
                });
                HoverCard.Attach(card, WikiKind.Skill, id);
            }
        }

        void Live(VisualElement parent, string cls, Func<string> value)
        {
            var l = Ui.Text("", cls);
            parent.Add(l);
            rows.Add(new KeyValuePair<Label, Func<string>>(l, value));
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

        /// <summary>A Settings-style section: gold title over a card of rows split by thin lines.</summary>
        VisualElement Section(VisualElement parent, string title)
        {
            var col = parent.ClassListContains("stats-col") || parent == body ? parent : Ui.Div("stats-col");
            if (col != parent) parent.Add(col);
            var card = Ui.Div("card", "stats-card");
            Fold(col, title, title.ToLowerInvariant()).Add(card);
            return card;
        }

        /// <summary>A gold section title that folds what follows it (open until toggled; saved per profile).
        /// Returns the body to add the section's content to.</summary>
        VisualElement Fold(VisualElement parent, string title, string key)
        {
            var box = Ui.Div("stats-fold");
            var head = Ui.Div("stats-fold-head");
            var caret = Ui.Div("stats-fold-caret");
            Art.Set(caret, Art.Load("Ui", "chevron_down"));
            head.Add(caret);
            head.Add(Ui.Text(title.ToUpperInvariant(), "stats-sec"));
            var count = Ui.Text("", "stats-fold-count"); // filled by MarkEnds: how much the section holds, seen while folded
            head.Add(count);
            HoverCard.Hint(head, "Show or hide " + title);
            var foldBody = Ui.Div("stats-fold-body");
            box.Add(head);
            box.Add(foldBody);
            parent.Add(box);
            folds.Add(new KeyValuePair<Label, VisualElement>(count, foldBody));
            Ui.Fold(box, head, "fold.stats/" + key, true);
            return foldBody;
        }

        /// <summary>"first" / "last" on rows, tiles and columns: no line above a card's first row, no gap after the last.</summary>
        void MarkEnds()
        {
            body.Query(className: "stats-card").ForEach(Ui.MarkEnds);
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

        void Row(VisualElement card, string label, Func<string> value, Texture2D icon = null)
        {
            var row = Ui.Div("stats-row");
            var name = Ui.Div("stats-row-name");
            if (icon != null) name.Add(Art.Sprite(icon, Art.Px1, label, "inline-icon"));
            name.Add(Ui.Text(label, "stats-row-label"));
            row.Add(name);
            var v = Ui.Text("", "stats-row-value");
            row.Add(v);
            rows.Add(new KeyValuePair<Label, Func<string>>(v, () =>
            {
                string t = value();
                v.EnableInClassList("stats-zero", t == "0" || t == "0h" || t == "0s" || t == "-");
                return t;
            }));
            card.Add(row);
        }
    }
}
