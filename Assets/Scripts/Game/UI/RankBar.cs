using System.Collections.Generic;
using UnityEngine.UIElements;
using Rovlem.Util;

namespace Rovlem.Unity.UI
{
    /// <summary>
    /// A skill's career (Ranks.cs) on its page: the three ranks as steps (reached ones lit), what the next one needs
    /// (level and a workplace from another skill, with your bank count) and a Claim button. Hidden for skills
    /// without ranks.
    /// </summary>
    public sealed class RankBar
    {
        public readonly VisualElement Root;
        public readonly bool Available;
        readonly Game game;
        readonly SkillDef skill;
        readonly Toasts toasts;
        readonly List<VisualElement> steps = new List<VisualElement>();
        readonly Label needText;
        readonly Button claim;
        long stamp;

        public RankBar(Game game, SkillDef skill, Toasts toasts)
        {
            this.game = game;
            this.skill = skill;
            this.toasts = toasts;
            Root = Ui.Div("card", "rank-bar");
            Available = skill.HasRanks;
            if (!Available) return;

            var path = Ui.Div("row", "rank-steps");
            foreach (var r in skill.Ranks)
            {
                if (r.Index > 0) path.Add(Ui.Text("›", "rank-arrow"));
                var step = Ui.Div("rank-step");
                // The first rank is the skill itself; later ones show their workplace (the skiff, the ship).
                var tex = r.WorkplaceId != null ? Art.Item(r.WorkplaceId) : Art.Skill(skill.Id);
                step.Add(Art.Sprite(tex, Art.Px1, r.Name, "rank-icon"));
                var col = Ui.Div("rank-col");
                col.Add(Ui.Text(r.Name, "rank-name"));
                col.Add(Ui.Text(r.Index == 0 ? "start" : "Lv " + r.Level, "rank-level"));
                step.Add(col);
                HoverCard.Hint(step, r.Name + ": " + r.About + (r.WorkplaceId != null ? "\nNeeds " + skill.Name + " " + r.Level + " and a "
                    + game.Content.ItemName(r.WorkplaceId) + " (used up)." : ""));
                steps.Add(step);
                path.Add(step);
            }
            Root.Add(path);

            var next = Ui.Div("row", "rank-next");
            needText = Ui.Text("", "small", "rank-need");
            next.Add(needText);
            claim = Ui.Btn("Claim", Claim, "btn-primary", "btn-small", "rank-claim");
            next.Add(claim);
            Root.Add(next);
        }

        public void Refresh()
        {
            if (!Available) return;
            var st = game.State;
            int rank = game.Rank(skill.Id);
            var nextRank = Ranks.Next(game.Content, st, skill.Id);
            var sig = new Stamp().Add(rank).Add(st.Level(skill.Id));
            if (nextRank != null && nextRank.WorkplaceId != null) sig = sig.Add(st.Bank.Count(nextRank.WorkplaceId));
            if (!sig.Changed(ref stamp)) return;

            for (int i = 0; i < steps.Count; i++)
            {
                steps[i].EnableInClassList("reached", i <= rank);
                steps[i].EnableInClassList("current", i == rank);
            }
            if (nextRank == null)
            {
                Ui.SetText(needText, "You are a " + skill.Ranks[rank].Name + ". " + skill.Ranks[rank].About);
                Ui.Show(claim, false);
                return;
            }
            string why = game.CanClaimRank(skill.Id);
            long have = st.Bank.Count(nextRank.WorkplaceId);
            Ui.SetText(needText, "Next: " + nextRank.Name + "  ·  " + skill.Name + " " + nextRank.Level + (st.Level(skill.Id) >= nextRank.Level ? " ✓" : "")
                + "  ·  a " + game.Content.ItemName(nextRank.WorkplaceId) + " (" + Format.Compact(have) + ")" + (have > 0 ? " ✓" : "")
                + (have > 0 ? "" : ", made with " + MadeBy(nextRank.WorkplaceId)));
            Ui.Show(claim, true);
            claim.SetEnabled(why == null);
            claim.EnableInClassList("ready", why == null);
            HoverCard.Hint(claim, why ?? "Become a " + nextRank.Name + ": uses up the " + game.Content.ItemName(nextRank.WorkplaceId));
        }

        /// <summary>"Crafting 25": the skill and level of the recipe that makes an item.</summary>
        string MadeBy(string itemId)
        {
            foreach (var s in game.Content.SkillList)
                foreach (var n in s.Nodes)
                    if (n.Inputs.Count > 0 && n.Outputs.Count > 0 && n.Outputs[0].ItemId == itemId) return s.Name + " " + n.LevelRequired;
            return "another skill";
        }

        void Claim()
        {
            string why;
            if (!game.ClaimRank(skill.Id, out why)) { toasts.Show(why, "toast-danger"); return; }
            stamp = 0;
            Ui.Pulse(Root, "pulse", 0.3f);
        }
    }
}
