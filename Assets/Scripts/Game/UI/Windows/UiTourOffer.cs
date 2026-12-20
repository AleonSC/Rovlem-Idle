using System;
using System.Collections.Generic;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Hale's offer of the UI tour, once First Day is finished (UiTour.OfferDue): his line typed out, "No thanks" and
    /// SURE. Closing it counts as No thanks; Settings → General replays the tour later either way.
    /// </summary>
    public static class UiTourOffer
    {
        public static VisualElement Open(VisualElement from, Game game, Action sure)
        {
            var c = game.Content;
            string npcId = c.Tutorial != null ? c.Tutorial.NpcId : "hale";
            var body = Ui.Div("tour-offer-body");
            var typing = new List<Typewriter>();
            body.Add(TutorialWindow.Line(game, new DialogueLine(npcId, UiTour.OfferText), typing));
            var foot = Ui.Div("row", "tour-offer-foot");
            VisualElement layer = null;
            foot.Add(Ui.Btn("No thanks", () => Popup.Dismiss(layer), "btn-ghost", "tour-offer-no"));
            foot.Add(Ui.Div("spacer"));
            var yes = Ui.Btn("SURE", () => { Popup.Dismiss(layer); if (sure != null) sure(); }, "btn-primary", "tour-offer-yes");
            foot.Add(Banner.Ribbon(yes, "small", "tour-ribbon"));
            body.Add(foot);
            body.Add(Ui.Text("You can take it again any time: Settings, General.", "dim", "small", "tour-offer-note"));
            layer = Popup.Open(from, null, "UI TOUR", null, body, "tour-offer");
            UiRoot.After(0.2f, () => typing[0].Play());
            return layer;
        }
    }
}
