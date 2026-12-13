using System;
using System.Collections.Generic;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Puts the equipped cosmetics on the app root as USS classes (the cosmetic id is the class), so
    /// Lemrov.uss does all the restyling. The player's own colours are classes too, one per picked wheel cell
    /// (<see cref="ThemeColors.ClassFor"/>, Styles/theme-colors.uss). Change-only: classes are swapped only when an
    /// equip or a colour changes. With no profile loaded (profile screen) everything shows its default look.
    /// </summary>
    public sealed class Skin
    {
        static readonly CosmeticSlot[] slots = (CosmeticSlot[])Enum.GetValues(typeof(CosmeticSlot));
        readonly VisualElement root;
        readonly Dictionary<CosmeticSlot, string> applied = new Dictionary<CosmeticSlot, string>();
        readonly Dictionary<ThemePart, string> appliedColors = new Dictionary<ThemePart, string>();

        public Skin(VisualElement root) { this.root = root; }

        public void Apply(Game game)
        {
            foreach (var slot in slots)
            {
                var def = game != null ? game.EquippedCosmetic(slot) : null;
                string id = def != null ? def.Id : null;
                string old;
                applied.TryGetValue(slot, out old);
                if (old == id) continue;
                if (old != null) root.RemoveFromClassList(old);
                if (id != null) root.AddToClassList(id);
                applied[slot] = id;
            }
            foreach (var part in ThemeColors.Parts)
            {
                ThemePick pick;
                string cls = game != null && game.ThemeColor(part, out pick) ? ThemeColors.ClassFor(part, pick) : null;
                string old;
                appliedColors.TryGetValue(part, out old);
                if (old == cls) continue;
                if (old != null) root.RemoveFromClassList(old);
                if (cls != null) root.AddToClassList(cls);
                appliedColors[part] = cls;
            }
        }
    }
}
