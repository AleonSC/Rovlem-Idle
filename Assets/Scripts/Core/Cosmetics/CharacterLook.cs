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
        /// <summary>The seams of circuit armour (only those outfits use it).</summary>
        Glow,
        /// <summary>The energy blade's beam (shown while the look weapon is the blade).</summary>
        Blade,
    }

    /// <summary>One colour a <see cref="LookPart"/> can take. Hex is "#rrggbb".</summary>
    public sealed class LookOption
    {
        public readonly string Id, Name, Hex;
        public LookOption(string id, string name, string hex) { Id = id; Name = name; Hex = hex; }
    }

    /// <summary>
    /// An outfit shape the character wears (Appearance → Outfit): its own art, drawn by Tools/ArtGen art/wardrobe.py
    /// into Art/Outfits/&lt;id&gt;/ (the default is the art in Art/Anim and Art/Characters). The part colours still apply
    /// to it; <see cref="Uses"/> says which parts it shows (a hood hides the helm, a knight's gauntlets the skin).
    /// </summary>
    public sealed class Outfit
    {
        public readonly string Id, Name;
        readonly LookPart[] parts;
        public Outfit(string id, string name, params LookPart[] parts) { Id = id; Name = name; this.parts = parts; }

        public bool Uses(LookPart part) { return System.Array.IndexOf(parts, part) >= 0; }
    }

    /// <summary>
    /// The weapon the character shows (Appearance → Weapon). Look only: it changes the portrait and the Appearance
    /// preview (Tools/ArtGen art/wardrobe.py WEAPONS); combat still shows the real gear. "none" is empty-handed.
    /// </summary>
    public sealed class LookWeapon
    {
        public readonly string Id, Name;
        public LookWeapon(string id, string name) { Id = id; Name = name; }
    }

    /// <summary>
    /// The character customizer's choices. Purely visual: colours are free, outfits and weapons are bought as cosmetics
    /// (ContentDb.Shop.cs, one <see cref="CosmeticDef"/> each). The first option of each part is the
    /// default and matches the colours the art is drawn in (Tools/ArtGen anim.py LOOKS["player"]); the UI
    /// recolours the player's sprites from those (Game/UI/Fx/PlayerLook.cs). Ids are saved, so never rename one.
    /// </summary>
    public static class CharacterLooks
    {
        public static readonly LookPart[] Parts = { LookPart.Skin, LookPart.Tunic, LookPart.Helm, LookPart.Trousers, LookPart.Glow, LookPart.Blade };

        /// <summary>The look weapon that shows the <see cref="LookPart.Blade"/> colour.</summary>
        public const string BladeWeapon = "blade";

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

        // Glowing colours: the defaults equal ArtGen art/wardrobe.py GLOW and BLADE (its bloom halo is shades of them).
        static readonly LookOption[] glow =
        {
            new LookOption("cyan", "Cyan", "#3ff0ff"),
            new LookOption("ember", "Ember", "#ff9a2e"),
            new LookOption("magenta", "Magenta", "#ff52d9"),
            new LookOption("lime", "Lime", "#a6ff4d"),
            new LookOption("crimson", "Crimson", "#ff3a44"),
            new LookOption("violet", "Violet", "#b872ff"),
            new LookOption("gold", "Gold", "#ffd447"),
            new LookOption("white", "White", "#e8f4ff"),
        };
        static readonly LookOption[] blade =
        {
            new LookOption("azure", "Azure", "#4fc3ff"),
            new LookOption("crimson", "Crimson", "#ff3a44"),
            new LookOption("emerald", "Emerald", "#4dff78"),
            new LookOption("violet", "Violet", "#b872ff"),
            new LookOption("sun", "Sun", "#ffd447"),
            new LookOption("ember", "Ember", "#ff9a2e"),
            new LookOption("rose", "Rose", "#ff52d9"),
            new LookOption("white", "White", "#e8f4ff"),
        };

        /// <summary>Outfit shapes; the first is the default. Same ids and order as ArtGen art/wardrobe.py IDS. Saved: never rename.</summary>
        public static readonly Outfit[] Outfits =
        {
            new Outfit("adventurer", "Adventurer", LookPart.Skin, LookPart.Tunic, LookPart.Helm, LookPart.Trousers),
            new Outfit("hooded", "Hooded", LookPart.Skin, LookPart.Tunic, LookPart.Trousers),
            new Outfit("robe", "Robe", LookPart.Skin, LookPart.Tunic, LookPart.Trousers),
            new Outfit("wizard", "Wizard", LookPart.Skin, LookPart.Tunic, LookPart.Helm, LookPart.Trousers),
            new Outfit("knight", "Knight", LookPart.Tunic, LookPart.Helm),
            new Outfit("pirate", "Pirate", LookPart.Skin, LookPart.Tunic, LookPart.Helm, LookPart.Trousers),
            new Outfit("ranger", "Ranger", LookPart.Skin, LookPart.Tunic, LookPart.Helm, LookPart.Trousers),
            new Outfit("bandit", "Bandit", LookPart.Skin, LookPart.Tunic, LookPart.Trousers),
            // The Reaper's Hall only (ReaperHall.Hood): picked in Appearance once bought with souls.
            new Outfit("gravecloth", "Gravecloth", LookPart.Tunic, LookPart.Trousers),
            new Outfit("circuit", "Circuit suit", LookPart.Glow),
            new Outfit("sentinel", "Grid sentinel", LookPart.Glow),
        };

        /// <summary>Look weapons; the first is the default. Same ids and order as ArtGen art/wardrobe.py WEAPONS. Saved: never rename.</summary>
        public static readonly LookWeapon[] Weapons =
        {
            new LookWeapon("sword", "Sword & shield"),
            new LookWeapon("axe", "Axe"),
            new LookWeapon("spear", "Spear"),
            new LookWeapon("staff", "Staff"),
            new LookWeapon("bow", "Bow"),
            new LookWeapon(BladeWeapon, "Blade"),
            new LookWeapon("none", "None"),
        };

        /// <summary>The look weapon with this id, or null.</summary>
        public static LookWeapon FindWeapon(string id)
        {
            if (id == null) return null;
            foreach (var w in Weapons) if (w.Id == id) return w;
            return null;
        }

        /// <summary>The outfit with this id, or null.</summary>
        public static Outfit FindOutfit(string id)
        {
            if (id == null) return null;
            foreach (var o in Outfits) if (o.Id == id) return o;
            return null;
        }

        public static IList<LookOption> Options(LookPart part)
        {
            switch (part)
            {
                case LookPart.Skin: return skin;
                case LookPart.Tunic: return tunic;
                case LookPart.Helm: return helm;
                case LookPart.Glow: return glow;
                case LookPart.Blade: return blade;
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
                case LookPart.Glow: return "Glow";
                case LookPart.Blade: return "Blade";
                default: return "Trousers";
            }
        }
    }

    /// <summary>Saved per profile: part -> option id, the outfit and the weapon. A missing (or unknown) one means its default.</summary>
    public sealed class CharacterLook
    {
        public readonly Dictionary<LookPart, string> Picked = new Dictionary<LookPart, string>();
        public string Outfit, Weapon;

        /// <summary>The colour a part wears (its default when unset or unknown).</summary>
        public LookOption Of(LookPart part)
        {
            string id;
            Picked.TryGetValue(part, out id);
            return CharacterLooks.Find(part, id) ?? CharacterLooks.Default(part);
        }

        /// <summary>The outfit worn (the default when unset or unknown).</summary>
        public Outfit OutfitWorn() { return CharacterLooks.FindOutfit(Outfit) ?? CharacterLooks.Outfits[0]; }

        /// <summary>The weapon shown (the default when unset or unknown).</summary>
        public LookWeapon WeaponShown() { return CharacterLooks.FindWeapon(Weapon) ?? CharacterLooks.Weapons[0]; }

        /// <summary>Whether the character shows this part now: the outfit's parts, and the blade's colour while it is held.</summary>
        public bool Shows(LookPart part)
        {
            if (part == LookPart.Blade) return WeaponShown().Id == CharacterLooks.BladeWeapon;
            return OutfitWorn().Uses(part);
        }

        public CharacterLook Clone()
        {
            var c = new CharacterLook { Outfit = Outfit, Weapon = Weapon };
            foreach (var kv in Picked) c.Picked[kv.Key] = kv.Value;
            return c;
        }

        /// <summary>A short key that changes whenever the look does (e.g. to know when to repaint a portrait).</summary>
        public string Signature()
        {
            var sb = new System.Text.StringBuilder();
            sb.Append(OutfitWorn().Id).Append('|').Append(WeaponShown().Id);
            foreach (var part in CharacterLooks.Parts) sb.Append('|').Append(Of(part).Id);
            return sb.ToString();
        }

        /// <summary>As stored in the save and the profile index: {"parts": {part: id}, "outfit", "weapon"}, defaults left out.</summary>
        public Dictionary<string, object> ToJson()
        {
            var d = new Dictionary<string, object>();
            var parts = new Dictionary<string, object>();
            foreach (var kv in Picked) parts[kv.Key.ToString()] = kv.Value;
            if (parts.Count > 0) d["parts"] = parts;
            if (Outfit != null) d["outfit"] = Outfit;
            if (Weapon != null) d["weapon"] = Weapon;
            return d;
        }

        /// <summary>Reads <see cref="ToJson"/>; anything missing or malformed is the default.</summary>
        public static CharacterLook FromJson(Dictionary<string, object> d)
        {
            var look = new CharacterLook();
            if (d == null) return look;
            object o;
            var parts = d.TryGetValue("parts", out o) ? o as Dictionary<string, object> : null;
            if (parts != null)
                foreach (var kv in parts)
                {
                    LookPart part;
                    if (kv.Value is string && System.Enum.TryParse(kv.Key, out part) && System.Enum.IsDefined(typeof(LookPart), part))
                        look.Picked[part] = (string)kv.Value;
                }
            look.Outfit = d.TryGetValue("outfit", out o) ? o as string : null;
            look.Weapon = d.TryGetValue("weapon", out o) ? o as string : null;
            return look;
        }
    }
}
