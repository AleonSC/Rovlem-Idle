using System;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The Feedback popup (top-bar button, only in builds with a webhook: <see cref="Feedback.Available"/>). Pressing
    /// the button screenshots the screen as it was, then opens a box for a note; Send posts both to the developer's
    /// Discord, with the error log when it has entries.
    /// </summary>
    public static class FeedbackWindow
    {
        static bool capturing;

        /// <summary>Waits for menus closed just before to finish closing, takes the screenshot, then opens the popup.</summary>
        public static void Open(VisualElement from, Toasts toasts, string context)
        {
            if (capturing) return;
            capturing = true;
            UiRoot.After(Popup.AnimSeconds + 0.05f, () => Feedback.Capture(shot =>
            {
                capturing = false;
                Show(from, toasts, context, shot);
            }));
        }

        static void Show(VisualElement from, Toasts toasts, string context, Texture2D shot)
        {
            byte[] png = null;
            if (shot != null)
            {
                try { png = shot.EncodeToPNG(); }
                catch (Exception e) { Debug.LogWarning("Feedback screenshot encode failed: " + e.Message); }
            }

            var body = Ui.Div("feedback-body");
            body.Add(Ui.Text("What happened, or what would you change? It goes straight to the developer.", "dim", "small", "feedback-hint"));
            var note = new TextField { multiline = true, maxLength = Feedback.MaxNote, value = "" };
            note.AddToClassList("feedback-note");
            body.Add(note);

            // The screenshot, attached unless its chip is turned off.
            bool attach = png != null;
            if (png != null)
            {
                body.Add(Banner.Section("Screenshot", ""));
                var row = Ui.Div("row", "feedback-shot-row");
                var thumb = Ui.Div("feedback-shot");
                thumb.style.backgroundImage = new StyleBackground(shot); // a runtime texture, so set here
                row.Add(thumb);
                Button chip = null;
                chip = Ui.Btn("Attach", () =>
                {
                    attach = !attach;
                    chip.EnableInClassList("selected", attach);
                    thumb.EnableInClassList("off", !attach);
                }, "chip", "selected", "feedback-attach");
                row.Add(chip);
                body.Add(row);
            }
            if (ErrorLog.Count > 0)
                body.Add(Ui.Text("The error log (" + ErrorLog.Count + (ErrorLog.Count == 1 ? " error" : " errors") + ") is sent too.", "dim", "small", "feedback-hint"));

            VisualElement layer = null;
            bool sending = false;
            Button send = null;
            send = Ui.Btn("Send", () =>
            {
                if (sending) return;
                if (string.IsNullOrEmpty(note.value == null ? null : note.value.Trim()))
                {
                    toasts.Show("Write a note first", "toast-info");
                    return;
                }
                sending = true;
                Ui.SetText(send, "Sending...");
                send.SetEnabled(false);
                Feedback.Send(note.value, context, attach ? png : null, (ok, why) =>
                {
                    sending = false;
                    if (ok)
                    {
                        toasts.Show("Feedback sent. Thank you!", "toast-info");
                        if (layer != null) Popup.Dismiss(layer);
                        return;
                    }
                    Ui.SetText(send, "Send");
                    send.SetEnabled(true);
                    toasts.Show("Couldn't send (" + why + "). Check your connection and try again.", "toast-danger");
                });
            }, "btn-primary");
            body.Add(Banner.Ribbon(send, "feedback-send"));

            layer = Popup.Open(from, Art.Skill("feedback"), "Feedback", null, body, "feedback-popup");
            // The screenshot texture is ours: free it when the popup leaves.
            if (shot != null) layer.RegisterCallback<DetachFromPanelEvent>(e => UnityEngine.Object.Destroy(shot));
        }
    }
}
