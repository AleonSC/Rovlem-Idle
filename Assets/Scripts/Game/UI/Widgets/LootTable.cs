using System.Collections.Generic;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// A drop list behind a clickable, centered "Loot ▸" header, used by skill and monster cards. Each row: icon, then
    /// "Raw Shrimp x 1 - 100%" on one line. Collapsed by default; the player's choice is saved per table.
    /// </summary>
    public static class LootTable
    {
        /// <param name="infos">If given, gets each row's "x 1 - 100%" label (same order as drops), so the caller can
        /// update chances that change (foraging: <see cref="Info"/> with <c>ForageDef.Loot</c> at the new proficiency).</param>
        /// <param name="rare">A Hunter beast's rare find (<see cref="NodeDef.RareFind"/>): its row is gold, under a line.</param>
        public static VisualElement Make(GameContent c, string key, IList<Drop> drops, List<Label> infos = null, string rare = null)
        {
            var box = Ui.Div("loot-table");
            var head = Ui.Div("row", "loot-head");
            head.Add(Ui.Text("Loot", "loot-title"));
            head.Add(Art.Sprite(Art.Load("Ui", "chevron_right"), 0, ">", "loot-caret")); // art: the font has no ▸
            box.Add(head);

            var list = Ui.Div("loot-list");
            foreach (var d in drops)
            {
                // One line: "Raw Shrimp x 1 - 100%".
                var row = Ui.Div("row", "loot-row");
                row.EnableInClassList("rare-row", rare != null && d.ItemId == rare);
                row.Add(ItemIcon.Make(c.Item(d.ItemId), d.ItemId, "icon-small"));
                row.Add(d.Label != null ? Ui.Text(d.Label, "loot-name") : WikiLinks.Item(c, d.ItemId, "loot-name"));
                var info = Ui.Text(Info(d), "loot-info");
                row.Add(info);
                if (infos != null) infos.Add(info);
                list.Add(row);
            }
            box.Add(list);

            // Saved per profile like the Needs boxes and other folds (Settings.IsOpen), so it survives a restart.
            string foldKey = "loot." + key;
            box.EnableInClassList("open", Settings.IsOpen(foldKey));
            Ui.OnClick(head, e =>
            {
                e.StopPropagation(); // a click on the header shouldn't start/stop the card's action
                bool isOpen = !box.ClassListContains("open");
                Settings.SetOpen(foldKey, isOpen);
                UiSound.Fold(isOpen);
                FoldMotion.Set(box, list, isOpen); // slides (the owner's fold animation)
            });
            list.RegisterCallback<ClickEvent>(e => e.StopPropagation());
            return box;
        }

        /// <summary>"x 1 - 100%" for one drop.</summary>
        public static string Info(Drop d)
        {
            string qty = d.Min == d.Max ? d.Min.ToString() : d.Min + "–" + d.Max;
            return "x " + qty + " - " + Format.Percent(d.Chance);
        }
    }
}
