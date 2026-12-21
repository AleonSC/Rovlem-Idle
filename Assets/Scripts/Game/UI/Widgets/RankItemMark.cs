using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The marks on a node card whose recipe makes a rank item (a workplace: Tool Chest, Mine Cart, Skiff...):
    /// a gold "RANK ITEM" ribbon over the art, a diamond seal with the skill's icon at the art's right, and a wooden
    /// plank under the name ("CRAFTING PRACTITIONER · LV 40", then "CLAIM: ...", then dim once you hold the rank).
    /// The card gets "rank-item" (gold edge, USS). Seal and plank open that skill's wiki page (its Ranks).
    /// </summary>
    public sealed class RankItemMark
    {
        readonly Game game;
        readonly SkillDef skill;
        readonly RankDef rank;
        readonly VisualElement card;
        readonly Label plankText;
        int shown = -1;

        /// <summary>Null when the node's recipe makes no rank item.</summary>
        public static RankItemMark For(Game game, NodeDef node, VisualElement card, VisualElement art)
        {
            SkillDef s;
            var r = Ranks.ClaimedBy(game.Content, node, out s);
            return r == null ? null : new RankItemMark(game, s, r, card, art);
        }

        RankItemMark(Game game, SkillDef skill, RankDef rank, VisualElement card, VisualElement art)
        {
            this.game = game;
            this.skill = skill;
            this.rank = rank;
            this.card = card;
            card.AddToClassList("rank-item");

            // A label, not a button: it marks the card, it isn't an action (the card's own button is).
            var ribbonText = Ui.Text("RANK ITEM", "ribbon-face");
            ribbonText.pickingMode = PickingMode.Ignore;
            var ribbon = Banner.Ribbon(ribbonText, "small", "rank-item-ribbon");
            ribbon.pickingMode = PickingMode.Ignore;
            art.Add(ribbon);

            var seal = Ui.Div("rank-item-seal");
            seal.Add(Art.Sprite(Art.Skill(skill.Id), 0, skill.Name, "rank-item-seal-icon"));
            WikiLinks.Make(seal, WikiKind.Skill, skill.Id);
            art.Add(seal);

            Plank = Banner.Plank("", true, out plankText, "rank-item-plank");
            WikiLinks.Make(Plank, WikiKind.Skill, skill.Id, null, false);
            HoverCard.Hint(Plank, "Used up to claim " + skill.Name + "'s " + rank.Name + " rank (" + skill.Name + " level " + rank.Level + ", on its skill page)");
        }

        /// <summary>The plank: the card puts it under its title row.</summary>
        public readonly VisualElement Plank;

        /// <summary>Change-only: the plank's words and the claimed look follow the rank.</summary>
        public void Refresh()
        {
            int state = Ranks.ClaimState(game, skill, rank);
            if (state == shown) return;
            shown = state;
            string name = (skill.Name + " " + rank.Name).ToUpperInvariant();
            Ui.SetText(plankText, state == 1 ? "CLAIM: " + name : state == 2 ? name : name + " · LV " + rank.Level);
            card.EnableInClassList("rank-claimable", state == 1);
            card.EnableInClassList("rank-claimed", state == 2);
        }
    }
}
