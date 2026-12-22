using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// A dialog over the whole screen. Built when opened (a snapshot, no per-frame refresh); closes on the
    /// Close button or a click on the dim background. Goes inside the themed ".app" root so skins apply.
    /// </summary>
    public static class Popup
    {
        /// <summary>Close the newest open popup under <paramref name="app"/> (Android back). False if none is open.</summary>
        public static bool CloseTop(VisualElement app)
        {
            VisualElement top = null;
            foreach (var c in app.Children()) if (c.ClassListContains("popup-layer") && !c.ClassListContains("ui-closing")) top = c;
            if (top == null) return false;
            Dismiss(top);
            return true;
        }

        /// <summary>Seconds the open/close motion takes (".ui-anim" in modal.uss).</summary>
        public const float AnimSeconds = 0.14f;

        /// <summary>Animate a layer in: add the classes, show it, and a frame later ".ui-open" starts the transition.</summary>
        public static void AnimateIn(VisualElement layer)
        {
            layer.AddToClassList("ui-anim");
            layer.RemoveFromClassList("ui-closing");
            UiRoot.After(0.02f, () => { if (!layer.ClassListContains("ui-closing")) layer.AddToClassList("ui-open"); });
            AudioManager.Sfx("open", 0.5f);
        }

        /// <summary>Close a popup layer: it shrinks and fades, then leaves the tree. Safe to call twice.</summary>
        public static void Dismiss(VisualElement layer)
        {
            if (layer.ClassListContains("ui-closing") || layer.parent == null) return;
            layer.AddToClassList("ui-closing");
            layer.RemoveFromClassList("ui-open");
            layer.pickingMode = PickingMode.Ignore;
            AudioManager.Sfx("close", 0.4f);
            UiRoot.After(AnimSeconds, () => layer.RemoveFromHierarchy());
        }

        public static VisualElement Open(VisualElement from, string title, VisualElement body, params string[] classes)
        {
            return Open(from, null, title, null, body, classes);
        }

        /// <summary>A popup with a Window's full head: <paramref name="icon"/> in a gold frame left of the title plank and
        /// <paramref name="subtitle"/> under it: a dim label the caller keeps updating, or any element (the About window's gold kicker). Either may be null.</summary>
        public static VisualElement Open(VisualElement from, Texture2D icon, string title, VisualElement subtitle, VisualElement body, params string[] classes)
        {
            VisualElement layer = null;
            var dialog = Banner.Card("card", "modal", "popup"); // the banner card, as a Window
            foreach (var c in classes) dialog.AddToClassList(c);
            // Same head as a Window (Banner.Head): the icon, "◆ TITLE ◆" on a plank, the close box at the right, the
            // subtitle centred under it. No icon: a spacer as wide as the close box keeps the plank centred.
            VisualElement left, right, col;
            var head = Banner.Head(icon != null ? Art.Sprite(icon, 0, title) : null, title, out left, out right, out col, "window-plank-head", "popup-head");
            if (icon == null) left.Add(Ui.Div("popup-head-spacer"));
            right.Add(Ui.CloseBtn(() => Dismiss(layer), "Close", "window-close"));
            if (subtitle != null)
            {
                subtitle.AddToClassList("popup-subtitle");
                col.Add(subtitle);
            }
            dialog.Add(head);
            // Scrolls once the dialog hits its max-height (short phone screens), so the head stays on screen.
            var scroll = new Carousel("modal-scroll") { FitContent = true };
            scroll.Add(body);
            dialog.Add(scroll);
            layer = OpenCard(from, dialog);
            return layer;
        }

        /// <summary>Opens a card built by the caller (its own head and close box; TutorialWindow) as a popup: a click on the
        /// dim background or back closes it.</summary>
        public static VisualElement OpenCard(VisualElement from, VisualElement card)
        {
            var host = from;
            while (host.parent != null && !host.ClassListContains("app")) host = host.parent;
            var layer = Ui.Div("modal-layer", "popup-layer");
            layer.Add(card);
            layer.RegisterCallback<ClickEvent>(e => { if (e.target == layer) Dismiss(layer); });
            host.Add(layer);
            AnimateIn(layer);
            return layer;
        }

        /// <summary>Keeps a popup's body up to date while it is open: <paramref name="fill"/> builds it, and builds it again
        /// (cleared first) whenever <paramref name="key"/> (a cheap summary of what it shows) changes, checked twice a
        /// second. For popups whose numbers move while you work (the proficiency ones).</summary>
        public static void Live(VisualElement layer, VisualElement body, Func<long> key, Action<VisualElement> fill)
        {
            long shown = key();
            layer.schedule.Execute(() =>
            {
                long k = key();
                if (k == shown) return;
                shown = k;
                body.Clear();
                fill(body);
            }).Every(500);
        }
    }
}
