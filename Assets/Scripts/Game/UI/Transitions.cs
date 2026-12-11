using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Rovlem.Util;

namespace Rovlem.Unity.UI
{
    /// <summary>
    /// Full-screen transitions drawn over the app (last child of <c>.app</c>, so themes reach it):
    /// <list type="bullet">
    /// <item>Launch splash: embers, the "LEMROV." wordmark dropping in glyph by glyph, a blocky loading bar, then a fade to the profile screen.</item>
    /// <item>Keep doors: on Continue / Begin the two halves of a stone wall close (grinding, then a thud and a small
    /// shake; an iron-banded seam where they meet), the profile loads behind them, a seal and "Welcome back" show
    /// (with the offline report, if there is one), then the doors open on the game (latch clank, grind).</item>
    /// </list>
    /// Purely visual: the profile still loads through <see cref="GameRunner.LoadProfile"/>. Motion is set per frame
    /// from <see cref="Tick"/> (USS can't keyframe); the look is in Rovlem.uss ("Transitions"). Click skips the splash.
    /// </summary>
    public sealed class Transitions
    {
        public readonly VisualElement Root;
        readonly GameRunner runner;

        // Splash
        const float SplashLength = 2.9f;
        readonly VisualElement splash, splashBar, splashBarFill;
        readonly List<VisualElement> letters = new List<VisualElement>();
        float splashStart = -1;

        // Doors
        enum Doors { Idle, Closing, Shut, Opening }
        const float DoorSeconds = 0.5f;
        const float ShakeSeconds = 0.22f, ShakePixels = 6f;
        readonly VisualElement doorLeft, doorRight, seal, info, rows, barFill;
        readonly Label title, subtitle;
        readonly Button collect;
        Doors doors = Doors.Idle;
        float phaseStart;
        string enterName;
        bool enterNew, hasReport;
        Func<bool> load;
        int rowsShown;

        public Transitions(GameRunner runner)
        {
            this.runner = runner;
            Root = Ui.Div("transitions");
            Root.pickingMode = PickingMode.Ignore;

            // ---- Splash ----
            splash = Ui.Div("splash");
            var embers = Ui.Div("splash-embers");
            CosmeticFx.Pin(embers, "bg_embers");
            splash.Add(embers);
            var center = Ui.Div("splash-center");
            var word = Ui.Div("splash-title");
            for (int i = 0; i < 7; i++) // Art/Ui/title_glyph_0..6: L E M R O V and the seal
            {
                var l = Ui.Div("splash-letter", "splash-glyph-" + i);
                letters.Add(l);
                word.Add(l);
            }
            center.Add(word);
            splashBar = Ui.Div("splash-bar");
            splashBarFill = Ui.Div("splash-bar-fill");
            splashBar.Add(splashBarFill);
            center.Add(splashBar);
            splash.Add(center);
            splash.RegisterCallback<ClickEvent>(e => { if (splashStart >= 0) splashStart = Math.Min(splashStart, Time.unscaledTime - (SplashLength - 0.3f)); });
            Ui.Show(splash, false);
            Root.Add(splash);

            // ---- Doors: each half holds a double-width wall, offset so the bricks line up, and an iron band on its
            // inner edge: the two bands meet in the middle as the seam. ----
            doorLeft = Door("door-left");
            doorRight = Door("door-right");
            Root.Add(doorLeft);
            Root.Add(doorRight);

            seal = Ui.Div("door-seal");
            seal.Add(Art.Sprite(Art.Character("player"), 0, "Player", "door-seal-sprite"));
            Root.Add(seal);

            info = Ui.Div("door-info");
            title = Ui.Text("", "door-title");
            subtitle = Ui.Text("", "door-subtitle");
            var bar = Ui.Div("door-bar");
            barFill = Ui.Div("door-bar-fill");
            bar.Add(barFill);
            rows = Ui.Div("door-rows");
            collect = Ui.Btn("Collect", Open, "btn-primary", "door-collect");
            info.Add(title);
            info.Add(subtitle);
            info.Add(bar);
            info.Add(rows);
            info.Add(collect);
            Root.Add(info);
            HideDoors();
        }

        static VisualElement Door(string side)
        {
            var d = Ui.Div("door", side);
            d.Add(Ui.Div("door-wall"));
            var edge = Ui.Div("door-edge");
            for (int i = 0; i < 4; i++) edge.Add(Ui.Div("door-rivet"));
            d.Add(edge);
            return d;
        }

        // ---------------- Splash ----------------

        public void PlaySplash()
        {
            splashStart = Time.unscaledTime;
            Ui.Show(splash, true);
            Root.pickingMode = PickingMode.Position;
            TickSplash(0);
        }

        void TickSplash(float t)
        {
            for (int i = 0; i < letters.Count; i++)
            {
                float k = Clamp01((t - 0.25f - 0.1f * i) / 0.45f);
                letters[i].style.opacity = k;
                letters[i].style.translate = new Translate(0, (1 - BackOut(k)) * -40f);
            }
            float bar = Clamp01((t - 0.9f) / 1.5f);
            splashBar.style.opacity = Clamp01((t - 0.8f) / 0.2f);
            splashBarFill.style.width = Length.Percent(Mathf.Floor(bar * 12f) / 12f * 100f); // 12 blocky steps
            splash.style.opacity = 1f - Clamp01((t - (SplashLength - 0.4f)) / 0.4f);
            if (t >= SplashLength)
            {
                splashStart = -1;
                Ui.Show(splash, false);
                if (doors == Doors.Idle) Root.pickingMode = PickingMode.Ignore;
            }
        }

        // ---------------- Doors ----------------

        /// <summary>
        /// Close the doors, run <paramref name="loadProfile"/> behind them (false = it failed and showed its own
        /// error: the doors just open again), then greet <paramref name="name"/> and open on the game.
        /// </summary>
        public void EnterGame(string name, bool isNew, Func<bool> loadProfile)
        {
            if (doors != Doors.Idle) return;
            enterName = string.IsNullOrEmpty(name) ? "adventurer" : name;
            enterNew = isNew;
            load = loadProfile;
            SetPhase(Doors.Closing);
            Sound("shutter_close");
            Root.pickingMode = PickingMode.Position;
            Ui.Show(doorLeft, true);
            Ui.Show(doorRight, true);
            SetDoors(0);
        }

        void SetPhase(Doors p) { doors = p; phaseStart = Time.unscaledTime; Busy = p != Doors.Idle; }

        /// <summary>The keep doors are moving or shut (popups wait until they're open: they'd sit above the doors).</summary>
        public static bool Busy { get; private set; }

        void TickDoors(float t)
        {
            switch (doors)
            {
                case Doors.Closing:
                    SetDoors(EaseInOut(Clamp01(t / DoorSeconds)));
                    if (t >= DoorSeconds) Shut();
                    break;
                case Doors.Shut:
                    // The slam: both halves jolt sideways and settle.
                    float shake = t < ShakeSeconds ? Mathf.Sin(t * 70f) * ShakePixels * (1f - t / ShakeSeconds) : 0f;
                    doorLeft.style.translate = new Translate(shake, 0);
                    doorRight.style.translate = new Translate(shake, 0);
                    float pop = Clamp01(t / 0.25f);
                    seal.style.scale = new Scale(Vector2.one * BackOut(pop));
                    info.style.opacity = Clamp01((t - 0.1f) / 0.25f);
                    float barK = Clamp01((t - 0.15f) / (hasReport ? 0.8f : 0.5f));
                    barFill.style.width = Length.Percent(barK * 100f);
                    if (barK >= 1f)
                    {
                        // Report rows appear one after another, then Collect; no report: open on our own.
                        int want = Math.Min(rows.childCount, (int)((t - 0.95f) / 0.22f) + 1);
                        for (; rowsShown < want; rowsShown++) rows[rowsShown].AddToClassList("shown");
                        if (hasReport && rowsShown >= rows.childCount) Ui.Show(collect, true);
                        if (!hasReport && t >= 1.0f) Open();
                    }
                    break;
                case Doors.Opening:
                    float k = Clamp01(t / DoorSeconds);
                    float fade = 1f - Clamp01(t / 0.2f);
                    seal.style.opacity = fade;
                    info.style.opacity = fade;
                    SetDoors(1f - EaseInOut(k));
                    if (k >= 1f)
                    {
                        HideDoors();
                        doors = Doors.Idle;
                        Busy = false;
                        if (splashStart < 0) Root.pickingMode = PickingMode.Ignore;
                    }
                    break;
            }
        }

        void Shut()
        {
            bool ok = load != null && load();
            load = null;
            if (!ok) { SetPhase(Doors.Opening); Sound("shutter_open"); return; }

            // The doors show the offline report in place of the "Welcome back" modal.
            var report = runner.PendingOfflineReport;
            runner.PendingOfflineReport = null;
            hasReport = report != null;
            Ui.SetText(title, (enterNew ? "Welcome, " : "Welcome back, ") + enterName);
            string sub = enterNew ? "Your adventure begins" : "Your adventure continues";
            if (report != null)
            {
                sub = "You were away for " + Format.Duration(report.SecondsAway);
                if (report.Capped) sub += " (only " + GameRules.OfflineCapHours + "h counts)";
            }
            Ui.SetText(subtitle, sub);
            BuildRows(report);
            seal.style.opacity = 1;
            seal.style.scale = new Scale(Vector2.zero);
            info.style.opacity = 0;
            barFill.style.width = Length.Percent(0);
            Ui.Show(seal, true);
            Ui.Show(info, true);
            Ui.Show(collect, false);
            SetPhase(Doors.Shut);
        }

        void Open()
        {
            if (doors != Doors.Shut) return;
            SetPhase(Doors.Opening);
            Sound("shutter_open");
        }

        static void Sound(string name) { if (AudioManager.Instance != null) AudioManager.Instance.Play(name, 0.9f, 0.02f); }

        void BuildRows(OfflineReport r)
        {
            rows.Clear();
            rowsShown = 0;
            if (r == null || runner.Game == null) return;
            var c = runner.Game.Content;
            if (r.StopReason != null)
                rows.Add(Row(null, "Stopped after " + Format.Duration(r.StoppedAfterSeconds) + ": " + r.StopReason, null, null, "door-row-warn"));
            if (r.ReaperAwaits)
                rows.Add(Row(Art.Sprite(Art.Character("reaper"), 0, "The Reaper", "door-row-icon"), ReaperUi.AwaitsLine, null, null, "door-row-reaper"));
            else if (r.ReaperMarks > 0)
                rows.Add(Row(Art.Sprite(Art.Character("reaper"), 0, "The Reaper", "door-row-icon"), ReaperUi.EmptyPocketsLine, null, null, "door-row-reaper"));

            var xp = new List<KeyValuePair<string, double>>(r.Xp);
            xp.Sort((a, b) => b.Value.CompareTo(a.Value));
            for (int i = 0; i < xp.Count && i < 4; i++)
            {
                var skill = c.Skill(xp[i].Key);
                int[] lv;
                string badge = r.Levels.TryGetValue(xp[i].Key, out lv) ? "LEVEL " + lv[1] : null;
                rows.Add(Row(Art.Sprite(Art.Skill(xp[i].Key), 0, skill != null ? skill.Name : xp[i].Key, "door-row-icon"),
                    skill != null ? skill.Name : xp[i].Key, "+" + Format.Compact(xp[i].Value) + " xp", badge, null));
            }

            var gained = Ui.Div("door-items");
            int shown = 0, more = 0;
            // Foreman hauls are shown on their own rows below, so leave them out here.
            var foremanGot = new Dictionary<string, long>();
            foreach (var f in r.ForemanItems)
                foreach (var it in f.Value)
                {
                    long had;
                    foremanGot.TryGetValue(it.Key, out had);
                    foremanGot[it.Key] = had + it.Value;
                }
            foreach (var kv in r.Items)
            {
                long fromForeman;
                foremanGot.TryGetValue(kv.Key, out fromForeman);
                long own = kv.Value - fromForeman;
                if (own <= 0) continue;
                if (shown >= 6) { more++; continue; }
                var chip = Ui.Div("door-item");
                chip.Add(ItemIcon.Plain(c.Item(kv.Key), kv.Key, "icon-small"));
                chip.Add(Ui.Text("+" + Format.Compact(own), "door-item-count"));
                gained.Add(chip);
                shown++;
            }
            if (more > 0) gained.Add(Ui.Text("+" + more + " more", "door-item-more"));
            if (shown > 0) { gained.AddToClassList("door-row"); rows.Add(gained); }

            foreach (var kv in r.ForemanTrips) rows.Add(ForemanRow(c, r, kv.Key, kv.Value));

            var extras = new List<string>();
            if (r.Kills > 0) extras.Add(r.Kills + " monsters defeated");
            foreach (var p in r.Pets) extras.Add(p.Name + " joined you");
            foreach (var a in r.Achievements) extras.Add(a.Name + (a.RewardCoins > 0 ? " (+" + Format.Compact(a.RewardCoins) + "g)" : ""));
            if (r.DailyTasks.Count > 0) extras.Add(r.DailyTasks.Count + (r.DailyTasks.Count == 1 ? " daily task done" : " daily tasks done"));
            if (extras.Count > 0) rows.Add(Row(null, string.Join("  ·  ", extras.ToArray()), null, null, "door-row-extra"));
        }

        /// <summary>One foreman's trips: icon, "Woodcutting Foreman", trip count, where they worked and what they
        /// brought back (items only, no xp).</summary>
        VisualElement ForemanRow(GameContent c, OfflineReport r, string skillId, long trips)
        {
            var skill = c.Skill(skillId);
            var u = runner.Game.ForemanUpgrade(skillId);
            string name = skill != null ? skill.Name + " " + skill.ForemanWord : "Foreman";
            var row = Ui.Div("door-row", "door-foreman");
            var head = Ui.Div("door-foreman-head");
            head.Add(u != null ? Art.Sprite(Art.Upgrade(u), 0, u.Name, "door-row-icon")
                               : Art.Sprite(Art.Skill(skillId), 0, name, "door-row-icon"));
            head.Add(Ui.Text(name, "door-row-text"));
            head.Add(Ui.Text(Format.Whole(trips) + (trips == 1 ? " trip" : " trips"), "door-row-value"));
            row.Add(head);

            // Where: "Oak Tree ×52 · Willow Tree ×27" (several if they were moved).
            Dictionary<string, long> nodes;
            if (r.ForemanNodes.TryGetValue(skillId, out nodes) && nodes.Count > 0)
            {
                var where = new List<string>();
                foreach (var n in nodes)
                {
                    var node = c.Node(skillId, n.Key);
                    string nn = node != null ? node.Name : n.Key;
                    where.Add(nodes.Count > 1 ? nn + " ×" + Format.Whole(n.Value) : nn);
                }
                row.Add(Ui.Text("at " + string.Join("  ·  ", where.ToArray()) + "  (items only, no xp)", "door-foreman-where"));
            }

            Dictionary<string, long> items;
            if (r.ForemanItems.TryGetValue(skillId, out items) && items.Count > 0)
            {
                var got = Ui.Div("door-items", "door-foreman-items");
                foreach (var it in items)
                {
                    if (it.Value <= 0) continue;
                    var item = c.Item(it.Key);
                    var chip = Ui.Div("door-item");
                    chip.Add(ItemIcon.Plain(item, it.Key, "icon-small"));
                    chip.Add(Ui.Text("+" + Format.Compact(it.Value) + " " + (item != null ? item.Name : it.Key), "door-item-count"));
                    got.Add(chip);
                }
                if (got.childCount > 0) row.Add(got);
            }
            return row;
        }

        static VisualElement Row(VisualElement icon, string text, string value, string badge, string extra)
        {
            var row = Ui.Div("door-row");
            if (extra != null) row.AddToClassList(extra);
            if (icon != null) row.Add(icon);
            row.Add(Ui.Text(text, "door-row-text"));
            if (value != null) row.Add(Ui.Text(value, "door-row-value"));
            if (badge != null) row.Add(Ui.Text(badge, "door-row-badge"));
            return row;
        }

        /// <summary>0 = open (each half off its side), 1 = shut.</summary>
        void SetDoors(float k)
        {
            doorLeft.style.translate = new Translate(Length.Percent(-100f * (1 - k)), 0);
            doorRight.style.translate = new Translate(Length.Percent(100f * (1 - k)), 0);
        }

        void HideDoors()
        {
            Ui.Show(doorLeft, false);
            Ui.Show(doorRight, false);
            Ui.Show(seal, false);
            Ui.Show(info, false);
        }

        // ---------------- Loop ----------------

        /// <summary>Every frame from UiRoot.</summary>
        public void Tick()
        {
            float now = Time.unscaledTime;
            if (splashStart >= 0) TickSplash(now - splashStart);
            if (doors != Doors.Idle) TickDoors(now - phaseStart);
        }

        static float Clamp01(float v) { return v < 0 ? 0 : v > 1 ? 1 : v; }
        static float EaseInOut(float k) { return k * k * (3 - 2 * k); }
        static float BackOut(float k) { const float s = 1.70158f; k -= 1; return k * k * ((s + 1) * k + s) + 1; }
    }
}
