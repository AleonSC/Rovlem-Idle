using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The title screen's Changelog: CHANGELOG.md (copied to Resources/Changelog by the editor's ChangelogSync) in a
    /// <see cref="Popup"/>. "## date" lines become section titles, "- " lines entries; the file's own heading and intro
    /// are skipped.
    /// </summary>
    public static class ChangelogPopup
    {
        public static void Open(VisualElement from)
        {
            var body = Ui.Div("changelog");
            var asset = Resources.Load<TextAsset>("Changelog");
            if (asset == null) body.Add(Ui.Text("No changelog in this build.", "dim"));
            else Fill(body, asset.text);
            Popup.Open(from, "CHANGELOG", body, "changelog-popup");
        }

        static void Fill(VisualElement body, string text)
        {
            bool started = false;
            foreach (var raw in text.Split('\n'))
            {
                var line = raw.Trim();
                if (line.StartsWith("## "))
                {
                    started = true;
                    body.Add(Ui.Text(line.Substring(3).Trim(), "section-title", "changelog-date"));
                }
                else if (started && line.StartsWith("- "))
                {
                    var entry = Ui.Div("changelog-entry");
                    entry.Add(Ui.Div("changelog-diamond"));
                    var label = Ui.Text(line.Substring(2), "changelog-text");
                    label.enableRichText = false; // the text is shown as written, never read as tags
                    entry.Add(label);
                    body.Add(entry);
                }
            }
        }
    }
}
