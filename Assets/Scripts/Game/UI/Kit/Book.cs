using System;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Parts of an open book: the wiki's and the completion log's. The panel holds a "book" with two "book-leaf"s
    /// ("book-left", "book-right"), "book-tabs" down the side and a "book-title" plank over the top; everything on the paper
    /// is inked (book.uss), so no banner cards or stone buttons there. Art in Tools/ArtGen book.py.
    /// </summary>
    public static class Book
    {
        /// <summary>A small button inked on the page. Not a Button: `.btn` would put stone or gold on the paper.</summary>
        public static VisualElement InkBtn(string icon, string text, string iconAfter, Action onClick, params string[] classes)
        {
            var b = Ui.Div(classes);
            b.AddToClassList("book-btn");
            if (icon != null) b.Add(Art.Sprite(Art.Load("Ui", icon), 0, "<", "book-chevron"));
            b.Add(Ui.Text(text, "book-btn-text"));
            if (iconAfter != null) b.Add(Art.Sprite(Art.Load("Ui", iconAfter), 0, ">", "book-chevron", "after"));
            Ui.OnClick(b, e => onClick());
            return b;
        }

        /// <summary>A heading on the page: red caps, then a line to the page's edge.</summary>
        public static VisualElement Heading(string text, out Label title)
        {
            var h = Ui.Div("book-heading");
            title = Ui.Text(text.ToUpperInvariant(), "book-heading-text");
            h.Add(title);
            h.Add(Ui.Div("book-heading-line"));
            return h;
        }

        /// <summary>A heading with a small note after its caps ("28 ways").</summary>
        public static VisualElement Heading(string text, string note, out Label title, out Label count)
        {
            var h = Heading(text, out title);
            count = Ui.Text(note, "book-count");
            h.Insert(1, count);
            return h;
        }

        /// <summary>The chevron at the end of a row that opens something.</summary>
        public static VisualElement Chevron() { return Art.Sprite(Art.Load("Ui", "chevron_right"), 0, ">", "book-chevron"); }
    }

    /// <summary>
    /// A long list on a leaf, turned a page at a time: Back, "Page 2 of 9" and Next under it, or the wheel anywhere on the
    /// leaf. The panel measures how many entries fit (<see cref="Fit"/>), and lays out <see cref="First"/> up to
    /// <see cref="End"/> whenever the page turns.
    /// </summary>
    public sealed class PageTurner
    {
        readonly VisualElement back, next;
        readonly Label label;
        readonly Action turned;
        int perPage = 14, total;
        float lastWheel;

        /// <summary>The first entry on the open page. Set it to any entry to open the page that holds it (from the next <see cref="Count"/>).</summary>
        public int First;
        /// <summary>One past the last entry on the open page.</summary>
        public int End { get { return Mathf.Min(total, First + perPage); } }

        /// <summary>Adds the turner to the foot of <paramref name="leaf"/>; <paramref name="turned"/> lays out the new page.</summary>
        public PageTurner(VisualElement leaf, Action turned)
        {
            this.turned = turned;
            var row = Ui.Div("book-turn");
            back = Book.InkBtn("chevron_left", "Back", null, () => Turn(-1));
            label = Ui.Text("", "book-page-count");
            next = Book.InkBtn(null, "Next", "chevron_right", () => Turn(1));
            row.Add(back);
            row.Add(label);
            row.Add(next);
            leaf.Add(row);
            // The wheel turns one page per notch; a trackpad's stream of events counts as one.
            leaf.RegisterCallback<WheelEvent>(e =>
            {
                float now = Time.unscaledTime;
                if (e.delta.y == 0 || now - lastWheel < 0.15f) return;
                lastWheel = now;
                Turn(e.delta.y > 0 ? 1 : -1);
            });
        }

        /// <summary>How many entries a page has room for. True when that changed: lay the page out again.</summary>
        public bool Fit(int entries)
        {
            entries = Mathf.Max(1, entries);
            if (entries == perPage) return false;
            perPage = entries;
            return true;
        }

        /// <summary>The list's length: settles <see cref="First"/> on the start of its page and updates the buttons.</summary>
        public void Count(int entries)
        {
            total = entries;
            int pages = Mathf.Max(1, (total + perPage - 1) / perPage);
            int page = Mathf.Clamp(First / perPage, 0, pages - 1);
            First = page * perPage;
            Ui.SetText(label, "Page " + (page + 1) + " of " + pages);
            back.SetEnabled(page > 0);
            next.SetEnabled(page < pages - 1);
        }

        void Turn(int pages)
        {
            int to = First + pages * perPage;
            if (to < 0 || to >= total) return;
            First = to;
            turned();
        }
    }
}
