using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// In-game wiki: type anything, results update as you type (left), the chosen page shows on the
    /// right with every fact from <see cref="Wiki"/>. Linked rows open that page; Back walks the history.
    /// The page's values (owned, kills, proficiency) update in place, looked at again when what they come from moves (the
    /// bank, stats, levels; checked twice a second, and every few seconds regardless); it is rebuilt only when its layout changes.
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
        readonly VisualElement page, split;
        readonly Carousel pageScroll, resultsScroll;
        readonly Button back;
        readonly List<WikiEntry> history = new List<WikiEntry>();
        string lastQuery;
        WikiEntry current;
        Throttle pageCheck, pageForce;
        long pageStamp, inputsStamp;
        /// <summary>The value label of every line on the page, in order, so live numbers update in place.</summary>
        readonly List<Label> pageValues = new List<Label>();

        public WikiPanel(Game game) : base("panel", "wiki-panel")
        {
            this.game = game;
            wiki = new Wiki(game.Content);

            VisualElement titleRow, headCol;
            Root.Add(Banner.Head(Art.Sprite(Art.Skill("wiki"), 0, "Wiki"), "Wiki", out titleRow, out headCol));
            headCol.Add(Ui.Text("Search any item, skill, node, monster, pet or upgrade.", "dim", "small", "wiki-subtitle"));

            var box = Ui.Div("wiki-search");
            box.Add(Art.Sprite(Art.Skill("wiki"), Art.Px1, "Search", "wiki-search-icon"));
            search = new TextField { value = "" };
            search.AddToClassList("wiki-search-field");
            box.Add(search);
            placeholder = Ui.Text("Try: copper, goblin, pets...", "wiki-placeholder");
            placeholder.pickingMode = PickingMode.Ignore;
            box.Add(placeholder);
            box.Add(Ui.Btn("Clear", () => SetQuery(""), "btn-ghost", "btn-small"));
            Root.Add(box);

            split = Ui.Div("wiki-split");
            var left = Ui.Div("wiki-results-col");
            left.Add(Banner.Section("Results", out resultCount, "wiki-count"));
            resultsScroll = new Carousel("panel-scroll");
            results = Ui.Div("wiki-results");
            resultsScroll.Add(results);
            left.Add(resultsScroll);
            split.Add(left);

            var right = Banner.Card("wiki-page-card");
            back = Ui.IconTextBtn("chevron_left", "Back", GoBack, "btn-ghost", "btn-small", "wiki-back");
            right.Add(back);
            right.Add(Ui.CloseBtn(ClosePage, "Close page", "wiki-close"));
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

        /// <summary>Put the cursor in the search box (portrait menu search hands over here), keeping any text.</summary>
        public void FocusSearch(string q)
        {
            if (!string.IsNullOrEmpty(q)) SetQuery(q);
            search.schedule.Execute(() => search.Focus());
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
            // Building the page model to diff it isn't cheap: only when something it reads may have moved (and every
            // few seconds for anything else, such as a kill count).
            if (current != null && pageCheck.Due(0.5f) && (PageInputs().Changed(ref inputsStamp) | pageForce.Due(5f))) BuildPage();
        }

        /// <summary>What wiki pages mostly read: the bank, stats behind StatVersion (levels, proficiency, gear, upgrades),
        /// which stats exist, achievements, pets, and the page's skill XP.</summary>
        Stamp PageInputs()
        {
            var st = game.State;
            var s = new Stamp().Add(current).Add((long)st.Bank.Version).Add((long)game.StatVersion).Add((long)st.Stats.KeysVersion)
                .Add((long)st.Achievements.Count).Add((long)st.Pets.Count);
            if (current.SkillId != null) s = s.Add(Math.Floor(st.Skill(current.SkillId).Xp));
            return s;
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
                // Square row: the icon in a well, name and subtitle, the kind as a tag; the open one has a gold edge and its ◆.
                var row = Ui.Div("wiki-result");
                row.Add(Banner.Diamond());
                row.EnableInClassList("selected", e == current);
                row.EnableInClassList("picked", e == current);
                row.Add(Banner.Well(Icon(e, Art.Px1), "wiki-result-well"));
                var col = Ui.Div("header-col");
                col.Add(Ui.Text(e.Name, "wiki-result-name"));
                col.Add(Ui.Text(e.Subtitle, "dim", "small"));
                row.Add(col);
                row.Add(Banner.Tag(e.Kind.ToString().ToUpperInvariant(), "small", "soft", "wiki-kind"));
                row.userData = e;
                Ui.OnClick(row, ev => Show(entry, true));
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
            foreach (var r in results.Children())
            {
                r.EnableInClassList("selected", r.userData == (object)e);
                r.EnableInClassList("picked", r.userData == (object)e);
            }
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

        /// <summary>Close the page so the results list gets the whole panel (portrait hides the empty page card).</summary>
        void ClosePage()
        {
            current = null;
            history.Clear();
            foreach (var r in results.Children())
            {
                r.EnableInClassList("selected", false);
                r.EnableInClassList("picked", false);
            }
            BuildPage();
        }

        void BuildPage()
        {
            Ui.Show(back, history.Count > 0);
            split.EnableInClassList("wiki-empty", current == null);
            if (current == null)
            {
                pageStamp = 0;
                pageValues.Clear();
                page.Clear();
                page.Add(Ui.Text("Pick something on the left, or start typing.", "dim", "empty-text"));
                return;
            }
            var p = wiki.Page(current, game);
            // Rebuild only when the page's layout changed (sections, lines, labels, links); otherwise just update
            // the values in place (keeps hover, clicks and scroll steady).
            var sig = new Stamp().Add(current).Add((long)(p.Summary ?? "").GetHashCode()).Add((long)p.Sections.Count);
            foreach (var s in p.Sections)
            {
                sig = sig.Add((long)(s.Title ?? "").GetHashCode()).Add((long)s.Lines.Count);
                foreach (var l in s.Lines) sig = sig.Add((long)(l.Label ?? "").GetHashCode()).Add(l.Link).Add((long)(l.Base ?? "").GetHashCode());
            }
            foreach (var ch in p.Chips) sig = sig.Add((long)(ch.Text ?? "").GetHashCode()).Add((long)ch.Tone);
            if (!sig.Changed(ref pageStamp))
            {
                int i = 0;
                foreach (var s in p.Sections) foreach (var l in s.Lines) SetValue(pageValues[i++], l);
                return;
            }
            page.Clear();
            pageValues.Clear();
            // Banner page: the art in a gold frame, title, chips and summary, a ◆ rule, then each section under a kit title.
            var top = Ui.Div("row", "wiki-page-head");
            top.Add(Banner.Frame(Art.Sprite(IconTexture(current), Art.Px2, current.Name), "wiki-page-frame"));
            var col = Ui.Div("header-col");
            col.Add(Ui.Text(current.Name, "h1"));
            col.Add(Ui.Text(current.Subtitle, "dim", "small"));
            top.Add(col);
            page.Add(top);
            if (p.Chips.Count > 0)
            {
                var chips = Ui.Div("wiki-chips");
                foreach (var ch in p.Chips) chips.Add(Chip(ch));
                page.Add(chips);
            }
            if (!string.IsNullOrEmpty(p.Summary)) page.Add(Ui.Text(p.Summary, "wiki-summary"));
            if (p.Sections.Count > 0) page.Add(Banner.Rule("wiki-rule"));
            foreach (var s in p.Sections)
            {
                page.Add(Banner.Section(s.Title, null, "wiki-section"));
                foreach (var l in s.Lines)
                {
                    var line = l;
                    // Every row keeps the icon and chevron spaces, so labels and values line up across sections.
                    var row = Ui.Div("wiki-line");
                    if (l.Link != null)
                    {
                        row.AddToClassList("wiki-link");
                        row.Add(Banner.Well(Icon(l.Link, Art.Px1), "wiki-line-well"));
                        Ui.OnClick(row, ev => Show(line.Link, true));
                    }
                    else row.Add(Ui.Div("wiki-icon", "wiki-icon-space"));
                    row.Add(Ui.Text(l.Label, "wiki-label"));
                    var v = Ui.Text("", "wiki-value");
                    SetValue(v, l);
                    pageValues.Add(v);
                    row.Add(v);
                    row.Add(l.Link != null ? Art.Sprite(Art.Load("Ui", "chevron_right"), 0, ">", "wiki-chevron") : Ui.Div("wiki-chevron"));
                    page.Add(row);
                    if (l.Base != null)
                    {
                        // The same stat with no bonuses, dimmed under the "Current" row.
                        var b = Ui.Div("wiki-line", "wiki-base-line");
                        b.Add(Ui.Div("wiki-icon", "wiki-icon-space"));
                        b.Add(Ui.Text("Base", "wiki-label"));
                        b.Add(Ui.Text(l.Base, "wiki-value"));
                        b.Add(Ui.Div("wiki-chevron"));
                        page.Add(b);
                    }
                }
            }
        }

        static void SetValue(Label v, WikiLine l)
        {
            Ui.SetText(v, l.Value);
            v.EnableInClassList("good-text", l.Tone == Wiki.ToneGood);
            v.EnableInClassList("danger-text", l.Tone == Wiki.ToneBad);
        }

        /// <summary>A chip under a node page's name: an icon (its own, or the linked page's sprite) and a short text.</summary>
        VisualElement Chip(WikiChip ch)
        {
            var chip = Ui.Div("wiki-chip");
            var tex = ch.Icon != null ? HoverCard.ChipIcon(ch.Icon) : ch.Link != null ? IconTexture(ch.Link) : null;
            if (tex != null) chip.Add(Art.Sprite(tex, 0, ch.Text, "wiki-chip-icon"));
            var t = Ui.Text(ch.Text, "wiki-chip-text");
            t.EnableInClassList("good-text", ch.Tone == Wiki.ToneGood);
            t.EnableInClassList("danger-text", ch.Tone == Wiki.ToneBad);
            chip.Add(t);
            if (ch.Link != null)
            {
                var link = ch.Link;
                chip.AddToClassList("wiki-chip-link");
                chip.Add(Art.Sprite(Art.Load("Ui", "chevron_right"), 0, ">", "wiki-chevron"));
                Ui.OnClick(chip, ev => Show(link, true));
            }
            return chip;
        }

        VisualElement Icon(WikiEntry e, int px) { return Art.Sprite(IconTexture(e), px, e.Name, "wiki-icon"); }

        Texture2D IconTexture(WikiEntry e) { return Art.ForWiki(game.Content, e.Kind, e.Id); }
    }
}
