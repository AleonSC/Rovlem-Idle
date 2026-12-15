using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// A skill's career (Ranks.cs) on its page: Apprentice, Practitioner, Master as steps (reached ones lit), what the
    /// next one needs (level, and a workplace from another skill or a guild fee, with what you have) and a Claim
    /// button. Hidden for skills without ranks (combat). Its body opens in a popup from the skill header's Proficiency icon,
    /// which is lit gold while a claim is ready.
    /// </summary>
    public sealed class RankBar
    {
        public readonly VisualElement Root;
        public readonly bool Available;
        /// <summary>The fold's contents: portrait lends it to a popup (SkillPanel), which hands it back on close.</summary>
        public readonly VisualElement Body;
        readonly Game game;
        readonly SkillDef skill;
        readonly Toasts toasts;
        readonly List<VisualElement> steps = new List<VisualElement>();
        readonly Label needText;
        readonly Button claim;
        /// <summary>Claim on a small gold ribbon: its tails show only while the claim is ready (".ready").</summary>
        readonly VisualElement claimRibbon;
        readonly Label summary;
        long stamp;

        public RankBar(Game game, SkillDef skill, Toasts toasts)
        {
            this.game = game;
            this.skill = skill;
            this.toasts = toasts;
            Root = Ui.Div("rank-bar");
            Available = skill.HasRanks;
            if (!Available) return;

            var body = Body = Ui.SideFold(Root, "PROFICIENCY", skill.Name + " proficiency", "fold.ranks/" + skill.Id);
            // Banner look: a "RANKS" section title with the summary as its note, the ranks as square tiles (the current
            // one gold with a ◆ on top), a ◆ rule, then what the next needs and the Claim ribbon.
            body.Add(Banner.Section("Ranks", out summary, "rank-head"));
            summary.AddToClassList("rank-summary");

            var path = Ui.Div("row", "rank-steps");
            foreach (var r in skill.Ranks)
            {
                if (r.Index > 0) path.Add(Art.Sprite(Art.Load("Ui", "chevron_right"), 0, ">", "rank-arrow"));
                var step = Ui.Div("rank-step");
                step.Add(Banner.Diamond());
                step.Add(Art.Sprite(Icon(r), Art.Px1, r.Name, "rank-icon"));
                var col = Ui.Div("rank-col");
                col.Add(Ui.Text(r.Name, "rank-name"));
                col.Add(Ui.Text(r.Index == 0 ? "start" : "Lv " + r.Level, "rank-level"));
                step.Add(col);
                HoverCard.Hint(step, r.Name + ": " + r.About + (r.Index > 0 ? "\nNeeds " + skill.Name + " " + r.Level + " and " + Cost(r) + "." : ""));
                steps.Add(step);
                path.Add(step);
            }
            body.Add(path);
            body.Add(Banner.Rule("rank-rule"));

            var next = Ui.Div("row", "rank-next");
            needText = Ui.Text("", "small", "rank-need");
            next.Add(needText);
            claim = Ui.Btn("CLAIM", Claim, "rank-claim");
            claimRibbon = Banner.Ribbon(claim, "small", "rank-ribbon");
            next.Add(claimRibbon);
            body.Add(next);
        }

        public void Refresh()
        {
            if (!Available) return;
            var st = game.State;
            int rank = game.Rank(skill.Id);
            var nextRank = Ranks.Next(game.Content, st, skill.Id);
            var sig = new Stamp().Add(rank).Add(st.Level(skill.Id));
            if (nextRank != null && nextRank.WorkplaceId != null) sig = sig.Add(st.Bank.Count(nextRank.WorkplaceId));
            if (nextRank != null && nextRank.Fee > 0) sig = sig.Add(st.Coins >= nextRank.Fee);
            if (!sig.Changed(ref stamp)) return;

            for (int i = 0; i < steps.Count; i++)
            {
                steps[i].EnableInClassList("reached", i <= rank);
                steps[i].EnableInClassList("current", i == rank);
                steps[i].EnableInClassList("picked", i == rank); // the ◆ on its top edge
            }
            if (nextRank == null)
            {
                SetNeed("You are a " + skill.Ranks[rank].Name + ". " + skill.Ranks[rank].About);
                Ui.Show(claimRibbon, false);
                Ui.SetText(summary, skill.Ranks[rank].Name + "  ·  top rank");
                Root.EnableInClassList("ready", false);
                Body.EnableInClassList("rank-ready", false);
                return;
            }
            string why = game.CanClaimRank(skill.Id);
            string need = "Next: " + nextRank.Name + "  ·  " + skill.Name + " " + nextRank.Level + (st.Level(skill.Id) >= nextRank.Level ? " ✓" : "");
            if (nextRank.WorkplaceId != null)
            {
                long have = st.Bank.Count(nextRank.WorkplaceId);
                need += "  ·  a " + game.Content.ItemName(nextRank.WorkplaceId) + " (" + Format.Compact(have) + ")"
                    + (have > 0 ? " ✓" : ", made with " + MadeBy(nextRank.WorkplaceId));
            }
            if (nextRank.Fee > 0) need += "  ·  guild fee " + Format.Compact(nextRank.Fee) + "g" + (st.Coins >= nextRank.Fee ? " ✓" : "");
            SetNeed(need + "  ·  " + nextRank.About);
            Ui.Show(claimRibbon, true);
            Ui.SetText(summary, skill.Ranks[rank].Name + "  ·  " + (why == null ? "claim " + nextRank.Name + " now!" : "next: " + nextRank.Name + " (Lv " + nextRank.Level + ")"));
            Root.EnableInClassList("ready", why == null);
            claim.SetEnabled(why == null);
            claim.EnableInClassList("ready", why == null);
            claim.EnableInClassList("btn-primary", why == null);
            claim.EnableInClassList("btn-secondary", why != null);
            claimRibbon.EnableInClassList("ready", why == null);
            Body.EnableInClassList("rank-ready", why == null);
            HoverCard.Hint(claim, why ?? "Become a " + nextRank.Name + ": costs " + Cost(nextRank));
        }

        /// <summary>In the header the line is cut to one row, so hovering it shows all of it.</summary>
        void SetNeed(string text)
        {
            Ui.SetText(needText, text);
            HoverCard.Hint(needText, text);
        }

        /// <summary>A rank's picture: the first rank is the skill itself; later ones show their workplace (a logging
        /// camp) or the fee's coins.</summary>
        public Texture2D Icon(RankDef r)
        {
            return r.WorkplaceId != null ? Art.Item(r.WorkplaceId) : r.Fee > 0 ? Art.Item(ItemIds.Coins) : Art.Skill(skill.Id);
        }

        /// <summary>Whether the next rank can be claimed now (lit gold).</summary>
        public bool Ready { get { return Available && Root.ClassListContains("ready"); } }

        /// <summary>"a Logging Camp (used up)", "a 25K coin guild fee".</summary>
        string Cost(RankDef r)
        {
            var parts = new List<string>();
            if (r.WorkplaceId != null) parts.Add("a " + game.Content.ItemName(r.WorkplaceId) + " (used up)");
            if (r.Fee > 0) parts.Add("a " + Format.Compact(r.Fee) + " coin guild fee");
            return string.Join(" and ", parts.ToArray());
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
