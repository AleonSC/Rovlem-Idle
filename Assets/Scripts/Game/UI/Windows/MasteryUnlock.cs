using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The pop-up for reaching level 99 in a skill: its mastery outfit (<see cref="MasteryOutfits"/>), big, with Wear it.
    /// Several at once (offline progress, or a profile already at 99 when they were added) share one pop-up: the last
    /// one is shown and the rest counted. GameScreen opens it once nothing else is in the way.
    /// </summary>
    public static class MasteryUnlock
    {
        /// <summary>Shows what is new, if anything, and marks it seen.</summary>
        public static void Open(VisualElement from, Game game)
        {
            var fresh = MasteryOutfits.Unseen(game.State);
            if (fresh.Count == 0) return;
            MasteryOutfits.MarkSeen(game.State);
            var outfit = fresh[fresh.Count - 1];
            string skill = game.Content.Skill(outfit.SkillId).Name;

            Label _;
            var kicker = Banner.Kicker(skill.ToUpperInvariant() + " MASTERED", out _);
            var body = Ui.Div("mastery-body");
            var frame = Ui.Div("framed-portrait", "mastery-portrait");
            frame.Add(Art.Sprite(PlayerLook.Preview(outfit), 0, outfit.Name, "framed-portrait-sprite"));
            body.Add(frame);
            body.Add(Ui.Text(outfit.Name, "h1", "mastery-name"));
            body.Add(Ui.Text("New outfit for reaching " + MasteryOutfits.Level + " " + skill + ".", "mastery-line"));
            int more = fresh.Count - 1;
            body.Add(Ui.Text(more > 0 ? "It and " + more + " more you've earned are in Appearance." : "Yours for good, in Appearance.", "dim", "mastery-line"));
            body.Add(Banner.Rule("mastery-rule"));
            var foot = Ui.Div("mastery-foot");
            VisualElement layer = null;
            foot.Add(Banner.Ribbon(Ui.Btn("Wear it", () => { game.SetOutfit(outfit.Id); Popup.Dismiss(layer); }, "btn-primary"), "mastery-ribbon"));
            foot.Add(Ui.Btn("Later", () => Popup.Dismiss(layer), "btn-ghost", "mastery-later"));
            body.Add(foot);
            layer = Popup.Open(from, null, "Level " + MasteryOutfits.Level, kicker, body, "mastery-popup");
        }
    }
}
