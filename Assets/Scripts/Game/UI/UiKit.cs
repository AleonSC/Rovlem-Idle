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

        string tone;

        /// <summary>Fill colour: a <see cref="Theme"/> tone. Change-only.</summary>
        public void SetTone(string t)
        {
            if (t == tone) return;
            if (tone != null) RemoveFromClassList(tone);
            tone = t;
            if (tone != null) AddToClassList(tone);
        }
    }

    /// <summary>
    /// Colour tones. A tone is a USS class that sets the <c>--tone</c> variable from the theme's palette
    /// (Rovlem.uss, "Tones"); bars, badges, toast accents, dots and card edges paint with <c>var(--tone)</c>.
    /// So C# picks which colour, USS decides what it looks like, and theme cosmetics recolour it all.
    /// New skill: add its id here and a <c>--skill-&lt;id&gt;</c> + <c>.tone-skill-&lt;id&gt;</c> in Rovlem.uss.
    /// </summary>
    public static class Theme
    {
        public const string Gold = "tone-gold";
        public const string Danger = "tone-danger";
        public const string Good = "tone-good";
        public const string Steel = "tone-steel";
        public const string Dim = "tone-dim";
        public const string Pet = "tone-pet";

        static readonly HashSet<string> skillTones = new HashSet<string>
        {
            "woodcutting", "mining", "fishing", "smithing", "cooking", "thieving",
            SkillIds.Attack, SkillIds.Strength, SkillIds.Defence, SkillIds.Hitpoints,
        };

        /// <summary>The skill's colour; gold for skills without one.</summary>
        public static string Skill(string skillId)
        {
            return skillId != null && skillTones.Contains(skillId) ? "tone-skill-" + skillId : Gold;
        }

        public static string Category(ItemCategory cat)
        {
            return cat == ItemCategory.Currency ? Gold : "tone-cat-" + cat.ToString().ToLowerInvariant();
        }

        /// <summary>Give a freshly built element a tone (for elements whose tone never changes).</summary>
        public static void Tint(VisualElement e, string tone)
        {
            if (tone != null) e.AddToClassList(tone);
        }

        /// <summary>Two-letter placeholder icon text until item art exists ("Oak Logs" -> "OL").</summary>
        public static string Initials(string name)
        {
            if (string.IsNullOrEmpty(name)) return "?";
            var parts = name.Split(' ');
            if (parts.Length == 1) return name.Substring(0, Math.Min(2, name.Length));
            return parts[0].Substring(0, 1) + parts[parts.Length - 1].Substring(0, 1);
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
