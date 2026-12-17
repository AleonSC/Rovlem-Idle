using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// An empty slot's one "Choose" box (a pen slot, a farm plot, the compost bin): a dashed panel with a "+" well, a gold
    /// title and a note or two under it. A click opens <see cref="ChoosePicker"/>.
    /// </summary>
    public sealed class ChooseBox
    {
        public readonly VisualElement Root;
        readonly Label note, extra;

        public ChooseBox(string title, Action onClick, params string[] classes)
        {
            Root = Ui.Div(classes);
            Root.AddToClassList("choose-box");
            var well = Ui.Div("choose-box-well");
            well.Add(Art.Sprite(Art.Load("Ui", "icon_plus"), 0, "+", "choose-box-plus"));
            Root.Add(well);
            var col = Ui.Div("choose-box-col");
            col.Add(Ui.Text(title.ToUpperInvariant(), "choose-box-title"));
            note = Ui.Text("", "choose-box-note");
            col.Add(note);
            extra = Ui.Text("", "choose-box-note", "choose-box-extra");
            col.Add(extra);
            Ui.Show(extra, false);
            Root.Add(col);
            Ui.OnClick(Root, e => { e.StopPropagation(); onClick(); });
        }

        /// <summary>The note under the title ("3 ready in your bank"); <paramref name="none"/> reads it in red.</summary>
        public void SetNote(string text, bool none)
        {
            Ui.SetText(note, text);
            note.EnableInClassList("none", none);
        }

        /// <summary>A second note (the plot's compost line); null hides it. <paramref name="good"/> reads it in green.</summary>
        public void SetExtra(string text, bool good)
        {
            Ui.Show(extra, text != null);
            if (text != null) Ui.SetText(extra, text);
            extra.EnableInClassList("good", good);
        }
    }

    /// <summary>
    /// The popup a <see cref="ChooseBox"/> opens, like the food and potion pickers: a tile per thing in your bank (its
    /// count top-right, its name or a note at the bottom); one your level doesn't allow yet is greyed with a lock and a
    /// red LV tag. A snapshot: built when opened, closed once a pick works.
    /// </summary>
    public static class ChoosePicker
    {
        public sealed class Option
        {
            public VisualElement Icon;
            public string Name;
            public long Have;
            public int Level;        // shown on a locked tile
            public bool Locked;      // your level is too low
            public bool Selected;    // the one in use / picked
            public string Corner;    // bottom-left note instead of the name ("5→1")
            public Func<bool> Pick;  // true closes the popup
            public Action<VisualElement> Hover; // attaches the tile's hover card
            public string Guide;     // the tutorial wants this one picked: a gold glow
        }

        /// <summary>Open the popup under <paramref name="from"/>'s app root. <paramref name="foot"/> (may be null) goes under
        /// the tiles; <paramref name="none"/> is shown instead of the tiles when there are none.</summary>
        public static VisualElement Open(VisualElement from, Texture2D icon, string title, string subtitle, List<Option> options,
            string none, VisualElement foot)
        {
            var body = Ui.Div("choose-popup-body");
            body.Add(Ui.Text(subtitle, "choose-popup-sub"));
            var tiles = Ui.Div("food-tiles", "choose-tiles");
            body.Add(tiles);
            VisualElement layer = null;
            foreach (var o in options)
            {
                var opt = o;
                tiles.Add(Tile(opt, () => { if (opt.Pick != null && opt.Pick() && layer != null) Popup.Dismiss(layer); }));
            }
            if (options.Count == 0) body.Add(Ui.Text(none, "choose-popup-none"));
            if (foot != null)
            {
                foot.AddToClassList("choose-popup-foot");
                body.Add(foot);
            }
            layer = Popup.Open(from, icon, title, null, body, "food-popup", "choose-popup");
            return layer;
        }

        /// <summary>One tile; <paramref name="click"/> runs on a click.</summary>
        public static VisualElement Tile(Option o, Action click)
        {
            var t = Ui.Div("food-tile", "choose-tile");
            t.EnableInClassList("selected", o.Selected);
            t.EnableInClassList("locked", o.Locked);
            t.Add(o.Icon);
            if (o.Locked) t.Add(Art.Sprite(Art.Load("Ui", "lock"), 0, "Locked", "choose-tile-lock"));
            t.Add(Ui.Text("×" + Format.Compact(o.Have), "food-tile-count"));
            if (o.Locked) t.Add(Banner.Tag("LV " + o.Level, "small", "choose-tile-level"));
            else if (o.Corner != null) t.Add(Ui.Text(o.Corner, "food-tile-heal"));
            else if (o.Name != null) t.Add(Ui.Text(o.Name, "choose-tile-name"));
            if (o.Hover != null) o.Hover(t);
            t.EnableInClassList("guided", o.Guide != null);
            Ui.OnClick(t, e => { e.StopPropagation(); click(); });
            return t;
        }
    }
}
