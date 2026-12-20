using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>A skill's held tool (Cartography's spyglass): what it does while worn and what it costs in the shop.</summary>
    public sealed class HeldToolDef
    {
        public string SkillId;
        /// <summary>"bronze" ... "starsteel": the bars it costs and the work scene's art.</summary>
        public string Material;
        /// <summary>Skill speed while worn: 0.30 = +30%. Only the worn one counts, so each tier holds the whole bonus.</summary>
        public double Speed;
        /// <summary>Cartography: share of the surveys a tile needs that it takes off (0.09 = 9% fewer).</summary>
        public double SurveyCut;
        /// <summary>Coins in the shop (<see cref="Game.BuyHeldTool"/>).</summary>
        public long Cost;
        /// <summary>Bars of <see cref="Material"/> it costs besides the coins.</summary>
        public int Bars;
    }

    /// <summary>
    /// Held tools: bought in a skill's shop page (Gear column) as items, one per metal tier, and worn in the weapon slot
    /// of that skill's gear set only (<see cref="Outfits.WrongSet"/>). Unlike the shop's tool upgrades they don't stack:
    /// the worn one gives its speed (<see cref="SkillBoosts.Of"/>) and, for Cartography, fewer surveys a tile
    /// (<see cref="Cartography.SurveysNeeded"/>). Only Cartography has them (its Spyglass), in place of tool upgrades.
    /// </summary>
    public static class HeldTools
    {
        public const EquipSlot Slot = EquipSlot.Weapon;

        /// <summary>A skill's held tools, in tier order (empty for most skills).</summary>
        public static List<ItemDef> For(GameContent c, string skillId)
        {
            var list = new List<ItemDef>();
            foreach (var it in c.ItemList) if (it.HeldTool != null && it.HeldTool.SkillId == skillId) list.Add(it);
            return list;
        }

        /// <summary>The held tool this skill's work uses now (what you wear in its weapon slot), or null.</summary>
        public static ItemDef WornItem(GameContent c, GameState s, string skillId)
        {
            var it = c.Item(Outfits.InUse(c, s, skillId, Slot));
            return it != null && it.HeldTool != null && it.HeldTool.SkillId == skillId ? it : null;
        }

        /// <summary>The worn held tool's rules for this skill, or null.</summary>
        public static HeldToolDef Worn(GameContent c, GameState s, string skillId)
        {
            var it = WornItem(c, s, skillId);
            return it != null ? it.HeldTool : null;
        }

        /// <summary>"+30% Cartography speed · tiles need 9% fewer surveys".</summary>
        public static string Describe(GameContent c, HeldToolDef t)
        {
            var sk = c.Skill(t.SkillId);
            string s = "+" + Util.Format.Percent(t.Speed) + " " + (sk != null ? sk.Name : t.SkillId) + " speed";
            if (t.SurveyCut > 0) s += "  ·  tiles need " + Util.Format.Percent(t.SurveyCut) + " fewer surveys";
            return s;
        }
    }
}
