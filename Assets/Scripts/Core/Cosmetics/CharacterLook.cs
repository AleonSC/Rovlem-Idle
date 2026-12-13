using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>A part of the player's character the customizer recolours (Appearance → Character).</summary>
    public enum LookPart
    {
        Skin,
        Tunic,
        Helm,
        Trousers,
    }

    /// <summary>One colour a <see cref="LookPart"/> can take. Hex is "#rrggbb".</summary>
    public sealed class LookOption
    {
        public readonly string Id, Name, Hex;
        public LookOption(string id, string name, string hex) { Id = id; Name = name; Hex = hex; }
    }

    /// <summary>A named set of clothing colours picked in one click (Appearance → Outfits). Skin is never part of one.</summary>
    public sealed class Outfit
    {
        public readonly string Id, Name, Tunic, Helm, Trousers;
        public Outfit(string id, string name, string tunic, string helm, string trousers)
        { Id = id; Name = name; Tunic = tunic; Helm = helm; Trousers = trousers; }

        /// <summary>The option id this outfit wears on a part, or null for parts it leaves alone (Skin).</summary>
        public string Of(LookPart part)
        {
            switch (part)
            {
                case LookPart.Tunic: return Tunic;
                case LookPart.Helm: return Helm;
                case LookPart.Trousers: return Trousers;
                default: return null;
            }
        }
    }

    /// <summary>
    /// The character customizer's choices. Free and purely visual. The first option of each part is the
    /// default and matches the colours the art is drawn in (Tools/ArtGen anim.py LOOKS["player"]); the UI
    /// recolours the player's sprites from those (Game/UI/Fx/PlayerLook.cs). Ids are saved, so never rename one.
    /// </summary>
    public static class CharacterLooks
    {
        public static readonly LookPart[] Parts = { LookPart.Skin, LookPart.Tunic, LookPart.Helm, LookPart.Trousers };

        static readonly LookOption[] skin =
        {
            new LookOption("fair", "Fair", "#e0b48e"),
            new LookOption("porcelain", "Porcelain", "#f3d4bb"),
            new LookOption("sand", "Sand", "#d9a878"),
            new LookOption("tan", "Tan", "#c48e64"),
            new LookOption("olive", "Olive", "#b08a5a"),
            new LookOption("bronze", "Bronze", "#a8704a"),
            new LookOption("umber", "Umber", "#7d4f33"),
            new LookOption("ebony", "Ebony", "#5a3a26"),
        };
        static readonly LookOption[] tunic =
        {
            new LookOption("crimson", "Crimson", "#7a2f2a"),
            new LookOption("forest", "Forest", "#3f6b3a"),
            new LookOption("navy", "Navy", "#34507a"),
            new LookOption("sky", "Sky", "#4f86b0"),
            new LookOption("teal", "Teal", "#2f6f6a"),
            new LookOption("plum", "Plum", "#6a3f7a"),
            new LookOption("rose", "Rose", "#a04a6a"),
            new LookOption("rust", "Rust", "#9a5a2a"),
            new LookOption("ochre", "Ochre", "#b08a2f"),
            new LookOption("slate", "Slate", "#4a5260"),
            new LookOption("charcoal", "Charcoal", "#3a3a40"),
            new LookOption("ivory", "Ivory", "#c8c0a8"),
        };
        static readonly LookOption[] helm =
        {
            new LookOption("steel", "Steel", "#a9b0ba"),
            new LookOption("iron", "Iron", "#8a9098"),
            new LookOption("bronze", "Bronze", "#c58a45"),
            new LookOption("copper", "Copper", "#b8704a"),
            new LookOption("gold", "Gold", "#d4a83a"),
            new LookOption("duskite", "Duskite", "#8a68c0"),
            new LookOption("starsteel", "Starsteel", "#7fe3e0"),
            new LookOption("blackened", "Blackened", "#4a4a52"),
        };
        static readonly LookOption[] trousers =
        {
            new LookOption("leather", "Leather", "#4a3423"),
            new LookOption("black", "Black", "#2a2a2e"),
            new LookOption("grey", "Grey", "#5a5e66"),
            new LookOption("navy", "Navy", "#2c3a55"),
            new LookOption("moss", "Moss", "#46502e"),
            new LookOption("wine", "Wine", "#5a2a32"),
            new LookOption("tan", "Tan", "#8a6a48"),
            new LookOption("cream", "Cream", "#b0a488"),
        };

        /// <summary>Clothing presets. The first is the default look. Option ids must exist (a core test checks).</summary>
        public static readonly Outfit[] Outfits =
        {
            new Outfit("adventurer", "Adventurer", "crimson", "steel", "leather"),
            new Outfit("woodsman", "Woodsman", "forest", "bronze", "moss"),
            new Outfit("sailor", "Sailor", "navy", "iron", "cream"),
            new Outfit("royal", "Royal", "plum", "gold", "black"),
            new Outfit("ranger", "Ranger", "teal", "copper", "tan"),
            new Outfit("shadow", "Shadow", "charcoal", "blackened", "black"),
            new Outfit("frost", "Frost", "sky", "starsteel", "grey"),
            new Outfit("pilgrim", "Pilgrim", "ivory", "duskite", "wine"),
        };

        public static IList<LookOption> Options(LookPart part)
        {
            switch (part)
            {
                case LookPart.Skin: return skin;
                case LookPart.Tunic: return tunic;
                case LookPart.Helm: return helm;
                default: return trousers;
            }
        }

        public static LookOption Default(LookPart part) { return Options(part)[0]; }

        /// <summary>The option with this id, or null.</summary>
        public static LookOption Find(LookPart part, string id)
        {
            if (id == null) return null;
            foreach (var o in Options(part)) if (o.Id == id) return o;
            return null;
        }

        public static string PartName(LookPart part)
        {
            switch (part)
            {
                case LookPart.Skin: return "Skin";
                case LookPart.Tunic: return "Tunic";
                case LookPart.Helm: return "Helm";
                default: return "Trousers";
            }
        }
    }

    /// <summary>Saved per profile: part -> option id. A missing (or unknown) part means its default.</summary>
    public sealed class CharacterLook
    {
        public readonly Dictionary<LookPart, string> Picked = new Dictionary<LookPart, string>();
    }
}
