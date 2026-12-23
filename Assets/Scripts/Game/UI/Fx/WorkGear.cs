using System;
using System.Collections.Generic;
using UnityEngine;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// What you wear for a skill, shown while you work at it: its skilling outfit, its gloves and Thieving's stealth gear,
    /// from that skill's gear set (<see cref="GearSets.Holds"/>). Only over the default outfit: an Appearance outfit you
    /// picked is shown instead. <see cref="PlayerLook"/> paints it onto the player's work clips.
    /// Art (Tools/ArtGen art/worn/at_work.py): Art/WorkGear/&lt;item&gt;/&lt;clip&gt;, for the clips of the item's own
    /// skill. A skilling outfit's is the whole clip redrawn; the other pieces' hold only the pixels they change (alpha 1
    /// clears one) and are laid on top in <see cref="Layers"/>' order.
    /// </summary>
    static class WorkGear
    {
        /// <summary>The pieces laid over a clip, in order.</summary>
        static readonly EquipSlot[] Layers = { EquipSlot.Legs, EquipSlot.Boots, EquipSlot.Body, EquipSlot.Cape, EquipSlot.Head, EquipSlot.Gloves };

        const int BodyLayer = 2;

        sealed class Set
        {
            /// <summary>Outfit: the skill's own; it has every clip of the skill's, so it says whose a clip is. Clip: the skill's main clip.</summary>
            public string Skill, Outfit, Clip;
            public readonly string[] Worn = new string[Layers.Length];
            /// <summary>Changed: in the last Sync. Any: it has something to show.</summary>
            public bool Changed, Any;
        }

        static readonly List<Set> sets = new List<Set>();
        static GameContent content;
        /// <summary>The skill you're at.</summary>
        static string working;
        /// <summary>"&lt;item&gt;/&lt;clip&gt;" -> its art (null when there is none).</summary>
        static readonly Dictionary<string, Texture2D> art = new Dictionary<string, Texture2D>();
        /// <summary>Clip -> the set it was last painted with.</summary>
        static readonly Dictionary<string, Set> painted = new Dictionary<string, Set>();
        static readonly List<Texture2D> found = new List<Texture2D>();

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetStatics() { sets.Clear(); content = null; working = null; art.Clear(); painted.Clear(); found.Clear(); }

        /// <summary>Read what each skill's gear set has and the skill you're at. True when either changed since the last call:
        /// then ask <see cref="Changed"/> about each clip.</summary>
        public static bool Sync(Game game)
        {
            bool changed = false;
            if (game == null)
            {
                foreach (var set in sets)
                {
                    set.Changed = set.Any = false;
                    for (int i = 0; i < Layers.Length; i++) if (set.Worn[i] != null) { set.Worn[i] = null; set.Changed = changed = true; }
                }
                return changed;
            }
            if (game.Content != content)
            {
                content = game.Content;
                sets.Clear();
                foreach (var it in content.ItemList) if (it.Outfit != null) sets.Add(new Set { Skill = it.Outfit.SkillId, Outfit = it.Id, Clip = "player_" + content.Skill(it.Outfit.SkillId).Verb });
                changed = true;
            }
            var at = game.CurrentAction as SkillAction;
            string now = at != null ? at.Skill.Id : null;
            changed |= now != working;
            working = now;
            foreach (var set in sets)
            {
                set.Changed = set.Any = false;
                for (int i = 0; i < Layers.Length; i++)
                {
                    var id = GearSets.Holds(game.State, set.Skill, Layers[i]);
                    set.Any |= id != null;
                    if (id == set.Worn[i]) continue;
                    set.Worn[i] = id;
                    set.Changed = true;
                }
                changed |= set.Changed;
            }
            return changed;
        }

        /// <summary>True if this clip needs painting again: another set shows on it, or its set changed in the last <see cref="Sync"/>.</summary>
        public static bool Changed(string clip)
        {
            Set now = Of(clip), was;
            painted.TryGetValue(clip, out was);
            return now != was || now != null && now.Changed;
        }

        /// <summary>Painting this clip starts here: your skilling outfit's own drawing of it, or null (none worn, or not a work clip).</summary>
        public static Texture2D Outfit(string clip, int width, int height)
        {
            var set = painted[clip] = Of(clip);
            return set == null || set.Worn[BodyLayer] != set.Outfit ? null : Find(set.Outfit, clip, width, height);
        }

        /// <summary>The other pieces' overlays for this clip, bottom to top. The list is reused by the next call.</summary>
        public static List<Texture2D> Pieces(string clip, int width, int height)
        {
            found.Clear();
            var set = Of(clip);
            if (set == null) return found;
            foreach (var id in set.Worn)
            {
                if (id == null || id == set.Outfit) continue;
                var tex = Find(id, clip, width, height);
                if (tex != null) found.Add(tex);
            }
            return found;
        }

        /// <summary>The set that shows on a clip. Two skills can share one (Farming mends fences with the builder's): the skill
        /// you're at has it, else the one it's named for. Null when none with something in it has the clip (and no art is loaded).</summary>
        static Set Of(string clip)
        {
            bool any = false;
            foreach (var set in sets) any |= set.Any && Owns(set, clip);
            if (!any) return null;
            Set best = null;
            int most = -1;
            foreach (var set in sets)
            {
                int rank = set.Skill == working ? 2 : clip.StartsWith(set.Clip, StringComparison.Ordinal) ? 1 : 0;
                if (rank <= most || !Owns(set, clip)) continue;
                most = rank;
                best = set;
            }
            return best;
        }

        static bool Owns(Set set, string clip) { return Load(set.Outfit, clip) != null; }

        /// <summary>The art if it's readable and the clip's size.</summary>
        static Texture2D Find(string item, string clip, int width, int height)
        {
            var tex = Load(item, clip);
            return tex != null && tex.isReadable && tex.width == width && tex.height == height ? tex : null;
        }

        static Texture2D Load(string item, string clip)
        {
            string key = item + "/" + clip;
            Texture2D tex;
            if (!art.TryGetValue(key, out tex)) art[key] = tex = Resources.Load<Texture2D>("Art/WorkGear/" + key);
            return tex;
        }
    }
}
