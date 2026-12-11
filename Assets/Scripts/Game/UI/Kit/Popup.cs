using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Rovlem.Util;

namespace Rovlem.Unity.UI
{
    /// <summary>Rounded progress bar: a track with a fill whose width follows Set(0..1).</summary>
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
            foreach (var c in app.Children()) if (c.ClassListContains("popup-layer")) top = c;
            if (top == null) return false;
            top.RemoveFromHierarchy();
            return true;
        }

        public static VisualElement Open(VisualElement from, string title, VisualElement body, params string[] classes)
        {
            var host = from;
            while (host.parent != null && !host.ClassListContains("app")) host = host.parent;
            var layer = Ui.Div("modal-layer", "popup-layer");
            var dialog = Ui.Div("card", "modal", "popup");
            foreach (var c in classes) dialog.AddToClassList(c);
            dialog.Add(Ui.Text(title, "popup-title"));
            // Scrolls once the dialog hits its max-height (short phone screens), so Close stays on screen.
            var scroll = new Carousel("modal-scroll") { FitContent = true };
            scroll.Add(body);
            dialog.Add(scroll);
            dialog.Add(Ui.Btn("Close", () => layer.RemoveFromHierarchy(), "btn-ghost", "popup-close"));
            layer.Add(dialog);
            layer.RegisterCallback<ClickEvent>(e => { if (e.target == layer) layer.RemoveFromHierarchy(); });
            host.Add(layer);
            return layer;
        }
    }
}
