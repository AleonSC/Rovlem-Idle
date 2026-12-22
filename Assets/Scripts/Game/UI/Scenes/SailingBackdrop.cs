using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Sailing's scene behind the node list (mockups/sailing-voyage, sailing-backdrop): a zoomed-out view of the vessel you're working.
    /// Idle, it is moored at the harbour pier (the last vessel you sailed, else the best you can). Start a voyage and it
    /// casts off, unfurls its sails and pulls away; the harbour slides out to the left as that voyage's open sea slides
    /// in from the right, the vessel settling in the middle, then it keeps sailing: bobbing and pitching, its wake
    /// flickering, the swell scrolling under it. Another voyage slides the next sea in the same way and stopping slides
    /// the harbour back in from the left, the vessel fading out and back in at its new place. Everything follows the time of day
    /// (<see cref="DayLight"/>): each layer is drawn at the four looks and the two the hour falls between are blended;
    /// the sun or moon crosses the sky behind drifting clouds; lanterns light up after dark. Layers: Art/Voyage (Tools/ArtGen art/voyage.py).
    /// While you work a dock chore (mockups/dock-chores-backdrop) the merchant ship stays moored, the quay is busy (a
    /// gangplank, kegs and crates) and a deckhand does the chore over and over (Art/Voyage quay, chore_&lt;node&gt;_&lt;f&gt;:
    /// art/dock_quay.py).
    /// With Settings.LivingBackdrops on, each scene is a lit loop per look instead (sailing_living_&lt;scene&gt;_&lt;look&gt;:
    /// Tools/ArtGen living_sailing.py), blended and slid as the layers are (off: the same scenes held still, with the
    /// drawn swell scrolling over them). The sky is see-through, so the drawn sky, the drifting clouds and the moving sun and moon show behind it, with a glitter path under them.
    /// Built inside SkillPanel's backdrop element, so its opacity and cropping apply. Display only, on UI time.
    /// </summary>
    public sealed class SailingBackdrop
    {
        // Sizes in scene px (Tools/ArtGen art/voyage.py: W, H, HZ; art/sail_vessels.py: VW, VH, CX, WL).
        const int SceneW = 432, SceneH = 150, Horizon = 82, VesselW = 190, VesselH = 124, VesselCx = 92, VesselWl = 104;
        // The vessel's sheets, in rows of SheetCols (voyage.py SAILS, VESSEL_FRAMES, MIRROR_FRAMES, WAKE_FRAMES): a row per
        // sail state, her reflection with sails furled then full (from the row under her waterline), and her wake.
        const int SheetCols = 8, Sails = 4, VesselFrames = 8, MirrorFrames = 16, WakeFrames = 24, MirrorH = 34;
        const int WakeW = 216, WakeH = 20, WakeX = 140, WakeY = 9;
        const float VesselFps = 5f, MirrorFps = 6f, WakeFps = 8f;
        const float MooredX = 130f, MooredWl = 118f, OutX = 300f, SeaX = 216f, SeaWl = 114f;
        const float DepartSeconds = 4.5f, SlideSeconds = 1.6f, SwapSeconds = 0.9f, CrestPxPerSec = 16f;
        // Scenes sliding past each other overlap by their feathered edges (backdrop_kit FEATHER), so no dark seam shows.
        const float SlideGap = SceneW - 18f;
        // The lighthouse's beam (voyage.py BEAM, LIGHTHOUSE): swept to and fro round its lamp after dark.
        const int BeamR = 140, LampX = 372, LampY = Horizon - 66;
        const float BeamSweep = 40f, BeamPeriod = 14f;
        // Gulls (voyage.py gull_0/1, 7x4) drifting over by day, flapping now and then.
        const int GullW = 7, GullH = 4, GullCount = 4;
        // Clouds (voyage.py cloud_*, clouds.txt), each a sprite centred on its place, drifting left and wrapping
        // round off the scene's edges; they fade in and out there as the sky's feathered sides do.
        const int CloudW = 140, CloudH = 40;
        // The pier's two lamps (voyage.py PIER_LAMPS, pier_lamp LAMP_SPRITE): their light over the pier, flickering.
        static readonly int[] PierLampX = { 91, 197 };
        const int PierLampY = 95, LampSize = 32;
        // The harbour cat curled up on the pier (sail_places.py CAT, CAT_SIZE), flicking its tail now and then.
        const int CatX = 72, CatY = 114, CatW = 14, CatH = 9;
        const float CloudMargin = 72f;
        // A dock chore's deckhand (dock_quay.py FRAMES), looped; the quay and deckhand fade in and out over QuayFade.
        const int ChoreFrames = 8;
        const float ChoreFps = 4.5f, QuayFade = 0.6f;
        /// <summary>The vessel moored while you work a dock chore: the quay's art is drawn round it.</summary>
        public const string ChoreVessel = "merchant";
        static readonly string[] Looks = { "night", "dawn", "day", "dusk" }; // DayLight.Night .. Dusk
        /// <summary>How lit the lanterns are at each look (as the lamps drawn into the scene: voyage.py LAMPS).</summary>
        static readonly float[] Lamps = { 1f, 0.35f, 0f, 0.6f };
        /// <summary>The moored scene's id. Not a voyage's scenery id, so none can keep you moored at the pier.</summary>
        public const string Harbour = "@moored";

        /// <summary>Each node's vessel and its voyage's own scene (sail_vessels.py KINDS, sail_places.py P). A node not listed
        /// sails by its scene verb: your skiff ("steer") or your ship ("ship") on the merchant's busy sea lane.</summary>
        static readonly Dictionary<string, string[]> Voyages = new Dictionary<string, string[]>
        {
            { "crew_ferry", new[] { "ferry", "ferry" } },
            { "crew_fishing_boat", new[] { "fishing", "fishing" } },
            { "crew_merchant_ship", new[] { "merchant", "merchant" } },
            { "sail_coastal_run", new[] { "skiff", "coastal" } },
            { "sail_chart_waters", new[] { "skiff", "chart" } },
            { "sail_island_hop", new[] { "skiff", "island" } },
            { "sail_river_trade", new[] { "skiff", "river" } },
            { "sail_trade_route", new[] { "ship", "trade" } },
            { "sail_far_isles", new[] { "ship", "isles" } },
            { "sail_edge_of_map", new[] { "ship", "edge" } },
            { "sail_firmament", new[] { "ship", "firmament" } },
        };

        public static string VesselOf(NodeDef n)
        {
            string[] v;
            if (n != null && Voyages.TryGetValue(n.Id, out v)) return v[0];
            return n != null && n.SceneVerb == "steer" ? "skiff" : n != null && n.SceneVerb == "ship" ? "ship" : "merchant";
        }

        public static string SceneryOf(NodeDef n)
        {
            string[] v;
            return n != null && Voyages.TryGetValue(n.Id, out v) ? v[1] : "merchant";
        }

        /// <summary>The art's id of the scene shown while a voyage is worked (null: moored at the harbour).</summary>
        public static string SceneOf(NodeDef voyage) { return voyage == null ? Moored : SceneryOf(voyage); }

        /// <summary>The harbour's id in the art (living_sailing.py).</summary>
        const string Moored = "moored";

        static string ArtId(string scene) { return scene == Harbour ? Moored : scene; }

        /// <summary>No sun or moon reaches the storm or the dome over the world: they have their own light, the ship
        /// is drawn in it (vessel_ship_&lt;scene&gt;_&lt;look&gt;, voyage.py own_light) and her lamps are always lit.</summary>
        static bool OwnLight(string scene) { return scene == "edge" || scene == "firmament"; }
        const float OwnLamps = 0.75f;

        /// <summary>One scene (the harbour or an open sea) at two looks, the second over the first at the hour's blend.</summary>
        sealed class Gull { public VisualElement El; public float X, Y, Speed, Phase; public int Frame = -1; }

        sealed class Cloud { public VisualElement Body, Rim; public float X0, Y, Speed; public bool Storm; public float Shown = float.NaN; }

        sealed class Slot
        {
            public string Scene;
            public readonly VisualElement[] Sky = new VisualElement[2], Ground = new VisualElement[2], Pier = new VisualElement[2];
            public readonly VisualElement[] Crests = new VisualElement[2]; // two tiles side by side, scrolled
            // Living light: the scene's loop at the two looks (BackdropFx "sailing_living_<scene>_<look>"), in place
            // of the ground and crests; its id, so a look or scene change loads only what changed.
            public readonly VisualElement[] Live = new VisualElement[2];
            public readonly BackdropFx[] LiveFx = new BackdropFx[2];
            public readonly string[] LiveId = new string[2];
            public float Weight; // how much the slot shows now (Draw)
        }

        enum Phase { Harbour, Departing, Settling, AtSea, Swapping }

        readonly VisualElement host;
        readonly Slot[] slots = { new Slot(), new Slot() };
        readonly VisualElement sun, sunHalo, moon, moonHalo, vessel, mirror, lights, vignette, beam, glitter, cat;
        // The vessel and her reflection at the two looks, the second over the first at the hour's blend; her wake.
        readonly AnimSprite[] hulls = new AnimSprite[2], mirrors = new AnimSprite[2];
        readonly AnimSprite wake;
        readonly Clip[] hullClips = new Clip[2], mirrorClips = new Clip[2];
        Clip wakeClip;
        readonly Texture2D[] catTex = new Texture2D[2];
        int catShown = -1;
        // The glitter path (voyage.py glitter_<f>, GLITTER_W x the water's height), centred under the sun or moon.
        const int GlitterW = 80, GlitterFrames = 12;
        const float GlitterFps = 6f;
        readonly Texture2D[] glitterTex = new Texture2D[GlitterFrames];
        int glitterFrame = -1;
        Color glitterTint = new Color(0f, 0f, 0f, 0f);
        float orbX, orbY, orbOn;
        bool orbSun;
        /// <summary>The glitter's colour and strength at each look (night: the moon's, cool and fainter).</summary>
        static readonly Color[] GlitterTint =
        {
            new Color(0.8f, 0.86f, 1f, 0.75f), new Color(1f, 0.78f, 0.55f, 1f), new Color(1f, 0.96f, 0.82f, 0.85f), new Color(1f, 0.66f, 0.4f, 1f),
        };
        readonly List<Gull> gulls = new List<Gull>();
        readonly Texture2D[] gullTex = new Texture2D[2];
        readonly List<Cloud> clouds = new List<Cloud>();
        readonly VisualElement[] pierLamps = new VisualElement[2];
        readonly VisualElement quay, choreLayer;
        string wantChore, choreId, choreShown;
        float quayAlpha;
        /// <summary>Each look's cloud colours (clouds.txt): body, lit top, storm cloud.</summary>
        readonly Color[,] cloudColours = new Color[4, 3];
        readonly Color[] cloudShown = new Color[3];
        float cloudScale = -1f;
        float beamShown = float.NaN;
        readonly float[] slideShown = { float.NaN, float.NaN }, slideScale = { -1f, -1f };
        float harbourShown = float.NaN, harbourScale = -1f;
        int on; // the slot shown (or fading in)
        float fade = 1f; // 0..1 of the slide into the slot on
        int slideDir = 1; // +1: the new scene comes in from the right (heading out); -1: from the left (back to port)
        Phase phase;
        bool started, swapped;
        float time, phaseTime, crest, wakeTime, dtShown;
        string kind = "ship", wantKind, wantScene;
        bool wantSea;
        int lookA = -1, lookB = -1;
        float lookT = -1f, lamps;
        Color tint = Color.white;
        float scale = -1f, offX, offY;
        // What the vessel shows (change-only restyles).
        float vx, vwl, vpitch, valpha = 1f, vwake;
        float shownX = float.NaN, shownWl, shownPitch, vesselPlaced, crestShown = float.NaN, crestScale;
        Color tintShown = new Color(0f, 0f, 0f, 0f);
        int sail;
        string vesselKind, vesselPlace, slotShown0, slotShown1;
        int vesselLookA = -1, vesselLookB = -1, choreFrame = -1;

        /// <summary>The blurred scene the cards should show behind them (Art/BackdropBlur): the harbour's or the sea's.</summary>
        public string BlurId { get; private set; }
        /// <summary>The time of day's tint (DayLight.Tint) for the cards' blurs.</summary>
        public Color Tint { get { return tint; } }

        public SailingBackdrop(VisualElement backdrop)
        {
            host = backdrop;
            host.style.backgroundImage = new StyleBackground(StyleKeyword.None); // the layers draw the scene
            foreach (var s in slots) { s.Sky[0] = Layer(); s.Sky[1] = Layer(); }
            sunHalo = Layer(); sun = Layer(); moonHalo = Layer(); moon = Layer();
            sunHalo.style.backgroundImage = new StyleBackground(DayNight.Halo());
            moonHalo.style.backgroundImage = new StyleBackground(DayNight.Halo());
            sun.style.backgroundImage = new StyleBackground(DayNight.Disc());
            moon.style.backgroundImage = new StyleBackground(DayNight.Crescent());
            sunHalo.style.unityBackgroundImageTintColor = new Color(1f, 0.92f, 0.7f, 0.5f);
            moonHalo.style.unityBackgroundImageTintColor = new Color(0.78f, 0.84f, 1f, 0.3f);
            sun.style.unityBackgroundImageTintColor = new Color(1f, 0.96f, 0.82f, 1f);
            moon.style.unityBackgroundImageTintColor = new Color(0.9f, 0.91f, 0.95f, 1f);
            LoadClouds(); // over the sun and moon
            beam = Layer(); // in the sky, behind the shore
            beam.style.backgroundImage = new StyleBackground(Art.Load("Voyage", "beam"));
            // Living loops over the sky, sun, moon and beam: their clear sky is see-through, so the orbs move behind
            // their clouds and land (the storm's sky is drawn in).
            foreach (var s in slots) { s.Live[0] = Layer(); s.Live[1] = Layer(); }
            foreach (var s in slots) { s.Ground[0] = Layer(); s.Ground[1] = Layer(); }
            foreach (var s in slots) { s.Crests[0] = Layer(); s.Crests[1] = Layer(); }
            var crestTex = Art.Load("Voyage", "crests");
            foreach (var s in slots) foreach (var c in s.Crests) c.style.backgroundImage = new StyleBackground(crestTex);
            glitter = Layer(); // living light: the sun's or moon's path on the water, under it
            for (int i = 0; i < GlitterFrames; i++) glitterTex[i] = Art.Load("Voyage", "glitter_" + i);
            mirror = Layer();
            for (int i = 0; i < 2; i++) mirror.Add(mirrors[i] = new AnimSprite(0, "backdrop-fx"));
            wake = new AnimSprite(0, "backdrop-fx");
            host.Add(wake);
            vessel = Layer();
            for (int i = 0; i < 2; i++) vessel.Add(hulls[i] = new AnimSprite(0, "backdrop-fx"));
            foreach (var e in new[] { mirrors[0], mirrors[1], hulls[0], hulls[1] }) { e.style.left = 0f; e.style.top = 0f; }
            lights = Ui.Div("backdrop-fx");
            lights.pickingMode = PickingMode.Ignore;
            lights.style.left = 0f; lights.style.top = 0f; lights.style.right = 0f; lights.style.bottom = 0f;
            vessel.Add(lights);
            gullTex[0] = Art.Load("Voyage", "gull_0");
            gullTex[1] = Art.Load("Voyage", "gull_1");
            var rand = new System.Random(5);
            for (int i = 0; i < GullCount; i++)
            {
                var g = new Gull
                {
                    El = Layer(), X = (float)rand.NextDouble() * SceneW, Y = 18f + (float)rand.NextDouble() * 40f,
                    Speed = 5f + (float)rand.NextDouble() * 6f, Phase = (float)rand.NextDouble() * 6f,
                };
                gulls.Add(g);
            }
            foreach (var s in slots) { s.Pier[0] = Layer(); s.Pier[1] = Layer(); }
            cat = Layer();
            for (int i = 0; i < 2; i++) catTex[i] = Art.Load("Voyage", "cat_" + i);
            quay = Layer(); // on the pier, in front of the moored merchant
            quay.style.backgroundImage = new StyleBackground(Art.Load("Voyage", "quay"));
            choreLayer = Layer();
            var lampTex = Art.Load("Voyage", "pier_lamp");
            for (int i = 0; i < pierLamps.Length; i++)
            {
                pierLamps[i] = Layer();
                pierLamps[i].style.backgroundImage = new StyleBackground(lampTex);
            }
            vignette = Layer();
            vignette.style.backgroundImage = new StyleBackground(Art.Load("Voyage", "vignette"));
            // The layers at full strength under one veil, not each faded by the backdrop's opacity (.backdrop-veil).
            host.style.opacity = 1f;
            var veil = Ui.Div("backdrop-veil");
            veil.pickingMode = PickingMode.Ignore;
            host.Add(veil);
        }

        void LoadClouds()
        {
            var spec = Resources.Load<TextAsset>("Art/Voyage/clouds");
            if (spec == null) return;
            foreach (var raw in spec.text.Split('\n'))
            {
                var f = raw.Trim().Split(' ');
                if (f.Length == 5 && f[0] == "colour")
                {
                    int look = System.Array.IndexOf(Looks, f[1]);
                    if (look < 0) continue;
                    for (int k = 0; k < 3; k++) cloudColours[look, k] = Hex(f[2 + k]);
                }
                else if (f.Length == 5 && (f[0] == "cloud" || f[0] == "storm"))
                {
                    var c = new Cloud
                    {
                        Storm = f[0] == "storm", X0 = Num(f[2]), Y = Num(f[3]), Speed = Num(f[4]),
                        Body = Layer(),
                    };
                    c.Body.style.backgroundImage = new StyleBackground(Art.Load("Voyage", (c.Storm ? "cloud_storm_" : "cloud_") + f[1]));
                    if (!c.Storm)
                    {
                        c.Rim = Layer();
                        c.Rim.style.backgroundImage = new StyleBackground(Art.Load("Voyage", "cloud_rim_" + f[1]));
                    }
                    clouds.Add(c);
                }
            }
        }

        static float Num(string s)
        {
            float v;
            return float.TryParse(s, System.Globalization.NumberStyles.Float, System.Globalization.CultureInfo.InvariantCulture, out v) ? v : 0f;
        }

        static Color Hex(string s)
        {
            int v = System.Convert.ToInt32(s, 16);
            return new Color(((v >> 16) & 255) / 255f, ((v >> 8) & 255) / 255f, (v & 255) / 255f, 1f);
        }

        VisualElement Layer()
        {
            var e = Ui.Div("backdrop-fx");
            e.pickingMode = PickingMode.Ignore;
            host.Add(e);
            return e;
        }

        /// <summary>Moves the scene on. <paramref name="voyage"/>: the Sailing node being worked (null: none);
        /// <paramref name="idle"/>: the vessel to moor while there's none; <paramref name="chore"/>: the dock chore being
        /// worked (null: none), shown on the quay while the <see cref="ChoreVessel"/> is moored.</summary>
        public void Tick(float dt, NodeDef voyage, string idle, string chore)
        {
            wantChore = voyage == null ? chore : null;
            if (wantChore != null) { choreId = wantChore; idle = ChoreVessel; }
            dt = Mathf.Min(dt, 0.1f);
            dtShown = dt;
            time += dt;
            phaseTime += dt;
            wantSea = voyage != null;
            wantKind = wantSea ? VesselOf(voyage) : idle ?? kind;
            wantScene = wantSea ? SceneryOf(voyage) : Harbour;
            if (!started) // opened mid-voyage or idle: straight to where it is
            {
                started = true;
                kind = wantKind;
                Show(wantScene, true, 1);
                phase = wantSea ? Phase.AtSea : Phase.Harbour;
            }
            Step();
            StepFade(dt);
            bool quayOn = wantChore != null && kind == ChoreVessel && phase == Phase.Harbour;
            quayAlpha = Mathf.MoveTowards(quayAlpha, quayOn ? 1f : 0f, dt / QuayFade);
            crest = (crest + CrestPxPerSec * dt) % SceneW;
            wakeTime += dt;
            Hour();
            if (!Layout()) return;
            Pose();
            Draw();
        }

        /// <summary>The phase machine: where the vessel is and which scene shows.</summary>
        void Step()
        {
            switch (phase)
            {
                case Phase.Harbour:
                    if (wantKind != kind) Swap();
                    else if (wantSea) Go(Phase.Departing);
                    break;
                case Phase.Departing:
                    if (!wantSea || wantKind != kind) Swap();
                    else if (phaseTime >= DepartSeconds) { Show(wantScene, false, 1); Go(Phase.Settling); }
                    break;
                case Phase.Settling:
                    if (phaseTime >= SlideSeconds) Go(Phase.AtSea);
                    break;
                case Phase.AtSea:
                    if (!wantSea || wantKind != kind || wantScene != slots[on].Scene) Swap();
                    break;
                case Phase.Swapping:
                    if (!swapped && phaseTime >= SwapSeconds / 2f)
                    {
                        swapped = true; // the vessel is out of sight: change it, its place and the scene
                        kind = wantKind;
                        Show(wantScene, false, wantScene == Harbour ? -1 : 1);
                    }
                    if (phaseTime >= SwapSeconds) Go(slots[on].Scene == Harbour ? Phase.Harbour : Phase.AtSea);
                    break;
            }
        }

        void Go(Phase p) { phase = p; phaseTime = 0f; }

        void Swap()
        {
            if (phase == Phase.Swapping) return;
            Go(Phase.Swapping);
            swapped = false;
        }

        /// <summary>Puts a scene in the hidden slot and slides it in, from the right (<paramref name="dir"/> 1) or the
        /// left (-1), pushing the old one out the other side (or shows it at once).</summary>
        void Show(string scene, bool now, int dir)
        {
            if (slots[on].Scene == scene) return;
            on = 1 - on;
            slideDir = dir;
            slots[on].Scene = scene;
            fade = now || Settings.ReduceMotion ? 1f : 0f;
            lookA = -1; // reload the slot's textures
            BlurId = scene == Harbour ? "sailing" : "sailing_" + scene;
        }

        void StepFade(float dt)
        {
            if (fade < 1f) fade = Mathf.Min(1f, fade + dt / SlideSeconds);
        }

        /// <summary>The two looks the hour falls between (Day only while day and night are off), the tint and the lamps.</summary>
        void Hour()
        {
            int a, b;
            float t;
            DayLight.LookNow(out a, out b, out t);
            t = Mathf.Round(t * 32f) / 32f;
            tint = Color.Lerp(DayLight.Tint[a], DayLight.Tint[b], t);
            lamps = Mathf.Round(Mathf.Lerp(Lamps[a], Lamps[b], t) * 16f) / 16f;
            bool live = Settings.LivingBackdrops && LiveArt;
            if (live != living) { living = live; slotShown0 = slotShown1 = "?"; lookA = -1; }
            if (a == lookA && b == lookB && t == lookT) return;
            bool looks = a != lookA || b != lookB;
            lookA = a; lookB = b; lookT = t;
            if (looks || slotShown0 != slots[0].Scene || slotShown1 != slots[1].Scene)
            {
                slotShown0 = slots[0].Scene;
                slotShown1 = slots[1].Scene;
                foreach (var s in slots) Dress(s);
            }
        }

        /// <summary>Living light (Settings.LivingBackdrops, with the art built): each scene is a lit loop per look
        /// (Tools/ArtGen living_sailing.py) of its land and water, in place of the still ground and drawn swell; the sky,
        /// clouds, sun and moon move on behind it, and the vessel, pier, lamps, beam and gulls over it.</summary>
        bool living;
        float liveClock;
        const float LiveLoopSeconds = 4f; // 32 frames at 8 fps (living_sailing.py)
        static int hasLiveArt = -1;

        static bool LiveArt
        {
            get
            {
                if (hasLiveArt < 0) hasLiveArt = Resources.Load<TextAsset>("Art/BackdropFx/sailing_living_moored_day") != null ? 1 : 0;
                return hasLiveArt == 1;
            }
        }

        /// <summary>Loads a slot's living loops for the two looks (only those that changed), or drops them while off.</summary>
        void DressLive(Slot s)
        {
            for (int i = 0; i < 2; i++)
            {
                string id = null;
                if (living && s.Scene != null && (i == 0 || lookB != lookA))
                    id = "sailing_living_" + ArtId(s.Scene) + "_" + Looks[i == 0 ? lookA : lookB];
                if (id == s.LiveId[i]) continue;
                s.LiveId[i] = id;
                s.Live[i].Clear();
                s.LiveFx[i] = id != null ? BackdropFx.For(s.Live[i], id) : null;
            }
        }

        /// <summary>Loads a slot's textures for the two looks.</summary>
        void Dress(Slot s)
        {
            DressLive(s);
            if (s.Scene == null) return;
            bool harbour = s.Scene == Harbour;
            string sky = s.Scene == "edge" ? "sky_storm_" : "sky_";
            for (int i = 0; i < 2; i++)
            {
                string look = Looks[i == 0 ? lookA : lookB];
                Tex(s.Sky[i], Art.Load("Voyage", sky + look)); // living: behind the loop's see-through sky
                Tex(s.Ground[i], living ? null : Art.Load("Voyage", "sea_" + ArtId(s.Scene) + "_" + look));
                Tex(s.Pier[i], harbour ? Art.Load("Voyage", "pier_" + look) : null);
            }
        }

        static void Tex(VisualElement e, Texture2D t)
        {
            e.style.backgroundImage = t != null ? new StyleBackground(t) : new StyleBackground(StyleKeyword.None);
        }

        /// <summary>The scene's scale and offset as the backdrop draws it (USS cover, centred, bottom-aligned); false
        /// until it has a size. Sizes the full-scene layers when it changes.</summary>
        bool Layout()
        {
            float s, ox, oy;
            if (!SceneKit.Fit(host, SceneW, SceneH, out s, out ox, out oy)) return false;
            if (s == scale && ox == offX && oy == offY) return true;
            scale = s; offX = ox; offY = oy;
            foreach (var sl in slots)
                for (int i = 0; i < 2; i++)
                {
                    Place(sl.Sky[i], 0, 0, SceneW, SceneH);
                    Place(sl.Ground[i], 0, 0, SceneW, SceneH);
                    Place(sl.Pier[i], 0, 0, SceneW, SceneH);
                    Place(sl.Crests[i], 0, 0, SceneW, SceneH);
                    Place(sl.Live[i], 0, 0, SceneW, SceneH);
                }
            Place(vignette, 0, 0, SceneW, SceneH);
            Place(quay, 0, 0, SceneW, SceneH);
            Place(choreLayer, 0, 0, SceneW, SceneH);
            Place(cat, CatX, CatY, CatW, CatH);
            Place(beam, LampX - BeamR, LampY - BeamR, BeamR * 2, BeamR * 2);
            for (int i = 0; i < pierLamps.Length; i++)
                Place(pierLamps[i], PierLampX[i] - LampSize / 2, PierLampY - LampSize / 2, LampSize, LampSize);
            return true;
        }

        void Place(VisualElement e, float x, float y, float w, float h)
        {
            e.style.left = offX + x * scale;
            e.style.top = offY + y * scale;
            e.style.width = w * scale;
            e.style.height = h * scale;
        }

        /// <summary>Places a sprite that moves every frame (vessel, gulls, clouds, sun): by translate, not left/top, so no
        /// layout pass runs. The layers placed only in Layout keep <see cref="Place"/> (some slide by translate).</summary>
        void Move(VisualElement e, float x, float y, float w, float h)
        {
            SceneKit.Move(e, offX + x * scale, offY + y * scale);
            SceneKit.Size(e, w * scale, h * scale);
        }

        static float Ease(float t) { t = Mathf.Clamp01(t); return t * t * (3f - 2f * t); }

        /// <summary>Where the vessel is, how full its sails, how it rides, and its wake, for the phase.</summary>
        void Pose()
        {
            float bobSea = Mathf.Sin(time * 2.2f) * 2f, pitchSea = Mathf.Sin(time * 2.2f + 1.2f) * 2f;
            float bobPort = Mathf.Sin(time * 1.5f) * 0.6f;
            valpha = 1f;
            switch (phase)
            {
                case Phase.Harbour:
                    // Steady while a chore is drawn round it, so the deckhand on deck doesn't float off it.
                    vx = MooredX; vwl = MooredWl + (wantChore != null || quayAlpha > 0f ? 0f : bobPort); vpitch = 0f; sail = 0; vwake = 0f;
                    break;
                case Phase.Departing:
                {
                    float t = phaseTime / DepartSeconds;
                    sail = Mathf.Clamp(Mathf.FloorToInt((t - 0.15f) / 0.4f * 3f + 0.5f), 0, 3);
                    float go = Ease((t - 0.3f) / 0.7f);
                    vx = Mathf.Lerp(MooredX, OutX, go);
                    vwl = MooredWl + Mathf.Lerp(bobPort, bobSea * 0.5f, go);
                    vpitch = pitchSea * 0.3f * go;
                    vwake = go;
                    break;
                }
                case Phase.Settling:
                {
                    float k = Ease(phaseTime / SlideSeconds);
                    sail = 3;
                    vx = Mathf.Lerp(OutX, SeaX, k);
                    vwl = Mathf.Lerp(MooredWl, SeaWl, k) + bobSea * Mathf.Lerp(0.5f, 1f, k);
                    vpitch = pitchSea * Mathf.Lerp(0.3f, 1f, k);
                    vwake = 1f;
                    break;
                }
                case Phase.AtSea:
                    sail = 3; vx = SeaX; vwl = SeaWl + bobSea; vpitch = pitchSea; vwake = 1f;
                    break;
                case Phase.Swapping:
                {
                    float half = SwapSeconds / 2f;
                    valpha = phaseTime < half ? 1f - phaseTime / half : (phaseTime - half) / half;
                    if (!swapped) break; // fading out where it was
                    bool sea = slots[on].Scene != Harbour;
                    sail = sea ? 3 : 0;
                    vx = sea ? SeaX : MooredX;
                    vwl = sea ? SeaWl + bobSea : MooredWl + bobPort;
                    vpitch = sea ? pitchSea : 0f;
                    vwake = sea ? 1f : 0f;
                    break;
                }
            }
            if (slots[on].Scene == Harbour) vx += SlideX(on); // moored: it comes in with the harbour
        }

        /// <summary>How far (scene px) a slot is slid sideways now: the one on comes in, the other goes out.</summary>
        float SlideX(int i)
        {
            float k = Ease(fade);
            return Mathf.Round(i == on ? slideDir * (1f - k) * SlideGap : -slideDir * k * SlideGap);
        }

        void Draw()
        {
            float k = Ease(fade), harbourW = 0f, stormW = 0f, darkW = 0f, harbourX = 0f;
            for (int i = 0; i < 2; i++)
            {
                var s = slots[i];
                // Both scenes show in full while one slides in and pushes the other out; the old one hides once gone.
                float weight = s.Scene == null || (i != on && k >= 1f) ? 0f : 1f;
                float x = SlideX(i);
                bool harbour = s.Scene == Harbour;
                if (harbour) { harbourW += weight; harbourX = x; }
                if (s.Scene == "edge") stormW += i == on ? k : 1f - k; // the storm's clouds fade in
                if (OwnLight(s.Scene)) darkW += i == on ? k : 1f - k; // and the sun, moon and gulls out
                Pair(s.Sky, weight);
                Pair(s.Ground, living ? 0f : weight);
                Pair(s.Live, living ? weight : 0f);
                s.Weight = weight;
                Pair(s.Pier, harbour ? weight : 0f);
                float cw = harbour || living ? 0f : weight;
                for (int c = 0; c < 2; c++) Opacity(s.Crests[c], cw);
                Slide(i, x);
            }
            if (harbourX != harbourShown || scale != harbourScale) // the harbour's lamps and beam go with it
            {
                harbourShown = harbourX; harbourScale = scale;
                var t = new Translate(harbourX * scale, 0f);
                beam.style.translate = t;
                cat.style.translate = t;
                quay.style.translate = t;
                choreLayer.style.translate = t;
                foreach (var l in pierLamps) l.style.translate = t;
            }
            float shift = -Mathf.Floor(crest);
            if (shift != crestShown || scale != crestScale)
            {
                crestShown = shift; crestScale = scale;
                foreach (var sl in slots)
                    for (int c = 0; c < 2; c++) sl.Crests[c].style.left = offX + (shift + c * SceneW) * scale;
            }
            if (tint != tintShown) // the swell, the wake and those on the quay take the hour's light (the vessel is drawn in it)
            {
                tintShown = tint;
                foreach (var sl in slots) foreach (var c in sl.Crests) c.style.unityBackgroundImageTintColor = tint;
                cat.style.unityBackgroundImageTintColor = tint;
                wake.style.unityBackgroundImageTintColor = tint;
                quay.style.unityBackgroundImageTintColor = tint;
                choreLayer.style.unityBackgroundImageTintColor = tint;
            }
            Orbs(1f - darkW);
            Clouds(stormW); // the scenes leave the sky clear, so these drift on without a loop's reset
            PlayLive();
            Glitter(darkW);
            Beam(harbourW);
            Gulls(OwnLight(slots[on].Scene) ? 0f : 1f - lamps);
            // The vessel and its wake.
            DressVessel();
            for (int i = 0; i < 2; i++)
            {
                hulls[i].Show(hullClips[i], sail * SheetCols + Mathf.FloorToInt(time * VesselFps) % VesselFrames);
                mirrors[i].Show(mirrorClips[i], (sail > 1 ? MirrorFrames : 0) + Mathf.FloorToInt(time * MirrorFps) % MirrorFrames);
            }
            Pair(hulls, 1f);
            Pair(mirrors, 1f);
            float px = Mathf.Round(vx), pw = Mathf.Round(vwl), pr = Mathf.Round(vpitch * 2f) / 2f;
            if (px != shownX || pw != shownWl || pr != shownPitch || vesselPlaced != scale)
            {
                shownX = px; shownWl = pw; shownPitch = pr; vesselPlaced = scale;
                Move(vessel, px - VesselCx, pw - VesselWl, VesselW, VesselH);
                Move(mirror, px - VesselCx, pw + 1, VesselW, MirrorH); // on the water: not pitched
                Move(wake, px - WakeX, pw - WakeY, WakeW, WakeH);
                for (int i = 0; i < 2; i++)
                {
                    SceneKit.Size(hulls[i], VesselW * scale, VesselH * scale);
                    SceneKit.Size(mirrors[i], VesselW * scale, MirrorH * scale);
                }
                vessel.style.rotate = new Rotate(Angle.Degrees(pr));
            }
            Opacity(vessel, valpha);
            Opacity(mirror, valpha);
            Opacity(lights, Mathf.Max(lamps, vesselPlace != null ? OwnLamps : 0f) * Flicker(0f));
            for (int i = 0; i < pierLamps.Length; i++) Opacity(pierLamps[i], lamps * harbourW * Flicker(3.1f + i * 4.7f)); // each its own flame
            wake.Show(wakeClip, Mathf.FloorToInt(wakeTime * WakeFps) % WakeFrames);
            Opacity(wake, vwake * valpha);
            Opacity(cat, harbourW);
            int tail = time % 5f < 0.5f || time % 7f < 0.4f ? 1 : 0;
            if (tail != catShown) { catShown = tail; Tex(cat, catTex[tail]); }
            DrawChore(harbourW);
        }

        /// <summary>The vessel's sheets, drawn in the light of the two looks (or of the scene's own: <see cref="OwnLight"/>),
        /// loaded when she, her light or a look changes.</summary>
        void DressVessel()
        {
            string place = OwnLight(slots[on].Scene) && kind == "ship" ? slots[on].Scene : null;
            if (kind == vesselKind && place == vesselPlace && lookA == vesselLookA && lookB == vesselLookB) return;
            if (kind != vesselKind)
            {
                Tex(lights, Art.Load("Voyage", "lights_" + kind));
                wakeClip = Clip.LoadGrid("Voyage", "wake_" + kind, WakeFrames, SheetCols);
            }
            vesselKind = kind; vesselPlace = place; vesselLookA = lookA; vesselLookB = lookB;
            for (int i = 0; i < 2; i++)
            {
                string name = "_" + kind + (place != null ? "_" + place : "") + "_" + Looks[i == 0 ? lookA : lookB];
                hullClips[i] = Clip.LoadGrid("Voyage", "vessel" + name, Sails * VesselFrames, SheetCols);
                mirrorClips[i] = Clip.LoadGrid("Voyage", "mirror" + name, 2 * MirrorFrames, SheetCols);
            }
        }

        /// <summary>The busy quay and the deckhand at their chore, looping (change-only), faded with the harbour.</summary>
        void DrawChore(float harbourW)
        {
            float a = quayAlpha * harbourW;
            Opacity(quay, a);
            Opacity(choreLayer, a);
            if (a <= 0f || choreId == null) return;
            int frame = Mathf.FloorToInt(time * ChoreFps) % ChoreFrames;
            if (choreId == choreShown && frame == choreFrame) return;
            choreShown = choreId;
            choreFrame = frame;
            Tex(choreLayer, Art.Load("Voyage", "chore_" + choreId + "_" + frame));
        }

        /// <summary>Shifts a slot's layers <paramref name="x"/> scene px sideways (change-only).</summary>
        void Slide(int i, float x)
        {
            if (x == slideShown[i] && scale == slideScale[i]) return;
            slideShown[i] = x; slideScale[i] = scale;
            var s = slots[i];
            var t = new Translate(x * scale, 0f);
            for (int j = 0; j < 2; j++)
            {
                s.Sky[j].style.translate = t;
                s.Ground[j].style.translate = t;
                s.Pier[j].style.translate = t;
                s.Crests[j].style.translate = t;
                s.Live[j].style.translate = t;
            }
        }

        /// <summary>A lantern flickering like a flame: a few uneven waves, mostly bright, now and then dipping. Lamps
        /// with different <paramref name="phase"/>s flicker out of step.</summary>
        float Flicker(float phase)
        {
            float t = time + phase;
            float f = 0.84f + 0.08f * Mathf.Sin(t * 7.3f) + 0.05f * Mathf.Sin(t * 13.1f + 1f) + 0.04f * Mathf.Sin(t * 23.7f + 2f);
            return Mathf.Clamp01(f);
        }

        /// <summary>The lighthouse's beam sweeping to and fro over the harbour after dark (change-only, 1/2 degree steps).</summary>
        void Beam(float harbourW)
        {
            float a = lamps * harbourW;
            Opacity(beam, a);
            if (a <= 0f) return;
            float deg = Mathf.Round(Mathf.Sin(time * 2f * Mathf.PI / BeamPeriod) * BeamSweep * 2f) / 2f;
            if (deg == beamShown) return;
            beamShown = deg;
            beam.style.rotate = new Rotate(Angle.Degrees(deg));
        }

        /// <summary>Gulls drifting right across the sky by day (gone at night and in the storm), flapping now and then.</summary>
        void Gulls(float day)
        {
            foreach (var g in gulls)
            {
                Opacity(g.El, day);
                if (day <= 0f) continue;
                g.X += g.Speed * dtShown;
                if (g.X > SceneW + 10f) { g.X = -10f; g.Y = 18f + (g.Y * 7.3f) % 40f; }
                float y = g.Y + Mathf.Sin(time * 0.8f + g.Phase) * 3f;
                int frame = Mathf.Sin(time * 5f + g.Phase) > 0.2f ? 0 : 1; // flaps, then glides
                if (frame != g.Frame) { g.Frame = frame; g.El.style.backgroundImage = new StyleBackground(gullTex[frame]); }
                Move(g.El, Mathf.Round(g.X), Mathf.Round(y), GullW, GullH);
            }
        }

        /// <summary>The clouds drifting left (the storm's faster), in the hour's colours; the storm's show by the
        /// storm sky's weight, the others by the rest (change-only, whole scene px).</summary>
        void Clouds(float stormW)
        {
            for (int k = 0; k < 3; k++)
            {
                var c = Color.Lerp(cloudColours[lookA, k], cloudColours[lookB, k], lookT);
                if (c == cloudShown[k]) continue;
                cloudShown[k] = c;
                foreach (var cl in clouds)
                {
                    if (k == 0 && !cl.Storm) cl.Body.style.unityBackgroundImageTintColor = c;
                    else if (k == 1 && cl.Rim != null) cl.Rim.style.unityBackgroundImageTintColor = c;
                    else if (k == 2 && cl.Storm) cl.Body.style.unityBackgroundImageTintColor = c;
                }
            }
            bool rescaled = scale != cloudScale;
            cloudScale = scale;
            float span = SceneW + 2f * CloudMargin;
            foreach (var cl in clouds)
            {
                float x = ((cl.X0 + CloudMargin - cl.Speed * time) % span + span) % span - CloudMargin;
                float edge = Ease((Mathf.Min(x, SceneW - x) + 30f) / 70f);
                float a = stormW < 0f ? 0f : (cl.Storm ? stormW : 1f - stormW) * edge; // -1: living light, its own clouds
                Opacity(cl.Body, a);
                if (cl.Rim != null) Opacity(cl.Rim, a);
                if (a <= 0f) continue;
                x = Mathf.Round(x);
                if (x == cl.Shown && !rescaled) continue;
                cl.Shown = x;
                Move(cl.Body, x - CloudW / 2, cl.Y - CloudH / 2, CloudW, CloudH);
                if (cl.Rim != null) Move(cl.Rim, x - CloudW / 2, cl.Y - CloudH / 2, CloudW, CloudH);
            }
        }

        /// <summary>Plays the shown living loops on one clock, so the two looks being blended line up.</summary>
        void PlayLive()
        {
            if (!living) return;
            liveClock = (liveClock + dtShown) % LiveLoopSeconds;
            foreach (var s in slots)
                for (int i = 0; i < 2; i++)
                {
                    var fx = s.LiveFx[i];
                    if (fx == null || s.Weight <= 0f || (i == 1 && lookA == lookB)) continue;
                    fx.Tick(dtShown);
                    fx.SeekLoops(liveClock);
                }
        }

        /// <summary>The sun's or moon's glitter path on the water, under it as it moves (not where neither shows),
        /// in the hour's colour; stronger the lower it hangs.</summary>
        void Glitter(float darkW)
        {
            float a = orbOn * (1f - darkW);
            if (a > 0f)
            {
                var c = Color.Lerp(GlitterTint[lookA], GlitterTint[lookB], lookT);
                if (!orbSun) c = GlitterTint[0];
                float low = Mathf.Clamp01((orbY - 14f) / (Horizon - 14f)); // 0 high in the sky, 1 at the horizon
                a *= c.a * Mathf.Lerp(0.6f, 1f, low);
                var tc = new Color(c.r, c.g, c.b, 1f);
                if (tc != glitterTint) { glitterTint = tc; glitter.style.unityBackgroundImageTintColor = tc; }
                Move(glitter, orbX - GlitterW / 2, Horizon + 1, GlitterW, SceneH - Horizon);
                int f = Mathf.FloorToInt(time * GlitterFps) % GlitterFrames;
                if (f != glitterFrame) { glitterFrame = f; Tex(glitter, glitterTex[f]); }
            }
            Opacity(glitter, a);
        }

        /// <summary>A layer at two looks: the first at the weight, the second over it at the weight times the blend.</summary>
        void Pair(VisualElement[] e, float weight)
        {
            Opacity(e[0], weight);
            Opacity(e[1], lookA == lookB ? 0f : weight * lookT);
        }

        static void Opacity(VisualElement e, float a) { SceneKit.Opacity(e, a); }

        /// <summary>The sun and moon on their arcs, behind the far shore and the sea (Day only while off: noon);
        /// <paramref name="shown"/>: 0 where neither reaches (<see cref="OwnLight"/>).</summary>
        void Orbs(float shown)
        {
            int a, b; float t;
            float hour = DayLight.LookNow(out a, out b, out t);
            orbOn = 0f;
            Opacity(sun, shown); Opacity(sunHalo, shown); Opacity(moon, shown); Opacity(moonHalo, shown);
            Arc(sun, sunHalo, hour, DayLight.SunUp, DayLight.SunDown, 11, 44);
            Arc(moon, moonHalo, hour, DayLight.SunDown, DayLight.SunUp + 24f, 9, 30);
        }

        void Arc(VisualElement disc, VisualElement halo, float hour, float up, float down, int size, int haloSize)
        {
            float x, y;
            bool visible = DayLight.OrbAt(hour, up, down, SceneW, Horizon, out x, out y);
            Ui.Show(disc, visible);
            Ui.Show(halo, visible);
            if (!visible) return;
            if (orbOn <= 0f) { orbOn = 1f; orbX = x; orbY = y; orbSun = disc == sun; } // the glitter follows it
            Move(disc, x - size / 2f, y - size / 2f, size, size);
            Move(halo, x - haloSize / 2f, y - haloSize / 2f, haloSize, haloSize);
        }
    }
}
