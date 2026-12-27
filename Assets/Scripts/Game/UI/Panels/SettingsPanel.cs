using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Settings in the banner style: tabs (General, Graphics, Sound, Alerts, Saves, Help), each a page of banner cards
    /// (<see cref="Group"/>) with one row per setting. A row says what it does under its name, so nothing has to be
    /// tapped to be explained; a card's note says when it is for this profile only.
    /// Everything except the save and the phone notifications lives in <see cref="Settings"/> (PlayerPrefs), so it's
    /// shared by every profile; the notifications are the open profile's own (<see cref="NotifyPrefs"/>, in its save).
    /// Also shown from the title screen (<see cref="SettingsPopup"/>), without what needs an open profile.
    /// SettingsPanel.Saves.cs holds the Saves page and the error log, SettingsPanel.Search.cs the search box.
    /// </summary>
    public sealed partial class SettingsPanel : Panel
    {
        const int Segments = 10;
        /// <summary>How long a "Sure?" button waits for its second press.</summary>
        const float SureSeconds = 4f;

        readonly GameRunner runner;
        readonly Toasts toasts;
        /// <summary>On the title screen: no profile is open.</summary>
        readonly bool title;
        Action refreshAll = () => { };
        VisualElement skipTutorial, uiTour;
        /// <summary>Settings → Help → UI tour: GameScreen starts the tour (UiTourOverlay).</summary>
        public Action TakeTour;
        /// <summary>The close box in the head: GameScreen shows this over the page you're on (GameScreen.PageWindow).</summary>
        public Action Close;

        /// <summary>The title screen: the search box over the line of tabs, for the popup's head. (In a page the search is in
        /// the header and the tabs under it.)</summary>
        public readonly VisualElement PopupHead;
        readonly Carousel tabScroll, scroll;
        readonly VisualElement pageHost;
        readonly List<string> names = new List<string>();
        readonly List<VisualElement> pages = new List<VisualElement>();
        readonly List<Button> tabs = new List<Button>();
        /// <summary>The tab last open, kept while the game runs (the title screen and every profile share it).</summary>
        static string openTab = "General";

        public SettingsPanel(GameRunner runner, Toasts toasts, bool title = false) : base(title ? "set-popup-body" : "panel", "settings-panel")
        {
            this.runner = runner;
            this.toasts = toasts;
            this.title = title;

            // One line of tabs on a gold rule (sideways scroll if it doesn't fit); a tab opens its page.
            var tabRow = Ui.Div("set-tabs");
            tabScroll = new Carousel("set-tab-scroll");
            tabScroll.SetHorizontal(true);
            tabRow.Add(tabScroll);
            BuildSearch();
            if (title)
            {
                pageHost = Root; // the popup has the head, and scrolls
                PopupHead = Ui.Div("set-popup-head");
                PopupHead.Add(searchBox);
                PopupHead.Add(tabRow);
            }
            else
            {
                Root.Add(Banner.Head(Art.Sprite(Art.Skill("settings"), 0, "Settings"), "Settings", out searchRight, out searchUnder));
                searchRight.Add(searchBox); // SetPortrait moves it
                searchRight.Add(Ui.CloseBtn(() => { if (Close != null) Close(); }, "Close", "window-close"));
                Root.Add(tabRow);
                scroll = new Carousel("panel-scroll", "set-scroll");
                Root.Add(scroll);
                pageHost = scroll;
            }

            pageHost.Add(searchNote);
            BuildGeneral(Page("General"));
            BuildGraphics(Page("Graphics", "visuals performance"));
            BuildSound(Page("Sound", "audio"));
            if (!title) BuildAlerts(Page("Alerts", "notifications popups toasts"));
            BuildSaves(Page("Saves", "backup export"));
            BuildHelp(Page("Help"));
            SetTab(names.Contains(openTab) ? openTab : names[0]);
            refreshAll += ShowPages; // a setting can bring a row or take one away (Corner in portrait), also mid-search
        }

        // ---------------- Pages ----------------

        void BuildGeneral(VisualElement page)
        {
            var game = Group(page, "Game", null);
            Switch(game, "Full numbers", "12,345,678 instead of 12.3M", () => Settings.FullNumbers, v => Settings.FullNumbers = v);
            Also(Choice(game, "Text size", "Text, buttons and pictures together", UiScale.Names, () => Settings.TextSize, v => Settings.TextSize = v), "font ui scale zoom");
            Also(Choice(game, "Skill bar", "Which side it sits on. Landscape only", Settings.SkillBarSides, () => Settings.SkillBar, v => Settings.SkillBar = v, SidePicture), "sidebar menu navigation").AddToClassList("set-landscape");
            if (Device.IsPhone)
                Switch(game, "Portrait mode", "Turns upright when you rotate your phone", () => Settings.AllowPortrait, v => Settings.AllowPortrait = v);
            Switch(game, "Confirm \"Sell all\"", "Asks once before selling everything unlocked", () => Settings.ConfirmSellAll, v => Settings.ConfirmSellAll = v);
        }

        void BuildGraphics(VisualElement page)
        {
            var quality = Group(page, "Quality", null);
            Choice(quality, "Preset", "Sets the scenes below. Change anything after", Settings.Presets, () => Settings.Preset, v => Settings.Preset = v);
            if (Application.isMobilePlatform)
                Switch(quality, "Battery saver", "30 frames a second instead of 60", () => Settings.BatterySaver, v => Settings.BatterySaver = v);

            var scenes = Group(page, "Scenes", null);
            Switch(scenes, "Backdrops", "A scene behind each page. A background you wear shows instead", () => Settings.SkillBackdrops, v => Settings.SkillBackdrops = v);
            Sub(Switch(scenes, "Living light", "Scenes move and glow. Uses more memory", () => Settings.LivingChoice, v => Settings.LivingChoice = v,
                () => Settings.SkillBackdrops && !Settings.ReduceMotion));
            Choice(scenes, "Day and night", "Real clock, or a day every 24 minutes", Settings.DayNightModes, () => Settings.DayNight, v => Settings.DayNight = v);
            Switch(scenes, "Particles", "Wood chips, sparks and dust", () => Settings.SceneParticles, v => Settings.SceneParticles = v);
            Switch(scenes, "Level tiers", "Skill pages turn bronze at 40, gold at 80", () => Settings.LevelTiers, v => Settings.LevelTiers = v);

            var motion = Group(page, "Motion", null);
            Switch(motion, "Reduce motion", "Turns off shake, slides and moving scenes", () => Settings.ReduceMotion, v => Settings.ReduceMotion = v);
            Switch(motion, "Screen shake", "On critical hits", () => Settings.ShakeChoice, v => Settings.ShakeChoice = v, () => !Settings.ReduceMotion);
            Switch(motion, "Rare-find moments", "Full-screen fanfare for pets and wish orbs", () => Settings.RareMoments, v => Settings.RareMoments = v);
        }

        void BuildSound(VisualElement page)
        {
            var sound = Group(page, "Volume", null);
            Switch(sound, "Mute", null, () => Settings.Muted, v => Settings.Muted = v);
            Volume(sound, "Master", () => Settings.MasterVolume, v => Settings.MasterVolume = v);
            Volume(sound, "Music", () => Settings.MusicVolume, v => Settings.MusicVolume = v);
            Volume(sound, "Effects", () => Settings.SfxVolume, v => Settings.SfxVolume = v);
        }

        void BuildAlerts(VisualElement page)
        {
            var play = Group(page, "While you play", "every profile");
            Switch(play, "Level-ups", null, () => Settings.LevelToasts, v => Settings.LevelToasts = v);
            Switch(play, "Proficiency", null, () => Settings.ProficiencyToasts, v => Settings.ProficiencyToasts = v);
            Switch(play, "Daily tasks", null, () => Settings.DailyToasts, v => Settings.DailyToasts = v);
            Switch(play, "New areas", null, () => Settings.AreaToasts, v => Settings.AreaToasts = v);
            Switch(play, "Queue steps", null, () => Settings.QueueToasts, v => Settings.QueueToasts = v);
            Switch(play, "Items gained", "+N in the Gains tray", () => Settings.LootPopups, v => Settings.LootPopups = v);
            CornerPicker(play);
            Switch(play, "Xp gained", "+7 xp over the scene", () => Settings.XpPopups, v => Settings.XpPopups = v);
            Switch(play, "See-through", "Faded, and clicks pass through", () => Settings.SeeThroughPopups, v => Settings.SeeThroughPopups = v);

            var away = Group(page, "While you're away", "this profile  ·  phones and tablets");
            foreach (var kind in NotifyPrefs.All)
            {
                var k = kind;
                Switch(away, NotifyPrefs.Label(k), k == NotifyKind.OfflineCap ? "After " + GameRules.OfflineCapHours + " hours" : null,
                    () => runner.Game != null && runner.Game.State.Notify.On(k), v => SetNotify(k, v));
            }
            if (Notifier.Supported)
                away.Add(Ui.Text("None arriving? Allow Lemrov's notifications in your phone's settings.", "set-note", "set-notify-note"));
        }

        void BuildHelp(VisualElement page)
        {
            var learn = Group(page, "Learn", null);
            Switch(learn, "Tips", "Shown once, when something new turns up", () => Settings.Tips, v => Settings.Tips = v);
            if (!title)
            {
                // Only while this profile's tutorial runs (Refresh). Skipping opens every page in the skill bar.
                skipTutorial = Row(learn, "Skip tutorial", "Everything opens; its rewards are lost", Sure("Skip", "btn-secondary", SkipTutorial));
                // Hidden while First Day runs (Refresh): Hale's guide does the showing then.
                uiTour = Row(learn, "UI tour", "Three quick stops", Ui.Btn("Start", () => { if (TakeTour != null) TakeTour(); }, "btn-small"));
            }
            Row(learn, "Changelog", "What changed in each update", Ui.Btn("Open", () => ChangelogPopup.Open(Root), "btn-small"));

            var wrong = Group(page, "Something wrong?", null);
            if (Feedback.Available && !title)
                Switch(wrong, "Feedback button", "Next to Settings. Sends a note and a screenshot", () => Settings.ShowFeedback, v => Settings.ShowFeedback = v);
            BuildErrorLog(wrong);

            var reset = Group(page, "Reset", null);
            Row(reset, "Reset settings", "Back to defaults. Your saves are not touched", Sure("Reset", "btn-danger", () =>
            {
                Settings.ResetAll();
                refreshAll();
                toasts.Show("Settings reset", "toast-info");
            }));
            page.Add(Ui.Text("Lemrov v" + Application.version, "set-version"));
        }

        /// <summary>Opens a tab, which also ends a search.</summary>
        void SetTab(string name)
        {
            openTab = name;
            search.value = "";
            ShowPages();
            ScrollToTop();
        }

        void ScrollToTop() { if (scroll != null) scroll.ScrollToStart(); }

        public override void OnShow()
        {
            search.value = "";
            refreshAll();
            errorVersion = -1;
            allBackups = false;
            ResetImport();
            BuildRestoreList();
            Refresh();
        }

        public override void Refresh()
        {
            if (!title)
            {
                bool tutorial = runner.Game != null && Tutorial.Active(runner.Game.State);
                Ui.Show(skipTutorial, tutorial);
                Ui.Show(uiTour, runner.Game != null && !tutorial && TakeTour != null);
            }
            RefreshErrors();
        }

        /// <summary>Turn one notification on or off for the open profile. Turning one on also counts as the first-launch
        /// answer and asks the phone for permission.</summary>
        void SetNotify(NotifyKind kind, bool on)
        {
            var g = runner.Game;
            if (g == null) return;
            var n = g.State.Notify;
            if (!n.Asked) n.Answer(false);
            n.Set(kind, on);
            if (on) Notifier.RequestPermission();
        }

        void SkipTutorial()
        {
            var g = runner.Game;
            if (g == null || !Tutorial.Active(g.State)) return;
            g.SkipTutorial();
            Refresh();
            ShowPages(); // its row is gone, also from a search
            toasts.Show("Tutorial skipped: everything is open in the skill bar", "toast-info");
        }

        // ---------------- Parts ----------------

        /// <summary>A tab and its page. <paramref name="also"/>: more words that find everything on it.</summary>
        VisualElement Page(string name, string also = null)
        {
            var b = Ui.Btn(name, () => SetTab(name), "tab", "set-tab");
            tabScroll.Add(b);
            tabs.Add(b);
            names.Add(name);
            var page = Ui.Div("set-page");
            page.userData = name + " " + also;
            page.Add(Ui.Text(name.ToUpperInvariant(), "section-title", "set-page-title")); // while searching
            pageHost.Add(page);
            pages.Add(page);
            return page;
        }

        /// <summary>A banner card with a gold caps title and an optional dim note.</summary>
        static VisualElement Group(VisualElement page, string name, string note)
        {
            var card = Banner.Card("set-card");
            card.userData = name + " " + note;
            card.Add(Banner.Section(name, note, "set-card-title"));
            page.Add(card);
            return card;
        }

        /// <summary>One line: the name, what it does under it (or null), and the controls at the right.</summary>
        static VisualElement Row(VisualElement card, string label, string note, params VisualElement[] controls)
        {
            Label _;
            return Row(card, label, note, out _, controls);
        }

        static VisualElement Row(VisualElement card, string label, string note, out Label noteLabel, params VisualElement[] controls)
        {
            var row = Ui.Div("set-row");
            row.userData = label + " " + note; // what the search looks in
            row.EnableInClassList("set-first", !HasRow(card));
            var text = Ui.Div("set-text");
            text.Add(Ui.Text(label, "set-label"));
            noteLabel = Ui.Text(note ?? "", "set-note");
            Ui.Show(noteLabel, note != null);
            text.Add(noteLabel);
            row.Add(text);
            foreach (var c in controls) row.Add(c);
            card.Add(row);
            return row;
        }

        static bool HasRow(VisualElement card)
        {
            foreach (var c in card.Children()) if (c.ClassListContains("set-row")) return true;
            return false;
        }

        /// <summary>A row that belongs to the one above it: indented, on a small gold elbow.</summary>
        static void Sub(VisualElement row)
        {
            row.AddToClassList("set-sub");
            var elbow = Ui.Div("set-elbow");
            elbow.pickingMode = PickingMode.Ignore;
            row.Add(elbow);
        }

        /// <summary>An On/Off switch (square track, a diamond knob); the whole row toggles it, so it's easy to tap.
        /// While <paramref name="live"/> says no (another setting overrules it) it is dimmed and does nothing.</summary>
        VisualElement Switch(VisualElement card, string label, string note, Func<bool> get, Action<bool> set, Func<bool> live = null)
        {
            var pill = Ui.Div("switch");
            pill.Add(Ui.Div("switch-knob"));
            var row = Row(card, label, note, pill);
            Ui.OnClick(row, e =>
            {
                if (live != null && !live()) return;
                set(!get());
                refreshAll();
                UiSound.OnPress(get() ? UiSounds.On : UiSounds.Off);
            });
            Follow(() =>
            {
                pill.EnableInClassList("on", get());
                row.EnableInClassList("set-off", live != null && !live());
            });
            return row;
        }

        /// <summary>Pick one of N (<see cref="Banner.Seg"/>); none is lit when <paramref name="get"/> is -1. Portrait puts
        /// the choices on their own line. <paramref name="picture"/>, if given, draws one before each choice's name.</summary>
        VisualElement Choice(VisualElement card, string label, string note, string[] options, Func<int> get, Action<int> set, Func<int, VisualElement> picture = null)
        {
            var seg = Banner.Seg("set-seg");
            var btns = new Button[options.Length];
            for (int i = 0; i < options.Length; i++)
            {
                int n = i;
                btns[i] = Ui.Btn(picture != null ? "" : options[i], () => { set(n); refreshAll(); }, "seg-btn");
                if (picture != null)
                {
                    btns[i].AddToClassList("set-pictured");
                    btns[i].Add(picture(i));
                    btns[i].Add(Ui.Text(options[i]));
                }
                seg.Add(btns[i]);
            }
            var row = Also(Row(card, label, note, seg), string.Join(" ", options));
            row.AddToClassList("set-choice");
            Follow(() => { for (int i = 0; i < btns.Length; i++) btns[i].EnableInClassList("selected", i == get()); });
            return row;
        }

        /// <summary>A little screen with the skill bar lit on its side (<see cref="Settings.SkillBarSides"/>).</summary>
        static VisualElement SidePicture(int side)
        {
            var screen = Ui.Div("set-screen");
            screen.pickingMode = PickingMode.Ignore;
            var bar = Ui.Div("set-screen-bar", side == Settings.BarBottom ? "at-bottom" : side == Settings.BarRight ? "at-right" : "at-left");
            bar.pickingMode = PickingMode.Ignore;
            screen.Add(bar);
            return screen;
        }

        /// <summary>Runs now, and again after any setting changes.</summary>
        void Follow(Action show)
        {
            refreshAll += show;
            show();
        }

        /// <summary>A button that asks first: one press turns it into a red "Sure?" for a few seconds, a second does it.</summary>
        static Button Sure(string text, string variant, Action act)
        {
            float asked = -100f;
            Button b = null;
            Action<bool> ask = on =>
            {
                asked = on ? Time.unscaledTime : -100f;
                Ui.SetText(b, on ? "Sure?" : text);
                if (variant == "btn-danger") return;
                b.EnableInClassList("btn-danger", on);
                b.EnableInClassList(variant, !on);
            };
            b = Ui.Btn(text, () =>
            {
                if (asked < 0f)
                {
                    ask(true);
                    float mine = asked;
                    UiRoot.After(SureSeconds, () => { if (asked == mine) ask(false); });
                    return;
                }
                if (Ui.TooSoon(asked)) return; // the second half of a double-click
                ask(false);
                act();
            }, variant, "btn-small");
            return b;
        }

        /// <summary>The portrait item pop-up corner: a little phone with a button in each corner. Shown while item
        /// pop-ups are on.</summary>
        void CornerPicker(VisualElement card)
        {
            var phone = Ui.Div("set-phone");
            string[] cls = { "set-corner-bl", "set-corner-br", "set-corner-tl", "set-corner-tr" }; // as Settings.GainPopupCorners
            var btns = new Button[cls.Length];
            for (int i = 0; i < cls.Length; i++)
            {
                int n = i;
                btns[i] = Ui.Btn("", () => { Settings.GainPopupCorner = n; refreshAll(); }, "set-corner", cls[i]);
                HoverCard.Hint(btns[i], Settings.GainPopupCorners[i]);
                phone.Add(btns[i]);
            }
            Label where;
            var row = Row(card, "Corner in portrait", "", out where, phone);
            Sub(row);
            Follow(() =>
            {
                int v = Settings.GainPopupCorner;
                for (int i = 0; i < btns.Length; i++) btns[i].EnableInClassList("on", i == v);
                Ui.SetText(where, Settings.GainPopupCorners[v]);
                Ui.Show(row, Settings.LootPopups);
            });
        }

        /// <summary>A row of 10 clickable bars (click the first lit bar again to go to 0).</summary>
        void Volume(VisualElement card, string label, Func<float> get, Action<float> set)
        {
            var row = Ui.Div("set-row", "set-vol");
            row.userData = label;
            row.Add(Ui.Text(label, "set-label", "set-vol-label"));
            var bars = Ui.Div("row", "volume");
            var pct = Ui.Text("", "dim", "small", "volume-pct");
            var segs = new VisualElement[Segments];
            for (int i = 0; i < Segments; i++)
            {
                int n = i + 1;
                var seg = Ui.Div("volume-seg");
                seg.AddToClassList("volume-seg-" + i);
                Ui.OnClick(seg, e =>
                {
                    int lit = (int)Math.Round(get() * Segments);
                    set(n == 1 && lit == 1 ? 0f : n / (float)Segments);
                    refreshAll();
                });
                segs[i] = seg;
                bars.Add(seg);
            }
            row.Add(bars);
            row.Add(pct);
            card.Add(row);
            Follow(() =>
            {
                int lit = (int)Math.Round(get() * Segments);
                for (int i = 0; i < Segments; i++) segs[i].EnableInClassList("lit", i < lit);
                bars.EnableInClassList("muted", Settings.Muted);
                Ui.SetText(pct, (lit * 10) + "%");
            });
        }
    }
}
