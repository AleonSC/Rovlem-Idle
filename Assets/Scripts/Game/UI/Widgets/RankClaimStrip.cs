using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The claim strip on a node card that waits for its skill's rank (mockups/rank-clarity, B): low on the art, a
    /// wooden plank with a lock and the rank ("PRACTITIONER RANK"), and under it a gold line saying what claims it
    /// ("Claim with [cart] Mine Cart · Smithing 25", or the fee). The card gets "rank-locked" (USS): it stays at full
    /// strength with only its art and stats dimmed, so the strip reads; a click on it opens the Ranks popup (SkillPanel).
    /// The words never change (content only), so it is built once.
    /// </summary>
    public sealed class RankClaimStrip
    {
        public readonly VisualElement Root;

        /// <summary>Null when the node needs no rank.</summary>
        public static RankClaimStrip For(Game game, NodeDef node, VisualElement art)
        {
            var rank = Ranks.Needed(game.Content, node);
            return rank == null ? null : new RankClaimStrip(game, node, rank, art);
        }

        RankClaimStrip(Game game, NodeDef node, RankDef rank, VisualElement art)
        {
            var c = game.Content;
            Root = Ui.Div("rank-claim-strip");

            var plank = Banner.Plank(rank.Name.ToUpperInvariant() + " RANK", true, "rank-claim-plank");
            plank.Insert(0, Art.Sprite(Art.Load("Ui", "lock"), 0, "Locked", "rank-claim-lock"));
            Root.Add(plank);

            var line = Ui.Div("row", "rank-claim-line");
            line.Add(Ui.Text("Claim with", "rank-claim-word"));
            if (rank.WorkplaceId != null)
            {
                line.Add(Art.Sprite(Art.Item(rank.WorkplaceId), 0, c.ItemName(rank.WorkplaceId), "rank-claim-icon"));
                line.Add(Ui.Text(c.ItemName(rank.WorkplaceId), "rank-claim-item"));
                var maker = Ranks.Maker(c, rank.WorkplaceId);
                var ms = maker != null ? c.Skill(maker.SkillId) : null;
                if (ms != null) line.Add(Ui.Text("· " + ms.Name + " " + maker.LevelRequired, "rank-claim-maker"));
            }
            if (rank.Fee > 0)
            {
                if (rank.WorkplaceId != null) line.Add(Ui.Text("+", "rank-claim-maker"));
                line.Add(Art.Sprite(Art.Item(ItemIds.Coins), 0, "Coins", "rank-claim-icon"));
                line.Add(Ui.Text(Format.Compact(rank.Fee), "rank-claim-item"));
            }
            Root.Add(line);

            var skill = c.Skill(node.SkillId);
            HoverCard.Hint(Root, "Open " + (skill != null ? skill.Name : "") + " ranks");
            art.Add(Root);
        }
    }
}
