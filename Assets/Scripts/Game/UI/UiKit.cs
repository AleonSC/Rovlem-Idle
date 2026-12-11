using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Rovlem.Util;

namespace Rovlem.Unity.UI
{
    /// <summary>Small builders so screens read like layout, plus change-only setters (no per-frame churn).</summary>
    public static class Ui
    {
        /// <summary>Tags a container's first and last children "first" / "last" (USS has no :first-child).</summary>
        public static void MarkEnds(VisualElement parent)
        {
            int n = parent.childCount;
            for (int i = 0; i < n; i++)
            {
                parent[i].EnableInClassList("first", i == 0);
                parent[i].EnableInClassList("last", i == n - 1);
            }
        }

        /// <summary>Makes an element and everything in it click-through (overlays that must not block the UI under them).</summary>
        public static void NoPicking(VisualElement e)
        {
            e.pickingMode = PickingMode.Ignore;
            foreach (var c in e.Children()) NoPicking(c);
        }

        /// <summary>A second click this soon after the first is part of a double-click. Buttons whose meaning
        /// changes when clicked (Fight becomes retreat, Start becomes Skip, Sell becomes Sure?) ignore it.</summary>
        public const float DoubleClickSeconds = 0.5f;

        /// <summary>True if this click is the second half of a double-click on a button that just changed meaning;
        /// <paramref name="lastClick"/> remembers the click that changed it.</summary>
        public static bool TooSoon(float lastClick)
        {
            return Time.unscaledTime - lastClick < DoubleClickSeconds;
        }

        public static VisualElement Div(params string[] classes)
        {
            var e = new VisualElement();
            foreach (var c in classes) e.AddToClassList(c);
            return e;
        }

        public static Label Text(string text, params string[] classes)
        {
            var l = new Label(text);
            foreach (var c in classes) l.AddToClassList(c);
            return l;
        }

        public static Button Btn(string text, Action onClick, params string[] classes)
        {
            var b = new Button(onClick) { text = text };
            b.AddToClassList("btn");
            foreach (var c in classes) b.AddToClassList(c);
            return b;
        }

        public static void SetText(Label l, string text)
        {
            if (l.text != text) l.text = text;
        }

        public static void SetText(Button b, string text)
        {
            if (b.text != text) b.text = text;
        }

        /// <summary>"LV 5" tag for the top-left of a card's art: the default way to show a level requirement.
        /// Put it inside a positioned art box; a <c>.locked</c> card turns it red.</summary>
        public static Label LevelBadge(int level) { return Text("LV " + level, "level-badge"); }

        /// <summary>Show or hide with the USS "hidden" class (change-only, no inline style).</summary>
        public static void Show(VisualElement e, bool show) { e.EnableInClassList("hidden", !show); }

        /// <summary>Panel header: badge, then a column with the title. Add more lines to <paramref name="col"/>.</summary>
        public static VisualElement Header(VisualElement badge, string title, out VisualElement col)
        {
            var header = Div("panel-header");
            header.Add(badge);
            col = Div("header-col");
            col.Add(Text(title, "h1"));
            header.Add(col);
            return header;
        }

        /// <summary>Centered gold card title between two ruled lines with diamonds: ──◆ TITLE ◆──. Returns the
        /// header; <paramref name="title"/> is its label, for titles that change.</summary>
        public static VisualElement FancyHeader(string text, out Label title)
        {
            var head = Div("fancy-header");
            head.Add(Div("fancy-line"));
            head.Add(Div("fancy-diamond"));
            title = Text(text, "fancy-title");
            head.Add(title);
            head.Add(Div("fancy-diamond"));
            head.Add(Div("fancy-line"));
            return head;
        }

        public static VisualElement FancyHeader(string text) { Label _; return FancyHeader(text, out _); }

        /// <summary>Panel header with a one-line dim subtitle.</summary>
        public static VisualElement Header(VisualElement badge, string title, string subtitle)
        {
            VisualElement col;
            var header = Header(badge, title, out col);
            col.Add(Text(subtitle, "dim", "small"));
            return header;
        }

        /// <summary>
        /// A popup that floats up and goes away (damage numbers, coin gains, "Caught!"): added to
        /// <paramref name="layer"/>, gets <paramref name="riseClass"/> next frame (a USS transition), removed after <paramref name="life"/>.
        /// </summary>
        public static void FloatUp(VisualElement layer, VisualElement pop, string riseClass, float life)
        {
            pop.pickingMode = PickingMode.Ignore;
            layer.Add(pop);
            UiRoot.After(0.02f, () => pop.AddToClassList(riseClass));
            UiRoot.After(life, () => pop.RemoveFromHierarchy());
        }

        /// <summary>"Shrimp ×12 (heals 30)", or null when no food is chosen.</summary>
        public static string FoodText(Game game)
        {
            var food = game.Content.Item(game.State.FoodItemId);
            return food == null ? null : food.Name + " ×" + Rovlem.Util.Format.Compact(game.State.Bank.Count(food.Id)) + " (heals " + food.Heal + ")";
        }

        /// <summary>"94 / 100": current HP (rounded up, see <see cref="PlayerHealth.Shown"/>) over the maximum.</summary>
        public static string HpText(GameState s)
        {
            return Rovlem.Util.Format.Whole(PlayerHealth.Shown(s)) + " / " + Rovlem.Util.Format.Whole(PlayerHealth.Max(s));
        }

        /// <summary>Clicking <paramref name="head"/> toggles "open" on <paramref name="box"/>. Closed (or <paramref name="defaultOpen"/>) until first toggled; saved per key.</summary>
        public static void Fold(VisualElement box, VisualElement head, string key, bool defaultOpen = false)
        {
            box.EnableInClassList("open", Settings.IsOpen(key, defaultOpen));
            head.RegisterCallback<ClickEvent>(e =>
            {
                bool open = !box.ClassListContains("open");
                box.EnableInClassList("open", open);
                Settings.SetOpen(key, open);
            });
        }

        /// <summary>A small "–" / "+" button that toggles "minimized" on <paramref name="card"/> (USS hides its
        /// ".min-body" children). Open until first toggled; saved per key.</summary>
        public static Button MinimizeButton(VisualElement card, string key)
        {
            Button btn = null;
            Action apply = null;
            btn = Btn("", () => { Settings.SetOpen(key, card.ClassListContains("minimized")); apply(); }, "btn-ghost", "btn-small", "min-btn");
            apply = () =>
            {
                bool min = !Settings.IsOpen(key, true);
                card.EnableInClassList("minimized", min);
                SetText(btn, min ? "+" : "–");
                HoverCard.Hint(btn, min ? "Expand" : "Minimize");
            };
            apply();
            return btn;
        }

        /// <summary>Adds the class for a moment, for one-shot USS transitions (click pulse, flash).</summary>
        public static void Pulse(VisualElement e, string cls, float seconds = 0.12f)
        {
            e.AddToClassList(cls);
            UiRoot.After(seconds, () => e.RemoveFromClassList(cls));
        }
    }

    /// <summary>Rounded progress bar: a track with a fill whose width follows Set(0..1).</summary>
    /// <summary>
    /// A dialog over the whole screen. Built when opened (a snapshot, no per-frame refresh); closes on the
    /// Close button or a click on the dim background. Goes inside the themed ".app" root so skins apply.
    /// </summary>
    public static class Popup
    {
        /// <summary>Close the newest open popup under <paramref name="app"/> (Android back). False if none is open.</summary>
        public static bool CloseTop(VisualElement app)
        {
            VisualElement top = null;
            foreach (var c in app.Children()) if (c.ClassListContains("popup-layer")) top = c;
            if (top == null) return false;
            top.RemoveFromHierarchy();
            return true;
        }

        public static VisualElement Open(VisualElement from, string title, VisualElement body, params string[] classes)
        {
            var host = from;
            while (host.parent != null && !host.ClassListContains("app")) host = host.parent;
            var layer = Ui.Div("modal-layer", "popup-layer");
            var dialog = Ui.Div("card", "modal", "popup");
            foreach (var c in classes) dialog.AddToClassList(c);
            dialog.Add(Ui.Text(title, "popup-title"));
            // Scrolls once the dialog hits its max-height (short phone screens), so Close stays on screen.
            var scroll = new Carousel("modal-scroll") { FitContent = true };
            scroll.Add(body);
            dialog.Add(scroll);
            dialog.Add(Ui.Btn("Close", () => layer.RemoveFromHierarchy(), "btn-ghost", "popup-close"));
            layer.Add(dialog);
            layer.RegisterCallback<ClickEvent>(e => { if (e.target == layer) layer.RemoveFromHierarchy(); });
            host.Add(layer);
            return layer;
        }
    }

    /// <summary>
    /// Default stat line for any timed action card: a bar that fills with the action's progress, with
    /// "[hourglass] 1.93s" on the left and "[star] +7 xp" on the right. Pair it with <see cref="Ui.LevelBadge"/>
    /// in the card's art for the level requirement. Call <see cref="SetStats"/> when the stats change and
    /// <see cref="Bar.Set"/> every frame (0 when idle). Add the "action-timer-inline" class for the compact
    /// "time / xp" box that sits under a card's title.
    /// </summary>
    public sealed class ActionTimer : Bar
    {
        readonly Label time, xp, extra;

        public ActionTimer(params string[] classes) : base(classes)
        {
            AddToClassList("action-timer");
            var row = Ui.Div("action-timer-row");
            var left = Ui.Div("action-timer-stat");
            left.Add(Art.Sprite(Art.Load("Ui", "icon_time"), 0, "Time", "action-timer-icon", "icon-time"));
            time = Ui.Text("", "action-timer-time");
            left.Add(time);
            row.Add(left);
            extra = Ui.Text("", "action-timer-extra");
            Ui.Show(extra, false);
            row.Add(extra);
            row.Add(Ui.Text("/", "action-timer-sep"));
            var right = Ui.Div("action-timer-stat");
            right.Add(Art.Sprite(Art.Load("Ui", "icon_xp"), 0, "Xp", "action-timer-icon", "icon-xp"));
            xp = Ui.Text("", "action-timer-xp");
            right.Add(xp);
            row.Add(right);
            Add(row);
        }

        /// <summary><paramref name="extraText"/>: optional short middle text (e.g. "72%" success); null hides it.</summary>
        public void SetStats(double seconds, double xpGain, string extraText = null)
        {
            Ui.SetText(time, Format.Seconds(seconds));
            Ui.SetText(xp, "+" + Format.Whole(xpGain) + " xp");
            Ui.Show(extra, !string.IsNullOrEmpty(extraText));
            if (!string.IsNullOrEmpty(extraText)) Ui.SetText(extra, extraText);
        }
    }

    public class Bar : VisualElement
    {
        readonly VisualElement fill;
        double last = -1;

        public Bar(params string[] classes)
        {
            AddToClassList("bar");
            foreach (var c in classes) AddToClassList(c);
            fill = new VisualElement();
            fill.AddToClassList("bar-fill");
            Add(fill);
        }

        public void Set(double p)
        {
            if (double.IsNaN(p)) p = 0;
            p = Math.Max(0, Math.Min(1, p));
            if (Math.Abs(p - last) < 0.0005) return;
            last = p;
            fill.style.width = Length.Percent((float)(p * 100));
        }

        Color? color;

        /// <summary>Content colours only (a skill's colour). Palette colours are USS tone classes ("tone-good").</summary>
        public void SetColor(Color c)
        {
            if (color.HasValue && color.Value.Equals(c)) return;
            color = c;
            fill.style.backgroundColor = c;
        }

        /// <summary>Drop the content colour so the bar's USS tone class shows again.</summary>
        public void ClearColor()
        {
            if (!color.HasValue) return;
            color = null;
            fill.style.backgroundColor = StyleKeyword.Null;
        }
    }

    /// <summary>
    /// Rows kept in step with a keyed list (bank items, sellable items) without rebuilding: call <see cref="Begin"/>,
    /// <see cref="Get"/> each id still listed (new ones are made and added to the parent), then <see cref="End"/>
    /// removes the rows that weren't asked for.
    /// </summary>
    public sealed class KeyedRows<T> where T : class
    {
        readonly VisualElement parent;
        readonly Func<string, T> make;
        readonly Func<T, VisualElement> rootOf;
        readonly Dictionary<string, T> rows = new Dictionary<string, T>();
        readonly HashSet<string> seen = new HashSet<string>();
        readonly List<string> gone = new List<string>();

        public KeyedRows(VisualElement parent, Func<string, T> make, Func<T, VisualElement> rootOf)
        {
            this.parent = parent;
            this.make = make;
            this.rootOf = rootOf;
        }

        /// <summary>Rows asked for since <see cref="Begin"/>.</summary>
        public int Count { get { return seen.Count; } }

        public void Begin() { seen.Clear(); }

        public T Get(string id)
        {
            T row;
            if (!rows.TryGetValue(id, out row)) { row = make(id); rows[id] = row; parent.Add(rootOf(row)); }
            seen.Add(id);
            return row;
        }

        public void End()
        {
            gone.Clear();
            foreach (var kv in rows) if (!seen.Contains(kv.Key)) gone.Add(kv.Key);
            foreach (var id in gone) { rootOf(rows[id]).RemoveFromHierarchy(); rows.Remove(id); }
        }
    }

    /// <summary>
    /// Cheap change check for per-frame refreshes: feed it the values a text depends on and rebuild the
    /// string only when they changed (Ui.SetText alone still pays for building the string every frame).
    /// <code>if (new Stamp().Add(xp).Add(level).Changed(ref xpStamp)) Ui.SetText(...)</code>
    /// </summary>
    public struct Stamp
    {
        long h;
        public Stamp Add(long v) { unchecked { h = (h == 0 ? 1469598103 : h) * 1099511628211L ^ v; } return this; }
        public Stamp Add(double v) { return Add(BitConverter.DoubleToInt64Bits(v)); }
        public Stamp Add(bool v) { return Add(v ? 1L : 2L); }
        /// <summary>By reference (which item, which action), not by value.</summary>
        public Stamp Add(object o) { return Add(o == null ? 3L : (long)System.Runtime.CompilerServices.RuntimeHelpers.GetHashCode(o)); }
        /// <summary>True when the stamped values differ from last time, or the number format setting changed
        /// since (so text stamped with "12.3K" is rebuilt as "12,345").</summary>
        public bool Changed(ref long last)
        {
            long now = unchecked(h * 31 + Rovlem.Util.Format.Version);
            if (now == last) return false;
            last = now;
            return true;
        }
    }

    /// <summary>
    /// Colours keyed by content (skills, item categories). The fixed palette (gold, danger, good, steel)
    /// lives only in Rovlem.uss: use the tone-* classes for it.
    /// </summary>
    public static class Theme
    {
        static readonly Dictionary<string, Color> skillColors = new Dictionary<string, Color>();

        /// <summary>A skill's colour, from <see cref="SkillDef.Color"/> in ContentDb (gold if unknown).</summary>
        public static Color Skill(string skillId)
        {
            Color c;
            if (skillColors.TryGetValue(skillId ?? "", out c)) return c;
            var runner = GameRunner.Instance;
            var skill = runner != null && runner.Content != null ? runner.Content.Skill(skillId) : null;
            c = Hex(skill != null && skill.Color != null ? skill.Color : SkillDef.DefaultColor);
            if (skill != null) skillColors[skillId] = c;
            return c;
        }

        /// <summary>USS tone class for an item category ("tone-cat-food"): the tile behind an item without art.</summary>
        public static string Category(ItemCategory cat)
        {
            return "tone-cat-" + cat.ToString().ToLowerInvariant();
        }

        /// <summary>Two-letter placeholder icon text until item art exists ("Oak Logs" -> "OL").</summary>
        public static string Initials(string name)
        {
            if (string.IsNullOrEmpty(name)) return "?";
            var parts = name.Split(' ');
            if (parts.Length == 1) return name.Substring(0, Math.Min(2, name.Length));
            return parts[0].Substring(0, 1) + parts[parts.Length - 1].Substring(0, 1);
        }

        /// <summary>The colour with its alpha scaled by <paramref name="alpha"/> (clamped 0..1), for drawn effects.</summary>
        public static Color With(Color c, float alpha) { return new Color(c.r, c.g, c.b, c.a * Mathf.Clamp01(alpha)); }

        public static Color Hex(string hex)
        {
            hex = hex.TrimStart('#');
            int v = Convert.ToInt32(hex, 16);
            return new Color(((v >> 16) & 255) / 255f, ((v >> 8) & 255) / 255f, (v & 255) / 255f, 1f);
        }
    }

    /// <summary>A screen region that is rebuilt rarely and refreshed every frame.</summary>
    public abstract class Panel
    {
        public readonly VisualElement Root;
        protected Panel(params string[] classes) { Root = Ui.Div(classes); }
        /// <summary>Called every frame while visible: update text, bars and state classes only.</summary>
        public abstract void Refresh();
        public virtual void OnShow() { }
        /// <summary>Another panel is about to replace this one.</summary>
        public virtual void OnHide() { }
        /// <summary>The screen turned portrait (true) or landscape. Only for layout USS can't do (moving elements).</summary>
        public virtual void SetPortrait(bool portrait) { }
        /// <summary>The panel is being thrown away (profile closed): unsubscribe from Game events.</summary>
        public virtual void Unbind() { }
    }
}
