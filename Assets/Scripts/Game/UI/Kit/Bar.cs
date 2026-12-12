using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Rovlem.Util;

namespace Rovlem.Unity.UI
{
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
        VisualElement trail;
        bool eased;
        double last = -1;

        public Bar(params string[] classes)
        {
            AddToClassList("bar");
            foreach (var c in classes) AddToClassList(c);
            fill = new VisualElement();
            fill.AddToClassList("bar-fill");
            Add(fill);
        }

        /// <summary>
        /// For bars that show an amount (xp, hp), never an action's progress: the fill glides to each new value
        /// ("bar-eased" in controls.uss). <paramref name="trail"/>: a pale strip of what was just lost lingers
        /// behind the fill and drains after it (hp). The first value and big drops (a level wrapping to 0, a
        /// respawn) snap instead of sliding back.
        /// </summary>
        public Bar Ease(bool trail = false)
        {
            eased = true;
            AddToClassList("bar-eased");
            if (trail && this.trail == null)
            {
                this.trail = new VisualElement();
                this.trail.AddToClassList("bar-trail");
                this.trail.pickingMode = PickingMode.Ignore;
                Insert(IndexOf(fill), this.trail);
            }
            return this;
        }

        public void Set(double p)
        {
            if (double.IsNaN(p)) p = 0;
            p = Math.Max(0, Math.Min(1, p));
            if (Math.Abs(p - last) < 0.0005) return;
            if (eased && (last < 0 || p < last - 0.5))
            {
                // Snap: no transition this frame, then glide again.
                AddToClassList("bar-snap");
                UiRoot.After(0.05f, () => RemoveFromClassList("bar-snap"));
            }
            last = p;
            var w = Length.Percent((float)(p * 100));
            fill.style.width = w;
            if (trail != null) trail.style.width = w;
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
}
