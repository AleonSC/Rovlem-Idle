using System;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Save;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The title screen's scene: what the selected adventurer was doing, as the skill panel's <see cref="WorkScene"/> shows
    /// it (backdrop, verb, tool and pace), large and without a crew. Skills drawn as strips (Woodcutting, Fishing, farming
    /// chores: a node with a "farmstrip_&lt;node&gt;" land) get their living place in the hour's light
    /// (<see cref="FarmStripSky"/>), the tall tree that takes a notch a cut and falls on the 5th, the line and float, the
    /// creel that fills and what flies off; the others their still backdrop and a target that shakes.
    /// <see cref="ProfileScreen"/> owns it; <see cref="MenuFx"/> moves the layers. Display only.
    /// </summary>
    public sealed class MenuScene
    {
        // Frames are 48 px (Tools/ArtGen/anim.py); the node is drawn 26 px into the worker's frame, as in WorkScene.
        const int Frame = 48, NodeOffset = 26;
        /// <summary>The swing takes the node's base action time, kept between these so it neither blurs nor drags.</summary>
        const float MinSwing = 1.2f, MaxSwing = 4f;

        /// <summary>A backdrop: a still picture, or a strip's living place (made the first time one shows).</summary>
        sealed class Layer
        {
            public VisualElement Root, Host;
            public FarmStripSky Strip;
            public bool Living;
        }

        /// <summary>The backdrops: one shows, the other holds the previous adventurer's while it fades out.</summary>
        public readonly VisualElement[] Layers = new VisualElement[2];
        /// <summary>The worker and what they work, in whole-pixel scale.</summary>
        public readonly VisualElement Figure;

        readonly Layer[] layers = new Layer[2];
        int front;
        readonly AnimSprite worker, target, creel, burst;

        // The swing loop, posed as in WorkScene (WorkScene.Pose): wind up over the action time, land, the node reacts, again.
        Clip swing, nodeIdle, nodeHit, nodeWork;
        float cycle = 2f, progress, sinceImpact = 99f;
        // Strips only: the tree by cuts taken (else null), the creel by catches (else null), what flies off (else null).
        Clip tall, creelClip, burstClip;
        string nodeId;
        bool strip, felling;
        int landed;
        float stumpLeft;
        // The worker is drawn over the node for verbs whose tool lands on top of it (WorkScene.WorkerInFront), and in strips.
        bool workerInFront;
        int scale;
        Color tintShown = Color.white;
        // The worker clip's frame size and where the node stands in from its left (units): a Captain's ship is bigger,
        // its bow spray at the right end, as in WorkScene's lanes.
        int units = Frame, targetAt = Frame - NodeOffset;

        public MenuScene()
        {
            for (int i = 0; i < 2; i++)
            {
                var l = layers[i] = new Layer { Root = Ui.Div("menu-scene"), Host = Ui.Div("scene-daynight") };
                l.Root.pickingMode = PickingMode.Ignore;
                l.Host.pickingMode = PickingMode.Ignore;
                l.Root.Add(l.Host);
                Layers[i] = l.Root;
            }
            Figure = Ui.Div("hero-figure");
            Figure.Add(target = new AnimSprite(Frame, "hero-part"));
            Figure.Add(worker = new AnimSprite(Frame, "hero-part"));
            Figure.Add(creel = new AnimSprite(Frame, "hero-part"));
            Figure.Add(burst = new AnimSprite(Frame, "hero-part"));
        }

        /// <summary>Whether an activity's scene is up.</summary>
        public bool Showing { get { return swing != null; } }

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
        /// or no art.</summary>
        public bool Set(GameContent content, ProfileSummary p)
        {
            swing = nodeIdle = nodeHit = nodeWork = tall = creelClip = burstClip = null;
            workerInFront = strip = false;
            Texture2D bg = null;
            string land = null;
            var skill = p != null ? content.Skill(p.ActivitySkillId) : null;
            var node = p != null ? content.Node(p.ActivitySkillId, p.ActivityNodeId) : null;
            if (skill != null && node != null && skill.Verb != null)
            {
                nodeId = node.Id;
                land = WorkScene.LandId(node);
                strip = FarmStripSky.HasLand(land) && StripFor(layers[front]) != null;
                bg = Art.Load("Anim", "bg_" + node.Id);
                if (bg == null) bg = Art.Load("Anim", "bg_" + skill.Id); // not ??: Unity's null check
                var cares = WorkScene.CareVerbs;
                string care = p.ActivityCare >= 0 && p.ActivityCare < cares.Length ? cares[p.ActivityCare] : null;
                string verb = WorkScene.VerbFor(skill.Verb, node, care);
                if (strip) verb = WorkScene.StripVerb(verb, node);
                string ship = WorkScene.ShipClipFor(node, "_ship", p.ActivityCrew - 1);
                swing = ship != null ? Clip.Load(ship) : SceneKit.WorkerClip("player", verb, p.ActivityTool);
                nodeIdle = Clip.Load(node.Id + "_idle");
                nodeHit = Clip.Load(node.Id + "_hit") ?? nodeIdle;
                nodeWork = Clip.Load(node.Id + "_work"); // what's worked moves with the hands (a chore, a fishing line)
                if (strip)
                {
                    tall = Clip.Load(node.Id + "_tall");
                    creelClip = Clip.Load(node.Id + "_creel");
                    // Every cast here lands a fish; other finds (a seed in the sieve) are the odd ones out.
                    burstClip = (creelClip != null ? Clip.Load(node.Id + "_find") : null) ?? Clip.Load(node.Id + "_burst");
                }
                workerInFront = ship == null && (strip || nodeWork != null || WorkScene.WorkerInFront.Contains(verb));
                cycle = Math.Max(MinSwing, Math.Min(MaxSwing, (float)node.ActionSeconds));
            }
            bool ok = (strip || bg != null) && swing != null && nodeIdle != null;
            if (!ok) { swing = nodeIdle = nodeHit = nodeWork = tall = creelClip = burstClip = null; strip = false; }
            var l = layers[front];
            l.Living = strip;
            Ui.Show(l.Host, strip);
            l.Root.style.backgroundImage = ok && !strip ? new StyleBackground(bg) : new StyleBackground(StyleKeyword.None);
            if (strip) l.Strip.ShowLand(land);
            if (!ok)
            {
                units = Frame;
                targetAt = Frame - NodeOffset;
                scale = 0;
                Size(); // for StandingSize
                return false;
            }

            units = swing.Size;
            targetAt = units > Frame ? units - Frame : Frame - NodeOffset;
            progress = 0f;
            sinceImpact = 99f;
            landed = 0;
            felling = false;
            stumpLeft = 0f;
            burst.Drop();
            Ui.Show(burst, false);
            Ui.Show(creel, creelClip != null);
            FillCreel();
            if (workerInFront) target.PlaceBehind(worker); else worker.PlaceBehind(target);
            TargetRests();
            worker.Show(swing, 0);
            Tint(strip ? l.Strip.Tint : Color.white);
            scale = 0; // sized again for this clip
            Size();
            return true;
        }

        static FarmStripSky StripFor(Layer l)
        {
            return l.Strip ?? (l.Strip = FarmStripSky.For(l.Host));
        }

        /// <param name="fading">The previous scene is still on its way out: keep it moving.</param>
        public void Tick(float dt, bool fading)
        {
            var old = layers[1 - front];
            if (fading && old.Living) old.Strip.Tick(dt);
            if (swing == null) return;
            if (strip)
            {
                layers[front].Strip.Tick(dt);
                Tint(layers[front].Strip.Tint);
            }
            target.Tick(dt);
            burst.Tick(dt);
            if (stumpLeft > 0f && (stumpLeft -= dt) <= 0f)
                target.Play(Clip.Load(nodeId + "_grow"), WorkScene.TallGrowFps, false, () => { felling = false; TargetRests(); });

            sinceImpact += dt;
            progress += dt / cycle;
            if (progress >= 1f)
            {
                progress = 0f;
                sinceImpact = 0f;
                Land();
            }
            worker.Show(swing, Math.Min(swing.Count - 1, WorkScene.Pose(swing, sinceImpact, progress)));
            // Outside the strips what's worked shakes first, then follows the hands again.
            if (nodeWork != null && (strip || sinceImpact * WorkScene.TargetHitFps >= nodeHit.Count))
                target.Show(nodeWork, WorkScene.Pose(nodeWork, sinceImpact, progress));
        }

        /// <summary>The tool lands: what's worked reacts, and in a strip bits fly off.</summary>
        void Land()
        {
            landed++;
            if (burstClip != null)
            {
                Ui.Show(burst, true);
                burst.Play(burstClip, WorkScene.TargetHitFps, false, () => { Ui.Show(burst, false); FillCreel(); });
            }
            if (strip && nodeWork != null || felling) return;
            if (tall == null) target.Play(nodeHit, WorkScene.TargetHitFps, false, TargetRests);
            else if (landed % WorkScene.FellEvery != 0)
                target.Play(Clip.Load(nodeId + "_shake" + landed % WorkScene.FellEvery), WorkScene.TargetHitFps, false, TargetRests);
            else
            {
                felling = true;
                target.Play(Clip.Load(nodeId + "_fell"), WorkScene.FellFps, false, () =>
                {
                    target.Show(Clip.Load(nodeId + "_stump"), 0);
                    stumpLeft = WorkScene.StumpSeconds;
                });
            }
        }

        void TargetRests()
        {
            if (tall != null) target.Show(tall, landed % WorkScene.FellEvery);
            else if (strip && nodeWork != null) target.Show(nodeWork, 0);
            else target.Play(nodeIdle, WorkScene.TargetIdleFps, true);
        }

        void FillCreel()
        {
            if (creelClip != null) creel.Show(creelClip, WorkScene.CreelFrame(creelClip, landed));
        }

        void Tint(Color c)
        {
            if (c == tintShown) return;
            tintShown = c;
            foreach (var e in Figure.Children()) e.style.unityBackgroundImageTintColor = c;
        }

        /// <summary>Sizes the worker and node in whole-pixel scale, as large as the stage around them allows (a tall tree's
        /// crown may reach past it, as in the strip).</summary>
        public void Size()
        {
            if (Figure.parent == null) return;
            var r = Figure.parent.contentRect;
            if (float.IsNaN(r.width) || r.width <= 0) return;
            int wide = Math.Max(units, targetAt + Frame);
            int s = Math.Max(1, Math.Min((int)(r.height / units), (int)(r.width / wide)));
            if (s == scale) return;
            scale = s;
            Figure.style.width = wide * s;
            Figure.style.height = units * s;
            Put(worker, units, 0);
            if (tall != null) Put(target, tall.Size, WorkScene.TrunkAt - WorkScene.TallTrunk);
            else Put(target, Frame, targetAt);
            Put(creel, Frame, targetAt);
            Put(burst, Frame, targetAt);
        }

        /// <summary>A sprite of this frame size, this far into the figure (units); its feet on the ground (profile.uss).</summary>
        void Put(VisualElement e, int size, int at)
        {
            e.style.width = size * scale;
            e.style.height = size * scale;
            e.style.left = at * scale;
        }

        /// <summary>The standing sprite's size beside this scale: 32 px art as tall as a 48 px worker, in whole pixels.</summary>
        public int StandingSize { get { return 32 * Math.Max(1, Frame * scale / 32); } }
    }
}
