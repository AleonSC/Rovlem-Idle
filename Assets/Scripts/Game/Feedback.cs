using System;
using System.Collections;
using System.Collections.Generic;
using System.Text;
using UnityEngine;
using UnityEngine.Networking;

namespace Lemrov.Unity
{
    /// <summary>
    /// Sends a tester's note (and a screenshot, and the error log if it has entries) to a Discord channel through a
    /// webhook. The webhook URL is read from <c>Resources/feedback_webhook.txt</c>, which is git-ignored (the repo is
    /// public): a build made without that file has no Feedback button at all (<see cref="Available"/>).
    /// Anyone holding the APK can dig the URL out, so it is for builds handed to people you trust.
    /// </summary>
    public static class Feedback
    {
        /// <summary>Resources path (no extension) of the text file holding the webhook URL.</summary>
        public const string UrlResource = "feedback_webhook";
        /// <summary>Discord's limit on a message's text.</summary>
        const int MaxContent = 2000;
        /// <summary>Most characters a note may have (leaves room for the header line).</summary>
        public const int MaxNote = 1600;

        static string url;
        static bool loaded;

        static string Url
        {
            get
            {
                if (!loaded)
                {
                    loaded = true;
                    var t = Resources.Load<TextAsset>(UrlResource);
                    url = t != null ? t.text.Trim() : null;
                }
                return url;
            }
        }

        /// <summary>True if this build has a webhook to send to.</summary>
        public static bool Available { get { return !string.IsNullOrEmpty(Url); } }

        /// <summary>Takes a screenshot at the end of this frame and hands it to <paramref name="done"/> (null if it
        /// failed). The caller owns the texture.</summary>
        public static void Capture(Action<Texture2D> done)
        {
            var host = GameRunner.Instance;
            if (host == null) { done(null); return; }
            host.StartCoroutine(CaptureAtEndOfFrame(done));
        }

        static IEnumerator CaptureAtEndOfFrame(Action<Texture2D> done)
        {
            yield return new WaitForEndOfFrame();
            Texture2D shot = null;
            try { shot = ScreenCapture.CaptureScreenshotAsTexture(); }
            catch (Exception e) { Debug.LogWarning("Feedback screenshot failed: " + e.Message); }
            done(shot);
        }

        /// <summary>Posts the note. <paramref name="context"/> is one line about the game (profile, open page);
        /// <paramref name="png"/> may be null. <paramref name="done"/> gets success and, on failure, a short reason.</summary>
        public static void Send(string note, string context, byte[] png, Action<bool, string> done)
        {
            if (!Available) { done(false, "no webhook in this build"); return; }
            note = (note ?? "").Trim();
            if (note.Length > MaxNote) note = note.Substring(0, MaxNote) + "…";
            var head = new StringBuilder();
            head.Append("**Feedback** · v").Append(Application.version)
                .Append(" · ").Append(SystemInfo.deviceModel)
                .Append(" · ").Append(SystemInfo.operatingSystem).Append('\n');
            if (!string.IsNullOrEmpty(context)) head.Append(context).Append('\n');
            string content = head.Append('\n').Append(note).ToString();
            if (content.Length > MaxContent) content = content.Substring(0, MaxContent - 1) + "…";

            var form = new List<IMultipartFormSection>();
            // allowed_mentions: a note with "@everyone" in it pings nobody.
            form.Add(new MultipartFormDataSection("payload_json",
                "{\"content\":" + Json(content) + ",\"allowed_mentions\":{\"parse\":[]}}"));
            int file = 0;
            if (png != null) form.Add(new MultipartFormFileSection("files[" + file++ + "]", png, "screenshot.png", "image/png"));
            if (ErrorLog.Count > 0)
                form.Add(new MultipartFormFileSection("files[" + file++ + "]", Encoding.UTF8.GetBytes(ErrorLog.Report()), "error-log.txt", "text/plain"));

            var req = UnityWebRequest.Post(Url, form);
            req.timeout = 30;
            var op = req.SendWebRequest();
            op.completed += _ =>
            {
                bool ok = req.result == UnityWebRequest.Result.Success;
                string why = ok ? null : req.responseCode > 0 ? "error " + req.responseCode : req.error;
                req.Dispose();
                done(ok, why);
            };
        }

        /// <summary>A JSON string literal.</summary>
        static string Json(string s)
        {
            var sb = new StringBuilder("\"");
            foreach (char c in s)
            {
                switch (c)
                {
                    case '"': sb.Append("\\\""); break;
                    case '\\': sb.Append("\\\\"); break;
                    case '\n': sb.Append("\\n"); break;
                    case '\r': break;
                    case '\t': sb.Append("\\t"); break;
                    default:
                        if (c < ' ') sb.Append("\\u").Append(((int)c).ToString("x4"));
                        else sb.Append(c);
                        break;
                }
            }
            return sb.Append('"').ToString();
        }
    }
}
