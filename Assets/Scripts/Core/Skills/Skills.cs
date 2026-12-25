using System;
using System.Collections.Generic;
using Lemrov.Util;

namespace Lemrov
{
    public enum SkillKind
    {
        /// <summary>Nodes produce items from nothing (woodcutting, mining, fishing).</summary>
        Gathering,
        /// <summary>Nodes turn input items into output items (smithing, cooking).</summary>
        Processing,
        /// <summary>No nodes; trained by fighting (melee, ranged, magic, hitpoints).</summary>
        Combat,
        /// <summary>No nodes; trained by finishing quest steps (Questing).</summary>
        Quest,
    }

    /// <summary>Ids the code relies on directly. Everything else is data.</summary>
    public static class SkillIds
    {
        /// <summary>Melee: one skill for accuracy, max hit and evasion (was Attack, Strength and Defence before save v4).</summary>
        public const string Melee = "melee";
        /// <summary>Archery (bows) and Sorcery (staves): the other two combat styles (CombatStyle.cs).</summary>
        public const string Ranged = "ranged";
        public const string Magic = "magic";
        public const string Hitpoints = "hitpoints";
        /// <summary>Trained only by quests (Quests.cs); its level opens later quests.</summary>
        public const string Questing = "questing";
        /// <summary>Trained by defeating what a poster wants (Slayer.cs).</summary>
        public const string Slayer = "slayer";
        /// <summary>Its work scene has its own mine (WorkScene, MineStrip).</summary>
        public const string Mining = "mining";
    }

    /// <summary>A skill's goods going to another skill (<see cref="SkillDef.Feeds"/>): which skill, and what ("logs").</summary>
    public sealed class SkillLink
    {
        public readonly string SkillId;
        public readonly string What;
        public SkillLink(string skillId, string what) { SkillId = skillId; What = what; }
    }

    public sealed class SkillDef
    {
        public string Id { get; set; }
        public string Name { get; set; }
        public SkillKind Kind { get; set; }
        public readonly List<NodeDef> Nodes = new List<NodeDef>();

        // ---- Presentation (plain data; the Unity layer reads it). Validate() requires each one. ----
        /// <summary>What the skill is, in a sentence or two of broad strokes for the skill's About window: no numbers,
        /// no controls ("click ..."), no exact rules. Those go in <see cref="HowTo"/>.</summary>
        public string About { get; set; }
        /// <summary>One more line of flavour under <see cref="About"/> (shown dimmer). Same rules.</summary>
        public string Flavor { get; set; }
        /// <summary>How the skill works in detail (rules, sources, controls): the wiki skill page's summary.</summary>
        public string HowTo { get; set; }
        /// <summary>Skills this one's goods go to, with what ("logs"): the About window's "Feeds into". The reverse
        /// ("Uses") is <see cref="GameContent.SkillsFeeding"/>. The ContentWiredIn test checks each link is real.</summary>
        public readonly List<SkillLink> Feeds = new List<SkillLink>();
        public SkillDef Feed(string skillId, string what) { Feeds.Add(new SkillLink(skillId, what)); return this; }
        /// <summary>UI colour, "#rrggbb": badges, XP bars, card edges.</summary>
        public string Color { get; set; }
        /// <summary><see cref="Color"/> made darker, to read on paper (Statistics' book: its graph and XP bars), "#rrggbb".
        /// At least 3:1 against the page (the "Skill inks" test).</summary>
        public string Ink { get; set; }
        /// <summary>What the UI uses for a skill it doesn't know (gold).</summary>
        public const string DefaultColor = "#d9ad55";
        /// <summary>Non-combat: work-scene clip verb, "player_&lt;verb&gt;" in Anim (anim.py SKILL_VERB).</summary>
        public string Verb { get; set; }
        /// <summary>Non-combat: scene caption "Click to &lt;phrase&gt;&lt;node name&gt;" ("chop the ").</summary>
        public string Phrase { get; set; }
        /// <summary>Non-combat: sound effect per completed action, Resources/Audio/Sfx/&lt;sound&gt;.wav (soundgen.py).</summary>
        public string Sound { get; set; }
        /// <summary>Scene targets get used up and come back (trees, rocks): nodes need deplete/empty/respawn clips.</summary>
        public bool Depletes { get; set; }
        /// <summary>What the skill's foreman is called ("First Mate" at sea). Shop, foreman card, scene, wiki and toasts use it.</summary>
        public string ForemanTitle { get; set; }
        /// <summary>ForemanTitle for mid-sentence use: "first mate", "foreman".</summary>
        public string ForemanWord { get { return ForemanTitle.ToLowerInvariant(); } }
        /// <summary>
        /// The skill's career (Ranks.cs): empty, or exactly three steps, apprentice to master. You start at the first;
        /// each later one is claimed at its level with a workplace made by another skill. Nodes need their
        /// <see cref="NodeDef.Rank"/>, and hiring workers (and a foreman) needs the last rank.
        /// </summary>
        public readonly List<RankDef> Ranks = new List<RankDef>();
        public bool HasRanks { get { return Ranks.Count > 0; } }

        public SkillDef() { ForemanTitle = "Foreman"; }

        /// <summary>
        /// Farming: the skill's nodes are plots (<see cref="NodeDef.Plot"/>) that grow on their own while you do
        /// anything else, and are harvested when ripe (Game.Farm.cs). Never an action you start.
        /// </summary>
        public bool HasPlots
        {
            get
            {
                // Asked many times per action (gloves, jewellery, outfits): worked out once, again only after a
                // node is added or a node's Plot flag changes (NodeDef.Plot tells its skill).
                if (plotsKnownFor != Nodes.Count)
                {
                    hasPlots = false;
                    for (int i = 0; i < Nodes.Count; i++) if (Nodes[i].Plot) hasPlots = true;
                    plotsKnownFor = Nodes.Count;
                }
                return hasPlots;
            }
        }

        bool hasPlots;
        int plotsKnownFor = -1;

        /// <summary>A node's <see cref="NodeDef.Plot"/> or <see cref="NodeDef.Animal"/> changed: work <see cref="HasPlots"/> and <see cref="HasPens"/> out again.</summary>
        internal void PlotsChanged() { plotsKnownFor = -1; pensKnownFor = -1; }

        /// <summary>
        /// Husbandry: some of the skill's nodes are animals (<see cref="NodeDef.Animal"/>) kept in pens, harvested on
        /// their own every few minutes (Game.Pens.cs). Never an action you start.
        /// </summary>
        public bool HasPens
        {
            get
            {
                if (pensKnownFor != Nodes.Count)
                {
                    hasPens = false;
                    for (int i = 0; i < Nodes.Count; i++) if (Nodes[i].Animal) hasPens = true;
                    pensKnownFor = Nodes.Count;
                }
                return hasPens;
            }
        }

        bool hasPens;
        int pensKnownFor = -1;

        public RankDef AddRank(RankDef rank)
        {
            rank.Index = Ranks.Count;
            Ranks.Add(rank);
            return rank;
        }

        public NodeDef AddNode(NodeDef node)
        {
            node.SkillId = Id;
            node.Owner = this;
            Nodes.Add(node);
            return node;
        }

        /// <summary>
        /// Quest-only nodes (a quest's Node steps): kept out of <see cref="Nodes"/> so dailies, the completion log,
        /// achievements and the art checks for normal nodes skip them. <see cref="Node"/> still finds them, so actions,
        /// saves and the queue work as usual.
        /// </summary>
        public readonly List<NodeDef> QuestNodes = new List<NodeDef>();

        public NodeDef AddQuestNode(NodeDef node)
        {
            node.SkillId = Id;
            QuestNodes.Add(node);
            return node;
        }

        /// <summary>A node or quest node by id, or null.</summary>
        public NodeDef Node(string nodeId)
        {
            if (nodeId == null) return null;
            // A dictionary built from the lists (rebuilt if a node was added since): the first node with an id wins,
            // normal nodes before quest nodes, as a scan would find them.
            if (byIdFor != Nodes.Count + QuestNodes.Count)
            {
                byId.Clear();
                foreach (var n in Nodes) if (n.Id != null && !byId.ContainsKey(n.Id)) byId[n.Id] = n;
                foreach (var n in QuestNodes) if (n.Id != null && !byId.ContainsKey(n.Id)) byId[n.Id] = n;
                byIdFor = Nodes.Count + QuestNodes.Count;
            }
            NodeDef node;
            return byId.TryGetValue(nodeId, out node) ? node : null;
        }

        readonly Dictionary<string, NodeDef> byId = new Dictionary<string, NodeDef>();
        int byIdFor = -1;
    }

    /// <summary>
    /// One thing to do inside a skill: a tree, a rock, a recipe. Inputs are taken from the
    /// bank each action (this is how skills feed each other: mining ore -> smithing bars).
    /// </summary>
    public sealed class NodeDef
    {
        public string Id { get; set; }
        public string SkillId { get; set; }
        public string Name { get; set; }
        /// <summary>One short line of flavour for the hover card (<see cref="Descriptions"/>; recipes use their output's).</summary>
        public string Description { get; set; }
        public int LevelRequired { get; set; }
        /// <summary>Skills with ranks: the rank (index into SkillDef.Ranks) needed as well as the level. 0 = from the start.</summary>
        public int Rank { get; set; }
        public double ActionSeconds { get; set; }
        public double Xp { get; set; }
        /// <summary>Proficiency XP per action; 0 means use the default (ActionSeconds-based).</summary>
        public double ProficiencyXp { get; set; }
        public readonly List<ItemStack> Inputs = new List<ItemStack>();
        public readonly List<Drop> Outputs = new List<Drop>();
        /// <summary>Heading the skill panel files this node under ("Bronze"); null for none. All of a skill's nodes have one, or none do.</summary>
        public string Group { get; set; }
        /// <summary>
        /// The work-scene verb for this node when it differs from its skill's (Sailing's Skipper voyages: "steer", you
        /// at the tiller of your own skiff; Farming's chores: weeding, sifting, hauling water...; Crafting's, Fletching's, Inscription's and Cooking's kinds of work, ContentDb.CraftVerb, FletchScenes,
        /// ScribeVerb, CookVerb; Devotion's pyres and incense). "ship": the node has its own clips of the whole ship with the hired crew on
        /// board (Sailing's Captain voyages). Null: the skill's <see cref="SkillDef.Verb"/>. Display only.
        /// </summary>
        public string SceneVerb { get; set; }
        /// <summary>Pickpocket target (Thieving): success roll, Stature lost and stun on failure. Null for normal nodes.</summary>
        public TheftDef Theft;
        /// <summary>Foraging plant: chance of junk instead of the plant, shrinking with proficiency. Null for normal nodes.</summary>
        public ForageDef Forage;
        /// <summary>Hunter beast: the one item it likes as bait, for quicker catches when ticked (Bait.cs). Null for other nodes.</summary>
        public string Bait;
        /// <summary>Hunter beast: the drop it gives only once in hundreds of catches (one of its Outputs), shown in gold on its card, or null.</summary>
        public string RareFind;
        /// <summary>Cooking: a food recipe that may burn into Burnt Food (Burning.cs). Teas don't.</summary>
        public bool Burns;
        /// <summary>Farming's Sift Weeds: its seeds follow the crops you can plant (Sifting.cs), not Outputs.</summary>
        public bool SiftsSeeds;
        /// <summary>Cooking's Butchery: the Husbandry animal this recipe butchers (its plain kind; its rare variant is the
        /// second material, giving double). Outputs[0] is the meat, which can come double (Butchery.cs). Null for most nodes.</summary>
        public string Butchers;
        /// <summary>Cartography: the terrain this node charts on the world map (Cartography.cs). Null for normal nodes.</summary>
        public SurveyDef Survey;
        /// <summary>
        /// Farming plot: once planted with a <see cref="Seed"/> it grows by itself over ActionSeconds (the grow time),
        /// whatever you're doing, and waits ripe until harvested (Game.Harvest; hired farmhands harvest theirs). Can't
        /// be started as an action or queued. Rules in Game.Farm.cs.
        /// </summary>
        public bool Plot
        {
            get { return plot; }
            set { plot = value; if (Owner != null) Owner.PlotsChanged(); }
        }
        bool plot;
        /// <summary>The skill this node was added to (<see cref="SkillDef.AddNode"/>), told when <see cref="Plot"/> changes.</summary>
        internal SkillDef Owner;
        /// <summary>Farming plot: the seed item planting it uses up (one per crop; seeds are loot). Null for other nodes.</summary>
        public string Seed;
        /// <summary>Farming plot: the tier of plots it grows in (GameRules.FarmPlotTier: 0 beds, 1 herb planters, 2 fruit trees).</summary>
        public int PlotTier;
        /// <summary>Farming plot: planted once, it grows again after every harvest (a fruit tree) until uprooted.</summary>
        public bool Perennial;
        /// <summary>
        /// Husbandry animal: bought as its <see cref="Stock"/> item and put in a pen slot of its <see cref="PenTier"/>,
        /// where its needs (fed, fun, clean) fall over time and care raises them. Every
        /// <see cref="GameRules.PenHarvestSeconds"/> the pens are harvested: each animal gives its outputs' Min (and its
        /// Xp) times its pen's happiness. Can't be started as an action or queued. Rules in Game.Pens.cs.
        /// </summary>
        public bool Animal
        {
            get { return animal; }
            set { animal = value; if (Owner != null) Owner.PlotsChanged(); }
        }
        bool animal;
        /// <summary>Husbandry animal: the item it is bought as (the shop) and put in a pen from. Null for other nodes.</summary>
        public string Stock;
        /// <summary>Husbandry animal: the crop feeding it uses up (one per Feed). Null for other nodes.</summary>
        public string Feed;
        /// <summary>Husbandry animal: the pen it lives in (GameRules.PenTier: 0 small, 1 medium, 2 large).</summary>
        public int PenTier;
        /// <summary>Husbandry: a rare variant's plain animal (only bred, never sold), or null. The plain one names its rare in <see cref="Rare"/>.</summary>
        public string RareOf;
        /// <summary>Husbandry: the plain animal's rare variant (bred in the breeding pen), or null.</summary>
        public string Rare;
        /// <summary>
        /// Recipes the player can make from one of several materials (Inscription: any bark). Inputs[0] is that
        /// slot and holds the first option; the player picks another with <c>Game.SetMaterial</c>. Every output is
        /// multiplied by the picked material's Yield. Empty for normal nodes.
        /// </summary>
        public readonly List<MaterialOption> Materials = new List<MaterialOption>();
        /// <summary>Quest-only node (<see cref="SkillDef.QuestNodes"/>): the quest it belongs to. No proficiency, no shop speed.</summary>
        public string QuestId { get; set; }
        /// <summary>Normal node that opens only once this quest is done (a quest reward). Null for most nodes.</summary>
        public string RequiresQuest { get; set; }
        /// <summary>
        /// A hidden node (Cartography): found by charting this one map tile, and shown nowhere before that
        /// (<see cref="Cartography.Known"/>). <see cref="Cartography.NoTile"/> for most nodes.
        /// </summary>
        public int HiddenTile { get; set; } = Cartography.NoTile;
        public bool Hidden { get { return HiddenTile != Cartography.NoTile; } }
        /// <summary>Gets quicker the longer you stay (<see cref="Settling"/>): the Wild Hive.</summary>
        public bool Settles { get; set; }
        /// <summary>
        /// A supply this node uses up when the bank holds one (Sailing's sea charts): one per action, and the outputs
        /// roll once more, except <see cref="Drop.Cargo"/> (other skills' materials). Null for most nodes. The action
        /// runs without it, just without the extra roll.
        /// </summary>
        public string Supply { get; set; }
        /// <summary>
        /// Devotion pyre: besides its inputs, every burn uses one of the patron god's offerings (Game.Offering) and wins
        /// their favor (Game.Devotion.cs). Read its inputs through Game.Inputs. Null for normal nodes.
        /// </summary>
        public PyreDef Pyre;
        /// <summary>The edge of the world (WorldEdge): this node tries the ice wall or the firmament. None for most nodes.</summary>
        public EdgeSite Edge;
        /// <summary>Construction: a one-time repair of the Abandoned Shack (1..Shack.RepairCount, done in order; Shack.cs). 0 for most nodes.</summary>
        public int Repair;
        /// <summary>Arcana: a well (Wells.cs): each cast fills its store instead of giving items. Null for most nodes.</summary>
        public WellDef Well;

        public NodeDef()
        {
            LevelRequired = 1;
            ActionSeconds = 3;
        }

        /// <summary>How many of its main item one action makes with a material (the picker's "×5").</summary>
        public int Makes(MaterialOption m) { return m.Yield * (Outputs.Count > 0 ? Outputs[0].Min : 1); }

        public double ProficiencyXpPerAction { get { return ProficiencyXp > 0 ? ProficiencyXp : Math.Max(1, ActionSeconds * GameRules.ProficiencyXpPerSecond); } }
    }

    /// <summary>One material a recipe can be made from (NodeDef.Materials), and how many outputs it gives per action.</summary>
    public sealed class MaterialOption
    {
        public readonly string ItemId;
        public readonly int Yield;
        public MaterialOption(string itemId, int yield) { ItemId = itemId; Yield = yield; }
    }

    /// <summary>Saved progress in one skill: skill XP plus proficiency XP per node.</summary>
    public sealed class SkillState
    {
        public readonly string SkillId;
        public double Xp;
        public readonly Dictionary<string, double> ProficiencyXp = new Dictionary<string, double>();

        public SkillState(string skillId) { SkillId = skillId; }

        public int Level { get { return XpTable.LevelForXp(Xp); } }

        public double GetProficiencyXp(string nodeId)
        {
            double xp;
            return ProficiencyXp.TryGetValue(nodeId, out xp) ? xp : 0;
        }

        public int ProficiencyLevel(string nodeId) { return ProficiencyCurve.LevelForXp(GetProficiencyXp(nodeId)); }
    }

    /// <summary>
    /// Node proficiency's own curve, flatter than skills' (<see cref="XpTable"/>): the work to reach a level grows as
    /// ((level − 1) / 98)^<see cref="Steepness"/> of the work to 99, so 25 takes about 12% of it, 50 about 35%, 75 about
    /// 64%. 99 needs the same XP as a skill's 99, so <see cref="GameRules.ProficiencyXpPerSecond"/> reaches it in
    /// <see cref="GameRules.NodeProficiencyHours"/>. Combat styles' proficiency (Abilities) keeps the skill curve.
    /// </summary>
    public static class ProficiencyCurve
    {
        public const int MaxLevel = XpTable.MaxLevel;
        /// <summary>1 would be a straight line (every level the same work); the skill curve doubles every 7 levels.</summary>
        public const double Steepness = 1.5;
        static readonly double[] xpAtLevel = Build();

        static double[] Build()
        {
            var t = new double[MaxLevel + 2];
            double max = XpTable.XpForLevel(MaxLevel);
            for (int lvl = 2; lvl <= MaxLevel; lvl++) t[lvl] = Math.Floor(max * Math.Pow((lvl - 1) / (double)(MaxLevel - 1), Steepness));
            t[MaxLevel + 1] = t[MaxLevel];
            return t;
        }

        public static double XpForLevel(int level)
        {
            if (level <= 1) return 0;
            if (level > MaxLevel) level = MaxLevel;
            return xpAtLevel[level];
        }

        public static int LevelForXp(double xp)
        {
            int lo = 1, hi = MaxLevel;
            while (lo < hi)
            {
                int mid = (lo + hi + 1) / 2;
                if (xpAtLevel[mid] <= xp) lo = mid; else hi = mid - 1;
            }
            return lo;
        }

        /// <summary>0..1 progress from the current level to the next (1 at max level).</summary>
        public static double ProgressToNext(double xp)
        {
            int lvl = LevelForXp(xp);
            if (lvl >= MaxLevel) return 1;
            double a = XpForLevel(lvl), b = XpForLevel(lvl + 1);
            return (xp - a) / (b - a);
        }
    }

    /// <summary>XP curve shared by skills and proficiency (classic idle-MMO curve, 99 max).</summary>
    public static class XpTable
    {
        public const int MaxLevel = 99;
        static readonly double[] xpAtLevel = Build();

        static double[] Build()
        {
            var t = new double[MaxLevel + 2];
            double points = 0;
            for (int lvl = 1; lvl <= MaxLevel; lvl++)
            {
                points += Math.Floor(lvl + 300 * Math.Pow(2, lvl / 7.0));
                t[lvl + 1] = Math.Floor(points / 4);
            }
            return t;
        }

        public static double XpForLevel(int level)
        {
            if (level <= 1) return 0;
            if (level > MaxLevel) level = MaxLevel;
            return xpAtLevel[level];
        }

        public static int LevelForXp(double xp)
        {
            int lo = 1, hi = MaxLevel;
            while (lo < hi)
            {
                int mid = (lo + hi + 1) / 2;
                if (xpAtLevel[mid] <= xp) lo = mid; else hi = mid - 1;
            }
            return lo;
        }

        /// <summary>0..1 progress from the current level to the next (1 at max level).</summary>
        public static double ProgressToNext(double xp)
        {
            int lvl = LevelForXp(xp);
            if (lvl >= MaxLevel) return 1;
            double a = XpForLevel(lvl), b = XpForLevel(lvl + 1);
            return (xp - a) / (b - a);
        }
    }

    /// <summary>
    /// A skill's look by level (the skill page's header and scene): Apprentice below <see cref="Journeyman"/>, then
    /// Journeyman (bronze), then Master (gold) from <see cref="Master"/>.
    /// </summary>
    public static class LevelTier
    {
        public const int Apprentice = 1, Journeyman = 2, Master = 3;
        public const int JourneymanLevel = 40, MasterLevel = 80;
        public static readonly string[] Names = { "", "Apprentice", "Journeyman", "Master" };

        public static int For(int level)
        {
            return level >= MasterLevel ? Master : level >= JourneymanLevel ? Journeyman : Apprentice;
        }
    }

    /// <summary>What a node's proficiency level is worth. All bonuses read from here.</summary>
    public static class Proficiency
    {
        /// <summary>-5% action time at proficiency 25, 50 and 75; -20% at 99.</summary>
        public static double ActionTimeMultiplier(int proficiencyLevel)
        {
            if (proficiencyLevel >= 99) return 0.80;
            return 1.0 - 0.05 * (proficiencyLevel / 25);
        }

        /// <summary>Gathering only: extra resource chance from node proficiency (GameRules.ExtraPerProficiency a level above 1,
        /// +9.8% at 99). Recipes get <see cref="PreserveChance"/> instead.</summary>
        public static double ExtraChance(int proficiencyLevel) { return Math.Max(0, proficiencyLevel - 1) * GameRules.ExtraPerProficiency; }

        /// <summary>Processing only: chance to keep the inputs, from proficiency 50 (GameRules.PreservePerProficiency a
        /// level, 5% at 99).</summary>
        public static double PreserveChance(int proficiencyLevel)
        {
            return proficiencyLevel < 50 ? 0 : (proficiencyLevel - 49) * GameRules.PreservePerProficiency;
        }

        /// <summary>Levels where a step bonus unlocks (action time; keeping materials starts at 50).</summary>
        public static readonly int[] Milestones = { 25, 50, 75, 99 };

        /// <summary>Nodes that count toward a skill's overall proficiency (shack repairs are done once, so they don't).</summary>
        public static bool CountsForSkill(NodeDef node) { return node.Repair == 0; }

        /// <summary>Nodes of a skill that make up its 100%. A hidden node (<see cref="NodeDef.Hidden"/>) isn't one: its share
        /// is a bonus on top, so 100% never waits for a find and a find never lowers the percent.</summary>
        public static int CountingNodes(SkillDef def)
        {
            int n = 0;
            foreach (var x in def.Nodes) if (CountsForSkill(x) && !x.Hidden) n++;
            return n;
        }

        /// <summary>Proficiency XP one node adds to its skill's percent at most: its even share of
        /// <see cref="GameRules.SkillProficiencyHours"/> of work, at the rate the node gives proficiency XP.</summary>
        public static double NodeShare(SkillDef def, NodeDef node) { return NodeShare(node, CountingNodes(def)); }

        static double NodeShare(NodeDef node, int counting)
        {
            if (counting == 0 || node.ActionSeconds <= 0) return 0;
            return GameRules.SkillProficiencyHours * 3600.0 / counting * node.ProficiencyXpPerAction / node.ActionSeconds;
        }

        /// <summary>How much of its share a node has filled, 0-1.</summary>
        public static double NodeShareFilled(SkillDef def, SkillState st, NodeDef node) { return Filled(st, node, CountingNodes(def)); }

        static double Filled(SkillState st, NodeDef node, int counting)
        {
            double share = NodeShare(node, counting);
            return share <= 0 || st == null ? 0 : Math.Min(1, st.GetProficiencyXp(node.Id) / share);
        }

        /// <summary>A skill's overall proficiency in percent, rounded down: the proficiency XP earned on its nodes, each
        /// counting up to its share, over <see cref="GameRules.SkillProficiencyHours"/> of work spread over every node (the
        /// same time in every skill, however many nodes it has). 0 when fresh, 100 once every node has its share. Separate
        /// from the skill's own level and from each node's proficiency level. Hidden nodes add their share too, up to 100.</summary>
        public static int SkillPercent(SkillDef def, SkillState st)
        {
            int n = CountingNodes(def);
            if (n == 0) return 0;
            double filled = 0;
            foreach (var node in def.Nodes) if (CountsForSkill(node)) filled += Filled(st, node, n);
            return Math.Min(100, (int)Math.Floor(filled * 100 / n + 1e-9));
        }

        /// <summary>Unlocks from a skill's overall proficiency (<see cref="SkillPercent"/>), lowest first (two can share a
        /// percent). Each adds to the whole skill once reached; same kinds stack.</summary>
        public static readonly SkillUnlock[] SkillUnlocks =
        {
            new SkillUnlock(5, SkillUnlockKind.Xp, 0.02),
            new SkillUnlock(25, SkillUnlockKind.Speed, 0.05),
            new SkillUnlock(40, SkillUnlockKind.Xp, 0.05),
            new SkillUnlock(50, SkillUnlockKind.Yield, 0.02),
            new SkillUnlock(75, SkillUnlockKind.Speed, 0.05),
            new SkillUnlock(75, SkillUnlockKind.Yield, 0.03),
            new SkillUnlock(100, SkillUnlockKind.Xp, 0.10),
            new SkillUnlock(100, SkillUnlockKind.Yield, 0.05),
        };

        /// <summary>Questing's unlocks, for the percent its finished quests add up to (<see cref="Quests.Percent"/>). It has
        /// no nodes to speed up or double, so every step is more Questing XP.</summary>
        public static readonly SkillUnlock[] QuestUnlocks =
        {
            new SkillUnlock(5, SkillUnlockKind.Xp, 0.02),
            new SkillUnlock(25, SkillUnlockKind.Xp, 0.03),
            new SkillUnlock(40, SkillUnlockKind.Xp, 0.05),
            new SkillUnlock(50, SkillUnlockKind.Xp, 0.05),
            new SkillUnlock(75, SkillUnlockKind.Xp, 0.05),
            new SkillUnlock(100, SkillUnlockKind.Xp, 0.10),
        };

        /// <summary>The unlocks a skill's overall proficiency has: <see cref="QuestUnlocks"/> for Questing, else
        /// <see cref="SkillUnlocks"/>.</summary>
        public static SkillUnlock[] UnlocksFor(string skillId) { return skillId == SkillIds.Questing ? QuestUnlocks : SkillUnlocks; }

        /// <summary>The total bonus of one kind a skill at <paramref name="percent"/> proficiency has unlocked (0.07 = +7%).</summary>
        public static double SkillBonus(int percent, SkillUnlockKind kind) { return SkillBonus(SkillUnlocks, percent, kind); }

        /// <summary><see cref="SkillBonus(int, SkillUnlockKind)"/> from a given list (<see cref="UnlocksFor"/>).</summary>
        public static double SkillBonus(SkillUnlock[] unlocks, int percent, SkillUnlockKind kind)
        {
            double sum = 0;
            foreach (var u in unlocks) if (u.Kind == kind && percent >= u.Percent) sum += u.Amount;
            return sum;
        }

        /// <summary>The next unlock above <paramref name="percent"/>, or null once all are reached.</summary>
        public static SkillUnlock NextSkillUnlock(int percent) { return NextSkillUnlock(SkillUnlocks, percent); }

        /// <summary><see cref="NextSkillUnlock(int)"/> in a given list (<see cref="UnlocksFor"/>).</summary>
        public static SkillUnlock NextSkillUnlock(SkillUnlock[] unlocks, int percent)
        {
            foreach (var u in unlocks) if (u.Percent > percent) return u;
            return null;
        }

        /// <summary>Proficiency levels worth telling the player about: every 10th and each milestone.</summary>
        public static bool WorthAnnouncing(int proficiencyLevel)
        {
            return proficiencyLevel % 10 == 0 || Array.IndexOf(Milestones, proficiencyLevel) >= 0;
        }

        /// <summary>The next milestone above <paramref name="proficiencyLevel"/>, or 0 at 99.</summary>
        public static int NextMilestone(int proficiencyLevel)
        {
            foreach (int m in Milestones) if (m > proficiencyLevel) return m;
            return 0;
        }

        /// <summary>What you have now: "−5% time · 3.4% extra" (gathering) or "−10% time · 0.5% keep" (recipes), or "No bonus yet".</summary>
        public static string Benefits(int proficiencyLevel, bool processing)
        {
            var parts = new List<string>();
            double t = 1 - ActionTimeMultiplier(proficiencyLevel);
            if (t > 0) parts.Add("−" + Format.Percent(t) + " time");
            if (!processing && ExtraChance(proficiencyLevel) > 0) parts.Add(Format.Percent(ExtraChance(proficiencyLevel)) + " extra");
            if (processing && PreserveChance(proficiencyLevel) > 0) parts.Add(Format.Percent(PreserveChance(proficiencyLevel)) + " keep");
            return parts.Count == 0 ? "No bonus yet" : string.Join(" · ", parts.ToArray());
        }

        /// <summary>The proficiency tree for one node: what each step unlocks, from level 1 to 99 (popup on node cards).</summary>
        public static List<ProficiencyStep> Tree(NodeDef node)
        {
            bool processing = node.Inputs.Count > 0, theft = node.Theft != null;
            var steps = new List<ProficiencyStep>();
            var first = new List<string>();
            if (!processing) first.Add("+" + Format.Percent(GameRules.ExtraPerProficiency) + " extra resource chance per level");
            if (theft && !node.Theft.Unguarded) first.Add("+1 stealth on this mark per level");
            if (node.Forage != null)
                first.Add(Format.Percent(node.Forage.JunkChance) + " junk chance, shrinking every level until proficiency " + GameRules.ForageCleanProficiency);
            if (node.Burns)
                first.Add(Format.Percent(GameRules.BurnStartChance) + " burn chance at the recipe's level, shrinking every level (and every Cooking level) until proficiency " + GameRules.BurnCleanProficiency);
            steps.Add(new ProficiencyStep(1, first));
            foreach (int m in Milestones)
            {
                var lines = new List<string> { "−" + Format.Percent(1 - ActionTimeMultiplier(m)) + " action time" };
                if (processing && m == 50) lines.Add("Keep materials: +" + Format.Percent(PreserveChance(50)) + " per level");
                if (node.Forage != null && m == GameRules.ForageCleanProficiency) lines.Add("No more junk: every pick succeeds");
                if (node.Burns && m == 50) lines.Add("Never burns from proficiency " + GameRules.BurnCleanProficiency);
                if (m == 99)
                {
                    if (!processing) lines.Add(Format.Percent(ExtraChance(99)) + " extra resource chance");
                    else lines.Add(Format.Percent(PreserveChance(99)) + " keep materials");
                }
                steps.Add(new ProficiencyStep(m, lines));
            }
            return steps;
        }
    }

    /// <summary>One step of a node's proficiency tree: the level it unlocks at and what it gives.</summary>
    public enum SkillUnlockKind { Xp, Yield, Speed }

    /// <summary>One step of a skill's overall proficiency: at <see cref="Percent"/>, +<see cref="Amount"/> of a kind
    /// for the whole skill (Xp: more XP; Yield: double output chance; Speed: actions per second).</summary>
    public sealed class SkillUnlock
    {
        public readonly int Percent;
        public readonly SkillUnlockKind Kind;
        public readonly double Amount;
        public SkillUnlock(int percent, SkillUnlockKind kind, double amount) { Percent = percent; Kind = kind; Amount = amount; }

        /// <summary>"+5% Mining XP", "+1% extra resource", "+5% speed".</summary>
        public string Text(string skillName)
        {
            string p = "+" + Format.Percent(Amount);
            if (Kind == SkillUnlockKind.Xp) return p + " " + skillName + " XP";
            if (Kind == SkillUnlockKind.Yield) return p + " extra resource chance";
            return p + " " + skillName + " speed";
        }
    }

    public sealed class ProficiencyStep
    {
        public readonly int Level;
        public readonly List<string> Lines;
        public ProficiencyStep(int level, List<string> lines) { Level = level; Lines = lines; }
    }
}
