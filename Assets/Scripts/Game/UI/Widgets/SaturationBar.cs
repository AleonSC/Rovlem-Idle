using System;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The saturation bar under a <see cref="ColorWheel"/>: one cell per ring (grey .. <see cref="ThemeColors.Rings"/>)
    /// in the current hue. Press or drag along it to pick; <see cref="Picked"/> fires per new cell. It remembers the
    /// last hue, so going to grey and back keeps it. Cell colours are data (ThemeColors.WheelColor); the look is USS.
    /// </summary>
    public sealed class SaturationBar : VisualElement
    {
        /// <summary>Called with each new cell the pointer picks.</summary>
        public Action<ThemePick> Picked;
        readonly VisualElement[] cells = new VisualElement[ThemeColors.Rings + 1];
        bool hasPick;
        int ring = -1, hue = -1, pointer = -1;

        public SaturationBar(params string[] classes)
        {
            AddToClassList("sat-bar");
            foreach (var c in classes) AddToClassList(c);
            for (int i = 0; i < cells.Length; i++)
            {
                cells[i] = Ui.Div("sat-cell");
                cells[i].pickingMode = PickingMode.Ignore;
                Add(cells[i]);
            }
            AddToClassList("clickable");
            SetHue(0);
            RegisterCallback<PointerDownEvent>(e =>
            {
                pointer = e.pointerId;
                this.CapturePointer(e.pointerId);
                PickAt(e.localPosition.x);
                e.StopPropagation();
            });
            RegisterCallback<PointerMoveEvent>(e =>
            {
                if (e.pointerId != pointer || !this.HasPointerCapture(e.pointerId)) return;
                PickAt(e.localPosition.x);
                e.StopPropagation();
            });
            RegisterCallback<PointerUpEvent>(e => { if (e.pointerId == pointer) { this.ReleasePointer(pointer); pointer = -1; } });
            RegisterCallback<PointerCaptureOutEvent>(e => pointer = -1);
        }

        /// <summary>Show a pick (or none). Grey keeps the last hue. Changes only what differs.</summary>
        public void Show(bool has, ThemePick p)
        {
            if (has && p.Ring > 0) SetHue(p.Hue);
            int r = has ? p.Ring : -1;
            if (has == hasPick && r == ring) return;
            hasPick = has;
            ring = r;
            for (int i = 0; i < cells.Length; i++) cells[i].EnableInClassList("selected", i == ring);
        }

        void SetHue(int h)
        {
            if (h == hue) return;
            hue = h;
            for (int i = 0; i < cells.Length; i++)
            {
                float r, g, b;
                ThemeColors.WheelColor(new ThemePick(hue, i), out r, out g, out b);
                cells[i].style.backgroundColor = new Color(r, g, b); // the cell's colour is data, not look
            }
        }

        void PickAt(float x)
        {
            float w = contentRect.width;
            if (w < 4) return;
            int r = Mathf.Clamp((int)(x / w * cells.Length), 0, ThemeColors.Rings);
            if (hasPick && r == ring) return;
            var p = new ThemePick(hue, r);
            Show(true, p);
            if (Picked != null) Picked(p);
        }
    }
}
