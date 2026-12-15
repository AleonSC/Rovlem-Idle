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

        /// <summary>A popup with a Window's full head: <paramref name="icon"/> in a gold frame before the h1 and
        /// <paramref name="subtitle"/> under it: a dim label the caller keeps updating, or any element (the About window's gold kicker). Either may be null.</summary>
        public static VisualElement Open(VisualElement from, Texture2D icon, string title, VisualElement subtitle, VisualElement body, params string[] classes)
        {
            var host = from;
            while (host.parent != null && !host.ClassListContains("app")) host = host.parent;
            var layer = Ui.Div("modal-layer", "popup-layer");
            var dialog = Banner.Card("card", "modal", "popup"); // the banner card, as a Window
            foreach (var c in classes) dialog.AddToClassList(c);
            // Same head as a Window: the h1 title, then the pixel close box top-right, then a ◆ rule.
            var head = Ui.Div("row", "window-head", "popup-head");
            if (icon != null) head.Add(Banner.Frame(Art.Sprite(icon, 0, title), "window-icon"));
            var col = Ui.Div("header-col", "popup-title");
            col.Add(Ui.Text(title, "h1"));
            if (subtitle != null)
            {
                subtitle.AddToClassList("popup-subtitle");
                col.Add(subtitle);
            }
            head.Add(col);
            head.Add(Ui.CloseBtn(() => Dismiss(layer), "Close", "window-close"));
            dialog.Add(head);
            dialog.Add(Banner.Rule("window-rule"));
            // Scrolls once the dialog hits its max-height (short phone screens), so the head stays on screen.
            var scroll = new Carousel("modal-scroll") { FitContent = true };
            scroll.Add(body);
            dialog.Add(scroll);
            layer.Add(dialog);
            layer.RegisterCallback<ClickEvent>(e => { if (e.target == layer) Dismiss(layer); });
            host.Add(layer);
            AnimateIn(layer);
            return layer;
        }
    }
}
