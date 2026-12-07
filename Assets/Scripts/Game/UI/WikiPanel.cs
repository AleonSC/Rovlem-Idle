using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace Rovlem.Unity.UI
{
    /// <summary>
    /// In-game wiki: type anything, results update as you type (left), the chosen page shows on the
    /// right with every fact from <see cref="Wiki"/>. Linked rows open that page; Back walks the history.
    /// The page re-renders twice a second so your own numbers (owned, kills, mastery) stay live.
    /// </summary>
    public sealed class WikiPanel : Panel
    {
        const int MaxResults = 60;
        readonly Game game;
        readonly Wiki wiki;
        readonly TextField search;
        readonly Label placeholder;
        readonly Label resultCount;
        readonly VisualElement results;
        readonly VisualElement page;
        readonly Carousel pageScroll, resultsScroll;
        readonly Button back;
        readonly List<WikiEntry> history = new List<WikiEntry>();
        string lastQuery;
        WikiEntry current;
        float nextPageRefresh;
        string pageSig;

        public WikiPanel(Game game) : base("panel", "wiki-panel")
        {
            this.game = game;
            wiki = new Wiki(game.Content);

            Root.Add(Ui.Header(Art.Badge(Art.Skill("wiki"), "Wiki", "tone-gold"), "Wiki", "Search any item, skill, node, monster, pet or upgrade."));

            var box = Ui.Div("wiki-search");
            box.Add(Art.Sprite(Art.Skill("wiki"), Art.Px1, "Search", "wiki-search-icon"));
            search = new TextField { value = "" };
            search.AddToClassList("wiki-search-field");
            box.Add(search);
            placeholder = Ui.Text("Type anything: copper, bronze bar, goblin, pets, axe...", "wiki-placeholder");
            placeholder.pickingMode = PickingMode.Ignore;
            box.Add(placeholder);
            box.Add(Ui.Btn("Clear", () => SetQuery(""), "btn-ghost", "btn-small"));
            Root.Add(box);

            var split = Ui.Div("wiki-split");
            var left = Ui.Div("wiki-results-col");
            resultCount = Ui.Text("", "dim", "small", "wiki-count");
            left.Add(resultCount);
            resultsScroll = new Carousel("panel-scroll");
            results = Ui.Div("wiki-results");
            resultsScroll.Add(results);
            left.Add(resultsScroll);
            split.Add(left);

            var right = Ui.Div("card", "wiki-page-card");
            back = Ui.Btn("‹ Back", GoBack, "btn-ghost", "btn-small", "wiki-back");
            right.Add(back);
            pageScroll = new Carousel("panel-scroll");
            page = Ui.Div("wiki-page");
            pageScroll.Add(page);
            right.Add(pageScroll);
            split.Add(right);
            Root.Add(split);
        }

        /// <summary>Open with a query (top-bar search) or a specific entry (e.g. "Open in wiki" from the bank).</summary>
        public void SetQuery(string q)
        {
            search.value = q ?? "";
            lastQuery = null;
        }

        public void Open(WikiKind kind, string id)
        {
            var e = wiki.Find(kind, id);
            if (e != null) Show(e, true);
        }

        public override void Refresh()
        {
            string q = search.value ?? "";
            Ui.Show(placeholder, q.Length == 0);
            if (q != lastQuery)
            {
                lastQuery = q;
                BuildResults(q);
            }
            if (current != null && Time.unscaledTime >= nextPageRefresh) BuildPage();
        }

        void BuildResults(string q)
        {
            results.Clear();
            resultsScroll.ScrollToStart();
            var found = wiki.Search(q, MaxResults);
            Ui.SetText(resultCount, q.Trim().Length == 0 ? "Everything (" + wiki.Entries.Count + ")" : found.Count == 0 ? "No matches" : found.Count + (found.Count == MaxResults ? "+" : "") + " results");
            if (found.Count == 0)
                results.Add(Ui.Text("Nothing called \"" + q.Trim() + "\". Try part of a name, a skill or a monster.", "dim", "empty-text"));
            foreach (var e in found)
            {
                var entry = e;
                var row = Ui.Div("wiki-result");
                row.EnableInClassList("selected", e == current);
                row.Add(Icon(e, Art.Px1));
                var col = Ui.Div("header-col");
                col.Add(Ui.Text(e.Name, "wiki-result-name"));
                col.Add(Ui.Text(e.Subtitle, "dim", "small"));
                row.Add(col);
                row.Add(Ui.Text(e.Kind.ToString().ToUpperInvariant(), "wiki-kind"));
                row.userData = e;
                row.RegisterCallback<ClickEvent>(ev => Show(entry, true));
                results.Add(row);
            }
            // Typing a name shows its page straight away.
            if (found.Count > 0 && q.Trim().Length > 0 && (current == null || !found.Contains(current))) Show(found[0], false);
            if (current == null) BuildPage();
        }

        void Show(WikiEntry e, bool remember)
        {
            if (remember && current != null && current != e) history.Add(current);
            if (current != e) pageScroll.ScrollToStart();
            current = e;
            foreach (var r in results.Children()) r.EnableInClassList("selected", r.userData == (object)e);
            BuildPage();
        }

        void GoBack()
        {
            if (history.Count == 0) return;
            current = history[history.Count - 1];
            history.RemoveAt(history.Count - 1);
            pageScroll.ScrollToStart();
            BuildPage();
        }

        void BuildPage()
        {
            nextPageRefresh = Time.unscaledTime + 0.5f;
            Ui.Show(back, history.Count > 0);
            if (current == null)
            {
                pageSig = null;
                page.Clear();
                page.Add(Ui.Text("Pick something on the left, or start typing.", "dim", "empty-text"));
                return;
            }
            var p = wiki.Page(current, game);
            // Only rebuild when something on the page changed (keeps hover and scroll steady).
            var sb = new System.Text.StringBuilder(current.Kind + current.Id);
            foreach (var s in p.Sections) foreach (var l in s.Lines) sb.Append('|').Append(l.Value);
            var sig = sb.ToString();
            if (sig == pageSig) return;
            pageSig = sig;
            page.Clear();
            var top = Ui.Div("row", "wiki-page-head");
            var badge = current.SkillId != null
                ? Art.Badge(IconTexture(current), current.Name, Theme.Skill(current.SkillId))
                : Art.Badge(IconTexture(current), current.Name, "tone-gold");
            top.Add(badge);
            var col = Ui.Div("header-col");
            col.Add(Ui.Text(current.Name, "h1"));
            col.Add(Ui.Text(current.Subtitle, "dim", "small"));
            top.Add(col);
            page.Add(top);
            if (!string.IsNullOrEmpty(p.Summary)) page.Add(Ui.Text(p.Summary, "wiki-summary"));

            foreach (var s in p.Sections)
            {
                page.Add(Ui.Text(s.Title.ToUpperInvariant(), "wiki-section"));
                foreach (var l in s.Lines)
                {
                    var line = l;
                    var row = Ui.Div("wiki-line");
                    if (l.Link != null)
                    {
                        row.AddToClassList("wiki-link");
                        row.Add(Icon(l.Link, Art.Px1));
                        row.RegisterCallback<ClickEvent>(ev => Show(line.Link, true));
                    }
                    row.Add(Ui.Text(l.Label, "wiki-label"));
                    var v = Ui.Text(l.Value, "wiki-value");
                    if (l.Tone == Wiki.ToneGood) v.AddToClassList("good-text");
                    else if (l.Tone == Wiki.ToneBad) v.AddToClassList("danger-text");
                    row.Add(v);
                    if (l.Link != null) row.Add(Ui.Text("›", "wiki-chevron"));
                    page.Add(row);
                }
            }
        }

        VisualElement Icon(WikiEntry e, int px) { return Art.Sprite(IconTexture(e), px, e.Name, "wiki-icon"); }

        Texture2D IconTexture(WikiEntry e)
        {
            Texture2D tex = null;
            switch (e.Kind)
            {
                case WikiKind.Item: tex = Art.Item(e.Id); break;
                case WikiKind.Skill: tex = Art.Skill(e.Id); break;
                case WikiKind.Monster: tex = Art.Monster(e.Id); break;
                case WikiKind.Pet: tex = Art.Load("Pets", e.Id); break;
                case WikiKind.Node:
                    foreach (var s in game.Content.SkillList) { var n = s.Node(e.Id); if (n != null) tex = Art.Node(n); }
                    break;
                case WikiKind.Upgrade:
                    var u = game.Content.Upgrade(e.Id);
                    if (u != null) tex = Art.Upgrade(u);
                    break;
            }
            return tex;
        }
    }
}
