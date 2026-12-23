using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Animated scene at the top of a skill panel: the player works the active node in front of a
    /// tiled background. Every non-combat skill has one (its <see cref="SkillDef.Verb"/>): chop a tree, mine a rock, fish a
    /// spot, pour a crucible or hammer on the anvil, cook at a range, pickpocket an NPC. A skill shows its scene when
    /// "bg_&lt;skillId&gt;", "player_&lt;verb&gt;" and its nodes' "&lt;nodeId&gt;_idle" strips exist (Tools/ArtGen/anim.py).
    ///
    /// Workers bought in the shop (up to 4) each get a lane (worker + own target), drawn a little smaller and
    /// further back. Lanes spread evenly across the strip with equal gaps (on narrow screens they overlap
    /// evenly, each worker in front of the previous lane's target; in portrait only the first worker shows then, and a
    /// "+3 WORKERS" tag counts the rest). Completions go round the lanes, so each worker lands every
    /// Nth action and winds up over N actions: the scene shows the same speed as the progress bar.
    /// Everyone's tool shows the best tier bought ("player_mine_iron", see anim.py).
    ///
    /// Foreman (Game.Foreman.cs): while the skill's foreman works and you're elsewhere, you leave the scene and the
    /// foreman stands in your place with a clipboard ("foreman_idle"), pointing on each trip ("foreman_point"). The hired
    /// workers swing at the foreman's pace (Game.ForemanProgress01), taking turns per trip as above. Clicking the scene
    /// takes over (starts the node yourself, so the foreman rests).
    ///
    /// Timing: the tool winds up with the action's progress and lands when the action completes, so it
    /// stays in sync with any action time, proficiency speed-up or click. Every completion plays the target's
    /// "hit" clip and pops the loot. Targets with a "deplete" clip (trees, rocks) are used up every 5th
    /// action and come back (cosmetic). A failed theft plays the NPC's "alert" clip; while stunned the
    /// thief sways dazed with stars circling the head ("player_steal_stunned") and clicks do nothing.
    ///
    /// The skill's pet, once found, sits beside the player (its Pets/ sprite, turned to face the work) and hops when
    /// the player lands an action or clicks. A proficiency milestone shows a banner across
    /// the scene (pets and achievements are announced by the game screen: RareFindFx, AchievementFx).
    ///
    /// Farming's chores (strip mode, mockups/farm-chores) look like the plot strip instead (you at 3x, workers at 2x), at the chore's
    /// own place on the farm (<see cref="FarmStripSky"/>), a plate under each with their swing, and the chore's name top
    /// right. What they work moves with their hands ("&lt;node&gt;_work", the worker clip's frames) and what flies off is
    /// drawn over both ("&lt;node&gt;_burst"; a sift that finds a seed: "_find").
    /// Woodcutting is a strip too (mockups/wood-strip, art/wood_strip.py), each tree in its own forest: the tree reaches
    /// the bar's top edge ("&lt;tree&gt;_tall", a notch deeper with every cut), shakes at a cut, and on the 5th falls and regrows.
    /// So is Fishing (mockups/fishing-strip, art/fish_strip.py, fish_poses.py), each spot its own water: the line and float
    /// are "&lt;spot&gt;_work", and the catch ("_find") flies into a creel by the worker that fills over five ("_creel").
    /// And Foraging (mockups/forage-strip, art/forage_strip.py, forage_plants.py), each plant its own place: a pick strips a
    /// fifth of the plant ("_tall", swaying: "_sway&lt;n&gt;"), and flies over the shoulder into the basket on the worker's
    /// back ("_find", "_creel"; a weed is thrown away past it: "_weed"); picked bare it grows again.
    /// And Thieving (mockups/thieving-strip, art/thief_strip.py, thief_poses.py), its jobs sharing ten places: the thief
    /// creeps out from cover, kneels at a lock, pries shutters or heaves a vault's wheel (<see cref="TheftVerb"/>); the mark,
    /// chest or front is "&lt;job&gt;_work" ("_rest", "_caught"), and the loot flies to the sack by the cover ("_creel").
    /// And Husbandry's barn chores (mockups/husbandry-chores, art/barn_strip.py, barn_poses.py), each its own place: a job of five
    /// goes ("&lt;chore&gt;_job": a barrow filled, a cart loaded, a sheep shorn...), and then a new one starts.
    /// And Arcana (mockups/arcana-strip, art/arcana_strip.py, arcana_poses.py): a place per well, a laboratory for alchemy, and a job of
    /// five casts as the chores' (a bed rained into flower, a fire kindled, a crate filled...), the glyph it costs over your other hand.
    ///
    /// And Crafting (mockups/craft-strip, art/craft_strip.py, craft_bench.py), every recipe in the one workshop: the hands loop by the clock
    /// (a totem can take minutes) while the piece takes shape over the action ("&lt;recipe&gt;_work"), and done it hops ("_find")
    /// into the crate beside the bench ("_creel").
    /// And Smithing the same way (mockups/smith-strip, art/forge_strip.py, forge_bench.py), every recipe in the one forge: bars melt
    /// at a furnace and are poured, gear is beaten out on an anvil; the hands' loop changes with the part of the work.
    /// Cooking is the same in its one kitchen (mockups/cook-strip, art/cook_strip.py, cook_station.py), at five stations: the food cooks
    /// over the action, the dish hops onto the serving table, and a burnt one goes up in smoke ("cook_burnt") and isn't served.
    /// And Construction (mockups/construction-strip, art/build_strip.py, build_bench.py) in its one yard, your house going up behind at the
    /// stages of <see cref="Home.BuildStages"/>: planks are sawn, bricks moulded, glass rolled, furniture framed and boarded, hearths laid,
    /// pictures painted, and what's done piles up or is loaded on a hand cart ("_creel"); a repair has no pile, only a flourish ("_burst").
    /// And Devotion (mockups/devotion-strip, art/shrine_strip.py, rite_poses.py), at your patron god's shrine whatever is burned: a rite of
    /// five goes ("&lt;node&gt;_job", with the hands), its fire, offering and the god's answer on their own layers (<see cref="RiteFx"/>).
    ///
    /// And Fletching (mockups/fletch-strip, art/fletch_strip.py, fletch_bench.py), every recipe in the one bowyer's workshop: a bow is strung or an
    /// arrow shaved, feathered and tipped over the action ("&lt;recipe&gt;_work", frame for frame with the hands), then goes to its
    /// place ("_find0" to "_find4") in a rack or barrel of five ("_creel").
    /// And Sailing (mockups/sailing-strip, art/sail_strip.py, sail_poses.py): a dock chore or crew job is a job of five goes too, its
    /// worker's clip moving along with it; a voyage has its <see cref="Boat"/>: everyone their own skiff, or the whole crew on your ship, you
    /// at the wheel and each sailor at a station. Under way the shore slides past, faster on a trip's gust.
    ///
    /// And Hunter (mockups/hunter, art/hunt_strip.py, hunt_poses.py, wild_beasts.py), a place per land: you kneel behind a bush with the
    /// trap's rope, the beast creeps up to the bait as the action winds up, and a job of five catches fills the pack.
    ///
    /// And Divination (mockups/divination, art/divine_strip.py, divine_poses.py), a place per kind of energy (<see cref="WispLand"/>): your
    /// wand draws light out of the wisp into a jar, full after five draws. An omen ("&lt;who&gt;_read_strip") is read on a hill where
    /// it's always night, its sign rising out of the bowl over five readings.
    ///
    /// A quest step at a place of its own (mockups/quest-strip, art/quest_strip.py, quest_work.py) has that place and its own thing to work, in its skill's
    /// clips, while you work it; then the skill's last ordinary node is back (<see cref="usual"/>).
    ///
    /// Mining (mockups/mining-strip) has the same look in its own mine (<see cref="MineStrip"/>): you at 3x, workers
    /// at 2x, a plate under each hired worker with the ore, their swing and the seconds left. Its rocks, hits and dust are as ever (but the fallen starstone's: as big as a tree, with splinters of its own).
    /// </summary>
    public sealed class WorkScene : Panel
    {
        // Must match Tools/ArtGen/anim.py: 48px frames, tree offset so the axe meets the trunk.
        const int MainScale = 3, HelperScale = 2;
        /// <summary>A lane is the worker frame plus the target drawn TREE_OFFSET px in: 22 + 48 px per scale.</summary>
        const int LaneUnits = 48 - 26 + 48;
        /// <summary>A tree or rock is used up every this many actions.</summary>
        internal const int FellEvery = 5;
        internal const float ImpactSeconds = 0.10f, RecoverSeconds = 0.12f;
        internal const float StumpSeconds = 0.5f;
        /// <summary>A tall tree's clip speeds: falling (as any target used up) and growing back.</summary>
        internal const float FellFps = 12f, TallGrowFps = 10f, RespawnFps = 8f;
        /// <summary>The target's clip speeds: at rest, and the shake when the tool lands.</summary>
        internal const float TargetIdleFps = 4f, TargetHitFps = 14f;
        /// <summary>Verbs whose tool lands on the target from the front (a pick on the rock, an axe in the trunk, a hammer on the bar, the
        /// forager's hand and sickle in among the stems, the knife on the piece, the quill on the tablet, the paddle in the
        /// cauldron, the censer over the pyre), so the worker is drawn over it (anim.py ROCK_STRIKE, PLAYER_CHOP, VERB_POSES["smith"], art/craft_poses.py).</summary>
        internal static readonly HashSet<string> WorkerInFront = new HashSet<string>
            { "mine", "chop", "smith", "smelt", "build", "feed", "play", "groom", "forage", "carve", "fletch", "inscribe", "brew", "pray", "cast" };
        /// <summary>Husbandry's care kinds (CareKind order): tending a pen animal shows "player_feed", "_play" or "_groom"
        /// (anim.py CARE_VERBS) instead of the skill's pitchfork. The worker stands in front so the grain, wand and brush show.</summary>
        internal static readonly string[] CareVerbs = { "feed", "play", "groom" };

        enum TreeState { Idle, Hit, Deplete, Empty, Respawn, Alert }

        /// <summary>One worker and the target they work.</summary>
        sealed class Lane
        {
            public string Who;
            public int Scale;
            public VisualElement Root;
            public AnimSprite Worker;
            public AnimSprite Tree;
            public VisualElement Popups;
            public PopLayer Pops;
            public TreeState State;
            public float StateTime;
            public float SinceImpact = 99f;
            public int Logs;
            /// <summary>"Session streak: n" beside the target (ShowStreak); seconds before it fades if no harvest renews it.</summary>
            public Label Streak;
            public float StreakLeft;
            public Clip Chop, Idle;
            /// <summary>Thieving: the dazed thief with stars circling the head, while a failed theft's stun runs (null elsewhere).</summary>
            public Clip Stunned;
            public Action ToIdle, ToEmpty; // SetTree's clip-end steps, built once per lane
            /// <summary>The worker clip's frame size, and where the target stands in from the lane's left (units).</summary>
            public int Units = 48, TargetAt = 48 - 26;
            /// <summary>The bar at the worker's feet (their own swing; red while stunned, purple while knocked out) and
            /// what it shows now (SyncBar; -1 hidden). Null on the foreman's lane.</summary>
            public VisualElement Bar, BarFill;
            /// <summary>Strip mode: what flies off on a go, over the worker and target, and the plate's loot icon.</summary>
            public AnimSprite Burst;
            public bool Bursting;
            public Action BurstDone; // built once per lane
            /// <summary>Fishing: the basket by the worker, over them. Foraging: what's in the one on their back, behind them.</summary>
            public AnimSprite Creel;
            /// <summary>Devotion: the fire, the offering and the god's answer (null elsewhere).</summary>
            public RiteFx Rite;
            /// <summary>Crafting, Smithing, Cooking, Inscription, Construction: seconds into the hands' loop.</summary>
            public float Stroke;
            /// <summary>Thieving: no cover or sack; Crafting, Smithing, Inscription: no crate or case; Herblore: no potion rack; Fletching: no rack or barrel; Construction: no pile or cart. There's no room for them (a crowded phone).</summary>
            public bool Bare;
            /// <summary>Herblore: the brew and its light, and the fire and what bubbles up, over the worker; and the empty rack
            /// (its potions are the Creel). Inscription: Glow is the spell over the scribe. Null elsewhere.</summary>
            public AnimSprite Glow, Simmer, Rack;
            public bool Casting = true; // the spell shows
            /// <summary>What went into the creel or basket since the node was chosen (a weed doesn't).</summary>
            public int Kept;
            public VisualElement BarIcon;
            /// <summary>Mining: the seconds left on the plate, and the tenths it shows (-1 none yet).</summary>
            public Label BarTime;
            public int BarTenths = -1;
            /// <summary>Strip mode and Mining: where the pointer finds the target (its frame can be far bigger than what's drawn in it).</summary>
            public VisualElement Hover;
            public int BarShown = -1;
            /// <summary>A Skipper voyage: their skiff, behind them (null elsewhere); and how far down the swell has them, px.</summary>
            public Boat Boat;
            public int Heave;
        }

        readonly Game game;
        readonly SkillDef skill;
        readonly string verb;
        readonly VisualElement stage;
        readonly List<Lane> lanes = new List<Lane>();
        readonly SceneParticles particles = new SceneParticles();
        // Strip mode: the farm behind (null for every other skill; ".close-scene" draws it at 3x).
        readonly FarmStripSky strip;
        readonly MineStrip mine; // Mining's mine behind (null for every other skill)
        /// <summary>Each hired worker's swing on a plate (every strip and Mining), not a thin bar at their feet.</summary>
        bool Plates { get { return strip != null || mine != null; } }
        Clip workClip; // the shown chore's target, frame for frame with the worker's hands
        Clip creelClip; // the shown spot's creel, or the forager's basket, with 0-5 things in it (null: neither)
        Clip tallClip; // the shown tree with 0-4 cuts in it, or plant with 0-4 picked (null: an ordinary 48 px target)
        /// <summary>The trunk's middle: in a tall tree's frame (wood_strip.py TRUNK), and where it stands in the worker's (the
        /// axe's reach), in units.</summary>
        internal const int TallTrunk = 32, TrunkAt = 43;
        /// <summary>A theft (Thieving's strip): its clips' frames are bigger than 48 px and start here in the worker's, in units
        /// (thief_poses.py WORK, SACK, BURST).</summary>
        internal const int TheftSackAt = -20, TheftBurstAt = -22;
        const int TheftWorkAt = 18, TheftWorkPx = 56;
        /// <summary>...and where its mark's does: one that throws light over you has a frame as wide as the loot's flight, from the same place.</summary>
        internal static int TheftAt(Clip work) { return work.Size > TheftWorkPx ? TheftBurstAt : TheftWorkAt; }
        /// <summary>Workers this close together (px) go without cover and sack; the pet stands clear of yours given this much room.</summary>
        const float TheftCrowded = 150f, TheftPetRoom = 94f, TheftSackRoom = 38f;
        bool Theft { get { return strip != null && workClip != null && node != null && node.Theft != null; } }
        /// <summary>Crafting and Smithing: where the crate stands in the worker's frame and what's shown beside the bench goes, in units, and
        /// the piece's steps from raw to done (craft_bench.py CRATE, PARTS, STEPS).</summary>
        internal const int CraftCrateAt = 64, CraftParts = 5, CraftSteps = 12;
        internal const float CraftFps = 12f;
        const float CraftTap = 0.3f; // a click hurries the hands this much
        /// <summary>Cooking: a station's own frames per step (cook_station.py SPIN; after the steps come as many with it empty), and how
        /// long it stands empty while the dish hops off.</summary>
        internal const int CookSpin = 6;
        internal const float CookEmpty = 0.35f;
        bool Craft { get { return strip != null && workClip != null && node != null && IsCraft(node); } }
        /// <summary>Whether a node is worked by the clock with its piece in <see cref="CraftParts"/> parts and a crate beside it: at
        /// Crafting's bench, in Smithing's forge, over Inscription's altar, in Cooking's kitchen, or in Construction's yard.</summary>
        internal static bool IsCraft(NodeDef n) { return n.SceneVerb != null && n.SceneVerb.StartsWith("craft_", StringComparison.Ordinal) || IsForge(n) || IsScribe(n) || IsCook(n) || IsBuild(n); }
        static bool IsForge(NodeDef n) { return n.Id.StartsWith("smelt_", StringComparison.Ordinal) || n.Id.StartsWith("smith_", StringComparison.Ordinal); }
        /// <summary>Whether a node is worked over Inscription's altar (scribe_altar.py).</summary>
        internal static bool IsScribe(NodeDef n) { return n.SceneVerb != null && n.SceneVerb.StartsWith("scribe_", StringComparison.Ordinal); }
        /// <summary>Inscription: the quill, sparks and glyphs going in, over the scribe, frame for frame with the piece (null: not
        /// Inscription). It, the altar and the finished piece give their own light, whatever the hour.</summary>
        Clip spellClip;
        bool Scribe { get { return spellClip != null; } }
        /// <summary>Whether a node is cooked at one of the kitchen's stations (Cooking's strip).</summary>
        internal static bool IsCook(NodeDef n) { return n.SceneVerb != null && n.SceneVerb.StartsWith("cook_", StringComparison.Ordinal); }
        /// <summary>Whether a node is worked in the builder's yard (Construction's strip). Its pile or cart is wider than a crate: a lane needs
        /// BuildRoom units for it, and when they don't all fit, nobody has one (build_bench.py PILE, at CraftCrateAt).</summary>
        internal static bool IsBuild(NodeDef n) { return n.SceneVerb != null && n.SceneVerb.StartsWith("build_", StringComparison.Ordinal); }
        const int BuildRoom = 94;
        bool Build { get { return strip != null && workClip != null && node != null && IsBuild(node); } }
        /// <summary>Whether a node is worked at the bowyer's bench (Fletching's strip). Its rack stands where Crafting's crate does; a
        /// finished piece's flight starts FletchHopAt units into the worker's frame, and FletchRoom holds it all (fletch_bench.py HOP_AT).</summary>
        internal static bool IsFletch(NodeDef n) { return n.SceneVerb != null && n.SceneVerb.StartsWith("fletch_", StringComparison.Ordinal); }
        internal const int FletchHopAt = 30, FletchRoom = 90;
        bool Fletch { get { return strip != null && workClip != null && node != null && IsFletch(node); } }
        /// <summary>A worker's frame that is bigger only for room to swing or reach: they stand at its bottom left as ever.</summary>
        bool RoomyFrame { get { return jobClip != null || Brew || Craft || Fletch; } }
        /// <summary>A barn chore's or a spell's job (barn_poses.py FRAMES, COLS): frames per go, and a sheet's frames to a row.</summary>
        const int JobFrames = 40, JobCols = 20;
        /// <summary>Where a job's frame starts in the worker's, and how wide it is, in units (48 high): AT and WIDE in barn_poses.py,
        /// in arcana_poses.py for a spell's, which starts left of the worker, in hunt_poses.py for a trap and its beast, and in
        /// divine_poses.py for a wisp or an omen.</summary>
        internal static int JobAt(NodeDef n) { return n.SkillId == Wells.SkillId ? -2 : Hunt(n) || Divine(n) ? 34 : 8; }
        internal static int JobWide(NodeDef n) { return n.SkillId == Wells.SkillId ? 104 : Hunt(n) ? 106 : Divine(n) ? 92 : 90; }
        static bool Hunt(NodeDef n) { return n != null && n.SkillId == Bait.SkillId; }
        static bool Divine(NodeDef n) { return n != null && n.SkillId == Omens.SkillId; }
        /// <summary>What shows of a hunter's lane, in units: from the bush's leaves to the back of a beast at the trap; and of a diviner's:
        /// from their back to the wisp's far side. A phone is just wide enough for either (PlaceWide).</summary>
        static bool WideJob(NodeDef n) { return Hunt(n) || Divine(n); }
        static int WideFrom(NodeDef n) { return Hunt(n) ? 10 : 7; }
        static int WideTo(NodeDef n) { return Hunt(n) ? 127 : 124; }
        /// <summary>The lane a job likes to have (its last few units are only shadow and sparks).</summary>
        static int JobRoom(NodeDef n) { return JobAt(n) + JobWide(n) - 6; }
        /// <summary>A brew (Herblore's strip, brew_poses.py): the cauldron is the worked clip, the rack of five potions the creel. Where
        /// the rack and the potion flying to it start in the worker's frame, and the room they take, in units.</summary>
        internal const int RackAt = 52, FlaskAt = 36, FlaskPx = 64, RackRoom = 98;
        internal const float SimmerFps = 8f;
        bool Brew { get { return glowClip != null; } }
        Clip glowClip, simmerClip; // what the brew shows by its own light, whatever the hour (null: not a brew)
        Clip jobClip; // the shown barn chore's or spell's job (null for everything else)
        /// <summary>Devotion's strip: a pyre or an incense.</summary>
        bool Rite { get { return strip != null && jobClip != null && RiteFx.Is(node); } }
        string shrine; // the god whose shrine is shown
        int house; // the stage of the house behind Construction's yard
        /// <summary>A lane's width in units: a job and a potion rack are wider than other targets, and get the room when there is some.</summary>
        int laneUnits = LaneUnits;

        internal static Clip JobClip(NodeDef node) { return RiteFx.Is(node) ? RiteFx.JobClip(node) : Clip.LoadGrid("Anim", node.Id + "_job", JobFrames * FellEvery, JobCols); }

        /// <summary><see cref="JobFrame(int, float, double, int)"/>, or a rite's: its frames all follow the hands.</summary>
        internal static int JobFrame(NodeDef node, int goes, float sinceImpact, double progress)
        {
            return RiteFx.Is(node) ? RiteFx.JobFrame(goes, sinceImpact, Pose(HandFrames, sinceImpact, progress)) : JobFrame(goes, sinceImpact, progress);
        }

        /// <summary>The job's frame after this many goes: with the hands while they wind up; from the impact on, by the clock, the
        /// go that landed as done. perGo: the clip's frames per go (a sailor has none after the recovery).</summary>
        internal static int JobFrame(int goes, float sinceImpact, double progress, int perGo = JobFrames)
        {
            int k = Pose(perGo, sinceImpact, progress);
            if (k >= HandFrames - 2) { if (goes > 0) goes--; else k = 0; }
            return goes % FellEvery * perGo + k;
        }

        /// <summary>A plant's toss: where its frame starts in the worker's, and its size (forage_plants.py TOSS, TALL); and
        /// the plant's right edge, in units.</summary>
        internal const int TossAt = -24, TossPx = 96, PlantRight = 74;
        /// <summary>Plants, and molten glass, that give their own light: the hour's tint only half reaches them (forage_plants.py GLOW).</summary>
        static readonly HashSet<string> Glowing = new HashSet<string> { "glowcap_hollow", "starbloom_glade", "build_window_pane" };
        /// <summary>Quest steps where it's always night: what's worked is drawn in that light already (quest_work.py).</summary>
        static readonly HashSet<string> Nights = new HashSet<string> { "quest_wade_reeds", "quest_slip_past", "quest_stake_out", "quest_mine_starstone" };
        /// <summary>The hour's tint on what's worked (a spell's gives its own light too, and a wisp or a sign is nothing but light).</summary>
        internal static Color TargetTint(NodeDef n, Color hour) { return Nights.Contains(n.Id) || Divine(n) ? Color.white : Glowing.Contains(n.Id) || n.SkillId == Wells.SkillId ? Color.Lerp(hour, Color.white, 0.5f) : hour; }
        /// <summary>The shown node is the fallen starstone: rock as tall as a tree, whose own clips throw the splinters.</summary>
        bool Starstone { get { return mine != null && tallClip != null; } }
        /// <summary>The side of the target's frame, in units.</summary>
        int TargetPx { get { return tallClip != null ? tallClip.Size : Theft ? workClip.Size : 48; } }
        /// <summary>The shown node is a plant to pick: as tall as a tree's, with a basket to toss it into.</summary>
        bool Plant { get { return tallClip != null && creelClip != null; } }
        // A worker's plate width and its middle in the lane (units).
        const int PlateHelper = 72, PlateMine = 92, PlateTimeFrom = 60; // Mining's also has the seconds, given room

        // The skill's pet: shown beside the player once owned, hopping on each of the player's hits.
        const float HopSeconds = 0.35f, IdleHopEvery = 5f;
        readonly PetDef pet;
        readonly VisualElement petSprite;
        float petHop = 99f, petIdle;
        int PlateMiddle { get { return Skiff ? 44 : Ship ? SailorMiddle : 32; } }
        bool working; // someone (you or the foreman) works this scene's node
        bool petShown;
        const float PetOverhang = 30f;

        NodeDef node;
        NodeDef usual; // the last ordinary node shown: a quest step's place goes with the work
        string material = "?", laneVerb;
        int laneTarget; // the target's frame the lanes were last laid out for
        // Sailing's own boats (Boat.cs): what the shown node is sailed in (null: nothing of yours), and your ship.
        Boat.Kind boatKind;
        Boat ship;
        Clip foremanSail; // the First Mate in your place aboard (null ashore)
        bool Skiff { get { return boatKind == Boat.Skiff; } }
        bool Ship { get { return boatKind == Boat.Ship; } }
        /// <summary>Who does what on a ship, in hiring order (sail_poses.py CREW), and where each stands on her canvas, px at 2x: you, then the
        /// sailors; closer together on a phone's. SkiffAt: how far into a skiff's canvas her sailor's frame starts, units.</summary>
        internal static readonly string[] Stations = { "brace_strip", "stow_strip", "swab_strip", "lookout_strip" };
        internal static readonly int[] ShipSpots = { 22, 192, 316, 434, 522 }, SmallShipSpots = { 22, 156, 200, 244, 286 };
        internal const int SkiffAt = 12;
        const int SkiffRoom = 98, SkiffSpill = 24, SailorMiddle = 18, SkiffPet = 88, ShipPet = 256, SmallShipPet = 160;
        const float ShipWide = 620f, ShipStep = 76f, SmallShipStep = 44f, SkiffClock = 1.3f;
        int hits, sessionLogs;
        readonly Dictionary<NodeDef, bool> hasArt = new Dictionary<NodeDef, bool>();
        // Foreman: their own lane (no target) shown instead of yours while they run the crew.
        readonly Clip foremanIdle, foremanPoint;
        Lane foremanLane;
        bool foremanMode;
        /// <summary>Portrait: the tag in the top right corner counting the workers there's no room for, how many that is, and
        /// how many lanes are shown (from the first).</summary>
        VisualElement moreTag;
        Label moreText;
        int moreShown, lanesShown = int.MaxValue;

        /// <summary>True when this skill has scene art (the panel hides the scene otherwise).</summary>
        public readonly bool Available;

        public WorkScene(Game game, SkillDef skill) : base("work-scene")
        {
            this.game = game;
            this.skill = skill;
            var bg = Art.Load("Anim", "bg_" + skill.Id);
            verb = skill.Verb;
            Available = bg != null && verb != null && Clip.Load("player_" + verb) != null && FirstNodeWithArt() != null;
            if (!Available) return;

            if (skill.HasPlots || FarmStripSky.HasLand(LandId(FirstNodeWithArt(), null, 0)))
            {
                var back = Ui.Div("scene-daynight");
                back.pickingMode = PickingMode.Ignore;
                Root.Add(back);
                strip = FarmStripSky.For(back);
            }
            else if (skill.Id == SkillIds.Mining)
            {
                var back = Ui.Div("scene-daynight");
                back.pickingMode = PickingMode.Ignore;
                mine = MineStrip.For(back);
                if (mine != null)
                {
                    Root.AddToClassList("chore-scene");
                    Root.AddToClassList("close-scene");
                    Root.AddToClassList("mine-scene");
                    Root.Add(back);
                }
            }
            if (strip != null)
            {
                Root.AddToClassList("chore-scene");
                Root.AddToClassList("close-scene");
            }
            // Tiled background (enough tiles for wide screens; overflow is clipped).
            skillBg = bg;
            if (!Plates) windowLight = WindowLight.Load("Anim", "bglight_" + skill.Id);
            bgStrip = SceneKit.BgStrip(bgTiles, glowTiles);
            SetBackground(bg, skill.Id);
            if (!Plates) Root.Add(bgStrip);

            stage = Ui.Div("scene-stage");
            stage.RegisterCallback<GeometryChangedEvent>(e => PlaceLanes());
            Root.Add(stage);

            foreach (var p in game.Content.PetList) if (p.SkillId == skill.Id) pet = p;
            if (pet != null)
            {
                petSprite = Art.Sprite(Art.Load("Pets", pet.Id), 0, pet.Name, "scene-pet");
                HoverCard.Attach(petSprite, () => new HoverRef(WikiKind.Pet, pet.Id));
            }

            foreach (var u in game.Content.UpgradesForSkill(skill.Id))
            {
                if (u.Kind != UpgradeKind.Worker) continue;
                moreTag = Banner.IconTag(Art.Upgrade(u), "", out moreText, "scene-more", "hidden");
                Root.Add(moreTag);
                break;
            }

            foremanIdle = Clip.Load("foreman_idle");
            foremanPoint = Clip.Load("foreman_point");

            Root.RegisterCallback<ClickEvent>(e => Click());
            game.ActionCompleted += OnCompleted;
            game.ForemanCompleted += OnForeman;
            game.LevelUp += OnLevelUp;
            game.PetFound += OnPetFound;
            game.ActiveClicked += OnActiveClicked;
        }

        public override void Unbind()
        {
            game.ActionCompleted -= OnCompleted;
            game.ForemanCompleted -= OnForeman;
            game.LevelUp -= OnLevelUp;
            game.PetFound -= OnPetFound;
            game.ActiveClicked -= OnActiveClicked;
        }

        /// <summary>Strip mode: a node's own place behind the scene; Devotion's is the patron god's (null: no patron yet), Construction's
        /// the yard with the house at this stage (Home.BuildStage), a beast's the land it lives in (its group), a wisp's or an omen's <see cref="WispLand"/>.</summary>
        internal static string LandId(NodeDef n, string patron, int house)
        {
            return IsBuild(n) ? "farmstrip_yard" + house : IsCook(n) ? FarmStripSky.Kitchen : IsScribe(n) ? FarmStripSky.Library : IsForge(n) ? FarmStripSky.Forge : IsCraft(n) ? FarmStripSky.Workshop : IsFletch(n) ? FarmStripSky.Fletchery : RiteFx.Is(n) ? "farmstrip_shrine_" + (patron ?? "none")
                : Hunt(n) ? "farmstrip_hunt_" + n.Group.ToLowerInvariant() : Divine(n) ? "farmstrip_div_" + WispLand(n) : "farmstrip_" + n.Id;
        }

        /// <summary>Where a wisp lives, by its energy; omens are read on the hill (art/divine_strip.py PLACES).</summary>
        internal static string WispLand(NodeDef n)
        {
            switch (Surge.EnergyOf(n))
            {
                case Surge.Vital: return "grove";
                case Surge.Ember: return "vents";
                case Surge.Shade: return "barrows";
                case Surge.Astral: return "rift";
                default: return "hill";
            }
        }

        /// <summary>Whether the node has scene art (cached: asked every frame).</summary>
        bool HasArt(NodeDef n)
        {
            bool has;
            if (!hasArt.TryGetValue(n, out has)) hasArt[n] = has = Clip.Load(n.Id + "_idle") != null;
            return has;
        }

        readonly List<VisualElement> bgTiles = new List<VisualElement>();
        // A pulsing backdrop (the fallen star): its bright state "bgglow_<nodeId>" fades in and out over bg_<nodeId>.
        readonly List<VisualElement> glowTiles = new List<VisualElement>();
        const float GlowPeriod = 2.4f;
        Texture2D shownGlow;
        float glowShown = -1;
        // Under way (Sailing's strip): the shore slides past, scene px a second; slower on a deck that's someone else's, faster on a gust.
        internal const float VoyageSpeed = 13f, CrewSpeed = 9f, GustSpeed = 2.4f, GustSeconds = 0.5f;
        VisualElement bgStrip;
        Texture2D skillBg, shownBg;
        // Day and night (Settings.DayNight): each backdrop with a DayLight spec (the skill's, a tree's own) has its own
        // layers, made the first time it shows; null in the map when it has none (a mine wall, a ship's deck).
        readonly Dictionary<Texture2D, DayNight> dayNights = new Dictionary<Texture2D, DayNight>();
        DayNight dayNight;
        string bgId;
        bool dayNightOn;
        Color tintShown = Color.white;
        int tintedSprites = -1;
        /// <summary>A scene whose windows alone change with the time of day (Inscription: Anim/bglight_&lt;skill&gt;_&lt;look&gt;),
        /// shown on the tiles with the next look fading in on the glow tiles (<see cref="TickWindowLight"/>); else null.</summary>
        WindowLight windowLight;
        bool windowLit;

        /// <summary>The skill's backdrop, or a node's own "bg_&lt;nodeId&gt;" (Sailing's crew jobs are aboard their ship, each
        /// tree stands in its own forest). <paramref name="id"/>: the skill or node it belongs to (its DayLight spec).</summary>
        void SetBackground(Texture2D bg, string id)
        {
            if (bg == shownBg) return;
            shownBg = bg;
            bgId = id;
            SceneKit.SetTiles(bgTiles, bg);
            dayNightOn = false; // TickDayNight picks this backdrop's layers and puts its sky back on the tiles
            if (windowLit) // the window light's fade leaves the glow tiles as SetGlow keeps them: empty
            {
                windowLit = false;
                foreach (var g in glowTiles) { g.style.backgroundImage = new StyleBackground(StyleKeyword.None); g.EnableInClassList("hidden", true); }
                SetGlowOpacity(1f);
            }
            if (windowLight != null) windowLight.Reset();
        }

        /// <summary>The shown backdrop's day/night layers (made on first use), or null when it has none.</summary>
        DayNight DayNightFor()
        {
            if (shownBg == null) return null;
            DayNight dn;
            if (dayNights.TryGetValue(shownBg, out dn)) return dn;
            dn = DayNight.For(bgId, shownBg);
            if (dn != null)
            {
                dn.AddBack(Root, bgStrip);
                dn.AddFront(Root, stage);
                dn.Show(false);
            }
            dayNights[shownBg] = dn;
            return dn;
        }

        void SetGlow(Texture2D glow)
        {
            if (glow == shownGlow) return;
            shownGlow = glow;
            foreach (var g in glowTiles)
            {
                g.style.backgroundImage = glow != null ? new StyleBackground(glow) : new StyleBackground(StyleKeyword.None);
                g.EnableInClassList("hidden", glow == null);
            }
        }

        /// <summary>Breathes the glow layer in and out (0..1 opacity, in 1/16 steps so it isn't restyled every frame).</summary>
        void PulseGlow()
        {
            if (shownGlow == null) return;
            float k = 0.5f - 0.5f * Mathf.Cos(Time.unscaledTime / GlowPeriod * 2f * Mathf.PI);
            k = Mathf.Round(k * 16f) / 16f;
            if (k == glowShown) return;
            glowShown = k;
            foreach (var g in glowTiles) g.style.opacity = k;
        }

        NodeDef FirstNodeWithArt()
        {
            foreach (var n in skill.Nodes) if (HasArt(n)) return n;
            return null;
        }

        NodeDef ActiveNode()
        {
            var sa = game.CurrentAction as SkillAction;
            return sa != null && sa.Skill == skill ? sa.Node : null;
        }

        // ---------------- Lanes ----------------

        // What the lanes were last built for: the clips are looked up again only when one of these changes.
        NodeDef lanesNode;
        int lanesWorkers = -1;
        bool lanesForeman;
        string lanesMaterial, lanesCare;

        void SyncLanes(SkillBoosts b)
        {
            string mat = b.ToolMaterial;
            string care = CareVerb();
            if (lanes.Count == b.Crew && lanesWorkers == b.Crew && lanesNode == node && lanesForeman == foremanMode
                && lanesMaterial == mat && lanesCare == care) return;
            lanesCare = care;
            lanesNode = node;
            lanesWorkers = b.Crew;
            lanesForeman = foremanMode;
            lanesMaterial = mat;
            string v = SceneVerb();
            bool sails = boatKind != null;
            int target = TargetPx; // the same motion can work something bigger: a Lightkeeper, the fallen starstone
            if (lanes.Count == b.Crew && mat == material && v == laneVerb && target == laneTarget && !sails && !sailed) return;
            laneTarget = target;
            sailed = sails;
            material = mat;
            laneVerb = v;
            while (lanes.Count > b.Crew) { lanes[lanes.Count - 1].Root.RemoveFromHierarchy(); lanes.RemoveAt(lanes.Count - 1); }
            while (lanes.Count < b.Crew)
            {
                int i = lanes.Count;
                var lane = NewLane(i == 0 ? "player" : SceneKit.HelperLooks[(i - 1) % SceneKit.HelperLooks.Length], i == 0 ? MainScale : HelperScale);
                lanes.Add(lane);
                stage.Add(lane.Root);
                if (node != null) SetTree(lane, TreeState.Idle);
            }
            foreach (var l in lanes)
            {
                string lv = Ship && l != lanes[0] ? Stations[(lanes.IndexOf(l) - 1) % Stations.Length] : v; // each sailor their own station
                l.Chop = SceneKit.WorkerClip(l.Who, lv, mat);
                l.Idle = SceneKit.WorkerClip(l.Who, lv + "_idle", mat);
                l.Stunned = SceneKit.WorkerClip(l.Who, (strip != null ? verb : v) + "_stunned", mat);
                // The fallback skiff (Sailing's "steer" without its strip) has bigger frames: the worker grows to fill the lane
                // and the target (the bow's spray) sits at its right end, on top. 48px clips: TREE_OFFSET in.
                l.Units = l.Chop != null ? l.Chop.Size : 48;
                l.TargetAt = l.Units > 48 && !RoomyFrame && !sails ? l.Units - 48 : 48 - 26;
                int px = l.Units * l.Scale;
                l.Worker.style.width = px;
                l.Worker.style.height = px;
                // Mining, woodcutting and smithing land the tool on the front of the target, so the worker is drawn over it (target first,
                // then the worker pulled back over it); other verbs keep the target in front.
                // A tall tree's frame is bigger, its trunk standing where the axe lands.
                int at = (tallClip != null ? TrunkAt - TallTrunk : Theft ? TheftAt(workClip) : jobClip != null ? JobAt(node) : l.TargetAt) * l.Scale;
                int treePx = target * l.Scale;
                int treeWide = jobClip != null ? JobWide(node) * l.Scale : treePx;
                l.Tree.style.width = treeWide;
                l.Tree.style.height = treePx;
                // The lane is as tall as the tree, reaching past the scene's top: keep the pop-ups on the worker's frame.
                l.Popups.style.top = RoomyFrame || sails ? px - 48 * l.Scale : Math.Max(0, treePx - px);
                bool front = strip != null || WorkerInFront.Contains(v);
                if (front) l.Tree.PlaceBehind(l.Worker); else l.Worker.PlaceBehind(l.Tree);
                l.Tree.style.marginLeft = front ? at : at - px;
                l.Worker.style.marginLeft = front && !sails ? -(at + treeWide) : 0; // aboard a boat the target is hidden (SyncBoats): nothing to pull back over
                l.Worker.pickingMode = front ? PickingMode.Ignore : PickingMode.Position; // the rock keeps its hover card
                if (strip != null && node.Theft != null)
                {
                    PlaceExtra(l, l.Creel, creelClip, TheftSackAt);
                    PlaceExtra(l, l.Burst, Clip.Load(node.Id + "_find"), TheftBurstAt);
                }
                else if (Brew)
                {
                    PlaceExtra(l, l.Creel, creelClip, RackAt);
                    PlaceExtra(l, l.Rack, creelClip, RackAt);
                    PlaceExtra(l, l.Burst, Clip.Load(node.Id + "_burst"), FlaskAt);
                }
                else if (Fletch)
                {
                    PlaceExtra(l, l.Creel, creelClip, CraftCrateAt);
                    PlaceExtra(l, l.Burst, Clip.Load(node.Id + "_find0"), FletchHopAt);
                }
                else if (Craft)
                {
                    PlaceExtra(l, l.Creel, creelClip, CraftCrateAt);
                    PlaceExtra(l, l.Burst, Clip.Load(node.Id + "_find"), l.TargetAt);
                }
            }
            SyncBoats(v);
            ApplyVisibility();
            PlaceLanes();
        }

        bool sailed; // whether the lanes were last built for a boat of yours

        /// <summary>Everyone's skiff, or the crew's one ship, behind them; none on any other node. The First Mate gets yours.</summary>
        void SyncBoats(string v)
        {
            Root.EnableInClassList("skiff-scene", Skiff);
            Root.EnableInClassList("ship-scene", Ship);
            foremanSail = foremanMode && boatKind != null ? Clip.Load("foreman_" + v) : null;
            if (foremanLane != null)
            {
                foremanLane.Chop = foremanSail ?? foremanPoint;
                int px = (foremanSail != null ? foremanSail.Size : 48) * foremanLane.Scale;
                foremanLane.Worker.style.width = px;
                foremanLane.Worker.style.height = px;
                if (foremanSail == null) foremanLane.Worker.Play(foremanIdle, 2f, true);
                SyncSkiff(foremanLane, 0);
            }
            for (int i = 0; i < lanes.Count; i++)
            {
                SyncSkiff(lanes[i], i);
                Ui.Show(lanes[i].Tree, boatKind == null);
            }
            if (Ship && ship == null) ship = new Boat();
            if (ship != null)
            {
                if (ship.Root.parent == null) stage.Add(ship.Root);
                ship.Root.SendToBack(); // the foreman's lane is put in first too
                Ui.Show(ship.Root, Ship);
            }
            tintedSprites = -1; // new boats take the hour's light
        }

        void SyncSkiff(Lane l, int i)
        {
            if (Skiff && l.Boat == null)
            {
                l.Boat = new Boat(i * SkiffClock);
                l.Root.Add(l.Boat.Root);
                l.Boat.Root.style.left = -SkiffAt * l.Scale;
                l.Boat.Root.SendToBack();
            }
            if (l.Boat != null)
            {
                Ui.Show(l.Boat.Root, Skiff);
                if (Skiff) l.Boat.Show(node.Id, Boat.Skiff, l.Scale);
            }
            l.Heave = 0;
            l.Root.style.translate = new Translate(0, 0);
            l.Worker.style.translate = new Translate(0, 0);
        }

        /// <summary>A frame of a lane's skiff, with its sailor rising and falling aboard.</summary>
        void SailSkiff(Lane l, float dt, double progress, bool moving)
        {
            if (!Skiff || l.Boat == null) return;
            l.Boat.Tick(dt, progress, moving);
            Heave(l, l.Worker, l.Boat.HeaveAt(SkiffAt + 14));
        }

        /// <summary>A frame of the ship, and everyone aboard with her.</summary>
        void SailShip(float dt, double progress, bool moving)
        {
            if (!Ship || ship == null) return;
            ship.Tick(dt, progress, moving);
            var spots = Spots;
            for (int i = 0; i < lanes.Count; i++)
            {
                var l = i == 0 && foremanMode ? foremanLane : lanes[i];
                Heave(l, l.Root, ship.HeaveAt((spots[Math.Min(i, spots.Length - 1)] + SailorMiddle * l.Scale) / 2f));
            }
        }

        static void Heave(Lane l, VisualElement e, int y)
        {
            if (y == l.Heave) return;
            l.Heave = y;
            Motion.Move(e, 0f, y);
        }

        bool smallShip;
        int[] Spots { get { return smallShip ? SmallShipSpots : ShipSpots; } }

        /// <summary>The ship in the middle of the stage, you at the wheel, each sailor at their station.</summary>
        void PlaceAboard(float w)
        {
            smallShip = w < ShipWide;
            var k = smallShip ? Boat.SmallShip : Boat.Ship;
            ship.Show(node.Id, k, HelperScale);
            Root.EnableInClassList("ship-small", smallShip);
            float x = Mathf.Floor((w - k.W * HelperScale) / 2f);
            ship.Root.style.left = x;
            for (int i = 0; i < lanes.Count; i++)
            {
                var l = i == 0 && foremanMode ? foremanLane : lanes[i];
                l.Root.style.left = x + Spots[Math.Min(i, Spots.Length - 1)];
                PlacePlate(l, smallShip ? SmallShipStep : ShipStep);
            }
            if (petSprite != null) petSprite.EnableInClassList("scene-pet-clear", false);
        }

        /// <summary>Thieving's sack, Crafting's and Smithing's crate, Cooking's table, Construction's pile, Herblore's or Fletching's rack, or what flies off, over the target's frame; in the strip they are as big as their clip, from ownAt.</summary>
        void PlaceExtra(Lane l, AnimSprite s, Clip clip, int ownAt)
        {
            bool own = (Theft || Craft || Brew || Fletch) && clip != null;
            int px = (own ? clip.Size : 48) * l.Scale;
            s.style.width = px;
            s.style.height = px;
            s.style.left = (own ? ownAt : l.TargetAt) * l.Scale;
        }

        /// <summary>Who's on stage: everyone; the foreman stands in for you.</summary>
        void ApplyVisibility()
        {
            if (foremanLane != null) Ui.Show(foremanLane.Root, foremanMode);
            for (int i = 0; i < lanes.Count; i++) Ui.Show(lanes[i].Root, i < lanesShown && (i > 0 || !foremanMode));
        }

        /// <summary>Shows this many lanes (from the first; portrait has no room for a full crew) and counts the rest on the tag.</summary>
        void ShowLanes(int count)
        {
            int more = moreTag != null ? lanes.Count - count : 0;
            lanesShown = more > 0 ? count : int.MaxValue;
            ApplyVisibility();
            if (more == moreShown) return;
            moreShown = more;
            Ui.Show(moreTag, more > 0);
            if (more <= 0) return;
            Ui.SetText(moreText, "+" + more + (more == 1 ? " WORKER" : " WORKERS")); // a bare "+3" reads as loot
            HoverCard.Hint(moreTag, more == 1 ? "1 more worker is on the job" : more + " more workers are on the job");
        }

        /// <summary>Where a lane's loot rises: its own target, or the last shown one's for a worker there's no room for.</summary>
        Lane PopLane(Lane l)
        {
            int last = lanesShown - 1;
            return last < lanes.Count && lanes.IndexOf(l) > last ? lanes[last] : l;
        }

        bool Portrait()
        {
            for (var p = Root.parent; p != null; p = p.parent) if (p.ClassListContains("portrait")) return true;
            return false;
        }

        /// <summary>While you tend the shown pen animal yourself: its care kind's verb (feed, play, groom); else null.</summary>
        string CareVerb()
        {
            if (foremanMode || node == null || game.TendingSlot < 0 || ActiveNode() != node) return null;
            return CareVerbs[(int)game.TendingCare];
        }

        /// <summary>The shown node's own scene verb (NodeDef.SceneVerb) when its clips exist, else the skill's.</summary>
        string SceneVerb()
        {
            string v = VerbFor(verb, node, CareVerb());
            return strip != null && node != null ? StripVerb(v, node) : v;
        }

        /// <summary>Strip mode's own worker clips where there are any (art/fish_poses.py): the node's (the shrimp spot hauls
        /// a pot), else the verb's; a theft's by its kind.</summary>
        internal static string StripVerb(string v, NodeDef node)
        {
            if (node.Theft != null && Clip.Load("player_" + TheftVerb(node.Theft.Kind)) != null) return TheftVerb(node.Theft.Kind);
            if (Art.Load("Anim", "player_" + node.Id + "_sailor") != null) return node.Id + "_sailor"; // a sailor's big clip (SceneKit.WorkerClip)
            foreach (var s in new[] { node.Id + "_strip", node.SceneVerb + "_strip", v + "_strip" })
                if (Clip.Load("player_" + s) != null) return s;
            return v;
        }

        /// <summary>Thieving's motions (thief_poses.py VERBS).</summary>
        static string TheftVerb(TheftKind kind)
        {
            switch (kind)
            {
                case TheftKind.Chest: return "pick_strip";
                case TheftKind.BreakIn: return "pry_strip";
                case TheftKind.Heist: return "wheel_strip";
                default: return "creep_strip";
            }
        }

        /// <summary>The worker's verb for a node: the care kind's (care, or null) when its clips exist, else the node's own
        /// scene verb, else the skill's. The title screen picks it the same way.</summary>
        internal static string VerbFor(string skillVerb, NodeDef node, string care)
        {
            if (care != null && Clip.Load("player_" + care) != null) return care;
            string v = node != null ? node.SceneVerb : null;
            return v != null && Clip.Load("player_" + v) != null ? v : skillVerb;
        }

        /// <summary>
        /// Spreads the lanes evenly: equal gaps between them and at both ends. When they don't fit (portrait, 5 lanes)
        /// they pin to both edges and overlap by the same amount each; lanes are drawn in order, so every worker
        /// stands in front of the previous lane's target and stays visible.
        /// </summary>
        /// <summary>Where the first lane's target stands, in world x (yours; while the foreman runs things, the first
        /// hired worker's): the furnace's middle while smelting (art/forge.py FURN; in the strip forge_bench.py FX0, FX1), the anvil's while smithing, else the
        /// frame's middle. NaN before layout. SkillPanel lines Smithing's backdrop up with it.</summary>
        public float TargetWorldX()
        {
            Lane l = null;
            for (int i = foremanMode ? 1 : 0; i < lanes.Count && l == null; i++)
                if (lanes[i].Tree != null && lanes[i].Root.resolvedStyle.display != DisplayStyle.None) l = lanes[i];
            if (l == null) return float.NaN;
            var b = l.Tree.worldBound;
            if (float.IsNaN(b.width) || b.width <= 0) return float.NaN;
            float at = laneVerb == "smelt_strip" ? 30.5f : laneVerb == "smith_strip" ? 23f : laneVerb == "smelt" ? 28.5f : laneVerb == "smith" ? 18.5f : 24f;
            return b.xMin + at * b.width / 48f;
        }

        void PlaceLanes()
        {
            float w = stage.resolvedStyle.width;
            if (float.IsNaN(w) || w <= 0 || lanes.Count == 0) return;
            if (Ship && ship != null) { ShowLanes(lanes.Count); PlaceAboard(w); return; }
            // With the foreman in charge, they stand where you were and you're out of the line-up.
            var shown = new List<Lane>(lanes);
            if (foremanMode) shown[0] = foremanLane;
            // The pet stands 34 px left of the player's lane: when the lanes are pinned to the edges (narrow portrait
            // stage), keep that strip clear so the pet isn't cut in half.
            float petRoom = petShown && petSprite.parent == shown[0].Root ? PetOverhang : 0;
            if (Skiff) petRoom = SkiffSpill; // the pet is aboard; her stern sticks out left of the lane
            if (Theft) petRoom = Mathf.Max(petRoom, TheftSackRoom); // your sack stands left of your lane
            float total = 0;
            laneUnits = LaneUnits;
            // Portrait: a crew that doesn't fit is you (or the foreman) and the first worker; a tag counts the others. A trap and
            // its beast, or a jar and its wisp, leave no room for a worker beside you.
            int keep = WideJob(node) && !foremanMode ? 1 : 2;
            if (shown.Count > keep && Portrait())
            {
                if (WideJob(node)) laneUnits = JobRoom(node);
                foreach (var l in shown) total += LaneWidth(l);
                laneUnits = LaneUnits;
                if (w - total < (Theft ? petRoom * (shown.Count + 1) : 0)) shown.RemoveRange(keep, shown.Count - keep);
                total = 0;
            }
            ShowLanes(shown.Count);
            int n = shown.Count;
            int room = Skiff ? SkiffRoom : jobClip != null ? JobRoom(node) : Brew ? RackRoom : Build ? BuildRoom : 0;
            if (room > 0)
            {
                int scales = 0;
                foreach (var l in shown) scales += l.Scale;
                if (room * scales <= w) laneUnits = room;
                else if (WideJob(node)) // a beast's back (or a wisp's glow) may go behind the next worker, no more than it has to
                {
                    if (PlaceWide(shown, w)) return;
                    laneUnits = Math.Max(LaneUnits, (int)(w / scales));
                }
            }
            foreach (var l in shown) total += LaneWidth(l);
            float spare = w - total;
            bool fits = n == 1 || (Theft ? spare >= petRoom * (n + 1) : spare >= 0); // a theft: the gap has to hold the sack
            if (!fits) spare -= petRoom;
            float gap = fits ? spare / (n + 1) : spare / (n - 1);
            float x = fits ? gap : petRoom;
            if (Plates)
            {
                foreach (var l in shown) // the way to the next worker's middle (they all stand at 2x)
                {
                    float step = n == 1 ? w : LaneWidth(l) + gap - PlateMiddle * (l.Scale - HelperScale);
                    PlacePlate(l, step);
                    bool bare = Build ? n > 1 && laneUnits < BuildRoom
                        : l != lanes[0] && ((Theft || Craft || Fletch) && step < TheftCrowded || Brew && laneUnits < RackRoom);
                    if (bare != l.Bare) { l.Bare = bare; FillCreel(l); }
                }
                if (petSprite != null) petSprite.EnableInClassList("scene-pet-clear", Theft && x >= TheftPetRoom);
            }
            // A single lane wider than the stage: shrink it to fit, from its bottom-left corner (.scene-lane transform-origin).
            float shrink = n == 1 && total > w ? w / total : 1f;
            if (shrink < 1f) x = 0;
            foreach (var l in lanes) l.Root.style.scale = new Scale(Vector2.one);
            foreach (var l in shown)
            {
                l.Root.style.left = x;
                if (shrink < 1f) l.Root.style.scale = new Scale(new Vector2(shrink, shrink));
                x += LaneWidth(l) + gap;
            }
        }

        /// <summary>A phone's hunt or wisp: you alone at the stage's width (a little smaller if it's narrower than that), or the foreman with the
        /// first worker at the right. False: more of them than that, which spread out as anywhere.</summary>
        bool PlaceWide(List<Lane> shown, float w)
        {
            if (shown.Count > 2 || shown.Count == 2 && !foremanMode) return false;
            var l = shown[shown.Count - 1];
            int to = WideTo(node);
            float need = (to - WideFrom(node)) * l.Scale;
            float shrink = w >= need - 6 * l.Scale ? 1f : w / need; // a few leaves may be cut off
            foreach (var each in lanes) each.Root.style.scale = new Scale(Vector2.one);
            if (shown.Count == 2) shown[0].Root.style.left = 0f;
            l.Root.style.scale = new Scale(new Vector2(shrink, shrink));
            l.Root.style.left = w - to * l.Scale * shrink - Mathf.Max(0, (w - need) / 2f);
            PlacePlate(l, w);
            return true;
        }

        /// <summary>Strip mode and Mining: a worker's plate (you have none), as wide as the space to the next one allows.</summary>
        void PlacePlate(Lane l, float step)
        {
            if (l.Bar == null) return;
            float width = Mathf.Floor(Mathf.Min(mine != null ? PlateMine : PlateHelper, step - 4));
            l.Bar.style.width = width;
            if (l.BarTime != null) Ui.Show(l.BarTime, width >= PlateTimeFrom); // a crowded phone: just the ore
            l.Bar.style.left = PlateMiddle * l.Scale - Mathf.Floor(width / 2f);
        }

        /// <summary>A worker and target, or just the foreman (no target).</summary>
        float LaneWidth(Lane l) { return (Skiff || jobClip != null && l != foremanLane ? laneUnits : l == foremanLane ? 48 : Math.Max(laneUnits, l.Units)) * l.Scale; }

        /// <summary>The foreman's lane: the standing figure only, drawn first (behind the crew).</summary>
        Lane ForemanLane()
        {
            if (foremanLane != null) return foremanLane;
            int frame = 48 * MainScale;
            var l = new Lane { Who = "foreman", Scale = MainScale, Root = Ui.Div("scene-lane", "lane-main", "lane-foreman") };
            l.Worker = new AnimSprite(frame, "scene-player");
            var u = game.ForemanUpgrade(skill.Id);
            if (u != null) HoverCard.Attach(l.Worker, () => new HoverRef(WikiKind.Upgrade, u.Id));
            l.Popups = Ui.Div("scene-popups");
            l.Popups.pickingMode = PickingMode.Ignore;
            l.Pops = new PopLayer(l.Popups, game);
            l.Root.Add(l.Worker);
            l.Root.Add(l.Popups);
            l.Idle = foremanIdle;
            l.Chop = foremanPoint;
            l.Worker.Play(foremanIdle, 2f, true);
            stage.Insert(0, l.Root);
            foremanLane = l;
            return l;
        }

        void SetForemanMode(bool on)
        {
            if (on == foremanMode) return;
            foremanMode = on;
            if (on) ForemanLane();
            ApplyVisibility();
            hits = sessionLogs = 0;
            PlaceLanes();
        }

        Lane NewLane(string who, int scale)
        {
            int frame = 48 * scale;
            var l = new Lane { Who = who, Scale = scale, Root = Ui.Div("scene-lane", who == "player" ? "lane-main" : "lane-helper") };
            l.Stroke = lanes.Count * 0.37f; // the crew's hands aren't in step (Crafting, Smithing)
            l.Worker = new AnimSprite(frame, "scene-player");
            l.Tree = new AnimSprite(frame, "scene-tree");
            // Hovering a target (tree, rock, spot, anvil, fire, NPC) shows the node's card.
            var hover = l.Tree as VisualElement;
            if (Plates)
            {
                l.Hover = hover = Ui.Div("chore-target");
                hover.style.left = (48 - 26) * scale;
                l.Root.Add(hover);
            }
            HoverCard.Attach(hover, () => node != null ? new HoverRef(WikiKind.Node, node.Id) : new HoverRef());
            l.Tree.style.marginLeft = (48 - 26) * scale - frame; // anim.py TREE_OFFSET
            l.Popups = Ui.Div("scene-popups");
            l.Popups.pickingMode = PickingMode.Ignore;
            l.Pops = new PopLayer(l.Popups, game);
            l.Streak = Ui.Text("", "scene-streak");
            l.Streak.pickingMode = PickingMode.Ignore;
            l.Popups.Add(l.Streak);
            l.Root.Add(l.Worker);
            l.Root.Add(l.Tree);
            // In a strip or the mine only the workers have a plate: yours was removed (the page header shows your progress).
            if (!Plates || who != "player")
            {
                l.Bar = Ui.Div("lane-bar");
                l.Bar.pickingMode = PickingMode.Ignore;
                l.BarFill = Ui.Div("lane-bar-fill");
                l.BarFill.pickingMode = PickingMode.Ignore;
                l.Bar.Add(l.BarFill);
            }
            if (Brew)
            {
                l.Rack = new AnimSprite(frame, "chore-burst");
                l.Rack.Show(Clip.Load("brew_rack"), 0);
                l.Root.Add(l.Rack);
                l.Glow = new AnimSprite(frame, "chore-burst");
                l.Simmer = new AnimSprite(frame, "chore-burst");
                l.Glow.style.left = l.Simmer.style.left = l.TargetAt * scale;
                l.Root.Add(l.Glow);
                l.Root.Add(l.Simmer);
            }
            if (Scribe)
            {
                l.Glow = new AnimSprite(frame, "chore-burst");
                l.Glow.style.left = l.TargetAt * scale;
                l.Root.Add(l.Glow);
            }
            if (strip != null)
            {
                l.Burst = new AnimSprite(Plant ? TossPx * scale : frame, "chore-burst");
                l.Burst.pickingMode = PickingMode.Ignore;
                l.Burst.style.left = (Plant ? TossAt : l.TargetAt) * scale;
                l.BurstDone = () => { l.Bursting = false; Ui.Show(l.Burst, false); FillCreel(l); };
                Ui.Show(l.Burst, false);
                l.Creel = new AnimSprite(frame, "chore-burst");
                l.Creel.pickingMode = PickingMode.Ignore;
                l.Creel.style.left = Plant ? 0 : l.TargetAt * scale;
                if (Plant) l.Root.Insert(0, l.Creel); else l.Root.Add(l.Creel);
                FillCreel(l);
                if (Rite)
                {
                    l.Rite = new RiteFx(l.Root, "chore-burst");
                    l.Rite.Place(scale);
                    l.Rite.Show(node, shrine);
                }
                l.Root.Add(l.Burst);
                if (l.Bar != null)
                {
                    l.BarIcon = Ui.Div("sprite", "farm-plate-icon");
                    l.Bar.Add(l.BarIcon);
                    Ui.NoPicking(l.Bar);
                    SetPlateIcon(l);
                }
            }
            else if (mine != null && l.Bar != null)
            {
                l.BarIcon = Ui.Div("sprite", "farm-plate-icon");
                l.Bar.Add(l.BarIcon);
                l.BarTime = Ui.Text("", "farm-plate-text");
                l.Bar.Add(l.BarTime);
                Ui.NoPicking(l.Bar);
                SetPlateIcon(l);
            }
            if (l.Bar != null)
            {
                Ui.Show(l.Bar, false);
                l.Root.Add(l.Bar);
            }
            l.Root.AddToClassList("lane-barred"); // stands a little higher, over its bar
            l.Root.Add(l.Popups);
            return l;
        }

        /// <summary>The plate shows what the node gives most often.</summary>
        void SetPlateIcon(Lane l)
        {
            if (l.BarIcon == null || node == null) return;
            if (node.Outputs.Count > 0) Art.Set(l.BarIcon, Art.Item(node.Outputs[0].ItemId));
            else if (node.Repair > 0) Art.Set(l.BarIcon, Art.Node(node));
            else if (node.Inputs.Count > 0) Art.Set(l.BarIcon, Art.Item(node.Inputs[0].ItemId)); // a well makes no item: the glyph it takes
        }

        // ---------------- Events ----------------

        void OnCompleted(ActionCompletedInfo info)
        {
            if (game.IsSimulating || info.SkillId != skill.Id || node == null || info.NodeId != node.Id || Root.panel == null || lanes.Count == 0) return;
            // Each lane is one crew member (SkillAction's crew: you first).
            var lane = lanes[Math.Min(info.Member, lanes.Count - 1)];
            if (info.Mirrored) { sessionLogs++; Mirrored(lane, info); return; }
            if (lane == lanes[0]) petHop = 0; // the pet cheers the player's own hits
            hits++;
            if (info.Failed) { Caught(lane, info.Member == 0 ? info.Damage : 0); return; } // a worker's Stature is hidden
            sessionLogs++;
            Land(lane, info);
        }

        /// <summary>Mirror Philter: your reflection's go, just after yours lands: its loot pops beside yours, named. The job itself goes no
        /// further (its stages follow your own hands).</summary>
        void Mirrored(Lane lane, ActionCompletedInfo info)
        {
            double xp = info.Xp;
            bool doubled = info.Doubled;
            ItemStack? got = info.Gained.Count > 0 ? info.Gained[0] : (ItemStack?)null;
            UiRoot.After(MirrorAfter, () =>
            {
                if (Root.panel == null || !lanes.Contains(lane)) return;
                PopLane(lane).Pops.Text("Reflection", "scene-popup-text", "scene-popup-mirror", null, lane.TargetAt * lane.Scale, 1.2f);
                if (got.HasValue) Popup(lane, got.Value, doubled);
                if (xp > 0) XpPopup(lane, xp);
            });
        }

        const float MirrorAfter = 0.35f;

        /// <summary>A foreman trip: the next hired worker lands (they take turns) and the foreman points.</summary>
        void OnForeman(ActionCompletedInfo info)
        {
            if (game.IsSimulating || !foremanMode || info.SkillId != skill.Id || node == null || info.NodeId != node.Id
                || Root.panel == null || lanes.Count < 2) return;
            int m = lanes.Count - 1;
            var lane = lanes[1 + hits % m];
            hits++;
            sessionLogs++;
            Land(lane, info);
            if (foremanSail != null) foremanLane.SinceImpact = 0;
            else if (foremanPoint != null)
                foremanLane.Worker.Play(foremanPoint, 8f, false, () => foremanLane.Worker.Play(foremanIdle, 2f, true));
        }

        // Level-up burst around the player: the scene flashes gold, a ring and sparks burst out, "LEVEL n" floats up.
        // Motion is USS transitions (".level-*") started a frame after each piece is added.
        static readonly Vector2[] SparkDirs =
        {
            new Vector2(0, -1), new Vector2(0.7f, -0.7f), new Vector2(1, 0), new Vector2(0.7f, 0.7f), new Vector2(0, 1),
            new Vector2(-0.7f, 0.7f), new Vector2(-1, 0), new Vector2(-0.7f, -0.7f), new Vector2(0.35f, -1.1f), new Vector2(-0.4f, -1.05f),
        };

        void OnLevelUp(string skillId, int level)
        {
            if (game.IsSimulating || skillId != skill.Id || Root.panel == null || lanes.Count == 0) return;
            var layer = lanes[0].Popups;

            var flash = Ui.Div("level-flash");
            Ui.FloatUp(Root, flash, "level-flash-out", 0.7f);
            var ring = Ui.Div("level-ring");
            Ui.FloatUp(layer, ring, "level-ring-go", 0.8f);
            foreach (var d in SparkDirs)
            {
                var spark = Ui.Div("level-spark");
                Ui.FloatUp(layer, spark, "level-spark-go", 0.8f);
                var to = d * 95f;
                UiRoot.After(0.02f, () => spark.style.translate = new Translate(to.x, to.y));
            }
            Ui.FloatUp(layer, Ui.Text("LEVEL " + level, "level-pop"), "level-pop-rise", 1.8f);
        }

        // ---------------- Pet and proficiency ----------------

        void OnPetFound(PetDef found)
        {
            if (game.IsSimulating || found.SkillId != skill.Id || Root.panel == null || lanes.Count == 0) return;
            SyncPet();
            petHop = 0; // it hops in; the game screen announces it (RareFindFx, or a toast)
        }

        /// <summary>A proficiency milestone (25, 50, 75, 99) on one of this skill's nodes: a banner with what it gives. False
        /// when the scene can't show it now (not on screen, or the last banner is still up): the game screen shows a toast.</summary>
        public bool ShowMilestone(string nodeId, int level)
        {
            if (lanes.Count == 0 || !FxPaint.Visible(Root) || Time.unscaledTime < bannerFreeAt) return false;
            var n = game.Content.Node(skill.Id, nodeId);
            if (n == null) return false;
            string gives = null;
            foreach (var step in Proficiency.Tree(n)) if (step.Level == level && step.Lines.Count > 0) gives = step.Lines[0];
            bannerFreeAt = Time.unscaledTime + BannerTurn;
            ShowBanner(Art.Node(n), n.Name, "Proficiency " + level, gives, "scene-banner-proficiency");
            return true;
        }

        /// <summary>When the banner showing now has risen out of the way, so two never pile up on the same spot.</summary>
        float bannerFreeAt;
        const float BannerTurn = 2.9f;

        /// <summary>A banner across the top of the scene, in the banner kit: the icon in a frame, the heading in small caps
        /// between ◆ gems, the name on a small plank and an optional detail line (what a proficiency step gives); rises and
        /// fades.</summary>
        void ShowBanner(Texture2D icon, string name, string heading, string detail, string tone)
        {
            var b = Banner.Card("scene-banner", tone);
            b.Add(Banner.Frame(Art.Sprite(icon, 0, name), "scene-banner-frame"));
            var text = Ui.Div("scene-banner-text");
            var head = Ui.Div("row", "scene-banner-head");
            head.Add(Banner.Gem("scene-banner-gem"));
            head.Add(Ui.Text(heading.ToUpperInvariant(), "scene-banner-head-text"));
            head.Add(Banner.Gem("scene-banner-gem"));
            text.Add(head);
            text.Add(Banner.Plank(name.ToUpperInvariant(), true, "scene-banner-plank"));
            if (detail != null) text.Add(Ui.Text(detail, "scene-banner-detail"));
            b.Add(text);
            Ui.NoPicking(b);
            Ui.FloatUp(Root, b, "scene-banner-rise", 3.2f);
        }

        /// <summary>Puts the pet next to the player once it's owned (the main lane is made lazily).</summary>
        void SyncPet()
        {
            if (pet == null || lanes.Count == 0) return;
            bool owned = Completion.HasPet(game.State, pet.Id);
            if (owned && petSprite.parent != lanes[0].Root) { lanes[0].Root.Insert(0, petSprite); if (lanes[0].Boat != null) lanes[0].Boat.Root.SendToBack(); } // behind the player
            if (owned != petShown) { petShown = owned; Ui.Show(petSprite, owned); }
        }

        /// <summary>A little arc: up and down over HopSeconds after a hit, plus an idle hop now and then.</summary>
        void TickPet(float dt)
        {
            if (!petShown) return;
            petHop += dt;
            petIdle += dt;
            if (petIdle >= IdleHopEvery) { petIdle = 0; if (petHop > HopSeconds) petHop = 0; }
            float y = petHop < HopSeconds ? Mathf.Sin(petHop / HopSeconds * Mathf.PI) * 10f : 0f;
            if (Skiff && lanes[0].Boat != null) y -= lanes[0].Boat.HeaveAt(SkiffPet); // on the bow, or her deck
            else if (Ship) y -= ship.HeaveAt(smallShip ? SmallShipPet : ShipPet) - lanes[0].Heave;
            petSprite.style.translate = new Translate(0, -y);
        }

        void Caught(Lane lane, int damage)
        {
            lane.SinceImpact = 0;
            if (PopLane(lane) == lane) // not over a worker who wasn't
                lane.Pops.Text("Caught!" + (damage > 0 ? "  −" + damage + " Stature" : ""), "scene-popup-text", "scene-popup-danger", null,
                    lane.TargetAt * lane.Scale, 1.2f);
            if (Clip.Load(node.Id + (Theft ? "_caught" : "_alert")) != null) SetTree(lane, TreeState.Alert);
        }

        void Land(Lane lane, ActionCompletedInfo info)
        {
            lane.SinceImpact = 0;
            lane.Logs++;
            if (info.Gained.Count > 0) Popup(lane, info.Gained[0], info.Doubled);
            if (info.Xp > 0) XpPopup(lane, info.Xp);
            ShowStreak(lane);
            // What flies off the target where the tool lands (the target's frame: TargetAt units in, 48 units square).
            float s = lane.Scale, frameLeft = lane.TargetAt * s;
            // A pick lands on the rock's crown (anim.py ROCK_STRIKE), a hammer on the bar (anvil_clips), others lower down.
            float hitX = 20, hitY = 34;
            if (laneVerb == "mine") { hitX = 19; hitY = 20; }
            else if (laneVerb == "smith") { hitX = 13; hitY = 27; }
            else if (laneVerb == "smelt") { hitX = 8; hitY = 38; } // the metal splashing into the mould (art/forge.py MOULD)
            bool junk = node.Forage != null && info.Gained.Count > 0 && info.Gained[0].ItemId == node.Forage.JunkItemId;
            // A quest step's coins aren't what its basket is for: they fly in, and it's no fuller.
            bool coins = info.Gained.Count > 0 && node.Outputs.Count > 0 && info.Gained[0].ItemId != node.Outputs[0].ItemId && Clip.Load(node.Id + "_coins") != null;
            if (info.Gained.Count > 0 && !junk && !coins && !info.Burnt) lane.Kept++;
            if (strip == null) { if (!Starstone) particles.Hit(lane.Popups, skill.Id, frameLeft + hitX * s, hitY * s, frameLeft, 46 * s, lane.Scale); }
            else if (Skiff) lane.Boat.Land(info.Gained.Count > 0);
            else if (Ship) ship.Land(info.Gained.Count > 0);
            else if (Brew || Fletch) Shelve(lane);
            else if (jobClip == null) BurstOff(lane, info.Burnt ? "_burnt" : junk ? "_weed" : coins ? "_coins" : info.Gained.Count > 0 ? "_find" : "_burst"); // (a job's own frames show the go landing)
            // A rare find flies to the Bank (the node's own drops only: bird nests and wish orbs have their own fanfare).
            var drops = node.Forage != null ? ForageDef.Loot(node, 1) : node.Outputs;
            foreach (var g in info.Gained)
                if (!node.SiftsSeeds && Rarity.IsRare(Rarity.OfItem(drops, g.ItemId))) LootFlight.Fly(Art.Item(g.ItemId), PopLane(lane).Popups);
            if (boatKind != null || workClip != null || jobClip != null || lane.State != TreeState.Idle && lane.State != TreeState.Hit) return;
            bool deplete = lane.Logs % FellEvery == 0 && (Plant || Starstone || Clip.Load(node.Id + "_deplete") != null);
            SetTree(lane, deplete ? TreeState.Deplete : TreeState.Hit);
            if (deplete && !Plant && !Starstone)
            {
                // Dust rolls out as it comes down (the deplete clip lands about half a second in; a tall tree takes longer
                // and lies further out).
                var layer = lane.Popups;
                float x = (tallClip != null ? TrunkAt + 30 : lane.TargetAt + 24) * lane.Scale, ground = 46 * lane.Scale;
                UiRoot.After(tallClip != null ? 0.7f : 0.45f, () => { if (layer.panel != null) particles.Dust(layer, x, ground); });
            }
        }

        /// <summary>Strip mode: what flies off as the action lands ("_find" when a sift turned up a seed, a fish bit or a
        /// pick came off, "_weed" for a weed, "_coins" for a quest step's coins; "_burst" when nothing did, or there's no such clip; "_burnt": any burnt dish's smoke).</summary>
        void BurstOff(Lane l, string what)
        {
            var clip = Clip.Load(what == "_burnt" ? "cook_burnt" : node.Id + what) ?? Clip.Load(node.Id + "_burst");
            if (clip == null) return;
            l.Bursting = true;
            Ui.Show(l.Burst, true);
            l.Burst.Play(clip, TargetHitFps, false, l.BurstDone);
        }

        /// <summary>Fishing, Foraging, Thieving, Crafting, Smithing, Fletching, Cooking, Construction, Inscription and Herblore: the catches, picks, hauls, pieces, dishes or potions so far in the creel, basket, sack, crate, table, case or rack, five to a load (then a fresh one).</summary>
        void FillCreel(Lane l)
        {
            if (l.Creel == null) return;
            Ui.Show(l.Creel, creelClip != null && !l.Bare);
            if (l.Rack != null) Ui.Show(l.Rack, !l.Bare);
            if (creelClip != null) l.Creel.Show(creelClip, Brew ? l.Kept % FellEvery : CreelFrame(creelClip, l.Kept));
        }

        /// <summary>Herblore and Fletching: the new potion, bow or arrow flies to its place on the rack. The fifth fills it: a potion rack sparkles and
        /// starts empty again (FillCreel, once the clip has played), a bow rack stays full until the next one.</summary>
        void Shelve(Lane l)
        {
            if (l.Bare || l.Kept == 0) return;
            int slot = (l.Kept - 1) % FellEvery;
            l.Creel.Show(creelClip, slot);
            BurstOff(l, "_find" + slot);
        }

        /// <summary>Herblore: the brew at this frame of the brewer's, and the fire under it.</summary>
        void ShowBrew(Lane l, int frame)
        {
            if (!Brew || l.Glow == null) return;
            l.Glow.Show(glowClip, frame);
            if (l.Simmer.Current != simmerClip) l.Simmer.Play(simmerClip, SimmerFps, true);
        }

        /// <summary>Inscription: the spell at this frame over the scribe while they write, nothing while they rest.</summary>
        void CastSpell(Lane l, bool writing, int frame)
        {
            if (l.Glow == null) return;
            if (writing != l.Casting) Ui.Show(l.Glow, l.Casting = writing);
            if (writing) l.Glow.Show(spellClip, frame);
        }

        /// <summary>The creel's frame after this many catches.</summary>
        internal static int CreelFrame(Clip clip, int catches) { return catches == 0 ? 0 : (catches - 1) % (clip.Count - 1) + 1; }

        /// <summary>Strip mode: the target moves with the worker's hands.</summary>
        void Swing(Lane l, double progress)
        {
            if (Craft)
            {
                int hand = CraftHand(l.Stroke);
                l.Worker.Show(l.Chop, CraftWorker(l.Chop, progress, hand));
                l.Tree.Show(workClip, IsCook(node) ? CookPart(progress, hand, l.SinceImpact) : CraftPart(workClip, progress, hand));
                if (Scribe) CastSpell(l, true, CraftPart(spellClip, progress, hand));
                return;
            }
            // A chest, break-in or heist can take a minute: its work goes round by the clock, not over the progress.
            bool round = Theft && node.Theft.Kind != TheftKind.Pickpocket;
            l.Worker.Show(l.Chop, PerGo(l.Chop) ? JobFrame(l.Logs, l.SinceImpact, progress, HandFrames) : round ? RoundPose(l.Chop, l.SinceImpact) : Frame(l, progress));
            if (jobClip != null) l.Tree.Show(jobClip, JobFrame(node, l.Logs, l.SinceImpact, progress));
            else if (workClip != null) l.Tree.Show(workClip, round ? RoundPose(workClip, l.SinceImpact) : Pose(workClip, l.SinceImpact, progress));
            if (Brew) ShowBrew(l, Pose(glowClip, l.SinceImpact, progress));
        }

        /// <summary>Devotion: the fire and the offering, with the worker's hands (progress 0: at rest).</summary>
        void TickRite(Lane l, float dt, double progress)
        {
            if (l.Rite == null) return;
            var o = progress > 0 ? game.Offering(Devotion.Patron(game.Content, game.State)) : null;
            l.Rite.Tick(dt, l.Logs, l.SinceImpact, progress > 0 ? Pose(HandFrames, l.SinceImpact, progress) : 0, o != null ? o.ItemId : null, strip.Tint, strip.FireGlow);
        }

        /// <summary>Devotion: another patron: their shrine, and a new rite for them.</summary>
        void SyncShrine()
        {
            if (!RiteFx.Is(node) || game.State.Patron == shrine) return;
            shrine = game.State.Patron;
            strip.ShowLand(LandId(node, shrine, house));
            foreach (var l in lanes) { l.Logs = 0; SetTree(l, TreeState.Idle); if (l.Rite != null) l.Rite.Show(node, shrine); }
        }

        /// <summary>Construction: a level that takes the house to its next stage.</summary>
        void SyncHouse()
        {
            if (!IsBuild(node)) return;
            int now = Home.BuildStage(game.State.Level(skill.Id));
            if (now == house) return;
            house = now;
            strip.ShowLand(LandId(node, shrine, house));
        }

        /// <summary>Crafting, Smithing: the hands' frame this many seconds into their loop.</summary>
        internal static int CraftHand(float seconds) { return (int)(seconds * CraftFps) % CraftSteps; }

        /// <summary>The worker's frame: a crafter's hands are one loop, a smith's or builder's a loop per part of the work.</summary>
        internal static int CraftWorker(Clip clip, double progress, int hand) { return clip.Count > CraftSteps ? CraftPart(clip, progress, hand) : hand; }

        /// <summary>Crafting, Smithing, Inscription, Construction: the piece's frame at this progress; clay, a furnace, the altar, glass and paint have a few per part, moving with the hands.</summary>
        internal static int CraftPart(Clip clip, double progress, int hand)
        {
            int spin = Math.Max(1, clip.Count / CraftParts), part = Math.Max(0, Math.Min(CraftParts - 1, (int)(progress * CraftParts)));
            return part * spin + hand % spin;
        }

        /// <summary>Cooking: the station's frame: the food at this progress, or nothing on it just after a dish came off; the pan, peel
        /// and stew move with the hands.</summary>
        internal static int CookPart(double progress, int hand, float sinceImpact)
        {
            int part = sinceImpact < CookEmpty ? CraftParts : Math.Max(0, Math.Min(CraftParts - 1, (int)(progress * CraftParts)));
            return part * CookSpin + hand * CookSpin / CraftSteps;
        }

        /// <summary>Seconds the streak hangs beside the target after a harvest before fading (the next harvest renews it).</summary>
        const float StreakHold = 1.0f;

        /// <summary>"Session streak: n" slides out of the target's right side and hovers there, half way up.</summary>
        void ShowStreak(Lane lane)
        {
            var e = lane.Streak;
            Ui.SetText(e, "SESSION STREAK: " + sessionLogs);
            e.style.left = (Craft || Fletch ? CraftCrateAt : Plant || jobClip != null || Brew || Skiff ? PlantRight : tallClip != null ? TrunkAt + 10 : lane.TargetAt + 36) * lane.Scale; // the target's right edge (its frame is 48 units, drawn centred)
            e.style.top = (Craft || Fletch ? 14 : 24) * lane.Scale; // half way up the frame (USS shifts it up by half its height); clear of the crate
            if (lane.StreakLeft > 0) Ui.Pulse(e, "scene-streak-pop", 0.1f); // renewed while still out
            lane.StreakLeft = StreakHold;
            e.AddToClassList("scene-streak-out");
        }

        /// <summary>Fades each lane's streak once its hold runs out, or at once when the session streak ends.</summary>
        void TickStreaks(float dt)
        {
            foreach (var l in lanes)
            {
                if (l.StreakLeft <= 0) continue;
                l.StreakLeft = sessionLogs == 0 ? 0 : l.StreakLeft - dt;
                if (l.StreakLeft <= 0) l.Streak.RemoveFromClassList("scene-streak-out");
            }
        }

        void Click()
        {
            var active = ActiveNode();
            if (active == null)
            {
                // Clicking an idle scene starts working the target shown.
                string reason;
                if (node != null) game.StartSkill(skill.Id, node.Id, out reason);
                return;
            }
            game.ActiveClick(); // the swing shows in OnActiveClicked, as for a click on the node card or action bar
        }

        /// <summary>Any active click on this scene's node (scene, node card, action bar) is a quick extra swing.</summary>
        void OnActiveClicked()
        {
            if (game.IsSimulating || Root.panel == null || lanes.Count == 0 || ActiveNode() != node || node == null) return;
            if (Stunned()) return; // a caught thief's clicks do nothing (SkillAction.ActiveClick): no swing, no purse
            if (petHop > HopSeconds) petHop = 0;
            if (Craft) { lanes[0].Stroke = (lanes[0].Stroke + CraftTap) % (CraftSteps / CraftFps); return; }
            // Show the hit even if it didn't finish the action.
            var main = lanes[0];
            // (At the bowyer's bench it would clear the bench: nothing. A theft, a barn chore, a spell or a brew only throws up a puff: the impact is the purse coming away, the bale landing on the cart.)
            if (!Theft && !Brew && !Fletch && jobClip == null && main.SinceImpact > ImpactSeconds + RecoverSeconds) main.SinceImpact = 0;
            if (Skiff) main.Boat.Gust(); else if (Ship) ship.Gust();
            else if (strip != null && !main.Bursting) BurstOff(main, "_burst");
            if (boatKind == null && workClip == null && jobClip == null && main.State == TreeState.Idle) SetTree(main, TreeState.Hit);
        }

        /// <summary>Where the popups rise: over the target.</summary>
        float PopAt(Lane lane) { return lane.TargetAt * lane.Scale; }

        /// <summary>The loot rising off the target; a doubled roll adds a gold "x2" badge and a sparkle.</summary>
        void Popup(Lane lane, ItemStack gained, bool doubled)
        {
            var over = PopLane(lane);
            over.Pops.Loot(gained, PopAt(over) + 20 + (lane.Logs % 3) * 14, doubled ? 1.3f : 1.0f, doubled);
        }

        /// <summary>A faint "+7 xp" rising beside the loot, so skilling shows its xp like combat shows damage.</summary>
        void XpPopup(Lane lane, double xp)
        {
            if (!Settings.XpPopups) return;
            lane.Pops.Text("+" + Format.Whole(xp) + " xp", "scene-popup-xp-text", null, "scene-popup-xp",
                Math.Max(0, PopAt(lane) + (Plates ? 8 : -18)) + (lane.Logs % 3) * 10, 1.0f);
        }

        // ---------------- Tree state machine ----------------

        void SetTree(Lane l, TreeState s)
        {
            l.State = s;
            l.StateTime = 0;
            if (l.ToIdle == null) { l.ToIdle = () => SetTree(l, TreeState.Idle); l.ToEmpty = () => SetTree(l, TreeState.Empty); }
            if (boatKind != null) { l.Tree.Drop(); return; } // the boat is what's worked (SyncBoats)
            if (s == TreeState.Idle) ShowBrew(l, 0);
            switch (s)
            {
                case TreeState.Idle:
                    if (Craft || Fletch) l.Tree.Show(Clip.Load(node.Id + "_rest") ?? workClip, 0); // the raw piece, waiting on the bench or stove (a cold bar on the anvil)
                    else if (jobClip != null) l.Tree.Show(jobClip, JobFrame(node, l.Logs, 99f, 0));
                    else if (Plant || Starstone) l.Tree.Play(TreeClip("sway" + l.Logs % FellEvery), TargetIdleFps, true);
                    else if (tallClip != null) l.Tree.Show(tallClip, l.Logs % FellEvery);
                    else if (creelClip != null && !Theft && !Brew) l.Tree.Drop(); // nobody fishing: the line is reeled in
                    else l.Tree.Play(IdleClip(), Theft ? TheftIdleFps : TargetIdleFps, true);
                    break;
                case TreeState.Hit: l.Tree.Play(TreeClip(tallClip != null ? "shake" + l.Logs % FellEvery : "hit"), TargetHitFps, false, l.ToIdle); break;
                case TreeState.Deplete: l.Tree.Play(TreeClip(tallClip != null ? "fell" : "deplete"), FellFps, false, l.ToEmpty); break;
                case TreeState.Empty: l.Tree.Play(TreeClip(tallClip != null ? "stump" : "empty"), 0f, false); break;
                case TreeState.Respawn: l.Tree.Play(TreeClip(tallClip != null ? "grow" : "respawn"), tallClip != null ? TallGrowFps : RespawnFps, false, l.ToIdle); break;
                case TreeState.Alert: l.Tree.Play(TreeClip(Theft ? "caught" : "alert"), 6f, false, l.ToIdle); break;
            }
        }

        const float TheftIdleFps = 1.5f;

        /// <summary>The target at rest: a fishing spot nobody fishes, and a theft's mark or a cauldron in the strip, have a "rest" clip; else "idle".</summary>
        Clip IdleClip()
        {
            return (!working || Theft || Brew ? Clip.Load(node.Id + "_rest") : null) ?? TreeClip("idle");
        }

        Clip TreeClip(string name)
        {
            return Clip.Load(node.Id + "_" + name) ?? Clip.Load(node.Id + "_idle");
        }

        // ---------------- Per frame ----------------

        public override void Refresh()
        {
            if (!Available) return;
            float dt = Time.unscaledDeltaTime;
            particles.Tick(dt);
            var active = ActiveNode();
            var boosts = game.Boosts(skill.Id);
            // The foreman runs the crew while you're elsewhere (needs a hired worker to swing and the clips).
            var fnode = active == null && game.ForemanWorking(skill.Id) ? game.ForemanNode(skill.Id) : null;
            bool fm = fnode != null && HasArt(fnode) && foremanIdle != null && boosts.Workers > 1; // a lane per worker (SyncLanes)
            if (fm && fnode != node) foremanMode = false; // a new node: start the crew's turns afresh
            SetForemanMode(fm);

            // Show the active tree (or the foreman's), else keep the last one (or the first tree with art).
            var want = active != null && HasArt(active) ? active : fm ? fnode : (usual ?? FirstNodeWithArt());
            if (want != null && want.QuestId == null) usual = want;
            if (want != node)
            {
                node = want;
                var nodeBg = node != null ? Art.Load("Anim", "bg_" + node.Id) : null;
                if (nodeBg != null) SetBackground(nodeBg, node.Id); else SetBackground(skillBg, skill.Id); // not ??: Unity's null check
                SetGlow(nodeBg != null ? Art.Load("Anim", "bgglow_" + node.Id) : null);
                hits = sessionLogs = 0;
                if (mine != null && node != null) { mine.Show(node.Id); tallClip = Clip.Load(node.Id + "_tall"); }
                if (strip != null && node != null)
                {
                    boatKind = Boat.Of(node);
                    workClip = Clip.Load(node.Id + "_work");
                    jobClip = JobClip(node);
                    glowClip = Clip.Load(node.Id + "_glow");
                    spellClip = Clip.Load(node.Id + "_spell");
                    simmerClip = Clip.Load(node.Id + "_simmer");
                    tallClip = Clip.Load(node.Id + "_tall");
                    creelClip = Clip.Load(node.Id + "_creel");
                    shrine = game.State.Patron;
                    house = Home.BuildStage(game.State.Level(skill.Id));
                    strip.ShowLand(LandId(node, shrine, house));
                }
                tintedSprites = -1; // a glowing plant takes less of the hour's tint
                foreach (var l in lanes) { l.Logs = l.Kept = 0; SetTree(l, TreeState.Idle); SetPlateIcon(l); FillCreel(l); if (l.Rite != null) l.Rite.Show(node, shrine); }
            }
            else if (strip != null) { SyncShrine(); SyncHouse(); }
            if (active == null && !fm) sessionLogs = 0; // the session streak ends when the player switches off
            if (working != (active != null || fm))
            {
                working = !working; // the target switches between its rest and idle clips (a fishing spot's float)
                foreach (var l in lanes) if (l.State == TreeState.Idle) SetTree(l, TreeState.Idle);
            }
            SyncLanes(boosts); // workers, tool tier, the node (its scene verb, a ship) or the foreman pick the clips
            SyncPet();
            TickPet(dt);
            TickStreaks(dt);

            int n = lanes.Count;
            bool stunned = Stunned();
            if ((active != null || fm) && !stunned) SailPast(dt);
            PulseGlow();
            TickDayNight(dt);
            if (fm || active == null)
                foreach (var l in lanes) SyncBar(l, false, 0, 0); // bars only for a crew at work
            if (fm)
            {
                TickForemanScene(dt);
                return;
            }
            var sa = active != null ? game.CurrentAction as SkillAction : null;
            for (int i = 0; i < n; i++) // a lane per crew member
            {
                var l = lanes[i];
                l.StateTime += dt;
                if (l.State == TreeState.Empty && l.StateTime >= StumpSeconds) SetTree(l, TreeState.Respawn);
                l.Tree.Tick(dt);
                l.SinceImpact += dt;
                l.Stroke = (l.Stroke + dt) % (CraftSteps / CraftFps);
                if (l.Burst != null) l.Burst.Tick(dt);
                if (l.Simmer != null) l.Simmer.Tick(dt);
                // Each member swings on their own: a click pushes only yours, a caught thief is stunned alone.
                bool down = sa != null && sa.MemberStunLeft(i) > 0;
                if (sa != null) SyncLaneBar(l, sa, i);
                SailSkiff(l, dt, LaneProgress(sa, i), active != null && !down);
                if (active == null || down)
                {
                    var rest = down && l.Stunned != null ? l.Stunned : l.Idle;
                    if (l.Worker.Current != rest) l.Worker.Play(rest, down ? 6f : 2f, true);
                    l.Worker.Tick(dt);
                    TickRite(l, dt, 0);
                    if (Scribe) // nobody writing: the circle still turns behind the blank piece
                    {
                        l.Tree.Show(workClip, CraftPart(workClip, 0, CraftHand(l.Stroke)));
                        CastSpell(l, false, 0);
                    }
                    continue;
                }
                double p = LaneProgress(sa, i);
                Swing(l, p);
                TickRite(l, dt, p);
            }
            SailShip(dt, LaneProgress(sa, 0), active != null);
        }

        /// <summary>
        /// Day and night: while on and the shown backdrop has layers (the skill's own, a tree's), the tiles show its
        /// recoloured sky (the land, sun, moon and stars are DayNight's layers) and every sprite on stage takes its tint.
        /// A new backdrop (another tree) hides the old one's layers and shows its own.
        /// </summary>
        void TickDayNight(float dt)
        {
            if (strip != null)
            {
                strip.Tick(dt);
                TintSprites(strip.Tint);
                return;
            }
            if (mine != null)
            {
                mine.Tick(dt);
                TintSprites(mine.Tint);
                return;
            }
            var dn = DayNightFor();
            if (dn != dayNight)
            {
                if (dayNight != null) dayNight.Show(false);
                dayNight = dn;
            }
            bool on = dn != null && Settings.DayNight != Settings.DayNightOff;
            if (on != dayNightOn) // SetBackground resets it: a new backdrop shows as drawn until here
            {
                dayNightOn = on;
                dn.Show(on); // on differs from false only when dn has layers
                SceneKit.SetTiles(bgTiles, on ? dn.Sky : shownBg);
            }
            if (on) dn.Tick(dt, Root.resolvedStyle.width, Settings.DayNight);
            TintSprites(on ? dn.Tint : Color.white);
            TickWindowLight();
        }

        /// <summary>The skill's own scene with window light (not a node's backdrop, not a pulsing one): the tiles show the
        /// look the hour is in, the glow tiles the next one at the blend's opacity. Restyled only when it changes.</summary>
        void TickWindowLight()
        {
            if (windowLight == null || shownBg != skillBg || shownGlow != null || !windowLight.Tick()) return;
            windowLit = true;
            SceneKit.SetTiles(bgTiles, windowLight.Under);
            bool fade = windowLight.OverOpacity > 0f;
            foreach (var g in glowTiles)
            {
                g.style.backgroundImage = fade ? new StyleBackground(windowLight.Over) : new StyleBackground(StyleKeyword.None);
                g.EnableInClassList("hidden", !fade);
            }
            SetGlowOpacity(windowLight.OverOpacity);
        }

        void SetGlowOpacity(float k)
        {
            glowShown = -1; // PulseGlow sets its own again
            foreach (var g in glowTiles) g.style.opacity = k;
        }

        /// <summary>Tints the workers, targets, foreman and pet; restyled only when the tint or the line-up changes.</summary>
        void TintSprites(Color tint)
        {
            int count = lanes.Count + (foremanLane != null ? 1 : 0);
            if (tint == tintShown && count == tintedSprites) return;
            tintShown = tint;
            tintedSprites = count;
            foreach (var l in lanes)
            {
                l.Worker.style.unityBackgroundImageTintColor = tint;
                if (l.Boat != null) l.Boat.Tint(tint);
                l.Tree.style.unityBackgroundImageTintColor = Scribe ? Color.white : Plates && node != null ? TargetTint(node, tint) : tint;
                var own = Brew ? Color.white : tint; // potions keep their colour at night
                if (l.Burst != null) l.Burst.style.unityBackgroundImageTintColor = Scribe ? Color.white : own;
                if (l.Creel != null) l.Creel.style.unityBackgroundImageTintColor = own;
                if (l.Rack != null) l.Rack.style.unityBackgroundImageTintColor = tint;
            }
            if (foremanLane != null) foremanLane.Worker.style.unityBackgroundImageTintColor = tint;
            if (foremanLane != null && foremanLane.Boat != null) foremanLane.Boat.Tint(tint);
            if (ship != null) ship.Tint(tint);
            if (petSprite != null) petSprite.style.unityBackgroundImageTintColor = tint;
        }

        /// <summary>A voyage or a crew job under way: the shore slides past, faster on a gust (elsewhere nothing slides).</summary>
        void SailPast(float dt)
        {
            if (strip == null || lanes.Count == 0) return;
            var lead = foremanMode && foremanSail != null ? foremanLane : lanes[0];
            strip.Sail(Mathf.Min(dt, 0.25f) * (boatKind != null ? VoyageSpeed : CrewSpeed) * (lead.SinceImpact < GustSeconds ? GustSpeed : 1f));
        }

        /// <summary>Foreman mode: the hired workers (lanes 1..) take turns per trip at the foreman's pace.</summary>
        void TickForemanScene(float dt)
        {
            foremanLane.Worker.Tick(dt);
            foremanLane.SinceImpact += dt;
            if (foremanSail != null) foremanLane.Worker.Show(foremanSail, Frame(foremanLane, game.ForemanProgress01(skill.Id)));
            SailSkiff(foremanLane, dt, game.ForemanProgress01(skill.Id), true);
            int m = lanes.Count - 1;
            double total = hits + game.ForemanProgress01(skill.Id);
            for (int j = 0; j < m; j++)
            {
                var l = lanes[j + 1];
                l.StateTime += dt;
                if (l.State == TreeState.Empty && l.StateTime >= StumpSeconds) SetTree(l, TreeState.Respawn);
                l.Tree.Tick(dt);
                l.SinceImpact += dt;
                l.Stroke = (l.Stroke + dt) % (CraftSteps / CraftFps);
                if (l.Burst != null) l.Burst.Tick(dt);
                if (l.Simmer != null) l.Simmer.Tick(dt);
                double until = ((j - hits) % m + m) % m + (1 - (total - hits));
                Swing(l, 1 - until / m);
                SailSkiff(l, dt, 1 - until / m, true);
                TickRite(l, dt, 1 - until / m);
            }
            SailShip(dt, game.ForemanProgress01(skill.Id), true);
        }

        /// <summary>The bar at a crew member's feet: their swing in gold; while stunned, red draining as the stun runs out
        /// (purple for a knockout).</summary>
        void SyncLaneBar(Lane l, SkillAction sa, int i)
        {
            double stun = sa.MemberStunLeft(i);
            if (l.BarTime != null)
            {
                int tenths = (int)Math.Ceiling(sa.MemberSecondsLeft(i) * 10 - 1e-6);
                if (tenths != l.BarTenths) { l.BarTenths = tenths; Ui.SetText(l.BarTime, Format.Tenths(tenths)); }
            }
            if (stun <= 0) { SyncBar(l, true, sa.MemberProgress01(i), 0); return; }
            bool ko = sa.MemberKnockedOut(i);
            double total = ko ? PlayerHealth.KnockoutSeconds(game.Content, game.State) : sa.Node.Theft != null ? sa.Node.Theft.StunSeconds : stun;
            SyncBar(l, true, total > 0 ? stun / total : 0, ko ? 2 : 1);
        }

        /// <summary>Shows a lane's bar (state 0 swing, 1 stunned, 2 knocked out), restyled only when it changes.</summary>
        static void SyncBar(Lane l, bool show, double fill, int state)
        {
            if (l.Bar == null) return;
            int key = show ? state * 1000 + (int)Math.Round(Math.Max(0, Math.Min(1, fill)) * 200) : -1;
            if (key == l.BarShown) return;
            bool was = l.BarShown >= 0;
            l.BarShown = key;
            if (was != show) Ui.Show(l.Bar, show);
            if (!show) return;
            l.Bar.EnableInClassList("lane-bar-stun", state == 1);
            l.Bar.EnableInClassList("lane-bar-ko", state == 2);
            l.BarFill.style.width = Length.Percent((key % 1000) / 2f);
        }

        /// <summary>A lane's wind-up: its member's own swing.</summary>
        double LaneProgress(SkillAction sa, int lane)
        {
            if (sa == null) return game.CurrentAction != null ? game.CurrentAction.Progress01 : 0;
            return sa.MemberProgress01(lane);
        }

        bool Stunned()
        {
            var sa = game.CurrentAction as SkillAction;
            return sa != null && sa.Skill == skill && sa.StunLeft > 0;
        }

        /// <summary>Frames: 0 ready, 1-2 raise, 3 high, 4 swing, 5 impact, 6 recover (anim.py VERB_POSES).</summary>
        static int Frame(Lane l, double progress) { return Pose(l.Chop, l.SinceImpact, progress); }

        /// <summary>Whether a worker's clip moves along with the job, a set of hands per go (sail_poses.py STAGED).</summary>
        internal static bool PerGo(Clip clip) { return clip != null && clip.Count == HandFrames * FellEvery; }

        internal const int HandFrames = 26; // chore_poses.py, fish_poses.py: wind-up, impact, recovery
        const float CastFps = 12f, CastUntil = 0.6f;

        /// <summary><see cref="Pose(float, double)"/>, or for a longer clip (a farm chore done by hand, art/chore_poses.py)
        /// its wind-up spread over the swing's progress, with the impact and the recovery after it.</summary>
        internal static int Pose(Clip clip, float sinceImpact, double progress)
        {
            return Pose(clip != null ? clip.Count : 7, sinceImpact, progress);
        }

        static int Pose(int n, float sinceImpact, double progress)
        {
            if (n <= 7) return Pose(sinceImpact, progress);
            if (sinceImpact < ImpactSeconds) return Math.Min(n, HandFrames) - 2;
            if (sinceImpact < ImpactSeconds + RecoverSeconds) return Math.Min(n, HandFrames) - 1;
            // Past those, frames played by the clock (fishing casts out again) before the progress takes over.
            int cast = (int)((sinceImpact - ImpactSeconds - RecoverSeconds) * CastFps);
            if (HandFrames + cast < n && progress < CastUntil) return HandFrames + cast;
            n = Math.Min(n, HandFrames);
            return Math.Max(0, Math.Min(n - 3, (int)(progress * (n - 2))));
        }

        /// <summary>A long theft's frame: the impact, the recovery and the frames after them by the clock, then its wind-up
        /// round and round (thief_poses.py: 24 frames that loop).</summary>
        internal static int RoundPose(Clip clip, float sinceImpact)
        {
            if (clip == null || clip.Count <= HandFrames) return Pose(clip, sinceImpact, 0);
            if (sinceImpact < ImpactSeconds) return HandFrames - 2;
            if (sinceImpact < ImpactSeconds + RecoverSeconds) return HandFrames - 1;
            int f = (int)((sinceImpact - ImpactSeconds - RecoverSeconds) * CastFps), after = clip.Count - HandFrames;
            return f < after ? HandFrames + f : (f - after) % (HandFrames - 2);
        }

        /// <summary><see cref="Frame"/> from the seconds since the tool last landed and the swing's progress (0-1). The
        /// title screen swings the same way.</summary>
        internal static int Pose(float sinceImpact, double progress)
        {
            if (sinceImpact < ImpactSeconds) return 5;
            if (sinceImpact < ImpactSeconds + RecoverSeconds) return 6;
            if (progress < 0.20) return 0;
            if (progress < 0.40) return 1;
            if (progress < 0.60) return 2;
            if (progress < 0.88) return 3;
            return 4;
        }
    }
}
