using System;
using System.Collections.Generic;
using Rovlem.Util;

namespace Rovlem
{
    public sealed class ActionCompletedInfo
    {
        public string SkillId;
        public string NodeId;
        public readonly List<ItemStack> Gained = new List<ItemStack>();
        public double Xp;
        public bool Doubled;
        public bool Preserved;
        /// <summary>True when the completion was triggered by a click (active play).</summary>
        public bool FromClick;
    }

    public sealed class CombatHitInfo
    {
        public bool ByPlayer;
        public bool Hit;
        public int Damage;
        public string MonsterId;
    }

    /// <summary>
    /// The runtime for one loaded profile: owns the current action, applies XP and loot, and
    /// raises events the Unity layer turns into visuals (tree shakes, hit splats, level-up popups).
    /// Time only moves through <see cref="Tick"/>, so offline progress is the same code path.
    /// </summary>
    public sealed class Game
    {
        public readonly GameContent Content;
        public readonly GameState State;
        public readonly IRng Rng;

        GameAction current;

        /// <summary>True while offline progress is being simulated; visuals should ignore events then.</summary>
        public bool IsSimulating { get; internal set; }

        public event Action<ActionCompletedInfo> ActionCompleted;
        /// <summary>(skillId, newLevel)</summary>
        public event Action<string, int> LevelUp;
        /// <summary>(skillId, nodeId, newMasteryLevel)</summary>
        public event Action<string, string, int> MasteryLevelUp;
        public event Action<CombatHitInfo> CombatHit;
        /// <summary>(monsterId)</summary>
        public event Action<string> MonsterKilled;
        /// <summary>Fires when an action starts or stops; argument is the stop reason or null.</summary>
        public event Action<string> ActionChanged;
        /// <summary>Fires on every click that hit the current action (for click feedback).</summary>
        public event Action ActiveClicked;

        public Game(GameContent content, GameState state, IRng rng = null)
        {
            Content = content;
            State = state;
            Rng = rng ?? new SystemRng();
            RestoreAction();
        }

        public GameAction CurrentAction { get { return current; } }
        public bool IsIdle { get { return current == null; } }

        // ---------------- Actions ----------------

        /// <summary>Null when it can start, else the reason it can't.</summary>
        public string CanStartSkill(string skillId, string nodeId)
        {
            var skill = Content.Skill(skillId);
            var node = skill == null ? null : skill.Node(nodeId);
            if (node == null) return "Unknown node " + skillId + "/" + nodeId;
            if (State.Level(skillId) < node.LevelRequired) return "Requires " + skill.Name + " level " + node.LevelRequired;
            if (!State.Bank.HasAll(node.Inputs)) return "Missing materials";
            return null;
        }

        public bool StartSkill(string skillId, string nodeId, out string reason)
        {
            reason = CanStartSkill(skillId, nodeId);
            if (reason != null) return false;
            var skill = Content.Skill(skillId);
            SetAction(new SkillAction(this, skill, skill.Node(nodeId), 0));
            return true;
        }

        public bool StartCombat(string monsterId, out string reason)
        {
            var m = Content.Monster(monsterId);
            reason = m == null ? "Unknown monster " + monsterId : null;
            if (reason != null) return false;
            SetAction(new CombatAction(this, m, GameRules.PlayerAttackSeconds, -1));
            return true;
        }

        public void StopAction() { StopAction(null); }

        internal void StopAction(string reason)
        {
            if (current == null) return;
            current = null;
            State.CurrentAction = null;
            if (ActionChanged != null) ActionChanged(reason);
        }

        void SetAction(GameAction action)
        {
            current = action;
            State.CurrentAction = action.Capture();
            if (ActionChanged != null) ActionChanged(null);
        }

        /// <summary>Advance the game by dt seconds. Safe with large dt (exact event ordering).</summary>
        public void Tick(double dt)
        {
            if (dt <= 0 || current == null) return;
            current.Tick(dt);
        }

        /// <summary>
        /// Active play: the player clicked the thing they're working on (tree, rock, monster).
        /// Returns false if there is nothing to click.
        /// </summary>
        public bool ActiveClick()
        {
            if (current == null) return false;
            if (ActiveClicked != null) ActiveClicked();
            current.ActiveClick();
            return true;
        }

        /// <summary>Copy the live action's timers into State before saving.</summary>
        public void SyncState()
        {
            State.CurrentAction = current == null ? null : current.Capture();
        }

        void RestoreAction()
        {
            var a = State.CurrentAction;
            if (a == null) return;
            if (a.Kind == ActionSave.KindSkill && CanStartSkill(a.SkillId, a.NodeId) == null)
            {
                var skill = Content.Skill(a.SkillId);
                current = new SkillAction(this, skill, skill.Node(a.NodeId), a.Timer);
            }
            else if (a.Kind == ActionSave.KindCombat && Content.Monster(a.MonsterId) != null)
            {
                current = new CombatAction(this, Content.Monster(a.MonsterId), a.Timer, a.MonsterHp);
            }
            else State.CurrentAction = null; // content changed or materials gone: go idle
        }

        // ---------------- Rewards (used by actions) ----------------

        public void AddXp(string skillId, double amount)
        {
            if (amount <= 0) return;
            var s = State.Skill(skillId);
            int before = s.Level;
            s.Xp += amount;
            int after = s.Level;
            if (after > before && LevelUp != null) LevelUp(skillId, after);
        }

        public void AddMasteryXp(string skillId, string nodeId, double amount)
        {
            if (amount <= 0) return;
            var s = State.Skill(skillId);
            int before = s.MasteryLevel(nodeId);
            s.MasteryXp[nodeId] = s.GetMasteryXp(nodeId) + amount;
            int after = s.MasteryLevel(nodeId);
            if (after > before && MasteryLevelUp != null) MasteryLevelUp(skillId, nodeId, after);
        }

        /// <summary>Roll a drop list into the bank. multiplier doubles counts on a mastery proc.</summary>
        public void RollDrops(IList<Drop> drops, int multiplier, List<ItemStack> gained)
        {
            for (int i = 0; i < drops.Count; i++)
            {
                var d = drops[i];
                if (d.Chance < 1 && Rng.NextDouble() >= d.Chance) continue;
                long n = (long)Rng.Range(d.Min, d.Max) * multiplier;
                if (n <= 0) continue;
                State.Bank.Add(d.ItemId, n);
                if (gained != null) gained.Add(new ItemStack(d.ItemId, n));
            }
        }

        /// <summary>Sell up to count of an item for its SellValue in coins. Returns coins gained.</summary>
        public long SellItem(string itemId, long count)
        {
            var item = Content.Item(itemId);
            if (item == null || item.Category == ItemCategory.Currency || count <= 0) return 0;
            count = Math.Min(count, State.Bank.Count(itemId));
            if (count <= 0 || !State.Bank.TryRemove(itemId, count)) return 0;
            long coins = count * item.SellValue;
            State.Bank.Add(ItemIds.Coins, coins);
            if (State.FoodItemId == itemId && !State.Bank.Has(itemId)) State.FoodItemId = null;
            return coins;
        }

        internal void RaiseCompleted(ActionCompletedInfo info) { if (ActionCompleted != null) ActionCompleted(info); }
        internal void RaiseHit(CombatHitInfo info) { if (CombatHit != null) CombatHit(info); }
        internal void RaiseKilled(string monsterId) { if (MonsterKilled != null) MonsterKilled(monsterId); }
    }
}
