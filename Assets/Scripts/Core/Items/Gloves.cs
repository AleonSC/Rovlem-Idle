using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>What a pair of skill gloves does while worn (<see cref="GloveDef.Perk"/>). One per skill, each different.</summary>
    public enum GlovePerk
    {
        /// <summary>Woodcutting: each chop may also turn up a bird nest (chance = Value).</summary>
        Nest,
        /// <summary>Mining: each action may also turn up a sapphire (chance = Value).</summary>
        Gem,
        /// <summary>Fishing: a catch may come out already cooked (chance = Value).</summary>
        Cooked,
        /// <summary>Foraging: picks never turn up junk.</summary>
        NoJunk,
        /// <summary>Divination: the surge gives Value more on top of its own (0.25 = a quarter more energy).</summary>
        Surging,
        /// <summary>Hunter: what a beast only gives now and then comes 1 + Value times as often.</summary>
        Keen,
        /// <summary>Thieving: the chance of getting caught is cut by Value (0.5 = half as often).</summary>
        Slippery,
        /// <summary>Sailing: actions are Value faster (0.15 = 15% more per hour).</summary>
        Swift,
        /// <summary>Smithing: Value more chance to keep a recipe's materials.</summary>
        Keep,
        /// <summary>Cooking: Value more extra resource chance (Game.ExtraChance).</summary>
        Double,
        /// <summary>Crafting: proficiency XP is multiplied by 1 + Value.</summary>
        Proficiency,
        /// <summary>Fletching: clicks push the action 1 + Value times as far.</summary>
        Nimble,
        /// <summary>Inscription: each action also pays coins worth Value of what it made.</summary>
        Stipend,
        /// <summary>Farming: a harvested plot starts again Value of the way grown (0.25 = a quarter grown).</summary>
        Regrow,
        /// <summary>Husbandry: animals' needs fall Value slower (0.25 = a quarter slower).</summary>
        Calm,
        /// <summary>Cartography: a survey may count twice towards charting its tile (chance = Value).</summary>
        Pathfinder,
        /// <summary>Devotion: a burn may spare its offering (chance = Value).</summary>
        Devout,
        /// <summary>Herblore: a brew may give back its bought vial (chance = Value).</summary>
        Spare,
        /// <summary>Construction: ribbons hung at home give 1 + Value times their bonus.</summary>
        Proud,
        /// <summary>Arcana: each well cast fills its store Value more (0.25 = a quarter more).</summary>
        Wellspring,
    }

    /// <summary>A pair of skill gloves: the skill it is for, its perk, and its shop price.</summary>
    public sealed class GloveDef
    {
        public string SkillId;
        public GlovePerk Perk;
        public double Value;
        /// <summary>Coins in the shop (<see cref="Game.BuyGloves"/>); sold once you reach <see cref="Gloves.Level"/>.</summary>
        public long Cost;
    }

    /// <summary>
    /// Skill gloves: one pair per gathering and processing skill, sold in that skill's shop page once the skill reaches
    /// level 99. They go in the gloves slot of that skill's gear set only (like outfits, <see cref="Outfits.WrongSet"/>),
    /// and buying a pair puts it there. While worn each pair gives its skill a perk no other pair has.
    /// </summary>
    public static class Gloves
    {
        public const int Level = 99;

        /// <summary>The gloves sold for a skill, or null.</summary>
        public static ItemDef For(GameContent c, string skillId)
        {
            foreach (var it in c.ItemList) if (it.Glove != null && it.Glove.SkillId == skillId) return it;
            return null;
        }

        /// <summary>The perk of the gloves worn now, if they are for this skill; else null.</summary>
        public static GloveDef Worn(GameContent c, GameState s, string skillId)
        {
            var it = c.Item(Outfits.InUse(c, s, skillId, EquipSlot.Gloves));
            return it != null && it.Glove != null && it.Glove.SkillId == skillId ? it.Glove : null;
        }

        /// <summary>The worn gloves' value for this skill and perk, or 0.</summary>
        public static double Value(GameContent c, GameState s, string skillId, GlovePerk perk)
        {
            var g = Worn(c, s, skillId);
            return g != null && g.Perk == perk ? g.Value : 0;
        }

        /// <summary>Whether the worn gloves give this skill that perk.</summary>
        public static bool Has(GameContent c, GameState s, string skillId, GlovePerk perk)
        {
            var g = Worn(c, s, skillId);
            return g != null && g.Perk == perk;
        }

        /// <summary>The cooked item a Cooking recipe makes from one raw item, or null.</summary>
        public static string CookedOf(GameContent c, string rawId)
        {
            var cooking = c.Skill("cooking");
            if (cooking == null || rawId == null) return null;
            // raw -> cooked for every one-to-one recipe, worked out once (again if Cooking gains a node); the first
            // recipe for a raw item wins, as a scan in node order would find it.
            if (c.CookedByRawFor != cooking.Nodes.Count)
            {
                var map = new Dictionary<string, string>();
                foreach (var n in cooking.Nodes)
                    if (n.Inputs.Count == 1 && n.Inputs[0].Count == 1 && n.Outputs.Count > 0 && n.Outputs[0].Chance >= 1
                        && n.Inputs[0].ItemId != null && !map.ContainsKey(n.Inputs[0].ItemId))
                        map[n.Inputs[0].ItemId] = n.Outputs[0].ItemId;
                c.CookedByRaw = map;
                c.CookedByRawFor = cooking.Nodes.Count;
            }
            string cooked;
            return c.CookedByRaw.TryGetValue(rawId, out cooked) ? cooked : null;
        }

        /// <summary>A node's outputs with every raw fish swapped for its cooked fish (Cooked perk).</summary>
        public static List<Drop> Cook(GameContent c, IList<Drop> drops)
        {
            var list = new List<Drop>(drops.Count);
            foreach (var d in drops)
            {
                string cooked = d.OneOf != null ? null : CookedOf(c, d.ItemId);
                if (cooked == null) { list.Add(d); continue; }
                var c2 = new Drop(cooked, d.Min, d.Max, d.Chance);
                c2.Cargo = d.Cargo;
                list.Add(c2);
            }
            return list;
        }

        /// <summary>A node's outputs with every chance drop under <paramref name="below"/> 1 + <paramref name="more"/> times as likely
        /// (Keen perk: all of them; a Star Philter: the rare ones).</summary>
        public static List<Drop> Likelier(IList<Drop> drops, double more, double below = 1)
        {
            var list = new List<Drop>(drops);
            for (int i = 0; i < list.Count; i++)
            {
                if (list[i].Chance >= below) continue;
                var d = list[i];
                d.Chance = System.Math.Min(1, d.Chance * (1 + more));
                list[i] = d;
            }
            return list;
        }

        /// <summary>The perk in words: "5% chance of a bird nest with each log".</summary>
        public static string Describe(GloveDef g)
        {
            string p = Util.Format.Percent(g.Value);
            switch (g.Perk)
            {
                case GlovePerk.Nest: return p + " chance of a bird nest with each action";
                case GlovePerk.Gem: return p + " chance of a sapphire with each action";
                case GlovePerk.Cooked: return p + " chance your catch comes out already cooked";
                case GlovePerk.NoJunk: return "Picks never turn up junk";
                case GlovePerk.Keen: return "Anything a beast only sometimes gives comes " + p + " more often";
                case GlovePerk.Surging: return "The surging energy gives another +" + p;
                case GlovePerk.Slippery: return "Caught " + p + " less often, so fewer stuns";
                case GlovePerk.Swift: return "Actions " + p + " faster";
                case GlovePerk.Keep: return "+" + p + " chance to keep your materials";
                case GlovePerk.Double: return "+" + p + " extra resource chance";
                case GlovePerk.Proficiency: return "+" + p + " proficiency XP";
                case GlovePerk.Nimble: return "Clicks push the action " + Util.Format.Percent(1 + g.Value) + " as far";
                case GlovePerk.Stipend: return "Each action also pays coins worth " + p + " of what you made";
                case GlovePerk.Regrow: return "Plots start " + p + " grown when planted";
                case GlovePerk.Calm: return "Animals' needs fall " + p + " slower";
                case GlovePerk.Pathfinder: return p + " chance a survey counts twice towards charting";
                case GlovePerk.Devout: return p + " chance a burn spares its offering";
                case GlovePerk.Spare: return p + " chance a brew gives back its vial";
                case GlovePerk.Proud: return "Ribbons hung at home give " + p + " more damage";
                case GlovePerk.Wellspring: return "Each well cast fills its store " + p + " more";
            }
            return g.Perk.ToString();
        }
    }
}
