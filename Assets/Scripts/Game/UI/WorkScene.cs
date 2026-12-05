using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Rovlem.Util;

namespace Rovlem.Unity.UI
{
    /// <summary>
    /// Animated scene at the top of a skill panel: the player works the active node in front of a
    /// tiled background. Woodcutting for now; a skill gets a scene when its nodes have
    /// "&lt;nodeId&gt;_idle" strips and "bg_&lt;skillId&gt;" exists (Tools/ArtGen/anim.py).
    ///
    /// Workers bought in the shop each get a lane (worker + own tree) beside the player's, drawn a
    /// little smaller and further back. Completions go round the lanes, so each worker lands every
    /// Nth action and winds up over N actions: the scene shows the same speed as the progress bar.
    /// Everyone's axe head shows the best tool bought ("player_chop_iron", see anim.py).
    ///
    /// Timing: the axe winds up with the action's progress and lands when the action completes, so it
    /// stays in sync with any action time, mastery speed-up or click. Every completion shakes the
    /// tree and pops the loot; every 5th log fells the tree, which regrows from a stump (cosmetic).
    /// </summary>
    public sealed class WorkScene : Panel
    {
        // Must match Tools/ArtGen/anim.py: 48px frames, tree offset so the axe meets the trunk.
        const int MainScale = 3, HelperScale = 2;
        const int BgWidthPx = 128 * MainScale;
        const int FellEvery = 5;
        const float ImpactSeconds = 0.10f, RecoverSeconds = 0.12f, StumpSeconds = 0.5f;
        static readonly string[] HelperLooks = { "worker2", "worker3" };

        enum TreeState { Idle, Chop, Fall, Stump, Grow }

        /// <summary>One worker and the tree they chop.</summary>
        sealed class Lane
        {
            public string Who;
            public int Scale;
            public VisualElement Root;
            public AnimSprite Worker;
            public AnimSprite Tree;
            public VisualElement Popups;
            public TreeState State;
            public float StateTime;
            public float SinceImpact = 99f;
            public int Logs;
            public Clip Chop, Idle;
        }

        readonly Game game;
        readonly SkillDef skill;
        readonly VisualElement stage;
        readonly Label caption;
        readonly List<Lane> lanes = new List<Lane>();

        NodeDef node;
        string material = "?";
        int hits, sessionLogs;

        /// <summary>True when this skill has scene art (the panel hides the scene otherwise).</summary>
        public readonly bool Available;

        public WorkScene(Game game, SkillDef skill) : base("work-scene")
        {
            this.game = game;
            this.skill = skill;
            var bg = Art.Load("Anim", "bg_" + skill.Id);
            Available = bg != null && Clip.Load("player_chop") != null && FirstNodeWithArt() != null;
            if (!Available) return;

            // Tiled background (enough tiles for wide screens; overflow is clipped).
            var tiles = Ui.Div("scene-bg");
            for (int i = 0; i < 6; i++)
            {
                var t = Ui.Div("scene-bg-tile");
                t.style.width = BgWidthPx;
                t.style.backgroundImage = new StyleBackground(bg);
                tiles.Add(t);
            }
            Root.Add(tiles);

            stage = Ui.Div("scene-stage");
            Root.Add(stage);
            caption = Ui.Text("", "scene-caption");
            Root.Add(caption);

            Root.RegisterCallback<ClickEvent>(e => Click());
            game.ActionCompleted += OnCompleted;
        }

        NodeDef FirstNodeWithArt()
        {
            foreach (var n in skill.Nodes) if (Clip.Load(n.Id + "_idle") != null) return n;
            return null;
        }

        NodeDef ActiveNode()
        {
            var sa = game.CurrentAction as SkillAction;
            return sa != null && sa.Skill == skill ? sa.Node : null;
        }

        // ---------------- Lanes ----------------

        void SyncLanes(SkillBoosts b)
        {
            string mat = b.Tool != null ? b.Tool.Material : null;
            if (lanes.Count == b.Workers && mat == material) return;
            material = mat;
            while (lanes.Count > b.Workers) { lanes[lanes.Count - 1].Root.RemoveFromHierarchy(); lanes.RemoveAt(lanes.Count - 1); }
            while (lanes.Count < b.Workers)
            {
                int i = lanes.Count;
                var lane = NewLane(i == 0 ? "player" : HelperLooks[(i - 1) % HelperLooks.Length], i == 0 ? MainScale : HelperScale);
                lanes.Add(lane);
                stage.Add(lane.Root);
                if (node != null) SetTree(lane, TreeState.Idle);
            }
            foreach (var l in lanes)
            {
                l.Chop = WorkerClip(l.Who, "chop");
                l.Idle = WorkerClip(l.Who, "idle");
            }
        }

        Lane NewLane(string who, int scale)
        {
            int frame = 48 * scale;
            var l = new Lane { Who = who, Scale = scale, Root = Ui.Div("scene-lane", who == "player" ? "lane-main" : "lane-helper") };
            l.Worker = new AnimSprite(frame, "scene-player");
            l.Tree = new AnimSprite(frame, "scene-tree");
            l.Tree.style.marginLeft = (48 - 26) * scale - frame; // anim.py TREE_OFFSET
            l.Popups = Ui.Div("scene-popups");
            l.Popups.pickingMode = PickingMode.Ignore;
            l.Root.Add(l.Worker);
            l.Root.Add(l.Tree);
            l.Root.Add(l.Popups);
            return l;
        }

        Clip WorkerClip(string who, string clip)
        {
            string name = who + "_" + clip;
            return (material != null ? Clip.Load(name + "_" + material) : null) ?? Clip.Load(name) ?? Clip.Load("player_" + clip);
        }

        // ---------------- Events ----------------

        void OnCompleted(ActionCompletedInfo info)
        {
            if (game.IsSimulating || info.SkillId != skill.Id || node == null || info.NodeId != node.Id || Root.panel == null || lanes.Count == 0) return;
            var lane = lanes[hits % lanes.Count];
            hits++;
            sessionLogs++;
            Land(lane, info.Gained.Count > 0 ? info.Gained[0] : (ItemStack?)null);
        }

        void Land(Lane lane, ItemStack? gained)
        {
            lane.SinceImpact = 0;
            lane.Logs++;
            if (gained.HasValue) Popup(lane, gained.Value);
            if (lane.State != TreeState.Idle && lane.State != TreeState.Chop) return;
            SetTree(lane, lane.Logs % FellEvery == 0 ? TreeState.Fall : TreeState.Chop);
        }

        void Click()
        {
            var active = ActiveNode();
            if (active == null)
            {
                // Clicking an idle scene starts chopping the tree shown.
                string reason;
                if (node != null) game.StartSkill(skill.Id, node.Id, out reason);
                return;
            }
            game.ActiveClick();
            // A click is a quick extra swing by the player: show the hit even if it didn't finish the action.
            var main = lanes[0];
            if (main.SinceImpact > ImpactSeconds + RecoverSeconds) main.SinceImpact = 0;
            if (main.State == TreeState.Idle) SetTree(main, TreeState.Chop);
        }

        void Popup(Lane lane, ItemStack gained)
        {
            var p = Ui.Div("scene-popup");
            p.Add(ItemIcon.Make(game.Content.Item(gained.ItemId), gained.ItemId, "icon-small"));
            p.Add(Ui.Text("+" + Format.Compact(gained.Count), "scene-popup-text"));
            p.style.left = (48 - 26) * lane.Scale + 20 + (lane.Logs % 3) * 14;
            lane.Popups.Add(p);
            UiRoot.After(0.02f, () => p.AddToClassList("scene-popup-rise"));
            UiRoot.After(1.0f, () => p.RemoveFromHierarchy());
        }

        // ---------------- Tree state machine ----------------

        void SetTree(Lane l, TreeState s)
        {
            l.State = s;
            l.StateTime = 0;
            switch (s)
            {
                case TreeState.Idle: l.Tree.Play(TreeClip("idle"), 3f, true); break;
                case TreeState.Chop: l.Tree.Play(TreeClip("chop"), 14f, false, () => SetTree(l, TreeState.Idle)); break;
                case TreeState.Fall: l.Tree.Play(TreeClip("fall"), 12f, false, () => SetTree(l, TreeState.Stump)); break;
                case TreeState.Stump: l.Tree.Play(TreeClip("stump"), 0f, false); break;
                case TreeState.Grow: l.Tree.Play(TreeClip("grow"), 8f, false, () => SetTree(l, TreeState.Idle)); break;
            }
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
            var active = ActiveNode();
            SyncLanes(game.Boosts(skill.Id));

            // Show the active tree, else keep the last one (or the first tree with art).
            var want = active != null && Clip.Load(active.Id + "_idle") != null ? active : (node ?? FirstNodeWithArt());
            if (want != node)
            {
                node = want;
                hits = sessionLogs = 0;
                foreach (var l in lanes) { l.Logs = 0; SetTree(l, TreeState.Idle); }
            }

            int n = lanes.Count;
            double total = hits + (active != null ? game.CurrentAction.Progress01 : 0);
            for (int i = 0; i < n; i++)
            {
                var l = lanes[i];
                l.StateTime += dt;
                if (l.State == TreeState.Stump && l.StateTime >= StumpSeconds) SetTree(l, TreeState.Grow);
                l.Tree.Tick(dt);
                l.SinceImpact += dt;
                if (active == null)
                {
                    if (l.Worker.Current != l.Idle) l.Worker.Play(l.Idle, 2f, true);
                    l.Worker.Tick(dt);
                    continue;
                }
                // Actions until this lane's next hit (lanes take turns), mapped to a wind-up over n actions.
                double until = ((i - hits) % n + n) % n + (1 - (total - hits));
                l.Worker.Show(l.Chop, Frame(l, 1 - until / n));
            }

            if (active == null) Ui.SetText(caption, "Click to chop the " + node.Name);
            else Ui.SetText(caption, node.Name + "  ·  " + sessionLogs + " this session" +
                (n > 1 ? "  ·  " + n + " workers" : "") + "  ·  click to swing faster");
        }

        /// <summary>Frames: 0 ready, 1-2 raise, 3 high, 4 swing, 5 impact, 6 recover (anim.py PLAYER_CHOP).</summary>
        static int Frame(Lane l, double progress)
        {
            if (l.SinceImpact < ImpactSeconds) return 5;
            if (l.SinceImpact < ImpactSeconds + RecoverSeconds) return 6;
            if (progress < 0.20) return 0;
            if (progress < 0.40) return 1;
            if (progress < 0.60) return 2;
            if (progress < 0.88) return 3;
            return 4;
        }
    }
}
