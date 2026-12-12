using System;
using UnityEngine;
using UnityEngine.UIElements;
using Rovlem.Save;
using Rovlem.Util;

namespace Rovlem.Unity.UI
{
    /// <summary>
    /// Settings: number format, sound (master / music / effects + mute), confirmation prompts, which toasts
    /// show, save export/import, and the error log (copyable for bug reports). Everything except the save lives in <see cref="Settings"/> (PlayerPrefs),
    /// so it's shared by every profile. Export copies a one-line code to the clipboard; import adds it as a
    /// new profile and opens it.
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
        readonly Label errorSummary;
        readonly VisualElement errorList;
        int errorVersion = -1;
        const int ErrorRowsShown = 5;

        public SettingsPanel(GameRunner runner, Toasts toasts) : base("panel", "settings-panel")
        {
            this.runner = runner;
            this.toasts = toasts;

            Root.Add(Ui.Header(Art.Badge(Art.Skill("settings"), "Settings", "tone-gold"), "Settings", "Shared by every profile on this device."));

            var scroll = new Carousel("panel-scroll");
            Root.Add(scroll);

            var display = Card(scroll, "Display");
            Switch(display, "Full numbers", "Show 12,345,678 instead of 12.3M.", () => Settings.FullNumbers, v => Settings.FullNumbers = v);
            Switch(display, "Level-up toasts", "Pop-ups for new skill levels.", () => Settings.LevelToasts, v => Settings.LevelToasts = v);
            Switch(display, "Queue toasts", "Pop-ups when the queue moves to the next step.", () => Settings.QueueToasts, v => Settings.QueueToasts = v);
            Switch(display, "See-through pop-ups", "Pop-ups are faded and clicks pass through them. Off: click or swipe one to dismiss it.",
                () => Settings.SeeThroughPopups, v => Settings.SeeThroughPopups = v);
            if (Device.IsPhone)
                Switch(display, "Lock to portrait", "Keep the game upright. Turn off to let it turn with your phone.", () => Settings.LockPortrait, v => Settings.LockPortrait = v);
            Switch(display, "Item pop-ups", "Small +N pop-ups in the corner for items you gain.", () => Settings.LootPopups, v => Settings.LootPopups = v);
            Switch(display, "Xp pop-ups", "\"+7 xp\" rising over a skill's scene on each action.", () => Settings.XpPopups, v => Settings.XpPopups = v);
            Switch(display, "Screen shake", "Critical hits shake the fight and freeze it for a moment.", () => Settings.ScreenShake, v => Settings.ScreenShake = v);
            Switch(display, "Rare-find moments", "Pets and wish orbs stop the screen with a fanfare. Off: a toast.", () => Settings.RareMoments, v => Settings.RareMoments = v);
            Switch(display, "Scene particles", "Wood chips, sparks, droplets and dust in skill scenes.", () => Settings.SceneParticles, v => Settings.SceneParticles = v);
            Choice(display, "Item pop-up position (portrait)", "Where the item pop-ups appear in portrait. Right side: under the Buy card in the shop. In landscape they sit in the Gains tray under the sidebar: unlock it to move it anywhere.", Settings.GainPopupCorners,
                () => Settings.GainPopupCorner, v => Settings.GainPopupCorner = v);

            var sound = Card(scroll, "Sound");
            Switch(sound, "Mute everything", "Silences music and effects.", () => Settings.Muted, v => Settings.Muted = v);
            Volume(sound, "Master", () => Settings.MasterVolume, v => Settings.MasterVolume = v);
            Volume(sound, "Music", () => Settings.MusicVolume, v => Settings.MusicVolume = v);
            Volume(sound, "Effects", () => Settings.SfxVolume, v => Settings.SfxVolume = v);

            var prompts = Card(scroll, "Confirmations");
            Switch(prompts, "Ask before \"Sell all unlocked\"", "Click twice to sell everything that isn't locked.", () => Settings.ConfirmSellAll, v => Settings.ConfirmSellAll = v);

            var save = Card(scroll, "Save");
            save.Add(Ui.Text("Export copies this profile as one line of text (compressed). Keep it somewhere safe or move it to another device.", "dim", "small", "settings-help"));
            var exportRow = Ui.Div("row", "settings-row");
            exportRow.Add(Ui.Btn("Copy save code", Export, "btn-primary", "btn-small"));
            save.Add(exportRow);
            save.Add(Ui.Text("Import adds a pasted code as a new profile (it never overwrites one).", "dim", "small", "settings-help"));
            var importRow = Ui.Div("row", "settings-row");
            importField = new TextField { value = "" };
            importField.AddToClassList("settings-import");
            importRow.Add(importField);
            importRow.Add(Ui.Btn("Paste", Paste, "btn-ghost", "btn-small"));
            importRow.Add(Ui.Btn("Import", Import, "btn-secondary", "btn-small"));
            save.Add(importRow);
            importMsg = Ui.Text("", "small", "settings-msg");
            save.Add(importMsg);

            var errors = Card(scroll, "Error log");
            errors.Add(Ui.Text("Errors the game ran into on this device. If something breaks, copy the log and send it to us.", "dim", "small", "settings-help"));
            errorSummary = Ui.Text("", "small", "settings-msg");
            errors.Add(errorSummary);
            errorList = Ui.Div("error-log-list");
            errors.Add(errorList);
            var errorRow = Ui.Div("row", "settings-row");
            errorRow.Add(Ui.Btn("Copy error log", CopyErrors, "btn-primary", "btn-small"));
            errorRow.Add(Ui.Btn("Clear", () => { ErrorLog.Clear(); toasts.Show("Error log cleared", "toast-info"); }, "btn-ghost", "btn-small"));
            errors.Add(errorRow);

            var reset = Ui.Div("row", "settings-row");
            reset.Add(Ui.Btn("Reset settings to default", () => { Settings.ResetAll(); refreshAll(); toasts.Show("Settings reset", "toast-info"); }, "btn-ghost", "btn-small"));
            scroll.Add(reset);
        }

        public override void OnShow() { refreshAll(); Ui.SetText(importMsg, ""); errorVersion = -1; Refresh(); }

        public override void Refresh()
        {
            if (ErrorLog.Version == errorVersion) return;
            errorVersion = ErrorLog.Version;
            var list = ErrorLog.Snapshot();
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

        static VisualElement Card(VisualElement parent, string title)
        {
            var card = Ui.Div("card", "settings-card");
            card.Add(Ui.Text(title.ToUpperInvariant(), "modal-section"));
            parent.Add(card);
            return card;
        }

        /// <summary>A row with a label, a hint and an On/Off pill.</summary>
        void Switch(VisualElement card, string label, string hint, Func<bool> get, Action<bool> set)
        {
            var row = Ui.Div("row", "settings-row");
            var col = Ui.Div("header-col");
            col.Add(Ui.Text(label, "settings-label"));
            col.Add(Ui.Text(hint, "dim", "small"));
            row.Add(col);
            var pill = Ui.Div("switch");
            var knob = Ui.Div("switch-knob");
            pill.Add(knob);
            var state = Ui.Text("", "switch-text");
            row.Add(state);
            row.Add(pill);
            Action show = () =>
            {
                bool on = get();
                pill.EnableInClassList("on", on);
                Ui.SetText(state, on ? "On" : "Off");
            };
            row.RegisterCallback<ClickEvent>(e => { set(!get()); refreshAll(); }); // the whole row toggles (easy to tap)
            refreshAll += show;
            show();
            card.Add(row);
        }

        /// <summary>A row with a label, a hint and one button per option; the chosen one is lit.</summary>
        void Choice(VisualElement card, string label, string hint, string[] options, Func<int> get, Action<int> set)
        {
            var row = Ui.Div("row", "settings-row", "settings-row-choice");
            var col = Ui.Div("header-col");
            col.Add(Ui.Text(label, "settings-label"));
            col.Add(Ui.Text(hint, "dim", "small"));
            row.Add(col);
            var group = Ui.Div("settings-choice");
            var btns = new Button[options.Length];
            for (int i = 0; i < options.Length; i++)
            {
                int n = i;
                btns[i] = Ui.Btn(options[i], () => { set(n); refreshAll(); }, "btn-ghost", "btn-small", "settings-choice-btn");
                group.Add(btns[i]);
            }
            row.Add(group);
            Action show = () => { int v = get(); for (int i = 0; i < btns.Length; i++) btns[i].EnableInClassList("selected", i == v); };
            refreshAll += show;
            show();
            card.Add(row);
        }

        /// <summary>A row of 10 clickable bars (click the first lit bar again to go to 0).</summary>
        void Volume(VisualElement card, string label, Func<float> get, Action<float> set)
        {
            var row = Ui.Div("row", "settings-row");
            row.Add(Ui.Text(label, "settings-label", "settings-vol-label"));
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
                seg.RegisterCallback<ClickEvent>(e =>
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
            if (runner.Game == null) return;
            runner.Save();
            GUIUtility.systemCopyBuffer = ProfileManager.Export(runner.Game.State);
            toasts.Show("Save code copied to the clipboard", "toast-info");
        }

        void Paste()
        {
            pastedCode = (GUIUtility.systemCopyBuffer ?? "").Trim();
            pastedPreview = pastedCode.Length <= 40 ? pastedCode
                : pastedCode.Substring(0, 24) + "… (" + Format.Whole(pastedCode.Length) + " characters)";
            importField.value = pastedPreview;
            Ui.SetText(importMsg, "");
        }

        void Import()
        {
            // Use the pasted code unless the box was edited since (then a code typed or pasted by hand).
            string code = pastedCode != null && importField.value == pastedPreview ? pastedCode : importField.value;
            try
            {
                var state = runner.Profiles.Import(code);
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
