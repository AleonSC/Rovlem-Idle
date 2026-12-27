using System;
using System.Collections.Generic;
using System.Globalization;
using Lemrov.Util;

namespace Lemrov
{
    public enum WikiKind { Item, Skill, Node, Monster, Pet, Upgrade, Quest, Topic }

    /// <summary>One searchable thing: an item, skill, node/recipe, monster, pet or shop upgrade.</summary>
    public sealed class WikiEntry
    {
        public WikiKind Kind;
        public string Id;
        public string Name;
        /// <summary>Short line under the name in results ("Resource · Mining", "Smithing recipe").</summary>
        public string Subtitle;
        /// <summary>Skill for colouring, or null.</summary>
        public string SkillId;
        /// <summary>Extra lower-case words search matches on (category, skills, monsters, uses).</summary>
        public string Keywords;
        internal string NameLower;
        internal string[] NameWords;
    }

    /// <summary>One row on a page; Link makes it open another entry.</summary>
    public sealed class WikiLine
    {
        public string Label;
        public string Value;
        public WikiEntry Link;
        /// <summary>Highlight (good = owned/found, bad = locked/missing), for the UI's colours.</summary>
        public int Tone;
        /// <summary>The same stat with no bonuses (level, proficiency or shop), shown under a "Current …" row for comparison; or null.</summary>
        public string Base;
        /// <summary>A "Where to get it" row for a node the player can go to now (<see cref="Wiki.CanVisit"/>): clicking it
        /// goes to that node on its skill page instead of opening its wiki page.</summary>
        public bool Visit;
        public WikiLine(string label, string value, WikiEntry link = null, int tone = 0) { Label = label; Value = value; Link = link; Tone = tone; }
    }

    /// <summary>A small icon and number beside a hover card's name: sell price, bank count, proficiency, kills, cost, reward.
    /// <see cref="Icon"/> is one of the <see cref="WikiIcons"/> names; the UI picks the sprite.</summary>
    public sealed class WikiChip
    {
        public string Icon;
        public string Text;
        public int Tone;
        /// <summary>Opens that page when clicked (wiki pages only); with no <see cref="Icon"/>, its sprite is the chip's icon.</summary>
        public WikiEntry Link;
        public WikiChip(string icon, string text, int tone = 0, WikiEntry link = null) { Icon = icon; Text = text; Tone = tone; Link = link; }
    }

    public static class WikiIcons
    {
        public const string Coins = "coins", Bank = "bank", Proficiency = "proficiency", Kills = "kills", Xp = "xp";
    }

    /// <summary>A boxed number on a hover card with a short label under it ("+4" / "defence").</summary>
    public sealed class WikiStat
    {
        public string Value;
        public string Label;
        public int Tone;
        public WikiStat(string value, string label, int tone = 0) { Value = value; Label = label; Tone = tone; }
    }

    /// <summary>A progress bar on a hover card (an achievement's progress).</summary>
    public sealed class WikiProgress
    {
        public string Label;
        public double Current, Target;
        public WikiProgress(string label, double current, double target) { Label = label; Current = current; Target = target; }
        public double Fraction { get { return Target <= 0 ? 1 : Math.Max(0, Math.Min(1, Current / Target)); } }
    }

    public sealed class WikiSection
    {
        public string Title;
        public readonly List<WikiLine> Lines = new List<WikiLine>();
        /// <summary>Hover cards: numbers shown as boxes above the section's lines.</summary>
        public readonly List<WikiStat> Stats = new List<WikiStat>();
        public WikiSection(string title) { Title = title; }
        public WikiSection Add(string label, string value, WikiEntry link = null, int tone = 0) { Lines.Add(new WikiLine(label, value, link, tone)); return this; }
    }

    public sealed class WikiPage
    {
        public WikiEntry Entry;
        /// <summary>One or two sentences describing it.</summary>
        public string Summary;
        /// <summary>Wiki pages: the thing's line of flavour (Descriptions), or null.</summary>
        public string Flavour;
        /// <summary>The summary only repeats what the page shows anyway ("Logs is a resource item.").</summary>
        internal bool PlainSummary;
        /// <summary>The summary to print under the flavour line, or null when the flavour says enough.</summary>
        public string Rules { get { return PlainSummary && Flavour != null ? null : Summary; } }
        /// <summary>Line under the name; null = the entry's subtitle. Item hover cards set just the category.</summary>
        public string Subtitle;
        public readonly List<WikiSection> Sections = new List<WikiSection>();
        /// <summary>Hover cards: chips beside the name. Node pages: a row of chips under the name (skill, level, xp, proficiency xp).</summary>
        public readonly List<WikiChip> Chips = new List<WikiChip>();
        /// <summary>Hover cards: one boxed line under the stats (a requirement, found / owned), or null.
        /// Label on the left, Value (may be empty) on the right; Tone colours it.</summary>
        public WikiLine Notice;
        /// <summary>Hover cards: a progress bar, or null.</summary>
        public WikiProgress Progress;

        internal WikiSection NewSection(string title)
        {
            var s = new WikiSection(title);
            Sections.Add(s);
            return s;
        }
    }
}
