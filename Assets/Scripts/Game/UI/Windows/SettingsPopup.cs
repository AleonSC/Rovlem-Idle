using System;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The title screen's Settings (the gear by Changelog): the settings page in a <see cref="Popup"/>, its search
    /// box and tabs in the head so they stay put while a page scrolls. No profile is open, so what belongs to one is left out.
    /// </summary>
    public static class SettingsPopup
    {
        /// <param name="imported">A save was imported: the popup closes and this gets the new profile's id.</param>
        public static void Open(VisualElement from, GameRunner runner, Action<string> imported)
        {
            var toasts = new Toasts(); // the title screen has none of its own
            var panel = new SettingsPanel(runner, toasts, true);
            var layer = Popup.Open(from, Art.Skill("settings"), "SETTINGS", panel.PopupHead, panel.Root, "settings-popup");
            layer.Add(toasts.Root);
            panel.Imported = id => { Popup.Dismiss(layer); imported(id); };
            panel.OnShow();
            layer.schedule.Execute(() => { panel.Refresh(); toasts.Refresh(); }).Every(250);
        }
    }
}
