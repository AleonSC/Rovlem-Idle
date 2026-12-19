using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The first-launch question (per profile): "◆ WHILE YOU'RE AWAY ◆" over Notifications, the four kinds, then
    /// No thanks or YES, NOTIFY ME. Opened by GameScreen once nothing else is on screen. Yes turns every kind on and
    /// asks the phone for permission; no turns them off. Either way Settings → Notifications changes them later.
    /// Closing it without an answer asks again next time the profile opens.
    /// </summary>
    public static class NotifyPopup
    {
        /// <summary>This profile hasn't answered, and this device asks (<see cref="Notifier.Asks"/>).</summary>
        public static bool Due(Game game) { return game != null && !game.State.Notify.Asked && Notifier.Asks; }

        public static VisualElement Open(VisualElement from, Game game, Toasts toasts)
        {
            var body = Ui.Div("tip-body", "notify-body");
            body.Add(Ui.Text("Want your phone to tell you when something needs you, while the game is closed?", "tip-text"));
            var list = Ui.Div("notify-kinds");
            foreach (var k in NotifyPrefs.All)
            {
                var row = Ui.Div("row", "notify-kind");
                row.Add(Ui.Div("notify-kind-gem"));
                row.Add(Ui.Text(NotifyPrefs.Label(k), "notify-kind-text"));
                list.Add(row);
            }
            body.Add(list);
            var foot = Ui.Div("row", "tip-foot");
            VisualElement layer = null;
            foot.Add(Ui.Btn("No thanks", () =>
            {
                game.State.Notify.Answer(false);
                Popup.Dismiss(layer);
                toasts.Show("No notifications. Turn them on any time in Settings, Notifications.", "toast-info");
            }, "btn-ghost", "notify-no"));
            foot.Add(Ui.Div("spacer"));
            var yes = Ui.Btn("YES, NOTIFY ME", () =>
            {
                game.State.Notify.Answer(true);
                Notifier.RequestPermission();
                Popup.Dismiss(layer);
                toasts.Show("Notifications on. Pick which ones in Settings, Notifications.", "toast-info");
            }, "btn-primary", "notify-yes");
            foot.Add(Banner.Ribbon(yes, "small", "tip-ribbon"));
            body.Add(foot);
            body.Add(Ui.Text("For this profile only. Change them any time in Settings, Notifications.", "dim", "small", "tip-note"));

            var sub = Banner.GemTag("WHILE YOU'RE AWAY", "tip-kicker");
            layer = Popup.Open(from, Art.Load("Ui", "icon_bell"), "Notifications", sub, body, "tip-window", "notify-window");
            return layer;
        }
    }
}
