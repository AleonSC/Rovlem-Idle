using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The "Welcome back" panel, shared by the in-game modal (<see cref="OfflineModal"/>) and the keep doors
    /// (<see cref="Transitions"/>): a banner card (<see cref="Banner"/>) with a header (kicker, your name, tags for the time
    /// away and whether the action still runs or why it stopped, ◆ rule), a scrolling body of report sections and a Collect ribbon.
    /// Sections, in order, empty ones left out: alerts (Reaper), totals, what you gained (cards in rows of three: level-ups,
    /// pets, places found, then proficiency; under them a smaller card per skill that gained xp without a level), foremen,
    /// loot, small news. Achievements sit behind the trophy button at the top left (a red count; not there when none were
    /// earned), which swaps the body for their list and back (<see cref="ShowAchievements"/>).
    /// Each section is a direct child of <see cref="Body"/> with class "away-sec".
    ///
    /// Reveal (<see cref="Play"/>, then <see cref="Tick"/> each frame): every row is a "beat" (a stat chip, a
    /// card, a foreman, a loot tile) that slides in after the one before, with a tick, while its
    /// number rolls up from 0 and its bar fills. Its section fades in with its first beat. Level-ups, pets and rare
    /// loot get their own sound (rare tiles also glow). The whole reveal is squeezed into <see cref="MaxSeconds"/>, and a
    /// tap on the card skips to the end (<see cref="Finish"/>), then the Collect ribbon pops in.
    /// Intro (<see cref="Intro"/>): the header comes in piece by piece first (kicker lines draw out, the name slides
    /// down, the tags pop, the ◆ rule draws out). The look is in modal.uss ("Away report").
    /// </summary>
    public sealed class AwayReport
    {
        /// <summary>Root: the frame (size classes go here) holding the drop shadow and <see cref="Panel"/>, the card.</summary>
        public readonly VisualElement Root, Panel, Header;
        public readonly VisualElement Body;
        public readonly Button Collect;
        readonly GameRunner runner;
        readonly Label kicker, nameText, subtitle, pillText, statusText, trophyCount;
        readonly VisualElement tags, status, footer, ribbon;
        readonly Button trophy;
        /// <summary>The header pieces, in the order <see cref="Intro"/> brings them in.</summary>
        readonly VisualElement[] introSteps;
        int introRun;
        readonly Carousel scroll, achievements;
        /// <summary>Hover cards and wiki links on items (off on the doors: they sit above the hover layer).</summary>
        readonly bool live;
        readonly Action leave;

        // ---------------- Reveal timeline ----------------

        /// <summary>Seconds between beats (times each beat's weight), the roll-up of each number, and the longest reveal.</summary>
        const float Gap = 0.13f, CountSeconds = 0.5f, MaxSeconds = 3.6f;

        sealed class Beat
        {
            public VisualElement El, Section, Bar;
            public float BarTo; // % width the xp bar fills to
            public Label Count;
            public double Target;
            public Func<double, string> Fmt;
            public string Sound;
            public float Volume = 0.35f, Weight = 1f, At;
            public bool Started, Flash;
        }

        readonly List<Beat> beats = new List<Beat>();
        /// <summary>Long jingles that play once per reveal: later beats with one get a click (beats overlap).</summary>
        static readonly HashSet<string> OncePerReveal = new HashSet<string> { "levelup", "death" };
        readonly HashSet<string> jinglesPlayed = new HashSet<string>();
        float clock = -1;
        bool done = true;

        /// <summary>Every beat is in and every number has finished rolling (or there was nothing to reveal).</summary>
        public bool Done { get { return done; } }

        public AwayReport(GameRunner runner, Action collect, bool live, params string[] classes)
        {
            this.runner = runner;
            this.live = live;
            leave = collect;
            Root = Ui.Div(classes);
            Root.AddToClassList("away-frame");
            // UI Toolkit has no box-shadow: a 9-sliced soft shadow sprite sits behind the card, outside its clip.
            Root.Add(Ui.Div("away-shadow"));
            Panel = Banner.Card("card", "away");
            Root.Add(Panel);

            // Banner header: "── WELCOME BACK ──", the name (plain text: this is player-facing), the tags, a ◆ rule.
            Header = Ui.Div("away-header");
            var kick = Banner.Kicker("WELCOME BACK", out kicker, "away-kicker");
            Header.Add(kick);
            nameText = Ui.Text("", "away-player");
            Header.Add(nameText);
            subtitle = Ui.Text("", "away-subtitle"); // the greeting alone (no report) says a line instead of the tags
            Header.Add(subtitle);
            tags = Ui.Div("away-tags");
            tags.Add(Banner.IconTag(Art.Load("Ui", "icon_time"), "Time", out pillText, "away-pill"));
            status = Ui.Div("gold-tag", "away-pill", "away-status");
            status.Add(Banner.Gem("away-status-gem"));
            statusText = Ui.Text("", "gold-tag-text", "away-status-text");
            status.Add(statusText);
            tags.Add(status);
            Header.Add(tags);
            var rule = Banner.Rule("away-rule");
            Header.Add(rule);
            Panel.Add(Header);
            introSteps = new[] { kick, nameText, subtitle, tags, rule };

            // A long report scrolls (Carousel sized to its content) once the panel hits its max-height; Collect stays.
            scroll = new Carousel("away-scroll") { FitContent = true };
            Body = scroll.Content;
            Body.AddToClassList("away-body");
            Panel.Add(scroll);
            achievements = new Carousel("away-scroll") { FitContent = true };
            achievements.Content.AddToClassList("away-body");
            Panel.Add(achievements);

            trophy = Ui.IconBtn(Art.Skill("achievements"), () => ShowAchievements(!trophy.ClassListContains("selected")), "Achievements earned", "away-trophy");
            trophyCount = Ui.Text("", "top-icon-badge");
            trophyCount.pickingMode = PickingMode.Ignore;
            trophy.Add(trophyCount);
            Panel.Add(trophy);

            // A tap on the card while it is still revealing skips to the end.
            Panel.RegisterCallback<PointerDownEvent>(e => { if (!done) Finish(); });

            footer = Ui.Div("away-footer");
            Collect = Ui.Btn("COLLECT", collect, "btn-primary", "away-collect");
            ribbon = Banner.Ribbon(Collect, "away-ribbon");
            footer.Add(ribbon);
            Panel.Add(footer);
        }

        /// <summary>Seconds <see cref="Intro"/> takes to bring the whole header in.</summary>
        public const float IntroSeconds = 0.6f;
        const float IntroFirst = 0.05f, IntroGap = 0.1f;

        /// <summary>Hide the header's pieces ahead of <see cref="Intro"/>. The doors do it while the card is still out of
        /// sight: the pieces fade out, which would show in a card that is already fading in.</summary>
        public void HideHeader()
        {
            introRun++; // steps of an earlier intro still to come must not bring them back
            Root.AddToClassList("away-intro");
            foreach (var el in introSteps) el.RemoveFromClassList("intro-in");
        }

        /// <summary>Bring the header in piece by piece (call after <see cref="Build"/>, once the panel is showing).</summary>
        public void Intro()
        {
            HideHeader();
            int run = introRun;
            for (int i = 0; i < introSteps.Length; i++)
            {
                var el = introSteps[i];
                UiRoot.After(IntroFirst + IntroGap * i, () => { if (run == introRun) el.AddToClassList("intro-in"); });
            }
        }

        /// <summary>Start the reveal (the report is hidden from <see cref="Build"/> until now), its first beat after
        /// <paramref name="delay"/> seconds (the modal waits for its <see cref="Intro"/>). Call <see cref="Tick"/> every frame.</summary>
        public void Play(float delay = 0.1f)
        {
            float t = delay;
            float squeezeFrom = t;
            foreach (var b in beats) { b.At = t; t += Gap * b.Weight; }
            float span = t - squeezeFrom;
            float squeeze = span > MaxSeconds ? MaxSeconds / span : 1f;
            foreach (var b in beats)
            {
                b.At = squeezeFrom + (b.At - squeezeFrom) * squeeze;
                for (var p = b.El.parent; p != null && p != Body; p = p.parent)
                    if (p.ClassListContains("away-sec")) { b.Section = p; break; }
                if (b.Count != null) Ui.SetText(b.Count, b.Fmt(0));
                if (b.Bar != null) b.Bar.style.width = Length.Percent(0);
            }
            clock = 0;
            done = false;
            jinglesPlayed.Clear();
            // Sections without beats come in at the start.
            for (int i = 0; i < Body.childCount; i++)
            {
                bool hasBeat = false;
                foreach (var b in beats) if (b.Section == Body[i]) { hasBeat = true; break; }
                if (!hasBeat) Body[i].AddToClassList("shown");
            }
            if (beats.Count == 0) Finish();
        }

        /// <summary>Advance the reveal by <paramref name="dt"/> seconds (unscaled).</summary>
        public void Tick(float dt)
        {
            if (done || clock < 0) return;
            clock += dt;
            bool all = true;
            foreach (var b in beats)
            {
                if (!b.Started && clock >= b.At) Start(b, true);
                if (b.Count != null && b.Started)
                {
                    float k = Math.Min(1f, (clock - b.At) / CountSeconds);
                    float e = 1f - (1f - k) * (1f - k) * (1f - k);
                    Ui.SetText(b.Count, b.Fmt(b.Target * (k >= 1f ? 1.0 : e)));
                    if (k < 1f) all = false;
                }
                if (!b.Started) all = false;
            }
            if (all) { done = true; ShowRibbon(true); }
        }

        /// <summary>Show everything at once, numbers final, no sounds.</summary>
        public void Finish()
        {
            foreach (var b in beats)
            {
                if (!b.Started) Start(b, false);
                if (b.Count != null) Ui.SetText(b.Count, b.Fmt(b.Target));
            }
            for (int i = 0; i < Body.childCount; i++) Body[i].AddToClassList("shown");
            foreach (var el in introSteps) el.AddToClassList("intro-in");
            introRun++; // pending intro steps have nothing left to do
            done = true;
            ShowRibbon(false);
        }

        /// <summary>The Collect ribbon pops in (USS ".collect-in") once the reveal is over; until then it can't be
        /// clicked (a tap there skips the reveal instead).</summary>
        void ShowRibbon(bool sound)
        {
            if (ribbon.ClassListContains("collect-in")) return;
            ribbon.AddToClassList("collect-in");
            Collect.pickingMode = PickingMode.Position;
            UiRoot.After(0.3f, () => { if (ribbon.ClassListContains("collect-in")) Ui.Pulse(ribbon, "collect-flash", 0.18f); });
            if (sound) AudioManager.Sfx("open", 0.45f);
        }

        void Start(Beat b, bool sound)
        {
            b.Started = true;
            b.El.AddToClassList("beat-in");
            if (b.Section != null) b.Section.AddToClassList("shown");
            if (b.Bar != null) b.Bar.style.width = Length.Percent(b.BarTo);
            if (b.Flash) Ui.Pulse(b.El, "beat-flash", 0.25f);
            if (!sound || b.Sound == null) return;
            if (OncePerReveal.Contains(b.Sound) && !jinglesPlayed.Add(b.Sound)) AudioManager.Sfx("click", 0.3f);
            else AudioManager.Sfx(b.Sound, b.Volume);
        }

        /// <summary>Make <paramref name="el"/> a beat of the reveal, in the order it is called (the order on screen).</summary>
        Beat AddBeat(VisualElement el, string sound = "click", float volume = 0.3f, float weight = 1f)
        {
            el.AddToClassList("away-beat");
            var b = new Beat { El = el, Sound = sound, Volume = volume, Weight = weight };
            beats.Add(b);
            return b;
        }

        /// <summary>Roll <paramref name="label"/> up from 0 to <paramref name="target"/> while the beat comes in.</summary>
        static void Counts(Beat b, Label label, double target, Func<double, string> fmt)
        {
            b.Count = label;
            b.Target = target;
            b.Fmt = fmt;
        }

        public void ShowCollect(bool show) { Ui.Show(footer, show); }

        /// <summary>Fill the panel. <paramref name="name"/> null: "Welcome back". No report: just the greeting.</summary>
        public void Build(string name, bool isNew, OfflineReport r)
        {
            Ui.SetText(kicker, isNew ? "WELCOME" : "WELCOME BACK");
            Ui.Show(nameText, name != null);
            Ui.SetText(nameText, name ?? "");
            Ui.Show(subtitle, r == null);
            Ui.SetText(subtitle, isNew ? "Your adventure begins" : "Your adventure continues");
            Ui.Show(tags, r != null);
            if (r != null)
            {
                Ui.SetText(pillText, Format.Duration(r.SecondsAway) + " away" + (r.Capped ? "  ·  only " + GameRules.OfflineCapHours + "h counts" : ""));
                bool stopped = r.StopReason != null;
                Ui.Show(status, stopped || r.ActionDescription != null); // idle: nothing ran, nothing stopped
                status.EnableInClassList("stopped", stopped);
                Ui.SetText(statusText, stopped ? "Stopped after " + Format.Duration(r.StoppedAfterSeconds) + ": " + r.StopReason : "Still running");
                if (live) HoverCard.Hint(status, r.ActionDescription);
            }
            Body.Clear();
            achievements.Content.Clear();
            ShowAchievements(false);
            Ui.Show(trophy, r != null && r.Achievements.Count > 0);
            trophy.RemoveFromClassList("beat-in"); // kept between reports, unlike the rest: it waits for its turn again
            beats.Clear();
            clock = -1;
            done = true;
            // Collect waits for the reveal (a report only; the greeting alone has no reveal).
            ribbon.EnableInClassList("collect-in", r == null);
            Collect.pickingMode = r == null ? PickingMode.Position : PickingMode.Ignore;
            // Hidden until Play (a report only): the doors fill their bar first, the modal plays at once.
            Root.EnableInClassList("away-play", r != null);
            Root.EnableInClassList("away-empty", r == null);
            Root.EnableInClassList("away-wide", false);
            if (r != null && runner.Game != null) BuildSections(r, runner.Game);
            scroll.ScrollToStart();
        }

        /// <summary>The trophy button: swaps the report for the list of achievements earned, and back. The list is at least as
        /// tall as the report was, so the window doesn't jump.</summary>
        void ShowAchievements(bool on)
        {
            if (on) achievements.style.minHeight = scroll.layout.height;
            Ui.Show(scroll, !on);
            Ui.Show(achievements, on);
            trophy.EnableInClassList("selected", on);
            achievements.ScrollToStart();
        }

        // ---------------- Sections ----------------

        void BuildSections(OfflineReport r, Game game)
        {
            var c = game.Content;
            Add(Alerts(r));
            var totals = Totals(r);
            Add(totals);
            Add(Gains(r, game));
            BuildAchievements(r);
            var foremen = Foremen(r, game);
            Add(foremen);
            // The totals strip or foremen side by side need the room; a small report stays narrow.
            bool wide = totals != null || foremen != null;
            Root.EnableInClassList("away-wide", wide);
            Add(Loot(r, c, wide ? 4 : 3));
            Add(Extras(r, totals != null));
        }

        void Add(VisualElement sec) { if (sec != null) { sec.AddToClassList("away-sec"); Body.Add(sec); } }

        /// <summary>Adds <paramref name="el"/> to the last row of <paramref name="rows"/>, starting a new one after
        /// <paramref name="perRow"/>. Rows are built here because Yoga sizes the items of a wrapping flex box late and stacks
        /// them. Upright phones stack a row's cards (USS; loot stays in rows of two).</summary>
        static void AddToRow(VisualElement rows, VisualElement el, int perRow)
        {
            var row = rows.childCount > 0 ? rows[rows.childCount - 1] : null;
            if (row == null || row.childCount >= perRow) { row = Ui.Div("away-cards"); rows.Add(row); }
            row.Add(el);
        }

        /// <summary>Fill the last row with empty cards (<paramref name="cls"/>: the cards' class, for the same padding), so its
        /// cards stay as wide as the rows' above.</summary>
        static void EvenOut(VisualElement rows, int perRow, string cls)
        {
            if (rows.childCount < 2) return; // one row: its items share the width
            var row = rows[rows.childCount - 1];
            while (row.childCount < perRow) row.Add(Ui.Div("away-cell", cls, "away-gap"));
        }


        VisualElement Alerts(OfflineReport r)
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
            AddBeat(row, "death", 0.5f, 2f); // you died while away: the death jingle, like a level-up's
            return sec;
        }

        /// <summary>The headline numbers; left out unless there are at least two worth showing.</summary>
        VisualElement Totals(OfflineReport r)
        {
            int levels = 0;
            foreach (var lv in r.Levels.Values) levels += lv[1] - lv[0];
            double xp = 0;
            foreach (var v in r.Xp.Values) xp += v;
            long gained = 0;
            foreach (var v in r.Items.Values) if (v > 0) gained += v;

            var sec = Ui.Div("away-totals");
            int n = (levels > 0 ? 1 : 0) + (xp > 0 ? 1 : 0) + (gained > 0 ? 1 : 0) + (r.Kills > 0 ? 1 : 0) + (r.Pets.Count > 0 ? 1 : 0);
            if (n < 2) return null;
            if (levels > 0) sec.Add(Stat(levels, v => "+" + Math.Round(v), levels == 1 ? "Level" : "Levels", "tone-gold"));
            if (xp > 0) sec.Add(Stat(xp, v => Format.Compact(v), "XP earned", null));
            if (gained > 0) sec.Add(Stat(gained, v => "+" + Format.Compact(Math.Round(v)), "Items gained", "tone-good"));
            if (r.Kills > 0) sec.Add(Stat(r.Kills, v => Format.Whole(Math.Round(v)), r.Kills == 1 ? "Kill" : "Kills", "tone-danger"));
            if (r.Pets.Count > 0) sec.Add(Stat(r.Pets.Count, v => Math.Round(v).ToString(), r.Pets.Count == 1 ? "New pet" : "New pets", "tone-pet"));
            return sec;
        }

        VisualElement Stat(double value, Func<double, string> fmt, string label, string tone)
        {
            var t = Ui.Div("away-stat");
            if (tone != null) t.AddToClassList(tone);
            var v = Ui.Text(fmt(value), "away-stat-value");
            t.Add(v);
            t.Add(Ui.Text(label.ToUpperInvariant(), "away-stat-label"));
            Counts(AddBeat(t, "click", 0.4f, 1.5f), v, value, fmt);
            return t;
        }

        /// <summary>What you gained, a card each: level-ups, pets and places found, then proficiency, three to a row. One card and
        /// one proficiency: the proficiency takes the other two columns. Then two to a row, smaller, the skills that gained
        /// xp but no level.</summary>
        VisualElement Gains(OfflineReport r, Game game)
        {
            var c = game.Content;
            var sec = Ui.Div("away-gains");
            var cards = Ui.Div("away-rows");
            var xp = new List<KeyValuePair<string, double>>(r.Xp);
            xp.Sort((a, b) => b.Value.CompareTo(a.Value));
            int big = 0;
            foreach (var kv in xp)
                if (r.Levels.ContainsKey(kv.Key)) { AddToRow(cards, LevelUp(game, kv.Key, r.Levels[kv.Key], kv.Value), 3); big++; }
            foreach (var p in r.Pets)
            {
                var icon = Art.Sprite(Art.Load("Pets", p.Id), 0, p.Name, "away-icon");
                if (live) HoverCard.Attach(icon, WikiKind.Pet, p.Id);
                double after;
                string when = r.PetFoundAfterSeconds.TryGetValue(p.Id, out after) ? "Found after " + Format.Duration(Math.Max(60, after)) : null;
                AddToRow(cards, Find("tone-pet", icon, "NEW PET", p.Name, when), 3);
                big++;
            }
            foreach (var n in r.NodesFound)
            {
                var icon = Art.Sprite(Art.Node(n), 0, n.Name, "away-icon");
                if (live) HoverCard.Attach(icon, WikiKind.Node, n.Id);
                AddToRow(cards, Find("tone-gold", icon, "HIDDEN PLACE FOUND", n.Name, c.Skill(n.SkillId).Name + " level " + n.LevelRequired), 3);
                big++;
            }
            foreach (var o in r.OmensTrue) { AddToRow(cards, Omen(o.Key, "OMEN CAME TRUE", o.Value, false), 3); big++; }
            foreach (var o in r.OmensCharged) { AddToRow(cards, Omen(o, "NEW OMEN READY", "Waits for " + o.Omen.Waits, true), 3); big++; }
            if (r.ShackFound)
            {
                AddToRow(cards, Find("tone-gold", Art.Sprite(Art.Skill(Home.SkillId), 0, "Construction", "away-icon"), "NEW SKILL",
                    c.Skill(Home.SkillId).Name, "The Abandoned Shack is yours: open Home"), 3);
                big++;
            }
            foreach (var p in r.Proficiency)
            {
                var card = ProficiencyCard(p, c);
                AddToRow(cards, card, 3);
                if (big == 1 && r.Proficiency.Count == 1) card.AddToClassList("away-span-2");
            }
            if (cards.childCount > 0) sec.Add(cards);

            var small = Ui.Div("away-rows");
            foreach (var kv in xp)
                if (!r.Levels.ContainsKey(kv.Key)) AddToRow(small, SkillXp(game, kv.Key, kv.Value), 2);
            EvenOut(small, 2, "away-skill");
            if (small.childCount > 0) sec.Add(small);
            return sec.childCount > 0 ? sec : null;
        }

        /// <summary>Divination: an omen that came true or was charged while you were away.</summary>
        VisualElement Omen(NodeDef omen, string kind, string detail, bool ready)
        {
            var icon = Art.Sprite(Art.Node(omen), 0, omen.Name, "away-icon");
            if (live) HoverCard.Attach(icon, WikiKind.Node, omen.Id);
            var card = Find("tone-omen", icon, kind, omen.Name, detail);
            card.EnableInClassList("omen-ready", ready);
            return card;
        }

        /// <summary>"LEVEL UP: Fishing 4 → 10", how far to the next, and the bar.</summary>
        VisualElement LevelUp(Game game, string skillId, int[] levels, double xp)
        {
            var skill = game.Content.Skill(skillId);
            string n = skill != null ? skill.Name : skillId;
            VisualElement caps, line;
            var card = Card("tone-gold", Art.Sprite(Art.Skill(skillId), 0, n, "away-icon"), "LEVEL UP", n + " " + levels[0] + " → " + levels[1], out caps, out line);
            var beat = AddBeat(card, "levelup", 0.5f, 2f);
            beat.Flash = true;
            AddProgress(game, skillId, caps, card[1], beat); // beside the caps: "Construction 96 → 98" needs its whole line
            if (live) HoverCard.Hint(card, "+" + Format.Compact(xp) + " " + n + " xp");
            return card;
        }

        /// <summary>A skill that gained xp but no level: a smaller card.</summary>
        VisualElement SkillXp(Game game, string skillId, double xp)
        {
            var skill = game.Content.Skill(skillId);
            string n = skill != null ? skill.Name : skillId;
            var card = Ui.Div("away-cell", "away-skill");
            card.Add(Art.Sprite(Art.Skill(skillId), 0, n, "away-icon"));
            var col = Ui.Div("away-grow");
            var line = Ui.Div("away-row");
            line.Add(Ui.Text(n, "away-skill-name"));
            line.Add(Ui.Text("LV " + XpTable.LevelForXp(game.State.Skill(skillId).Xp), "away-skill-lv"));
            var amount = Ui.Text("+" + Format.Compact(xp) + " xp", "away-skill-xp");
            line.Add(amount);
            col.Add(line);
            card.Add(col);
            var beat = AddBeat(card);
            AddProgress(game, skillId, line, col, beat);
            Counts(beat, amount, xp, v => "+" + Format.Compact(v) + " xp");
            return card;
        }

        /// <summary>"2% to 11" at the end of <paramref name="line"/> (nothing at the top level), and the skill's bar under it.</summary>
        static void AddProgress(Game game, string skillId, VisualElement line, VisualElement col, Beat beat)
        {
            double now = game.State.Skill(skillId).Xp;
            int level = XpTable.LevelForXp(now);
            bool top = level >= XpTable.MaxLevel;
            line.Add(Ui.Div("away-fill-gap"));
            if (!top) line.Add(Ui.Text(Format.Percent(XpTable.ProgressToNext(now)) + " to " + (level + 1), "away-next"));
            AddBar(col, beat, top ? 100f : (float)(XpTable.ProgressToNext(now) * 100)).style.backgroundColor = Theme.Skill(skillId);
        }

        static VisualElement AddBar(VisualElement col, Beat beat, float percent)
        {
            var bar = Ui.Div("away-bar");
            var fill = Ui.Div("away-bar-fill");
            fill.style.width = Length.Percent(percent);
            bar.Add(fill);
            col.Add(bar);
            beat.Bar = fill;
            beat.BarTo = percent;
            return fill;
        }

        /// <summary>A pet, a hidden place, a new skill: something found, with its fanfare.</summary>
        VisualElement Find(string tone, VisualElement icon, string kind, string text, string detail)
        {
            VisualElement caps, line;
            var card = Card(tone, icon, kind, text, out caps, out line);
            if (detail != null) card[1].Add(Ui.Text(detail, "away-next"));
            AddBeat(card, "pet", 0.7f, 2.5f).Flash = true;
            return card;
        }

        /// <summary>A node (or combat style) that gained proficiency: its level before → after and a bar toward the next.</summary>
        VisualElement ProficiencyCard(ProficiencyGain p, GameContent c)
        {
            var node = p.NodeId != null ? c.Node(p.SkillId, p.NodeId) : null;
            var skill = c.Skill(p.SkillId);
            string name = node != null ? node.Name : skill != null ? skill.Name : p.SkillId;
            bool up = p.LevelAfter > p.LevelBefore;
            string level = up ? p.LevelBefore + " → " + p.LevelAfter : p.LevelAfter.ToString();
            VisualElement caps, line;
            var card = Card("tone-steel", Art.Sprite(node != null ? Art.Node(node) : Art.Skill(p.SkillId), 0, name, "away-icon"), null, name, out caps, out line);
            line.Add(Ui.Div("away-fill-gap"));
            line.Add(Art.Sprite(Art.Load("Ui", "icon_proficiency"), 0, "Proficiency", "away-prof-icon"));
            line.Add(Ui.Text(level, "away-prof-lv", up ? "up" : "same"));
            var beat = AddBeat(card, "click", up ? 0.4f : 0.3f, 1f);
            beat.Flash = up;
            AddBar(card[1], beat, p.LevelAfter >= XpTable.MaxLevel ? 100f : (float)(p.Progress * 100));
            if (live) HoverCard.Hint(card, name + " proficiency " + level);
            return card;
        }

        /// <summary>A card: the icon in a well, a small caps <paramref name="kind"/> (or none) over <paramref name="text"/>.
        /// <paramref name="caps"/> and <paramref name="line"/> are their rows, for what goes at the right; card[1] is the column,
        /// for what goes under them.</summary>
        static VisualElement Card(string tone, VisualElement icon, string kind, string text, out VisualElement caps, out VisualElement line)
        {
            var card = Ui.Div("away-cell", "away-highlight", tone);
            var well = Ui.Div("away-well");
            well.Add(icon);
            card.Add(well);
            var col = Ui.Div("away-grow", "away-highlight-col");
            caps = Ui.Div("away-row");
            caps.Add(Ui.Text(kind ?? "", "away-highlight-kind"));
            if (kind != null) col.Add(caps);
            line = Ui.Div("away-row", "away-highlight-line");
            line.Add(Ui.Text(text, "away-highlight-text"));
            col.Add(line);
            card.Add(col);
            return card;
        }

        /// <summary>The trophy button's count (it comes in with the reveal) and the list behind it.</summary>
        void BuildAchievements(OfflineReport r)
        {
            if (r.Achievements.Count == 0) return;
            Ui.SetText(trophyCount, r.Achievements.Count.ToString());
            AddBeat(trophy, "claim", 0.5f, 2f);
            achievements.Content.Add(Section("Achievements", r.Achievements.Count + " earned"));
            foreach (var a in r.Achievements)
            {
                var card = Ui.Div("away-achievement");
                var well = Ui.Div("away-well");
                well.Add(Art.Sprite(Art.Skill("achievements"), 0, a.Name, "away-icon"));
                card.Add(well);
                var col = Ui.Div("away-grow");
                col.Add(Ui.Text(a.Name, "away-achievement-name"));
                col.Add(Ui.Text(a.Description, "away-dim"));
                card.Add(col);
                if (a.RewardCoins > 0)
                {
                    card.Add(ItemIcon.Plain(runner.Game.Content.Item(ItemIds.Coins), ItemIds.Coins, "icon-small"));
                    card.Add(Ui.Text("+" + Format.Whole(a.RewardCoins), "away-tile-count", "away-achievement-coins"));
                }
                achievements.Content.Add(card);
            }
        }

        /// <summary>A card per foreman, two to a row: where they worked and what they brought back (items only, no xp).</summary>
        VisualElement Foremen(OfflineReport r, Game game)
        {
            if (r.ForemanTrips.Count == 0) return null;
            var c = game.Content;
            var block = Ui.Div("away-foremen");
            block.Add(Section(r.ForemanTrips.Count == 1 ? "Foreman" : "Foremen", "items only, no xp"));
            var rows = Ui.Div("away-rows");
            foreach (var kv in r.ForemanTrips)
            {
                var skill = c.Skill(kv.Key);
                var u = game.ForemanUpgrade(kv.Key);
                string name = skill != null ? skill.Name + " " + skill.ForemanWord : "Foreman";
                var row = Ui.Div("away-cell", "away-foreman");
                var well = Ui.Div("away-well");
                well.Add(u != null ? Art.Sprite(Art.Upgrade(u), 0, u.Name, "away-icon") : Art.Sprite(Art.Skill(kv.Key), 0, name, "away-icon"));
                row.Add(well);
                var col = Ui.Div("away-grow");
                col.Add(Ui.Text(name, "away-name"));
                col.Add(Ui.Text(Format.Whole(kv.Value) + (kv.Value == 1 ? " trip" : " trips") + Where(c, r, kv.Key), "away-dim"));
                row.Add(col);

                // Chips under the text (the loot grid names the items).
                Dictionary<string, long> items;
                if (r.ForemanItems.TryGetValue(kv.Key, out items))
                {
                    var chips = Ui.Div("away-chips", "under");
                    foreach (var it in items)
                    {
                        if (it.Value <= 0) continue;
                        var chip = Ui.Div("away-chip");
                        chip.Add(ItemIcon.Plain(c.Item(it.Key), it.Key, "icon-small"));
                        chip.Add(Ui.Text("+" + Count(it.Value), "away-chip-count"));
                        chips.Add(chip);
                    }
                    if (chips.childCount > 0) col.Add(chips);
                }
                AddToRow(rows, row, 2);
                AddBeat(row);
            }
            EvenOut(rows, 2, "away-foreman");
            block.Add(rows);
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

        /// <summary>Net bank change: gains (biggest first), then what was used up, in red. Up to <paramref name="most"/> to a row.</summary>
        VisualElement Loot(OfflineReport r, GameContent c, int most)
        {
            var list = new List<KeyValuePair<string, long>>(r.Items);
            list.RemoveAll(kv => kv.Value == 0);
            if (list.Count == 0) return null;
            list.Sort((a, b) => (a.Value < 0) != (b.Value < 0) ? (a.Value < 0 ? 1 : -1) : Math.Abs(b.Value).CompareTo(Math.Abs(a.Value)));
            var block = Ui.Div("away-loot");
            block.Add(Section("Loot", list.Count == 1 ? "1 item" : list.Count + " items"));
            // A few fill the row; more sit in even rows.
            int tiles = list.Count, perRow = UiRoot.Portrait ? 2 : tiles <= most ? tiles : tiles <= 6 || tiles == 9 ? 3 : most;
            var grid = Ui.Div("away-rows");
            foreach (var kv in list)
            {
                var item = c.Item(kv.Key);
                var tile = Ui.Div("away-cell", "away-tile", kv.Value < 0 ? "used" : "gained");
                bool rare = kv.Value > 0 && IsRare(item, kv.Key);
                tile.EnableInClassList("away-tile-rare", rare);
                tile.Add(live ? ItemIcon.Make(item, kv.Key, "icon-small") : ItemIcon.Plain(item, kv.Key, "icon-small"));
                var col = Ui.Div("away-grow");
                string sign = kv.Value > 0 ? "+" : "−";
                var count = Ui.Text(sign + Count(Math.Abs(kv.Value)), "away-tile-count");
                col.Add(count);
                var beat = AddBeat(tile, rare ? "gem" : "click", rare ? 0.6f : 0.25f, rare ? 2f : 0.8f);
                beat.Flash = rare;
                Counts(beat, count, Math.Abs(kv.Value), v => sign + Count((long)Math.Round(v)));
                string n = item != null ? item.Name : kv.Key;
                col.Add(live && item != null
                    ? WikiLinks.Make(Ui.Text(n, "away-tile-name"), WikiKind.Item, item.Id, leave)
                    : Ui.Text(n, "away-tile-name"));
                tile.Add(col);
                AddToRow(grid, tile, perRow);
            }
            EvenOut(grid, perRow, "away-tile");
            block.Add(grid);
            return block;
        }

        /// <summary>Worth a fanfare: a one-of-a-kind item (wish orbs), or under 5% a roll in what you were doing.</summary>
        bool IsRare(ItemDef item, string itemId)
        {
            if (item != null && item.Unique) return true;
            var game = runner.Game;
            if (game == null) return false;
            IList<Drop> drops = null;
            var sa = game.CurrentAction as SkillAction;
            if (sa != null && sa.Node.SiftsSeeds) return false; // a sifted seed is routine, not a rare find
            if (sa != null) drops = sa.Node.Forage != null ? ForageDef.Loot(sa.Node, 1) : sa.Node.Outputs;
            var ca = game.CurrentAction as CombatAction;
            if (ca != null)
            {
                drops = ca.Monster.Drops;
                if (ca.Dungeon != null) drops = new List<Drop>(ca.Dungeon.Chest).Exists(d => d.ItemId == itemId) ? ca.Dungeon.Chest : drops;
            }
            return Rarity.IsRare(Rarity.OfItem(drops, itemId));
        }

        /// <summary>Small news, a tag each. Kills only when no totals strip shows them.</summary>
        VisualElement Extras(OfflineReport r, bool totals)
        {
            var tags = Ui.Div("away-chips", "away-extras");
            if (r.DailyTasks.Count > 0) tags.Add(Extra(Art.Skill("daily"), r.DailyTasks.Count + (r.DailyTasks.Count == 1 ? " daily task done" : " daily tasks done")));
            if (r.DailyCoins > 0) tags.Add(Extra(Art.Skill("daily"), "Daily tasks paid " + Format.Whole(r.DailyCoins) + " coins"));
            if (r.SlayerTasks > 0) tags.Add(Extra(Art.Skill(SkillIds.Slayer), r.SlayerTasks + (r.SlayerTasks == 1 ? " Slayer task done" : " Slayer tasks done") + ", +" + Format.Whole(r.SlayerPoints) + " " + Slayer.PointsShort));
            if (r.DungeonRuns > 0) tags.Add(Extra(Art.Skill("dungeon"), Format.Whole(r.DungeonRuns) + (r.DungeonRuns == 1 ? " dungeon run cleared" : " dungeon runs cleared")));
            if (r.Kills > 0 && !totals) tags.Add(Extra(Art.Skill("combat"), Format.Whole(r.Kills) + (r.Kills == 1 ? " monster defeated" : " monsters defeated")));
            foreach (var n in r.Notes) tags.Add(Extra(NoteArt(n), n.Text));
            foreach (var tag in tags.Children()) AddBeat(tag);
            return tags.childCount > 0 ? tags : null;
        }

        static Texture2D NoteArt(OfflineNote n)
        {
            switch (n.Kind)
            {
                case OfflineNoteKind.Ability: return Art.Ability(n.Id);
                case OfflineNoteKind.Blessing: return Art.Skill(Devotion.SkillId);
                case OfflineNoteKind.Quest: return Art.Skill(SkillIds.Questing);
                case OfflineNoteKind.SoulWard: return Art.Character("reaper");
                default: return Art.Skill(n.Id); // overtime, temp worker, rotation slot: the skill's
            }
        }

        static VisualElement Extra(Texture2D icon, string text)
        {
            var tag = Ui.Div("away-chip", "away-note");
            tag.Add(Art.Sprite(icon, 0, text, "away-icon-small"));
            tag.Add(Ui.Text(text, "away-chip-text"));
            return tag;
        }

        static VisualElement Section(string text, string note) { return Banner.Section(text, note); }

        /// <summary>Exact under 100k ("4,210"), compact above ("1.2M").</summary>
        static string Count(long n) { return n < 100000 ? Format.Whole(n) : Format.Compact(n); }
    }
}
