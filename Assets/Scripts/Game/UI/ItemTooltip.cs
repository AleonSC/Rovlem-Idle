using UnityEngine;
using UnityEngine.UIElements;

namespace Rovlem.Unity.UI
{
    /// <summary>
    /// Hover card for items, used everywhere an item icon or item name appears (<see cref="ItemIcon"/>,
    /// <see cref="WikiLinks"/>). Shows the icon, name, category, a one-line summary and the short wiki page
    /// (<see cref="Wiki.ItemTip"/>): price, healing, owned, locked, top sources and uses. Appears after a
    /// short hover, follows the pointer, stays on screen, and hides when the item leaves the screen.
    /// One card for the whole UI: <see cref="UiRoot"/> calls <see cref="Install"/> and <see cref="Tick"/>.
    /// </summary>
    public static class ItemTooltip
    {
        const float Delay = 0.25f;
        const float Offset = 18f;
        const float Width = 300f;

        static VisualElement layer, card;
        static Game game;
        static Wiki wiki;
        static GameContent wikiFor;
        static VisualElement target;
        static string itemId;
        static float showAt = -1;
        static Vector2 pointer;
        static bool shown;

        /// <summary>Create the card on top of everything (called once by UiRoot).</summary>
        public static void Install(VisualElement root)
        {
            layer = Ui.Div("tooltip-layer");
            layer.pickingMode = PickingMode.Ignore;
            card = Ui.Div("card", "item-tooltip");
            card.pickingMode = PickingMode.Ignore;
            card.style.width = Width;
            layer.Add(card);
            root.Add(layer);
            Ui.Show(card, false);
        }

        /// <summary>The loaded game (null on the profile picker: no tooltips then).</summary>
        public static void Bind(Game g)
        {
            game = g;
            if (g != null && wikiFor != g.Content) { wiki = new Wiki(g.Content); wikiFor = g.Content; }
            Hide();
        }

        /// <summary>Show this item's card while the pointer is over <paramref name="e"/>.</summary>
        public static T Attach<T>(T e, string id) where T : VisualElement
        {
            if (string.IsNullOrEmpty(id)) return e;
            e.tooltip = null; // Unity's own tooltip would only show in the editor anyway
            e.RegisterCallback<PointerEnterEvent>(ev => Enter(e, id, ev.position));
            e.RegisterCallback<PointerMoveEvent>(ev => { if (target == e) { pointer = ev.position; if (shown) Place(); } });
            e.RegisterCallback<PointerLeaveEvent>(ev => { if (target == e) Hide(); });
            e.RegisterCallback<PointerDownEvent>(ev => { if (target == e) Hide(); }, TrickleDown.TrickleDown);
            return e;
        }

        static void Enter(VisualElement e, string id, Vector2 pos)
        {
            target = e;
            itemId = id;
            pointer = pos;
            showAt = Time.unscaledTime + Delay;
            shown = false;
            Ui.Show(card, false);
        }

        public static void Hide()
        {
            target = null;
            showAt = -1;
            shown = false;
            if (card != null) Ui.Show(card, false);
        }

        /// <summary>Per frame: show after the delay, hide if the hovered item left the screen.</summary>
        public static void Tick()
        {
            if (target == null || card == null) return;
            if (game == null || target.panel == null) { Hide(); return; }
            if (!shown && Time.unscaledTime >= showAt)
            {
                if (!Build()) { Hide(); return; }
                shown = true;
                Ui.Show(card, true);
                layer.BringToFront();
                Place();
            }
        }

        static bool Build()
        {
            var tip = wiki.ItemTip(itemId, game);
            if (tip == null) return false;
            var item = game.Content.Item(itemId);
            card.Clear();
            var head = Ui.Div("row", "tooltip-head");
            head.Add(ItemIcon.Plain(item, itemId, "icon-small"));
            var col = Ui.Div("header-col");
            col.Add(Ui.Text(tip.Entry.Name, "tooltip-name"));
            col.Add(Ui.Text(item != null ? item.Category.ToString() : "", "dim", "small"));
            head.Add(col);
            card.Add(head);
            if (!string.IsNullOrEmpty(tip.Summary)) card.Add(Ui.Text(tip.Summary, "tooltip-summary"));
            foreach (var s in tip.Sections)
            {
                if (s.Title != "Overview") card.Add(Ui.Text(s.Title.ToUpperInvariant(), "tooltip-section"));
                foreach (var l in s.Lines)
                {
                    var row = Ui.Div("tooltip-line");
                    row.Add(Ui.Text(l.Label, "tooltip-label"));
                    var v = Ui.Text(l.Value, "tooltip-value");
                    if (l.Tone == Wiki.ToneGood) v.AddToClassList("good-text");
                    else if (l.Tone == Wiki.ToneBad) v.AddToClassList("danger-text");
                    row.Add(v);
                    card.Add(row);
                }
            }
            card.Add(Ui.Text("Click the name for the full wiki page", "dim", "small", "tooltip-foot"));
            NoPicking(card);
            return true;
        }

        /// <summary>The card must never take the hover from the item under it.</summary>
        static void NoPicking(VisualElement e)
        {
            e.pickingMode = PickingMode.Ignore;
            foreach (var c in e.Children()) NoPicking(c);
        }

        /// <summary>Below-right of the pointer, flipped to stay inside the screen.</summary>
        static void Place()
        {
            float w = layer.layout.width, h = layer.layout.height;
            float cw = Width;
            float ch = float.IsNaN(card.layout.height) || card.layout.height <= 0 ? 220f : card.layout.height;
            float x = pointer.x + Offset, y = pointer.y + Offset;
            if (w > 0 && x + cw > w - 8) x = pointer.x - Offset - cw;
            if (h > 0 && y + ch > h - 8) y = Mathf.Max(8f, h - 8 - ch);
            card.style.left = Mathf.Max(8f, x);
            card.style.top = Mathf.Max(8f, y);
        }
    }
}
