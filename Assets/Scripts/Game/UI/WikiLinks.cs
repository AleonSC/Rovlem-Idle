using System;
using System.Collections.Generic;
using UnityEngine.UIElements;

namespace Rovlem.Unity.UI
{
    /// <summary>
    /// Clickable names that open their wiki page from any screen. GameScreen sets <see cref="Opener"/>.
    /// The click stops there, so a link inside a card (e.g. a node card) doesn't also start the node.
    /// </summary>
    public static class WikiLinks
    {
        public static Action<WikiKind, string> Opener;

        /// <summary>Make any element open a wiki page when clicked (hover turns it gold and shows its
        /// <see cref="HoverCard"/> for items, nodes, monsters, pets, upgrades and skills; <paramref name="card"/> false skips it).</summary>
        public static T Make<T>(T e, WikiKind kind, string id, Action alsoDo = null, bool card = true) where T : VisualElement
        {
            e.AddToClassList("wiki-name");
            e.tooltip = "Open in wiki";
            if (card) HoverCard.Attach(e, kind, id);
            e.RegisterCallback<ClickEvent>(ev =>
            {
                ev.StopPropagation();
                if (alsoDo != null) alsoDo();
                if (Opener != null) Opener(kind, id);
            });
            return e;
        }

        /// <summary>An item's name as a link.</summary>
        public static Label Item(GameContent c, string itemId, params string[] classes)
        {
            return Make(Ui.Text(c.ItemName(itemId), classes), WikiKind.Item, itemId);
        }

        /// <summary>"Gives Logs, Bird Nest (rare)": a wrapping row of item links with optional per-item suffixes.</summary>
        public static VisualElement ItemList(GameContent c, string prefix, IList<string> itemIds, Func<int, string> suffix, string cls)
        {
            var row = Ui.Div("wiki-name-list", cls);
            row.Add(Ui.Text(prefix, "wiki-name-plain"));
            for (int i = 0; i < itemIds.Count; i++)
            {
                if (i > 0) row.Add(Ui.Text(",", "wiki-name-plain", "wiki-comma"));
                row.Add(Item(c, itemIds[i]));
                string s = suffix != null ? suffix(i) : null;
                if (!string.IsNullOrEmpty(s)) row.Add(Ui.Text(s, "wiki-name-plain"));
            }
            return row;
        }
    }
}
