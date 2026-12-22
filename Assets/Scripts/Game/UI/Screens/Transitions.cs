using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Full-screen transitions drawn over the app (last child of <c>.app</c>, so themes reach it):
    /// <list type="bullet">
    /// <item>Launch splash: the city gate at the hour (<see cref="CityGate"/>), the "LEMROV." wordmark dropping in letter by letter over it, a
    /// notched loading bar, then a fade to the profile screen.</item>
    /// <item>Keep doors: on Continue / Begin the two halves of a stone wall close (grinding, then a thud and a small
    /// shake; an iron-banded seam where they meet), the profile loads behind them, a seal and "Welcome back" show
    /// (with the offline report, if there is one), then the doors open on the game (latch clank, grind).</item>
    /// </list>
    /// Touches on the doors: grit puffs out of the seam on the slam (Settings.SceneParticles), a glint crosses the seal,
    /// and as the doors part the screen behind them (<see cref="Behind"/>) settles from a little too large and dim.
    /// Purely visual: the profile still loads through <see cref="GameRunner.LoadProfile"/>. Motion is set per frame
    /// from <see cref="Tick"/> (USS can't keyframe); the look is in Lemrov.uss ("Transitions"). Click fast-forwards the splash.
    /// </summary>
    public sealed class Transitions
    {
        public readonly VisualElement Root;
        readonly GameRunner runner;

        // Splash
        const float SplashLength = 2.9f;
        const int BarSteps = 24;
        readonly VisualElement splash, splashBg, splashBar, splashBarFill;
        readonly VisualElement[] letters;
        CityGate gate; // only while the splash is up
        const float SplashSkipSpeed = 6f; // a click plays the rest this much faster (a jump to the end looked frozen)
        float splashT = -1, splashSpeed = 1, splashLast;

        // Doors
        enum Doors { Idle, Closing, Shut, Opening }
        const float DoorSeconds = 0.5f;
        const float ShakeSeconds = 0.22f, ShakePixels = 6f;
        readonly VisualElement doorLeft, doorRight, seal, info;
        readonly Label sealLevel;
        readonly AwayReport report;
        Doors doors = Doors.Idle;
        float phaseStart;
        string enterName;
        bool enterNew, hasReport;
        Func<bool> load;
        bool reportPlayed, introPlayed;
        // The welcome card waits for the slam to settle, then rises and fades in (it used to blink in with the slam).
        const float InfoDelay = 0.35f, InfoSeconds = 0.5f, InfoRise = 16f, InfoFromScale = 0.95f;

        // Seam dust: (dx, dy) px each grit flies, its start height (0..1) and size.
        static readonly float[,] Dust =
        {
            { -40, -30, 0.17f, 4 }, { 46, -20, 0.36f, 3 }, { -56, 10, 0.53f, 5 }, { 50, 24, 0.69f, 4 },
            { -36, 40, 0.83f, 3 }, { 30, -44, 0.46f, 4 }, { -48, -12, 0.64f, 3 }, { 40, 30, 0.28f, 3 },
        };
        const float DustSeconds = 0.7f;
        readonly List<VisualElement> dust = new List<VisualElement>();
        readonly VisualElement sealGlint, dim;
        // The screen behind the doors settles as they open: seconds since they started opening (-1 = not settling).
        const float SettleSeconds = 0.7f, SettleScale = 0.03f;
        float settleT = -1;

        /// <summary>The screen under the transitions (UiRoot sets it), which settles as the doors open.</summary>
        public VisualElement Behind;

        /// <summary>The launch splash still hides the screen (it has not started to fade).</summary>
        public bool SplashCovering { get { return splashT >= 0 && splashT < SplashLength - 0.4f; } }

        public Transitions(GameRunner runner)
        {
            this.runner = runner;
            Root = Ui.Div("transitions");
            Root.pickingMode = PickingMode.Ignore;

            // ---- Splash ----
            splash = Ui.Div("splash");
            // The backdrop reaches past the safe-area insets, so the screen behind never shows in the bars.
            splashBg = Ui.Div("splash-bg");
            UiRoot.Bleed(splashBg);
            splash.Add(splashBg);
            var center = Ui.Div("splash-center");
            center.Add(Ui.Div("splash-shade")); // the wall darkened behind the letters, and the fires' warmth on it
            center.Add(Ui.Div("splash-warmth"));
            var word = new Wordmark("splash-title");
            letters = word.Letters;
            center.Add(word.Root);
            // The bar: a gold frame with a diamond at each end; its fill steps from notch to notch, bright at the head.
            splashBar = Ui.Div("splash-bar");
            var track = Ui.Div("splash-bar-track");
            splashBarFill = Ui.Div("splash-bar-fill");
            foreach (var part in new[] { "splash-bar-light", "splash-bar-dark", "splash-bar-glow", "splash-bar-head" }) splashBarFill.Add(Ui.Div(part));
            track.Add(splashBarFill);
            for (int i = 1; i < BarSteps; i++)
            {
                var notch = Ui.Div("splash-bar-notch");
                notch.style.left = Length.Percent(100f * i / BarSteps);
                track.Add(notch);
            }
            splashBar.Add(track);
            foreach (var side in new[] { "left", "right" })
            {
                var end = Ui.Div("splash-bar-end", side);
                end.Add(Ui.Div("splash-bar-stone"));
                splashBar.Add(end);
            }
            center.Add(splashBar);
            splash.Add(center);
            splash.RegisterCallback<PointerDownEvent>(e => { if (splashT >= 0) splashSpeed = SplashSkipSpeed; });
            Ui.Show(splash, false);
            Root.Add(splash);

            // Under the doors: dims the screen behind them, and fades as they open.
            dim = Ui.Div("door-dim");
            dim.pickingMode = PickingMode.Ignore;
            UiRoot.Bleed(dim);
            Root.Add(dim);

            // ---- Doors: each half holds a double-width wall, offset so the bricks line up, and an iron band on its
            // inner edge: the two bands meet in the middle as the seam. ----
            doorLeft = Door("door-left");
            doorRight = Door("door-right");
            // The doors sit in a box that reaches past the safe-area insets, so they cover the whole screen.
            var doorBox = Ui.Div("door-box");
            doorBox.pickingMode = PickingMode.Ignore;
            UiRoot.Bleed(doorBox);
            doorBox.Add(doorLeft);
            doorBox.Add(doorRight);
            Root.Add(doorBox);

            // The seal: the adventurer in a banner portrait frame, their total level on its top edge.
            seal = Banner.Portrait(Art.Sprite(Art.Character("player"), 0, "Player"), "", out sealLevel, "door-seal");
            // A streak of light crosses the seal when it lands (clipped to the frame; the level tag stays above it).
            var glintBox = Ui.Div("door-seal-glint");
            glintBox.pickingMode = PickingMode.Ignore;
            sealGlint = Motion.Dynamic(Ui.Div("door-seal-streak"));
            glintBox.Add(sealGlint);
            seal.Insert(1, glintBox);
            Root.Add(seal);
            for (int i = 0; i < Dust.GetLength(0); i++)
            {
                var d = Motion.Dynamic(Ui.Div("door-dust"));
                d.pickingMode = PickingMode.Ignore;
                d.style.width = Dust[i, 3];
                d.style.height = Dust[i, 3];
                dust.Add(d);
                Root.Add(d);
            }

            // The welcome panel (shared with the in-game modal).
            info = Ui.Div("door-info");
            report = new AwayReport(runner, Open, false, "card", "away-doors");
            info.Add(report.Root);
            Root.Add(info);
            // The seal sits on the panel's top edge, so it goes after it.
            seal.BringToFront();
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
            splashT = 0;
            splashSpeed = 1;
            splashLast = Time.unscaledTime;
            Ui.Show(splash, true);
            Root.pickingMode = PickingMode.Position;
            TickSplash(0);
        }

        void TickSplash(float t)
        {
            if (gate == null || !gate.Fits) gate = new CityGate(splashBg);
            gate.Tick(Time.unscaledDeltaTime);
            for (int i = 0; i < letters.Length; i++)
            {
                float k = Clamp01((t - 0.25f - 0.1f * i) / 0.45f);
                letters[i].style.opacity = k;
                letters[i].style.translate = new Translate(0, (1 - BackOut(k)) * -40f);
            }
            float bar = Clamp01((t - 0.9f) / 1.5f);
            splashBar.style.opacity = Clamp01((t - 0.8f) / 0.2f);
            splashBarFill.style.width = Length.Percent(Mathf.Floor(bar * BarSteps) / BarSteps * 100f);
            splash.style.opacity = 1f - Clamp01((t - (SplashLength - 0.4f)) / 0.4f);
            if (t >= SplashLength)
            {
                splashT = -1;
                Ui.Show(splash, false);
                splashBg.Clear(); // the gate's pictures go once nothing shows them
                gate = null;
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
                    TickDust(t);
                    float g = Mathf.Clamp01((t - 0.35f) / 0.6f);
                    Motion.Move(sealGlint, -40f + 180f * Motion.EaseInOut(g), 0);
                    float shake = t < ShakeSeconds && !Settings.ReduceMotion ? Mathf.Sin(t * 70f) * ShakePixels * (1f - t / ShakeSeconds) : 0f;
                    doorLeft.style.translate = new Translate(shake, 0);
                    doorRight.style.translate = new Translate(shake, 0);
                    float pop = Clamp01(t / 0.25f);
                    seal.style.scale = new Scale(Vector2.one * BackOut(pop));
                    float ik = Motion.EaseOut(Clamp01((t - InfoDelay) / InfoSeconds));
                    info.style.opacity = ik;
                    info.style.translate = new Translate(0, InfoRise * (1f - ik));
                    info.style.scale = new Scale(Vector2.one * (InfoFromScale + (1f - InfoFromScale) * ik));
                    if (!introPlayed && t >= InfoDelay) { introPlayed = true; report.Intro(); }
                    float barK = Clamp01((t - InfoDelay - 0.15f) / (hasReport ? 0.8f : 0.5f));
                    if (barK >= 1f)
                    {
                        // The report reveals row by row (AwayReport.Play), then Collect pops in; no report: open on our own.
                        if (!reportPlayed) { reportPlayed = true; report.Play(); }
                        report.Tick(Time.unscaledDeltaTime);
                        if (!hasReport && t >= InfoDelay + 1.0f) Open();
                    }
                    break;
                case Doors.Opening:
                    float k = Clamp01(t / DoorSeconds);
                    // The welcome card lifts, shrinks a little and fades as the doors part; the seal shrinks away.
                    float o = Clamp01(t / 0.22f);
                    float fade = 1f - o, lift = o * o;
                    seal.style.opacity = fade;
                    seal.style.scale = new Scale(Vector2.one * (1f - 0.35f * lift));
                    info.style.opacity = fade;
                    info.style.translate = new Translate(0, -18f * lift);
                    info.style.scale = new Scale(Vector2.one * (1f - 0.06f * lift));
                    SetDoors(1f - EaseInOut(k));
                    dim.style.opacity = 1f - k;
                    if (k >= 1f)
                    {
                        HideDoors();
                        doors = Doors.Idle;
                        Busy = false;
                        if (splashT < 0) Root.pickingMode = PickingMode.Ignore;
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
            var r = runner.PendingOfflineReport;
            runner.PendingOfflineReport = null;
            hasReport = r != null;
            try { report.Build(enterName, enterNew, r); }
            catch (Exception e)
            {
                // A report that can't be built must not keep the doors shut: greet without it.
                UiRoot.Report(e);
                hasReport = false;
                report.Build(enterName, enterNew, null);
            }
            reportPlayed = false;
            report.Root.EnableInClassList("away-has-report", hasReport);
            var game = runner.Game;
            Ui.SetText(sealLevel, game != null ? "LV " + game.State.TotalLevel(game.Content) : "");
            Ui.Show(sealLevel, game != null);
            seal.style.opacity = 1;
            seal.style.scale = new Scale(Vector2.zero);
            Motion.Move(sealGlint, -40f, 0);
            dim.style.opacity = 1;
            Ui.Show(dim, true);
            info.style.opacity = 0;
            info.style.translate = new Translate(0, InfoRise);
            info.style.scale = new Scale(Vector2.one * InfoFromScale);
            Ui.Show(seal, true);
            Ui.Show(info, true);
            // Collect keeps its room while the report reveals (no jump), then pops in by itself (AwayReport).
            report.ShowCollect(hasReport);
            introPlayed = false; // the header intro starts as the card appears (TickDoors)
            SetPhase(Doors.Shut);
        }

        void Open()
        {
            if (doors != Doors.Shut) return;
            SetPhase(Doors.Opening);
            settleT = Settings.ReduceMotion ? -1 : 0;
            Sound("shutter_open");
        }

        static void Sound(string name) { if (AudioManager.Instance != null) AudioManager.Instance.Play(name, 0.9f, 0.02f); }

        /// <summary>0 = open (each half off its side), 1 = shut. Reduce motion: they fade in and out where they stand.</summary>
        void SetDoors(float k)
        {
            bool still = Settings.ReduceMotion;
            doorLeft.style.opacity = still ? k : 1f;
            doorRight.style.opacity = still ? k : 1f;
            if (still) k = 1f;
            doorLeft.style.translate = new Translate(Length.Percent(-100f * (1 - k)), 0);
            doorRight.style.translate = new Translate(Length.Percent(100f * (1 - k)), 0);
        }

        void HideDoors()
        {
            Ui.Show(dim, false);
            foreach (var d in dust) Ui.Show(d, false);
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
            if (splashT >= 0)
            {
                splashT += Math.Min(now - splashLast, 0.1f) * splashSpeed; // capped: a launch hitch doesn't skip it
                splashLast = now;
                TickSplash(splashT);
            }
            if (doors != Doors.Idle) TickDoors(now - phaseStart);
            TickSettle(Math.Min(now - settleLast, 0.1f));
            settleLast = now;
        }

        float settleLast;

        /// <summary>The slam: grit puffs out of the seam and falls away.</summary>
        void TickDust(float t)
        {
            bool show = Settings.SceneParticles && !Settings.ReduceMotion && t < DustSeconds;
            float w = Root.resolvedStyle.width, h = Root.resolvedStyle.height;
            for (int i = 0; i < dust.Count; i++)
            {
                Ui.Show(dust[i], show);
                if (!show || float.IsNaN(w) || float.IsNaN(h)) continue;
                float k = Motion.EaseOut(t / DustSeconds);
                dust[i].style.opacity = 0.9f * (1f - k);
                Motion.Move(dust[i], w * 0.5f + Dust[i, 0] * k, h * Dust[i, 2] + Dust[i, 1] * k);
            }
        }

        /// <summary>As the doors part, the screen behind eases from slightly enlarged to rest.</summary>
        void TickSettle(float dt)
        {
            if (settleT < 0 || Behind == null) return;
            settleT += dt;
            float k = Clamp01(settleT / SettleSeconds);
            if (k >= 1f)
            {
                Behind.style.scale = StyleKeyword.Null;
                settleT = -1;
                return;
            }
            float s = 1f + SettleScale * (1f - Motion.EaseOut(k));
            Behind.style.scale = new Scale(new Vector2(s, s));
        }

        static float Clamp01(float v) { return v < 0 ? 0 : v > 1 ? 1 : v; }
        static float EaseInOut(float k) { return k * k * (3 - 2 * k); }
        static float BackOut(float k) { const float s = 1.70158f; k -= 1; return k * k * ((s + 1) * k + s) + 1; }
    }
}
