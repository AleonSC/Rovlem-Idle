using System;
using System.Collections.Generic;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Puts the equipped cosmetics on the app root as USS classes (the cosmetic id is the class), so
    /// The USS (Styles/cosmetics.uss, theme-colors.uss) does all the restyling. The player's own colours are classes too, one per picked wheel cell
    /// (<see cref="ThemeColors.ClassFor"/>, Styles/theme-colors.uss). Change-only: classes are swapped only when an
    /// equip or a colour changes. With no profile loaded (profile screen) everything shows its default look.
    /// </summary>
    public sealed class Skin
    {
        static readonly CosmeticSlot[] slots = (CosmeticSlot[])Enum.GetValues(typeof(CosmeticSlot));
        readonly VisualElement root;
        readonly Dictionary<CosmeticSlot, string> applied = new Dictionary<CosmeticSlot, string>();
        // Per part (index in ThemeColors.Parts): the class on the root and the pick it was built from, so the
        // class string is only built when the pick changes, not every frame.
        readonly string[] appliedColors = new string[ThemeColors.Parts.Length];
        readonly bool[] hasPick = new bool[ThemeColors.Parts.Length];
        readonly ThemePick[] lastPick = new ThemePick[ThemeColors.Parts.Length];

        public Skin(VisualElement root) { this.root = root; }

        public void Apply(Game game)
        {
            foreach (var slot in slots)
            {
                if (CosmeticDef.IsLook(slot)) continue; // outfits and weapons dress the character (PlayerLook)
                var def = game != null ? game.EquippedCosmetic(slot) : null;
                string id = def != null ? def.Id : null;
                string old;
                applied.TryGetValue(slot, out old);
                if (old == id) continue;
                if (old != null) root.RemoveFromClassList(old);
                if (id != null) root.AddToClassList(id);
                applied[slot] = id;
            }
            for (int i = 0; i < ThemeColors.Parts.Length; i++)
            {
                var part = ThemeColors.Parts[i];
                ThemePick pick = default(ThemePick);
                bool has = game != null && game.ThemeColor(part, out pick);
                if (has == hasPick[i] && (!has || pick.Equals(lastPick[i]))) continue;
                hasPick[i] = has;
                lastPick[i] = pick;
                string cls = has ? ThemeColors.ClassFor(part, pick) : null;
                string old = appliedColors[i];
                if (old == cls) continue;
                if (old != null) root.RemoveFromClassList(old);
                if (cls != null) root.AddToClassList(cls);
                appliedColors[i] = cls;
            }
        }
    }
}
