using System.Runtime.CompilerServices;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Rich text that colours part of a label (<c>&lt;color=…&gt;</c>) with a palette colour instead of a hex written in C#,
    /// so it follows palette.uss and the Colour-scheme cosmetic. The label gets a tone class ("rich-gold",
    /// "rich-bad", "rich-red-ink") whose USS sets <c>--rich-colour</c>; the text is a template with {c} where the hex goes, filled in
    /// when the style resolves (and again when the scheme changes). Change-only, like Ui.SetText.
    /// </summary>
    public static class RichColour
    {
        public const string Gold = "rich-gold", Bad = "rich-bad", RedInk = "rich-red-ink";

        static readonly CustomStyleProperty<Color> Prop = new CustomStyleProperty<Color>("--rich-colour");

        sealed class State { public string Template, Hex = "FFFFFF"; }

        static readonly ConditionalWeakTable<Label, State> states = new ConditionalWeakTable<Label, State>();

        /// <summary>Sets <paramref name="label"/> to <paramref name="template"/>, "{c}" standing for the
        /// <paramref name="tone"/> colour's hex (e.g. "&lt;color=#{c}&gt;5&lt;/color&gt;").</summary>
        public static void Set(Label label, string template, string tone)
        {
            State s;
            if (!states.TryGetValue(label, out s))
            {
                s = new State();
                states.Add(label, s);
                label.RegisterCallback<CustomStyleResolvedEvent>(e =>
                {
                    Color c;
                    if (!e.customStyle.TryGetValue(Prop, out c)) return;
                    s.Hex = ColorUtility.ToHtmlStringRGB(c);
                    Apply(label, s);
                });
            }
            label.AddToClassList(tone);
            s.Template = template;
            Apply(label, s);
        }

        static void Apply(Label label, State s)
        {
            Ui.SetText(label, s.Template == null ? "" : s.Template.Replace("{c}", s.Hex));
        }
    }
}
