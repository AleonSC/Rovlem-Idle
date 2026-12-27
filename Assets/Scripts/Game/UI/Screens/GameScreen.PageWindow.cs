using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    // Page windows: the wiki and Settings open as big as a page, over the page you were on. That page stays as it was
    // (scroll, tab, what's picked, still live), so closing the window puts you back in the same spot. And from the wiki,
    // a "Where to get it" row goes to its node (GoToNode).
    public sealed partial class GameScreen
    {
        /// <summary>The layer dims the page and holds the open window; a new one each time, so one still fading out is left to it.</summary>
        VisualElement overLayer;
        Panel over;
        string overKey;

        static bool IsPageWindow(string key) { return key == WikiKey || key == SettingsKey; }

        /// <summary>The wiki or Settings is up. Escape can close the layer by itself (over a popup it counts as one,
        /// <see cref="Popup.CloseTop"/>): <see cref="RefreshPageWindow"/> then tidies up.</summary>
        bool PageWindowUp { get { return over != null && IsOpen(overLayer); } }

        /// <summary>Opens the wiki or Settings over the page (already open: brings it over whatever has opened since).</summary>
        Panel OpenPageWindow(string key)
        {
            var p = PanelFor(key);
            bool up = PageWindowUp, covered = CoveredByWindow();
            if (up && overKey == key)
            {
                if (covered) HostOver(true);
                return p;
            }
            if (over != null) EndPageWindow(); // the other one: its layer stays and takes this one
            if (!up)
            {
                overLayer = Ui.Div("page-window");
                var layer = overLayer;
                // The dim round it closes it, as with every window.
                layer.RegisterCallback<ClickEvent>(e => { if (e.target == layer && layer == overLayer) ClosePageWindow(); });
            }
            overLayer.Clear();
            overLayer.EnableInClassList("wiki-window", key == WikiKey);
            var frame = key == SettingsKey ? Banner.Card("page-window-frame") : Ui.Div("page-window-frame");
            frame.Add(p.Root);
            // Settings has its close box in its own head; the book has no head, so the box sits at the window's corner.
            if (key == WikiKey) frame.Add(Ui.CloseBtn(ClosePageWindow, "Close", "window-close", "page-window-close"));
            overLayer.Add(frame);
            over = p;
            overKey = key;
            if (!up || covered) HostOver(covered);
            if (!up) Popup.AnimateIn(overLayer);
            p.OnShow();
            MarkSelected();
            return p;
        }

        /// <summary>The skill bar's entry or the Settings icon: opens it, or closes it if it's the one open.</summary>
        void TogglePageWindow(string key)
        {
            if (PageWindowUp && overKey == key) ClosePageWindow();
            else OpenPageWindow(key);
        }

        void ClosePageWindow()
        {
            if (over == null) return;
            Popup.Dismiss(overLayer);
            EndPageWindow();
            MarkSelected();
        }

        /// <summary>The window is closing or changing: nothing is open over the page now.</summary>
        void EndPageWindow()
        {
            over.OnHide();
            if (overKey == WikiKey) ClearTopSearch();
            over = null;
            overKey = null;
        }

        /// <summary>A profile opened or closed: gone at once.</summary>
        void DropPageWindow()
        {
            if (overLayer != null) overLayer.RemoveFromHierarchy();
            overLayer = null;
            over = null;
            overKey = null;
            ClearTopSearch();
        }

        /// <summary>The wiki closed: the top bar's search is over too, so the same words can be typed again.</summary>
        void ClearTopSearch()
        {
            lastTopSearch = "";
            topSearch.value = "";
        }

        /// <summary>Something is up that would cover the page (the gear window, a popup): the wiki opens over that instead,
        /// so closing it goes back to there.</summary>
        bool CoveredByWindow()
        {
            bool onTop = PageWindowUp && overLayer.ClassListContains("on-top"); // already over the windows, and the popups before it
            if (!onTop)
                foreach (var w in new Window[] { potionWindow, gearWindow, menuWindow, skillsSheet, moreSheet })
                    if (w != null && w.IsOpen) return true;
            bool popup = false;
            foreach (var c in AppRoot().Children())
            {
                if (onTop && c == overLayer) popup = false;
                else if (c != overLayer && c.ClassListContains("popup-layer") && !c.ClassListContains("ui-closing")) popup = true;
            }
            return popup;
        }

        /// <summary>The themed ".app" root, where popups go.</summary>
        VisualElement AppRoot()
        {
            var host = Root;
            while (host.parent != null && !host.ClassListContains("app")) host = host.parent;
            return host;
        }

        /// <summary>Where the layer goes: in the page area, or as a popup over the whole screen (its frame then kept on the
        /// page area by <see cref="PlaceOver"/>).</summary>
        void HostOver(bool onTop)
        {
            overLayer.EnableInClassList("popup-layer", onTop);
            overLayer.EnableInClassList("on-top", onTop);
            (onTop ? AppRoot() : content).Add(overLayer);
            PlaceOver();
        }

        /// <summary>Over the whole screen: padding that leaves the frame just the page area.</summary>
        void PlaceOver()
        {
            if (!overLayer.ClassListContains("on-top")) return;
            Rect at = content.worldBound, all = overLayer.worldBound;
            if (!(at.width > 0) || !(at.height > 0) || !(all.width > 0) || !(all.height > 0)) return; // not laid out yet
            var s = overLayer.style;
            s.paddingLeft = Mathf.Max(0, at.xMin - all.xMin);
            s.paddingTop = Mathf.Max(0, at.yMin - all.yMin);
            s.paddingRight = Mathf.Max(0, all.xMax - at.xMax);
            s.paddingBottom = Mathf.Max(0, all.yMax - at.yMax);
        }

        /// <summary>Each frame, after the page's own Refresh.</summary>
        void RefreshPageWindow()
        {
            if (over == null) return;
            if (!IsOpen(overLayer)) { EndPageWindow(); MarkSelected(); return; } // Escape closed it
            PlaceOver();
            try { over.Refresh(); } catch (System.Exception e) { UiRoot.Report(e); }
        }

        /// <summary>From a wiki page's "Where to get it": everything over the page closes, and the node's skill page opens at it.</summary>
        void GoToNode(string skillId, string nodeId)
        {
            if (game == null) return;
            var node = game.Content.Node(skillId, nodeId);
            if (node == null || !Wiki.CanVisit(game, node)) return;
            ClosePageWindow();
            foreach (var w in new Window[] { potionWindow, gearWindow, menuWindow, skillsSheet, moreSheet }) if (w != null) w.Close();
            while (Popup.CloseTop(AppRoot())) { }
            if (shownKey != skillId) Select(skillId);
            var page = shown as SkillPanel;
            if (page != null) page.ShowNode(node);
        }
    }
}
