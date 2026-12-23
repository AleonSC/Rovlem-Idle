using System;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// A one-time tip (Tips.cs; mockups/tip-boxes, look B): a pinned sheet of parchment with NEW TO YOU over its title, an
    /// ink drawing of the moment (Art/Tips, ArtGen tips.py), a few plain lines with the key words in red ink, "Read more"
    /// (its wiki page) and GOT IT. Opened by GameScreen when a tip is due and nothing else is on screen; each shows once.
    /// </summary>
    public static class TipPopup
    {
        public static VisualElement Open(VisualElement from, Game game, TipDef tip, Action<WikiKind, string> openWiki)
        {
            VisualElement layer = null;
            var sheet = Banner.Parchment(0, "modal", "popup", "tip-sheet");
            sheet.Add(Ui.Text("NEW TO YOU", "tip-kicker"));
            sheet.Add(Ui.Text(tip.Title, "tip-title"));

            // Scrolls on short phone screens; the title and the buttons stay put.
            var scroll = new Carousel("modal-scroll") { FitContent = true };
            var view = Ui.Div("tip-view");
            var picture = Art.Sprite(Art.Load("Tips", tip.Id), 0, "", "tip-picture");
            string mark = Mark(tip.Id);
            if (mark != null) picture.Add(Ui.Text(mark, "tip-mark", "tip-mark-" + tip.Id));
            view.Add(picture);
            scroll.Add(view);
            scroll.Add(Banner.Rule("tip-rule"));
            var text = Ui.Text("", "tip-text");
            RichColour.Set(text, tip.Body.Replace("<b>", "<color=#{c}><b>").Replace("</b>", "</b></color>"), RichColour.RedInk);
            scroll.Add(text);
            sheet.Add(scroll);

            var foot = Ui.Div("row", "tip-foot");
            if (tip.WikiKind.HasValue && openWiki != null)
            {
                var kind = tip.WikiKind.Value;
                foot.Add(Ui.Btn("Read more", () => { Popup.Dismiss(layer); openWiki(kind, tip.WikiId); }, "btn-ghost", "tip-more"));
            }
            foot.Add(Banner.Ribbon(Ui.Btn("GOT IT", () => Popup.Dismiss(layer), "btn-primary"), "small", "tip-ribbon"));
            sheet.Add(foot);
            sheet.Add(Ui.CloseBtn(() => Popup.Dismiss(layer), "Close", "quest-close"));
            layer = Popup.OpenCard(from, sheet);
            return layer;
        }

        /// <summary>The words written on a tip's drawing, or null. Each needs its bare paper there (CAPTIONS, ArtGen
        /// tips.py) and its place (".tip-mark-*", tutorial.uss).</summary>
        static string Mark(string tipId)
        {
            switch (tipId)
            {
                case Tips.Death: return "0 HP";
                case Tips.ClickSpeed: return "+" + Format.Percent(GameRules.ActiveClickFraction);
                case Tips.Proficiency: return Tips.ProficiencyAt + " / " + XpTable.MaxLevel;
                case Tips.Pets: return "+" + Format.Percent(GameRules.PetXpBonus) + " XP";
                default: return null;
            }
        }
    }
}
