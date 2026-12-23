using UnityEngine;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The workshop cat on Crafting's backdrop (<see cref="RoomCat"/>; Art/Workshop, Tools/ArtGen art/workshop_cat.py): it naps
    /// on the floor by the barrel with z's drifting up, wakes, stretches, wanders off sniffing the bench leg and the rug,
    /// springs onto the bench, sniffs about, leaps to the window sill and sits watching outside, naps there a while, then goes
    /// back the way it came, sits looking at you and curls up again.
    /// </summary>
    public sealed class CraftingCat : RoomCat
    {
        // Where it goes (workshop.py: FLOOR 128, the bench top 88, the sill 72; living_crafting.py keeps to them).
        static readonly Vector2 Nap = new Vector2(338, 128), BenchLeg = new Vector2(300, 128), Rug = new Vector2(250, 128),
            Below = new Vector2(230, 128), Bench = new Vector2(206, 88), BenchEnd = new Vector2(160, 88), Sill = new Vector2(92, 72);

        static readonly Step[] Routine = new Round()
            .Loop("sleep", 40f, 4f, Nap, -1)
            .Once("curl", 0.9f, Nap, true) // wakes
            .Loop("sit", 2f, 8f, Nap)
            .Once("rise", 0.6f, Nap)
            .Once("stretch", 2.6f, Nap)
            .Loop("stand", 0.75f, 8f, Nap)
            .Walk(Nap, BenchLeg)
            .Once("sniff", 2.4f, BenchLeg)
            .Walk(BenchLeg, Rug)
            .Once("sniff", 2.4f, Rug)
            .Walk(Rug, Below)
            .Jump("up", 0.6f, Below, Bench, 15f)
            .Once("sniff", 2.4f, Bench)
            .Walk(Bench, BenchEnd)
            .Loop("stand", 1.5f, 8f, BenchEnd)
            .Jump("up", 0.65f, BenchEnd, Sill, 14f)
            .Loop("stand", 0.75f, 8f, Sill)
            .Loop("look", 15f, 8f, Sill)
            .Once("rise", 0.5f, Sill, true) // sits
            .Loop("sit", 2f, 8f, Sill)
            .Once("curl", 1.1f, Sill)
            .Loop("sleep", 28f, 4f, Sill)
            .Once("curl", 0.9f, Sill, true)
            .Loop("sit", 1f, 8f, Sill)
            .Once("rise", 0.6f, Sill)
            .Once("stretch", 2.6f, Sill)
            .Loop("front", 1f, 8f, Sill) // turns round
            .Jump("down", 0.6f, Sill, BenchEnd, 13f)
            .Walk(BenchEnd, Bench)
            .Jump("down", 0.6f, Bench, Below, 14f)
            .Walk(Below, Nap)
            .Loop("front", 5f, 8f, Nap) // sits looking at you
            .Loop("sit", 1f, 8f, Nap, -1)
            .Once("curl", 1.1f, Nap)
            .Done();

        public CraftingCat() : base("Workshop", "craft-cat", Routine) { }
    }
}
