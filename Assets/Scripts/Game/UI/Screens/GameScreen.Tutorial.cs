using System.Collections.Generic;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    // The tutorial (Tutorial.cs) on screen: sidebar entries, tabs, tiles and top-bar buttons show only once reached;
    // the tracker card; Hale's dialog opening by itself when a step begins; and one-time tips (Tips.cs).
    public sealed partial class GameScreen : Panel
    {
        TutorialTracker tracker;
        Label moreSoon;
        VisualElement tutorialLayer, tipLayer;
        Throttle reachCheck, tipCheck;
        /// <summary>Elements that aren't nav items but follow a reach key: top-bar buttons and More tiles.</summary>
        readonly List<KeyValuePair<string, VisualElement>> reachExtras = new List<KeyValuePair<string, VisualElement>>();
        /// <summary>The More sheet's window tiles (rebuilt with the sidebar).</summary>
        readonly List<KeyValuePair<string, VisualElement>> reachTiles = new List<KeyValuePair<string, VisualElement>>();

        void BuildTutorial()
        {
            tracker = new TutorialTracker(OpenTutorial);
            sidebar.Insert(sidebar.IndexOf(carousel) + 1, tracker.Root);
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

        /// <summary>Each frame: the tracker, then (when nothing else is on screen) Hale's dialog or a tip.</summary>
        void RefreshTutorial()
        {
            tracker.Refresh(game);
            RefreshReach(false);
            if (game.IsSimulating || runner.PendingOfflineReport != null || Transitions.Busy || Reaper.Awaits(game.State)) return;
            if (IsOpen(tutorialLayer) || IsOpen(tipLayer)) return;
            if (Tutorial.DialogDue(game.Content, game.State)) { OpenTutorial(); return; }
            if (!Settings.Tips || !tipCheck.Due(1f)) return;
            var tip = Tips.Due(game.Content, game.State);
            if (tip == null) return;
            Tips.MarkSeen(game.State, tip.Id);
            tipLayer = TipPopup.Open(Root, game, tip, OpenWiki);
        }

        static bool IsOpen(VisualElement layer) { return layer != null && layer.parent != null && !layer.ClassListContains("ui-closing"); }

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
            toasts.Show(def.Name + ": " + step.Objective + " done. Talk to " + (npc != null ? npc.Name : "the foreman"),
                "toast-level", null, Art.Load("Quests", "npc_" + def.NpcId), 6f);
            Ui.Pulse(tracker.Root, "pulse", 0.3f);
        }

        /// <summary>The tracker sits under the nav list (landscape) or just above the tab bar (portrait).</summary>
        void PlaceTracker(bool portraitOn)
        {
            tracker.Root.RemoveFromHierarchy();
            if (portraitOn) content.parent.Insert(content.parent.IndexOf(content), tracker.Root);
            else sidebar.Insert(sidebar.IndexOf(carousel) + 1, tracker.Root);
        }
    }
}
