using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The completion log as a collector's album (mockups/completion-rework, look A): a bookmark tab per
    /// <see cref="LogChapter"/> down the side, the open chapter's places on the left page (a mounted card once found, a
    /// dashed outline until then) and the picked entry on the right one, or the contents page while nothing is picked. The
    /// red ribbon carries the total and turns to the contents. Upright phones show one page at a time (class "reading": the
    /// right one). Look in album.uss, the book itself in <see cref="Book"/>.
    /// </summary>
    public sealed class CompletionPanel : Panel
    {
        /// <summary>A tile at its narrowest with the gap after it (album.uss .album-tile), to know how many fit on the page.</summary>
        const float TileW = 66, TileH = 74, PortraitTileW = 54, PortraitTileH = 58;
        /// <summary>Ways to get an entry shown before "+N more": a page has more room while the entry is still missing.</summary>
        const int WaysFound = 3, WaysMissing = 6;

        readonly Game game;
        readonly VisualElement book, grid, page, filterBtn;
        readonly Label title, count, total;
        readonly Bar bar;
        readonly PageTurner pages;
        readonly Carousel pageScroll;
        /// <summary>The bookmark tabs and their "86 / 138" lines, by chapter.</summary>
        readonly VisualElement[] tabs = new VisualElement[LogChapters.Count];
        readonly Label[] tabCounts = new Label[LogChapters.Count];
        /// <summary>The open chapter's entries (only the missing ones while <see cref="missingOnly"/>), and the tiles laid out now.</summary>
        readonly List<WikiEntry> entries = new List<WikiEntry>();
        readonly Dictionary<WikiEntry, VisualElement> tiles = new Dictionary<WikiEntry, VisualElement>();
        readonly List<Label> factValues = new List<Label>();
        LogChapter chapter;
        WikiEntry picked;
        bool missingOnly, portrait;
        /// <summary>Upright phones: the right page is the one showing.</summary>
        bool reading;
        int columns = 7;
        long builtStamp;
        Throttle check;

        public CompletionPanel(Game game) : base("panel", "completion-panel")
        {
            this.game = game;
            book = Ui.Div("book");
            var left = Ui.Div("book-leaf", "book-left");
            var head = Book.Heading("", "", out title, out count);
            filterBtn = Book.InkBtn(null, "Missing only", null, ToggleMissing, "album-filter");
            head.Add(filterBtn);
            count.AddToClassList("album-count");
            left.Add(head);
            bar = new Bar("album-bar");
            left.Add(bar);
            grid = Ui.Div("album-grid");
            grid.RegisterCallback<GeometryChangedEvent>(e => FitTiles());
            left.Add(grid);
            pages = new PageTurner(left, BuildTiles);
            book.Add(left);

            var right = Ui.Div("book-leaf", "book-right");
            var nav = Ui.Div("book-nav");
            nav.Add(Book.InkBtn("chevron_left", "Back to the list", null, () => { UiSound.OnPress(UiSounds.Page); Pick(null, false); }, "book-to-list"));
            right.Add(nav);
            pageScroll = new Carousel("panel-scroll", "book-scroll");
            page = Ui.Div("album-page");
            pageScroll.Add(page);
            right.Add(pageScroll);
            book.Add(right);
            Root.Add(book);

            var marks = Ui.Div("book-tabs");
            for (int i = 0; i < LogChapters.Count; i++) marks.Add(Tab((LogChapter)i));
            Root.Add(marks);
            Root.Add(Banner.Plank("COMPLETION LOG", false, "book-title"));
            var ribbon = Ui.Div("album-ribbon");
            total = Ui.Text("", "album-ribbon-pct");
            ribbon.Add(total);
            ribbon.Add(Ui.Text("of all", "album-ribbon-note"));
            HoverCard.Hint(ribbon, "Contents");
            Ui.OnClick(ribbon, e => { UiSound.OnPress(UiSounds.Page); Pick(null, true); });
            Root.Add(ribbon);
        }

        VisualElement Tab(LogChapter ch)
        {
            var tab = Ui.Div("book-tab", "album-tab-" + LogChapters.Name(ch).ToLowerInvariant());
            tab.Add(Art.Sprite(ChapterIcon(ch), 0, LogChapters.Name(ch), "book-tab-icon"));
            var col = Ui.Div("album-tab-col");
            col.Add(Ui.Text(LogChapters.Name(ch), "book-tab-text"));
            col.Add(tabCounts[(int)ch] = Ui.Text("", "book-tab-text", "album-tab-count"));
            tab.Add(col);
            HoverCard.Hint(tab, LogChapters.Title(ch));
            Ui.OnClick(tab, e => OpenChapter(ch));
            tabs[(int)ch] = tab;
            return tab;
        }

        static Texture2D ChapterIcon(LogChapter ch)
        {
            switch (ch)
            {
                case LogChapter.Materials: return Art.Item("ore_gold");
                case LogChapter.Food: return Art.Item("apple");
                case LogChapter.Weapons: return Art.Skill("melee");
                case LogChapter.Armour: return Art.Skill("gear");
                case LogChapter.Skilling: return Art.Item("outfit_woodcutting");
                case LogChapter.Magic: return Art.Skill("magic");
                case LogChapter.Home: return Art.Skill("home");
                case LogChapter.Curios: return Art.Item("bird_nest");
                case LogChapter.Pets: return Art.Skill("pets");
                default: return Art.Skill("combat");
            }
        }

        public override void SetPortrait(bool on)
        {
            portrait = on;
            FitTiles();
        }

        public override void OnShow() { check.Reset(); }

        public override bool Back()
        {
            if (!portrait || !reading) return false;
            Pick(null, false);
            return true;
        }

        public override void Refresh()
        {
            // Counting walks every item, pet and monster: twice a second is plenty.
            if (!check.Due(0.5f)) return;
            var all = Completion.Of(game.Content, game.State).Overall;
            if (new Stamp().Add(all.Found).Add(all.Total).Changed(ref builtStamp)) Build();
            else if (picked != null) RefreshFacts();
        }

        /// <summary>Everything again: something was logged (or the panel just opened).</summary>
        void Build()
        {
            var c = Completion.Of(game.Content, game.State);
            Ui.SetText(total, Format.PercentDone(c.Overall.Fraction));
            for (int i = 0; i < LogChapters.Count; i++) Ui.SetText(tabCounts[i], CountText(c.Chapter((LogChapter)i)));
            BuildChapter();
            BuildPage();
        }

        static string CountText(CompletionPart part) { return part.Found + " / " + part.Total; }

        bool Has(WikiEntry e)
        {
            var st = game.State;
            return e.Kind == WikiKind.Item ? Completion.HasItem(st, e.Id) : e.Kind == WikiKind.Pet ? Completion.HasPet(st, e.Id) : Completion.HasKilled(st, e.Id);
        }

        void OpenChapter(LogChapter ch)
        {
            if (ch != chapter) pages.First = 0;
            chapter = ch;
            BuildChapter();
            if (portrait && reading) Pick(null, false); // the tabs belong to the list
        }

        void ToggleMissing()
        {
            missingOnly = !missingOnly;
            pages.First = 0;
            BuildChapter();
        }

        /// <summary>The left page: the open chapter's heading, bar and places.</summary>
        void BuildChapter()
        {
            for (int i = 0; i < tabs.Length; i++) tabs[i].EnableInClassList("selected", i == (int)chapter);
            filterBtn.EnableInClassList("selected", missingOnly);
            var part = Completion.Of(game.Content, game.State).Chapter(chapter);
            bool complete = part.Found == part.Total;
            Ui.SetText(title, LogChapters.Title(chapter).ToUpperInvariant());
            Ui.SetText(count, CountText(part));
            count.EnableInClassList("good-text", complete);
            bar.Set(part.Fraction);
            bar.EnableInClassList("complete", complete);

            entries.Clear();
            var content = game.Content;
            if (chapter == LogChapter.Pets) foreach (var p in content.PetList) AddEntry(WikiKind.Pet, p.Id);
            else if (chapter == LogChapter.Monsters) foreach (var m in content.MonsterList) AddEntry(WikiKind.Monster, m.Id);
            else
            {
                var choiceItems = Completion.ChoiceRewardItems(content);
                foreach (var it in LogChapters.Items(content, chapter))
                    if (!choiceItems.Contains(it.Id) || !Completion.Missed(content, game.State, it.Id)) // the other quest answer was picked: not in the log
                        AddEntry(WikiKind.Item, it.Id);
            }
            BuildTiles();
        }

        void AddEntry(WikiKind kind, string id)
        {
            var e = HoverCard.Pages.Find(kind, id);
            if (!missingOnly || !Has(e)) entries.Add(e);
        }

        /// <summary>How many tiles the page has room for, once laid out or resized; the first one stays on the open page.</summary>
        void FitTiles()
        {
            float w = grid.contentRect.width, h = grid.contentRect.height;
            if (float.IsNaN(w) || float.IsNaN(h) || w < 1 || h < 1) return; // not laid out, or the other page is showing (portrait)
            int cols = Mathf.Max(1, Mathf.FloorToInt((w + 0.5f) / (portrait ? PortraitTileW : TileW)));
            int rows = Mathf.Max(1, Mathf.FloorToInt((h + 0.5f) / (portrait ? PortraitTileH : TileH)));
            bool wider = cols != columns;
            columns = cols;
            if ((pages.Fit(cols * rows) || wider) && builtStamp != 0) BuildTiles();
        }

        /// <summary>The open page of places, in rows that share the page's width.</summary>
        void BuildTiles()
        {
            pages.Count(entries.Count);
            grid.Clear();
            tiles.Clear();
            if (entries.Count == 0) grid.Add(Ui.Text("Nothing missing here.", "book-none"));
            for (int i = pages.First; i < pages.End; i += columns)
            {
                var row = Ui.Div("album-row");
                for (int j = i; j < i + columns; j++) row.Add(j < pages.End ? Tile(entries[j]) : Ui.Div("album-tile", "blank"));
                grid.Add(row);
            }
        }

        VisualElement Tile(WikiEntry e)
        {
            var tile = Ui.Div("album-tile");
            bool has = Has(e);
            tile.AddToClassList(has ? "found" : "missing");
            tile.EnableInClassList("picked", e == picked);
            tile.Add(Art.Sprite(Picture(e), 0, e.Name, "album-sprite"));
            var mark = Ui.Div("album-pick");
            mark.Add(Ui.Div("album-pick-diamond"));
            tile.Add(mark);
            if (has) HoverCard.Attach(tile, e.Kind, e.Id); // no spoilers for the rest
            Ui.OnClick(tile, ev => { UiSound.OnPress(UiSounds.Tab); Pick(e, true); });
            tiles[e] = tile;
            return tile;
        }

        Texture2D Picture(WikiEntry e) { return Art.ForWiki(game.Content, e.Kind, e.Id); }

        /// <summary>Turn the right page to an entry, or to the contents (null). <paramref name="read"/>: an upright phone shows
        /// that page; false goes back to the list.</summary>
        void Pick(WikiEntry e, bool read)
        {
            if (e != picked) pageScroll.ScrollToStart();
            picked = e;
            reading = read;
            foreach (var t in tiles) t.Value.EnableInClassList("picked", t.Key == e);
            BuildPage();
        }

        void BuildPage()
        {
            book.EnableInClassList("reading", reading);
            page.Clear();
            factValues.Clear();
            if (picked == null) { BuildContents(); return; }
            var wiki = HoverCard.Pages;
            bool has = Has(picked);
            bool secret = !has && picked.Kind != WikiKind.Monster; // items and pets keep their secret, all but where to get them

            var card = Ui.Div("album-card");
            card.AddToClassList(has ? "found" : "missing");
            card.Add(Art.Sprite(Picture(picked), 0, picked.Name, "album-card-sprite"));
            card.Add(Ui.Text(has ? "LOGGED" : "NOT YET", "album-stamp"));
            page.Add(card);
            page.Add(Ui.Text(secret ? "???" : picked.Name, "album-name"));
            if (!secret)
            {
                string flavour = Flavour(picked);
                if (!string.IsNullOrEmpty(flavour)) page.Add(Ui.Text(flavour, "book-flavour"));
                var facts = Ui.Div("album-facts");
                foreach (var f in wiki.LogFacts(picked.Kind, picked.Id, game))
                {
                    var cell = Ui.Div("album-fact");
                    cell.EnableInClassList("first", factValues.Count == 0);
                    cell.Add(Ui.Text(f.Label.ToUpperInvariant(), "book-fact-label"));
                    var value = Ui.Text(f.Value, "book-fact-value");
                    factValues.Add(value);
                    cell.Add(value);
                    facts.Add(cell);
                }
                page.Add(facts);
            }

            var ways = wiki.LogWays(picked.Kind, picked.Id, game);
            if (ways.Count > 0)
            {
                Label _;
                page.Add(picked.Kind != WikiKind.Item ? Book.Heading("Where to find it", out _)
                    : Book.Heading("Where to get it", ways.Count + (ways.Count == 1 ? " way" : " ways"), out _, out _));
                int show = has ? WaysFound : WaysMissing;
                for (int i = 0; i < ways.Count && i < show; i++) page.Add(Way(ways[i]));
                if (ways.Count > show) page.Add(Ui.Text("+" + (ways.Count - show) + " more" + (secret ? "" : " in the wiki"), "album-more"));
            }
            if (picked.Kind == WikiKind.Monster) AddDrops(game.Content.Monster(picked.Id));
            if (!secret) page.Add(Book.InkBtn(null, "Open in wiki", null, () => OpenWiki(picked), "album-wiki"));
        }

        void RefreshFacts()
        {
            if (factValues.Count == 0) return;
            var facts = HoverCard.Pages.LogFacts(picked.Kind, picked.Id, game);
            for (int i = 0; i < factValues.Count && i < facts.Count; i++) Ui.SetText(factValues[i], facts[i].Value);
        }

        string Flavour(WikiEntry e)
        {
            var c = game.Content;
            return e.Kind == WikiKind.Item ? c.Item(e.Id).Description : e.Kind == WikiKind.Pet ? c.Pet(e.Id).Flavour : c.Monster(e.Id).Description;
        }

        static void OpenWiki(WikiEntry e) { if (WikiLinks.Opener != null) WikiLinks.Opener(e.Kind, e.Id); }

        VisualElement Way(LogWay way)
        {
            var row = Ui.Div("book-line", "album-way");
            if (way.Link != null) row.Add(Art.Sprite(Picture(way.Link), 0, way.Name, "album-way-icon"));
            row.Add(Ui.Text(way.Name, "book-line-name"));
            if (way.Note != null) row.Add(Ui.Text(way.Note, "book-line-note"));
            if (way.Link == null) { row.AddToClassList("plain"); return row; }
            row.Add(Book.Chevron());
            Ui.OnClick(row, e => OpenWiki(way.Link));
            return row;
        }

        /// <summary>A monster's drops as a strip of icons, each with its hover card and wiki page.</summary>
        void AddDrops(MonsterDef m)
        {
            var strip = Ui.Div("album-drops");
            var seen = new HashSet<string>();
            foreach (var d in m.Drops)
                if (seen.Add(d.ItemId))
                    strip.Add(WikiLinks.Make(Art.Sprite(Art.Item(d.ItemId), 0, game.Content.ItemName(d.ItemId), "album-drop"), WikiKind.Item, d.ItemId));
            if (seen.Count == 0) return;
            Label _;
            page.Add(Book.Heading("What it drops", seen.Count.ToString(), out _, out _));
            page.Add(strip);
        }

        /// <summary>Nothing picked: the total, and a row per chapter that opens it.</summary>
        void BuildContents()
        {
            var c = Completion.Of(game.Content, game.State);
            var all = c.Overall;
            page.Add(Ui.Text(Format.PercentDone(all.Fraction) + " complete", "album-name", "album-contents-title"));
            page.Add(Ui.Text(all.Found + " of " + all.Total + " logged." + (all.Found == 0 ? " Everything you find gets a place in here." : ""), "book-flavour"));
            Label _;
            page.Add(Book.Heading("Contents", out _));
            for (int i = 0; i < LogChapters.Count; i++)
            {
                var ch = (LogChapter)i;
                var part = c.Chapter(ch);
                var row = Ui.Div("album-chapter");
                row.Add(Art.Sprite(ChapterIcon(ch), 0, LogChapters.Name(ch), "album-way-icon"));
                row.Add(Ui.Text(LogChapters.Title(ch), "album-chapter-name"));
                row.Add(Ui.Div("book-dots"));
                var n = Ui.Text(CountText(part), "album-chapter-count");
                n.EnableInClassList("good-text", part.Found == part.Total);
                row.Add(n);
                row.Add(Book.Chevron());
                Ui.OnClick(row, e => OpenChapter(ch));
                page.Add(row);
            }
        }
    }
}
