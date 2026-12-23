using UnityEngine;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The ginger barn cat over Husbandry's living light barn (<see cref="RoomCat"/>; Art/Barn, Tools/ArtGen
    /// art/living_barn_cat.py): it dozes on the right loft, stretches, walks to its edge, leaps to the shelf over the door,
    /// crosses it and drops to the left loft by its bowl. There it looks round, eats, looks round again and washes a paw, then
    /// goes back the same way and lies down. SkillPanel.Living shows it with the loop; the still barn has its own (barn.py).
    /// </summary>
    public sealed class BarnCat : RoomCat
    {
        // Where it goes (living_barn.py Wide: the lofts at 62 and 56, the shelf at 40, the bowl at 90..99).
        static readonly Vector2 Bed = new Vector2(381, 62), Edge = new Vector2(340, 62), ShelfRight = new Vector2(243, 40),
            ShelfLeft = new Vector2(190, 40), Loft = new Vector2(114, 56), Bowl = new Vector2(107, 56);

        static readonly Step[] Routine = new Round()
            .Loop("doze", 24f, 6f, Bed, -1)
            .Once("wake", 1.4f, Bed)
            .Once("stretch", 2.6f, Bed)
            .Walk(Bed, Edge)
            .Jump("up", 0.8f, Edge, ShelfRight, 14f)
            .Walk(ShelfRight, ShelfLeft)
            .Jump("down", 0.8f, ShelfLeft, Loft, 14f)
            .Walk(Loft, Bowl)
            .Once("sit", 0.6f, Bowl)
            .Loop("look", 4f, 6f, Bowl)
            .Once("dip", 0.4f, Bowl)
            .Loop("eat", 8f, 8f, Bowl)
            .Once("dip", 0.4f, Bowl, true)
            .Loop("look", 4f, 6f, Bowl)
            .Once("raise", 0.4f, Bowl)
            .Loop("lick", 6f, 8f, Bowl)
            .Once("raise", 0.4f, Bowl, true)
            .Once("sit", 0.6f, Bowl, true) // gets up
            .Walk(Bowl, Loft)
            .Jump("up", 0.8f, Loft, ShelfLeft, 14f)
            .Walk(ShelfLeft, ShelfRight)
            .Jump("down", 0.8f, ShelfRight, Edge, 14f)
            .Walk(Edge, Bed)
            .Once("wake", 1.4f, Bed, true, -1) // lies down
            .Done();

        public BarnCat() : base("Barn", "barn-cat", Routine) { }
    }
}
