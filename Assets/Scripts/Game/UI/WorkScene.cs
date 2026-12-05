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
    /// Timing: the axe winds up with the action's progress and lands when the action completes, so it
    /// stays in sync with any action time, mastery speed-up or click. Every completion shakes the
    /// tree and pops the loot; every 5th log fells the tree, which regrows from a stump (cosmetic).
    /// </summary>
    public sealed class WorkScene : Panel
    {
        // Must match Tools/ArtGen/anim.py: 48px frames shown at 3x, tree offset so the axe meets the trunk.
        const int Scale = 3;
        const int FramePx = 48 * Scale;
        const int TreeOffsetPx = (48 - 26) * Scale;
        const int BgWidthPx = 128 * Scale;
        const int FellEvery = 5;
        const float ImpactSeconds = 0.10f, RecoverSeconds = 0.12f, StumpSeconds = 0.5f;

        enum TreeState { Idle, Chop, Fall, Stump, Grow }

        readonly Game game;
        readonly SkillDef skill;
        readonly VisualElement stage;
        readonly VisualElement popups;
        readonly AnimSprite player;
        readonly AnimSprite tree;
        readonly Label caption;
        readonly Clip playerChop, playerIdle;

        NodeDef node;
        TreeState state;
        float stateTime, sinceImpact = 99f;
        int logs;

        /// <summary>True when this skill has scene art (the panel hides the scene otherwise).</summary>
        public readonly bool Available;

        public WorkScene(Game game, SkillDef skill) : base("work-scene")
        {
            this.game = game;
            this.skill = skill;
            playerChop = Clip.Load("player_chop");
            playerIdle = Clip.Load("player_idle");
            var bg = Art.Load("Anim", "bg_" + skill.Id);
            Available = bg != null && playerChop != null && FirstNodeWithArt() != null;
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
            player = new AnimSprite(FramePx, "scene-player");
            tree = new AnimSprite(FramePx, "scene-tree");
            tree.style.marginLeft = TreeOffsetPx - FramePx;
            stage.Add(player);
            stage.Add(tree);
            popups = Ui.Div("scene-popups");
            popups.pickingMode = PickingMode.Ignore;
            stage.Add(popups);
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

        // ---------------- Events ----------------

        void OnCompleted(ActionCompletedInfo info)
        {
            if (game.IsSimulating || info.SkillId != skill.Id || node == null || info.NodeId != node.Id || Root.panel == null) return;
            sinceImpact = 0;
            logs++;
            if (info.Gained.Count > 0) Popup(info.Gained[0]);
            if (logs % FellEvery == 0 && (state == TreeState.Idle || state == TreeState.Chop)) SetTree(TreeState.Fall);
            else if (state == TreeState.Idle || state == TreeState.Chop) SetTree(TreeState.Chop);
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
            // A click is a quick extra swing: show the hit even if it didn't finish the action.
            if (sinceImpact > ImpactSeconds + RecoverSeconds) sinceImpact = 0;
            if (state == TreeState.Idle) SetTree(TreeState.Chop);
        }

        void Popup(ItemStack gained)
        {
            var p = Ui.Div("scene-popup");
            p.Add(ItemIcon.Make(game.Content.Item(gained.ItemId), gained.ItemId, "icon-small"));
            p.Add(Ui.Text("+" + Format.Compact(gained.Count), "scene-popup-text"));
            p.style.left = TreeOffsetPx + 20 + (logs % 3) * 14;
            popups.Add(p);
            UiRoot.After(0.02f, () => p.AddToClassList("scene-popup-rise"));
            UiRoot.After(1.0f, () => p.RemoveFromHierarchy());
        }

        // ---------------- Tree state machine ----------------

        void SetTree(TreeState s)
        {
            state = s;
            stateTime = 0;
            switch (s)
            {
                case TreeState.Idle: tree.Play(TreeClip("idle"), 3f, true); break;
                case TreeState.Chop: tree.Play(TreeClip("chop"), 14f, false, () => SetTree(TreeState.Idle)); break;
                case TreeState.Fall: tree.Play(TreeClip("fall"), 12f, false, () => SetTree(TreeState.Stump)); break;
                case TreeState.Stump: tree.Play(TreeClip("stump"), 0f, false); break;
                case TreeState.Grow: tree.Play(TreeClip("grow"), 8f, false, () => SetTree(TreeState.Idle)); break;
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

            // Show the active tree, else keep the last one (or the first tree with art).
            var want = active != null && Clip.Load(active.Id + "_idle") != null ? active : (node ?? FirstNodeWithArt());
            if (want != node)
            {
                node = want;
                logs = 0;
                SetTree(TreeState.Idle);
            }

            stateTime += dt;
            if (state == TreeState.Stump && stateTime >= StumpSeconds) SetTree(TreeState.Grow);
            tree.Tick(dt);

            sinceImpact += dt;
            if (active == null)
            {
                if (player.Current != playerIdle) player.Play(playerIdle, 2f, true);
                player.Tick(dt);
                Ui.SetText(caption, "Click to chop the " + node.Name);
            }
            else
            {
                player.Show(playerChop, PlayerFrame(game.CurrentAction.Progress01));
                Ui.SetText(caption, node.Name + "  ·  " + logs + " this session  ·  click to swing faster");
            }
        }

        /// <summary>Frames: 0 ready, 1-2 raise, 3 high, 4 swing, 5 impact, 6 recover (anim.py PLAYER_CHOP).</summary>
        int PlayerFrame(double progress)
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
