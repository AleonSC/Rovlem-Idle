using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The scene at the top of a plot skill's panel (Farming, <see cref="SkillDef.HasPlots"/>), shown in place of
    /// <see cref="WorkScene"/> (mockups/farm-strip): one tier of the field at a time (the one you last harvested in, else
    /// your best tier with an open plot), its five plots always at the same five spots over a lit farm
    /// (<see cref="FarmStripSky"/>). A plot shows its crop's "&lt;crop&gt;_grow" frames (bare, sprouts, leafy) and sways ripe
    /// ("_idle") in a warm glow with sparkles once it's ready; an empty plot is "_untilled"; one you haven't opened is
    /// staked-out long grass. The plate under each says what it needs: PLANT (when a click would, Game.SuggestedCrop),
    /// the time left (filling as it grows), HARVEST, or the level or coins that open it. On a phone the plots stand side
    /// by side, so you and the farmhands work from behind them.
    ///
    /// Harvests are instant in Core (Game.Farm.cs); the walk is only shown. When you harvest a plot (click it here or
    /// its card), you walk over to it, swing the hoe, and the plot plays its "_hit" clip with the crop popping up. Several
    /// harvests at once (Harvest all) are walked in turn. Hired farmhands (the skill's workers) each stand at their own
    /// plot, from the far end inwards (Game.FarmhandAt), and swing whenever theirs ripens.
    /// </summary>
    public sealed class FarmScene : Panel
    {
        // Must match Tools/ArtGen/anim.py: 48px frames, the target TREE_OFFSET (22) px in from the worker's frame.
        const int YouScale = 3, HandScale = 2, TargetAt = 48 - 26;
        const float WalkPxPerSecond = 420f;
        // A plot's art is 32 units wide, starting 2 units into its frame: Middle is its centre. Lead: room for you, left of the first.
        const int Middle = 18, Lead = 60, NarrowUnder = 900, PlateW = 104, PlateIconFrom = 66;
        const int BehindAt = 20; // on a phone: how far left of a plot its farmhand stands, behind it
        /// <summary>The plots' size: as close as you are, or side by side where five that big don't fit (a phone).</summary>
        int PlotScale { get { return narrow ? 2 : 3; } }

        sealed class Plot
        {
            public int Index; // in the field (Game.FarmPlots)
            public VisualElement Root;
            public AnimSprite Sprite;
            public bool Open; // unlocked (else the staked-out grass)
            public AnimSprite Glow, Spark; // while ripe
            public VisualElement Plate, PlateFill, PlateIcon;
            public Label PlateText;
            public long PlateStamp;
            public string PlateTone;
            public bool Hitting;
            public float X;
            public AnimSprite Hand; // the farmhand working this plot, if any
            public Clip HandIdle, HandChop;
            // The crop's clips, looked up when the crop changes (not every frame); ClipsFor: the crop they're for.
            public NodeDef ClipsFor;
            public bool HasClips;
            public Clip Untilled, Grow, Idle;
            // Whether a click would plant (Game.SuggestedCrop), asked again only when PlantStamp moves.
            public bool CanPlant;
            public long PlantStamp;
            public Action HitDone, HandDone; // built once per plot, not per harvest
        }

        /// <summary>A harvest waiting for the walk over: what the scene needs of the event, copied when it fired.</summary>
        struct Harvest
        {
            public int Plot;
            public string NodeId;
            public bool HasLoot;
            public ItemStack Loot;

            public Harvest(ActionCompletedInfo info)
            {
                Plot = info.Plot;
                NodeId = info.NodeId;
                HasLoot = info.Gained.Count > 0;
                Loot = HasLoot ? info.Gained[0] : default(ItemStack);
            }
        }

        readonly Game game;
        readonly SkillDef skill;
        readonly VisualElement stage, hands, popups;
        readonly FarmStripSky sky;
        readonly Label caption;
        readonly List<Plot> plots = new List<Plot>();
        readonly AnimSprite player;
        readonly Queue<Harvest> walks = new Queue<Harvest>();
        readonly PopLayer pops;
        Clip playerIdle, playerChop;
        string material = "?";
        float playerX, targetX;
        bool swinging, walking, narrow;
        float glowClock;
        Harvest walkingTo;
        Action swingDone;
        long plotsStamp, captionStamp;
        int pinnedTier = -1; // the tier you last harvested in (-1: the best tier with an open plot)
        int popups0;

        /// <summary>True when the skill has plots and their art (the panel shows nothing otherwise).</summary>
        public readonly bool Available;

        public FarmScene(Game game, SkillDef skill) : base("work-scene", "farm-scene", "close-scene")
        {
            this.game = game;
            this.skill = skill;
            Available = skill.HasPlots && Art.Load("FarmStrip", "sky_day") != null && skill.Verb != null && Clip.Load("player_" + skill.Verb) != null;
            if (!Available) return;

            var back = Ui.Div("scene-daynight");
            back.pickingMode = PickingMode.Ignore;
            Root.Add(back);
            sky = FarmStripSky.For(back);

            stage = Ui.Div("scene-stage");
            stage.RegisterCallback<GeometryChangedEvent>(e => PlacePlots());
            Root.Add(stage);
            player = Motion.Dynamic(new AnimSprite(48 * YouScale, "scene-player", "farm-player"));
            hands = Ui.Div("scene-popups"); // the farmhands, behind every plot
            hands.pickingMode = PickingMode.Ignore;
            popups = Ui.Div("scene-popups");
            popups.pickingMode = PickingMode.Ignore;
            pops = new PopLayer(popups, game);
            var status = Ui.Div("scene-caption", "farm-caption");
            status.Add(Banner.Gem());
            caption = Ui.Text("", "farm-caption-text");
            status.Add(caption);
            Root.Add(status);

            // A click on the field (not on a plot) harvests everything ripe and replants each plot's last crop.
            Root.RegisterCallback<ClickEvent>(e => { game.HarvestAll(); game.PlantAll(); });
            game.ActionCompleted += OnCompleted;
        }

        public override void Unbind()
        {
            if (Available) game.ActionCompleted -= OnCompleted;
        }

        // ---------------- Plots ----------------

        /// <summary>Rebuilds the row when a plot opens or a farmhand is hired (or the tool tier changes).</summary>
        void SyncPlots()
        {
            int tier = ShownTier();
            var b = game.Boosts(skill.Id);
            string mat = b.ToolMaterial;
            var stamp = new Stamp().Add(game.PlotsOpen).Add(tier).Add(b.Hired).Add(mat ?? "");
            if (!stamp.Changed(ref plotsStamp)) return;
            material = mat;
            playerIdle = SceneKit.WorkerClip("player", skill.Verb + "_idle", material);
            playerChop = SceneKit.WorkerClip("player", skill.Verb, material);
            stage.Clear();
            hands.Clear();
            plots.Clear();
            stage.Add(hands);
            int first = tier * GameRules.FarmPlotsPerTier;
            for (int i = first; i < first + GameRules.FarmPlotsPerTier && i < game.PlotCount; i++)
            {
                var p = new Plot { Index = i, Open = game.PlotUnlocked(i) };
                p.HitDone = () => p.Hitting = false;
                p.Root = Ui.Div("scene-lane", "farm-plot");
                p.Glow = Layer(p, "ripe_glow");
                p.Sprite = new AnimSprite(48 * PlotScale, "scene-tree");
                p.Root.Add(p.Sprite);
                p.Spark = Layer(p, "ripe_spark");
                BuildPlate(p);
                plots.Add(p);
                stage.Add(p.Root);
                int index = i;
                if (!p.Open)
                {
                    p.Root.AddToClassList("farm-plot-locked");
                    p.Sprite.Show(Clip.Load("FarmStrip", "plot_locked"), 0);
                    int level = GameRules.FarmPlotLevels[i];
                    long cost = GameRules.FarmPlotCosts[i];
                    HoverCard.Hint(p.Root, "Plot " + (i - first + 1) + " opens at " + skill.Name + " level " + level
                        + (cost > 0 ? " for " + Format.Whole(cost) + " coins" : "") + ": unlock it on its card below");
                    continue; // a click falls through to the field
                }
                HoverCard.Attach(p.Root, () =>
                {
                    var c = game.PlotCrop(index) ?? game.SuggestedCrop(index);
                    return c != null ? new HoverRef(WikiKind.Node, c.Id) : new HoverRef(WikiKind.Skill, skill.Id);
                });
                Ui.OnClick(p.Root, e =>
                {
                    e.StopPropagation(); // not the field's Harvest all
                    string why = "nothing to plant";
                    var crop = game.SuggestedCrop(index);
                    bool ok = game.PlotEmpty(index) ? crop != null && game.Plant(index, crop.Id, out why) : game.Harvest(index, out why);
                    if (!ok) Ui.Pulse(p.Root, "chop", 0.09f);
                });
                int hand = game.FarmhandAt(i);
                if (hand >= 0)
                {
                    string who = SceneKit.HelperLooks[hand % SceneKit.HelperLooks.Length];
                    p.HandIdle = SceneKit.WorkerClip(who, skill.Verb + "_idle", material);
                    p.HandChop = SceneKit.WorkerClip(who, skill.Verb, material);
                    p.Hand = new AnimSprite(48 * HandScale, "scene-player", "farm-hand");
                    p.Hand.Play(p.HandIdle, 2f, true);
                    p.HandDone = () => p.Hand.Play(p.HandIdle, 2f, true);
                    hands.Add(p.Hand);
                }
            }
            stage.Add(player);
            stage.Add(popups);
            if (player.Current == null) player.Play(playerIdle, 2f, true);
            PlacePlots();
        }

        /// <summary>The tier of the field on show: the one you last harvested in, else the best with an open plot.</summary>
        int ShownTier()
        {
            if (pinnedTier >= 0 && game.PlotUnlocked(pinnedTier * GameRules.FarmPlotsPerTier)) return pinnedTier;
            int best = 0;
            for (int i = 0; i < game.PlotCount; i++) if (game.PlotUnlocked(i)) best = GameRules.FarmPlotTier(i);
            return best;
        }

        /// <summary>A plot-sized sprite over (or under) the plot's own, shown while it is ripe.</summary>
        AnimSprite Layer(Plot p, string clip)
        {
            var e = new AnimSprite(48 * PlotScale, "farm-ripe-fx");
            e.Play(Clip.Load("FarmStrip", clip), 12f, true);
            Ui.Show(e, false);
            p.Root.Add(e);
            return e;
        }

        /// <summary>The plate under a plot: a fill, an icon and a word or two.</summary>
        static void BuildPlate(Plot p)
        {
            p.Plate = Ui.Div("farm-plate");
            p.PlateFill = Ui.Div("farm-plate-fill");
            p.Plate.Add(p.PlateFill);
            p.PlateIcon = Ui.Div("sprite", "farm-plate-icon");
            p.Plate.Add(p.PlateIcon);
            p.PlateText = Ui.Text("", "farm-plate-text");
            p.Plate.Add(p.PlateText);
            Ui.NoPicking(p.Plate); // the plot under it takes the click
            p.Root.Add(p.Plate);
        }

        /// <summary>Five equal spots across the strip, whichever plots are open.</summary>
        void PlacePlots()
        {
            float w = stage.resolvedStyle.width;
            if (float.IsNaN(w) || w <= 0 || plots.Count == 0) return;
            narrow = w < NarrowUnder;
            stage.EnableInClassList("farm-narrow", narrow);
            float lead = narrow ? 0 : Lead, slot = (w - lead) / GameRules.FarmPlotsPerTier;
            float plateW = Mathf.Min(PlateW, slot - 4);
            int middle = Middle * PlotScale, frame = 48 * PlotScale;
            for (int i = 0; i < plots.Count; i++)
            {
                var p = plots[i];
                foreach (var e in new[] { p.Sprite, p.Glow, p.Spark }) { e.style.width = frame; e.style.height = frame; }
                p.Glow.style.left = middle - frame / 2; // the glow is drawn centred in its frame
                p.X = Mathf.Round(lead + slot * (i + 0.5f)) - middle;
                p.Root.style.left = p.X;
                p.Plate.style.width = plateW;
                p.Plate.style.left = middle - plateW / 2f;
                p.Plate.EnableInClassList("farm-plate-bare", plateW < PlateIconFrom); // a tiny phone: words only
                if (p.Hand != null) p.Hand.style.left = narrow ? Mathf.Max(-4, p.X - BehindAt) : p.X - TargetAt * HandScale;
            }
            // Behind the plots on a phone, in front of them otherwise.
            if (narrow) player.PlaceBehind(plots[0].Root);
            else player.PlaceBehind(popups);
            if (!walking && !swinging)
            {
                // Rest left of the first plot you work yourself.
                playerX = targetX = narrow ? WorkX(FirstOwnPlotX()) : Mathf.Max(-TargetAt * YouScale * 0.5f, WorkX(FirstOwnPlotX()) - 48);
                Motion.Move(player, playerX, 0); // by translate (USS left 0): no layout pass
            }
        }

        /// <summary>Where you stand to work a plot: left of it, or on a phone behind it (never off the left edge).</summary>
        float WorkX(float plotX) { return narrow ? Mathf.Max(-20, plotX - BehindAt - 18) : plotX - TargetAt * YouScale; }

        float FirstOwnPlotX()
        {
            foreach (var p in plots) if (p.Open && p.Hand == null) return p.X;
            return 0;
        }

        Plot PlotOf(int index)
        {
            foreach (var p in plots) if (p.Index == index) return p;
            return null;
        }

        /// <summary>The crop's clip ("potato_patch_grow"); an empty plot shows its tier's untilled look (any crop of it).</summary>
        Clip CropClip(NodeDef crop, string clip, int plot)
        {
            if (crop == null)
                foreach (var n in skill.Nodes)
                    if (n.Plot && n.PlotTier == GameRules.FarmPlotTier(plot)) { crop = n; break; }
            return crop != null ? Clip.Load(crop.Id + "_" + clip) : null;
        }

        /// <summary>Look up the plot's untilled / grow / idle clips when its crop changes.</summary>
        void SyncClips(Plot p, NodeDef crop)
        {
            if (p.HasClips && p.ClipsFor == crop) return;
            p.HasClips = true;
            p.ClipsFor = crop;
            p.Untilled = CropClip(crop, "untilled", p.Index);
            p.Grow = CropClip(crop, "grow", p.Index);
            p.Idle = CropClip(crop, "idle", p.Index);
        }

        // ---------------- Events ----------------

        void OnCompleted(ActionCompletedInfo info)
        {
            if (game.IsSimulating || info.SkillId != skill.Id || Root.panel == null) return;
            if (!info.Farmhand && GameRules.FarmPlotTier(info.Plot) != ShownTier())
            {
                pinnedTier = GameRules.FarmPlotTier(info.Plot); // show the tier you're harvesting in
                SyncPlots();
            }
            var p = PlotOf(info.Plot);
            if (p == null) return;
            if (info.Farmhand && p.Hand != null)
            {
                p.Hand.Play(p.HandChop, 14f, false, p.HandDone);
                PlotHit(p, new Harvest(info));
                return;
            }
            walks.Enqueue(new Harvest(info)); // walk over, then swing (Tick)
        }

        void PlotHit(Plot p, Harvest h)
        {
            var hit = CropClip(game.Content.Node(skill.Id, h.NodeId), "hit", p.Index);
            if (hit != null)
            {
                p.Hitting = true;
                p.Sprite.Play(hit, 10f, false, p.HitDone);
            }
            if (!h.HasLoot) return;
            pops.Loot(h.Loot, p.X + 10 * PlotScale + (popups0++ % 3) * 14, 1.0f);
        }

        // ---------------- Plates ----------------

        /// <summary>The plate's look, change-only (the caller asks when its stamp moves).</summary>
        static void SetPlate(Plot p, string tone, Texture2D icon, string text)
        {
            if (p.PlateTone != tone)
            {
                if (p.PlateTone != null) p.Plate.RemoveFromClassList(p.PlateTone);
                p.Plate.AddToClassList(tone);
                p.PlateTone = tone;
            }
            Ui.Show(p.PlateIcon, icon != null);
            if (icon != null) Art.Set(p.PlateIcon, icon);
            Ui.SetText(p.PlateText, text);
        }

        /// <summary>What the plot needs now: the level or coins that open it, PLANT, the time left or HARVEST.</summary>
        void SyncPlate(Plot p, NodeDef crop, bool bare, bool ripe)
        {
            int i = p.Index;
            if (!p.Open)
            {
                int level = GameRules.FarmPlotLevels[i];
                bool reached = game.State.Level(skill.Id) >= level;
                if (!new Stamp().Add(reached).Add(narrow).Changed(ref p.PlateStamp)) return;
                Ui.Show(p.PlateFill, false);
                if (reached) SetPlate(p, "farm-plate-locked", Art.Item(ItemIds.Coins), Format.Compact(GameRules.FarmPlotCosts[i]));
                else SetPlate(p, "farm-plate-locked", Art.Load("Ui", "lock"), "Lv " + level);
                return;
            }
            bool growing = !bare && !ripe;
            long left = growing ? (long)Math.Ceiling(game.PlotSecondsLeft(i)) : 0;
            int percent = growing ? (int)(game.PlotProgress01(i) * 100) : 0;
            if (!new Stamp().Add(bare).Add(ripe).Add(crop).Add(p.CanPlant).Add(left).Add(percent).Add(narrow).Changed(ref p.PlateStamp)) return;
            Ui.Show(p.PlateFill, growing);
            if (growing) p.PlateFill.style.width = Length.Percent(percent);
            var icon = crop != null && crop.Outputs.Count > 0 ? Art.Item(crop.Outputs[0].ItemId) : null;
            if (bare && p.CanPlant) SetPlate(p, "farm-plate-plant", Art.Load("Ui", "icon_plant"), "PLANT");
            else if (bare) SetPlate(p, "farm-plate-locked", null, "NO SEED");
            else if (ripe) SetPlate(p, "farm-plate-ripe", icon, narrow || p.Hand != null ? "RIPE" : "HARVEST");
            else SetPlate(p, "farm-plate-growing", icon, Format.Duration(left));
        }

        // ---------------- Per frame ----------------

        public override void Refresh()
        {
            if (!Available) return;
            float dt = Time.unscaledDeltaTime;
            SyncPlots();
            if (sky != null) sky.Tick(dt);
            var tint = sky != null ? sky.Tint : Color.white;
            SceneKit.Tint(player, tint);
            glowClock = (glowClock + Mathf.Min(dt, 0.25f)) % 2f;
            int ripe = 0, empty = 0, plantable = 0, open = 0;
            double soonest = double.MaxValue;
            foreach (var p in plots)
            {
                SceneKit.Tint(p.Sprite, tint);
                if (!p.Open) { SyncPlate(p, null, false, false); continue; }
                open++;
                if (p.Hand != null) { p.Hand.Tick(dt); SceneKit.Tint(p.Hand, tint); }
                int i = p.Index;
                var crop = game.PlotCrop(i);
                SyncClips(p, crop);
                bool bare = game.PlotEmpty(i); // nothing growing
                // Seeds (bank), level, rank and quests (stats) decide what a click would plant.
                if (new Stamp().Add(bare).Add(crop).Add(game.State.Bank.Version).Add(game.StatVersion).Changed(ref p.PlantStamp))
                    p.CanPlant = bare && p.Hand == null && game.SuggestedCrop(i) != null;
                bool isRipe = !bare && game.PlotRipe(i), glows = isRipe && !p.Hitting;
                SyncPlate(p, crop, bare, isRipe);
                Ui.Show(p.Glow, glows);
                Ui.Show(p.Spark, glows);
                if (glows)
                {
                    SceneKit.Opacity(p.Glow, 0.8f + 0.2f * Mathf.Sin((glowClock + i * 0.4f) * Mathf.PI));
                    p.Spark.Tick(dt);
                }
                if (p.Hitting) p.Sprite.Tick(dt); // the harvest plays out; the counts below still see the plot
                if (bare)
                {
                    empty++;
                    if (p.CanPlant) plantable++;
                    if (!p.Hitting) p.Sprite.Show(p.Untilled, 0);
                    continue;
                }
                if (isRipe)
                {
                    if (p.Hand == null) ripe++;
                    if (p.Hitting) continue;
                    var idle = p.Idle;
                    if (p.Sprite.Current != idle) p.Sprite.Play(idle, 3f, true);
                    p.Sprite.Tick(dt);
                    continue;
                }
                if (p.Hand == null) soonest = Math.Min(soonest, game.PlotSecondsLeft(i));
                if (p.Hitting) continue;
                double g = game.PlotProgress01(i);
                p.Sprite.Show(p.Grow, g < 0.08 ? 0 : g < 0.5 ? 1 : 2);
            }
            TickPlayer(dt);
            long left = soonest == double.MaxValue ? -1 : (long)Math.Ceiling(soonest);
            if (new Stamp().Add(ripe).Add(left).Add(open).Add(empty).Add(plantable).Changed(ref captionStamp))
            {
                Ui.SetText(caption, open == 0 ? "No plots yet"
                    : ripe > 0 ? ripe + " ripe  ·  click to harvest"
                    : plantable > 0 ? plantable + " empty  ·  click a plot to plant it"
                    : left >= 0 ? "Next harvest in " + Format.Duration(left)
                    : empty == open ? "No seeds: monsters, pickpockets, bird nests and chores drop them"
                    : empty > 0 && left < 0 ? "Your farmhands are harvesting  ·  " + empty + " plot" + (empty == 1 ? "" : "s") + " need seeds"
                    : "Your farmhands are harvesting");
            }
        }

        /// <summary>Walk to the next harvested plot, swing, then the next one (or stand there).</summary>
        void TickPlayer(float dt)
        {
            player.Tick(dt);
            if (swinging) return;
            if (!walking)
            {
                if (walks.Count == 0) return;
                walkingTo = walks.Dequeue();
                var p0 = PlotOf(walkingTo.Plot);
                if (p0 == null) return;
                walking = true;
                targetX = WorkX(p0.X);
                player.Play(playerIdle, 6f, true); // a quick bob while walking
            }
            float step = WalkPxPerSecond * dt;
            playerX = Math.Abs(targetX - playerX) <= step ? targetX : playerX + Math.Sign(targetX - playerX) * step;
            Motion.Move(player, playerX, 0); // by translate (USS left 0): no layout pass
            if (playerX != targetX) return;
            var h = walkingTo;
            var p = PlotOf(h.Plot);
            swinging = true;
            if (swingDone == null)
                swingDone = () =>
                {
                    swinging = false;
                    walking = false;
                    player.Play(playerIdle, 2f, true);
                };
            player.Play(playerChop, 18f, false, swingDone);
            if (p != null) PlotHit(p, h);
        }
    }
}
