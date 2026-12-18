using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// A dialogue line that writes itself out (mockups/dialogue-typing, style B): letters appear one by one (about 38 a
    /// second, a short pause after , . ? !), a soft "talk" blip plays about every third letter (lower for NPCs, higher
    /// for you) and the bubble gives a small jiggle on each blip, settling when the line ends. The unwritten rest of the
    /// text is laid out invisible (rich-text alpha), so the bubble is full size from the start and never grows.
    /// Clicking the bubble finishes the line at once. The jiggle follows Settings → Screen shake; the blips follow mute.
    /// Purely visual: it never touches game state.
    /// </summary>
    public sealed class Typewriter
    {
        const float Letter = 0.026f, Comma = 0.14f, Stop = 0.30f, BlipGap = 0.07f, Settle = 0.3f, Between = 0.45f;

        readonly Label label;
        readonly VisualElement bubble, row;
        readonly string text;
        readonly bool you;
        Action onDone;
        int shown;
        float due, lastBlip = -1f, kick = -1f, doneAt = -1f;
        bool started, finished, stopped;

        /// <summary>True from the first letter until the line is all written.</summary>
        public bool Typing { get { return started && !finished; } }
        public bool Finished { get { return finished; } }

        /// <summary>Lines already typed this session (a quest step's lines type once; after that they just show).</summary>
        static readonly HashSet<string> seen = new HashSet<string>();

        /// <summary>Set <paramref name="label"/> up to write out <paramref name="text"/>. Until <see cref="Play"/> the
        /// line's <paramref name="row"/> (portrait and bubble) is hidden; it fades in as it starts. Text with rich-text
        /// tags can't be split letter by letter, so it shows whole.</summary>
        public Typewriter(VisualElement row, VisualElement bubble, Label label, string text, bool you)
        {
            this.label = label;
            this.bubble = bubble;
            this.row = row;
            this.text = text ?? "";
            this.you = you;
            if (this.text.IndexOf('<') >= 0 || this.text.Length == 0) { finished = true; Ui.SetText(label, this.text); return; }
            Ui.SetText(label, Hidden(0));
            row.AddToClassList("typewriter-wait");
            Ui.OnClick(bubble, e => Finish());
        }

        /// <summary>Start writing; <paramref name="done"/> runs once the line is complete (also when skipped).</summary>
        public void Play(Action done = null)
        {
            onDone = done;
            row.RemoveFromClassList("typewriter-wait");
            if (finished) { Done(); return; }
            if (started) return;
            started = true;
            Motion.Dynamic(bubble);
            bubble.schedule.Execute(Tick).Every(0).Until(() => stopped);
        }

        /// <summary>Write the rest at once (a click while it types).</summary>
        public void Finish()
        {
            if (finished) return;
            shown = text.Length;
            Ui.SetText(label, text);
            finished = true;
            row.RemoveFromClassList("typewriter-wait");
            if (!started) { stopped = true; return; }
            doneAt = Time.unscaledTime;
            Done();
        }

        void Done()
        {
            var d = onDone;
            onDone = null;
            if (d != null) d();
        }

        void Tick()
        {
            float now = Time.unscaledTime;
            if (due <= 0) due = now;
            if (!finished)
            {
                bool blip = false;
                while (shown < text.Length && now >= due)
                {
                    char ch = text[shown++];
                    due += Letter + (ch == ',' ? Comma : ch == '.' || ch == '?' || ch == '!' ? Stop : 0f);
                    if (!char.IsWhiteSpace(ch)) blip = true;
                }
                if (blip && now - lastBlip >= BlipGap)
                {
                    lastBlip = now;
                    kick = now;
                    AudioManager.Talk(you);
                }
                if (shown >= text.Length) { finished = true; doneAt = now; Ui.SetText(label, text); Done(); }
                else Ui.SetText(label, Hidden(shown));
            }
            Wobble(now);
        }

        /// <summary>The jiggle: kicked by each blip, dies away fast; reset once the line has settled.</summary>
        void Wobble(float now)
        {
            if ((finished && now - doneAt > Settle) || kick < 0 || !Settings.ScreenShake)
            {
                bubble.style.rotate = StyleKeyword.Null;
                bubble.style.translate = StyleKeyword.Null;
                if (finished) stopped = true;
                return;
            }
            float d = now - kick, a = Mathf.Exp(-d * 18f), w = Mathf.Sin(d * 55f);
            bubble.style.rotate = new Rotate(Angle.Degrees(a * w * 0.55f * (you ? -1f : 1f)));
            bubble.style.translate = new Translate(a * w * 1.2f, -a * 1.5f);
        }

        /// <summary>The first <paramref name="n"/> letters, then the rest invisible so the layout doesn't move.</summary>
        string Hidden(int n) { return n >= text.Length ? text : text.Substring(0, n) + "<alpha=#00>" + text.Substring(n); }

        /// <summary>Write <paramref name="lines"/> out one after the other with a short gap between them. With a
        /// <paramref name="key"/> they type only the first time this session; after that they show whole.</summary>
        public static void Chain(IList<Typewriter> lines, string key = null)
        {
            if (lines.Count == 0) return;
            if (key != null && !seen.Add(key)) { foreach (var l in lines) l.Finish(); return; }
            ChainFrom(lines, 0);
        }

        static void ChainFrom(IList<Typewriter> lines, int i)
        {
            if (i >= lines.Count) return;
            var l = lines[i];
            l.Play(() =>
            {
                if (i + 1 >= lines.Count) return;
                if (lines[i + 1].Finished) { ChainFrom(lines, i + 1); return; }
                l.bubble.schedule.Execute(() => ChainFrom(lines, i + 1)).StartingIn((long)(Between * 1000));
            });
        }
    }
}
