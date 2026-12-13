using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// What counts as clickable, for the click sound and hover tick (<see cref="UiRoot"/>) and the cursor's hover
    /// sprite (<see cref="CursorSkin"/>): Buttons, elements wired with <see cref="Ui.OnClick"/> (class "clickable"),
    /// and a few control classes. One check per element, so finding the nearest one walks the ancestors once.
    /// </summary>
    public static class Clickables
    {
        /// <summary>Controls that aren't Buttons but click like one (click sound).</summary>
        static readonly string[] Controls = { "chip", "switch", "set-row", "set-mute", "volume-seg" };

        /// <summary>Clicked through their own ClickEvent handlers (not Ui.OnClick), so not marked "clickable": the
        /// cursor's hover sprite shows over these too.</summary>
        static readonly string[] CursorExtras =
        {
            "style-tile", "stance-chip", "nav-item", "node-card", "item-tile", "log-tile", "combat-monster", "action-box", "top-icon",
            "legend-chip", "loot-head", "mastery-tree-btn", "wiki-name", "wiki-result", "wiki-link", "work-scene", "carousel-chevron",
            "stats-fold-head",
        };

        /// <summary>A Button or a control class (the click sound plays for these).</summary>
        public static bool IsControl(VisualElement ve)
        {
            if (ve is Button) return true;
            foreach (var c in Controls) if (ve.ClassListContains(c)) return true;
            return false;
        }

        /// <summary>A control or anything wired with <see cref="Ui.OnClick"/> (the hover tick plays for these).</summary>
        public static bool IsHoverable(VisualElement ve) { return ve.ClassListContains("clickable") || IsControl(ve); }

        /// <summary>Shows the cursor's hover sprite: hoverable, or one of the scene/card classes clicked by their own
        /// handlers; never when disabled (e.g. an unaffordable Buy).</summary>
        public static bool ShowsHoverCursor(VisualElement ve)
        {
            if (!ve.enabledInHierarchy) return false;
            if (IsHoverable(ve)) return true;
            foreach (var c in CursorExtras) if (ve.ClassListContains(c)) return true;
            return false;
        }

        /// <summary>The nearest control at or above <paramref name="ve"/>, or null.</summary>
        public static VisualElement Control(VisualElement ve)
        {
            for (; ve != null; ve = ve.parent) if (IsControl(ve)) return ve;
            return null;
        }

        /// <summary>The nearest hoverable element at or above <paramref name="ve"/>, or null.</summary>
        public static VisualElement Hoverable(VisualElement ve)
        {
            for (; ve != null; ve = ve.parent) if (IsHoverable(ve)) return ve;
            return null;
        }
    }
}
