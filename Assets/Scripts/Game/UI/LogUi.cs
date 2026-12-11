using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Rovlem.Util;

namespace Rovlem.Unity.UI
{
    /// <summary>Shared bits for the Pets / Completion / Statistics screens.</summary>
    static class LogUi
    {
        /// <param name="tone">USS tone class for the badge edge and bar ("tone-good").</param>
        public static VisualElement Header(string iconId, string title, string tone, out Label sub, out Bar bar)
        {
            VisualElement col;
            var header = Ui.Header(Art.Badge(Art.Skill(iconId), title, tone), title, out col);
            bar = new Bar("bar-xp", tone);
            col.Add(bar);
            sub = Ui.Text("", "dim", "small");
            col.Add(sub);
            return header;
        }

        /// <summary>Square tile with a 64px sprite; "locked" shows a dark silhouette and a "?".</summary>
        public static VisualElement Tile(Texture2D tex, string name, bool found, Action onClick)
        {
            var t = Ui.Div("log-tile");
            t.EnableInClassList("found", found);
            var sprite = Art.Sprite(tex, Art.Px2, name, "log-sprite");
            sprite.EnableInClassList("locked-sprite", !found);
            t.Add(sprite);
            if (!found) t.Add(Ui.Text("?", "log-unknown"));
            t.RegisterCallback<ClickEvent>(e => onClick());
            return t;
        }
    }
}
