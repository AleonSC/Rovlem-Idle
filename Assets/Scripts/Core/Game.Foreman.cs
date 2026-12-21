using System;
using System.Collections.Generic;

namespace Lemrov
{
    /// <summary>
    /// Foremen: bought once per gathering skill (the "_foreman" upgrade), they keep that skill's crew gathering on one
    /// node while you train something else (or nothing), at GameRules.ForemanRate of your speed there. No XP, proficiency or
    /// pets: only items. Time moves through Tick, so it works offline too. While you train the skill yourself the
    /// foreman rests (you're already working the crew).
    /// </summary>
    public sealed partial class Game
    {
        /// <summary>A foreman gathered once (Gained holds the items; no XP). Not raised through ActionCompleted.</summary>
        public event Action<ActionCompletedInfo> ForemanCompleted;

        /// <summary>Nodes a foreman can work: gathering ones that take nothing and can't catch you.</summary>
        public static bool ForemanCanWork(NodeDef node)
        {
            return node != null && node.Inputs.Count == 0 && node.Theft == null && !node.Plot && !node.Animal; // plots have farmhands, animals live in pens
        }

        /// <summary>Skills that sell a foreman: gathering skills with a node a foreman can work.</summary>
        public static bool ForemanSkill(SkillDef skill)
        {
            // Farming: a farm owner's hands work the plots (farmhands), not someone else's field. Husbandry: a rancher's
            // stablehands work the barn the same way.
            if (skill == null || skill.Kind != SkillKind.Gathering || skill.HasPlots || skill.HasPens) return false;
            foreach (var n in skill.Nodes) if (ForemanCanWork(n)) return true;
            return false;
        }

        public UpgradeDef ForemanUpgrade(string skillId)
        {
            foreach (var u in Content.UpgradesForSkill(skillId)) if (u.Kind == UpgradeKind.Foreman) return u;
            return null;
        }

        public bool HasForeman(string skillId)
        {
            var u = ForemanUpgrade(skillId);
            return u != null && State.UpgradeLevel(u.Id) > 0;
        }

        /// <summary>The node the skill's foreman was given (whether or not they can work it now), or null.</summary>
        public NodeDef ForemanNode(string skillId)
        {
            ForemanState f;
            var skill = Content.Skill(skillId);
            if (skill == null || !State.Foremen.TryGetValue(skillId, out f)) return null;
            return skill.Node(f.NodeId);
        }

        /// <summary>Null if the skill's foreman can be sent to the node, else why not.</summary>
        public string CanAssignForeman(string skillId, string nodeId)
        {
            var skill = Content.Skill(skillId);
            var node = skill == null ? null : skill.Node(nodeId);
            if (node == null) return "Unknown node";
            if (!HasForeman(skillId)) return "Hire a " + skill.ForemanWord + " first";
            if (!ForemanCanWork(node)) return "A " + skill.ForemanWord + " can't work this";
            return Ranks.NodeLock(Content, State, node);
        }

        /// <summary>Send the skill's foreman to a node (a new node starts a fresh trip). nodeId null sends them home.</summary>
        public bool AssignForeman(string skillId, string nodeId, out string reason)
        {
            if (nodeId == null)
            {
                reason = null;
                State.Foremen.Remove(skillId);
                InvalidateStats();
                return true;
            }
            reason = CanAssignForeman(skillId, nodeId);
            if (reason != null) return false;
            ForemanState f;
            if (!State.Foremen.TryGetValue(skillId, out f) || f.NodeId != nodeId)
            {
                State.Foremen[skillId] = new ForemanState { NodeId = nodeId };
                InvalidateStats();
            }
            return true;
        }

        /// <summary>The node the foreman works whenever you're not training the skill, or null (none, none bought, level).</summary>
        NodeDef ForemanJob(string skillId)
        {
            if (!HasForeman(skillId)) return null;
            var node = ForemanNode(skillId);
            return ForemanCanWork(node) && Ranks.NodeOpen(Content, State, node) ? node : null;
        }

        /// <summary>The skill being trained right now, or null (idle, combat).</summary>
        string TrainingSkill()
        {
            var sa = current as SkillAction;
            return sa == null ? null : sa.Skill.Id;
        }

        /// <summary>True while the skill's foreman is gathering (they rest while you train the skill yourself).</summary>
        public bool ForemanWorking(string skillId)
        {
            return ForemanJob(skillId) != null && TrainingSkill() != skillId;
        }

        /// <summary>True if any foreman is gathering now (offline catch-up runs even while you're idle then).</summary>
        public bool AnyForemanWorking
        {
            get
            {
                foreach (var kv in State.Foremen) if (ForemanWorking(kv.Key)) return true;
                return false;
            }
        }

        /// <summary>Seconds per trip for the foreman on a node: your time there divided by GameRules.ForemanRate, without
        /// the wells' and skilling potion's speed (a trip drinks from neither, so they don't help it).</summary>
        public double ForemanSeconds(NodeDef node)
        {
            double unboost = (1 + Wells.SpeedBonus(Content, State, node)) * (1 + Potions.SkillBonus(Content, State, node.SkillId, PotionEffect.Speed));
            return ActionSeconds(node) * unboost / GameRules.ForemanRate;
        }

        /// <summary>How far the foreman is into the current trip (0-1); 0 while not working. Drives the work scene.</summary>
        public double ForemanProgress01(string skillId)
        {
            if (!ForemanWorking(skillId)) return 0;
            double trip = ForemanSeconds(ForemanNode(skillId));
            ForemanState f;
            return trip <= 0 || !State.Foremen.TryGetValue(skillId, out f) ? 0 : Math.Min(1, f.Timer / trip);
        }

        /// <summary>"Gathering at Oak Tree", "Resting while you train Woodcutting", ... for the shop and wiki.</summary>
        public string ForemanStatus(string skillId)
        {
            var skill = Content.Skill(skillId);
            if (!HasForeman(skillId)) return "Not hired";
            var node = ForemanNode(skillId);
            if (node == null) return "Waiting: pick a node";
            if (ForemanJob(skillId) == null) return "Can't work " + node.Name + " yet";
            if (TrainingSkill() == skillId) return "Resting while you train " + skill.Name;
            return "Gathering at " + node.Name;
        }

        /// <summary>
        /// Run every working foreman for dt seconds. busySkill is the skill you trained during that time (its foreman
        /// rests). Overtime runs down at GameRules.ForemanRate while only the foreman uses it; the tick is split where
        /// it runs out, so one big tick gives the same result as many small ones.
        /// </summary>
        void TickForemen(double dt, string busySkill)
        {
            if (dt <= 0 || State.Foremen.Count == 0) return;
            var jobs = ForemanJobs();
            for (int i = 0; i < jobs.Count; i++)
            {
                var job = jobs[i];
                if (job.SkillId == busySkill) continue;
                double rest = dt;
                double overtime = State.OvertimeLeft(job.SkillId);
                if (overtime > 0 && job.Hired > 0)
                {
                    double first = Math.Min(rest, overtime / GameRules.ForemanRate);
                    RunForeman(job.Node, job.State, first);
                    SpendOvertime(job.SkillId, first * GameRules.ForemanRate);
                    rest -= first;
                }
                if (rest > 0) RunForeman(job.Node, job.State, rest);
            }
        }

        /// <summary>A foreman with work: their skill, node, saved timer and the skill's hired workers (overtime needs one).</summary>
        struct ForemanJobInfo
        {
            public string SkillId;
            public NodeDef Node;
            public ForemanState State;
            public int Hired;
        }

        /// <summary>Every foreman with a job, in skill order (the order they work in). Built once per Tick and again
        /// whenever <see cref="StatVersion"/> moves (a level, rank, upgrade or assignment can change a job), instead of
        /// asking each foreman for their job at every step of a tick.</summary>
        readonly List<ForemanJobInfo> foremanJobs = new List<ForemanJobInfo>();
        int foremanJobsVersion;
        bool foremanJobsValid;

        List<ForemanJobInfo> ForemanJobs()
        {
            if (foremanJobsValid && foremanJobsVersion == StatVersion) return foremanJobs;
            foremanJobs.Clear();
            var skills = Content.SkillList;
            for (int i = 0; i < skills.Count; i++)
            {
                var id = skills[i].Id;
                ForemanState f;
                if (!State.Foremen.TryGetValue(id, out f)) continue;
                var node = ForemanJob(id);
                if (node == null) continue;
                foremanJobs.Add(new ForemanJobInfo { SkillId = id, Node = node, State = f, Hired = Boosts(id).Hired });
            }
            foremanJobsVersion = StatVersion;
            foremanJobsValid = true;
            return foremanJobs;
        }

        /// <summary>A trip this close to done counts as done, so a tick cut exactly at the trip (with rounding) lands it.</summary>
        const double TripSlack = 1e-9;

        /// <summary>
        /// Seconds until the next foreman trip lands or a foreman's overtime runs out (their speed changes), with
        /// busySkill's foreman resting. Tick stops the action there so everything happens in time order.
        /// </summary>
        double TimeToForemanEvent(string busySkill)
        {
            double best = double.MaxValue;
            if (State.Foremen.Count == 0) return best;
            var jobs = ForemanJobs();
            for (int i = 0; i < jobs.Count; i++)
            {
                var job = jobs[i];
                if (job.SkillId == busySkill) continue;
                double trip = ForemanSeconds(job.Node);
                if (trip <= 0) continue;
                best = Math.Min(best, Math.Max(TripSlack, trip - job.State.Timer));
                double overtime = State.OvertimeLeft(job.SkillId);
                if (overtime > 0 && job.Hired > 0) best = Math.Min(best, Math.Max(TripSlack, overtime / GameRules.ForemanRate));
            }
            return best;
        }

        void RunForeman(NodeDef node, ForemanState f, double dt)
        {
            double trip = ForemanSeconds(node);
            if (trip <= 0) return;
            f.Timer += dt;
            while (f.Timer >= trip - TripSlack)
            {
                f.Timer = Math.Max(0, f.Timer - trip);
                ForemanTrip(node);
            }
        }

        /// <summary>One trip: the node's outputs (proficiency and foraging rolls as yours), no XP, proficiency or pets.</summary>
        void ForemanTrip(NodeDef node)
        {
            var info = new ActionCompletedInfo { SkillId = node.SkillId, NodeId = node.Id };
            int proficiency = State.Skill(node.SkillId).ProficiencyLevel(node.Id);
            info.Junk = RollJunk(node, proficiency, false, info.Gained, ForemanRng);
            if (!info.Junk)
            {
                info.Extra = RollExtra(node, ForemanRng, false); // no potion dose is drunk on a trip
                RollDrops(node.Outputs, (1 + info.Extra) * Yield(node), info.Gained, ForemanRng);
            }
            State.Stats.Add(Stat.ForemanTrips(node.SkillId), 1);
            State.Stats.Add(Stat.ForemanTripsTotal, 1);
            if (ForemanCompleted != null) ForemanCompleted(info);
        }
    }
}
