using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Events;

namespace Rovlem.Unity
{
    /// <summary>
    /// Put on a tree, rock or fishing spot sprite (with a Collider2D). Clicking it starts that node,
    /// or, if it's already the current action, counts as an active-play click (speeds it up).
    /// Drives an optional Animator: bool "Working" while active, float "Progress" 0..1,
    /// trigger "Hit" on each click and "Complete" when an action finishes (e.g. tree falls).
    /// Missing parameters are skipped, so the art can be added later without code changes.
    /// </summary>
    [RequireComponent(typeof(Collider2D))]
    public sealed class NodeView : MonoBehaviour
    {
        [Header("Node")]
        public string skillId = "woodcutting";
        public string nodeId = "tree_normal";

        [Header("Animation (optional)")]
        public Animator animator;
        public string workingBool = "Working";
        public string progressFloat = "Progress";
        public string hitTrigger = "Hit";
        public string completeTrigger = "Complete";

        [Header("Hooks for sounds/particles")]
        public UnityEvent onClicked = new UnityEvent();
        public UnityEvent onCompleted = new UnityEvent();

        Game boundGame;
        readonly HashSet<string> animParams = new HashSet<string>();

        void Start()
        {
            if (animator != null)
                foreach (var p in animator.parameters) animParams.Add(p.name);
        }

        void Update()
        {
            var game = GameRunner.Instance != null ? GameRunner.Instance.Game : null;
            if (game != boundGame) Bind(game);

            bool working = IsCurrent(game);
            if (animator == null) return;
            SetBool(workingBool, working);
            if (working) SetFloat(progressFloat, (float)game.CurrentAction.Progress01);
        }

        void OnDisable() { Bind(null); }

        void OnMouseDown()
        {
            var game = boundGame;
            if (game == null) return;
            if (IsCurrent(game))
            {
                game.ActiveClick();
                SetTrigger(hitTrigger);
                onClicked.Invoke();
                return;
            }
            string reason;
            if (!game.StartSkill(skillId, nodeId, out reason)) Debug.Log("[Node] " + reason);
        }

        bool IsCurrent(Game game)
        {
            var action = game != null ? game.CurrentAction as SkillAction : null;
            return action != null && action.Skill.Id == skillId && action.Node.Id == nodeId;
        }

        void Bind(Game game)
        {
            if (boundGame != null) boundGame.ActionCompleted -= OnActionCompleted;
            boundGame = game;
            if (boundGame != null) boundGame.ActionCompleted += OnActionCompleted;
        }

        void OnActionCompleted(ActionCompletedInfo info)
        {
            if (boundGame.IsSimulating || info.SkillId != skillId || info.NodeId != nodeId) return;
            SetTrigger(completeTrigger);
            onCompleted.Invoke();
        }

        void SetBool(string p, bool v) { if (animator != null && animParams.Contains(p)) animator.SetBool(p, v); }
        void SetFloat(string p, float v) { if (animator != null && animParams.Contains(p)) animator.SetFloat(p, v); }
        void SetTrigger(string p) { if (animator != null && animParams.Contains(p)) animator.SetTrigger(p); }
    }
}
