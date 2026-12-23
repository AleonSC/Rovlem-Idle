using System;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Save;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The title screen's scene: what the selected adventurer was doing, as the skill panel's <see cref="WorkScene"/> shows
    /// it (backdrop, verb, tool and pace), large and without a crew (but a ship's). Skills drawn as strips (Woodcutting, Fishing, Foraging, Thieving, Crafting, Fletching, Devotion, Arcana, Sailing, farming and barn
    /// chores: a node with a living place, <see cref="WorkScene.LandId"/>) get their living place in the hour's light
    /// (<see cref="FarmStripSky"/>), the tall tree that takes a notch a cut and falls on the 5th, the line and float, the
    /// creel that fills and what flies off. Mining gets its living mine (<see cref="MineStrip"/>), and an animal you tend its pen,
    /// with the straw and its own moves (<see cref="PenScene"/>); the others their still backdrop and a target that shakes.
    /// A living place fills the screen on one pixel grid: 108 rows of it (116 upright), its sky or ceiling going on over the
    /// strip's 72 (ArtGen menu_scene.py), the adventurer at the same scale, their feet on it, with a shadow at a trunk's or
    /// bench's foot, grass close to the camera (<see cref="Grass"/>) and dark corners (<see cref="Corners"/>).
    /// Resting, fighting or anywhere else without a scene: the keep's hall (<see cref="KeepHall"/>), the adventurer standing in it.
    /// <see cref="ProfileScreen"/> owns it; <see cref="MenuFx"/> moves the layers. Display only.
    /// </summary>
    public sealed class MenuScene
    {
        // Frames are 48 px (Tools/ArtGen/anim.py); the node is drawn 26 px into the worker's frame, as in WorkScene.
        const int Frame = 48, NodeOffset = 26;
        /// <summary>The straw under a tended animal (Art/PenStrip): its size, and where it lies from the figure's bottom left, as in PenScene.</summary>
        const int StrawW = 56, StrawH = 9, StrawAt = -4, StrawUp = 2;
        /// <summary>The swing takes the node's base action time, kept between these so it neither blurs nor drags.</summary>
        const float MinSwing = 1.2f, MaxSwing = 4f;

        /// <summary>A living place: the rows shown, and how far up them the adventurer stands; upright, the tall ones.</summary>
        const int Rows = 108, TallRows = 116, Feet = 15, TallFeet = 17, GrassRows = 22, ShadowH = 5; // menu_scene.py GRASS_H
        /// <summary>Lands with bare stone, planks, sand or water in front, where no grass would grow ("farmstrip_" and this).</summary>
        static readonly string[] Bare = { "breakin_", "chest_", "npc_", "heist_", "dock_", "crew_", "sail_", "cast_kindle_forge", "cast_scrying", "shrine_aurel", "shrine_varkhul", "spot_moonray", "tree_driftwood_cove", "yard", "quest_wade_reeds", "quest_slip_past", "quest_stake_out" };

        /// <summary>A backdrop: a still picture, a strip's living place or the keep's hall (each made the first time one shows).</summary>
        sealed class Layer
        {
            public VisualElement Root, Host, MineHost, HallHost;
            public FarmStripSky Strip;
            public MineStrip Mine;
            public KeepHall Hall;
            /// <summary>Which of the three shows (none: the still picture).</summary>
            public bool Living, Mining, Resting;

            public Color Tint { get { return Living ? Strip.Tint : Mining ? Mine.Tint : Color.white; } }
            /// <summary>px to a scene px in a living place or the hall, as last drawn.</summary>
            public float Scale { get { return Living ? Strip.Scale : Mining ? Mine.Scale : Resting ? Hall.Scale : 0f; } }

            public void Tick(float dt)
            {
                if (Living) Strip.Tick(dt);
                if (Mining) Mine.Tick(dt);
                if (Resting) Hall.Tick();
            }
        }

        /// <summary>The backdrops: one shows, the other holds the previous adventurer's while it fades out.</summary>
        public readonly VisualElement[] Layers = new VisualElement[2];
        /// <summary>The worker and what they work: in a living place at its scale, else as large as whole pixels allow.</summary>
        public readonly VisualElement Figure;
        /// <summary>Grass close to the camera, over the adventurer, and the picture's dark corners (living places only).</summary>
        public readonly VisualElement Grass = Ui.Div("menu-grass"), Corners = Ui.Div("menu-corners");
        /// <summary>The hall's light that passes in front of the adventurer.</summary>
        public readonly VisualElement Haze = Ui.Div("menu-haze");

        readonly Layer[] layers = new Layer[2];
        int front;
        readonly FarmStripSky.View view = new FarmStripSky.View { Climb = 28, Rays = true, Birds = true };
        bool upright;
        // The grass per layout (made the first time it shows), whether it should show, and how far it has grown in.
        readonly VisualElement[] grassEls = new VisualElement[2];
        readonly BackdropFx[] grassFx = new BackdropFx[2];
        bool grassy;
        float grassIn;
        readonly float[] grassTall = new float[2];
        string landId;
        readonly VisualElement shadow;
        readonly AnimSprite worker, target, creel, burst, rack, glow, simmer;
        readonly VisualElement straw;

        // The swing loop, posed as in WorkScene (WorkScene.Pose): wind up over the action time, land, the node reacts, again.
        Clip swing, nodeIdle, nodeHit, nodeWork;
        float cycle = 2f, progress, sinceImpact = 99f;
        // Strips only: the tree by cuts taken (else null), the creel by catches (else null), what flies off (else null).
        Clip tall, creelClip, burstClip;
        // An animal being tended (else null): its strip, which care, and the clock its moves run on.
        Clip beast;
        int beastCare;
        float beastClock;
        string nodeId;
        /// <summary>A plant to pick: as tall as a tree's, with a basket on your back (WorkScene.Plant).</summary>
        bool Plant { get { return tall != null && creelClip != null; } }
        bool strip, felling;
        // Thieving's strip: clips bigger than 48 px, a sack left of the worker, and (all but pockets) work that goes round by the clock.
        bool theft, round;
        // Herblore: the brew by its own light, the fire and bubbles, and the rack (WorkScene.Brew); null for everything else.
        Clip glowClip, simmerClip;
        bool Brew { get { return glowClip != null; } }
        // Crafting's, Smithing's, Inscription's and Cooking's strips: the hands loop by the clock, the crate stands right of the bench.
        bool craft, cook;
        Clip spellClip; // Inscription: over the scribe, by its own light (WorkScene.Scribe); null for everything else
        float stroke;
        // Fletching's strip: a roomy frame, and the rack or barrel right of the bench.
        bool fletch;
        // A barn chore's, a spell's or a rite's job of five goes (else null): WorkScene.JobClip. A rite has its fire and offering too.
        Clip job;
        // A voyage of your own (else null): your boat, and your crew aboard a ship (WorkScene.Ship), all at her scale.
        Boat.Kind boatKind;
        readonly Boat boat = new Boat();
        readonly AnimSprite[] crew = new AnimSprite[4];
        readonly Clip[] crewSwings = new Clip[4];
        int crewed;
        bool Ship { get { return boatKind == Boat.SmallShip; } }
        /// <summary>On a ship: where your frame starts and how high it stands, and how high the crew's do (units).</summary>
        const int HelmAt = 24, HelmUp = 18, CrewUp = 13;
        NodeDef shown;
        readonly RiteFx rite;
        bool worship;
        string offering;
        /// <summary>How far a theft's sack reaches left of the worker's frame (units).</summary>
        const int SackRoom = 12;
        int landed;
        float stumpLeft;
        // The worker is drawn over the node for verbs whose tool lands on top of it (WorkScene.WorkerInFront), and in strips.
        bool workerInFront;
        float scale;
        /// <summary>A living place's scale the figure was last sized for.</summary>
        float grid;
        Color tintShown = Color.white;
        // The worker clip's frame size and where the node stands in from its left (units): a Captain's ship is bigger,
        // its bow spray at the right end, as in WorkScene's lanes.
        int units = Frame, targetAt = Frame - NodeOffset;

        public MenuScene()
        {
            for (int i = 0; i < 2; i++)
            {
                var l = layers[i] = new Layer { Root = Ui.Div("menu-scene"), Host = Ui.Div("scene-daynight"), MineHost = Ui.Div("scene-daynight"), HallHost = Ui.Div("scene-daynight") };
                l.Root.pickingMode = PickingMode.Ignore;
                l.Host.pickingMode = PickingMode.Ignore;
                l.MineHost.pickingMode = PickingMode.Ignore;
                l.HallHost.pickingMode = PickingMode.Ignore;
                l.Root.Add(l.Host);
                l.Root.Add(l.MineHost);
                l.Root.Add(l.HallHost);
                Layers[i] = l.Root;
            }
            Grass.pickingMode = Corners.pickingMode = Haze.pickingMode = PickingMode.Ignore;
            Corners.style.backgroundImage = new StyleBackground(Art.Load("MenuScene", "corners"));
            SetView();
            Figure = Ui.Div("hero-figure");
            Figure.Add(shadow = Ui.Div("hero-part"));
            Figure.Add(boat.Root);
            for (int i = 0; i < crew.Length; i++) Figure.Add(crew[i] = new AnimSprite(Frame, "hero-part"));
            Figure.Add(straw = Ui.Div("hero-part"));
            straw.style.backgroundImage = new StyleBackground(Art.Load("PenStrip", "straw"));
            Figure.Add(target = new AnimSprite(Frame, "hero-part"));
            Figure.Add(worker = new AnimSprite(Frame, "hero-part"));
            Figure.Add(rack = new AnimSprite(Frame, "hero-part"));
            Figure.Add(glow = new AnimSprite(Frame, "hero-part"));
            Figure.Add(simmer = new AnimSprite(Frame, "hero-part"));
            Figure.Add(creel = new AnimSprite(Frame, "hero-part"));
            Figure.Add(burst = new AnimSprite(Frame, "hero-part"));
            rite = new RiteFx(Figure, "hero-part");
        }

        /// <summary>...and it's a living place (or the mine), not a still picture.</summary>
        public bool Living { get { return swing != null && (layers[front].Living || layers[front].Mining); } }
        /// <summary>The keep's hall is up, with the adventurer standing in it.</summary>
        public bool Resting { get { return layers[front].Resting; } }
        /// <summary>It's drawn on one pixel grid, the adventurer too, and moves by itself.</summary>
        public bool OnGrid { get { return Living || Resting; } }

        /// <summary>What floats about in a living place ("menu-motes" classes): sparks by a fire or a lamp, fireflies in the dark
        /// and under deep leaves, moonlit dust in the hall at night, else specks of light.</summary>
        public string Motes
        {
            get
            {
                var l = layers[front];
                if (l.Resting) return l.Hall.Moonlit ? "moondust" : "specks";
                if (l.Mining && !l.Mine.Outdoors || landId == FarmStripSky.Forge || landId == FarmStripSky.Kitchen || landId == FarmStripSky.Workshop || landId == FarmStripSky.Fletchery) return "sparks";
                return l.Living && landId != FarmStripSky.Library && (l.Strip.Dark || l.Strip.Roofed) ? "flies" : "specks";
            }
        }

        /// <summary>The place a profile's adventurer works at, or null: a living one's id for <see cref="FarmStripSky.ShowLand"/>, or
        /// (<paramref name="mine"/>) the rock whose wall <see cref="MineStrip"/> shows.</summary>
        public static string PlaceOf(GameContent content, ProfileSummary p, out bool mine)
        {
            mine = false;
            var node = p != null ? content.Node(p.ActivitySkillId, p.ActivityNodeId) : null;
            if (node == null) return null;
            string land = Tended(p, node) ? PenScene.PlaceOf(node.PenTier) : WorkScene.LandId(node, p.ActivityGod, Home.BuildStage(p.ActivityLevel));
            if (FarmStripSky.HasLand(land)) return land;
            mine = MineStrip.Has(node.Id);
            return mine ? node.Id : null;
        }

        static bool Tended(ProfileSummary p, NodeDef node)
        {
            return node.Animal && p.ActivityCare >= 0 && p.ActivityCare < WorkScene.CareVerbs.Length && Art.Load("PenStrip", node.Id) != null;
        }

        /// <summary>How the living places are framed: lying, the sun keeps right of the column.</summary>
        void SetView()
        {
            view.Rows = upright ? TallRows : Rows;
            view.SetsAt = upright ? 0f : 0.42f;
            foreach (var l in layers) if (l != null && l.Mine != null) l.Mine.Rows = view.Rows;
        }

        /// <summary>Before <see cref="Set"/> for another adventurer: keeps the scene shown now on the other layer, over the new
        /// one, and returns it to be faded out.</summary>
        public VisualElement KeepOld()
        {
            var old = layers[front].Root;
            front = 1 - front;
            var now = layers[front].Root;
            now.PlaceBehind(old);
            now.EnableInClassList("menu-scene-old", false);
            now.style.opacity = 1f;
            old.EnableInClassList("menu-scene-old", true);
            return old;
        }

        /// <summary>Loads the scene for the profile's activity, picked as <see cref="WorkScene"/> picks it: the node's own
        /// place, the care kind's or node's verb, the tool's metal, a Captain's ship. False (and clears it) when there's none
        /// or no art: then it's the keep's hall.</summary>
        public bool Set(GameContent content, ProfileSummary p)
        {
            swing = nodeIdle = nodeHit = nodeWork = tall = creelClip = burstClip = beast = job = glowClip = simmerClip = spellClip = null;
            boatKind = null;
            crewed = 0;
            workerInFront = strip = theft = round = craft = fletch = worship = false;
            rite.Hide();
            bool mine = false;
            Texture2D bg = null;
            string land = null;
            var skill = p != null ? content.Skill(p.ActivitySkillId) : null;
            var node = p != null ? content.Node(p.ActivitySkillId, p.ActivityNodeId) : null;
            if (skill != null && node != null && skill.Verb != null)
            {
                nodeId = node.Id;
                shown = node;
                land = PlaceOf(content, p, out mine);
                strip = land != null && !mine && StripFor(layers[front]) != null;
                mine = mine && MineFor(layers[front]) != null;
                if (strip && Tended(p, node)) beast = Clip.Load("PenStrip", node.Id);
                beastCare = p.ActivityCare;
                bg = Art.Load("Anim", "bg_" + node.Id);
                if (bg == null) bg = Art.Load("Anim", "bg_" + skill.Id); // not ??: Unity's null check
                var cares = WorkScene.CareVerbs;
                string care = p.ActivityCare >= 0 && p.ActivityCare < cares.Length ? cares[p.ActivityCare] : null;
                string verb = WorkScene.VerbFor(skill.Verb, node, care);
                if (strip) verb = WorkScene.StripVerb(verb, node);
                if (strip) boatKind = Boat.Of(node);
                if (boatKind == Boat.Ship) { boatKind = Boat.SmallShip; crewed = Math.Max(0, Math.Min(crew.Length, p.ActivityCrew - 1)); }
                swing = SceneKit.WorkerClip("player", verb, p.ActivityTool);
                nodeIdle = Clip.Load(node.Id + "_idle");
                nodeHit = Clip.Load(node.Id + "_hit") ?? nodeIdle;
                nodeWork = Clip.Load(node.Id + "_work"); // what's worked moves with the hands (a chore, a fishing line)
                if (strip || mine) tall = Clip.Load(node.Id + "_tall"); // (of the rocks, only the fallen starstone is that big)
                if (strip)
                {
                    creelClip = Clip.Load(node.Id + "_creel");
                    glowClip = Clip.Load(node.Id + "_glow");
                    simmerClip = Clip.Load(node.Id + "_simmer");
                    spellClip = Clip.Load(node.Id + "_spell");
                    // Every cast here lands a fish; other finds (a seed in the sieve) are the odd ones out.
                    burstClip = (creelClip != null ? Clip.Load(node.Id + "_find") : null) ?? Clip.Load(node.Id + "_burst");
                }
                if (strip && beast == null) job = WorkScene.JobClip(node);
                worship = job != null && RiteFx.Is(node);
                offering = p.ActivityOffering;
                if (worship) rite.Show(node, p.ActivityGod);
                if (job != null) burstClip = null; // its own frames show each go landing
                theft = strip && nodeWork != null && node.Theft != null;
                craft = strip && nodeWork != null && WorkScene.IsCraft(node);
                fletch = strip && nodeWork != null && WorkScene.IsFletch(node);
                if (fletch) burstClip = Clip.Load(node.Id + "_find0"); // Land picks the place
                cook = craft && WorkScene.IsCook(node);
                round = theft && node.Theft.Kind != TheftKind.Pickpocket;
                workerInFront = beast == null && (strip || nodeWork != null || WorkScene.WorkerInFront.Contains(verb));
                cycle = Math.Max(MinSwing, Math.Min(MaxSwing, (float)(beast != null ? GameRules.TendSeconds[node.PenTier] : node.ActionSeconds)));
            }
            bool ok = (strip || mine || bg != null) && swing != null && nodeIdle != null;
            if (!ok) { swing = nodeIdle = nodeHit = nodeWork = tall = creelClip = burstClip = beast = job = glowClip = simmerClip = spellClip = null; strip = mine = theft = round = craft = fletch = worship = false; boatKind = null; crewed = 0; rite.Hide(); }
            var l = layers[front];
            l.Living = strip;
            l.Mining = mine;
            l.Resting = !ok && HallFor(l) != null;
            Ui.Show(l.Host, strip);
            Ui.Show(l.MineHost, mine);
            Ui.Show(l.HallHost, l.Resting);
            foreach (var each in layers) if (each.Hall != null) Ui.Show(each.Hall.Haze, each == l && l.Resting);
            l.Root.style.backgroundImage = ok && !strip && !mine ? new StyleBackground(bg) : new StyleBackground(StyleKeyword.None);
            if (strip) l.Strip.ShowLand(land);
            landId = strip ? land : null;
            if (mine) l.Mine.Show(nodeId);
            grassy = strip && boatKind == null && !Array.Exists(Bare, b => land.StartsWith("farmstrip_" + b));
            if (!ok)
            {
                units = Frame;
                targetAt = Frame - NodeOffset;
                scale = grid = 0;
                Size(); // for Standing
                return false;
            }

            units = swing.Size;
            targetAt = units > Frame && !Brew && !craft && !fletch && job == null && boatKind == null ? units - Frame : Frame - NodeOffset;
            progress = 0f;
            sinceImpact = 99f;
            landed = 0;
            felling = false;
            stumpLeft = 0f;
            burst.Drop();
            Ui.Show(burst, false);
            Ui.Show(creel, creelClip != null);
            Ui.Show(straw, beast != null);
            bool trunk = tall != null && !Plant, bench = craft || fletch;
            Ui.Show(shadow, strip && (trunk || bench));
            shadow.style.backgroundImage = new StyleBackground(Art.Load("MenuScene", trunk ? "shadow" : "shadow_wide"));
            Ui.Show(target, boatKind == null);
            Ui.Show(boat.Root, boatKind != null);
            for (int i = 0; i < crew.Length; i++)
            {
                Ui.Show(crew[i], i < crewed);
                if (i < crewed) crewSwings[i] = SceneKit.WorkerClip(SceneKit.HelperLooks[i], WorkScene.Stations[i], null);
            }
            Rise(worker, 0);
            foreach (var e in new[] { rack, glow, simmer }) Ui.Show(e, Brew || e == glow && spellClip != null);
            if (spellClip != null) glow.Show(spellClip, 0);
            if (Brew)
            {
                rack.Show(Clip.Load("brew_rack"), 0);
                glow.Show(glowClip, 0);
                simmer.Play(simmerClip, WorkScene.SimmerFps, true);
            }
            beastClock = 0f;
            FillCreel();
            if (workerInFront) target.PlaceBehind(worker); else worker.PlaceBehind(target);
            if (Plant) creel.PlaceBehind(target); else creel.PlaceBehind(burst); // the basket is on your back
            TargetRests();
            worker.Show(swing, 0);
            tintShown = Color.clear; // another node may take the same hour's tint differently
            Tint(l.Tint);
            scale = 0; // sized again for this clip
            Size();
            return true;
        }

        FarmStripSky StripFor(Layer l)
        {
            return l.Strip ?? (l.Strip = FarmStripSky.For(l.Host, view));
        }

        KeepHall HallFor(Layer l)
        {
            if (l.Hall == null && (l.Hall = KeepHall.For(l.HallHost)) != null) Haze.Add(l.Hall.Haze);
            return l.Hall;
        }

        MineStrip MineFor(Layer l)
        {
            return l.Mine ?? (l.Mine = MineStrip.For(l.MineHost, view.Rows));
        }

        /// <summary>The grass grows in where there should be some; upright it's drawn for that.</summary>
        void TickGrass(float dt)
        {
            bool on = Living && grassy && grid > 0f && !layers[front].Strip.Roofed;
            grassIn = Mathf.MoveTowards(grassIn, on ? 1f : 0f, dt / 0.3f);
            SceneKit.Opacity(Grass, grassIn);
            if (grassIn <= 0f || grid <= 0f) return;
            int i = upright ? 1 : 0;
            if (grassEls[i] == null)
            {
                Grass.Add(grassEls[i] = Ui.Div("menu-grass-strip"));
                grassFx[i] = BackdropFx.For(grassEls[i], upright ? "menu_grass_portrait" : "menu_grass");
            }
            if (grassEls[1 - i] != null) Ui.Show(grassEls[1 - i], false);
            Ui.Show(grassEls[i], true);
            if (grassTall[i] != GrassRows * grid) grassEls[i].style.height = grassTall[i] = GrassRows * grid;
            if (grassFx[i] != null) grassFx[i].Tick(dt);
        }

        /// <param name="fading">The previous scene is still on its way out: keep it moving.</param>
        public void Tick(float dt, bool fading)
        {
            if (fading) layers[1 - front].Tick(dt);
            if (upright != UiRoot.Portrait) { upright = UiRoot.Portrait; SetView(); }
            if (Resting) StandInHall();
            layers[front].Tick(dt);
            TickGrass(dt);
            if (OnGrid && layers[front].Scale > 0f && layers[front].Scale != grid) Size();
            if (swing == null) return;
            Tint(layers[front].Tint);
            target.Tick(dt);
            burst.Tick(dt);
            if (Brew)
            {
                simmer.Tick(dt);
                glow.Show(glowClip, PoseOf(glowClip));
            }
            if (stumpLeft > 0f && (stumpLeft -= dt) <= 0f)
                target.Play(Clip.Load(nodeId + (tall != null ? "_grow" : "_respawn")) ?? nodeIdle, tall != null ? WorkScene.TallGrowFps : WorkScene.RespawnFps,
                    false, () => { felling = false; TargetRests(); });

            sinceImpact += dt;
            stroke = (stroke + dt) % (WorkScene.CraftSteps / WorkScene.CraftFps);
            progress += dt / cycle;
            if (progress >= 1f)
            {
                progress = 0f;
                sinceImpact = 0f;
                Land();
            }
            worker.Show(swing, WorkScene.PerGo(swing) ? WorkScene.JobFrame(landed, sinceImpact, progress, WorkScene.HandFrames) : Math.Min(swing.Count - 1, PoseOf(swing)));
            if (spellClip != null) glow.Show(spellClip, PoseOf(spellClip));
            // (Nothing slides but Sailing's shores.)
            if (strip) layers[front].Strip.Sail(Mathf.Min(dt, 0.25f) * (boatKind != null ? WorkScene.VoyageSpeed : WorkScene.CrewSpeed) * (sinceImpact < WorkScene.GustSeconds ? WorkScene.GustSpeed : 1f));
            if (boatKind != null) { SailOn(dt); return; }
            if (beast != null)
            {
                beastClock = (beastClock + dt) % 60f;
                target.Show(beast, PenScene.TendedFrame(beastCare, progress, sinceImpact, beastClock));
            }
            if (job != null) target.Show(job, WorkScene.JobFrame(shown, landed, sinceImpact, progress));
            if (worship) rite.Tick(dt, landed, sinceImpact, PoseOf(swing), offering, layers[front].Tint, layers[front].Strip.FireGlow);
            // Outside the strips what's worked shakes first, then follows the hands again.
            if (nodeWork != null && (strip || sinceImpact * WorkScene.TargetHitFps >= nodeHit.Count))
                target.Show(nodeWork, PoseOf(nodeWork));
        }

        /// <summary>Your boat under way, and everyone aboard with her.</summary>
        void SailOn(float dt)
        {
            boat.Tick(dt, progress, true);
            Rise(worker, boat.HeaveAt((Ship ? HelmAt : WorkScene.SkiffAt) + 14));
            for (int i = 0; i < crewed; i++) // each at their own pace
            {
                float p = (progress + 0.23f * (i + 1)) % 1f;
                crew[i].Show(crewSwings[i], WorkScene.Pose(crewSwings[i], p * cycle, p));
                Rise(crew[i], boat.HeaveAt(WorkScene.SmallShipSpots[i + 1] / 2 + 14));
            }
        }

        static void Rise(VisualElement e, int y) { e.style.translate = new Translate(0, y); }

        int PoseOf(Clip clip)
        {
            if (craft)
            {
                int hand = WorkScene.CraftHand(stroke);
                if (cook && clip == nodeWork) return WorkScene.CookPart(progress, hand, sinceImpact);
                return clip == nodeWork || clip == spellClip ? WorkScene.CraftPart(clip, progress, hand) : WorkScene.CraftWorker(clip, progress, hand);
            }
            return round ? WorkScene.RoundPose(clip, sinceImpact) : WorkScene.Pose(clip, sinceImpact, progress);
        }

        /// <summary>The tool lands: what's worked reacts, and in a strip bits fly off.</summary>
        void Land()
        {
            landed++;
            if (boatKind != null) { boat.Land(true); return; }
            if (Brew || fletch)
            {
                int slot = (landed - 1) % WorkScene.FellEvery;
                creel.Show(creelClip, slot);
                burstClip = Clip.Load(nodeId + "_find" + slot);
            }
            if (burstClip != null)
            {
                Ui.Show(burst, true);
                burst.Play(burstClip, WorkScene.TargetHitFps, false, () => { Ui.Show(burst, false); FillCreel(); });
            }
            if (strip && nodeWork != null || beast != null || job != null || felling) return;
            // Trees and rocks are used up every 5th go, and come back.
            var spent = landed % WorkScene.FellEvery == 0 ? Clip.Load(nodeId + (tall != null ? "_fell" : "_deplete")) : null;
            if (spent != null)
            {
                felling = true;
                target.Play(spent, WorkScene.FellFps, false, () =>
                {
                    target.Show(Clip.Load(nodeId + (tall != null ? "_stump" : "_empty")), 0);
                    stumpLeft = WorkScene.StumpSeconds;
                });
                return;
            }
            var hit = tall != null ? Clip.Load(nodeId + "_shake" + landed % WorkScene.FellEvery) : nodeHit;
            target.Play(hit, WorkScene.TargetHitFps, false, TargetRests);
        }

        void TargetRests()
        {
            if (boatKind != null) target.Drop();
            else if (beast != null) target.Show(beast, 0);
            else if (job != null) target.Show(job, WorkScene.JobFrame(shown, landed, 99f, 0));
            else if (Plant) target.Play(Clip.Load(nodeId + "_sway" + landed % WorkScene.FellEvery) ?? tall, WorkScene.TargetIdleFps, true);
            else if (tall != null && layers[front].Mining) target.Play(Clip.Load(nodeId + "_sway" + landed % WorkScene.FellEvery) ?? tall, WorkScene.TargetIdleFps, true);
            else if (tall != null) target.Show(tall, landed % WorkScene.FellEvery);
            else if (strip && nodeWork != null) target.Show(nodeWork, 0);
            else target.Play(nodeIdle, WorkScene.TargetIdleFps, true);
        }

        void FillCreel()
        {
            if (creelClip != null) creel.Show(creelClip, Brew ? landed % WorkScene.FellEvery : WorkScene.CreelFrame(creelClip, landed));
        }

        void Tint(Color c)
        {
            if (c == tintShown) return;
            tintShown = c;
            foreach (var e in new[] { straw, worker, target, rack, glow, simmer, creel, burst }) e.style.unityBackgroundImageTintColor = c; // (a rite's fire keeps its own light)
            foreach (var e in crew) e.style.unityBackgroundImageTintColor = c;
            boat.Tint(c);
            if (Brew) foreach (var e in new[] { glow, simmer, creel, burst }) e.style.unityBackgroundImageTintColor = Color.white;
            if (Living) target.style.unityBackgroundImageTintColor = WorkScene.TargetTint(shown, c);
            if (spellClip != null) foreach (var e in new[] { target, glow, burst }) e.style.unityBackgroundImageTintColor = Color.white;
        }

        /// <summary>Sizes the worker and node: in a living place at its own scale (smaller only if the stage can't hold them), else in
        /// whole pixels, as large as the stage around them allows. Stands the stage on the ground.</summary>
        public void Size()
        {
            var stage = Figure.parent;
            if (stage == null) return;
            var r = stage.contentRect;
            if (float.IsNaN(r.width) || r.width <= 0) return;
            if (OnGrid && layers[front].Scale > 0f) grid = layers[front].Scale;
            bool onGrid = Living && grid > 0f;
            StandOn(stage, onGrid ? (upright ? TallFeet : Feet) * grid : Resting ? layers[front].Hall.HeroUp : 0f);
            if (Resting) return; // no figure: the standing sprite
            int at = theft ? SackRoom : job != null ? Math.Max(0, -WorkScene.JobAt(shown)) : 0; // where the worker stands in the figure
            int wide = boatKind != null ? boatKind.W : craft && creelClip != null ? WorkScene.CraftCrateAt + creelClip.Size : theft ? at + WorkScene.TheftAt(nodeWork) + nodeWork.Size : job != null ? at + WorkScene.JobAt(shown) + WorkScene.JobWide(shown) : Brew ? WorkScene.RackRoom : fletch ? WorkScene.FletchRoom : Math.Max(units, targetAt + Frame);
            int high = boatKind != null ? boatKind.H : job != null || Brew || craft || fletch ? Frame : units; // a stablehand's, brewer's, smith's or fletcher's frame is only bigger for room to swing
            float s = onGrid ? Math.Min(grid, r.width / wide) : Math.Max(1, Math.Min((int)(r.height / high), (int)(r.width / wide)));
            if (s == scale) return;
            scale = s;
            Figure.style.width = wide * s;
            Figure.style.height = high * s;
            bool bench = craft || fletch;
            shadow.style.width = (bench ? 41 : 31) * s; // menu_scene.py's shadows, 20 and 15 px either side of the middle
            shadow.style.height = ShadowH * s;
            shadow.style.left = (bench ? targetAt + Frame / 2 - 20 : WorkScene.TrunkAt - 15) * s;
            shadow.style.bottom = -2 * s;
            Put(worker, units, Ship ? HelmAt : boatKind != null ? WorkScene.SkiffAt : at);
            worker.style.bottom = (Ship ? HelmUp : 0) * s;
            if (boatKind != null)
            {
                boat.Show(nodeId, boatKind, s);
                for (int i = 0; i < crewed; i++)
                {
                    Put(crew[i], crewSwings[i].Size, WorkScene.SmallShipSpots[i + 1] / 2);
                    crew[i].style.bottom = CrewUp * s;
                }
                return;
            }
            if (job != null)
            {
                Put(target, Frame, at + WorkScene.JobAt(shown));
                target.style.width = WorkScene.JobWide(shown) * s;
                rite.Place(s, at);
                return;
            }
            if (Brew)
            {
                Put(target, Frame, targetAt);
                Put(glow, Frame, targetAt);
                Put(simmer, Frame, targetAt);
                Put(rack, Frame, WorkScene.RackAt);
                Put(creel, Frame, WorkScene.RackAt);
                Put(burst, WorkScene.FlaskPx, WorkScene.FlaskAt);
                return;
            }
            if (fletch)
            {
                Put(target, Frame, targetAt);
                Put(creel, creelClip != null ? creelClip.Size : Frame, WorkScene.CraftCrateAt);
                Put(burst, burstClip != null ? burstClip.Size : Frame, WorkScene.FletchHopAt);
                return;
            }
            if (theft)
            {
                Put(target, nodeWork.Size, at + WorkScene.TheftAt(nodeWork));
                Put(creel, creelClip != null ? creelClip.Size : Frame, at + WorkScene.TheftSackAt);
                Put(burst, burstClip != null ? burstClip.Size : Frame, at + WorkScene.TheftBurstAt);
                return;
            }
            if (craft)
            {
                Put(target, nodeWork.Size, targetAt);
                Put(glow, Frame, targetAt);
                Put(creel, creelClip != null ? creelClip.Size : Frame, WorkScene.CraftCrateAt);
                Put(burst, burstClip != null ? burstClip.Size : Frame, targetAt);
                return;
            }
            if (tall != null) Put(target, tall.Size, WorkScene.TrunkAt - WorkScene.TallTrunk);
            else Put(target, Frame, targetAt);
            straw.style.width = StrawW * s;
            straw.style.height = StrawH * s;
            straw.style.left = StrawAt * s;
            straw.style.bottom = StrawUp * s;
            Put(creel, Frame, Plant ? 0 : targetAt);
            Put(burst, Plant ? WorkScene.TossPx : Frame, Plant ? WorkScene.TossAt : targetAt);
        }

        /// <summary>In a living place the stage's floor is its ground, however far the picture reaches below the stage's box (a phone's
        /// home bar); elsewhere the USS places it.</summary>
        /// <param name="up">How far above the picture's bottom the ground is (px); 0: as the USS says.</param>
        void StandOn(VisualElement stage, float up)
        {
            if (up <= 0f) { stage.style.bottom = StyleKeyword.Null; return; }
            float under = stage.parent != null ? layers[front].Root.layout.yMax - stage.parent.layout.height : 0f;
            if (float.IsNaN(under)) under = 0f;
            stage.style.bottom = Mathf.Round(up - under);
        }

        /// <summary>The hall lies so its two windows are either side of the stage's middle.</summary>
        void StandInHall()
        {
            var stage = Figure.parent;
            if (stage == null || float.IsNaN(stage.layout.width)) return;
            layers[front].Hall.At = stage.layout.center.x - layers[front].Root.layout.x;
        }

        /// <summary>Where mote <paramref name="i"/> hangs in the hall's light (px in the scene's box): it drifts a little of the way down it as
        /// <paramref name="p"/> goes 0..1. False when the hall isn't up.</summary>
        public bool Dust(int i, float a, float b, float p, out float x, out float y)
        {
            x = y = 0f;
            var l = layers[front];
            if (!l.Resting || !l.Hall.Dust(i % 2, 0.1f + 0.8f * a, b, 0.15f + 0.6f * ((a * 7f + b * 3f) % 1f) + 0.2f * p, out x, out y)) return false;
            x += l.Root.layout.x;
            y += l.Root.layout.y;
            return true;
        }

        /// <summary>A sprite of this frame size, this far into the figure (units); its feet on the ground (profile.uss).</summary>
        void Put(VisualElement e, float size, float at)
        {
            e.style.width = size * scale;
            e.style.height = size * scale;
            e.style.left = at * scale;
        }

        /// <summary>The standing sprite's size: on the hall's grid (smaller only if the stage can't hold it), else as tall as a 48 px worker,
        /// in whole pixels.</summary>
        public float Standing
        {
            get
            {
                if (!Resting || Figure.parent == null) return 32 * Math.Max(1, (int)(Frame * scale / 32));
                var r = Figure.parent.contentRect;
                return float.IsNaN(r.width) ? 0f : Math.Min(layers[front].Hall.HeroSize, Math.Min(r.width, r.height));
            }
        }
    }
}
