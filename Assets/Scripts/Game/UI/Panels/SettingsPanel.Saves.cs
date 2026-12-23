using System;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Save;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The Saves page (back up, restore an automatic copy, import) and Help's error log. A save goes out as a file or a
    /// one-line code (<see cref="SaveFiles"/>); either comes back as a new profile, never over an existing one. The title
    /// screen only has Import: the rest is about the open profile.
    /// </summary>
    public sealed partial class SettingsPanel
    {
        /// <summary>The title screen: a save was imported (its profile id). In a profile, the new one opens instead.</summary>
        public Action<string> Imported;

        /// <summary>Backups listed before "Show older".</summary>
        const int BackupsShown = 3;
        VisualElement restoreList;
        bool allBackups;

        Label exportNote, codeNote, importMsg;
        Button pasteBtn;
        string pastedCode;

        const int ErrorRowsShown = 5;
        Label errorNote;
        VisualElement errorList;
        int errorVersion = -1;

        void BuildSaves(VisualElement page)
        {
            if (!title)
            {
                var backUp = Group(page, "Back up", "this profile");
                Row(backUp, SaveFiles.Shares ? "Share save file" : "Save to a file", "", out exportNote,
                    Ui.Btn(SaveFiles.Shares ? "Share" : "Save", SaveFile, "btn-primary", "btn-small"));
                Row(backUp, "Copy save code", "Paste it somewhere safe", Ui.Btn("Copy", CopyCode, "btn-small"));
                Follow(() => Ui.SetText(exportNote, "Last copy: " + runner.LastExport));

                restoreList = Ui.Div("restore-list");
                restoreList.userData = "backups"; // found as one row
                Group(page, "Restore", "this profile  ·  automatic copies").Add(restoreList);
            }

            var import = Group(page, "Import", "adds a new profile, never overwrites");
            if (SaveFiles.CanOpen)
                Row(import, "From a file", null, Ui.Btn("Choose file", ChooseFile, "btn-secondary", "btn-small"));
            pasteBtn = Ui.Btn("Paste", PasteOrImport, "btn-secondary", "btn-small");
            Row(import, "From a save code", "", out codeNote, pasteBtn);
            importMsg = Ui.Text("", "set-note", "set-msg");
            import.Add(importMsg);
            ResetImport();
        }

        // ---------------- Back up ----------------

        void CopyCode()
        {
            var code = runner.ExportCode();
            if (code == null) return;
            SaveFiles.CopyText(code);
            runner.MarkExported(runner.Game);
            refreshAll();
            toasts.Show("Save code copied. Paste it somewhere safe (a note, an email to yourself).", "toast-info");
        }

        /// <summary>Desktop: into the backups folder, which opens. Phones: through the system, so the copy outlives the app.</summary>
        void SaveFile()
        {
            var game = runner.Game;
            var code = runner.ExportCode();
            if (code == null) return;
            SaveFiles.Save(runner.ExportFileName(), code, (outcome, what) =>
            {
                if (outcome == SaveFiles.Outcome.Cancelled) return;
                if (outcome == SaveFiles.Outcome.Failed) { toasts.Show("Couldn't save the file: " + what, "toast-danger"); return; }
                runner.MarkExported(game);
                refreshAll();
                if (what != null) toasts.Show("Save file written to " + what + ". Copy it somewhere safe.", "toast-info", null, null, 10f);
                else toasts.Show("Save file copied out of the game", "toast-info");
            });
        }

        // ---------------- Restore ----------------

        void BuildRestoreList()
        {
            if (restoreList == null) return;
            restoreList.Clear();
            if (runner.Game == null) return;
            var now = DateTime.UtcNow;
            var snaps = runner.Profiles.Snapshots(runner.Game.State.ProfileId);
            if (snaps.Count == 0)
            {
                Row(restoreList, "No copies yet", "The first one is made a moment after you play");
                return;
            }
            int shown = allBackups ? snaps.Count : Math.Min(BackupsShown, snaps.Count);
            for (int i = 0; i < shown; i++)
            {
                var snap = snaps[i];
                var st = runner.Profiles.PeekSnapshot(snap);
                string tag = snap.Tag == ProfileManager.SnapUpdate ? "  ·  before an update" : snap.Tag == ProfileManager.SnapRestore ? "  ·  before a restore" : "";
                string when = snap.TimeUtc.ToLocalTime().ToString("MMM d, HH:mm") + " (" + Format.Ago(snap.TimeUtc, now) + ")" + tag;
                if (st == null) { Row(restoreList, when, "Can't be read"); continue; }
                var key = snap.Key;
                Row(restoreList, when, "Total level " + Format.Whole(st.TotalLevel(runner.Content)) + "  ·  " + Format.Duration(st.PlayTimeSeconds) + " played",
                    Sure("Restore", "btn-secondary", () => Restore(key)));
            }
            if (shown == snaps.Count) return;
            var more = Row(restoreList, "Show " + (snaps.Count - shown) + " older", null, Ui.Div("set-chevron"));
            more.AddToClassList("set-more");
            Ui.OnClick(more, e => { allBackups = true; BuildRestoreList(); });
        }

        void Restore(string key)
        {
            try
            {
                runner.RestoreSnapshot(key);
                toasts.Show("Backup restored. What you had before is kept as a backup too.", "toast-info");
            }
            catch (InvalidOperationException e) { toasts.Show(e.Message, "toast-danger"); }
        }

        // ---------------- Import ----------------

        /// <summary>The first press takes the clipboard, the second imports it.</summary>
        void PasteOrImport()
        {
            if (pastedCode != null) { Import(pastedCode); return; }
            var code = SaveFiles.ReadClipboard().Trim();
            if (code.Length == 0) { Say("Nothing to paste. Copy a save code first.", true); return; }
            pastedCode = code;
            Say("", false);
            Ui.SetText(codeNote, Format.Whole(code.Length) + " characters pasted");
            Ui.SetText(pasteBtn, "Import");
        }

        void ResetImport()
        {
            pastedCode = null;
            Ui.SetText(codeNote, "Copy the code, then press Paste");
            Ui.SetText(pasteBtn, "Paste");
            Say("", false);
        }

        void ChooseFile()
        {
            SaveFiles.Open((outcome, text) =>
            {
                if (outcome == SaveFiles.Outcome.Cancelled) return;
                if (outcome == SaveFiles.Outcome.Failed) Say(text, true);
                else Import(text);
            });
        }

        void Say(string text, bool bad)
        {
            Ui.SetText(importMsg, text);
            Ui.Show(importMsg, text.Length > 0);
            importMsg.EnableInClassList("danger-text", bad);
        }

        void Import(string code)
        {
            GameState state;
            try { state = runner.ImportCode(code); }
            catch (Exception e) // not a save, no free slot, or the disk is full
            {
                ResetImport();
                Say(e.Message, true);
                return;
            }
            ResetImport();
            if (title)
            {
                if (Imported != null) Imported(state.ProfileId);
                return;
            }
            Say("Imported as \"" + state.ProfileName + "\". Opening it...", false);
            var id = state.ProfileId;
            var from = runner.Game;
            UiRoot.After(0.6f, () =>
            {
                if (runner.Game != from) return; // the player went somewhere else meanwhile
                try { runner.LoadProfile(id); }
                catch (InvalidOperationException e) { Say(e.Message, true); }
            });
        }

        // ---------------- Error log ----------------

        void BuildErrorLog(VisualElement card)
        {
            var item = Ui.Div("set-fold");
            item.userData = "Error log bugs crash";
            var body = Ui.Div("set-body");
            var row = Row(item, "Error log", "", out errorNote,
                Ui.Btn("View", () =>
                {
                    bool open = !item.ClassListContains("open");
                    FoldMotion.Set(item, body, open);
                    UiSound.Fold(open);
                }, "btn-small"),
                Ui.Btn("Copy", CopyErrors, "btn-small"));
            row.EnableInClassList("set-first", !HasRow(card));
            errorList = Ui.Div("error-log-list");
            body.Add(errorList);
            body.Add(Ui.Btn("Clear", () => { ErrorLog.Clear(); toasts.Show("Error log cleared", "toast-info"); }, "btn-ghost", "btn-small", "error-log-clear"));
            item.Add(body);
            card.Add(item);
        }

        void RefreshErrors()
        {
            if (ErrorLog.Version == errorVersion) return;
            errorVersion = ErrorLog.Version;
            var list = ErrorLog.Snapshot();
            Ui.SetText(errorNote, list.Count == 0 ? "No errors" : list.Count == 1 ? "1 error. Copy it and send it to us" : Format.Whole(list.Count) + " errors. Copy them and send them to us");
            errorNote.EnableInClassList("danger-text", list.Count > 0);
            errorList.Clear();
            if (list.Count == 0) errorList.Add(Ui.Text("Nothing has gone wrong on this device.", "set-note"));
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
            if (list.Count > ErrorRowsShown) errorList.Add(Ui.Text("The newest " + ErrorRowsShown + " are shown; Copy takes them all.", "set-note"));
        }

        void CopyErrors()
        {
            SaveFiles.CopyText(ErrorLog.Report());
            toasts.Show(ErrorLog.Count == 0 ? "Copied (no errors recorded)" : "Error log copied to the clipboard", "toast-info");
        }
    }
}
