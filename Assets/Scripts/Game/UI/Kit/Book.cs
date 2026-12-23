using System;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The parts of an open book (look in Styles/book.uss, art in Tools/ArtGen book.py): the wiki's and Statistics'. A
    /// "book-spread" holds two "book-leaf" pages, <see cref="Tab"/>s hang down its side and a plank lies over the top.
    /// Everything on a page is dark ink: give new text there a <c>--book-*</c> colour, never <c>--text</c> or <c>--gold</c>.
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

        /// <summary>A heading on the page: red caps, a small note (empty for none), then a line to the page's edge.</summary>
        public static VisualElement Heading(string text, out Label title, out Label note)
        {
            var h = Ui.Div("book-heading");
            title = Ui.Text(text.ToUpperInvariant(), "book-heading-text");
            h.Add(title);
            note = Ui.Text("", "book-note");
            h.Add(note);
            h.Add(Ui.Div("book-heading-line"));
            return h;
        }

        public static VisualElement Heading(string text, string note = "")
        {
            Label title, n;
            var h = Heading(text, out title, out n);
            n.text = note;
            return h;
        }

        /// <summary>A bookmark tab: <paramref name="cloth"/> is the class that colours it; "selected" makes it paper.</summary>
        public static VisualElement Tab(string name, Texture2D icon, string cloth, Action onClick)
        {
            var tab = Ui.Div("book-tab", cloth);
            tab.Add(Art.Sprite(icon, 0, name, "book-tab-icon"));
            tab.Add(Ui.Text(name, "book-tab-text"));
            Ui.OnClick(tab, e => onClick());
            return tab;
        }

        /// <summary>A framed picture: <paramref name="scene"/> (a backdrop, or null) behind what is added to <paramref name="view"/>.</summary>
        public static VisualElement Picture(Texture2D scene, out VisualElement view, params string[] classes)
        {
            var frame = Ui.Div(classes);
            frame.AddToClassList("book-picture");
            view = Ui.Div("book-picture-view");
            if (scene != null)
            {
                var back = Ui.Div("book-picture-scene");
                Art.Set(back, scene);
                view.Add(back);
            }
            frame.Add(view);
            return frame;
        }

        /// <summary>A cell of a "book-facts" table: its label, value, and a small line under it (hidden while empty,
        /// <see cref="SetNote"/>). <paramref name="icon"/>, if any, stands before the label.</summary>
        public static VisualElement Fact(VisualElement facts, string label, Texture2D icon, out Label value, out Label note)
        {
            var cell = Ui.Div("book-fact");
            var head = Ui.Div("book-fact-head");
            if (icon != null) head.Add(Art.Sprite(icon, 0, label, "book-fact-icon"));
            head.Add(Ui.Text(label.ToUpperInvariant(), "book-fact-label"));
            cell.Add(head);
            value = Ui.Text("", "book-fact-value");
            cell.Add(value);
            note = Ui.Text("", "book-fact-base", "hidden");
            cell.Add(note);
            facts.Add(cell);
            return cell;
        }

        /// <summary>The small line under a fact, or a note beside a heading; hidden while empty.</summary>
        public static void SetNote(Label note, string text)
        {
            Ui.SetText(note, text);
            Ui.Show(note, text.Length > 0);
        }

        /// <summary>Pick one of a few, inked on the page (the paper's ".seg"): <paramref name="pick"/> gets the index.
        /// Mark the picked one with <see cref="MarkSeg"/>.</summary>
        public static VisualElement Seg(string[] names, string[] hints, Action<int> pick, params string[] classes)
        {
            var seg = Ui.Div(classes);
            seg.AddToClassList("book-seg");
            for (int i = 0; i < names.Length; i++)
            {
                int at = i;
                var b = Ui.Text(names[i], "book-seg-btn");
                HoverCard.Hint(b, hints[i]);
                Ui.OnClick(b, e => pick(at));
                seg.Add(b);
            }
            Ui.MarkEnds(seg);
            return seg;
        }

        public static void MarkSeg(VisualElement seg, int picked)
        {
            for (int i = 0; i < seg.childCount; i++) seg[i].EnableInClassList("selected", i == picked);
        }

        /// <summary>The dotted leader between a row's name and its value.</summary>
        public static VisualElement Dots() { return Ui.Div("book-dots"); }
    }
}
