using System.Collections.Generic;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    // The UI tour (UiTour.cs): Hale offers it once First Day is finished; Settings → Help replays it. It runs on a
    // skill page (the one being trained, else Woodcutting) and lights up the work scene, the node cards, then every
    // spot a click speeds up: the scene, the node being worked and the action box.
    public sealed partial class GameScreen
    {
        VisualElement tourOfferLayer;
        UiTourOverlay tour;

        /// <summary>From RefreshTutorial when nothing else is on screen: make the offer when it's due. True while the
        /// offer or the tour is up.</summary>
        bool RefreshTour()
        {
            if (tour != null && tour.IsOpen) { tour.Update(); return true; }
            if (IsOpen(tourOfferLayer)) return true;
            if (!UiTour.OfferDue(game.State)) return false;
            UiTour.Offered(game.State);
            tourOfferLayer = UiTourOffer.Open(Root, game, StartTour);
            return true;
        }

        /// <summary>Open a skill page and start the tour over it.</summary>
        void StartTour()
        {
            if (game == null || (tour != null && tour.IsOpen)) return;
            string key = TourSkill();
            if (key == null) return;
            ClosePageWindow(); // started from Settings, over the page
            if (shownKey != key) Select(key);
            tour = new UiTourOverlay(game, TourTargets, TourEntered, () => tour = null);
            var host = Root;
            while (host.parent != null && !host.ClassListContains("app")) host = host.parent;
            host.Add(tour.Root);
        }

        /// <summary>The skill being trained if its page has a work scene, else Woodcutting (or the first such skill).</summary>
        string TourSkill()
        {
            var c = game.Content;
            var sa = game.CurrentAction as SkillAction;
            if (sa != null && TourFits(sa.Skill)) return sa.Skill.Id;
            var wc = c.Skill("woodcutting");
            if (wc != null && TourFits(wc)) return wc.Id;
            foreach (var s in c.SkillList) if (TourFits(s)) return s.Id;
            return null;
        }

        bool TourFits(SkillDef s)
        {
            return s != null && s.Nodes.Count > 0 && !s.HasPlots && s.Nodes[0].Survey == null && Reached(s.Id);
        }

        /// <summary>What a tour stop lights up on the page on show.</summary>
        List<VisualElement> TourTargets(string target)
        {
            var list = new List<VisualElement>();
            if (shown == null) return list;
            var sp = shown as SkillPanel;
            VisualElement scene = null;
            shown.Root.Query(className: "scene-card").ForEach(e => { if (scene == null) scene = e; });
            if (target == UiTour.Scene) list.Add(scene);
            else if (target == UiTour.Nodes) { if (sp != null) list.AddRange(sp.TourCards()); }
            else if (target == UiTour.Click)
            {
                list.Add(actionBox);
                list.Add(scene);
                if (sp != null) foreach (var e in sp.TourCards()) if (e.ClassListContains("active")) list.Add(e);
            }
            return list;
        }

        /// <summary>A stop that shows node cards opens their group first (the list then keeps it in view).</summary>
        void TourEntered(string target)
        {
            var sp = shown as SkillPanel;
            if (sp != null && (target == UiTour.Nodes || target == UiTour.Click)) sp.TourOpenNodes();
        }
    }
}
