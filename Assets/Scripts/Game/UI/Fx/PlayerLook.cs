using System;
using System.Collections.Generic;
using UnityEngine;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The character customizer on screen: dresses every player sprite (Art/Anim/player_*, Art/Characters/player) in the
    /// profile's <see cref="Outfit"/> and recolours it to its <see cref="CharacterLook"/>. <see cref="Art.Load"/> hands
    /// out a copy of each such texture (<see cref="Dress"/>); a change repaints the copies in place, so clips and sprites
    /// already showing update at once. An outfit's art is the same sprite redrawn (Tools/ArtGen art/wardrobe.py) at
    /// Art/Outfits/&lt;outfit&gt;/&lt;Folder&gt;/&lt;id&gt;, same size and frames; missing or mismatched, the default is shown.
    /// The portrait also holds the <see cref="LookWeapon"/> (Characters/player_&lt;weapon&gt; in the outfit's folder).
    /// Worn gear (Art/Anim/gear_*, glove_*, <see cref="Fighter"/>'s layers) is only recoloured, and only its skin: the bare
    /// hands and faces in it. The work clips also show the gear you wear for that skill (<see cref="WorkGear"/>).
    /// Colours: the art is drawn in the default colours (Tools/ArtGen anim.py LOOKS["player"]) and their shades
    /// (ArtGen core.shade, f 0.50-1.00): each of those exact colours maps to the same shade of the picked colour.
    /// Needs the textures readable (PixelArtImporter); an unreadable one is shown as drawn.
    /// Glow (circuit armour, the Blade): ArtGen draws a halo round the glowing colours (wardrobe.bloom), see-through
    /// pixels of the Glow / Blade default colour. <see cref="Pulse"/> breathes their alpha on every copy that has them.
    /// </summary>
    public static class PlayerLook
    {
        sealed class Made
        {
            public string Path;          // "<Folder>/<id>"
            public string Clip;          // a clip of yours (Anim/player_*): its id; else null
            public bool Gear;            // worn gear: only its skin takes your colours
            public Texture2D Drawn, Copy; // the default outfit's art as drawn, the copy shown
            public Outfit Pinned;        // an outfit preview always shows this outfit; null = the one worn
            public CharacterLook Own;    // a profile's portrait: its own outfit, weapon and colours (Apply leaves it alone)
            public string OwnSig;
            public Color32[] Px;         // the copy's pixels as painted (the pulse rewrites the halo's alpha in them)
            public int[] Halo;           // indices of the glow's halo pixels; null = none
            public byte[] HaloA;         // their alpha as drawn
        }

        /// <summary>The copies with a glow halo, for <see cref="Pulse"/>.</summary>
        static readonly HashSet<Made> glowing = new HashSet<Made>();
        static HashSet<int> glowKeys;
        static float pulse = 1f, nextPulse;
        /// <summary>One breath of the glow, seconds; its alpha goes from PulseLow to PulseHigh times as drawn.</summary>
        const float PulsePeriod = 1.8f, PulseLow = 0.55f, PulseHigh = 1.35f, PulseStep = 1f / 15f;

        static readonly List<Made> made = new List<Made>();
        static readonly LookOption[] current = new LookOption[CharacterLooks.Parts.Length];
        static Outfit wearing;
        static LookWeapon holding, everyday; // shown now; picked for the everyday outfits
        const string PortraitPath = "Characters/player";
        /// <summary>"&lt;outfit&gt;/&lt;Folder&gt;/&lt;id&gt;" -> that outfit's art as drawn (null when there is none).</summary>
        static readonly Dictionary<string, Texture2D> outfitArt = new Dictionary<string, Texture2D>();
        static readonly Dictionary<Outfit, Texture2D> previews = new Dictionary<Outfit, Texture2D>();
        static readonly Dictionary<string, Made> portraits = new Dictionary<string, Made>();
        static readonly LookOption[] scratch = new LookOption[CharacterLooks.Parts.Length];
        static readonly Dictionary<int, Color32> ownMap = new Dictionary<int, Color32>();

        /// <summary>The look shown with no game open: the title screen's selected adventurer (null = the defaults).</summary>
        public static CharacterLook Menu;
        /// <summary>Drawn colour (rgb packed) -> (part index, shade factor). Built once.</summary>
        static Dictionary<int, KeyValuePair<int, double>> keys;
        /// <summary>Drawn colour -> colour now. Rebuilt when the look changes.</summary>
        static readonly Dictionary<int, Color32> map = new Dictionary<int, Color32>();
        /// <summary>The same for the skin alone (worn gear).</summary>
        static readonly Dictionary<int, Color32> skin = new Dictionary<int, Color32>();

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics()
        {
            made.Clear(); glowing.Clear(); pulse = 1f; nextPulse = 0f; map.Clear(); skin.Clear(); outfitArt.Clear(); previews.Clear(); portraits.Clear(); wearing = null; holding = everyday = null; Menu = null;
            Array.Clear(current, 0, current.Length);
        }

        /// <summary>Whether Art/&lt;folder&gt;/&lt;id&gt; shows the player or what they wear (and so is dressed).</summary>
        public static bool IsPlayerArt(string folder, string id)
        {
            return (folder == "Anim" && (IsClip(id) || IsGear(id))) || (folder == "Characters" && id == "player");
        }

        static bool IsClip(string id) { return id.StartsWith("player_", StringComparison.Ordinal); }
        static bool IsGear(string id) { return id.StartsWith("gear_", StringComparison.Ordinal) || id.StartsWith("glove_", StringComparison.Ordinal); }

        /// <summary>A dressed copy of Art/&lt;folder&gt;/&lt;id&gt; (src), kept in step with the look from then on.</summary>
        public static Texture2D Dress(Texture2D src, string folder, string id)
        {
            return Make(src, folder + "/" + id, null, folder == "Anim" && IsClip(id) ? id : null, folder == "Anim" && IsGear(id));
        }

        /// <summary>The portrait in this outfit and the current colours (the Outfit picker's tiles).</summary>
        public static Texture2D Preview(Outfit outfit)
        {
            Texture2D tex;
            if (previews.TryGetValue(outfit, out tex)) return tex;
            var src = Resources.Load<Texture2D>("Art/Characters/player");
            return previews[outfit] = src == null ? null : Make(src, PortraitPath, outfit);
        }

        /// <summary>
        /// The portrait wearing a given look (a profile's, on the title screen), one copy per key: repainted when that
        /// look changes, never by <see cref="Apply"/>.
        /// </summary>
        public static Texture2D Portrait(string key, CharacterLook look)
        {
            Made m;
            if (!portraits.TryGetValue(key, out m))
            {
                var src = Resources.Load<Texture2D>("Art/Characters/player");
                if (src == null || !src.isReadable) return src;
                m = portraits[key] = new Made { Path = PortraitPath, Drawn = src, Copy = NewCopy(src), Own = look };
            }
            var sig = (look ?? new CharacterLook()).Signature();
            if (m.OwnSig != sig) { m.Own = look ?? new CharacterLook(); m.OwnSig = sig; Paint(m); }
            return m.Copy;
        }

        static Texture2D NewCopy(Texture2D src)
        {
            var copy = new Texture2D(src.width, src.height, TextureFormat.RGBA32, false);
            copy.name = src.name;
            copy.filterMode = FilterMode.Point;
            copy.wrapMode = TextureWrapMode.Clamp;
            return copy;
        }

        static Texture2D Make(Texture2D src, string path, Outfit pinned, string clip = null, bool gear = false)
        {
            if (src == null || !src.isReadable) return src;
            var copy = NewCopy(src);
            var m = new Made { Path = path, Drawn = src, Copy = copy, Pinned = pinned, Clip = clip, Gear = gear };
            made.Add(m);
            Paint(m);
            return copy;
        }

        /// <summary>Follow the open profile's look, or with no game the title screen's <see cref="Menu"/>. Cheap when unchanged.</summary>
        public static void Apply(Game game)
        {
            Apply(game != null ? game.State.Look : Menu);
            if (!WorkGear.Sync(game) || wearing != CharacterLooks.Outfits[0]) return;
            foreach (var m in made) if (m.Clip != null && WorkGear.Changed(m.Clip)) Paint(m);
        }

        /// <summary>Dress the shared copies in this look (null = the defaults).</summary>
        public static void Apply(CharacterLook look)
        {
            if (look == null) look = new CharacterLook();
            bool recolour = false;
            for (int i = 0; i < current.Length; i++)
            {
                var o = look.Of(CharacterLooks.Parts[i]);
                if (current[i] == o) continue;
                current[i] = o;
                recolour = true;
            }
            var outfit = look.OutfitWorn();
            var weapon = look.WeaponShown();
            var usual = look.EverydayWeapon();
            bool redress = outfit != wearing, rearm = weapon != holding || usual != everyday;
            wearing = outfit;
            holding = weapon;
            everyday = usual;
            if (!recolour && !redress && !rearm) return;
            if (recolour) { BuildMap(map, current); BuildMap(skin, current, true); }
            foreach (var m in made)
                if (recolour || (redress && m.Pinned == null && !m.Gear) || (rearm && m.Path == PortraitPath)) Paint(m);
        }

        /// <summary>A look's colour as a UI colour (swatches).</summary>
        public static Color ColorOf(LookOption o)
        {
            var c = Parse(o.Hex);
            return new Color(c.r / 255f, c.g / 255f, c.b / 255f, 1f);
        }

        /// <summary>The art to paint a copy from: its outfit's, else the default as drawn.</summary>
        static Texture2D Source(Made m)
        {
            if (m.Gear) return m.Drawn;
            var o = m.Own != null ? m.Own.OutfitWorn() : m.Pinned ?? wearing ?? CharacterLooks.Outfits[0];
            var w = m.Own != null ? m.Own.WeaponShown() : m.Pinned == null || m.Pinned == wearing ? holding
                : CharacterLooks.FindWeapon(m.Pinned.Holds) ?? everyday; // a preview holds what that outfit would
            // The portrait also shows the look weapon: Outfits/<outfit>/Characters/player_<weapon> (the sword has no suffix;
            // "tool" is a mastery outfit's own).
            bool armed = m.Path == PortraitPath && w != null && w != CharacterLooks.Weapons[0];
            if (o == CharacterLooks.Outfits[0] && !armed) return m.Drawn;
            string key = o.Id + "/" + m.Path + (armed ? "_" + w.Id : "");
            Texture2D tex;
            if (!outfitArt.TryGetValue(key, out tex))
            {
                tex = Resources.Load<Texture2D>("Art/Outfits/" + key);
                if (tex != null && (!tex.isReadable || tex.width != m.Drawn.width || tex.height != m.Drawn.height)) tex = null;
                outfitArt[key] = tex;
            }
            return tex ?? m.Drawn;
        }

        static void Paint(Made m)
        {
            if (m.Copy == null || m.Drawn == null) return;
            if (map.Count == 0 && current[0] == null) Apply((CharacterLook)null);
            var colours = m.Gear ? skin : map;
            var worn = m.Clip != null && wearing == CharacterLooks.Outfits[0] ? WorkGear.Outfit(m.Clip, m.Drawn.width, m.Drawn.height) : null;
            if (worn != null) colours = skin;
            if (m.Own != null)
            {
                for (int i = 0; i < scratch.Length; i++) scratch[i] = m.Own.Of(CharacterLooks.Parts[i]);
                BuildMap(ownMap, scratch);
                colours = ownMap;
            }
            var px = (worn ?? Source(m)).GetPixels32();
            var glow = GlowKeys();
            List<int> halo = null;
            for (int i = 0; i < px.Length; i++)
            {
                var p = px[i];
                if (p.a == 0) continue;
                int key = Pack(p.r, p.g, p.b);
                if (p.a < 255 && glow.Contains(key)) (halo ?? (halo = new List<int>())).Add(i);
                Color32 to;
                if (colours.TryGetValue(key, out to)) { to.a = p.a; px[i] = to; }
            }
            if (m.Clip != null && wearing == CharacterLooks.Outfits[0]) // your gloves and stealth gear, laid over it
                foreach (var piece in WorkGear.Pieces(m.Clip, m.Drawn.width, m.Drawn.height)) Lay(piece.GetPixels32(), px);
            m.Px = px;
            if (halo == null) { m.Halo = null; m.HaloA = null; glowing.Remove(m); }
            else
            {
                m.Halo = halo.ToArray();
                m.HaloA = new byte[m.Halo.Length];
                for (int i = 0; i < m.Halo.Length; i++) m.HaloA[i] = px[m.Halo[i]].a;
                glowing.Add(m);
                Breathe(m);
            }
            m.Copy.SetPixels32(px);
            m.Copy.Apply(false);
        }

        /// <summary>A worn piece's pixels over px, its skin in your colour; alpha 1 clears a pixel.</summary>
        static void Lay(Color32[] piece, Color32[] px)
        {
            for (int i = 0; i < px.Length; i++)
            {
                var p = piece[i];
                if (p.a == 0) continue;
                Color32 to;
                if (p.a == 1) p = new Color32(0, 0, 0, 0);
                else if (skin.TryGetValue(Pack(p.r, p.g, p.b), out to)) { to.a = p.a; p = to; }
                px[i] = p;
            }
        }

        /// <summary>
        /// The glow breathes: the halo's alpha on every glowing copy follows a slow sine (about 15 updates a second).
        /// Look only, on unscaled time; nothing to do while no copy glows.
        /// </summary>
        public static void Pulse(float now)
        {
            if (glowing.Count == 0 || now < nextPulse) return;
            nextPulse = now + PulseStep;
            float s = 0.5f + 0.5f * Mathf.Sin(now * 2f * Mathf.PI / PulsePeriod);
            pulse = Mathf.Lerp(PulseLow, PulseHigh, s);
            foreach (var m in glowing)
            {
                if (m.Copy == null || m.Px == null) continue;
                Breathe(m);
                m.Copy.SetPixels32(m.Px);
                m.Copy.Apply(false);
            }
        }

        /// <summary>Set the halo's alpha in m.Px to the current breath.</summary>
        static void Breathe(Made m)
        {
            for (int i = 0; i < m.Halo.Length; i++)
                m.Px[m.Halo[i]].a = (byte)Mathf.Min(255, Mathf.RoundToInt(m.HaloA[i] * pulse));
        }

        /// <summary>The glowing colours as drawn (the Glow and Blade defaults): their see-through pixels are the halo.</summary>
        static HashSet<int> GlowKeys()
        {
            if (glowKeys != null) return glowKeys;
            glowKeys = new HashSet<int>();
            foreach (var part in new[] { LookPart.Glow, LookPart.Blade })
            {
                var c = Parse(CharacterLooks.Default(part).Hex);
                glowKeys.Add(Pack(c.r, c.g, c.b));
            }
            return glowKeys;
        }

        /// <summary>Fill into: drawn colour -> the same shade of the option worn per part (picks[i] for Parts[i]), or of the skin alone.</summary>
        static void BuildMap(Dictionary<int, Color32> into, LookOption[] picks, bool skinOnly = false)
        {
            if (keys == null)
            {
                keys = new Dictionary<int, KeyValuePair<int, double>>();
                for (int i = 0; i < CharacterLooks.Parts.Length; i++)
                {
                    var b = Parse(CharacterLooks.Default(CharacterLooks.Parts[i]).Hex);
                    for (int f = 50; f <= 100; f++)
                    {
                        int k = Pack(Shade(b.r, f / 100.0), Shade(b.g, f / 100.0), Shade(b.b, f / 100.0));
                        if (!keys.ContainsKey(k)) keys[k] = new KeyValuePair<int, double>(i, f / 100.0);
                    }
                }
            }
            into.Clear();
            foreach (var kv in keys)
            {
                if (skinOnly && CharacterLooks.Parts[kv.Value.Key] != LookPart.Skin) continue;
                var o = picks[kv.Value.Key];
                if (o == null || o == CharacterLooks.Default(CharacterLooks.Parts[kv.Value.Key])) continue; // as drawn
                var t = Parse(o.Hex);
                double f = kv.Value.Value;
                into[kv.Key] = new Color32(Shade(t.r, f), Shade(t.g, f), Shade(t.b, f), 255);
            }
        }

        /// <summary>ArtGen's core.shade for f &lt;= 1: int(v * f).</summary>
        static byte Shade(byte v, double f) { return (byte)(int)(v * f); }
        static int Pack(byte r, byte g, byte b) { return (r << 16) | (g << 8) | b; }

        static Color32 Parse(string hex)
        {
            int v = Convert.ToInt32(hex.Substring(1, 6), 16);
            return new Color32((byte)(v >> 16), (byte)(v >> 8), (byte)v, 255);
        }
    }
}
