namespace Lemrov
{
    /// <summary>Three pieces of armour (helmet, body, legs) that do something together (<see cref="EquipStats.Set"/>): a Hunter's
    /// sets (ContentDb.HunterSets). The bonus is a <see cref="GearEffect"/>, and counts while you wear all three and fight with the
    /// style they're made for, as their accuracy and max hit do. (A skill's or style's saved gear is a <see cref="GearSets"/>.)</summary>
    public sealed class ArmourSet
    {
        public string Id, Name;
        /// <summary>Its helmet, body and legs, in the order of <see cref="ArmourTiers.Slots"/>.</summary>
        public string[] Pieces;
        public GearEffect Effect;
        public double EffectValue;

        /// <summary>How many of its pieces you wear.</summary>
        public int Worn(GameState s)
        {
            int n = 0;
            for (int i = 0; i < Pieces.Length; i++) if (Gear.Worn(s, ArmourTiers.Slots[i]) == Pieces[i]) n++;
            return n;
        }

        /// <summary>The set you wear all of, or null.</summary>
        public static ArmourSet Full(GameContent c, GameState s)
        {
            var body = c.Item(Gear.Worn(s, EquipSlot.Body));
            var set = body != null && body.Equip != null ? body.Equip.Set : null;
            return set != null && set.Worn(s) == set.Pieces.Length ? set : null;
        }

        /// <summary>The style it is made for.</summary>
        public string Style(GameContent c) { return c.Item(Pieces[0]).Equip.SkillId; }

        /// <summary>"Full Bearhide set: You take 8% less damage".</summary>
        public string Describe() { return "Full " + Name + " set: " + GearEffects.Describe(Effect, EffectValue); }

        /// <summary><see cref="Describe()"/> and how much of it you wear: "... (2 of 3 worn)".</summary>
        public string Describe(GameState s) { return Describe() + " (" + Worn(s) + " of " + Pieces.Length + " worn)"; }
    }
}
