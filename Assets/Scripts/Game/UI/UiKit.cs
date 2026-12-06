using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace Rovlem.Unity.UI
{
    /// <summary>Small builders so screens read like layout, plus change-only setters (no per-frame churn).</summary>
    public static class Ui
    {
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

        /// <summary>Adds the class for a moment, for one-shot USS transitions (click pulse, flash).</summary>
        public static void Pulse(VisualElement e, string cls, float seconds = 0.12f)
        {
            e.AddToClassList(cls);
            UiRoot.After(seconds, () => e.RemoveFromClassList(cls));
        }
    }

    /// <summary>Rounded progress bar: a track with a fill whose width follows Set(0..1).</summary>
    public sealed class Bar : VisualElement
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
        public bool Changed(ref long last)
        {
            if (h == last) return false;
            last = h;
            return true;
        }
    }

    /// <summary>
    /// Colours keyed by content (skills, item categories). The fixed palette (gold, danger, good, steel)
    /// lives only in Rovlem.uss: use the tone-* classes for it.
    /// </summary>
    public static class Theme
    {
        static readonly Dictionary<string, Color> skillColors = new Dictionary<string, Color>
        {
            { "woodcutting", Hex("#79a85a") },
            { "mining", Hex("#b07a4f") },
            { "fishing", Hex("#4f97bd") },
            { "smithing", Hex("#d0663c") },
            { "cooking", Hex("#d99a3f") },
            { "thieving", Hex("#9a72c4") },
            { SkillIds.Attack, Hex("#c2483f") },
            { SkillIds.Strength, Hex("#a8743a") },
            { SkillIds.Defence, Hex("#6489b3") },
            { SkillIds.Hitpoints, Hex("#c9566b") },
        };

        public static Color Skill(string skillId)
        {
            Color c;
            return skillColors.TryGetValue(skillId ?? "", out c) ? c : Hex("#d9ad55");
        }

        public static Color Category(ItemCategory cat)
        {
            switch (cat)
            {
                case ItemCategory.Resource: return Hex("#7a6a52");
                case ItemCategory.Bar: return Hex("#8f8f9a");
                case ItemCategory.Food: return Hex("#c0763a");
                case ItemCategory.Equipment: return Hex("#6489b3");
                case ItemCategory.Currency: return Hex("#d9ad55");
                default: return Hex("#6f6475");
            }
        }

        /// <summary>Two-letter placeholder icon text until item art exists ("Oak Logs" -> "OL").</summary>
        public static string Initials(string name)
        {
            if (string.IsNullOrEmpty(name)) return "?";
            var parts = name.Split(' ');
            if (parts.Length == 1) return name.Substring(0, Math.Min(2, name.Length));
            return parts[0].Substring(0, 1) + parts[parts.Length - 1].Substring(0, 1);
        }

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
        /// <summary>The panel is being thrown away (profile closed): unsubscribe from Game events.</summary>
        public virtual void Unbind() { }
    }
}
