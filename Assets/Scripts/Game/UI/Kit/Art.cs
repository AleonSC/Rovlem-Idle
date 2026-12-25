using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Loads sprites from Resources/Art/&lt;Folder&gt;/&lt;id&gt;.png (made by Tools/ArtGen/artgen.py) and builds
    /// pixel-art elements. Art is 32x32: show it at 32, 64 or 96 px so pixels stay even.
    /// Anything without a sprite falls back to coloured initials, so new content works before its art exists.
    /// </summary>
    public static class Art
    {
        public const int Px1 = 32, Px2 = 64, Px3 = 96;
        /// <summary>folder -> id -> texture (null when there is none), so a cached lookup builds no key string.</summary>
        static readonly Dictionary<string, Dictionary<string, Texture2D>> cache = new Dictionary<string, Dictionary<string, Texture2D>>();

        /// <summary>Static caches survive play mode when domain reload is off: start each run clean.</summary>
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetCache() { cache.Clear(); feet.Clear(); }

        /// <summary>texture -> the blank rows under its drawing.</summary>
        static readonly Dictionary<Texture2D, int> feet = new Dictionary<Texture2D, int>();

        /// <summary>The blank rows under what a picture draws. Only for art PixelArtImporter makes readable (Items, Upgrades, Hall);
        /// 1, the usual, when it can't be read.</summary>
        static int BlankRows(Texture2D tex)
        {
            int rows;
            if (feet.TryGetValue(tex, out rows)) return rows;
            rows = 1;
            if (tex.isReadable)
            {
                var px = tex.GetPixels32(); // rows run bottom up
                for (int i = 0; i < px.Length; i++)
                    if (px[i].a >= 40) { rows = i / tex.width; break; }
            }
            return feet[tex] = rows;
        }

        public static Texture2D Load(string folder, string id)
        {
            if (string.IsNullOrEmpty(id)) return null;
            Dictionary<string, Texture2D> byId;
            if (!cache.TryGetValue(folder, out byId)) cache[folder] = byId = new Dictionary<string, Texture2D>();
            Texture2D tex;
            if (byId.TryGetValue(id, out tex)) return tex;
            tex = Resources.Load<Texture2D>("Art/" + folder + "/" + id);
            if (tex != null) tex.filterMode = FilterMode.Point; // in case the importer rule didn't run
            if (tex != null && PlayerLook.IsPlayerArt(folder, id)) tex = PlayerLook.Dress(tex, folder, id); // the character customizer's outfit and colours
            byId[id] = tex;
            return tex;
        }

        /// <summary>Takes a big texture out of memory (LoopSheets). Nothing may show it any more; the next Load loads it again.</summary>
        public static void Unload(string folder, string id)
        {
            Dictionary<string, Texture2D> byId;
            Texture2D tex;
            if (!cache.TryGetValue(folder, out byId) || !byId.TryGetValue(id, out tex)) return;
            byId.Remove(id);
            if (tex != null) Resources.UnloadAsset(tex);
        }

        public static Texture2D Item(string id) { return Load("Items", id); }
        public static Texture2D Monster(string id) { return Load("Monsters", id); }
        public static Texture2D Skill(string id) { return Load("Skills", id); }
        /// <summary>A dungeon's small picture: a cave mouth with eyes in it (its spot on the map is too small to read in a well).</summary>
        public static Texture2D DungeonIcon { get { return Skill("dungeon"); } }
        /// <summary>A dungeon's place (or a combat area's), painted: crop it to its middle.</summary>
        public static Texture2D PlaceView(string id) { return Load("CombatBackdrops", id); }
        public static Texture2D Character(string id) { return Load("Characters", id); }
        /// <summary>Skill tree talents share one icon per effect (Tools/ArtGen "Talents").</summary>
        public static Texture2D Talent(TalentEffect effect) { return Load("Talents", Talents.IconId(effect)); }
        public static Texture2D Ability(string id) { return Load("Abilities", id); }

        /// <summary>Tools have their own sprite; the rest share one per line (<see cref="UpgradeDef.SharedArt"/>, Tools/ArtGen).</summary>
        public static Texture2D Upgrade(UpgradeDef u)
        {
            var art = UpgradeDef.SharedArt(u);
            if (art != null) return Load("Upgrades", art);
            return Load("Upgrades", u.Id);
        }

        /// <summary>Gathering nodes have their own sprite; recipes show their first output.</summary>
        public static Texture2D Node(NodeDef node)
        {
            var tex = Load("Nodes", node.Id);
            if (tex == null && node.Outputs.Count > 0) tex = Item(node.Outputs[0].ItemId);
            return tex;
        }

        /// <summary>The sprite for a wiki entry (item, skill, node, monster, pet, upgrade), or null. Nodes are looked up
        /// in every skill, so callers only need the node id.</summary>
        public static Texture2D ForWiki(GameContent content, WikiKind kind, string id)
        {
            switch (kind)
            {
                case WikiKind.Item: return Item(id);
                case WikiKind.Skill: return Skill(id);
                case WikiKind.Monster: return Monster(id);
                case WikiKind.Pet: return Load("Pets", id);
                case WikiKind.Quest: return Load("Quests", id);
                case WikiKind.Topic:
                    if (id == Wiki.ProficiencyTopic) return Load("Ui", "icon_proficiency");
                    var ts = Wiki.TopicSkill(content, id);
                    return ts != null ? Skill(ts) : null;
                case WikiKind.Node:
                    foreach (var s in content.SkillList) { var n = s.Node(id); if (n != null) return Node(n); }
                    return null;
                case WikiKind.Upgrade:
                    var u = content.Upgrade(id);
                    return u != null ? Upgrade(u) : null;
            }
            return null;
        }

        /// <summary>A px-sized sprite element, or an initials label if there's no texture. px 0: size comes from USS.</summary>
        public static VisualElement Sprite(Texture2D tex, int px, string fallbackName, params string[] classes)
        {
            var e = Ui.Div(classes);
            e.AddToClassList("sprite");
            if (px > 0)
            {
                e.style.width = px;
                e.style.height = px;
            }
            if (tex != null) e.style.backgroundImage = new StyleBackground(tex);
            else
            {
                e.AddToClassList("sprite-missing");
                e.Add(Ui.Text(Theme.Initials(fallbackName), "sprite-initials"));
            }
            return e;
        }

        /// <summary>Stands pictures of <paramref name="tex"/> on a shelf by what is drawn, not by the picture's edge: a box over the
        /// whole parent (which must be as tall as the picture), lowered or raised so every drawing's foot is on the same line,
        /// the one a picture with the usual one blank row under it stands on. Put the picture and its shadow in it. For pictures
        /// swapped later (<see cref="Set"/>), <see cref="Stand"/> moves the box again.</summary>
        public static VisualElement Standing(Texture2D tex, params VisualElement[] pictures)
        {
            var box = Ui.Div("standing");
            box.pickingMode = PickingMode.Ignore;
            Stand(box, tex);
            foreach (var p in pictures) box.Add(p);
            return box;
        }

        /// <summary>Moves a <see cref="Standing"/> box to suit <paramref name="tex"/>.</summary>
        public static void Stand(VisualElement box, Texture2D tex)
        {
            if (tex != null) box.style.translate = new Translate(0, Length.Percent(100f * (BlankRows(tex) - 1) / tex.height));
        }

        /// <summary>A sprite element with nothing in it yet, for icons filled in later with <see cref="Set"/>
        /// (no initials placeholder).</summary>
        public static VisualElement Slot(int px, params string[] classes)
        {
            var e = Ui.Div(classes);
            e.AddToClassList("sprite");
            if (px > 0)
            {
                e.style.width = px;
                e.style.height = px;
            }
            return e;
        }

        /// <summary>Swap an existing sprite element's texture (cheap no-op when unchanged).</summary>
        public static void Set(VisualElement e, Texture2D tex)
        {
            if (e.userData == (object)tex) return;
            e.userData = tex;
            e.style.backgroundImage = tex != null ? new StyleBackground(tex) : new StyleBackground(StyleKeyword.None);
        }

        /// <summary>Rounded dark tile with a coloured bottom edge holding a 2x sprite (panel headers, cards).</summary>
        public static VisualElement Badge(Texture2D tex, string fallbackName, Color edge, string extraClass = null)
        {
            var b = Badge(tex, fallbackName, (string)null, extraClass);
            b.style.borderBottomColor = edge;
            return b;
        }

        /// <summary>Badge whose edge colour comes from a USS tone class ("tone-gold", "tone-danger", ...).</summary>
        public static VisualElement Badge(Texture2D tex, string fallbackName, string tone, string extraClass = null)
        {
            var b = Ui.Div("badge");
            if (tone != null) b.AddToClassList(tone);
            if (extraClass != null) b.AddToClassList(extraClass);
            b.Add(Sprite(tex, Px2, fallbackName));
            return b;
        }
    }
}
