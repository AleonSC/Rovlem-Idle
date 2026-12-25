using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The strip on a node card that waits for its skill's rank (mockups/rank-clarity B, rank-items-shop): low on the art, a
    /// wooden plank with a lock and the rank ("PRACTITIONER RANK"), and under it a gold line saying what the Shop sells it
    /// as ("Buy a [cart] Mine Cart: 5,000"). The card gets "rank-locked" (USS): it stays at full strength with only its art
    /// and stats dimmed, so the strip reads; a click on it opens the Shop with the rank picked (SkillPanel). The words
    /// never change while it shows, so it is built once.
    /// </summary>
    public sealed class RankBuyStrip
    {
        public readonly VisualElement Root;

        /// <summary>Null when the node needs no rank.</summary>
        public static RankBuyStrip For(Game game, NodeDef node, VisualElement art)
        {
            var rank = Ranks.Needed(game.Content, node);
            return rank == null ? null : new RankBuyStrip(game, node, rank, art);
        }

        RankBuyStrip(Game game, NodeDef node, RankDef rank, VisualElement art)
        {
            Root = Ui.Div("rank-buy-strip");

            var plank = Banner.Plank(rank.Name.ToUpperInvariant() + " RANK", true, "rank-buy-plank");
            plank.Insert(0, Art.Sprite(Art.Load("Ui", "lock"), 0, "Locked", "rank-buy-lock"));
            Root.Add(plank);

            // "Buy a [cart] Mine Cart: 5,000"; a rank without a thing of its own: "Buy it: [coins] 25K".
            long price = Ranks.Price(game.State, rank);
            string cost = price > 0 ? Format.Compact(price) : "free";
            var skill = game.Content.Skill(node.SkillId);
            var line = Ui.Div("row", "rank-buy-line");
            string an = rank.Thing != null ? Format.Article(rank.Thing) : null;
            line.Add(Ui.Text(an != null ? "Buy " + an.Substring(0, an.IndexOf(' ')) : "Buy it:", "rank-buy-word"));
            line.Add(Art.Sprite(RankBar.Picture(skill, rank), 0, rank.Title, "rank-buy-icon"));
            line.Add(Ui.Text(rank.Thing != null ? rank.Thing + ": " + cost : cost, "rank-buy-word"));
            Root.Add(line);

            HoverCard.Hint(Root, "See it in the Shop");
            art.Add(Root);
        }
    }
}
