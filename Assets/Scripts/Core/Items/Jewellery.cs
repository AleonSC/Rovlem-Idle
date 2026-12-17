using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>What a piece of skilling jewellery boosts: a band (ring slot) speeds its skills up, a pendant (amulet
    /// slot) adds XP.</summary>
    public enum JewelKind
    {
        /// <summary>Ring slot: actions in its skills are Value faster (0.05 = 5% more per hour).</summary>
        Speed,
        /// <summary>Amulet slot: Value more XP in its skills.</summary>
        Xp,
        /// <summary>Ring slot: Value less burn chance in its skills (the Smoke Ring, <see cref="Burning.RingId"/>).</summary>
        Burn,
    }

    /// <summary>A piece of skilling jewellery: the skills it helps (set by its gem), what it does, and how much (set by
    /// its metal).</summary>
    public sealed class JewelDef
    {
        public string[] Skills;
        public JewelKind Kind;
        public double Value;
    }

    /// <summary>
    /// Skilling jewellery: Crafting makes a silver or gold band (ring) and pendant (amulet) for each gem
    /// (<see cref="ContentDb.JewelGems"/>). The gem picks the skills it helps, the metal how much. Unlike outfits and
    /// gloves it goes in any gear set, and only helps while you train one of its skills. It has no combat bonus, so it
    /// shares the ring and amulet slots with combat jewellery: you choose one or the other per gear set.
    /// </summary>
    public static class Jewellery
    {
        /// <summary>The slot each kind is worn in.</summary>
        public static EquipSlot SlotOf(JewelKind kind) { return kind == JewelKind.Xp ? EquipSlot.Amulet : EquipSlot.Ring; }

        /// <summary>The worn piece of this kind, if it helps this skill; else null.</summary>
        public static JewelDef Worn(GameContent c, GameState s, string skillId, JewelKind kind)
        {
            var it = c.Item(Outfits.InUse(c, s, skillId, SlotOf(kind)));
            var j = it != null ? it.Jewel : null;
            return j != null && j.Kind == kind && Helps(j, skillId) ? j : null;
        }

        /// <summary>The worn bonus of this kind for this skill, or 0.</summary>
        public static double Bonus(GameContent c, GameState s, string skillId, JewelKind kind)
        {
            var j = Worn(c, s, skillId, kind);
            return j != null ? j.Value : 0;
        }

        public static bool Helps(JewelDef j, string skillId) { return j != null && System.Array.IndexOf(j.Skills, skillId) >= 0; }

        /// <summary>"+5% speed in Woodcutting and Fletching", "-25% burn chance in Cooking".</summary>
        public static string Describe(GameContent c, JewelDef j)
        {
            var names = new List<string>();
            foreach (var id in j.Skills)
            {
                var sk = c.Skill(id);
                names.Add(sk != null ? sk.Name : id);
            }
            string list = names.Count <= 1 ? string.Join("", names.ToArray())
                : string.Join(", ", names.GetRange(0, names.Count - 1).ToArray()) + " and " + names[names.Count - 1];
            if (j.Kind == JewelKind.Burn) return "-" + Util.Format.Percent(j.Value) + " burn chance in " + list;
            return "+" + Util.Format.Percent(j.Value) + (j.Kind == JewelKind.Speed ? " speed" : " XP") + " in " + list;
        }
    }
}
