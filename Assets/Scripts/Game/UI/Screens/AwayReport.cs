using System;
using System.Collections.Generic;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The "Welcome back" panel, shared by the in-game modal (<see cref="OfflineModal"/>) and the keep doors
    /// (<see cref="Transitions"/>): a banner card (<see cref="Banner"/>) with a header (kicker, name plank, subtitle,
    /// time-away tag, ◆ rule), a scrolling body of report sections and a Collect ribbon. Sections, in order: alerts (Reaper), totals, highlights (level-ups, pets, achievements), then
    /// two columns: your action and foremen on the left, loot and extras on the right. Empty ones are left out.
    /// Each section is a direct child of <see cref="Body"/> with class "away-sec".
    ///
    /// Reveal (<see cref="Play"/>, then <see cref="Tick"/> each frame): every row is a "beat" (a stat chip, a
    /// highlight, an xp row, a foreman, a loot tile) that slides in after the one before, with a tick, while its
    /// number rolls up from 0 and its xp bar fills. Its section fades in with its first beat. Level-ups, pets and rare
    /// loot get their own sound (rare tiles also glow). The whole reveal is squeezed into <see cref="MaxSeconds"/>, and a
    /// tap on the card skips to the end (<see cref="Finish"/>), then the Collect ribbon pops in.
    /// Intro (<see cref="Intro"/>): the header comes in piece by piece first (kicker lines draw out, the name plank
    /// unrolls, the subtitle rises, the time tag pops, the ◆ rule draws out). The look is in modal.uss ("Away report").
    /// </summary>
    public sealed class AwayReport
    {
        /// <summary>Root: the frame (size classes go here) holding the drop shadow and <see cref="Panel"/>, the card.</summary>
        public readonly VisualElement Root, Panel, Header;
        public readonly VisualElement Body;
        public readonly Button Collect;
        readonly GameRunner runner;
        readonly Label kicker, nameText, subtitle, pillText;
        readonly VisualElement plank, pill, footer, ribbon;
        /// <summary>The header pieces, in the order <see cref="Intro"/> brings them in.</summary>
        readonly VisualElement[] introSteps;
        int introRun;
        readonly Carousel scroll;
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

            // Banner header: "── WELCOME BACK ──", the name on a plank, a subtitle, the time-away tag, a ◆ rule.
            Header = Ui.Div("away-header");
            var kick = Banner.Kicker("WELCOME BACK", out kicker, "away-kicker");
            Header.Add(kick);
            plank = Banner.Plank("", false, out nameText, "away-plank");
            Header.Add(plank);
            subtitle = Ui.Text("", "away-subtitle");
            Header.Add(subtitle);
            pill = Banner.IconTag(Art.Load("Ui", "icon_time"), "Time", out pillText, "away-pill");
            Header.Add(pill);
            var rule = Banner.Rule("away-rule");
            Header.Add(rule);
            Panel.Add(Header);
            introSteps = new[] { kick, plank, subtitle, pill, rule };

            // A long report scrolls (Carousel sized to its content) once the panel hits its max-height; Collect stays.
            scroll = new Carousel("away-scroll") { FitContent = true };
            Body = scroll.Content;
            Body.AddToClassList("away-body");
            Panel.Add(scroll);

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
            Ui.Show(plank, name != null);
            Ui.SetText(nameText, name ?? "");
            Ui.SetText(subtitle, Subtitle(isNew, r));
            Ui.Show(pill, r != null);
            if (r != null)
                Ui.SetText(pillText, Format.Duration(r.SecondsAway) + " away" + (r.Capped ? "  ·  only " + GameRules.OfflineCapHours + "h counts" : ""));
            Body.Clear();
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
            Add(ProficiencyStrip(r, c));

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

        VisualElement Highlights(OfflineReport r, GameContent c)
        {
            var sec = Ui.Div("away-highlights");
            foreach (var kv in r.Levels)
            {
                var skill = c.Skill(kv.Key);
                string n = skill != null ? skill.Name : kv.Key;
                var h = Highlight("tone-gold", Art.Sprite(Art.Skill(kv.Key), 0, n, "away-icon"), "LEVEL UP", n + " " + kv.Value[0] + " → " + kv.Value[1]);
                AddBeat(h, "proficiency", 0.6f, 2f).Flash = true;
                sec.Add(h);
            }
            foreach (var p in r.Pets)
            {
                var icon = Art.Sprite(Art.Load("Pets", p.Id), 0, p.Name, "away-icon");
                if (live) HoverCard.Attach(icon, WikiKind.Pet, p.Id);
                double after;
                string when = r.PetFoundAfterSeconds.TryGetValue(p.Id, out after) ? "Found after " + Format.Duration(Math.Max(60, after)) : null;
                var h = Highlight("tone-pet", icon, "NEW PET", p.Name, when);
                AddBeat(h, "pet", 0.7f, 2.5f).Flash = true;
                sec.Add(h);
            }
            foreach (var n in r.NodesFound)
            {
                var icon = Art.Sprite(Art.Node(n), 0, n.Name, "away-icon");
                if (live) HoverCard.Attach(icon, WikiKind.Node, n.Id);
                var h = Highlight("tone-gold", icon, "HIDDEN PLACE FOUND", n.Name, c.Skill(n.SkillId).Name + " level " + n.LevelRequired);
                AddBeat(h, "pet", 0.7f, 2.5f).Flash = true;
                sec.Add(h);
            }
            foreach (var o in r.OmensTrue) sec.Add(Omen(o.Key, "OMEN CAME TRUE", o.Key.Name, o.Value, false));
            foreach (var o in r.OmensCharged) sec.Add(Omen(o, "NEW OMEN READY", o.Name, "Waits for " + o.Omen.Waits, true));
            foreach (var a in r.Achievements)
            {
                var h = Highlight("tone-good", Art.Sprite(Art.Skill("achievements"), 0, a.Name, "away-icon"), "ACHIEVEMENT",
                    a.Name + (a.RewardCoins > 0 ? "  +" + Format.Compact(a.RewardCoins) + "g" : ""));
                AddBeat(h, "claim", 0.5f, 2f);
                sec.Add(h);
            }
            return sec.childCount > 0 ? sec : null;
        }

        /// <summary>Divination: an omen that came true or was charged while you were away.</summary>
        VisualElement Omen(NodeDef omen, string kind, string text, string detail, bool ready)
        {
            var icon = Art.Sprite(Art.Node(omen), 0, omen.Name, "away-icon");
            if (live) HoverCard.Attach(icon, WikiKind.Node, omen.Id);
            var h = Highlight("tone-omen", icon, kind, text, detail);
            if (ready) h.AddToClassList("omen-ready");
            AddBeat(h, "proficiency", 0.6f, 2f);
            return h;
        }

        /// <summary>A strip of chips under the highlights, one per node (or combat style) that gained proficiency:
        /// its level before → after and a bar toward the next.</summary>
        VisualElement ProficiencyStrip(OfflineReport r, GameContent c)
        {
            if (r.Proficiency.Count == 0) return null;
            var sec = Ui.Div("away-prof");
            var profIcon = Art.Load("Ui", "icon_proficiency");
            foreach (var p in r.Proficiency)
            {
                var node = p.NodeId != null ? c.Node(p.SkillId, p.NodeId) : null;
                var skill = c.Skill(p.SkillId);
                string name = node != null ? node.Name : skill != null ? skill.Name : p.SkillId;
                bool up = p.LevelAfter > p.LevelBefore;

                var chip = Ui.Div("away-prof-chip");
                var well = Ui.Div("away-well", "away-prof-well");
                well.Add(Art.Sprite(node != null ? Art.Node(node) : Art.Skill(p.SkillId), 0, name, "away-icon-small"));
                chip.Add(well);
                var col = Ui.Div("away-grow");
                var line = Ui.Div("away-row");
                line.Add(Ui.Text(name, "away-prof-name"));
                line.Add(Ui.Div("away-grow"));
                line.Add(Art.Sprite(profIcon, 0, "Proficiency", "away-prof-icon"));
                line.Add(Ui.Text(up ? p.LevelBefore + " → " + p.LevelAfter : p.LevelAfter.ToString(), "away-prof-lv", up ? "up" : "same"));
                col.Add(line);
                var bar = Ui.Div("away-prof-bar");
                var fill = Ui.Div("away-bar-fill", "away-prof-fill");
                float to = p.LevelAfter >= XpTable.MaxLevel ? 100f : (float)(p.Progress * 100);
                fill.style.width = Length.Percent(to);
                bar.Add(fill);
                col.Add(bar);
                chip.Add(col);
                if (live) HoverCard.Hint(chip, up ? name + " proficiency " + p.LevelBefore + " → " + p.LevelAfter : name + " proficiency " + p.LevelAfter);
                sec.Add(chip);
                var beat = AddBeat(chip, "click", up ? 0.4f : 0.3f, 1f);
                beat.Bar = fill;
                beat.BarTo = to;
                beat.Flash = up;
            }
            return sec;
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
        VisualElement Action(OfflineReport r, Game game)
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
            AddBeat(head);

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
                line.Add(Ui.Text(up ? "LV " + lv[0] + " → " + lv[1] : "LV " + level, "away-lv", up ? "up" : "same"));
                var amount = Ui.Text("+" + Format.Compact(kv.Value) + " xp", "away-xp-amount");
                line.Add(amount);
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
                var beat = AddBeat(row, up ? "levelup" : "click", up ? 0.5f : 0.3f, up ? 2f : 1.2f);
                beat.Bar = fill;
                beat.BarTo = (float)(XpTable.ProgressToNext(now) * 100);
                beat.Flash = up;
                Counts(beat, amount, kv.Value, v => "+" + Format.Compact(v) + " xp");
            }
            block.Add(card);
            return block;
        }

        /// <summary>One row per foreman: where they worked and what they brought back (items only, no xp).</summary>
        VisualElement Foremen(OfflineReport r, Game game)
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

                // Chips under the text, the same for every foreman (the loot grid names the items).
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
                card.Add(row);
                AddBeat(row);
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
                line.Add(tile);
            }
            if (line != null) while (line.childCount < perRow) line.Add(Ui.Div("away-tile", "away-tile-gap")); // keep widths even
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

        VisualElement Extras(OfflineReport r)
        {
            var chips = Ui.Div("away-chips", "away-extras");
            if (r.DailyTasks.Count > 0) chips.Add(Extra("daily", r.DailyTasks.Count + (r.DailyTasks.Count == 1 ? " daily task done" : " daily tasks done")));
            if (r.DailyCoins > 0) chips.Add(Extra("daily", "Daily tasks paid " + Format.Whole(r.DailyCoins) + " coins"));
            if (r.SlayerTasks > 0) chips.Add(Extra(SkillIds.Slayer, r.SlayerTasks + (r.SlayerTasks == 1 ? " Slayer task done" : " Slayer tasks done") + ", +" + Format.Whole(r.SlayerPoints) + " " + Slayer.PointsShort));
            if (r.DungeonRuns > 0) chips.Add(Extra("dungeon", Format.Whole(r.DungeonRuns) + (r.DungeonRuns == 1 ? " dungeon run cleared" : " dungeon runs cleared")));
            if (r.Kills > 0) chips.Add(Extra("combat", Format.Whole(r.Kills) + (r.Kills == 1 ? " monster defeated" : " monsters defeated")));
            foreach (var chip in chips.Children()) AddBeat(chip);
            return chips.childCount > 0 ? chips : null;
        }

        static VisualElement Extra(string icon, string text)
        {
            var chip = Ui.Div("away-chip");
            chip.Add(Art.Sprite(Art.Skill(icon), 0, text, "away-icon-small"));
            chip.Add(Ui.Text(text, "away-chip-text"));
            return chip;
        }

        static VisualElement Section(string text, string note) { return Banner.Section(text, note); }

        /// <summary>Exact under 100k ("4,210"), compact above ("1.2M").</summary>
        static string Count(long n) { return n < 100000 ? Format.Whole(n) : Format.Compact(n); }
    }
}
