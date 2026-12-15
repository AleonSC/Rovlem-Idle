using System;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// A one-time tip (Tips.cs): "◆ NEW TO YOU ◆" over its title, a few plain lines, "Read more" (its wiki page) and
    /// GOT IT. Opened by GameScreen when a tip is due and nothing else is on screen; each shows once.
    /// </summary>
    public static class TipPopup
    {
        public static VisualElement Open(VisualElement from, Game game, TipDef tip, Action<WikiKind, string> openWiki)
        {
            var body = Ui.Div("tip-body");
            body.Add(Ui.Text(tip.Body, "tip-text"));
            var foot = Ui.Div("row", "tip-foot");
            VisualElement layer = null;
            if (tip.WikiKind.HasValue && openWiki != null)
            {
                var kind = tip.WikiKind.Value;
                foot.Add(Ui.Btn("Read more", () => { Popup.Dismiss(layer); openWiki(kind, tip.WikiId); }, "tip-more"));
            }
            foot.Add(Ui.Div("spacer"));
            var ok = Ui.Btn("GOT IT", () => Popup.Dismiss(layer), "btn-primary", "tip-ok");
            foot.Add(Banner.Ribbon(ok, "small", "tip-ribbon"));
            body.Add(foot);
            body.Add(Ui.Text("Each tip shows once. Turn tips off in Settings, Pop-ups.", "dim", "small", "tip-note"));

            var sub = Banner.GemTag("NEW TO YOU", "tip-kicker");
            layer = Popup.Open(from, Icon(game, tip.Id), tip.Title, sub, body, "tip-window");
            return layer;
        }

        static Texture2D Icon(Game game, string tipId)
        {
            switch (tipId)
            {
                case Tips.Proficiency: return Art.Load("Ui", "icon_proficiency");
                case Tips.Pets: return Art.Skill("pets");
                case Tips.Death: return Art.Skill(SkillIds.Hitpoints);
                case Tips.Quests: return Art.Skill(SkillIds.Questing);
                case Tips.WishOrbs:
                    var orbs = game.Content.WishOrbList;
                    return orbs.Count > 0 ? Art.Item(orbs[0].Id) : null;
                default: return null;
            }
        }
    }
}
