using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The title screen's Changelog: CHANGELOG.md (copied to Resources/Changelog by the editor's ChangelogSync) in a
    /// <see cref="Popup"/>. "## date" lines become section titles, "- " lines entries; the file's own heading and intro
    /// are skipped. A search box under the head (outside the scroll) shows only entries holding the typed words, and
    /// only the dates that still have one.
    /// </summary>
    public static class ChangelogPopup
    {
        /// <summary>A date's title and its entries, each with its text lower-cased for the search.</summary>
        sealed class Day
        {
            public Label Title;
            public readonly List<KeyValuePair<VisualElement, string>> Entries = new List<KeyValuePair<VisualElement, string>>();
        }

        public static void Open(VisualElement from)
        {
            var body = Ui.Div("changelog");
            var days = new List<Day>();
            var asset = Resources.Load<TextAsset>("Changelog");
            if (asset == null) body.Add(Ui.Text("No changelog in this build.", "dim"));
            else Fill(body, asset.text, days);
            var none = Ui.Text("No changes match your search.", "dim", "changelog-none");
            Ui.Show(none, false);
            body.Add(none);
            Popup.Open(from, null, "CHANGELOG", SearchBox(days, none), body, "changelog-popup");
        }

        /// <summary>The search box: filters as you type; Clear empties it.</summary>
        static VisualElement SearchBox(List<Day> days, Label none)
        {
            var box = Ui.Div("wiki-search", "changelog-search");
            var field = new TextField { maxLength = 60, value = "" };
            field.AddToClassList("wiki-search-field");
            field.textEdition.placeholder = "Search changes…";
            field.textEdition.hidePlaceholderOnFocus = true;
            field.RegisterValueChangedCallback(e => Filter(days, none, e.newValue));
            box.Add(field);
            box.Add(Ui.Btn("Clear", () => { field.value = ""; Filter(days, none, ""); }, "btn-ghost", "btn-small"));
            return box;
        }

        /// <summary>Shows the entries holding every typed word (any order, any case), and the dates that still have one.</summary>
        static void Filter(List<Day> days, Label none, string query)
        {
            var words = (query ?? "").ToLowerInvariant().Split(new[] { ' ' }, StringSplitOptions.RemoveEmptyEntries);
            bool any = false;
            foreach (var d in days)
            {
                bool shown = false;
                foreach (var e in d.Entries)
                {
                    bool match = true;
                    foreach (var w in words) if (e.Value.IndexOf(w, StringComparison.Ordinal) < 0) { match = false; break; }
                    Ui.Show(e.Key, match);
                    shown |= match;
                }
                Ui.Show(d.Title, shown);
                any |= shown;
            }
            Ui.Show(none, !any && days.Count > 0);
        }

        static void Fill(VisualElement body, string text, List<Day> days)
        {
            Day day = null;
            foreach (var raw in text.Split('\n'))
            {
                var line = raw.Trim();
                if (line.StartsWith("## "))
                {
                    day = new Day { Title = Ui.Text(line.Substring(3).Trim(), "section-title", "changelog-date") };
                    days.Add(day);
                    body.Add(day.Title);
                }
                else if (day != null && line.StartsWith("- "))
                {
                    var words = line.Substring(2);
                    var entry = Ui.Div("changelog-entry");
                    entry.Add(Ui.Div("changelog-diamond"));
                    var label = Ui.Text(words, "changelog-text");
                    label.enableRichText = false; // the text is shown as written, never read as tags
                    entry.Add(label);
                    body.Add(entry);
                    day.Entries.Add(new KeyValuePair<VisualElement, string>(entry, (day.Title.text + " " + words).ToLowerInvariant()));
                }
            }
        }
    }
}
