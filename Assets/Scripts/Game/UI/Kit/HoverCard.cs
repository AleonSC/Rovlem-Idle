using System;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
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
    /// Hover cards for items, nodes (trees, rocks, recipes, NPCs), monsters, pets, shop upgrades, skills, achievements and cosmetics
    /// (<see cref="Wiki.Tip"/>): icon, name with chips (price, bank count, proficiency, kills), subtitle, stat boxes, one boxed
    /// requirement / status line, and lists that scroll through a few rows while the card is open (<see cref="ScrollList"/>). Attached by <see cref="ItemIcon"/>,
    /// <see cref="WikiLinks"/> and the node, monster and pet sprites around the UI. Appears after a short
    /// hover, follows the pointer, stays on screen, hides on click (back after a pause) or when the element
    /// leaves the screen.
    /// The same card also shows plain one-line hints (<see cref="Hint{T}(T, string)"/>): Unity's own
    /// <c>tooltip</c> only works in the editor, so nothing in the UI uses it.
    /// Mouse: holding still on anything with a wiki page opens that page (<see cref="WikiLinks.Opener"/>): a small bar
    /// fills while held, and the release that ends the hold is swallowed so it doesn't also click the thing (unequip,
    /// start a node...). Touch: a long press shows the card and it stays after the finger lifts (pinned); the next tap
    /// anywhere only closes it, and holding the card itself opens its wiki page.
    /// One card for the whole UI: <see cref="UiRoot"/> calls <see cref="Install"/> and <see cref="Tick"/>.
    /// </summary>
    public static class HoverCard
    {
        const float Delay = 0.25f;
        const float Offset = 18f;
        const float LongPress = 0.45f;
        /// <summary>Until the card has been laid out (its width is in Lemrov.uss, .item-tooltip).</summary>
        const float FallbackWidth = 300f;
        /// <summary>Hold this long to open the wiki (mouse on the thing, touch on a pinned card).</summary>
        const float WikiHold = 0.6f;
        /// <summary>The hold bar shows after this (mouse), so ordinary clicks never flash it.</summary>
        const float HoldBarAfter = 0.15f;
        /// <summary>Moving further than this (px) is a drag or scroll, not a hold.</summary>
        const float HoldSlop = 8f;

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
        static readonly System.Collections.Generic.List<ScrollList> scrollers = new System.Collections.Generic.List<ScrollList>();
        static float showAt = -1;
        static Vector2 pointer;
        static bool shown;
        // Touch: a long press shows the card (no hover on phones). Lifting pins it (it stays) and drops the click the
        // press would make, so reading a hint never acts (unequips, spends a point...). While pinned, the next press
        // anywhere is eaten: off the card it closes it, on the card it starts the wiki hold (cardPress).
        // touchInput: the last press or hover came from touch, for the footer.
        static bool touchPress, swallowClick, touchInput, pinned, cardPress;
        static int cardPointer;

        // Long press to open the wiki.
        static VisualElement holdBar, holdFill, holdTarget;
        static Func<HoverRef> holdWhat;
        static float holdStart, holdLength, holdBarAt;
        static Vector2 holdPos;
        static int holdPointer;
        static bool holdTouch;
        // The release after a hold opened the wiki: stopped at the root so no button or card acts on it.
        static bool swallowRelease;
        static int swallowPointer;
        static float swallowSince;
        static float swallowClickAt = -10f;
        // Fast tapping on phones can lose a finger's release event, which would leave a hold (or the touch card) running
        // until it opened the wiki. When no finger has been down for a moment, the press is treated as over.
        const float LostReleaseGrace = 0.1f;
        static float noTouchSince = -1f;

        /// <summary>Create the card on top of everything (called once by UiRoot). <paramref name="root"/> is the
        /// themed ".app" element, so the card follows the equipped colour theme.</summary>
        public static void Install(VisualElement root)
        {
            layer = Ui.Div("tooltip-layer");
            layer.pickingMode = PickingMode.Ignore;
            // A dim banner card (Banner kit); Clear() puts its inner frame back after each rebuild.
            card = Motion.Dynamic(Banner.Card("card", "item-tooltip", "dim"));
            card.pickingMode = PickingMode.Ignore;
            layer.Add(card);
            holdBar = Motion.Dynamic(Ui.Div("wiki-hold"));
            holdBar.Add(Ui.Text("Hold for wiki", "wiki-hold-label"));
            var track = Ui.Div("wiki-hold-track");
            holdFill = Ui.Div("wiki-hold-fill");
            track.Add(holdFill);
            holdBar.Add(track);
            Ui.NoPicking(holdBar);
            layer.Add(holdBar);
            root.Add(layer);
            Ui.Show(card, false);
            Ui.Show(holdBar, false);
            // Trickle-down on the root runs before anything under the pointer, so the hold's release never clicks.
            // The finger can end anywhere (on the card, which takes no pointer events), so releases are watched here.
            root.RegisterCallback<PointerUpEvent>(ev =>
            {
                if (cardPress && ev.pointerId == cardPointer)
                {
                    cardPress = false;
                    CancelHold();
                    if (pinned) Hide(); // a tap on the card closes it too
                    Swallow(ev);
                    return;
                }
                if (swallowRelease && ev.pointerId == swallowPointer)
                {
                    swallowRelease = false;
                    if (Time.unscaledTime - swallowSince <= 1f) { Swallow(ev); return; } // else stale (its release was lost): don't eat a later tap
                }
                OnRelease(ev);
            }, TrickleDown.TrickleDown);
            root.RegisterCallback<ClickEvent>(ev =>
            {
                if (Time.unscaledTime - swallowClickAt > 0.1f) return;
                swallowClickAt = -10f;
                ev.StopImmediatePropagation();
            }, TrickleDown.TrickleDown);
            root.RegisterCallback<PointerDownEvent>(OnPress, TrickleDown.TrickleDown);
            root.RegisterCallback<PointerMoveEvent>(ev =>
            {
                if (holdTarget != card || ev.pointerId != holdPointer) return;
                float dx = ev.position.x - holdPos.x, dy = ev.position.y - holdPos.y;
                if (dx * dx + dy * dy > HoldSlop * HoldSlop) CancelHold(); // sliding off: no wiki, the lift still closes the card
            }, TrickleDown.TrickleDown);
            root.RegisterCallback<PointerCancelEvent>(ev =>
            {
                swallowRelease = false;
                if (cardPress) { cardPress = false; CancelHold(); }
                if (touchPress) Hide();
            }, TrickleDown.TrickleDown);
            // Placed again once its real size is known (a touch card doesn't follow the finger, so no move re-places it).
            card.RegisterCallback<GeometryChangedEvent>(ev => { if (shown) Place(); });
        }

        /// <summary>Touch: lifting after the card showed pins it and eats the release; a short tap goes through.</summary>
        static void OnRelease(PointerUpEvent ev)
        {
            if (!touchPress) return;
            if (!shown) { Hide(); return; }
            touchPress = false;
            pinned = true;
            Swallow(ev);
        }

        /// <summary>Every press, before anything under it. While a touch card is pinned, the press is eaten: off the card it
        /// closes it, on a wiki card it starts the hold for its page (a quick tap there closes it on release).</summary>
        static void OnPress(PointerDownEvent ev)
        {
            // A new finger cancels a hold by another one (fast multi-finger tapping is tapping, not holding).
            if (holdTarget != null && ev.pointerId != holdPointer) CancelHold();
            if (!pinned) return;
            ev.StopImmediatePropagation();
            cardPress = true;
            cardPointer = ev.pointerId;
            var b = card.worldBound;
            bool onCard = ev.position.x >= b.xMin && ev.position.x <= b.xMax && ev.position.y >= b.yMin && ev.position.y <= b.yMax;
            if (onCard && hintSource == null && source != null) StartHold(card, source, ev.pointerId, ev.position, true);
            else Hide();
        }

        /// <summary>Stop a release (and the click it makes) from reaching anything.</summary>
        static void Swallow(PointerUpEvent ev)
        {
            swallowClickAt = Time.unscaledTime;
            ev.StopImmediatePropagation();
            var held = ev.target as VisualElement; // a Button holds the pointer while pressed: let go of it
            if (held != null && held.HasPointerCapture(ev.pointerId)) held.ReleasePointer(ev.pointerId);
        }

        /// <summary>The loaded content's wiki, behind every card (null before the first profile loads).</summary>
        public static Wiki Pages { get { return wiki; } }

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
            e.RegisterCallback<PointerEnterEvent>(ev => { if (pinned) return; touchInput = ev.pointerType != "mouse"; Enter(e, what, ev.position); hintSource = hint; });
            e.RegisterCallback<PointerMoveEvent>(ev =>
            {
                if (holdTarget == e && ev.pointerId == holdPointer)
                {
                    float dx = ev.position.x - holdPos.x, dy = ev.position.y - holdPos.y;
                    if (dx * dx + dy * dy > HoldSlop * HoldSlop) CancelHold();
                }
                // A touch card stays where it opened, so the finger can slide onto it (OnRelease).
                if (target == e && !(touchPress && shown) && !pinned) { pointer = ev.position; if (shown) Place(); }
            });
            e.RegisterCallback<PointerLeaveEvent>(ev => { if (holdTarget == e) CancelHold(); if (target == e && !(touchPress && shown) && !pinned) Hide(); });
            e.RegisterCallback<PointerDownEvent>(ev =>
            {
                bool touch = ev.pointerType != "mouse";
                touchInput = touch;
                if (what != null && !touch && ev.button == 0) StartHold(e, what, ev.pointerId, ev.position, touch);
                if (touch)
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
                if (holdTarget == e) CancelHold();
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

        /// <summary>Start timing a hold on <paramref name="e"/>, if what it shows has a wiki page.
        /// The innermost element wins (its down event comes last).</summary>
        static void StartHold(VisualElement e, Func<HoverRef> what, int pointerId, Vector2 pos, bool touch)
        {
            var r = what();
            if (r.Id == null || r.Extra != HoverExtra.None) { CancelHold(); return; }
            holdTarget = e;
            holdWhat = what;
            holdPointer = pointerId;
            holdPos = pos;
            holdTouch = touch;
            holdStart = Time.unscaledTime;
            holdLength = WikiHold;
            holdBarAt = HoldBarAfter;
            Ui.Show(holdBar, false);
        }

        /// <summary>Stop a hold (moved, lifted, left, or a drag took over, e.g. the bank lifting a tile).</summary>
        public static void CancelHold()
        {
            holdTarget = null;
            holdWhat = null;
            if (holdBar != null) Ui.Show(holdBar, false);
        }

        /// <summary>A touch hold or touch card with no finger on the screen lost its release: end it quietly.</summary>
        static void CheckLostRelease()
        {
            bool touchActive = (holdTarget != null && holdTouch) || touchPress || cardPress;
            if (!touchActive || Input.touchCount > 0) { noTouchSince = -1f; return; }
            if (noTouchSince < 0) { noTouchSince = Time.unscaledTime; return; }
            if (Time.unscaledTime - noTouchSince < LostReleaseGrace) return; // the real release may still be on its way
            noTouchSince = -1f;
            CancelHold();
            cardPress = false;
            if (touchPress) { touchPress = false; if (shown) pinned = true; else Hide(); } // no swallowed click: the next tap must work
        }

        static void TickHold()
        {
            if (holdTarget == null) return;
            if (game == null || holdTarget.panel == null) { CancelHold(); return; }
            float t = Time.unscaledTime - holdStart;
            if (t >= holdLength) { FireHold(); return; }
            if (t < holdBarAt) return;
            Ui.Show(holdBar, true);
            layer.BringToFront();
            // Scale-x (USS: full width, origin left), not width: no relayout while the bar fills.
            holdFill.style.scale = new Scale(new Vector2(Mathf.Clamp01((t - holdBarAt) / (holdLength - holdBarAt)), 1f));
            float bw = float.IsNaN(holdBar.layout.width) || holdBar.layout.width <= 0 ? 96f : holdBar.layout.width;
            Motion.Move(holdBar, Mathf.Max(8f, holdPos.x - bw * 0.5f),
                Mathf.Max(8f, holdPos.y - (holdTouch ? 52f : 40f))); // above the finger or cursor
        }

        static void FireHold()
        {
            var r = holdWhat();
            int id = holdPointer;
            CancelHold();
            if (r.Id == null || r.Extra != HoverExtra.None || WikiLinks.Opener == null) return;
            swallowRelease = true;
            swallowPointer = id;
            swallowSince = Time.unscaledTime;
            Hide();
            WikiLinks.Opener(r.Kind, r.Id);
        }

        /// <summary>Drop the card, e.g. when a list starts scrolling under the finger.</summary>
        public static void Hide()
        {
            CancelHold();
            if (touchPress && shown) swallowClick = true; // the finger was reading the card, not pressing the thing
            touchPress = false;
            pinned = false;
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
            if (card == null) return;
            CheckLostRelease();
            TickHold();
            if (target == null) return;
            if ((game == null && hintSource == null) || target.panel == null) { Hide(); return; }
            if (!shown && Time.unscaledTime >= showAt)
            {
                if (!(hintSource != null ? BuildHint(hintSource()) : Build(source()))) { Hide(); return; }
                shown = true;
                Ui.Show(card, true);
                layer.BringToFront();
                Place();
            }
            if (shown) foreach (var sc in scrollers) sc.Tick(Time.unscaledDeltaTime);
        }

        static bool BuildHint(string text)
        {
            if (string.IsNullOrEmpty(text)) return false;
            scrollers.Clear();
            ClearCard();
            card.EnableInClassList("hint", true);
            card.Add(Ui.Text(text, "tooltip-hint"));
            Ui.NoPicking(card); // never take the hover from the element under it
            return true;
        }

        static bool Build(HoverRef r)
        {
            if (r.Id == null) return false;
            var tip = r.Extra == HoverExtra.Achievement ? wiki.AchievementTip(r.Id, game)
                : r.Extra == HoverExtra.Cosmetic ? wiki.CosmeticTip(r.Id, game)
                : wiki.Tip(r.Kind, r.Id, game);
            if (tip == null) return false;
            ClearCard();
            card.EnableInClassList("hint", false);
            scrollers.Clear();
            Fill(card, tip, Banner.Well(Icon(r), "tooltip-well"), r.Extra == HoverExtra.None && r.Kind == WikiKind.Monster, scrollers);
            if (r.Extra == HoverExtra.None) // achievements and cosmetics have no wiki page
                card.Add(Ui.Text(touchInput ? "Hold this card for Wiki page" : "Long press for Wiki page", "dim", "small", "tooltip-foot"));
            Ui.NoPicking(card); // never take the hover from the element under it
            return true;
        }

        /// <summary>Empty the card, keeping the banner card's inner frame (hidden on plain hints).</summary>
        static void ClearCard()
        {
            card.Clear();
            var frame = Ui.Div("banner-card-frame");
            frame.pickingMode = PickingMode.Ignore;
            card.Add(frame);
        }

        /// <summary>The loaded game's simple card for (kind, id), the same one as on hover, or null.</summary>
        public static WikiPage Tip(WikiKind kind, string id)
        {
            return wiki == null || game == null ? null : wiki.Tip(kind, id, game);
        }

        /// <summary>List rows a card shows at once; longer lists scroll (hover card) or end in "+N more" (in place).</summary>
        const int ListRows = 3;

        /// <summary>
        /// Lay out a card: icon, name with its tags (price, bank count, proficiency...) and the category in gold caps, summary,
        /// the top stat boxes and rows, the notice (requirement / found / owned), a progress bar, a ◆ rule, then each list
        /// section titled with its count. Used by the hover card, which passes <paramref name="scroll"/> so long lists
        /// glide through a few-row window, and by panels that show the same card in place (the bank's detail
        /// card), where long lists stop at a "+N more" row. <paramref name="own"/> may lay out a list section its own way
        /// (the bank's folds); it returns null for the ones to show as usual.
        /// </summary>
        public static void Fill(VisualElement into, WikiPage tip, VisualElement icon, bool danger = false, System.Collections.Generic.List<ScrollList> scroll = null,
            System.Func<WikiSection, VisualElement> own = null)
        {
            var head = Ui.Div("row", "tooltip-head");
            head.Add(icon);
            var col = Ui.Div("header-col");
            var nameRow = Ui.Div("tooltip-name-row");
            var name = Ui.Text(tip.Entry.Name, "tooltip-name");
            if (danger) name.AddToClassList("tooltip-name-danger");
            nameRow.Add(name);
            foreach (var ch in tip.Chips) nameRow.Add(Chip(ch));
            col.Add(nameRow);
            col.Add(Ui.Text((tip.Subtitle ?? tip.Entry.Subtitle ?? "").ToUpperInvariant(), "tooltip-kind"));
            head.Add(col);
            into.Add(head);
            if (!string.IsNullOrEmpty(tip.Summary)) into.Add(Ui.Text(tip.Summary, "tooltip-summary"));
            bool noticeDone = false;
            foreach (var s in tip.Sections)
            {
                bool topSection = s.Title == "Overview" || s.Title == "Stats";
                if (!topSection)
                {
                    if (!noticeDone) { AddNotice(into, tip); into.Add(Banner.Rule("tooltip-rule")); noticeDone = true; }
                    var custom = own != null ? own(s) : null;
                    if (custom != null) { into.Add(custom); continue; }
                    into.Add(Ui.Text(SectionTitle(s), "tooltip-section"));
                }
                if (s.Stats.Count > 0) into.Add(Stats(s.Stats));
                if (topSection || s.Lines.Count <= ListRows)
                {
                    foreach (var l in s.Lines) into.Add(Line(l));
                }
                else if (scroll != null)
                {
                    var list = new ScrollList();
                    foreach (var l in s.Lines) list.Track.Add(Line(l));
                    scroll.Add(list);
                    into.Add(list.Window);
                }
                else AddLines(into, s);
            }
            if (!noticeDone) AddNotice(into, tip);
        }

        /// <summary>A list section's title in caps with its count: "WHERE TO GET IT (9)".</summary>
        public static string SectionTitle(WikiSection s)
        {
            var title = s.Title.ToUpperInvariant();
            return s.Lines.Count > 0 && s.Stats.Count == 0 ? title + " (" + s.Lines.Count + ")" : title;
        }

        /// <summary>A section's rows in place: the first few, then "+N more".</summary>
        public static void AddLines(VisualElement into, WikiSection s)
        {
            for (int i = 0; i < s.Lines.Count && i < ListRows; i++) into.Add(Line(s.Lines[i]));
            if (s.Lines.Count > ListRows) into.Add(Line(new WikiLine("+" + (s.Lines.Count - ListRows) + " more", "")));
        }

        static void AddNotice(VisualElement into, WikiPage tip)
        {
            if (tip.Notice != null)
            {
                var n = Ui.Div("tooltip-notice");
                n.EnableInClassList("good", tip.Notice.Tone == Wiki.ToneGood);
                n.EnableInClassList("bad", tip.Notice.Tone == Wiki.ToneBad);
                n.Add(Ui.Text(tip.Notice.Label, "tooltip-notice-text"));
                if (!string.IsNullOrEmpty(tip.Notice.Value)) n.Add(Ui.Text(tip.Notice.Value, "tooltip-notice-value"));
                into.Add(n);
            }
            if (tip.Progress != null)
            {
                var p = Ui.Div("tooltip-progress");
                var row = Ui.Div("tooltip-progress-row");
                row.Add(Ui.Text(tip.Progress.Label, "tooltip-label"));
                row.Add(Ui.Text(Lemrov.Util.Format.Compact(tip.Progress.Current) + " / " + Lemrov.Util.Format.Compact(tip.Progress.Target), "tooltip-value"));
                p.Add(row);
                var bar = Ui.Div("tooltip-bar");
                var fill = Ui.Div("tooltip-bar-fill");
                fill.style.width = Length.Percent((float)(tip.Progress.Fraction * 100));
                bar.Add(fill);
                p.Add(bar);
                into.Add(p);
            }
        }

        static VisualElement Line(WikiLine l)
        {
            var row = Ui.Div("tooltip-line");
            var label = Ui.Text(l.Label, "tooltip-label");
            row.Add(label);
            // A bare name ("Fishing: Shrimp Spot") carries its own tone; otherwise the value does.
            var v = string.IsNullOrEmpty(l.Value) ? label : Ui.Text(l.Value, "tooltip-value");
            Tone(v, l.Tone);
            if (v != label) row.Add(v);
            return row;
        }

        static void Tone(VisualElement e, int tone)
        {
            e.EnableInClassList("good-text", tone == Wiki.ToneGood);
            e.EnableInClassList("danger-text", tone == Wiki.ToneBad);
        }

        static VisualElement Stats(System.Collections.Generic.List<WikiStat> stats)
        {
            var row = Ui.Div("tooltip-stats");
            for (int i = 0; i < stats.Count; i++)
            {
                var box = Ui.Div("tooltip-stat");
                box.EnableInClassList("last", i == stats.Count - 1);
                var v = Ui.Text(stats[i].Value, "tooltip-stat-value");
                Tone(v, stats[i].Tone);
                box.Add(v);
                box.Add(Ui.Text(stats[i].Label, "tooltip-stat-label"));
                row.Add(box);
            }
            return row;
        }

        /// <summary>A fact beside the name (price, bank count...): a dim gold tag with its icon.</summary>
        static VisualElement Chip(WikiChip ch)
        {
            Label t;
            var chip = Banner.IconTag(ChipIcon(ch.Icon), ch.Icon, out t, "dim", "tooltip-chip");
            t.text = ch.Text;
            Tone(t, ch.Tone);
            return chip;
        }

        internal static Texture2D ChipIcon(string icon)
        {
            switch (icon)
            {
                case WikiIcons.Coins: return Art.Item(ItemIds.Coins);
                case WikiIcons.Bank: return Art.Skill("bank");
                case WikiIcons.Proficiency: return Art.Load("Ui", "icon_proficiency");
                case WikiIcons.Xp: return Art.Load("Ui", "icon_graph");
                case WikiIcons.Kills: return Art.Skill("combat");
                default: return null;
            }
        }

        /// <summary>A list that shows a few rows and glides to its end and back while the card is open: a pause at the
        /// top, a slow scroll down, a pause at the bottom, a quicker scroll back. Moved by <see cref="Tick"/>.</summary>
        public sealed class ScrollList
        {
            const float HoldTop = 1.2f, HoldEnd = 1.5f, DownSpeed = 18f, UpSpeed = 80f;
            public readonly VisualElement Window, Track;
            float t;

            public ScrollList()
            {
                Window = Ui.Div("tooltip-scroll");
                Track = Ui.Div("tooltip-scroll-track");
                Track.usageHints = UsageHints.DynamicTransform;
                Window.Add(Track);
                var fade = Ui.Div("tooltip-scroll-fade");
                Art.Set(fade, Art.Load("Ui", "fade_bottom"));
                Window.Add(fade);
            }

            public void Tick(float dt)
            {
                float max = Track.layout.height - Window.layout.height;
                if (float.IsNaN(max) || max <= 1f) return;
                float down = max / DownSpeed, up = max / UpSpeed;
                t = (t + dt) % (HoldTop + down + HoldEnd + up);
                float y = t < HoldTop ? 0f
                    : t < HoldTop + down ? (t - HoldTop) * DownSpeed
                    : t < HoldTop + down + HoldEnd ? max
                    : max - (t - HoldTop - down - HoldEnd) * UpSpeed;
                Track.style.translate = new Translate(0, -Mathf.Clamp(y, 0f, max));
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

        /// <summary>Mouse: below-right of the pointer, flipped to stay inside the screen. Touch: centred on the finger and
        /// above it, or below it when there's more room there, so the finger isn't covering it and can slide onto it.</summary>
        static void Place()
        {
            float w = layer.layout.width, h = layer.layout.height;
            float ch = float.IsNaN(card.layout.height) || card.layout.height <= 0 ? 220f : card.layout.height;
            float cw = float.IsNaN(card.layout.width) || card.layout.width <= 0 ? FallbackWidth : card.layout.width;
            float x, y;
            if (touchPress)
            {
                float gap = Offset * 3;
                x = pointer.x - cw / 2;
                float above = pointer.y - gap - ch, below = pointer.y + gap;
                bool fitsAbove = above >= 8, fitsBelow = h <= 0 || below + ch <= h - 8;
                y = fitsAbove ? above : fitsBelow ? below
                    : pointer.y - gap >= h - pointer.y - gap ? 8f : h - 8 - ch; // neither fits: the bigger side, clamped
            }
            else
            {
                x = pointer.x + Offset;
                y = pointer.y + Offset;
                if (w > 0 && x + cw > w - 8) x = pointer.x - Offset - cw;
            }
            if (w > 0 && x + cw > w - 8) x = w - 8 - cw;
            if (h > 0 && y + ch > h - 8) y = h - 8 - ch;
            Motion.Move(card, Mathf.Max(8f, x), Mathf.Max(8f, y));
        }
    }
}
