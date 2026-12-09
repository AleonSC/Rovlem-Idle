using System;
using UnityEngine;
using UnityEngine.UIElements;

namespace Rovlem.Unity.UI
{
    /// <summary>Things with hover cards that aren't wiki entries.</summary>
    public enum HoverExtra { None, Achievement, Cosmetic }

    /// <summary>What a hover card shows: a wiki kind (item, node, monster, pet, ...) and its id, or an
    /// achievement / cosmetic (<see cref="Extra"/>). Id null = nothing.</summary>
    public struct HoverRef
    {
        public WikiKind Kind;
        public string Id;
        public HoverExtra Extra;
        public HoverRef(WikiKind kind, string id) { Kind = kind; Id = id; Extra = HoverExtra.None; }
        public HoverRef(HoverExtra extra, string id) { Kind = WikiKind.Item; Id = id; Extra = extra; }
    }

    /// <summary>
    /// Hover cards for items, nodes (trees, rocks, recipes, NPCs), monsters, pets, shop upgrades, skills, achievements and cosmetics: icon, name, subtitle, a
    /// one-line summary and the short wiki page (<see cref="Wiki.Tip"/>). Attached by <see cref="ItemIcon"/>,
    /// <see cref="WikiLinks"/> and the node, monster and pet sprites around the UI. Appears after a short
    /// hover, follows the pointer, stays on screen, hides on click (back after a pause) or when the element
    /// leaves the screen.
    /// The same card also shows plain one-line hints (<see cref="Hint{T}(T, string)"/>): Unity's own
    /// <c>tooltip</c> only works in the editor, so nothing in the UI uses it.
    /// One card for the whole UI: <see cref="UiRoot"/> calls <see cref="Install"/> and <see cref="Tick"/>.
    /// </summary>
    public static class HoverCard
    {
        const float Delay = 0.25f;
        const float Offset = 18f;
        const float LongPress = 0.45f;
        /// <summary>Until the card has been laid out (its width is in Rovlem.uss, .item-tooltip).</summary>
        const float FallbackWidth = 300f;

        static VisualElement layer, card;
        static Game game;
        static Wiki wiki;
        static GameContent wikiFor;
        static VisualElement target;
        static Func<HoverRef> source;
        static Func<string> hintSource;
        static readonly System.Runtime.CompilerServices.ConditionalWeakTable<VisualElement, HintHolder> hints =
            new System.Runtime.CompilerServices.ConditionalWeakTable<VisualElement, HintHolder>();

        sealed class HintHolder { public string Text; }
        static float showAt = -1;
        static Vector2 pointer;
        static bool shown;
        // Touch: a long press shows the card (no hover on phones); lifting hides it and the click it would make is dropped,
        // so reading a hint never acts (unequips, spends a point...).
        static bool touchPress, swallowClick;

        /// <summary>Create the card on top of everything (called once by UiRoot). <paramref name="root"/> is the
        /// themed ".app" element, so the card follows the equipped colour theme.</summary>
        public static void Install(VisualElement root)
        {
            layer = Ui.Div("tooltip-layer");
            layer.pickingMode = PickingMode.Ignore;
            card = Ui.Div("card", "item-tooltip");
            card.pickingMode = PickingMode.Ignore;
            layer.Add(card);
            root.Add(layer);
            Ui.Show(card, false);
        }

        /// <summary>The loaded game (null on the profile picker: no cards then).</summary>
        public static void Bind(Game g)
        {
            game = g;
            if (g != null && wikiFor != g.Content) { wiki = new Wiki(g.Content); wikiFor = g.Content; }
            Hide();
        }

        /// <summary>Show the card for (kind, id) while the pointer is over <paramref name="e"/>.</summary>
        public static T Attach<T>(T e, WikiKind kind, string id) where T : VisualElement
        {
            if (string.IsNullOrEmpty(id)) return e;
            var r = new HoverRef(kind, id);
            return Attach(e, () => r);
        }

        /// <summary>Show an achievement's or cosmetic's card while the pointer is over <paramref name="e"/>.</summary>
        public static T Attach<T>(T e, HoverExtra extra, string id) where T : VisualElement
        {
            var r = new HoverRef(extra, id);
            return Attach(e, () => r);
        }

        /// <summary>
        /// A plain text hint while the pointer is over <paramref name="e"/> (works on the profile picker too).
        /// Call again to change the text; null or empty shows nothing. Disabled elements get no pointer
        /// events, so put the hint on an enabled parent when the reason for being disabled is the hint.
        /// </summary>
        public static T Hint<T>(T e, string text) where T : VisualElement
        {
            HintHolder h;
            if (!hints.TryGetValue(e, out h))
            {
                h = new HintHolder();
                hints.Add(e, h);
                var holder = h;
                Listen(e, null, () => holder.Text);
            }
            if (h.Text != text)
            {
                h.Text = text;
                if (target == e) Rearm(); // rebuilt with the new text after the delay
            }
            return e;
        }

        /// <summary>For elements whose subject changes (the top bar's action icon, the fight's monster).</summary>
        public static T Attach<T>(T e, Func<HoverRef> what) where T : VisualElement
        {
            return Listen(e, what, null);
        }

        static T Listen<T>(T e, Func<HoverRef> what, Func<string> hint) where T : VisualElement
        {
            e.RegisterCallback<PointerEnterEvent>(ev => { Enter(e, what, ev.position); hintSource = hint; });
            e.RegisterCallback<PointerMoveEvent>(ev => { if (target == e) { pointer = ev.position; if (shown) Place(); } });
            e.RegisterCallback<PointerLeaveEvent>(ev => { if (target == e) Hide(); });
            e.RegisterCallback<PointerDownEvent>(ev =>
            {
                if (ev.pointerType != "mouse")
                {
                    if (target != e) Enter(e, what, ev.position);
                    hintSource = hint;
                    touchPress = true;
                    swallowClick = false;
                    showAt = Time.unscaledTime + LongPress;
                }
                else { swallowClick = false; if (target == e) Rearm(); }
            }, TrickleDown.TrickleDown);
            e.RegisterCallback<PointerUpEvent>(ev =>
            {
                if (touchPress && target == e) Hide();
            }, TrickleDown.TrickleDown);
            e.RegisterCallback<ClickEvent>(ev =>
            {
                if (!swallowClick) return;
                swallowClick = false;
                ev.StopImmediatePropagation();
            }, TrickleDown.TrickleDown);
            return e;
        }

        static void Enter(VisualElement e, Func<HoverRef> what, Vector2 pos)
        {
            target = e;
            source = what;
            pointer = pos;
            showAt = Time.unscaledTime + Delay;
            shown = false;
            Ui.Show(card, false);
        }

        /// <summary>A click hides the card; it comes back after the delay once clicking stops
        /// (e.g. clicking a work-scene target to work faster). Leaving the element ends it.</summary>
        static void Rearm()
        {
            shown = false;
            showAt = Time.unscaledTime + Delay * 3;
            Ui.Show(card, false);
        }

        /// <summary>Drop the card, e.g. when a list starts scrolling under the finger.</summary>
        public static void Hide()
        {
            if (touchPress && shown) swallowClick = true; // the finger was reading the card, not pressing the thing
            touchPress = false;
            target = null;
            source = null;
            hintSource = null;
            showAt = -1;
            shown = false;
            if (card != null) Ui.Show(card, false);
        }

        /// <summary>Per frame: show after the delay, hide if the hovered element left the screen.</summary>
        public static void Tick()
        {
            if (target == null || card == null) return;
            if ((game == null && hintSource == null) || target.panel == null) { Hide(); return; }
            if (!shown && Time.unscaledTime >= showAt)
            {
                if (!(hintSource != null ? BuildHint(hintSource()) : Build(source()))) { Hide(); return; }
                shown = true;
                Ui.Show(card, true);
                layer.BringToFront();
                Place();
            }
        }

        static bool BuildHint(string text)
        {
            if (string.IsNullOrEmpty(text)) return false;
            card.Clear();
            card.EnableInClassList("hint", true);
            card.Add(Ui.Text(text, "tooltip-hint"));
            NoPicking(card);
            return true;
        }

        static bool Build(HoverRef r)
        {
            if (r.Id == null) return false;
            var tip = r.Extra == HoverExtra.Achievement ? wiki.AchievementTip(r.Id, game)
                : r.Extra == HoverExtra.Cosmetic ? wiki.CosmeticTip(r.Id, game)
                : wiki.Tip(r.Kind, r.Id, game);
            if (tip == null) return false;
            card.Clear();
            card.EnableInClassList("hint", false);
            Fill(card, tip, Icon(r), r.Extra == HoverExtra.None && r.Kind == WikiKind.Monster);
            card.Add(Ui.Text("Full details in the wiki", "dim", "small", "tooltip-foot"));
            NoPicking(card);
            return true;
        }

        /// <summary>The loaded game's simple card for (kind, id), the same one as on hover, or null.</summary>
        public static WikiPage Tip(WikiKind kind, string id)
        {
            return wiki == null || game == null ? null : wiki.Tip(kind, id, game);
        }

        /// <summary>Lay out a card: icon, name and subtitle, summary, then each section's rows. Used by the
        /// hover card and by panels that show the same card in place (the bank's detail card).</summary>
        public static void Fill(VisualElement into, WikiPage tip, VisualElement icon, bool danger = false)
        {
            var head = Ui.Div("row", "tooltip-head");
            head.Add(icon);
            var col = Ui.Div("header-col");
            var name = Ui.Text(tip.Entry.Name, "tooltip-name");
            if (danger) name.AddToClassList("tooltip-name-danger");
            col.Add(name);
            col.Add(Ui.Text(tip.Subtitle ?? tip.Entry.Subtitle ?? "", "dim", "small"));
            head.Add(col);
            into.Add(head);
            if (!string.IsNullOrEmpty(tip.Summary)) into.Add(Ui.Text(tip.Summary, "tooltip-summary"));
            foreach (var s in tip.Sections)
            {
                if (s.Title != "Overview" && s.Title != "Stats") into.Add(Ui.Text(s.Title.ToUpperInvariant(), "tooltip-section"));
                foreach (var l in s.Lines)
                {
                    var row = Ui.Div("tooltip-line");
                    var label = Ui.Text(l.Label, "tooltip-label");
                    row.Add(label);
                    // A bare name ("Fishing: Shrimp Spot") carries its own tone; otherwise the value does.
                    var v = string.IsNullOrEmpty(l.Value) ? label : Ui.Text(l.Value, "tooltip-value");
                    if (l.Tone == Wiki.ToneGood) v.AddToClassList("good-text");
                    else if (l.Tone == Wiki.ToneBad) v.AddToClassList("danger-text");
                    if (v != label) row.Add(v);
                    into.Add(row);
                }
            }
        }

        static VisualElement Icon(HoverRef r)
        {
            if (r.Extra == HoverExtra.Cosmetic) return Art.Sprite(Art.Skill("appearance"), Art.Px1, r.Id, "tooltip-icon");
            if (r.Extra == HoverExtra.Achievement)
            {
                var a = game.Content.Achievement(r.Id);
                return Art.Sprite(Art.Skill(a != null ? a.IconId : "achievements"), Art.Px1, r.Id, "tooltip-icon");
            }
            if (r.Kind == WikiKind.Item) return ItemIcon.Plain(game.Content.Item(r.Id), r.Id, "icon-small");
            return Art.Sprite(Art.ForWiki(game.Content, r.Kind, r.Id), Art.Px1, r.Id, "tooltip-icon");
        }

        /// <summary>The card must never take the hover from the element under it.</summary>
        static void NoPicking(VisualElement e)
        {
            e.pickingMode = PickingMode.Ignore;
            foreach (var c in e.Children()) NoPicking(c);
        }

        /// <summary>Below-right of the pointer, flipped to stay inside the screen.</summary>
        static void Place()
        {
            float w = layer.layout.width, h = layer.layout.height;
            float ch = float.IsNaN(card.layout.height) || card.layout.height <= 0 ? 220f : card.layout.height;
            float cw = float.IsNaN(card.layout.width) || card.layout.width <= 0 ? FallbackWidth : card.layout.width;
            float x = pointer.x + Offset, y = pointer.y + Offset;
            if (w > 0 && x + cw > w - 8) x = pointer.x - Offset - cw;
            if (touchPress) y = pointer.y - Offset * 3 - ch; // above the finger, not under it
            if (h > 0 && y + ch > h - 8) y = Mathf.Max(8f, h - 8 - ch);
            card.style.left = Mathf.Max(8f, x);
            card.style.top = Mathf.Max(8f, y);
        }
    }
}
