using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Puts the game's look on a panel: each style file named in Resources/UI/Styles/order.txt, one by one, in that order.
    /// Never join them with @import: Unity keeps the links in the importing file, and drops one for good when a pull brings
    /// a new style file while the editor is open, so the screens it styles show as plain text.
    /// </summary>
    public static class UiStyles
    {
        const string Folder = "UI/Styles/";

        public static void AddTo(VisualElement root)
        {
            var order = Resources.Load<TextAsset>(Folder + "order");
            if (order == null) { Debug.LogError("[UI] Resources/" + Folder + "order.txt not found"); return; }
            foreach (var line in order.text.Split('\n'))
            {
                var name = line.Trim();
                if (name.Length == 0 || name[0] == '#') continue;
                var sheet = Resources.Load<StyleSheet>(Folder + name);
                if (sheet != null) root.styleSheets.Add(sheet);
                else Debug.LogError("[UI] Resources/" + Folder + name + ".uss not found");
            }
        }
    }
}
