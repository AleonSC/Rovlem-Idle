using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Rovlem.Util;

namespace Rovlem.Unity.UI
{
    /// <summary>
    /// The scene at the top of a plot skill's panel (Farming, <see cref="SkillDef.HasPlots"/>), shown in place of
    /// <see cref="WorkScene"/>: every open plot stands in a row over the tiled background, growing through its
    /// "&lt;plot&gt;_grow" frames (bare, sprouts, leafy) and swaying ripe ("_idle") once it's ready.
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
        static readonly string[] HelperLooks = { "worker2", "worker3", "worker4", "worker5" };

        sealed class Plot
        {
            public NodeDef Node;
            public VisualElement Root;
            public AnimSprite Sprite;
            public Clip Grow, Idle, Hit, Untilled; // Untilled: nothing planted
            public VisualElement Badge; // green "+" over an empty plot you have the seed for (click to plant)
            public bool Hitting;
            public float X;
            public AnimSprite Hand; // the farmhand working this plot, if any
            public Clip HandIdle, HandChop;
        }

        readonly Game game;
        readonly SkillDef skill;
        readonly VisualElement stage, popups;
        readonly Label caption;
        readonly List<Plot> plots = new List<Plot>();
        readonly AnimSprite player;
        readonly Queue<ActionCompletedInfo> walks = new Queue<ActionCompletedInfo>();
        Clip playerIdle, playerChop;
        string material = "?";
        float playerX, targetX;
        bool swinging;
        ActionCompletedInfo walkingTo;
        long plotsStamp, captionStamp;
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

            var tiles = Ui.Div("scene-bg");
            for (int i = 0; i < 6; i++)
            {
                var t = Ui.Div("scene-bg-tile");
                t.style.backgroundImage = new StyleBackground(bg);
                tiles.Add(t);
            }
            Root.Add(tiles);

            stage = Ui.Div("scene-stage");
            stage.RegisterCallback<GeometryChangedEvent>(e => PlacePlots());
            Root.Add(stage);
            player = new AnimSprite(Frame48, "scene-player", "farm-player");
            popups = Ui.Div("scene-popups");
            popups.pickingMode = PickingMode.Ignore;
            caption = Ui.Text("", "scene-caption");
            Root.Add(caption);

            // A click on the field (not on a plot) harvests everything ripe.
            Root.RegisterCallback<ClickEvent>(e => { game.HarvestAll(skill.Id); game.PlantAll(skill.Id); });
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
            var open = game.OpenPlots(skill.Id);
            var b = game.Boosts(skill.Id);
            string mat = b.Tool != null ? b.Tool.Material : null;
            var stamp = new Stamp().Add(open.Count).Add(b.Hired).Add(mat ?? "");
            if (!stamp.Changed(ref plotsStamp)) return;
            material = mat;
            playerIdle = WorkerClip("player", skill.Verb + "_idle");
            playerChop = WorkerClip("player", skill.Verb);
            stage.Clear();
            plots.Clear();
            foreach (var n in open)
            {
                var p = new Plot { Node = n, Grow = Clip.Load(n.Id + "_grow"), Idle = Clip.Load(n.Id + "_idle"), Hit = Clip.Load(n.Id + "_hit"), Untilled = Clip.Load(n.Id + "_untilled") };
                p.Root = Ui.Div("scene-lane", "farm-plot");
                p.Sprite = new AnimSprite(Frame48, "scene-tree");
                p.Root.Add(p.Sprite);
                p.Badge = Art.Sprite(Art.Load("Ui", "icon_plant"), 0, "+", "farm-plant-badge");
                p.Badge.pickingMode = PickingMode.Ignore;
                Ui.Show(p.Badge, false);
                p.Root.Add(p.Badge);
                var node = n;
                HoverCard.Attach(p.Root, () => new HoverRef(WikiKind.Node, node.Id));
                p.Root.RegisterCallback<ClickEvent>(e =>
                {
                    e.StopPropagation(); // not the field's Harvest all
                    string why;
                    bool ok = game.PlotNeedsSeed(node) ? game.Plant(skill.Id, node.Id, out why) : game.Harvest(skill.Id, node.Id, out why);
                    if (!ok) Ui.Pulse(p.Root, "chop", 0.09f);
                });
                int hand = game.FarmhandAt(n);
                if (hand >= 0)
                {
                    string who = HelperLooks[hand % HelperLooks.Length];
                    p.HandIdle = WorkerClip(who, skill.Verb + "_idle");
                    p.HandChop = WorkerClip(who, skill.Verb);
                    p.Hand = new AnimSprite(Frame48, "scene-player", "farm-hand");
                    p.Hand.Play(p.HandIdle, 2f, true);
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

        Clip WorkerClip(string who, string clip)
        {
            string name = who + "_" + clip;
            return (material != null ? Clip.Load(name + "_" + material) : null) ?? Clip.Load(name) ?? Clip.Load("player_" + clip);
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
            if (walkingTo == null && !swinging)
            {
                // Rest left of the first plot you work yourself (or at the left edge).
                playerX = targetX = Mathf.Max(-TargetAt * 0.5f, FirstOwnPlotX() - TargetAt - Frame48 * 0.5f);
                player.style.left = playerX;
            }
        }

        float FirstOwnPlotX()
        {
            foreach (var p in plots) if (p.Hand == null) return p.X;
            return 0;
        }

        Plot PlotOf(string nodeId)
        {
            foreach (var p in plots) if (p.Node.Id == nodeId) return p;
            return null;
        }

        // ---------------- Events ----------------

        void OnCompleted(ActionCompletedInfo info)
        {
            if (game.IsSimulating || info.SkillId != skill.Id || Root.panel == null) return;
            var p = PlotOf(info.NodeId);
            if (p == null) return;
            if (info.Farmhand && p.Hand != null)
            {
                p.Hand.Play(p.HandChop, 14f, false, () => p.Hand.Play(p.HandIdle, 2f, true));
                PlotHit(p, info);
                return;
            }
            walks.Enqueue(info); // walk over, then swing (Tick)
        }

        void PlotHit(Plot p, ActionCompletedInfo info)
        {
            if (p.Hit != null)
            {
                p.Hitting = true;
                p.Sprite.Play(p.Hit, 10f, false, () => p.Hitting = false);
            }
            if (info.Gained.Count == 0) return;
            var gained = info.Gained[0];
            var pop = Ui.Div("scene-popup");
            pop.Add(ItemIcon.Plain(game.Content.Item(gained.ItemId), gained.ItemId, "icon-small"));
            pop.Add(Ui.Text("+" + Format.Compact(gained.Count), "scene-popup-text"));
            pop.style.left = p.X + 20 + (popups0++ % 3) * 14;
            Ui.FloatUp(popups, pop, "scene-popup-rise", 1.0f);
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
                bool bare = game.PlotNeedsSeed(p.Node); // nothing planted
                bool canPlant = bare && p.Hand == null && game.State.Bank.Has(p.Node.Seed);
                Ui.Show(p.Badge, canPlant);
                if (bare)
                {
                    empty++;
                    if (canPlant) plantable++;
                    p.Sprite.Show(p.Untilled ?? p.Grow, 0);
                    continue;
                }
                if (game.PlotRipe(p.Node))
                {
                    if (p.Hand == null) ripe++;
                    if (p.Sprite.Current != p.Idle) p.Sprite.Play(p.Idle, 3f, true);
                    p.Sprite.Tick(dt);
                    continue;
                }
                if (p.Hand == null) soonest = Math.Min(soonest, game.PlotSecondsLeft(p.Node));
                double g = game.PlotProgress01(p.Node);
                p.Sprite.Show(p.Grow, g < 0.08 ? 0 : g < 0.5 ? 1 : 2);
            }
            TickPlayer(dt);
            long left = soonest == double.MaxValue ? -1 : (long)Math.Ceiling(soonest);
            if (new Stamp().Add(ripe).Add(left).Add(plots.Count).Add(empty).Add(plantable).Changed(ref captionStamp))
            {
                Ui.SetText(caption, plots.Count == 0 ? "No plots yet"
                    : ripe > 0 ? ripe + " ripe  ·  click to harvest" + (plantable > 0 ? " and plant" : "")
                    : plantable > 0 ? plantable + " empty  ·  click to plant"
                    : left >= 0 ? "Next harvest in " + Format.Duration(left)
                    : empty == plots.Count ? "No seeds: monsters, pickpockets and bird nests drop them"
                    : empty > 0 && left < 0 ? "Your farmhands are harvesting  ·  " + empty + " plot" + (empty == 1 ? "" : "s") + " need seeds"
                    : "Your farmhands are harvesting");
            }
        }

        /// <summary>Walk to the next harvested plot, swing, then the next one (or stand there).</summary>
        void TickPlayer(float dt)
        {
            player.Tick(dt);
            if (swinging) return;
            if (walkingTo == null)
            {
                if (walks.Count == 0) return;
                walkingTo = walks.Dequeue();
                var p0 = PlotOf(walkingTo.NodeId);
                if (p0 == null) { walkingTo = null; return; }
                targetX = p0.X - TargetAt;
                player.Play(playerIdle, 6f, true); // a quick bob while walking
            }
            float step = WalkPxPerSecond * dt;
            playerX = Math.Abs(targetX - playerX) <= step ? targetX : playerX + Math.Sign(targetX - playerX) * step;
            player.style.left = playerX;
            if (playerX != targetX) return;
            var info = walkingTo;
            var p = PlotOf(info.NodeId);
            swinging = true;
            player.Play(playerChop, 18f, false, () =>
            {
                swinging = false;
                walkingTo = null;
                player.Play(playerIdle, 2f, true);
            });
            if (p != null) PlotHit(p, info);
        }
    }
}
