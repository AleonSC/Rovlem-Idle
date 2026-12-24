using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    // Upright (as the Shop's Skills tab, ShopPanel.Pages.cs): the cabinet takes the page, with no counter and no Reaper. A thing is a
    // line: its picture (behind bars in his Keep), what it does, what you hold of it, and a toe tag that buys it. A tap on the line
    // opens its card as a popup.
    public sealed partial class ReaperHallPanel
    {
        /// <summary>When other lines took these places: the second half of a double-tap mustn't buy one of them.</summary>
        float linesMoved = -1f;
        string lineOrder = "";

        void StockLines(List<Good> kept)
        {
            Lines("BOONS", Offers(HallGroup.Boon));
            Lines("PROTECTION", Offers(HallGroup.Protection));
            Lines("RELICS", Offers(HallGroup.Relic));
            Lines("HIS KEEP", kept, kept.Count == 0 ? "he holds nothing of yours" : null);
            string order = "";
            foreach (var g in goods) order += g.Id + " ";
            if (order != lineOrder) linesMoved = Time.unscaledTime;
            lineOrder = order;
        }

        void Lines(string title, List<Good> list, string note = null)
        {
            var label = Ui.Div("hall-line-label");
            label.Add(Ui.Div("hall-gem"));
            label.Add(Ui.Text(title, "hall-bay-title"));
            if (note != null) label.Add(Ui.Text(note, "hall-line-note"));
            shelfRows.Add(label);
            foreach (var g in list) shelfRows.Add(MakeLine(g));
        }

        VisualElement MakeLine(Good g)
        {
            goods.Add(g);
            g.Yours = Yours(g.Offer);
            var root = g.Root = Ui.Div("hall-line");
            root.EnableInClassList("own", g.Yours);
            root.Add(Deco("hall-board-shade"));
            root.Add(Deco("hall-board"));
            var art = Ui.Div("hall-line-art");
            art.Add(Deco("hall-glow"));
            Picture(art, g);
            root.Add(art);
            if (g.Offer == null) root.Add(Deco("hall-line-bars"));
            var words = Ui.Div("hall-line-words");
            words.Add(Ui.Text(g.Name, "hall-line-name"));
            words.Add(Ui.Text(g.Effect, "hall-line-does"));
            g.Count = Ui.Text("", "hall-line-has");
            words.Add(g.Count);
            root.Add(words);
            var tag = Tag(g.Yours ? Held(g.Offer).ToUpperInvariant() : Verb(g), g.Yours ? "" : Format.Compact(g.Price), g.Yours);
            if (!g.Yours) Ui.OnClick(tag, e => { e.StopPropagation(); if (!Ui.TooSoon(linesMoved)) Take(g); });
            root.Add(tag);
            Ui.OnClick(root, e => OpenDetail(g));
            return root;
        }

        // ---------------- A thing's card as a popup ----------------

        /// <summary>The popup that holds the card, until it closes.</summary>
        VisualElement detail;

        void OpenDetail(Good g)
        {
            picked = g;
            ShowPick(g);
            RefreshPick();
            detail = Popup.Open(Root, g.Picture, g.Kicker, null, cardBody, "hall-detail");
        }

        void CloseDetail()
        {
            if (detail != null) Popup.Dismiss(detail);
            detail = null;
        }
    }
}
