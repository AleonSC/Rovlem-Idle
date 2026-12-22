using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// In-game wiki as an open book: the search and a list you page through on the left page, the picked entry with every
    /// fact from <see cref="Wiki"/> on the right one, a bookmark tab per kind down the side. Results update as you type.
    /// Upright phones show one page at a time (class "reading": the entry's). Look in wiki.uss, art in Tools/ArtGen book.py.
    /// </summary>
    public sealed class WikiPanel : Panel
    {
        /// <summary>A list row's height (wiki.uss .wiki-result), to know how many fit on the page.</summary>
        const float RowHeight = 42, PortraitRowHeight = 46;
        readonly Game game;
        readonly Wiki wiki;
        readonly TextField search;
        readonly Label placeholder, resultCount, resultTitle, pageCount;
        readonly VisualElement results, page, book;
        readonly VisualElement turnBack, turnNext;
        readonly Carousel pageScroll;
        readonly VisualElement back, clear;
        readonly List<WikiEntry> history = new List<WikiEntry>();
        /// <summary>The bookmark tabs (All first, its userData null); <see cref="filter"/> is the picked kind.</summary>
        readonly List<VisualElement> tabs = new List<VisualElement>();
        WikiKind? filter;
        string lastQuery;
        WikiEntry current;
        List<WikiEntry> found = new List<WikiEntry>();
        /// <summary>The first row on the open list page, and how many fit on one (measured once laid out).</summary>
        int first, perPage = 14;
        /// <summary>Opened from elsewhere: turn the list to the entry's page once the results are in.</summary>
        bool turnToCurrent;
        bool portrait;
        float lastWheel;
        Throttle pageCheck, pageForce;
        long pageStamp, inputsStamp;
        /// <summary>The value label of every line on the page, in order, so live numbers update in place.</summary>
        readonly List<Label> pageValues = new List<Label>();

        public WikiPanel(Game game) : base("panel", "wiki-panel")
        {
            this.game = game;
            wiki = new Wiki(game.Content);

            book = Ui.Div("wiki-book");
            var left = Ui.Div("wiki-leaf", "wiki-leaf-list");
            var box = Ui.Div("wiki-find");
            box.Add(Art.Sprite(Art.Skill("wiki"), 0, "Search", "wiki-find-icon"));
            search = new TextField { value = "" };
            search.AddToClassList("wiki-find-field");
            box.Add(search);
            placeholder = Ui.Text("Try: copper, goblin, pets...", "wiki-placeholder");
            placeholder.pickingMode = PickingMode.Ignore;
            box.Add(placeholder);
            clear = InkBtn(null, "Clear", null, () => SetQuery(""), "wiki-clear");
            box.Add(clear);
            left.Add(box);

            var head = Heading("", out resultTitle);
            resultCount = Ui.Text("", "wiki-count");
            head.Insert(1, resultCount);
            left.Add(head);
            results = Ui.Div("wiki-results");
            results.RegisterCallback<GeometryChangedEvent>(e => FitRows());
            left.Add(results);
            var turn = Ui.Div("wiki-turn");
            turnBack = InkBtn("chevron_left", "Back", null, () => Turn(-1));
            pageCount = Ui.Text("", "wiki-page-count");
            turnNext = InkBtn(null, "Next", "chevron_right", () => Turn(1));
            turn.Add(turnBack);
            turn.Add(pageCount);
            turn.Add(turnNext);
            left.Add(turn);
            // The wheel turns the list's pages (one per notch; a trackpad's stream of events counts as one).
            left.RegisterCallback<WheelEvent>(e =>
            {
                float now = Time.unscaledTime;
                if (e.delta.y == 0 || now - lastWheel < 0.15f) return;
                lastWheel = now;
                Turn(e.delta.y > 0 ? 1 : -1);
            });
            book.Add(left);

            var right = Ui.Div("wiki-leaf", "wiki-leaf-entry");
            var nav = Ui.Div("wiki-entry-nav");
            nav.Add(InkBtn("chevron_left", "Back to the list", null, ClosePage, "wiki-to-list"));
            back = InkBtn("chevron_left", "Previous entry", null, GoBack);
            nav.Add(back);
            right.Add(nav);
            pageScroll = new Carousel("panel-scroll", "wiki-page-scroll");
            page = Ui.Div("wiki-page");
            pageScroll.Add(page);
            right.Add(pageScroll);
            book.Add(right);
            Root.Add(book);

            var marks = Ui.Div("wiki-tabs");
            marks.Add(Tab("All", Art.Skill("wiki"), wiki.Entries.Count, null));
            foreach (WikiKind k in Enum.GetValues(typeof(WikiKind)))
            {
                int n = wiki.Count(k);
                if (n > 0) marks.Add(Tab(KindName(k), KindIcon(k), n, k));
            }
            Root.Add(marks);
            Root.Add(Banner.Plank("WIKI", false, "wiki-title"));
        }

        /// <summary>A small button inked on the page. Not a Button: the button cosmetics would put gold or stone on the paper.</summary>
        static VisualElement InkBtn(string icon, string text, string iconAfter, Action onClick, params string[] classes)
        {
            var b = Ui.Div(classes);
            b.AddToClassList("wiki-btn");
            if (icon != null) b.Add(Art.Sprite(Art.Load("Ui", icon), 0, "<", "wiki-chevron"));
            b.Add(Ui.Text(text, "wiki-btn-text"));
            if (iconAfter != null) b.Add(Art.Sprite(Art.Load("Ui", iconAfter), 0, ">", "wiki-chevron", "after"));
            Ui.OnClick(b, e => onClick());
            return b;
        }

        /// <summary>A heading on the page: red caps, then a line to the page's edge.</summary>
        static VisualElement Heading(string text, out Label title)
        {
            var h = Ui.Div("wiki-heading");
            title = Ui.Text(text.ToUpperInvariant(), "wiki-heading-text");
            h.Add(title);
            h.Add(Ui.Div("wiki-heading-line"));
            return h;
        }

        VisualElement Tab(string name, Texture2D icon, int count, WikiKind? kind)
        {
            var tab = Ui.Div("wiki-tab", "wiki-tab-" + (kind.HasValue ? kind.Value.ToString().ToLowerInvariant() : "all"));
            tab.Add(Art.Sprite(icon, 0, name, "wiki-tab-icon"));
            tab.Add(Ui.Text(name, "wiki-tab-text"));
            tab.userData = kind;
            tab.EnableInClassList("selected", kind == null);
            HoverCard.Hint(tab, name + ": " + Format.Whole(count));
            Ui.OnClick(tab, e => SetFilter(kind));
            tabs.Add(tab);
            return tab;
        }

        void SetFilter(WikiKind? kind)
        {
            filter = kind;
            foreach (var t in tabs) t.EnableInClassList("selected", (WikiKind?)t.userData == kind);
            if (portrait && current != null) ClosePage(); // the tabs belong to the list
            lastQuery = null; // rebuild the results
        }

        static string KindName(WikiKind k)
        {
            switch (k)
            {
                case WikiKind.Item: return "Items";
                case WikiKind.Skill: return "Skills";
                case WikiKind.Node: return "Nodes";
                case WikiKind.Monster: return "Monsters";
                case WikiKind.Pet: return "Pets";
                case WikiKind.Upgrade: return "Upgrades";
                case WikiKind.Quest: return "Quests";
                default: return "Topics";
            }
        }

        static Texture2D KindIcon(WikiKind k)
        {
            switch (k)
            {
                case WikiKind.Item: return Art.Skill("bank");
                case WikiKind.Skill: return Art.Skill("statistics");
                case WikiKind.Node: return Art.Load("Nodes", "rock_copper");
                case WikiKind.Monster: return Art.Skill("combat");
                case WikiKind.Pet: return Art.Skill("pets");
                case WikiKind.Upgrade: return Art.Skill("gear");
                case WikiKind.Quest: return Art.Skill("questing");
                default: return Art.Skill("achievements");
            }
        }

        public override void SetPortrait(bool on)
        {
            portrait = on;
            FitRows();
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
            if (portrait && current != null) ClosePage(); // the search box is on the list's page
            search.schedule.Execute(() => search.Focus());
        }

        public void Open(WikiKind kind, string id)
        {
            var e = wiki.Find(kind, id);
            if (e == null) return;
            // From elsewhere: the list opens at it too, whatever was searched before.
            if (filter.HasValue && filter.Value != kind) SetFilter(null);
            SetQuery("");
            turnToCurrent = true;
            Show(e, true);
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
            bool typed = q.Trim().Length > 0;
            found = wiki.Search(q, int.MaxValue, filter);
            Ui.Show(clear, q.Length > 0);
            Ui.SetText(resultTitle, (filter.HasValue ? KindName(filter.Value) : "Everything").ToUpperInvariant());
            Ui.SetText(resultCount, !typed ? Format.Whole(found.Count) : found.Count == 0 ? "No matches" : Format.Whole(found.Count) + " found");
            int at = turnToCurrent ? found.IndexOf(current) : -1;
            turnToCurrent = false;
            first = at < 0 ? 0 : at;
            BuildRows();
            // Typing a name shows its page straight away (not on an upright phone: it would cover the list).
            if (found.Count > 0 && typed && !portrait && (current == null || !found.Contains(current))) Show(found[0], false);
            if (current == null) BuildPage();
        }

        /// <summary>How many rows the page has room for, once laid out or resized; the first row stays on the open page.</summary>
        void FitRows()
        {
            float h = results.contentRect.height;
            if (float.IsNaN(h) || h < 1) return; // not laid out, or the other page is showing (portrait)
            int fit = Mathf.Max(1, Mathf.FloorToInt((h + 0.5f) / (portrait ? PortraitRowHeight : RowHeight)));
            if (fit == perPage) return;
            perPage = fit;
            if (lastQuery != null) BuildRows();
        }

        void Turn(int pages)
        {
            int to = first + pages * perPage;
            if (to < 0 || to >= found.Count) return;
            first = to;
            BuildRows();
        }

        /// <summary>The open list page: a row per entry (icon, name, dots, what it is), then Back, "Page 1 of 9", Next.</summary>
        void BuildRows()
        {
            first = first / perPage * perPage;
            results.Clear();
            if (found.Count == 0)
                results.Add(Ui.Text("Nothing called \"" + (lastQuery ?? "").Trim() + "\"" + (filter.HasValue ? " in " + KindName(filter.Value) : "") + ". Try part of a name, a skill or a monster.", "wiki-none"));
            for (int i = first; i < found.Count && i < first + perPage; i++)
            {
                var entry = found[i];
                var row = Ui.Div("wiki-result");
                row.Add(Ui.Div("wiki-result-mark"));
                row.Add(Icon(entry, Art.Px1));
                row.Add(Ui.Text(entry.Name, "wiki-result-name"));
                row.Add(Ui.Div("wiki-result-dots"));
                row.Add(Ui.Text(entry.Subtitle, "wiki-result-sub"));
                row.userData = entry;
                row.EnableInClassList("selected", entry == current);
                Ui.OnClick(row, ev => Show(entry, true));
                results.Add(row);
            }
            int pages = Mathf.Max(1, (found.Count + perPage - 1) / perPage);
            Ui.SetText(pageCount, "Page " + (first / perPage + 1) + " of " + pages);
            turnBack.SetEnabled(first > 0);
            turnNext.SetEnabled(first + perPage < found.Count);
        }

        void Show(WikiEntry e, bool remember)
        {
            if (remember && current != null && current != e) history.Add(current);
            GoTo(e);
        }

        void GoBack()
        {
            if (history.Count == 0) return;
            var e = history[history.Count - 1];
            history.RemoveAt(history.Count - 1);
            GoTo(e);
        }

        /// <summary>Back to the list with no entry open (an upright phone shows one page at a time).</summary>
        void ClosePage()
        {
            history.Clear();
            GoTo(null);
        }

        void GoTo(WikiEntry e)
        {
            if (current != e) pageScroll.ScrollToStart();
            current = e;
            foreach (var r in results.Children()) r.EnableInClassList("selected", e != null && r.userData == (object)e);
            BuildPage();
        }

        void BuildPage()
        {
            Ui.Show(back, history.Count > 0);
            book.EnableInClassList("reading", current != null);
            book.EnableInClassList("has-history", history.Count > 0);
            if (current == null)
            {
                pageStamp = 0;
                pageValues.Clear();
                page.Clear();
                page.Add(Ui.Text("Pick something from the list, or start typing.", "wiki-none"));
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
            // The entry: its picture, name, chips (or what it is), flavour, rules, then a heading per section.
            page.Add(Picture(current));
            page.Add(Ui.Text(current.Name, "wiki-name-title"));
            if (p.Chips.Count > 0)
            {
                var chips = Ui.Div("wiki-chips");
                foreach (var ch in p.Chips) chips.Add(Chip(ch));
                page.Add(chips);
            }
            else page.Add(Ui.Text(current.Subtitle, "wiki-kind"));
            if (!string.IsNullOrEmpty(p.Flavour)) page.Add(Ui.Text(p.Flavour, "wiki-flavour"));
            if (!string.IsNullOrEmpty(p.Rules)) page.Add(Ui.Text(p.Rules, "wiki-summary"));
            foreach (var s in p.Sections)
            {
                Label _;
                page.Add(Heading(s.Title ?? "", out _));
                VisualElement tiles = null;
                foreach (var l in s.Lines)
                {
                    var line = l;
                    if (l.Link == null)
                    {
                        // A plain fact: a tile (small label, big value, the base under it), up to three to a row; a long value spans the row.
                        if (tiles == null) { tiles = Ui.Div("wiki-tiles"); page.Add(tiles); }
                        tiles.Add(Tile(l));
                        continue;
                    }
                    tiles = null;
                    var row = Ui.Div("wiki-line", "wiki-link");
                    row.Add(Icon(l.Link, Art.Px1));
                    Ui.OnClick(row, ev => Show(line.Link, true));
                    row.Add(Ui.Text(l.Label, "wiki-label"));
                    var v = Ui.Text("", "wiki-value");
                    SetValue(v, l);
                    pageValues.Add(v);
                    row.Add(v);
                    row.Add(Art.Sprite(Art.Load("Ui", "chevron_right"), 0, ">", "wiki-chevron"));
                    page.Add(row);
                }
            }
        }

        /// <summary>The entry's picture: its sprite in front of where it belongs (its skill's backdrop or its combat area).</summary>
        VisualElement Picture(WikiEntry e)
        {
            var frame = Ui.Div("wiki-picture");
            var view = Ui.Div("wiki-picture-view");
            string skillId, areaId;
            wiki.Place(e, out skillId, out areaId);
            var tex = areaId != null ? Art.Load("CombatBackdrops", areaId) : skillId != null ? Art.Load("Backdrops", skillId) : null;
            if (tex != null)
            {
                var scene = Ui.Div("wiki-picture-scene");
                Art.Set(scene, tex);
                view.Add(scene);
            }
            view.Add(Art.Sprite(IconTexture(e), 0, e.Name, "wiki-picture-sprite"));
            frame.Add(view);
            return frame;
        }

        /// <summary>Values longer than this make their tile span the card's width.</summary>
        const int ShortValue = 12;

        VisualElement Tile(WikiLine l)
        {
            var tile = Ui.Div("wiki-tile");
            tile.EnableInClassList("wide", (l.Value ?? "").Length > ShortValue || (l.Base ?? "").Length > ShortValue);
            // "Current action time" reads "ACTION TIME": the base under the value says what "current" meant.
            var label = l.Label ?? "";
            if (l.Base != null && label.StartsWith("Current ")) label = label.Substring(8);
            tile.Add(Ui.Text(label.ToUpperInvariant(), "wiki-tile-label"));
            var v = Ui.Text("", "wiki-tile-value");
            SetValue(v, l);
            pageValues.Add(v);
            tile.Add(v);
            if (l.Base != null) tile.Add(Ui.Text("base " + l.Base, "wiki-tile-base"));
            return tile;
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
