using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Lifetime statistics as a record book (<see cref="Book"/>, in green leather): a bookmark tab per chapter, each a
    /// spread of two pages; Skills, Monsters and Items run on over as many pages as they need. Upright phones show one
    /// page at a time. This part is the book: chapters, turning pages, and the live values; what each chapter writes is in
    /// StatisticsPanel.Pages.cs, the graphs in <see cref="StatsGraphs"/>, the look in statistics.uss.
    ///
    /// Only the open pages exist: they are written when a chapter is opened, a page turned or the book resized. Their values
    /// are read twice a second, and a text is rebuilt only when its number moved.
    /// </summary>
    public sealed partial class StatisticsPanel : Panel
    {
        enum Chapter { Overview, Graphs, Skills, Combat, Monsters, Work, Items }

        /// <summary>One side of the book.</summary>
        sealed class Leaf
        {
            public VisualElement Root, Page, Foot, Turn;
            public Carousel Scroll;
            public Label Number;
        }

        /// <summary>A live value: its number read each refresh, its text rebuilt only when the number moved.</summary>
        sealed class LiveText
        {
            public Label Label;
            public Func<double> Value;
            public Func<double, string> Text;
            /// <summary>Marked "zero" while the value reads as nothing ("0", "-"); may be null.</summary>
            public VisualElement Row;
            public long Stamp;
        }

        static readonly Func<double, string> Whole = Format.Whole;
        /// <summary>A line of page turning under the text (.stats-foot in statistics.uss, with its margin).</summary>
        const float FootHeight = 38, PortraitFootHeight = 44;

        readonly Game game;
        readonly StatsGraphs graphs;
        readonly VisualElement book;
        readonly Leaf left, right;
        /// <summary>The upright phone's one page has both buttons; the wide book's left page hides this one (statistics.uss).</summary>
        readonly VisualElement leftNext;
        readonly List<VisualElement> tabs = new List<VisualElement>();
        readonly List<LiveText> texts = new List<LiveText>();
        readonly List<Action> live = new List<Action>();
        Chapter chapter;
        /// <summary>The first page showing, and how many the chapter has.</summary>
        int page, pages = 1;
        /// <summary>The room on a page, foot included, once laid out.</summary>
        float roomW, roomH;
        bool portrait, dirty = true;
        int builtItems = -1;
        string builtFoe;
        float lastWheel;
        Throttle refreshCheck;

        public StatisticsPanel(Game game) : base("panel", "stats-panel")
        {
            this.game = game;
            graphs = new StatsGraphs(game);
            book = Ui.Div("book", "stats-book");
            left = MakeLeaf("book-left", Book.InkBtn("chevron_left", "Back", null, () => Turn(-1), "stats-turn", "back"));
            right = MakeLeaf("book-right", Book.InkBtn(null, "Next", "chevron_right", () => Turn(1), "stats-turn", "next"));
            leftNext = Book.InkBtn(null, "Next", "chevron_right", () => Turn(1), "stats-turn", "next", "stats-turn-tall");
            left.Foot.Add(leftNext);
            left.Root.RegisterCallback<GeometryChangedEvent>(e => Measure());
            // The wheel turns the pages (one per notch; a trackpad's stream of events counts as one), unless a page too
            // long for a small screen scrolls and keeps it.
            book.RegisterCallback<WheelEvent>(e =>
            {
                float now = Time.unscaledTime;
                if (e.delta.y == 0 || now - lastWheel < 0.15f) return;
                lastWheel = now;
                Turn(e.delta.y > 0 ? 1 : -1);
            });
            Root.Add(book);

            var marks = Ui.Div("book-tabs");
            AddTab(marks, Chapter.Overview, Art.Skill("statistics"));
            AddTab(marks, Chapter.Graphs, Art.Skill("graphs"));
            AddTab(marks, Chapter.Skills, Art.Skill("woodcutting"));
            AddTab(marks, Chapter.Combat, Art.Skill("combat"));
            AddTab(marks, Chapter.Monsters, Art.Monster("goblin"));
            AddTab(marks, Chapter.Work, Art.Item("coins"));
            AddTab(marks, Chapter.Items, Art.Skill("bank"));
            Root.Add(marks);
            Root.Add(Banner.Plank("STATISTICS", false, "book-title", "stats-title"));
            Open(Chapter.Overview);
        }

        Leaf MakeLeaf(string cls, VisualElement turn)
        {
            var l = new Leaf { Root = Ui.Div("book-leaf", cls), Page = Ui.Div("stats-page"), Foot = Ui.Div("book-turn", "stats-foot"), Turn = turn };
            l.Scroll = new Carousel("panel-scroll", "book-scroll", "stats-scroll");
            l.Scroll.Add(l.Page);
            l.Root.Add(l.Scroll);
            l.Number = Ui.Text("", "book-page-count");
            l.Number.pickingMode = PickingMode.Ignore; // it lies across the line, over the buttons
            l.Foot.Add(turn);
            l.Foot.Add(l.Number);
            l.Root.Add(l.Foot);
            book.Add(l.Root);
            return l;
        }

        void AddTab(VisualElement marks, Chapter c, Texture2D icon)
        {
            var tab = Book.Tab(c.ToString(), icon, "stats-tab-" + c.ToString().ToLowerInvariant(), () => Open(c));
            tab.userData = c;
            HoverCard.Hint(tab, c.ToString()); // upright phones name only the open one
            tabs.Add(tab);
            marks.Add(tab);
        }

        void Open(Chapter c)
        {
            chapter = c;
            page = 0;
            dirty = true;
            refreshCheck.Reset();
            foreach (var t in tabs) t.EnableInClassList("selected", (Chapter)t.userData == c);
        }

        /// <summary>To the next or the last open pages; stays put at either end of the chapter.</summary>
        void Turn(int by)
        {
            int to = page + by * PerView;
            if (to < 0 || to >= pages) return;
            page = to;
            UiSound.Play(UiSounds.Page); // the wheel turns pages too
            dirty = true;
            refreshCheck.Reset();
        }

        int PerView { get { return portrait ? 1 : 2; } }

        public override void SetPortrait(bool on)
        {
            if (portrait == on) return;
            portrait = on;
            page = 0;
            dirty = true;
        }

        /// <summary>The room for text changed (a window resized, the text size, a phone turned): written anew to fit it.</summary>
        void Measure()
        {
            var r = left.Root.contentRect;
            if (float.IsNaN(r.width) || r.width < 1 || r.height < 1) return; // hidden
            if (Mathf.Abs(r.width - roomW) < 1 && Mathf.Abs(r.height - roomH) < 1) return;
            roomW = r.width;
            roomH = r.height;
            dirty = true;
            refreshCheck.Reset();
        }

        // Written again on each opening: the skills and shares are in order of time spent.
        public override void OnShow() { dirty = true; refreshCheck.Reset(); }

        public override void Refresh()
        {
            if (!refreshCheck.Due(0.5f)) return;
            // A page that lists what there is so far: written again when there is more.
            if (chapter == Chapter.Items && Completion.Of(game.Content, game.State).Items.Found != builtItems) dirty = true;
            if (chapter == Chapter.Combat && FoeId() != builtFoe) dirty = true;
            if (dirty && roomH > 0) Write();
            foreach (var t in texts)
            {
                double v = t.Value();
                if (!new Stamp().Add(v).Changed(ref t.Stamp)) continue;
                string s = t.Text(v);
                Ui.SetText(t.Label, s);
                if (t.Row != null) t.Row.EnableInClassList("zero", s == "0" || s == "0h" || s == "0s" || s == "-");
            }
            foreach (var a in live) a();
            if (chapter == Chapter.Graphs) graphs.Refresh();
        }

        /// <summary>Writes the open pages.</summary>
        void Write()
        {
            dirty = false;
            texts.Clear();
            live.Clear();
            book.EnableInClassList("stats-slim", roomW < SlimWidth);
            book.EnableInClassList("stats-thin", roomW < ThinWidth);
            float foot = portrait ? PortraitFootHeight : FootHeight;
            // More than one opening: its foot takes a line of the page, so it is measured again without it.
            low = roomH < LowHeight;
            var all = Pages(roomH);
            bool turns = all.Count > PerView;
            if (turns)
            {
                low = roomH - foot < LowHeight;
                all = Pages(roomH - foot);
            }
            book.EnableInClassList("stats-low", low);
            pages = all.Count;
            page = Mathf.Clamp(page, 0, pages - 1);
            page -= page % PerView;
            Fill(left, page, all, turns);
            if (!portrait) Fill(right, page + 1, all, turns);
            else right.Page.Clear();
            left.Turn.SetEnabled(page > 0);
            leftNext.SetEnabled(page + PerView < pages);
            right.Turn.SetEnabled(page + PerView < pages);
            if (chapter == Chapter.Graphs) graphs.Invalidate();
        }

        void Fill(Leaf leaf, int at, List<List<Action<VisualElement>>> all, bool turns)
        {
            leaf.Page.Clear();
            if (at < all.Count) foreach (var write in all[at]) write(leaf.Page);
            Ui.MarkEnds(leaf.Page);
            leaf.Scroll.ScrollToStart();
            leaf.Foot.EnableInClassList("turns", turns);
            Ui.SetText(leaf.Number, !turns ? ((int)chapter * 2 + at + 1).ToString() : at < all.Count ? "Page " + (at + 1) + " of " + all.Count : "");
        }
    }
}
