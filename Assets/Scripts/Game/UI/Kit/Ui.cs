using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>Small builders so screens read like layout, plus change-only setters (no per-frame churn).</summary>
    public static class Ui
    {
        /// <summary>Tags a container's first and last children "first" / "last" (USS has no :first-child).</summary>
        public static void MarkEnds(VisualElement parent)
        {
            int n = parent.childCount;
            for (int i = 0; i < n; i++)
            {
                parent[i].EnableInClassList("first", i == 0);
                parent[i].EnableInClassList("last", i == n - 1);
            }
        }

        /// <summary>Makes an element and everything in it click-through (overlays that must not block the UI under them).</summary>
        public static void NoPicking(VisualElement e)
        {
            e.pickingMode = PickingMode.Ignore;
            foreach (var c in e.Children()) NoPicking(c);
        }

        /// <summary>A second click this soon after the first is part of a double-click. Buttons whose meaning
        /// changes when clicked (Fight becomes retreat, Start becomes Skip, Sell becomes Sure?) ignore it.</summary>
        public const float DoubleClickSeconds = 0.5f;

        /// <summary>True if this click is the second half of a double-click on a button that just changed meaning;
        /// <paramref name="lastClick"/> remembers the click that changed it.</summary>
        public static bool TooSoon(float lastClick)
        {
            return Time.unscaledTime - lastClick < DoubleClickSeconds;
        }

        public static VisualElement Div(params string[] classes)
        {
            var e = new VisualElement();
            foreach (var c in classes) e.AddToClassList(c);
            return e;
        }

        public static Label Text(string text, params string[] classes)
        {
            var l = new Label(text);
            foreach (var c in classes) l.AddToClassList(c);
            return l;
        }

        /// <summary>Make a non-button element clickable: registers the click and marks it <c>clickable</c>, so the
        /// pointer gets the hover tick like a button does. Use this instead of a bare ClickEvent callback.</summary>
        public static void OnClick(VisualElement e, EventCallback<ClickEvent> onClick)
        {
            e.AddToClassList("clickable");
            e.RegisterCallback(onClick);
        }

        public static Button Btn(string text, Action onClick, params string[] classes)
        {
            var b = new Button(onClick) { text = text };
            b.AddToClassList("btn");
            foreach (var c in classes) b.AddToClassList(c);
            return b;
        }

        /// <summary>
        /// A small ghost button showing one pixel icon from Art/Ui (chevrons, close, ...). Use it for every icon-only
        /// button instead of a text symbol (▲, ›, ✕): the default font has few symbol glyphs, and art matches the rest.
        /// </summary>
        public static Button IconBtn(string icon, Action onClick, string hint, params string[] classes)
        {
            var b = Btn("", onClick, "btn-ghost", "btn-small", "btn-icon");
            foreach (var c in classes) b.AddToClassList(c);
            b.Add(Art.Sprite(Art.Load("Ui", icon), 0, hint, "btn-icon-img"));
            HoverCard.Hint(b, hint);
            return b;
        }

        /// <summary>
        /// A close/cancel button: the pixel "x" (Art/Ui/icon_close) as a small ghost icon button. Use it instead of a "✕"
        /// label: the default font has no ✕, so the button shows up empty on device. Every Window and Popup has one
        /// top-right; don't add a "Close" text button.
        /// </summary>
        public static Button CloseBtn(Action onClick, string hint, params string[] classes)
        {
            var b = IconBtn("icon_close", onClick, hint, "btn-close");
            foreach (var c in classes) b.AddToClassList(c);
            return b;
        }

        /// <summary>A text button led by a pixel icon from Art/Ui (e.g. chevron_left + "Back").</summary>
        public static Button IconTextBtn(string icon, string text, Action onClick, params string[] classes)
        {
            var b = Btn("", onClick, classes);
            b.AddToClassList("btn-icon-text");
            b.Add(Art.Sprite(Art.Load("Ui", icon), 0, text, "btn-icon-img"));
            b.Add(Text(text, "btn-icon-label"));
            return b;
        }

        public static void SetText(Label l, string text)
        {
            if (l.text != text) l.text = text;
        }

        public static void SetText(Button b, string text)
        {
            if (b.text != text) b.text = text;
        }

        /// <summary>A small count pip in the corner of a tab or chip ("3 new"): click-through, hidden until
        /// <see cref="SetPip"/> gives it a count. <paramref name="cls"/> places and styles it.</summary>
        public static Label Pip(VisualElement parent, string cls)
        {
            var l = Text("", cls);
            l.pickingMode = PickingMode.Ignore;
            Show(l, false);
            parent.Add(l);
            return l;
        }

        /// <summary>Shows a <see cref="Pip"/> as "n" + <paramref name="suffix"/>, hidden while n is 0.</summary>
        public static void SetPip(Label pip, int n, string suffix = "")
        {
            Show(pip, n > 0);
            if (n > 0) SetText(pip, n + suffix);
        }

        /// <summary>Marks "selected" on the children of a chip row whose userData equals <paramref name="value"/> and
        /// clears it on the other chips (children without userData, such as a row's label, are left alone).</summary>
        public static void MarkSelected(VisualElement row, object value)
        {
            foreach (var c in row.Children())
                if (c.userData != null) c.EnableInClassList("selected", Equals(c.userData, value));
        }

        /// <summary>List.Sort isn't stable: this keeps the list's current order for ties, so rows don't jump around.</summary>
        public static void StableSort<T>(List<T> list, Comparison<T> cmp)
        {
            int n = list.Count;
            if (n < 2) return;
            var a = list.ToArray();
            var b = new T[n];
            // Bottom-up merge sort: runs of 1, 2, 4... merged left run first on ties.
            for (int width = 1; width < n; width *= 2)
            {
                for (int lo = 0; lo < n; lo += 2 * width)
                {
                    int mid = Math.Min(lo + width, n), hi = Math.Min(lo + 2 * width, n), i = lo, j = mid, k = lo;
                    while (i < mid && j < hi) b[k++] = cmp(a[j], a[i]) < 0 ? a[j++] : a[i++];
                    while (i < mid) b[k++] = a[i++];
                    while (j < hi) b[k++] = a[j++];
                }
                var t = a; a = b; b = t;
            }
            for (int i = 0; i < n; i++) list[i] = a[i];
        }

        /// <summary>A Needs line's bank count, "(12)", marked <c>short</c> (red) while under <paramref name="need"/>.</summary>
        public static void SetHave(Label have, long n, long need)
        {
            SetText(have, "(" + Lemrov.Util.Format.Compact(n) + ")");
            have.EnableInClassList("short", n < need);
        }

        /// <summary>"LV 5" tag for the top-left of a card's art: the default way to show a level requirement.
        /// Put it inside a positioned art box; a <c>.locked</c> card turns it red.</summary>
        public static Label LevelBadge(int level) { return Text("LV " + level, "level-badge"); }

        /// <summary>Show or hide with the USS "hidden" class (change-only, no inline style).</summary>
        public static void Show(VisualElement e, bool show) { e.EnableInClassList("hidden", !show); }

        /// <summary>Panel header: badge, then a column with the title. Add more lines to <paramref name="col"/>.</summary>
        public static VisualElement Header(VisualElement badge, string title, out VisualElement col)
        {
            var header = Div("panel-header");
            header.Add(badge);
            col = Div("header-col");
            col.Add(Text(title, "h1"));
            header.Add(col);
            return header;
        }

        /// <summary>Centered gold card title between two ruled lines with diamonds: ──◆ TITLE ◆──. Returns the
        /// header; <paramref name="title"/> is its label, for titles that change.</summary>
        public static VisualElement FancyHeader(string text, out Label title)
        {
            var head = Div("fancy-header");
            head.Add(Div("fancy-line"));
            head.Add(Div("fancy-diamond"));
            title = Text(text, "fancy-title");
            head.Add(title);
            head.Add(Div("fancy-diamond"));
            head.Add(Div("fancy-line"));
            return head;
        }

        public static VisualElement FancyHeader(string text) { Label _; return FancyHeader(text, out _); }

        /// <summary>Panel header with a one-line dim subtitle.</summary>
        public static VisualElement Header(VisualElement badge, string title, string subtitle)
        {
            VisualElement col;
            var header = Header(badge, title, out col);
            col.Add(Text(subtitle, "dim", "small"));
            return header;
        }

        /// <summary>
        /// A popup that floats up and goes away (damage numbers, coin gains, "Caught!"): added to
        /// <paramref name="layer"/>, gets <paramref name="riseClass"/> next frame (a USS transition), removed after <paramref name="life"/>.
        /// </summary>
        public static void FloatUp(VisualElement layer, VisualElement pop, string riseClass, float life)
        {
            NoPicking(pop); // children too: a pop-up over the tree/monster must never take the tap meant for it
            layer.Add(pop);
            UiRoot.After(0.02f, () => pop.AddToClassList(riseClass));
            UiRoot.After(life, () => pop.RemoveFromHierarchy());
        }

        /// <summary>"Shrimp ×12 (heals 30)", or null when no food is chosen.</summary>
        public static string FoodText(Game game)
        {
            var food = game.Content.Item(game.State.FoodItemId);
            return food == null ? null : food.Name + " ×" + Lemrov.Util.Format.Compact(game.State.Bank.Count(food.Id)) + " (heals " + food.Heal + ")";
        }

        /// <summary>"94 / 100": current HP (rounded up, see <see cref="PlayerHealth.Shown"/>) over the maximum.</summary>
        public static string HpText(GameState s)
        {
            return Lemrov.Util.Format.Whole(PlayerHealth.Shown(s)) + " / " + Lemrov.Util.Format.Whole(PlayerHealth.Max(s));
        }

        /// <summary>A box that folds sideways: a tab on its left edge (caret and a vertical <paramref name="label"/>)
        /// toggles "open" on <paramref name="box"/>; closed, only the tab shows. Returns the body to fill. Saved per key.</summary>
        public static VisualElement SideFold(VisualElement box, string label, string hint, string key, bool defaultOpen = true)
        {
            box.AddToClassList("side-fold");
            var tab = Div("side-fold-tab");
            tab.Add(Text("▸", "loot-caret", "side-fold-caret"));
            tab.Add(Text(label, "side-fold-label"));
            HoverCard.Hint(tab, hint);
            box.Add(tab);
            var body = Div("side-fold-body");
            box.Add(body);
            FoldMotion.BindMorph(box, key, defaultOpen, true, tab);
            return body;
        }

        /// <summary>Clicking <paramref name="head"/> toggles "open" on <paramref name="box"/>. Closed (or <paramref name="defaultOpen"/>) until first toggled; saved per key.</summary>
        public static void Fold(VisualElement box, VisualElement head, string key, bool defaultOpen = false)
        {
            box.EnableInClassList("open", Settings.IsOpen(key, defaultOpen));
            Ui.OnClick(head, e =>
            {
                bool open = !box.ClassListContains("open");
                box.EnableInClassList("open", open);
                Settings.SetOpen(key, open);
            });
        }

        /// <summary>A small "–" / "+" button that toggles "minimized" on <paramref name="card"/> (USS hides its
        /// ".min-body" children). Open until first toggled; saved per key.</summary>
        public static Button MinimizeButton(VisualElement card, string key)
        {
            Button btn = null;
            Action apply = null;
            btn = IconBtn("icon_minus", () => { Settings.SetOpen(key, card.ClassListContains("minimized")); apply(); }, "Minimize", "min-btn");
            var icon = btn[0]; // pixel art, not a "–"/"+" glyph (the font lacks most symbols)
            apply = () =>
            {
                bool min = !Settings.IsOpen(key, true);
                card.EnableInClassList("minimized", min);
                Art.Set(icon, Art.Load("Ui", min ? "icon_plus" : "icon_minus"));
                HoverCard.Hint(btn, min ? "Expand" : "Minimize");
            };
            apply();
            return btn;
        }

        /// <summary>Adds the class for a moment, for one-shot USS transitions (click pulse, flash).</summary>
        public static void Pulse(VisualElement e, string cls, float seconds = 0.12f)
        {
            e.AddToClassList(cls);
            UiRoot.After(seconds, () => e.RemoveFromClassList(cls));
        }
    }
}
