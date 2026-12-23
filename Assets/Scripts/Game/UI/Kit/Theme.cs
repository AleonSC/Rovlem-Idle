using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Colours keyed by content (skills, item categories). The fixed palette (gold, danger, good, steel)
    /// lives only in Lemrov.uss: use the tone-* classes for it.
    /// </summary>
    public static class Theme
    {
        static readonly Dictionary<string, Color> skillColors = new Dictionary<string, Color>();

        /// <summary>A skill's colour, from <see cref="SkillDef.Color"/> in ContentDb (gold if unknown).</summary>
        public static Color Skill(string skillId)
        {
            Color c;
            if (skillColors.TryGetValue(skillId ?? "", out c)) return c;
            var runner = GameRunner.Instance;
            var skill = runner != null && runner.Content != null ? runner.Content.Skill(skillId) : null;
            c = Hex(skill != null && skill.Color != null ? skill.Color : SkillDef.DefaultColor);
            if (skill != null) skillColors[skillId] = c;
            return c;
        }

        /// <summary>A skill's colour on paper (<see cref="SkillDef.Ink"/>): graph areas and XP bars in a book.</summary>
        public static Color Ink(SkillDef skill) { return Hex(skill.Ink); }

        /// <summary>USS tone class for an item category ("tone-cat-food"): the tile behind an item without art.</summary>
        public static string Category(ItemCategory cat)
        {
            return "tone-cat-" + cat.ToString().ToLowerInvariant();
        }

        /// <summary>Two-letter placeholder icon text until item art exists ("Oak Logs" -> "OL").</summary>
        public static string Initials(string name)
        {
            if (string.IsNullOrEmpty(name)) return "?";
            var parts = name.Split(' ');
            if (parts.Length == 1) return name.Substring(0, Math.Min(2, name.Length));
            return parts[0].Substring(0, 1) + parts[parts.Length - 1].Substring(0, 1);
        }

        /// <summary>The colour with its alpha scaled by <paramref name="alpha"/> (clamped 0..1), for drawn effects.</summary>
        public static Color With(Color c, float alpha) { return new Color(c.r, c.g, c.b, c.a * Mathf.Clamp01(alpha)); }

        public static Color Hex(string hex)
        {
            hex = hex.TrimStart('#');
            int v = Convert.ToInt32(hex, 16);
            return new Color(((v >> 16) & 255) / 255f, ((v >> 8) & 255) / 255f, (v & 255) / 255f, 1f);
        }
    }
}
