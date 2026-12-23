using System;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The house style's parts (look in Styles/banner.uss; README "UI style" says when to use which): a gold-edged
    /// square card with an inner line, gold tags, a framed portrait with a tag on top, wooden name planks, gold
    /// ribbons for the main action, kickers, ◆ rules and section titles. Screens add sizes and placement only.
    /// </summary>
    public static class Banner
    {
        /// <summary>Makes <paramref name="card"/> a banner card: square, gold edge, and an inner line 4 px in (added first,
        /// click-through). Returns the card.</summary>
        public static VisualElement Card(VisualElement card)
        {
            card.AddToClassList("banner-card");
            var frame = Ui.Div("banner-card-frame");
            frame.pickingMode = PickingMode.Ignore;
            card.Insert(0, frame);
            return card;
        }

        public static VisualElement Card(params string[] classes) { return Card(Ui.Div(classes)); }

        /// <summary>A grander card, for the one main thing on a screen (the title screen's adventurer): a dark line round its edge and a gold
        /// diamond on each corner. They reach 11 px past it, so a list that clips needs that much room.</summary>
        public static VisualElement Corners(VisualElement card)
        {
            card.AddToClassList("banner-crowned");
            foreach (var part in new[] { "banner-outline", "banner-corner tl", "banner-corner tr", "banner-corner bl", "banner-corner br" })
            {
                var e = Ui.Div(part.Split(' '));
                e.pickingMode = PickingMode.Ignore;
                card.Add(e);
            }
            return card;
        }

        /// <summary>A quieter banner card: the same, with a --gold-dark edge (".banner-card.muted"). Secondary boxes
        /// and strips (the Gains tray, the foreman bar, node-group headers).</summary>
        public static VisualElement DimCard(VisualElement card)
        {
            Card(card);
            card.AddToClassList("muted");
            return card;
        }

        public static VisualElement DimCard(params string[] classes) { return DimCard(Ui.Div(classes)); }

        /// <summary>A sheet of parchment under a pin (<paramref name="pin"/>: 0 red, 1 blue, 2 brass), for what is written on
        /// paper: the quests, the one-time tips. Text, wells, rules, sections and buttons inside turn to ink by themselves (".parchment",
        /// banner.uss). Class "slip": a list row's narrow one, "slip worn" darker (locked).</summary>
        public static VisualElement Parchment(int pin, params string[] classes)
        {
            var sheet = Ui.Div(classes);
            sheet.AddToClassList("parchment");
            var p = Art.Sprite(Art.Load("Ui", "note_pin_" + pin % 3), 0, "", "parchment-pin");
            p.pickingMode = PickingMode.Ignore;
            sheet.Add(p);
            return sheet;
        }

        /// <summary>An inline gold ◆ (the font has no ◆ glyph): either side of a tag's text ("◆ JOURNEYMAN ◆"), before
        /// a status ("◆ WORKING").</summary>
        public static VisualElement Gem(params string[] classes)
        {
            var g = Ui.Div(classes);
            g.AddToClassList("banner-gem");
            g.pickingMode = PickingMode.Ignore;
            return g;
        }

        /// <summary>A gold tag between two ◆ gems: "◆ WHILE YOU'RE AWAY ◆". <paramref name="text"/> is its label.</summary>
        public static VisualElement GemTag(string caps, out Label text, params string[] classes)
        {
            var tag = Ui.Div(classes);
            tag.AddToClassList("gold-tag");
            tag.AddToClassList("gem-tag");
            tag.pickingMode = PickingMode.Ignore;
            tag.Add(Gem("gem-tag-gem"));
            text = Ui.Text(caps, "gem-tag-text");
            tag.Add(text);
            tag.Add(Gem("gem-tag-gem"));
            return tag;
        }

        public static VisualElement GemTag(string caps, params string[] classes) { Label _; return GemTag(caps, out _, classes); }

        /// <summary>"LV 217" style tag.</summary>
        public static Label Tag(string text, params string[] classes)
        {
            var l = Ui.Text(text, classes);
            l.AddToClassList("gold-tag");
            return l;
        }

        /// <summary>Tag with a small icon before the text (time away). <paramref name="text"/> is its label.</summary>
        public static VisualElement IconTag(Texture2D icon, string hint, out Label text, params string[] classes)
        {
            var tag = Ui.Div(classes);
            tag.AddToClassList("gold-tag");
            tag.Add(Art.Sprite(icon, 0, hint, "gold-tag-icon"));
            text = Ui.Text("", "gold-tag-text");
            tag.Add(text);
            return tag;
        }

        /// <summary>Square gold portrait frame holding <paramref name="sprite"/>, with a tag (<paramref name="tag"/>)
        /// centred on its top edge.</summary>
        public static VisualElement Portrait(VisualElement sprite, string tagText, out Label tag, params string[] classes)
        {
            var frame = Ui.Div(classes);
            frame.AddToClassList("framed-portrait");
            frame.AddToClassList("framed-portrait-tagged"); // margin for the tag that pokes above it (banner.uss)
            sprite.AddToClassList("framed-portrait-sprite");
            frame.Add(sprite);
            var row = Ui.Div("framed-portrait-tag-row");
            row.pickingMode = PickingMode.Ignore;
            tag = Tag(tagText);
            row.Add(tag);
            frame.Add(row);
            return frame;
        }

        public static VisualElement Portrait(VisualElement sprite, string tagText, params string[] classes) { Label _; return Portrait(sprite, tagText, out _, classes); }

        /// <summary>Wooden plank with <paramref name="text"/> (a name); <paramref name="small"/> for list rows.</summary>
        public static VisualElement Plank(string text, bool small, out Label label, params string[] classes)
        {
            var plank = Ui.Div(classes);
            plank.AddToClassList("wood-plank");
            plank.EnableInClassList("small", small);
            label = Ui.Text(text, "wood-plank-text");
            plank.Add(label);
            return plank;
        }

        public static VisualElement Plank(string text, bool small, params string[] classes) { Label _; return Plank(text, small, out _, classes); }

        /// <summary>The main action as a gold ribbon: <paramref name="button"/> is the cloth between two rolls. Size the returned
        /// element (class "ribbon" plus <paramref name="classes"/>). A ribbon that is only a label (no action) takes a
        /// Label with class "ribbon-face" instead, so the card keeps one gold main action.</summary>
        public static VisualElement Ribbon(VisualElement button, params string[] classes)
        {
            var ribbon = Ui.Div(classes);
            ribbon.AddToClassList("ribbon");
            ribbon.Add(Ui.Div("ribbon-roll", "left"));
            ribbon.Add(Ui.Div("ribbon-roll", "right"));
            ribbon.Add(button);
            return ribbon;
        }

        /// <summary>"── WELCOME BACK ──": small gold caps between fading lines. <paramref name="text"/> is its label.</summary>
        public static VisualElement Kicker(string caps, out Label text, params string[] classes)
        {
            var k = Ui.Div(classes);
            k.AddToClassList("kicker");
            k.Add(Ui.Div("kicker-line"));
            text = Ui.Text(caps, "kicker-text");
            k.Add(text);
            k.Add(Ui.Div("kicker-line", "right"));
            return k;
        }

        /// <summary>Gold line with a diamond in the middle: between a card's header and body.</summary>
        public static VisualElement Rule(params string[] classes)
        {
            var r = Ui.Div(classes);
            r.AddToClassList("banner-rule");
            r.Add(Ui.Div("banner-rule-line", "left"));
            r.Add(Ui.Div("banner-rule-diamond"));
            r.Add(Ui.Div("banner-rule-line", "right"));
            return r;
        }

        /// <summary>Under a title: three diamonds between gold lines that fade out to the sides.</summary>
        public static VisualElement Crest(params string[] classes)
        {
            var r = Ui.Div(classes);
            r.AddToClassList("banner-crest");
            r.Add(Ui.Div("banner-crest-line"));
            r.Add(Gem("banner-crest-gem", "small"));
            r.Add(Gem("banner-crest-gem"));
            r.Add(Gem("banner-crest-gem", "small"));
            r.Add(Ui.Div("banner-crest-line", "right"));
            return r;
        }

        /// <summary>Section title: GOLD CAPS, an optional dim note, then a line fading to the right.</summary>
        public static VisualElement Section(string text, string note, params string[] classes)
        {
            Label _;
            var s = Section(text, out _, classes);
            if (note == null) _.RemoveFromHierarchy();
            else _.text = note;
            return s;
        }

        /// <summary>Section title whose dim note changes (the current pick): set <paramref name="note"/> with Ui.SetText.</summary>
        public static VisualElement Section(string text, out Label note, params string[] classes)
        {
            Label _;
            return Section(text, out _, out note, classes);
        }

        /// <summary>The same with a title that changes too (set it in capitals).</summary>
        public static VisualElement Section(string text, out Label title, out Label note, params string[] classes)
        {
            var s = Ui.Div(classes);
            s.AddToClassList("banner-section");
            title = Ui.Text(text.ToUpperInvariant(), "banner-section-title");
            s.Add(title);
            note = Ui.Text("", "banner-section-note");
            s.Add(note);
            s.Add(Ui.Div("banner-section-line"));
            return s;
        }

        /// <summary>The "this one" marker: a small gold diamond centred on the top edge of a tile or swatch. Add it
        /// to the tile; it shows only while the tile has the <c>picked</c> or <c>equipped</c> class.</summary>
        public static VisualElement Diamond(params string[] classes)
        {
            var d = Ui.Div(classes);
            d.AddToClassList("banner-diamond");
            d.pickingMode = PickingMode.Ignore;
            return d;
        }

        /// <summary>A square segmented control (<c>.seg</c> in the kit's look): add <c>seg-btn</c> buttons and mark the
        /// picked one <c>selected</c>.</summary>
        public static VisualElement Seg(params string[] classes)
        {
            var s = Ui.Div(classes);
            s.AddToClassList("seg");
            s.AddToClassList("banner-seg");
            return s;
        }

        /// <summary>A framed icon: <paramref name="sprite"/> in a square, 2 px gold frame on the deep background (a window's
        /// or panel's head icon, a plaque's icon). Size it in the screen's USS.</summary>
        public static VisualElement Frame(VisualElement sprite, params string[] classes)
        {
            var f = Ui.Div(classes);
            f.AddToClassList("banner-frame");
            if (sprite == null) return f; // filled later (the bank's tab editor)
            sprite.AddToClassList("banner-frame-sprite");
            f.Add(sprite);
            return f;
        }

        /// <summary>A panel's head, the shop's look: at the left <paramref name="sprite"/> in a square gold frame and
        /// <paramref name="left"/> (extras such as the coins), a gold rule to the TITLE on a wooden plank in the middle,
        /// then the rule again and <paramref name="right"/> (a tag, buttons). <paramref name="col"/>, under the row, takes
        /// the bar and a subtitle (centred). Portrait drops the rules and the plank fills the row. Windows and popups use it
        /// too (class "window-plank-head", the close box in <paramref name="right"/>).</summary>
        public static VisualElement Head(VisualElement sprite, string title, out VisualElement left, out VisualElement right, out VisualElement col, params string[] classes)
        {
            var head = Ui.Div(classes);
            head.AddToClassList("banner-head");
            var row = Ui.Div("banner-head-row");
            var l = Ui.Div("banner-head-side", "left");
            if (sprite != null) l.Add(Frame(sprite, "banner-head-frame")); // null: no icon (some popups)
            left = Ui.Div("banner-head-slot", "left");
            l.Add(left);
            l.Add(HeadRule(false));
            row.Add(l);
            var plank = Plank(title.ToUpperInvariant(), false, "banner-head-plank");
            row.Add(plank);
            var r = Ui.Div("banner-head-side", "right");
            r.Add(HeadRule(true));
            right = Ui.Div("banner-head-slot", "right");
            r.Add(right);
            row.Add(r);
            head.Add(row);
            col = Ui.Div("banner-head-col");
            head.Add(col);
            return head;
        }

        /// <summary><see cref="Head(VisualElement, string, out VisualElement, out VisualElement, out VisualElement, string[])"/>
        /// with no left extras; <paramref name="titleRow"/> is the right slot (a tag, "LV 12").</summary>
        public static VisualElement Head(VisualElement sprite, string title, out VisualElement titleRow, out VisualElement col, params string[] classes)
        {
            VisualElement left;
            return Head(sprite, title, out left, out titleRow, out col, classes);
        }

        /// <summary>The head's gold line fading toward the plank, a ◆ at the plank's end (<paramref name="right"/>: the
        /// mirror, right of the plank).</summary>
        static VisualElement HeadRule(bool right)
        {
            var r = Ui.Div("banner-head-rule");
            r.EnableInClassList("right", right);
            var line = Ui.Div("banner-head-rule-line");
            var dia = Ui.Div("banner-head-rule-diamond");
            if (right) { r.Add(dia); r.Add(line); }
            else { r.Add(line); r.Add(dia); }
            return r;
        }

        /// <summary>A well: <paramref name="sprite"/> in a square box with a thin gold-dark edge on the deep background
        /// (a row's or card's icon). Size it in the screen's USS.</summary>
        public static VisualElement Well(VisualElement sprite, params string[] classes)
        {
            var w = Ui.Div(classes);
            w.AddToClassList("banner-well");
            sprite.AddToClassList("banner-well-sprite");
            w.Add(sprite);
            return w;
        }
    }
}
