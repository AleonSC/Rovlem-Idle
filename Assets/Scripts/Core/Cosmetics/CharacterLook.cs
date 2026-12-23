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

    /// <summary>What an outfit is made of; each part can come from another outfit (Appearance → Character).</summary>
    public enum OutfitPart
    {
        Head,
        Body,
        /// <summary>With the boots. A robe hides them, so it has none to give (<see cref="Outfit.Robed"/>).</summary>
        Legs,
        Hands,
    }

    /// <summary>
    /// An outfit the character wears, whole or part by part: its art is drawn by Tools/ArtGen (art/wardrobe.py) and cut into
    /// parts (art/mix_parts.py, Art/Parts), which <see cref="LookPainter"/> puts together. The part colours still apply to
    /// it; <see cref="Uses"/> says which ones each part shows (a hood hides the helm, a knight's gauntlets the skin).
    /// </summary>
    public sealed class Outfit
    {
        public readonly string Id, Name;
        /// <summary>A mastery outfit: the skill whose level 99 unlocks it. Null for the everyday ones.</summary>
        public readonly string SkillId;
        /// <summary>A mastery outfit: the look weapon it comes with (CharacterLooks.ToolWeapon = a golden tool of its own,
        /// named <see cref="ToolName"/>). Null for the everyday ones: they show the weapon picked.</summary>
        public readonly string Holds, ToolName;
        /// <summary>The body covers the legs and keeps its own boots: no legs to give another body.</summary>
        public readonly bool Robed;
        readonly string[] colours;

        /// <summary>The colours each part shows, by letter: S skin, T tunic, H helm, L trousers, G glow. legs null = a robe.</summary>
        public Outfit(string id, string name, string head, string body, string legs, string hands, string skillId = null, string holds = null, string toolName = null)
        {
            Id = id; Name = name; SkillId = skillId; Holds = holds; ToolName = toolName;
            Robed = legs == null;
            colours = new[] { head, body, legs ?? "", hands };
        }

        /// <summary>The name's last word, for a small tile ("Warden").</summary>
        public string ShortName { get { return Name.Substring(Name.LastIndexOf(' ') + 1); } }

        public bool IsMastery { get { return SkillId != null; } }

        public bool Uses(OutfitPart of, LookPart part) { return (int)part < Letters.Length && colours[(int)of].IndexOf(Letters[(int)part]) >= 0; }

        /// <summary>A letter per <see cref="LookPart"/>, in its order. The blade's colour is a weapon's.</summary>
        const string Letters = "STHLG";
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

        /// <summary>The look weapon that is a mastery outfit's own tool; only while a part of an outfit that has one is worn.</summary>
        public const string ToolWeapon = "tool";

        /// <summary>A mastery outfit's id: this plus its skill's id.</summary>
        public const string MasteryPrefix = "mastery_";

        /// <summary>Mastery outfits have fixed colours but the skin, where it shows.</summary>
        static Outfit Mastery(string skillId, string name, string holds, string toolName, string head = "S", string body = "", string legs = "", string hands = "")
        {
            return new Outfit(MasteryPrefix + skillId, name, head, body, legs, hands, skillId, holds, toolName);
        }

        /// <summary>The parts of an outfit, in the order they are shown.</summary>
        public static readonly OutfitPart[] OutfitParts = { OutfitPart.Head, OutfitPart.Body, OutfitPart.Legs, OutfitPart.Hands };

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
            new Outfit("adventurer", "Adventurer", "SH", "TH", "L", "S"),
            new Outfit("hooded", "Hooded", "ST", "T", "L", "S"),
            new Outfit("robe", "Robe", "ST", "TL", null, "S"),
            new Outfit("wizard", "Wizard", "SH", "TL", null, "S"),
            new Outfit("knight", "Knight", "H", "TH", "H", "H"),
            new Outfit("pirate", "Pirate", "SH", "TL", "L", "S"),
            new Outfit("ranger", "Ranger", "SH", "T", "L", ""),
            new Outfit("bandit", "Bandit", "ST", "T", "L", ""),
            // The Reaper's Hall only (ReaperHall.Hood): picked in Appearance once bought with souls.
            new Outfit("gravecloth", "Gravecloth", "T", "TL", null, ""),
            // Slayer points only (Slayer.HunterOutfit).
            new Outfit("bounty_hunter", "Bounty Hunter", "S", "TL", "L", ""),
            new Outfit("circuit", "Circuit suit", "G", "G", "G", "G"),
            new Outfit("sentinel", "Grid sentinel", "G", "G", "G", "G"),
            // Mastery outfits: one per skill, unlocked at level 99 in it (MasteryOutfits). Art: ArtGen art/mastery_art.py.
            Mastery("woodcutting", "Elderwood Warden", "tool", "Golden axe"),
            Mastery("mining", "Deepvein Delver", "tool", "Golden pickaxe"),
            Mastery("fishing", "Leviathan Angler", "tool", "Golden rod"),
            Mastery("foraging", "Starbloom Druid", "tool", "Blossom basket", legs: null),
            Mastery("hunter", "Beastmaster", "tool", "Golden horn"),
            Mastery("divination", "Stargazer", "tool", "Golden wand", legs: null, hands: "S"),
            Mastery("thieving", "Midnight Phantom", "tool", "Skeleton key", head: ""),
            Mastery("farming", "Harvest King", "tool", "Golden pitchfork"),
            Mastery("husbandry", "Golden Shepherd", "tool", "Golden crook"),
            Mastery("sailing", "Grand Admiral", "tool", "Admiral's spyglass"),
            Mastery("cartography", "World Surveyor", "tool", "World map"),
            Mastery("smithing", "Forgeheart Master", "tool", "Forgeheart hammer"),
            Mastery("cooking", "Grand Chef", "tool", "Golden ladle"),
            Mastery("crafting", "Jewelwright", "tool", "Flawless gem"),
            Mastery("fletching", "Eagle Fletcher", "tool", "Eagle arrow"),
            Mastery("inscription", "Runelord Scribe", "tool", "Rune quill", legs: null, hands: "S"),
            Mastery("herblore", "Master Apothecary", "tool", "Master potion", legs: null),
            Mastery("devotion", "High Hierophant", "tool", "Golden censer", legs: null),
            Mastery("construction", "Royal Architect", "tool", "Royal mallet", body: "S"),
            Mastery("arcana", "Astral Archmage", "tool", "Astral orb", head: "", legs: null),
            Mastery("melee", "Warlord", "sword", null, head: ""),
            Mastery("ranged", "Dragonscale Hunter", "bow", null),
            Mastery("magic", "Stormcaller", "staff", null, legs: null, hands: "S"),
            Mastery("hitpoints", "Phoenix Heart", "none", null),
            Mastery("slayer", "Dread Hunter", "sword", null, head: ""),
            Mastery("questing", "Living Legend", "tool", "Hero's banner"),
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
            new LookWeapon(ToolWeapon, "Mastery tool"),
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

        public static string PartName(OutfitPart part) { return part.ToString(); }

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

    /// <summary>Saved per profile: part -> option id, the outfit (whole or mixed) and the weapon. A missing (or unknown) one means its default.</summary>
    public sealed class CharacterLook
    {
        public readonly Dictionary<LookPart, string> Picked = new Dictionary<LookPart, string>();
        public string Outfit, Weapon;
        /// <summary>The parts that come from another outfit than <see cref="Outfit"/>.</summary>
        public readonly Dictionary<OutfitPart, string> Mixed = new Dictionary<OutfitPart, string>();
        /// <summary>In a whole mastery outfit, show <see cref="Weapon"/> and not what the outfit comes with. Wearing one clears it,
        /// so the everyday weapon is still there when the outfit comes off.</summary>
        public bool OwnWeapon;
        /// <summary>In a mix: the mastery outfit whose tool or weapon is shown (one with a part worn), else <see cref="Weapon"/> is.</summary>
        public string Held;

        /// <summary>The colour a part wears (its default when unset or unknown).</summary>
        public LookOption Of(LookPart part)
        {
            string id;
            Picked.TryGetValue(part, out id);
            return CharacterLooks.Find(part, id) ?? CharacterLooks.Default(part);
        }

        // ---- The outfit ----

        /// <summary>The outfit a part comes from (the default when unset or unknown). Under a robe the legs are the ones that
        /// show again without it; a robe itself has none, so they are the default's.</summary>
        public Outfit Worn(OutfitPart part)
        {
            string id;
            if (!Mixed.TryGetValue(part, out id)) id = Outfit;
            var o = CharacterLooks.FindOutfit(id) ?? CharacterLooks.Outfits[0];
            return part == OutfitPart.Legs && o.Robed ? CharacterLooks.Outfits[0] : o;
        }

        /// <summary>The outfit every part shown comes from (the default when unset or unknown), or null in a mix.</summary>
        public Outfit OutfitWorn()
        {
            var o = Worn(OutfitPart.Body);
            foreach (var part in CharacterLooks.OutfitParts) if (!Hidden(part) && Worn(part) != o) return null;
            return o;
        }

        /// <summary>Whether a part can't be seen: the legs under a robe.</summary>
        public bool Hidden(OutfitPart part) { return part == OutfitPart.Legs && Worn(OutfitPart.Body).Robed; }

        /// <summary>Whether any part shown comes from this outfit.</summary>
        public bool Wears(Outfit o)
        {
            foreach (var part in CharacterLooks.OutfitParts) if (!Hidden(part) && Worn(part) == o) return true;
            return false;
        }

        /// <summary>Put on a whole outfit. A mastery one is put on with what it holds.</summary>
        public void Wear(Outfit o)
        {
            if (o != OutfitWorn()) OwnWeapon = false;
            Held = null;
            Mixed.Clear();
            Outfit = o == CharacterLooks.Outfits[0] ? null : o.Id;
        }

        /// <summary>Put on one part of an outfit. The weapon shown stays, unless it was the tool of an outfit no part of which is
        /// left.</summary>
        public void Wear(OutfitPart part, Outfit o)
        {
            var from = HeldFrom();
            var worn = new Outfit[CharacterLooks.OutfitParts.Length];
            foreach (var p in CharacterLooks.OutfitParts) worn[(int)p] = p == part ? o : Worn(p);
            // Kept as the body's outfit and what differs from it, so a whole outfit is stored as one.
            var body = worn[(int)OutfitPart.Body];
            Mixed.Clear();
            Outfit = body == CharacterLooks.Outfits[0] ? null : body.Id;
            foreach (var p in CharacterLooks.OutfitParts) if (Worn(p) != worn[(int)p]) Mixed[p] = worn[(int)p].Id;
            if (from != null && Wears(from)) Hold(from);
            else HoldOwn();
        }

        // ---- The weapon ----

        /// <summary>The mastery outfit whose tool or weapon is shown, or null: the everyday weapon is.</summary>
        public Outfit HeldFrom()
        {
            var o = OutfitWorn();
            if (o != null) return o.Holds != null && !OwnWeapon ? o : null;
            o = CharacterLooks.FindOutfit(Held);
            return o != null && o.Holds != null && Wears(o) ? o : null;
        }

        /// <summary>Show what a mastery outfit comes with (a part of it is worn).</summary>
        public void Hold(Outfit from)
        {
            bool whole = OutfitWorn() != null;
            OwnWeapon = false;
            Held = whole ? null : from.Id;
        }

        /// <summary>Show the everyday weapon, not what a mastery outfit comes with.</summary>
        public void HoldOwn()
        {
            var o = OutfitWorn();
            OwnWeapon = o != null && o.Holds != null;
            Held = null;
        }

        /// <summary>The outfits with a part worn that come with a tool or weapon of their own, from the head down.</summary>
        public List<Outfit> Bringing()
        {
            var list = new List<Outfit>();
            foreach (var part in CharacterLooks.OutfitParts)
            {
                var o = Worn(part);
                if (o.Holds != null && !Hidden(part) && !list.Contains(o)) list.Add(o);
            }
            return list;
        }

        /// <summary>The weapon shown: what a mastery outfit comes with, else the one picked (the default when unset or unknown).</summary>
        public LookWeapon WeaponShown()
        {
            var o = HeldFrom();
            return o != null ? CharacterLooks.FindWeapon(o.Holds) : EverydayWeapon();
        }

        /// <summary>The weapon picked, for every outfit that brings none of its own.</summary>
        public LookWeapon EverydayWeapon()
        {
            var w = CharacterLooks.FindWeapon(Weapon);
            return w == null || w.Id == CharacterLooks.ToolWeapon ? CharacterLooks.Weapons[0] : w;
        }

        /// <summary>The shown weapon's name (a mastery outfit's tool has its own).</summary>
        public string WeaponName()
        {
            var w = WeaponShown();
            return w.Id == CharacterLooks.ToolWeapon ? HeldFrom().ToolName : w.Name;
        }

        /// <summary>The portrait art of the shown weapon (Art/Parts/Look): its id, or "tool_&lt;skill&gt;" for an outfit's own tool.</summary>
        public string WeaponArt()
        {
            var w = WeaponShown();
            return w.Id == CharacterLooks.ToolWeapon ? "tool_" + HeldFrom().SkillId : w.Id;
        }

        /// <summary>Whether the character shows this colour now: on a part worn, or the blade's while it is held.</summary>
        public bool Shows(LookPart part)
        {
            if (part == LookPart.Blade) return WeaponShown().Id == CharacterLooks.BladeWeapon;
            foreach (var p in CharacterLooks.OutfitParts) if (!Hidden(p) && Worn(p).Uses(p, part)) return true;
            return false;
        }

        /// <summary>Everything back to the defaults.</summary>
        public void Reset() { Picked.Clear(); Mixed.Clear(); Outfit = null; Weapon = null; Held = null; OwnWeapon = false; }

        public CharacterLook Clone()
        {
            var c = new CharacterLook { Outfit = Outfit, Weapon = Weapon, OwnWeapon = OwnWeapon, Held = Held };
            foreach (var kv in Picked) c.Picked[kv.Key] = kv.Value;
            foreach (var kv in Mixed) c.Mixed[kv.Key] = kv.Value;
            return c;
        }

        /// <summary>The parts worn as one string: which art to put together.</summary>
        public string PartsKey()
        {
            var sb = new System.Text.StringBuilder();
            foreach (var part in CharacterLooks.OutfitParts) sb.Append(Worn(part).Id).Append('|');
            return sb.ToString();
        }

        /// <summary>A short key that changes whenever the look does (e.g. to know when to repaint a portrait).</summary>
        public string Signature()
        {
            var sb = new System.Text.StringBuilder();
            sb.Append(PartsKey()).Append(WeaponArt());
            foreach (var part in CharacterLooks.Parts) sb.Append('|').Append(Of(part).Id);
            return sb.ToString();
        }

        /// <summary>As stored in the save and the profile index: {"parts": {part: id}, "outfit", "mix": {part: outfit}, "weapon", "ownWeapon", "held"}, defaults left out.</summary>
        public Dictionary<string, object> ToJson()
        {
            var d = new Dictionary<string, object>();
            var parts = new Dictionary<string, object>();
            foreach (var kv in Picked) parts[kv.Key.ToString()] = kv.Value;
            if (parts.Count > 0) d["parts"] = parts;
            if (Outfit != null) d["outfit"] = Outfit;
            if (Mixed.Count > 0) d["mix"] = MixToJson();
            if (Weapon != null) d["weapon"] = Weapon;
            if (OwnWeapon) d["ownWeapon"] = true;
            if (Held != null) d["held"] = Held;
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
            look.MixFromJson(d.TryGetValue("mix", out o) ? o as Dictionary<string, object> : null);
            look.Weapon = d.TryGetValue("weapon", out o) ? o as string : null;
            look.OwnWeapon = d.TryGetValue("ownWeapon", out o) && o is bool && (bool)o;
            look.Held = d.TryGetValue("held", out o) ? o as string : null;
            return look;
        }

        /// <summary><see cref="Mixed"/> as {part: outfit}, in the save too.</summary>
        public Dictionary<string, object> MixToJson()
        {
            var d = new Dictionary<string, object>();
            foreach (var kv in Mixed) d[kv.Key.ToString()] = kv.Value;
            return d;
        }

        /// <summary>Reads <see cref="MixToJson"/> (null: none). An unknown outfit reads as the default (<see cref="Worn"/>).</summary>
        public void MixFromJson(Dictionary<string, object> d)
        {
            if (d == null) return;
            foreach (var kv in d)
            {
                OutfitPart part;
                if (kv.Value is string && System.Enum.TryParse(kv.Key, out part) && System.Enum.IsDefined(typeof(OutfitPart), part)) Mixed[part] = (string)kv.Value;
            }
        }
    }
}
