using System;
using System.Collections.Generic;

namespace Lemrov
{
    // Validate(): the house (Home.cs). Furniture is built by Construction; every room but the Hall has a door; every
    // monster drops its own ribbon.
    public sealed partial class GameContent
    {
        void ValidateHome(Action<bool, string> need)
        {
            var built = new HashSet<string>();
            var construction = Skill(Home.SkillId);
            need(construction != null, "Construction builds the furniture");
            if (construction != null) foreach (var n in construction.Nodes) foreach (var o in n.Outputs) built.Add(o.ItemId);
            foreach (var it in ItemList)
            {
                var f = it.Furniture;
                if (f != null)
                {
                    need(it.Category == ItemCategory.Misc && it.Equip == null && it.Heal == 0 && !it.Unique, it.Id + ": furniture is a plain Misc item");
                    need(built.Contains(it.Id), it.Id + ": furniture is built by a Construction recipe");
                    need(f.Width >= 1 && f.Width <= Home.Columns, it.Id + ": furniture Width must be 1.." + Home.Columns);
                    need(f.Pegs == 0 || f.Kind == FurnitureKind.Wall, it.Id + ": a Display (pegs) hangs on the wall");
                    need((f.Opens != null) == (f.Kind == FurnitureKind.Door), it.Id + ": a Door opens a room, and only a Door does");
                    if (f.Opens != null)
                    {
                        var r = Home.Room(f.Opens);
                        need(r != null && r.Door == it.Id, it.Id + ": a door opens the room that names it (Home.Rooms)");
                    }
                }
                if (it.RibbonOf != null)
                {
                    var m = Monster(it.RibbonOf);
                    need(m != null && it.Id == Home.RibbonId(it.RibbonOf), it.Id + ": a ribbon is ribbon_<monster id>");
                    need(it.Unique && it.Category == ItemCategory.Misc && f == null, it.Id + ": a ribbon is a Unique Misc item");
                    bool drops = false;
                    if (m != null) foreach (var d in m.Drops) if (d.ItemId == it.Id && d.OneOf == null) drops = true;
                    need(drops, it.Id + ": its monster drops it");
                }
            }
            foreach (var r in Home.Rooms)
                if (r.Door != null)
                {
                    var door = Item(r.Door);
                    need(door != null && door.Furniture != null && door.Furniture.Opens == r.Id, r.Id + ": its door " + r.Door + " is a Door that opens it");
                }
            bool anyDisplay = false;
            foreach (var it in ItemList) if (it.Furniture != null && it.Furniture.Pegs > 0) anyDisplay = true;
            need(anyDisplay, "a Display holds the ribbons");
            foreach (var m in MonsterList)
            {
                var rib = Item(Home.RibbonId(m.Id));
                need(rib != null && rib.RibbonOf == m.Id, m.Id + ": every monster has a ribbon (ContentDb.Ribbons)");
            }
        }
    }
}
