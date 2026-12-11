using System;
using System.Collections.Generic;
using UnityEngine.UIElements;
using Rovlem.Util;

namespace Rovlem.Unity.UI
{
    /// <summary>
    /// The "Welcome back" panel, shared by the in-game modal (<see cref="OfflineModal"/>) and the keep doors
    /// (<see cref="Transitions"/>): a header (title, subtitle, time-away pill), a scrolling body of report sections and
    /// a Collect footer. Sections, in order: alerts (Reaper), totals, highlights (level-ups, pets, achievements), then
    /// two columns: your action and foremen on the left, loot and extras on the right. Empty ones are left out.
    /// Each section is a direct child of <see cref="Body"/> with class "away-sec", so the doors can reveal them
    /// one after another (<see cref="Reveal"/>). The look is in Rovlem.uss ("Away report").
    /// </summary>
    public sealed class AwayReport
    {
        /// <summary>Root: the frame (size classes go here) holding the drop shadow and <see cref="Panel"/>, the card.</summary>
        public readonly VisualElement Root, Panel, Header;
        public readonly VisualElement Body;
        public readonly Button Collect;
        readonly GameRunner runner;
        readonly Label title, subtitle, pillText;
        readonly VisualElement pill, footer;
        readonly Carousel scroll;
        /// <summary>Hover cards and wiki links on items (off on the doors: they sit above the hover layer).</summary>
        readonly bool live;
        readonly Action leave;

        public AwayReport(GameRunner runner, Action collect, bool live, params string[] classes)
        {
            this.runner = runner;
            this.live = live;
            leave = collect;
            Root = Ui.Div(classes);
            Root.AddToClassList("away-frame");
            // UI Toolkit has no box-shadow: a 9-sliced soft shadow sprite sits behind the card, outside its clip.
            Root.Add(Ui.Div("away-shadow"));
            Panel = Ui.Div("card", "away");
            Root.Add(Panel);

            Header = Ui.Div("away-header");
            title = Ui.Text("", "away-title");
            subtitle = Ui.Text("", "away-subtitle");
            pill = Ui.Div("away-pill");
            pill.Add(Art.Sprite(Art.Load("Ui", "icon_time"), 0, "Time", "away-pill-icon"));
            pillText = Ui.Text("", "away-pill-text");
            pill.Add(pillText);
            Header.Add(title);
            Header.Add(subtitle);
            Header.Add(pill);
            Panel.Add(Header);

            // A long report scrolls (Carousel sized to its content) once the panel hits its max-height; Collect stays.
            scroll = new Carousel("away-scroll") { FitContent = true };
            Body = scroll.Content;
            Body.AddToClassList("away-body");
            Panel.Add(scroll);

            footer = Ui.Div("away-footer");
            Collect = Ui.Btn("Collect", collect, "btn-primary", "away-collect");
            footer.Add(Collect);
            Panel.Add(footer);
        }

        public int SectionCount { get { return Body.childCount; } }

        /// <summary>Show the first <paramref name="n"/> sections (the rest stay faded out).</summary>
        public void Reveal(int n)
        {
            for (int i = 0; i < Body.childCount; i++) Body[i].EnableInClassList("shown", i < n);
        }

        public void ShowCollect(bool show) { Ui.Show(footer, show); }

        /// <summary>Fill the panel. <paramref name="name"/> null: "Welcome back". No report: just the greeting.</summary>
        public void Build(string name, bool isNew, OfflineReport r)
        {
            Ui.SetText(title, (isNew ? "Welcome, " : "Welcome back") + (name != null ? (isNew ? "" : ", ") + name : ""));
            Ui.SetText(subtitle, Subtitle(isNew, r));
            Ui.Show(pill, r != null);
            if (r != null)
                Ui.SetText(pillText, Format.Duration(r.SecondsAway) + " away" + (r.Capped ? "  ·  only " + GameRules.OfflineCapHours + "h counts" : ""));
            Body.Clear();
            Root.EnableInClassList("away-empty", r == null);
            Root.EnableInClassList("away-wide", false);
            if (r != null && runner.Game != null) BuildSections(r, runner.Game);
            scroll.ScrollToStart();
        }

        static string Subtitle(bool isNew, OfflineReport r)
        {
            if (isNew) return "Your adventure begins";
            if (r == null) return "Your adventure continues";
            if (r.ActionDescription != null && r.StopReason == null) return "You kept busy. Here's what happened.";
            if (r.ActionDescription == null && r.ForemanTrips.Count > 0)
                return r.ForemanTrips.Count == 1 ? "You were idle. Your foreman kept working." : "You were idle. Your foremen kept working.";
            return "Here's what happened while you were away.";
        }

        // ---------------- Sections ----------------

        void BuildSections(OfflineReport r, Game game)
        {
            var c = game.Content;
            Add(Alerts(r));
            var totals = Totals(r);
            Add(totals);
            Add(Highlights(r, c));

            var left = Ui.Div("away-col");
            AddTo(left, Action(r, game));
            AddTo(left, Foremen(r, game));
            var right = Ui.Div("away-col");
            AddTo(right, Loot(r, c, left.childCount > 0));
            AddTo(right, Extras(r));
            var cols = Ui.Div("away-sec", "away-cols");
            if (left.childCount > 0) cols.Add(left);
            if (right.childCount > 0) cols.Add(right);
            cols.EnableInClassList("away-cols-2", cols.childCount == 2);
            if (cols.childCount > 0) Body.Add(cols);
            // Two columns or the totals strip need the room; a small report stays narrow.
            Root.EnableInClassList("away-wide", cols.childCount == 2 || totals != null);
        }

        void Add(VisualElement sec) { if (sec != null) { sec.AddToClassList("away-sec"); Body.Add(sec); } }
        static void AddTo(VisualElement col, VisualElement block) { if (block != null) col.Add(block); }

        static VisualElement Alerts(OfflineReport r)
        {
            if (!r.ReaperAwaits && r.ReaperMarks <= 0) return null;
            var sec = Ui.Div("away-alerts");
            var row = Ui.Div("away-alert", "away-reaper");
            row.Add(Art.Sprite(Art.Character("reaper"), 0, "The Reaper", "away-icon"));
            var col = Ui.Div("away-grow");
            col.Add(Ui.Text(r.ReaperAwaits ? ReaperUi.AwaitsLine : ReaperUi.EmptyPocketsLine, "away-reaper-line"));
            col.Add(Ui.Text(r.ReaperAwaits ? "Give him one piece of the gear you fell in to fight again." : ReaperUi.MarkText(), "away-dim"));
            row.Add(col);
            sec.Add(row);
            return sec;
        }

        /// <summary>The headline numbers; left out unless there are at least two worth showing.</summary>
        static VisualElement Totals(OfflineReport r)
        {
            int levels = 0;
            foreach (var lv in r.Levels.Values) levels += lv[1] - lv[0];
            double xp = 0;
            foreach (var v in r.Xp.Values) xp += v;
            long gained = 0;
            foreach (var v in r.Items.Values) if (v > 0) gained += v;

            var sec = Ui.Div("away-totals");
            if (levels > 0) sec.Add(Stat("+" + levels, levels == 1 ? "Level" : "Levels", "tone-gold"));
            if (xp > 0) sec.Add(Stat(Format.Compact(xp), "XP earned", null));
            if (gained > 0) sec.Add(Stat("+" + Format.Compact(gained), "Items gained", "tone-good"));
            if (r.Kills > 0) sec.Add(Stat(Format.Whole(r.Kills), r.Kills == 1 ? "Kill" : "Kills", "tone-danger"));
            if (r.Pets.Count > 0) sec.Add(Stat(r.Pets.Count.ToString(), r.Pets.Count == 1 ? "New pet" : "New pets", "tone-pet"));
            return sec.childCount >= 2 ? sec : null;
        }

        static VisualElement Stat(string value, string label, string tone)
        {
            var t = Ui.Div("away-stat");
            if (tone != null) t.AddToClassList(tone);
            t.Add(Ui.Text(value, "away-stat-value"));
            t.Add(Ui.Text(label.ToUpperInvariant(), "away-stat-label"));
            return t;
        }

        VisualElement Highlights(OfflineReport r, GameContent c)
        {
            var sec = Ui.Div("away-highlights");
            foreach (var kv in r.Levels)
            {
                var skill = c.Skill(kv.Key);
                string n = skill != null ? skill.Name : kv.Key;
                sec.Add(Highlight("tone-gold", Art.Sprite(Art.Skill(kv.Key), 0, n, "away-icon"), "LEVEL UP", n + " " + kv.Value[0] + " → " + kv.Value[1]));
            }
            foreach (var p in r.Pets)
            {
                var icon = Art.Sprite(Art.Load("Pets", p.Id), 0, p.Name, "away-icon");
                if (live) HoverCard.Attach(icon, WikiKind.Pet, p.Id);
                double after;
                string when = r.PetFoundAfterSeconds.TryGetValue(p.Id, out after) ? "Found after " + Format.Duration(Math.Max(60, after)) : null;
                sec.Add(Highlight("tone-pet", icon, "NEW PET", p.Name, when));
            }
            foreach (var a in r.Achievements)
                sec.Add(Highlight("tone-good", Art.Sprite(Art.Skill("achievements"), 0, a.Name, "away-icon"), "ACHIEVEMENT",
                    a.Name + (a.RewardCoins > 0 ? "  +" + Format.Compact(a.RewardCoins) + "g" : "")));
            return sec.childCount > 0 ? sec : null;
        }

        static VisualElement Highlight(string tone, VisualElement icon, string kind, string text, string detail = null)
        {
            var h = Ui.Div("away-highlight", tone);
            var well = Ui.Div("away-well");
            well.Add(icon);
            h.Add(well);
            var col = Ui.Div("away-grow");
            col.Add(Ui.Text(kind, "away-highlight-kind"));
            col.Add(Ui.Text(text, "away-highlight-text"));
            if (detail != null) col.Add(Ui.Text(detail, "away-dim"));
            h.Add(col);
            return h;
        }

        /// <summary>The action you left running: whether it still is, and the xp each skill got (with its level bar).</summary>
        static VisualElement Action(OfflineReport r, Game game)
        {
            if (r.ActionDescription == null && r.Xp.Count == 0) return null;
            var c = game.Content;
            var block = Ui.Div("away-block");
            block.Add(Section("Your action", null));
            var card = Ui.Div("away-card");

            var xp = new List<KeyValuePair<string, double>>(r.Xp);
            xp.Sort((a, b) => b.Value.CompareTo(a.Value));

            var head = Ui.Div("away-row");
            var well = Ui.Div("away-well");
            var sa = r.StopReason == null ? game.CurrentAction as SkillAction : null;
            if (sa != null && sa.Describe == r.ActionDescription) well.Add(Art.Sprite(Art.Node(sa.Node), 0, sa.Node.Name, "away-icon"));
            else if (xp.Count > 0) well.Add(Art.Sprite(Art.Skill(xp[0].Key), 0, xp[0].Key, "away-icon"));
            if (well.childCount > 0) head.Add(well);
            var col = Ui.Div("away-grow");
            col.Add(Ui.Text(r.ActionDescription ?? "Experience", "away-name"));
            if (r.StopReason != null) col.Add(Ui.Text("Stopped after " + Format.Duration(r.StoppedAfterSeconds) + ": " + r.StopReason, "away-stopped"));
            head.Add(col);
            if (r.ActionDescription != null && r.StopReason == null)
            {
                var status = Ui.Div("away-status");
                status.Add(Ui.Div("away-status-dot"));
                status.Add(Ui.Text("Still running", "away-status-text"));
                head.Add(status);
            }
            card.Add(head);

            foreach (var kv in xp)
            {
                var skill = c.Skill(kv.Key);
                double now = game.State.Skill(kv.Key).Xp;
                int level = XpTable.LevelForXp(now);
                int[] lv;
                bool up = r.Levels.TryGetValue(kv.Key, out lv);

                var row = Ui.Div("away-xp");
                var line = Ui.Div("away-row");
                if (xp.Count > 1) line.Add(Art.Sprite(Art.Skill(kv.Key), 0, skill != null ? skill.Name : kv.Key, "away-icon-small"));
                if (xp.Count > 1) line.Add(Ui.Text(skill != null ? skill.Name : kv.Key, "away-xp-skill"));
                line.Add(Ui.Text(up ? "Lv " + lv[0] + " → " + lv[1] : "Lv " + level, "away-lv", up ? "up" : "same"));
                line.Add(Ui.Text("+" + Format.Compact(kv.Value) + " xp", "away-xp-amount"));
                line.Add(Ui.Div("away-grow"));
                if (level < XpTable.MaxLevel)
                    line.Add(Ui.Text(Format.Percent(XpTable.ProgressToNext(now)) + " to " + (level + 1), "away-dim"));
                row.Add(line);
                var bar = Ui.Div("away-bar");
                var fill = Ui.Div("away-bar-fill");
                fill.style.width = Length.Percent((float)(XpTable.ProgressToNext(now) * 100));
                fill.style.backgroundColor = Theme.Skill(kv.Key);
                bar.Add(fill);
                row.Add(bar);
                card.Add(row);
            }
            block.Add(card);
            return block;
        }

        /// <summary>One row per foreman: where they worked and what they brought back (items only, no xp).</summary>
        static VisualElement Foremen(OfflineReport r, Game game)
        {
            if (r.ForemanTrips.Count == 0) return null;
            var c = game.Content;
            var block = Ui.Div("away-block");
            block.Add(Section(r.ForemanTrips.Count == 1 ? "Foreman" : "Foremen", "items only, no xp"));
            var card = Ui.Div("away-card", "away-list");
            foreach (var kv in r.ForemanTrips)
            {
                var skill = c.Skill(kv.Key);
                var u = game.ForemanUpgrade(kv.Key);
                string name = skill != null ? skill.Name + " " + skill.ForemanWord : "Foreman";
                var row = Ui.Div("away-row", "away-foreman");
                var well = Ui.Div("away-well");
                well.Add(u != null ? Art.Sprite(Art.Upgrade(u), 0, u.Name, "away-icon") : Art.Sprite(Art.Skill(kv.Key), 0, name, "away-icon"));
                row.Add(well);
                var col = Ui.Div("away-grow");
                col.Add(Ui.Text(name, "away-name"));
                col.Add(Ui.Text(Format.Whole(kv.Value) + (kv.Value == 1 ? " trip" : " trips") + Where(c, r, kv.Key), "away-dim"));
                row.Add(col);

                // One item: a named chip on the right (as in the mockup). Several: chips under the text, so the name
                // and place keep their width.
                Dictionary<string, long> items;
                if (r.ForemanItems.TryGetValue(kv.Key, out items))
                {
                    int n = 0;
                    foreach (var it in items) if (it.Value > 0) n++;
                    var chips = Ui.Div("away-chips", n > 1 ? "under" : "beside");
                    foreach (var it in items)
                    {
                        if (it.Value <= 0) continue;
                        var item = c.Item(it.Key);
                        var chip = Ui.Div("away-chip");
                        chip.Add(ItemIcon.Plain(item, it.Key, "icon-small"));
                        chip.Add(Ui.Text("+" + Count(it.Value), "away-chip-count"));
                        if (n == 1) chip.Add(Ui.Text(item != null ? item.Name : it.Key, "away-chip-text"));
                        chips.Add(chip);
                    }
                    if (n > 1) col.Add(chips);
                    else if (n == 1) row.Add(chips);
                }
                card.Add(row);
            }
            block.Add(card);
            return block;
        }

        /// <summary>" · Oak Tree" (or " · Oak Tree ×52 · Willow Tree ×27" if the foreman was moved), "" if unknown.</summary>
        static string Where(GameContent c, OfflineReport r, string skillId)
        {
            Dictionary<string, long> nodes;
            if (!r.ForemanNodes.TryGetValue(skillId, out nodes) || nodes.Count == 0) return "";
            var where = new List<string>();
            foreach (var n in nodes)
            {
                var node = c.Node(skillId, n.Key);
                string nn = node != null ? node.Name : n.Key;
                where.Add(nodes.Count > 1 ? nn + " ×" + Format.Whole(n.Value) : nn);
            }
            return "  ·  " + string.Join("  ·  ", where.ToArray());
        }

        /// <summary>Net bank change: gains (biggest first), then what was used up, in red.</summary>
        VisualElement Loot(OfflineReport r, GameContent c, bool twoCols)
        {
            if (r.Items.Count == 0) return null;
            var list = new List<KeyValuePair<string, long>>(r.Items);
            list.Sort((a, b) => (a.Value < 0) != (b.Value < 0) ? (a.Value < 0 ? 1 : -1) : Math.Abs(b.Value).CompareTo(Math.Abs(a.Value)));
            var block = Ui.Div("away-block");
            block.Add(Section("Loot", list.Count == 1 ? "1 item" : list.Count + " items"));
            // Rows built here (not a wrapping flex box: Yoga resolves % widths in a wrap late and stacks them).
            int perRow = twoCols ? 2 : 3;
            var grid = Ui.Div("away-loot");
            VisualElement line = null;
            foreach (var kv in list)
            {
                if (kv.Value == 0) continue;
                if (line == null || line.childCount == perRow) { line = Ui.Div("away-loot-row"); grid.Add(line); }
                var item = c.Item(kv.Key);
                var tile = Ui.Div("away-tile", kv.Value < 0 ? "used" : "gained");
                tile.Add(live ? ItemIcon.Make(item, kv.Key, "icon-small") : ItemIcon.Plain(item, kv.Key, "icon-small"));
                var col = Ui.Div("away-grow");
                col.Add(Ui.Text((kv.Value > 0 ? "+" : "−") + Count(Math.Abs(kv.Value)), "away-tile-count"));
                string n = item != null ? item.Name : kv.Key;
                col.Add(live && item != null
                    ? WikiLinks.Make(Ui.Text(n, "away-tile-name"), WikiKind.Item, item.Id, leave)
                    : Ui.Text(n, "away-tile-name"));
                tile.Add(col);
                line.Add(tile);
            }
            if (line != null) while (line.childCount < perRow) line.Add(Ui.Div("away-tile", "away-tile-gap")); // keep widths even
            block.Add(grid);
            return block;
        }

        static VisualElement Extras(OfflineReport r)
        {
            var chips = Ui.Div("away-chips", "away-extras");
            if (r.DailyTasks.Count > 0) chips.Add(Extra("daily", r.DailyTasks.Count + (r.DailyTasks.Count == 1 ? " daily task done" : " daily tasks done")));
            if (r.Kills > 0) chips.Add(Extra("combat", Format.Whole(r.Kills) + (r.Kills == 1 ? " monster defeated" : " monsters defeated")));
            return chips.childCount > 0 ? chips : null;
        }

        static VisualElement Extra(string icon, string text)
        {
            var chip = Ui.Div("away-chip");
            chip.Add(Art.Sprite(Art.Skill(icon), 0, text, "away-icon-small"));
            chip.Add(Ui.Text(text, "away-chip-text"));
            return chip;
        }

        static VisualElement Section(string text, string note)
        {
            var s = Ui.Div("away-section");
            s.Add(Ui.Text(text.ToUpperInvariant(), "away-section-title"));
            if (note != null) s.Add(Ui.Text(note, "away-section-note"));
            s.Add(Ui.Div("away-section-rule"));
            return s;
        }

        /// <summary>Exact under 100k ("4,210"), compact above ("1.2M").</summary>
        static string Count(long n) { return n < 100000 ? Format.Whole(n) : Format.Compact(n); }
    }
}
