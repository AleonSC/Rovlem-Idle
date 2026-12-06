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

        public static void Show(VisualElement e, bool show)
        {
            e.style.display = show ? DisplayStyle.Flex : DisplayStyle.None;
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

        public void SetColor(Color c) { fill.style.backgroundColor = c; }
    }

    /// <summary>
    /// "Modern medieval fantasy" palette: dark stone, parchment text, gold accents.
    /// Shared colours live in Rovlem.uss; colours keyed by content (skills, item categories) live here.
    /// </summary>
    public static class Theme
    {
        public static readonly Color Gold = Hex("#d9ad55");
        public static readonly Color Danger = Hex("#c2483f");
        public static readonly Color Good = Hex("#79a85a");
        public static readonly Color Steel = Hex("#6489b3");
        public static readonly Color Dim = Hex("#8c7c66");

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
            return skillColors.TryGetValue(skillId ?? "", out c) ? c : Gold;
        }

        public static Color Category(ItemCategory cat)
        {
            switch (cat)
            {
                case ItemCategory.Resource: return Hex("#7a6a52");
                case ItemCategory.Bar: return Hex("#8f8f9a");
                case ItemCategory.Food: return Hex("#c0763a");
                case ItemCategory.Equipment: return Hex("#6489b3");
                case ItemCategory.Currency: return Gold;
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
    }
}
