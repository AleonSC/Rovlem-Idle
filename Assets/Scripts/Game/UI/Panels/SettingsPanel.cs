using System;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Save;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Settings in the banner style: a tab per group (General, Pop-ups, Effects, Sound, Notifications, Data) opens that group's
    /// banner card, one line per setting. Tapping a row toggles it and opens its one-line explanation. Data rows
    /// (import, error log) open in place.
    /// Everything except the save and Notifications lives in <see cref="Settings"/> (PlayerPrefs), so it's shared by every
    /// profile; Notifications are the open profile's own (<see cref="NotifyPrefs"/>, in its save).
    /// Export copies a one-line code to the clipboard; import adds it as a new profile and opens it.
    /// </summary>
    public sealed class SettingsPanel : Panel
    {
        const int Segments = 10;
        readonly GameRunner runner;
        readonly Toasts toasts;
        readonly TextField importField;
        readonly Label importMsg;
        /// <summary>A code taken by Paste. Long codes don't fit a text box, so the box only shows a preview of it.</summary>
        string pastedCode, pastedPreview;
        Action refreshAll = () => { };
        readonly Label errorSummary, errorMeta, restoreMeta;
        readonly VisualElement restoreList;
        /// <summary>The backup whose Restore was pressed once (a second press restores).</summary>
        string confirmRestore;
        /// <summary>When the "Sure?" for <see cref="confirmRestore"/> came up.</summary>
        float restoreAsked;
        readonly VisualElement errorList;
        readonly VisualElement skipTutorial, uiTour;
        /// <summary>Settings → General → UI tour: GameScreen starts the tour (UiTourOverlay).</summary>
        public System.Action TakeTour;
        float skipAsked = -100f;
        int errorVersion = -1;
        const int ErrorRowsShown = 5;
        /// <summary>The row whose explanation is open (one at a time).</summary>
        VisualElement openHint;
        readonly System.Collections.Generic.List<VisualElement> cards = new System.Collections.Generic.List<VisualElement>();
        readonly System.Collections.Generic.List<VisualElement> pages = new System.Collections.Generic.List<VisualElement>();
        readonly System.Collections.Generic.List<Button> tabs = new System.Collections.Generic.List<Button>();
        readonly Carousel scroll, tabScroll;
        /// <summary>The open tab, kept while the game runs.</summary>
        static int tab;

        public SettingsPanel(GameRunner runner, Toasts toasts) : base("panel", "settings-panel")
        {
            this.runner = runner;
            this.toasts = toasts;

            VisualElement headRight, headCol;
            Root.Add(Banner.Head(Art.Sprite(Art.Skill("settings"), 0, "Settings"), "Settings", out headRight, out headCol));
            headCol.Add(Ui.Text("Tap a setting to see what it does.", "dim", "small"));

            // One line of tabs on a gold rule (sideways scroll if it doesn't fit); a tab opens its group's page.
            var tabRow = Ui.Div("set-tabs");
            tabScroll = new Carousel("set-tab-scroll");
            tabScroll.SetHorizontal(true);
            tabRow.Add(tabScroll);
            Root.Add(tabRow);
            scroll = new Carousel("panel-scroll", "set-scroll");
            Root.Add(scroll);

            var general = Section(scroll, "General");
            Switch(general, "Full numbers", "Show 12,345,678 instead of 12.3M.", () => Settings.FullNumbers, v => Settings.FullNumbers = v);
            if (Device.IsPhone)
                Switch(general, "Portrait mode", "Let the game turn upright when you rotate your phone. Off: it stays in landscape.", () => Settings.AllowPortrait, v => Settings.AllowPortrait = v);
            Switch(general, "Confirm \"Sell all\"", "Click \"Sell all unlocked\" twice to sell everything that isn't locked.", () => Settings.ConfirmSellAll, v => Settings.ConfirmSellAll = v);
            // Only while this profile's tutorial runs (Refresh). Skipping opens every page in the sidebar.
            skipTutorial = Link(general, "Skip tutorial", "First Day", SkipTutorial);
            // Hidden while First Day runs (Refresh): Hale's guide does the showing then.
            uiTour = Link(general, "UI tour", "take it again", () => { if (TakeTour != null) TakeTour(); });
            if (Feedback.Available)
                Switch(general, "Feedback button", "A speech-bubble button next to Settings: write a note and send it to the developer with a screenshot of the page.",
                    () => Settings.ShowFeedback, v => Settings.ShowFeedback = v);

            var popups = Section(scroll, "Pop-ups");
            Switch(popups, "Tips", "A short tip the first time something new turns up (proficiency, pets, quests...). Each shows once.", () => Settings.Tips, v => Settings.Tips = v);
            Switch(popups, "Level-up toasts", "A toast for each new skill level.", () => Settings.LevelToasts, v => Settings.LevelToasts = v);
            Switch(popups, "Queue toasts", "A toast when the queue moves to the next step.", () => Settings.QueueToasts, v => Settings.QueueToasts = v);
            var items = Switch(popups, "Item pop-ups", "Small +N pop-ups for items you gain. In landscape they sit in the Gains tray under the sidebar: unlock it to move it.",
                () => Settings.LootPopups, v => Settings.LootPopups = v);
            CornerPicker(items);
            Switch(popups, "Xp pop-ups", "\"+7 xp\" rising over a skill's scene on each action.", () => Settings.XpPopups, v => Settings.XpPopups = v);
            Switch(popups, "See-through pop-ups", "Pop-ups are faded and clicks pass through them. Off: click or swipe one to dismiss it.",
                () => Settings.SeeThroughPopups, v => Settings.SeeThroughPopups = v);

            var effects = Section(scroll, "Effects");
            Switch(effects, "Screen shake", "Critical hits shake the fight and freeze it for a moment.", () => Settings.ScreenShake, v => Settings.ScreenShake = v);
            Switch(effects, "Rare-find moments", "Pets and wish orbs get a full-screen fanfare. Off: a toast.", () => Settings.RareMoments, v => Settings.RareMoments = v);
            Switch(effects, "Scene particles", "Wood chips, sparks, droplets and dust in skill scenes.", () => Settings.SceneParticles, v => Settings.SceneParticles = v);
            Switch(effects, "Level tiers", "Skill pages turn bronze at level 40 and gold at 80. Off: always plain.", () => Settings.LevelTiers, v => Settings.LevelTiers = v);
            Switch(effects, "Skill backdrops", "A themed scene behind each skill's list (a forest, a forge...) and the picked area's behind the Combat page. Off: a plain background. A background you bought (Appearance) shows on every page instead of them; put on Plain stone to bring them back.",
                () => Settings.SkillBackdrops, v => Settings.SkillBackdrops = v);
            Switch(effects, "Living light backdrops", "Woodcutting's forest and every tree's, Foraging's tent and every plant's place, Fishing's open water and every spot's water, Mining's tunnel, the fletcher's workshop, the arcanist's sanctum, every one of Sailing's harbours and seas, Construction's building site (built up as you level), your patron's temple, Smithing's lava works, the herbalist's cellar (its brew swirling with magic while you brew), Thieving's alley and every job's place, every combat area (behind the fight, lighting you and your foe, and behind the Combat page), the pantry, the crafting workshop, Inscription's library, the farm, the barn, the Daily tasks page's guild hall, the guild hall behind your quests, the Bank's vault, the Shop's general store, the Reaper's Hall and the Trading Post's market come alive, lit by their own light through the day: light and fog, wind in the trees and grass, sun rays and bubbles under the water, flickering lanterns, drifting dust and fireflies. Off: the still scenes (Daily tasks, Quests, Bank, Shop, Reaper's Hall and Trading Post: a plain page).",
                () => Settings.LivingBackdrops, v => Settings.LivingBackdrops = v);
            Choice(effects, "Day and night", "Woodcutting, Foraging, Fishing, Farming, Sailing and the Trading Post follow the time of day: dawn, a sunny day, dusk, then stars and fireflies. Husbandry, Cooking, Crafting, Inscription, the guild hall, the Bank and the Shop light their windows and lamps to match. Real clock: your device's time. Game cycle: a day every 24 minutes. Off: always as drawn.",
                Settings.DayNightModes, () => Settings.DayNight, v => Settings.DayNight = v);

            var sound = Section(scroll, "Sound");
            Switch(sound, "Mute", "Silence everything. The volumes below are kept for when you turn it back on.", () => Settings.Muted, v => Settings.Muted = v);
            Volume(sound, "Master", () => Settings.MasterVolume, v => Settings.MasterVolume = v);
            Volume(sound, "Music", () => Settings.MusicVolume, v => Settings.MusicVolume = v);
            Volume(sound, "Effects", () => Settings.SfxVolume, v => Settings.SfxVolume = v);

            var notify = Section(scroll, "Notifications");
            foreach (var kind in NotifyPrefs.All)
            {
                var k = kind;
                Switch(notify, NotifyPrefs.Label(k), NotifyPrefs.Hint(k), () => runner.Game != null && runner.Game.State.Notify.On(k), v => SetNotify(k, v));
            }
            notify.Add(Ui.Text(Notifier.Supported
                ? "For this profile only. Your phone sends them while the game is closed; if none arrive, allow Lemrov's notifications in your phone's settings."
                : "For this profile only. Sent on phones and tablets while the game is closed.", "set-hint-text", "set-notify-note"));

            var data = Section(scroll, "Data");
            Link(data, "Save to a file", "backups folder", Download);
            Link(data, "Copy save code", "", Export);

            var restore = Fold(data, "Restore a backup", "", out restoreMeta);
            restore.Add(Ui.Text("Automatic copies of this profile: the last few hours, one a day for a week, and the save before each update or restore. Restoring keeps what you have now as a backup too.", "set-hint-text"));
            restoreList = Ui.Div("restore-list");
            restore.Add(restoreList);

            var import = Fold(data, "Import a save", "adds a profile");
            import.Add(Ui.Text("Paste a save code. It's added as a new profile: it never overwrites one.", "set-hint-text"));
            var importRow = Ui.Div("row", "set-actions");
            importField = new TextField { value = "" };
            importField.AddToClassList("settings-import");
            importRow.Add(importField);
            importRow.Add(Ui.Btn("Paste", Paste, "btn-ghost", "btn-small"));
            importRow.Add(Ui.Btn("Import", Import, "btn-secondary", "btn-small"));
            import.Add(importRow);
            importMsg = Ui.Text("", "small", "settings-msg");
            import.Add(importMsg);

            var errors = Fold(data, "Error log", "", out errorMeta);
            errors.Add(Ui.Text("Errors the game ran into on this device. If something breaks, copy the log and send it to us.", "set-hint-text"));
            errorSummary = Ui.Text("", "small", "settings-msg");
            errors.Add(errorSummary);
            errorList = Ui.Div("error-log-list");
            errors.Add(errorList);
            var errorRow = Ui.Div("row", "set-actions");
            errorRow.Add(Ui.Btn("Copy error log", CopyErrors, "btn-primary", "btn-small"));
            errorRow.Add(Ui.Btn("Clear", () => { ErrorLog.Clear(); toasts.Show("Error log cleared", "toast-info"); }, "btn-ghost", "btn-small"));
            errors.Add(errorRow);

            var reset = Link(data, "Reset settings", "", () => { Settings.ResetAll(); refreshAll(); toasts.Show("Settings reset", "toast-info"); });
            reset.AddToClassList("set-danger");
            reset.Insert(0, Ui.Div("set-danger-diamond")); // destructive: a small red diamond

            var foot = Ui.Div("set-foot");
            foot.Add(Ui.Div("set-foot-diamond"));
            foot.Add(Ui.Text("Shared by every profile on this device", "set-foot-text"));
            foot.Add(Ui.Div("set-foot-diamond"));
            scroll.Add(foot);
            // No line above a card's first row (child 0 is the banner card's inner frame).
            foreach (var c in cards) if (c.childCount > 1) c[1].AddToClassList("set-first");
            SetTab(tab);
        }

        void SetTab(int t)
        {
            tab = t < 0 || t >= pages.Count ? 0 : t;
            for (int i = 0; i < pages.Count; i++)
            {
                Ui.Show(pages[i], i == tab);
                tabs[i].EnableInClassList("selected", i == tab);
            }
            scroll.ScrollToStart();
        }

        public override void OnShow() { refreshAll(); Ui.SetText(importMsg, ""); errorVersion = -1; confirmRestore = null; BuildRestoreList(); Refresh(); }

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

        /// <summary>Skip the rest of the tutorial: a second click within a few seconds confirms.</summary>
        void SkipTutorial()
        {
            var g = runner.Game;
            if (g == null || !Tutorial.Active(g.State)) return;
            if (Time.unscaledTime - skipAsked > 4f)
            {
                skipAsked = Time.unscaledTime;
                toasts.Show("Click Skip tutorial again to skip it. Everything opens; its rewards are lost.", "toast-info");
                return;
            }
            g.SkipTutorial();
            toasts.Show("Tutorial skipped: everything is open in the sidebar", "toast-info");
        }

        public override void Refresh()
        {
            Ui.Show(skipTutorial, runner.Game != null && Tutorial.Active(runner.Game.State));
            Ui.Show(uiTour, runner.Game != null && !Tutorial.Active(runner.Game.State) && TakeTour != null);
            if (ErrorLog.Version == errorVersion) return;
            errorVersion = ErrorLog.Version;
            var list = ErrorLog.Snapshot();
            Ui.SetText(errorMeta, list.Count == 0 ? "none" : Format.Whole(list.Count));
            errorMeta.EnableInClassList("danger-text", list.Count > 0);
            Ui.SetText(errorSummary, list.Count == 0 ? "No errors recorded."
                : list.Count == 1 ? "1 error recorded." : list.Count + " errors recorded" + (list.Count > ErrorRowsShown ? " (newest " + ErrorRowsShown + " shown)." : "."));
            errorSummary.EnableInClassList("danger-text", list.Count > 0);
            errorList.Clear();
            for (int i = 0; i < list.Count && i < ErrorRowsShown; i++)
            {
                var e = list[i];
                var row = Ui.Div("error-log-row");
                string when = e.Time.ToString(e.Time.Date == DateTime.Today ? "HH:mm:ss" : "MMM d HH:mm");
                row.Add(Ui.Text(when + "  " + e.Type + (e.Count > 1 ? "  x" + e.Count : ""), "dim", "small", "error-log-head"));
                string first = e.Message.Split('\n')[0];
                if (first.Length > 160) first = first.Substring(0, 160) + "…";
                row.Add(Ui.Text(first, "small", "error-log-msg"));
                errorList.Add(row);
            }
        }

        void CopyErrors()
        {
            GUIUtility.systemCopyBuffer = ErrorLog.Report();
            toasts.Show(ErrorLog.Count == 0 ? "Copied (no errors recorded)" : "Error log copied to the clipboard", "toast-info");
        }

        /// <summary>A tab and its page: a banner card holding the group's rows. Returns the card.</summary>
        VisualElement Section(VisualElement parent, string title)
        {
            int index = pages.Count;
            var b = Ui.Btn(title, () => SetTab(index), "tab", "set-tab");
            tabScroll.Add(b);
            tabs.Add(b);
            var page = Ui.Div("set-page");
            var card = Banner.Card("set-card");
            page.Add(card);
            parent.Add(page);
            pages.Add(page);
            cards.Add(card);
            return card;
        }

        /// <summary>An On/Off switch (square track, a diamond knob) that follows <paramref name="get"/>.</summary>
        VisualElement Toggle(Func<bool> get)
        {
            var pill = Ui.Div("switch");
            pill.Add(Ui.Div("switch-knob"));
            Action show = () => pill.EnableInClassList("on", get());
            refreshAll += show;
            show();
            return pill;
        }

        /// <summary>One line: a label and a pill. Tapping toggles it and opens its explanation underneath.
        /// Returns the item, so extra controls can go under it.</summary>
        VisualElement Switch(VisualElement card, string label, string hint, Func<bool> get, Action<bool> set)
        {
            var item = Ui.Div("set-item");
            var row = Ui.Div("set-row");
            row.Add(Ui.Text(label, "set-label"));
            row.Add(Toggle(get));
            item.Add(row);
            item.Add(Ui.Text(hint, "set-hint-text", "set-hint"));
            Ui.OnClick(row, e => { set(!get()); OpenHint(item); refreshAll(); }); // the whole row toggles (easy to tap)
            card.Add(item);
            return item;
        }

        /// <summary>One line: a label and a pick-one-of-N (<see cref="Banner.Seg"/>). Tapping the label opens its explanation.</summary>
        VisualElement Choice(VisualElement card, string label, string hint, string[] options, Func<int> get, Action<int> set)
        {
            var item = Ui.Div("set-item");
            var row = Ui.Div("set-row");
            row.Add(Ui.Text(label, "set-label"));
            var seg = Banner.Seg("set-seg");
            var btns = new Button[options.Length];
            for (int i = 0; i < options.Length; i++)
            {
                int n = i;
                btns[i] = Ui.Btn(options[i], () => { set(n); OpenHint(item); refreshAll(); }, "seg-btn");
                seg.Add(btns[i]);
            }
            row.Add(seg);
            Action show = () => { for (int i = 0; i < btns.Length; i++) btns[i].EnableInClassList("selected", i == get()); };
            refreshAll += show;
            show();
            item.Add(row);
            item.Add(Ui.Text(hint, "set-hint-text", "set-hint"));
            Ui.OnClick(row, e => OpenHint(item));
            card.Add(item);
            return item;
        }

        void OpenHint(VisualElement item)
        {
            if (openHint != null && openHint != item) openHint.RemoveFromClassList("hint-open");
            openHint = item;
            item.AddToClassList("hint-open");
        }

        /// <summary>The portrait item pop-up corner: a little phone with a button in each corner. Shown while item
        /// pop-ups are on.</summary>
        void CornerPicker(VisualElement item)
        {
            var sub = Ui.Div("set-sub");
            var name = Ui.Text("", "set-sub-label");
            sub.Add(name);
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
            sub.Add(phone);
            item.Add(sub);
            Action show = () =>
            {
                int v = Settings.GainPopupCorner;
                for (int i = 0; i < btns.Length; i++) btns[i].EnableInClassList("on", i == v);
                Ui.SetText(name, "Position in portrait: " + Settings.GainPopupCorners[v]);
                Ui.Show(sub, Settings.LootPopups);
            };
            refreshAll += show;
            show();
        }

        /// <summary>A row that does something when tapped: label, dim note, chevron.</summary>
        VisualElement Link(VisualElement card, string label, string meta, Action onClick)
        {
            Label m;
            var row = LinkRow(label, meta, out m);
            Ui.OnClick(row, e => onClick());
            card.Add(row);
            return row;
        }

        static VisualElement LinkRow(string label, string meta, out Label metaLabel)
        {
            var row = Ui.Div("set-row", "set-link");
            row.Add(Ui.Text(label, "set-label"));
            metaLabel = Ui.Text(meta, "set-meta");
            row.Add(metaLabel);
            row.Add(Ui.Div("set-chevron"));
            return row;
        }

        VisualElement Fold(VisualElement card, string label, string meta) { Label m; return Fold(card, label, meta, out m); }

        /// <summary>A link row that opens a body underneath (tap again to close). Returns the body.</summary>
        VisualElement Fold(VisualElement card, string label, string meta, out Label metaLabel)
        {
            var item = Ui.Div("set-item", "set-fold");
            var row = LinkRow(label, meta, out metaLabel);
            var body = Ui.Div("set-body");
            Ui.OnClick(row, e => FoldMotion.Set(item, body, !item.ClassListContains("open")));
            item.Add(row);
            item.Add(body);
            card.Add(item);
            return body;
        }

        /// <summary>A row of 10 clickable bars (click the first lit bar again to go to 0).</summary>
        void Volume(VisualElement card, string label, Func<float> get, Action<float> set)
        {
            var row = Ui.Div("set-row", "set-vol");
            row.Add(Ui.Text(label, "set-label", "set-vol-label"));
            var bars = Ui.Div("row", "volume");
            var pct = Ui.Text("", "dim", "small", "volume-pct");
            var segs = new VisualElement[Segments];
            Action show = () =>
            {
                int lit = (int)Math.Round(get() * Segments);
                for (int i = 0; i < Segments; i++) segs[i].EnableInClassList("lit", i < lit);
                bars.EnableInClassList("muted", Settings.Muted);
                Ui.SetText(pct, (lit * 10) + "%");
            };
            for (int i = 0; i < Segments; i++)
            {
                int n = i + 1;
                var seg = Ui.Div("volume-seg");
                seg.AddToClassList("volume-seg-" + i);
                Ui.OnClick(seg, e =>
                {
                    int lit = (int)Math.Round(get() * Segments);
                    set(n == 1 && lit == 1 ? 0f : n / (float)Segments);
                    show();
                });
                segs[i] = seg;
                bars.Add(seg);
            }
            row.Add(bars);
            row.Add(pct);
            refreshAll += show;
            show();
            card.Add(row);
        }

        void Export()
        {
            var code = runner.ExportCode();
            if (code == null) return;
            SaveFiles.CopyText(code);
            toasts.Show("Save code copied. Paste it somewhere safe (a note, an email to yourself).", "toast-info");
        }

        void Download()
        {
            var code = runner.ExportCode();
            if (code == null) return;
            try
            {
                var path = SaveFiles.Write(runner.ExportFileName(), code);
                toasts.Show("Save file written to " + path + ". Copy it somewhere safe.", "toast-info", null, null, 10f);
            }
            catch (Exception e) { toasts.Show("Couldn't write the save file: " + e.Message, "toast-danger"); }
        }

        void Paste() { SetPasted(SaveFiles.ReadClipboard()); }

        void SetPasted(string text)
        {
            pastedCode = (text ?? "").Trim();
            pastedPreview = pastedCode.Length <= 40 ? pastedCode
                : pastedCode.Substring(0, 24) + "… (" + Format.Whole(pastedCode.Length) + " characters)";
            importField.value = pastedPreview;
            Ui.SetText(importMsg, "");
        }

        void BuildRestoreList()
        {
            restoreList.Clear();
            if (runner.Game == null) return;
            var now = DateTime.UtcNow;
            var snaps = runner.Profiles.Snapshots(runner.Game.State.ProfileId);
            Ui.SetText(restoreMeta, snaps.Count == 0 ? "none yet" : Format.Whole(snaps.Count));
            if (snaps.Count == 0) { restoreList.Add(Ui.Text("The first one is made a moment after you play.", "small", "dim")); return; }
            foreach (var snap in snaps)
            {
                var st = runner.Profiles.PeekSnapshot(snap);
                var row = Ui.Div("row", "restore-row");
                row.EnableInClassList("confirming", confirmRestore == snap.Key);
                string tag = snap.Tag == ProfileManager.SnapUpdate ? " · before an update" : snap.Tag == ProfileManager.SnapRestore ? " · before a restore" : "";
                string when = snap.TimeUtc.ToLocalTime().ToString("MMM d, HH:mm") + " (" + Format.Ago(snap.TimeUtc, now) + ")" + tag;
                string what = st == null ? "Can't be read" : "Total level " + Format.Whole(st.TotalLevel(runner.Content)) + " · " + Format.Duration(st.PlayTimeSeconds) + " played";
                var text = Ui.Div("restore-text");
                text.Add(Ui.Text(when, "small"));
                text.Add(Ui.Text(what, "small", "dim"));
                row.Add(text);
                if (st != null)
                {
                    var key = snap.Key;
                    bool confirming = confirmRestore == key;
                    row.Add(Ui.Btn(confirming ? "Sure?" : "Restore", () => Restore(key), confirming ? "btn-danger" : "btn-secondary", "btn-small"));
                }
                restoreList.Add(row);
            }
        }

        void Restore(string key)
        {
            if (confirmRestore != key) { confirmRestore = key; restoreAsked = Time.unscaledTime; BuildRestoreList(); return; }
            if (Ui.TooSoon(restoreAsked)) return; // a double-click mustn't answer its own "Sure?"
            confirmRestore = null;
            try
            {
                runner.RestoreSnapshot(key);
                toasts.Show("Backup restored. What you had before is kept as a backup too.", "toast-info");
            }
            catch (InvalidOperationException e) { toasts.Show(e.Message, "toast-danger"); }
        }

        void Import()
        {
            // Use the pasted code unless the box was edited since (then a code typed or pasted by hand).
            string code = pastedCode != null && importField.value == pastedPreview ? pastedCode : importField.value;
            try
            {
                var state = runner.ImportCode(code);
                importField.value = "";
                pastedCode = pastedPreview = null;
                Ui.SetText(importMsg, "Imported as \"" + state.ProfileName + "\". Opening it...");
                importMsg.EnableInClassList("danger-text", false);
                var id = state.ProfileId;
                var from = runner.Game;
                UiRoot.After(0.6f, () =>
                {
                    if (runner.Game != from) return; // the player went somewhere else meanwhile
                    try { runner.LoadProfile(id); }
                    catch (InvalidOperationException e)
                    {
                        Ui.SetText(importMsg, e.Message);
                        importMsg.EnableInClassList("danger-text", true);
                    }
                });
            }
            catch (InvalidOperationException e)
            {
                Ui.SetText(importMsg, e.Message);
                importMsg.EnableInClassList("danger-text", true);
            }
        }
    }
}
