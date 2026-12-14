using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>Shared bits for the Pets / Completion / Statistics screens.</summary>
    static class LogUi
    {
        /// <summary>A banner panel head (Banner.Head) with a square bar and a subtitle under the title.</summary>
        /// <param name="tone">USS tone class for the bar ("tone-good").</param>
        public static VisualElement Header(string iconId, string title, string tone, out Label sub, out Bar bar)
        {
            VisualElement titleRow, col;
            var header = Banner.Head(Art.Sprite(Art.Skill(iconId), 0, title), title, out titleRow, out col);
            bar = new Bar("bar-xp", tone);
            col.Add(bar);
            sub = Ui.Text("", "dim", "small");
            col.Add(sub);
            return header;
        }

        /// <summary>Square tile with a 48px sprite; not found shows a dark silhouette and a "?". The picked one (class
        /// <c>picked</c>) gets a gold edge and its ◆.</summary>
        public static VisualElement Tile(Texture2D tex, string name, bool found, Action onClick)
        {
            var t = Ui.Div("log-tile");
            t.EnableInClassList("found", found);
            t.Add(Banner.Diamond());
            var sprite = Art.Sprite(tex, Art.Px2, name, "log-sprite");
            sprite.EnableInClassList("locked-sprite", !found);
            t.Add(sprite);
            if (!found) t.Add(Ui.Text("?", "log-unknown"));
            Ui.OnClick(t, e => onClick());
            return t;
        }
    }
}
