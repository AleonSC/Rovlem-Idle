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
    }
}
