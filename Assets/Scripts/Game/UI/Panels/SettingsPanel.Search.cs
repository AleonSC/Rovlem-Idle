using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The settings search (right of the header; under it in portrait; over the tabs in the title screen's popup). While it
    /// holds text the matching rows of every tab show together, each tab's under its name, and tabs with none are dimmed.
    /// A row is found by its name, what it does, its choices, its card and its tab. Clicking a tab, or opening the page
    /// again, ends the search.
    /// </summary>
    public sealed partial class SettingsPanel
    {
        TextField search;
        VisualElement searchBox, searchRight, searchUnder;
        Label searchNote;

        void BuildSearch()
        {
            searchBox = Ui.Div("bank-search", "set-search");
            search = new TextField { value = "", maxLength = 40 };
            search.AddToClassList("bank-search-input");
            search.textEdition.placeholder = "Search settings…";
            search.textEdition.hidePlaceholderOnFocus = true;
            search.RegisterValueChangedCallback(e => { ShowPages(); ScrollToTop(); });
            searchBox.Add(search);
            var glass = Art.Sprite(Art.Skill("magnifier"), 0, "Search", "bank-search-icon");
            glass.pickingMode = PickingMode.Ignore;
            searchBox.Add(glass);
            searchNote = Ui.Text("No settings match your search.", "dim", "set-none");
        }

        public override void SetPortrait(bool portrait)
        {
            if (title) return;
            if (portrait) searchUnder.Add(searchBox);
            else searchRight.Insert(0, searchBox); // left of the close box
        }

        /// <summary>More words that find a row (or the one row <see cref="Choice"/> and the like give back).</summary>
        static VisualElement Also(VisualElement row, string words)
        {
            row.userData = row.userData + " " + words;
            return row;
        }

        /// <summary>The open tab's page, or with a search every page that has a match, cut down to its matching rows.</summary>
        void ShowPages()
        {
            string query = (search.value ?? "").Trim();
            bool on = query.Length > 0, any = false;
            pageHost.EnableInClassList("searching", on);
            for (int i = 0; i < pages.Count; i++)
            {
                bool hit = false;
                foreach (var card in pages[i].Children())
                    if (card.ClassListContains("set-card")) hit |= FilterCard(card, pages[i].userData + " " + card.userData + " ", query);
                bool open = names[i] == openTab;
                Ui.Show(pages[i], on ? hit : open);
                tabs[i].EnableInClassList("selected", !on && open);
                tabs[i].EnableInClassList("no-match", on && !hit);
                any |= hit;
            }
            Ui.Show(searchNote, on && !any);
        }

        /// <summary>Shows a card's matching rows, and the card if it has any. Rows are the children with words
        /// (<c>userData</c>); the title and messages come and go with the card.</summary>
        static bool FilterCard(VisualElement card, string above, string query)
        {
            VisualElement main = null;
            foreach (var row in card.Children())
            {
                if (!(row.userData is string)) continue;
                bool hit = WordSearch.Matches(above + row.userData, query);
                row.EnableInClassList("set-miss", !hit);
                if (!row.ClassListContains("set-sub")) main = row;
                else if (hit && main != null) main.RemoveFromClassList("set-miss"); // a sub-row never shows without its own row
            }
            bool any = false;
            foreach (var row in card.Children())
            {
                // "hidden": it isn't on offer now (Skip tutorial after the tutorial).
                if (!(row.userData is string) || row.ClassListContains("set-miss") || row.ClassListContains("hidden")) continue;
                (row.ClassListContains("set-fold") ? row[0] : row).EnableInClassList("set-first", !any);
                any = true;
            }
            Ui.Show(card, any);
            return any;
        }
    }
}
