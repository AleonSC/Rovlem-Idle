using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The scene at the top of a plot skill's panel (Farming, <see cref="SkillDef.HasPlots"/>), shown in place of
    /// <see cref="WorkScene"/>: every open plot of the field (Game.PlotUnlocked) stands in a row over the tiled
    /// background (one tier of the field at a time: the one you last harvested in, else your best tier with an open
    /// plot), showing its crop's "&lt;crop&gt;_grow" frames (bare, sprouts, leafy) and swaying ripe ("_idle") once
    /// it's ready; an empty plot is "_untilled", with a green "+" when a click would plant it (Game.SuggestedCrop).
    ///
    /// Harvests are instant in Core (Game.Farm.cs); the walk is only shown. When you harvest a plot (click it here or
    /// its card), you walk over to it, swing the hoe, and the plot plays its "_hit" clip with the crop popping up. Several
    /// harvests at once (Harvest all) are walked in turn. Hired farmhands (the skill's workers) each stand at their own
    /// plot, from the far end inwards (Game.FarmhandAt), and swing whenever theirs ripens.
    /// </summary>
    public sealed class FarmScene : Panel
    {
        // Must match Tools/ArtGen/anim.py: 48px frames, the target TREE_OFFSET (22) px in from the worker's frame.
        const int Scale = 2, Frame48 = 48 * Scale, TargetAt = (48 - 26) * Scale;
        const float WalkPxPerSecond = 420f;

        sealed class Plot
        {
            public int Index; // in the field (Game.FarmPlots)
            public VisualElement Root;
            public AnimSprite Sprite;
            public VisualElement Badge; // green "+" over an empty plot you have the seed for (click to plant)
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
        readonly VisualElement stage, popups;
        readonly Label caption;
        readonly List<Plot> plots = new List<Plot>();
        readonly AnimSprite player;
        readonly Queue<Harvest> walks = new Queue<Harvest>();
        readonly List<VisualElement> tiles = new List<VisualElement>();
        readonly PopLayer pops;
        Clip playerIdle, playerChop;
        string material = "?";
        float playerX, targetX;
        bool swinging, walking;
        Harvest walkingTo;
        Action swingDone;
        long plotsStamp, captionStamp;
        int pinnedTier = -1; // the tier you last harvested in (-1: the best tier with an open plot)
        int popups0;

        /// <summary>True when the skill has plots and their art (the panel shows nothing otherwise).</summary>
        public readonly bool Available;

        public FarmScene(Game game, SkillDef skill) : base("work-scene", "farm-scene")
        {
            this.game = game;
            this.skill = skill;
            var bg = Art.Load("Anim", "bg_" + skill.Id);
            Available = skill.HasPlots && bg != null && skill.Verb != null && Clip.Load("player_" + skill.Verb) != null;
            if (!Available) return;

            Root.Add(SceneKit.BgStrip(tiles));
            SceneKit.SetTiles(tiles, bg);

            stage = Ui.Div("scene-stage");
            stage.RegisterCallback<GeometryChangedEvent>(e => PlacePlots());
            Root.Add(stage);
            player = Motion.Dynamic(new AnimSprite(Frame48, "scene-player", "farm-player"));
            popups = Ui.Div("scene-popups");
            popups.pickingMode = PickingMode.Ignore;
            pops = new PopLayer(popups, game);
            caption = Ui.Text("", "scene-caption");
            Root.Add(caption);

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
            plots.Clear();
            int first = tier * GameRules.FarmPlotsPerTier;
            for (int i = first; i < first + GameRules.FarmPlotsPerTier && i < game.PlotCount; i++)
            {
                if (!game.PlotUnlocked(i)) continue;
                var p = new Plot { Index = i };
                p.HitDone = () => p.Hitting = false;
                p.Root = Ui.Div("scene-lane", "farm-plot");
                p.Sprite = new AnimSprite(Frame48, "scene-tree");
                p.Root.Add(p.Sprite);
                p.Badge = Art.Sprite(Art.Load("Ui", "icon_plant"), 0, "+", "farm-plant-badge");
                p.Badge.pickingMode = PickingMode.Ignore;
                Ui.Show(p.Badge, false);
                p.Root.Add(p.Badge);
                int index = i;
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
                    p.Hand = new AnimSprite(Frame48, "scene-player", "farm-hand");
                    p.Hand.Play(p.HandIdle, 2f, true);
                    p.HandDone = () => p.Hand.Play(p.HandIdle, 2f, true);
                    p.Root.Insert(0, p.Hand);
                    p.Sprite.style.marginLeft = TargetAt - Frame48; // the plot stands where the hoe lands
                }
                plots.Add(p);
                stage.Add(p.Root);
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

        /// <summary>Plots spread evenly across the strip (overlapping evenly when they don't fit).</summary>
        void PlacePlots()
        {
            float w = stage.resolvedStyle.width;
            if (float.IsNaN(w) || w <= 0 || plots.Count == 0) return;
            int n = plots.Count;
            float spare = w - n * Frame48;
            bool fits = spare >= 0 || n == 1;
            float gap = fits ? spare / (n + 1) : spare / (n - 1);
            float x = fits ? gap : 0;
            foreach (var p in plots)
            {
                // A farmhand's lane starts with the farmhand: the plot is TargetAt in.
                float left = p.Hand != null ? x - TargetAt : x;
                p.Root.style.left = left;
                p.X = x;
                x += Frame48 + gap;
            }
            if (!walking && !swinging)
            {
                // Rest left of the first plot you work yourself (or at the left edge).
                playerX = targetX = Mathf.Max(-TargetAt * 0.5f, FirstOwnPlotX() - TargetAt - Frame48 * 0.5f);
                Motion.Move(player, playerX, 0); // by translate (USS left 0): no layout pass
            }
        }

        float FirstOwnPlotX()
        {
            foreach (var p in plots) if (p.Hand == null) return p.X;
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
            pops.Loot(h.Loot, p.X + 20 + (popups0++ % 3) * 14, 1.0f);
        }

        // ---------------- Per frame ----------------

        public override void Refresh()
        {
            if (!Available) return;
            float dt = Time.unscaledDeltaTime;
            SyncPlots();
            int ripe = 0, empty = 0, plantable = 0;
            double soonest = double.MaxValue;
            foreach (var p in plots)
            {
                if (p.Hand != null) p.Hand.Tick(dt);
                if (p.Hitting) { p.Sprite.Tick(dt); continue; }
                int i = p.Index;
                var crop = game.PlotCrop(i);
                SyncClips(p, crop);
                bool bare = game.PlotEmpty(i); // nothing growing
                // Seeds (bank), level, rank and quests (stats) decide what a click would plant.
                if (new Stamp().Add(bare).Add(crop).Add(game.State.Bank.Version).Add(game.StatVersion).Changed(ref p.PlantStamp))
                    p.CanPlant = bare && p.Hand == null && game.SuggestedCrop(i) != null;
                bool canPlant = p.CanPlant;
                Ui.Show(p.Badge, canPlant);
                if (bare)
                {
                    empty++;
                    if (canPlant) plantable++;
                    p.Sprite.Show(p.Untilled, 0);
                    continue;
                }
                if (game.PlotRipe(i))
                {
                    if (p.Hand == null) ripe++;
                    var idle = p.Idle;
                    if (p.Sprite.Current != idle) p.Sprite.Play(idle, 3f, true);
                    p.Sprite.Tick(dt);
                    continue;
                }
                if (p.Hand == null) soonest = Math.Min(soonest, game.PlotSecondsLeft(i));
                double g = game.PlotProgress01(i);
                p.Sprite.Show(p.Grow, g < 0.08 ? 0 : g < 0.5 ? 1 : 2);
            }
            TickPlayer(dt);
            long left = soonest == double.MaxValue ? -1 : (long)Math.Ceiling(soonest);
            if (new Stamp().Add(ripe).Add(left).Add(plots.Count).Add(empty).Add(plantable).Changed(ref captionStamp))
            {
                Ui.SetText(caption, plots.Count == 0 ? "No plots yet"
                    : ripe > 0 ? ripe + " ripe  ·  click to harvest"
                    : plantable > 0 ? plantable + " empty  ·  click a plot to plant it"
                    : left >= 0 ? "Next harvest in " + Format.Duration(left)
                    : empty == plots.Count ? "No seeds: monsters, pickpockets, bird nests and chores drop them"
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
                targetX = p0.X - TargetAt;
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
