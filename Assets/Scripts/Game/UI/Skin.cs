using System;
using System.Collections.Generic;
using UnityEngine.UIElements;

namespace Rovlem.Unity.UI
{
    /// <summary>
    /// Puts the equipped cosmetics on the app root as USS classes (the cosmetic id is the class), so
    /// Rovlem.uss does all the restyling. Change-only: classes are swapped only when an equip changes.
    /// With no profile loaded (profile screen) every slot shows its default look.
    /// </summary>
    public sealed class Skin
    {
        static readonly CosmeticSlot[] slots = (CosmeticSlot[])Enum.GetValues(typeof(CosmeticSlot));
        readonly VisualElement root;
        readonly Dictionary<CosmeticSlot, string> applied = new Dictionary<CosmeticSlot, string>();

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
        }
    }
}
