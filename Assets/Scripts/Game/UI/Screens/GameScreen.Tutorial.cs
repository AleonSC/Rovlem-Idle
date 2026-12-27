using System.Collections.Generic;
using UnityEngine.UIElements;
using UnityEngine;

namespace Lemrov.Unity.UI
{
    // The tutorial (Tutorial.cs) on screen: sidebar entries, tabs, tiles and top-bar buttons show only once reached;
    // the tracker card; the guide (a glow and pointer on what to click next); Hale's dialog opening by itself when a step
    // begins; and one-time tips (Tips.cs).
    public sealed partial class GameScreen : Panel
    {
        TutorialTracker tracker;
        TutorialGuide guide;
        /// <summary>The sidebar key of the panel on show (<see cref="Select"/>).</summary>
        string shownKey;
        Label moreSoon;
        VisualElement tutorialLayer, tipLayer, offerLayer, notifyLayer;
        /// <summary>The profile the notifications question was opened for (once per visit: closing it unanswered asks next time).</summary>
        string notifyAskedFor;
        Throttle reachCheck, tipCheck;
        /// <summary>Elements that aren't nav items but follow a reach key: top-bar buttons and More tiles.</summary>
        readonly List<KeyValuePair<string, VisualElement>> reachExtras = new List<KeyValuePair<string, VisualElement>>();
        /// <summary>The More sheet's window tiles (rebuilt with the sidebar).</summary>
        readonly List<KeyValuePair<string, VisualElement>> reachTiles = new List<KeyValuePair<string, VisualElement>>();

        void BuildTutorial()
        {
            tracker = new TutorialTracker(OpenTutorial);
            PlaceTracker();
            // Over the sheets (portrait's Skills tiles), under the windows' dialogs and every popup opened later.
            guide = new TutorialGuide();
            Root.Insert(Root.IndexOf(windowHost) + 1, guide.Root);
        }

        /// <summary>The reach key of a sidebar key: a skill id, or "#bank" without the '#'.</summary>
        static string ReachKey(string navKey) { return navKey.StartsWith("#") ? navKey.Substring(1) : navKey; }

        bool Reached(string navKey) { return game != null && Tutorial.Reached(game.Content, game.State, ReachKey(navKey)); }

        /// <summary>Hide what isn't reached yet: nav items (and a group with none left), tiles, tabs and top-bar buttons.</summary>
        void RefreshReach(bool now)
        {
            if (!now && !reachCheck.Due(0.25f)) return;
            var groups = new Dictionary<VisualElement, bool>();
            foreach (var n in navItems)
            {
                bool on = Reached(n.Key);
                Ui.Show(n.Root, on);
                var g = GroupOf(n.Root);
                if (g != null) { bool any; groups.TryGetValue(g, out any); groups[g] = any || on; }
            }
            foreach (var kv in groups) Ui.Show(kv.Key, kv.Value);
            foreach (var s in sections)
            {
                s.Shown = 0;
                foreach (var n in s.Items) if (!n.Root.ClassListContains("hidden")) s.Shown++;
            }
            RefreshTabs();
            foreach (var kv in reachExtras) Ui.Show(kv.Value, Reached(kv.Key));
            foreach (var kv in reachTiles) Ui.Show(kv.Value, Reached(kv.Key));
            Ui.Show(tabs[CombatKey], Reached(CombatKey));
            Ui.Show(tabs[ShopKey], Reached(ShopKey));
            if (moreSoon != null) Ui.Show(moreSoon, Tutorial.Active(game.State));
        }

        static VisualElement GroupOf(VisualElement e)
        {
            for (var p = e.parent; p != null; p = p.parent) if (p.ClassListContains("nav-group")) return p;
            return null;
        }

        /// <summary>Each frame: the tracker, then (when nothing else is on screen) Hale's dialog, the notifications
        /// question or a tip.</summary>
        void RefreshTutorial()
        {
            tracker.Refresh(game);
            RefreshReach(false);
            RefreshGuide();
            if (OpenOfferIfDue() || IsOpen(offerLayer)) return;
            if (game.IsSimulating || runner.PendingOfflineReport != null || Transitions.Busy || Reaper.Awaits(game.State)) return;
            if (IsOpen(tutorialLayer) || IsOpen(tipLayer)) return;
            if (Tutorial.DialogDue(game.Content, game.State)) { OpenTutorial(); return; }
            if (RefreshTour()) return;
            if (IsOpen(notifyLayer)) return;
            if (notifyAskedFor != game.State.ProfileId && NotifyPopup.Due(game))
            {
                notifyAskedFor = game.State.ProfileId;
                notifyLayer = NotifyPopup.Open(Root, game, toasts);
                return;
            }
            if (!Settings.Tips || !tipCheck.Due(1f)) return;
            var tip = Tips.Due(game.Content, game.State);
            if (tip == null) return;
            Tips.MarkSeen(game.State, tip.Id);
            tipLayer = TipPopup.Open(Root, game, tip, OpenWiki);
        }

        /// <summary>
        /// Where the guide points: the next open goal's sidebar entry (or portrait tab) until its panel is on show, then
        /// its card there (hidden once that job is running), or the Shop's Sell tab for the sale; once every goal is met
        /// (or on a Talk step), the tracker. Nothing while a dialog or window is up, or offline catch-up runs.
        /// </summary>
        void RefreshGuide()
        {
            VisualElement target = null;
            string text = null;
            if (!GuideBlocked())
            {
                var c = game.Content;
                var step = Tutorial.Current(c, game.State);
                int next = Tutorial.NextGoal(c, game.State);
                if (step != null && next < 0)
                {
                    var npc = c.Npc(c.Tutorial.NpcId);
                    target = tracker.Root;
                    text = "TALK TO " + (npc != null ? npc.Name.Substring(npc.Name.LastIndexOf(' ') + 1) : "THE FOREMAN").ToUpperInvariant();
                }
                else if (step != null)
                {
                    string place = Tutorial.GoalPlace(step, step.Goals[next]);
                    string navKey = place == null ? null : c.Skill(place) != null ? place : "#" + place;
                    if (navKey != null && navKey != shownKey) target = NavTarget(navKey, out text);
                    else if (shown != null)
                    {
                        shown.Root.Query(className: "tutorial-guide").ForEach(e =>
                        {
                            Rect r;
                            if (target == null && TutorialGuide.OnScreen(e, out r)) target = e;
                        });
                        if (target != null && (target.ClassListContains("active") || target.ClassListContains("fighting"))) target = null; // doing it
                        text = target != null ? TutorialGuide.TextOf(target) : null;
                        if (text == null) text = Tutorial.GuidesSale(c, game.State) ? "SELL SOMETHING" : "START HERE";
                    }
                }
            }
            guide.Point(target, text, target == null ? TutorialGuide.Side.Below : GuideSide(target));
            guide.Update();
        }

        bool GuideBlocked()
        {
            if (game == null || IsOpen(offerLayer) || Tutorial.OfferDue(game.Content, game.State)) return true;
            if (game.IsSimulating || runner.PendingOfflineReport != null || Transitions.Busy || Reaper.Awaits(game.State)) return true;
            if (IsOpen(tutorialLayer) || IsOpen(tipLayer) || PageWindowUp) return true;
            foreach (var w in new Window[] { potionWindow, gearWindow, menuWindow })
                if (w != null && w.IsOpen) return true;
            return false;
        }

        /// <summary>The visible way to a panel: its sidebar entry or sheet tile, else its section's tab (a skill bar at the
        /// bottom) or (portrait) its bottom tab.</summary>
        VisualElement NavTarget(string navKey, out string text)
        {
            text = null;
            Rect r;
            foreach (var n in navItems)
                if (n.Key == navKey)
                {
                    text = "OPEN " + (n.Label ?? "").ToUpperInvariant();
                    if (TutorialGuide.OnScreen(n.Root, out r)) return n.Root;
                }
            var section = SectionOf(navKey);
            if (BarCards && section != null && section != picked)
            {
                text = "OPEN " + section.Title.ToUpperInvariant();
                return section.Tab;
            }
            VisualElement tab;
            string tabKey = TabOf(navKey);
            if (tabKey != null && tabs.TryGetValue(tabKey, out tab) && TutorialGuide.OnScreen(tab, out r)) return tab;
            return null;
        }

        /// <summary>Pointer beside the sidebar's entries (over them in a bottom one), under cards, over the portrait tab bar.</summary>
        TutorialGuide.Side GuideSide(VisualElement target)
        {
            if (barSide == Settings.BarRight && sidebar.Contains(target)) return TutorialGuide.Side.Left;
            if (BarAtBottom && (sidebar.Contains(target) || target == tracker.Root)) return TutorialGuide.Side.Above;
            var r = target.worldBound;
            var all = Root.worldBound;
            if (!portrait && r.center.x < all.xMin + all.width * 0.3f && r.width < all.width * 0.3f) return TutorialGuide.Side.Right;
            return r.yMax + 60 < all.yMax ? TutorialGuide.Side.Below : TutorialGuide.Side.Above;
        }

        static bool IsOpen(VisualElement layer) { return layer != null && layer.parent != null && !layer.ClassListContains("ui-closing"); }

        /// <summary>A new profile: Hale's offer goes up at once (from the bind, not a frame later) and blocks the screen
        /// until the player accepts or declines. True when it was opened now.</summary>
        bool OpenOfferIfDue()
        {
            if (game == null || IsOpen(offerLayer) || !Tutorial.OfferDue(game.Content, game.State)) return false;
            offerLayer = TutorialOffer.Open(Root, game, toasts, OpenTutorial);
            return offerLayer != null;
        }

        void OpenTutorial()
        {
            if (game == null || IsOpen(tutorialLayer)) return;
            tutorialLayer = TutorialWindow.Open(Root, game, toasts, key =>
            {
                string navKey = game.Content.Skill(key) != null ? key : "#" + key;
                if (Reached(navKey)) Select(navKey);
            });
        }

        /// <summary>A step's goals are met: a toast says to hand it in (the tracker turns gold too). Not offline.</summary>
        void OnTutorialStepReady(TutorialStep step)
        {
            if (game.IsSimulating || step == null) return;
            var def = game.Content.Tutorial;
            var npc = game.Content.Npc(def.NpcId);
            QuestToasts.Show(def.Name + ": " + step.Objective + " done. Talk to " + (npc != null ? npc.Name : "the foreman"),
                "toast-level", null, Art.Load("Quests", "npc_" + def.NpcId), 6f);
            Ui.Pulse(tracker.Root, "pulse", 0.3f);
        }

        /// <summary>The tracker sits under the nav list (landscape), or as a strip just above the tab bar (portrait) or a
        /// bottom skill bar.</summary>
        void PlaceTracker()
        {
            var body = content.parent;
            tracker.Root.RemoveFromHierarchy();
            tracker.Root.EnableInClassList("strip", portrait || BarAtBottom);
            if (portrait) body.Insert(body.IndexOf(content), tracker.Root); // the body runs bottom to top there
            else if (BarAtBottom) body.Insert(body.IndexOf(sidebar), tracker.Root);
            else sidebar.Insert(sidebar.IndexOf(navMain) + 1, tracker.Root);
        }
    }
}
