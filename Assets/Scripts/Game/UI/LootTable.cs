using System.Collections.Generic;
using UnityEngine.UIElements;
using Rovlem.Util;

namespace Rovlem.Unity.UI
{
    /// <summary>
    /// A drop list behind a clickable "Loot (N) ▸" header, used by skill and monster cards. Each row: icon, full
    /// name, then amount · chance · rarity on a second line so names never get squeezed. Collapsed by default.
    /// </summary>
    public static class LootTable
    {
        /// <summary>Expanded tables by key ("node:id", "monster:id"). Kept across panel rebuilds.</summary>
        static readonly HashSet<string> open = new HashSet<string>();

        public static VisualElement Make(GameContent c, string key, IList<Drop> drops, string subtitle)
        {
            var box = Ui.Div("loot-table");
            var head = Ui.Div("row", "loot-head");
            head.Add(Ui.Text("Loot (" + drops.Count + ")", "loot-title"));
            head.Add(Ui.Text(subtitle, "loot-sub"));
            head.Add(Ui.Text("▸", "loot-caret"));
            box.Add(head);

            var list = Ui.Div("loot-list");
            foreach (var d in drops)
            {
                var r = Rarity.Of(d);
                var row = Ui.Div("row", "loot-row");
                row.Add(ItemIcon.Make(c.Item(d.ItemId), d.ItemId, "icon-small"));
                var col = Ui.Div("loot-col");
                col.Add(WikiLinks.Item(c, d.ItemId, "loot-name"));
                var info = Ui.Div("row", "loot-info");
                info.Add(Ui.Text(Format.Qty(d), "loot-qty"));
                info.Add(Ui.Text(Format.Percent(d.Chance), "loot-chance"));
                info.Add(Ui.Text(Rarity.Name(r), "rarity", "rarity-" + Rarity.Key(r)));
                col.Add(info);
                row.Add(col);
                list.Add(row);
            }
            box.Add(list);

            box.EnableInClassList("open", open.Contains(key));
            head.RegisterCallback<ClickEvent>(e =>
            {
                e.StopPropagation(); // a click on the header shouldn't start/stop the card's action
                bool isOpen = !open.Remove(key);
                if (isOpen) open.Add(key);
                box.EnableInClassList("open", isOpen);
            });
            list.RegisterCallback<ClickEvent>(e => e.StopPropagation());
            return box;
        }
    }
}
