using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    // Being sent to a node from a wiki page's "Where to get it" (GameScreen.GoToNode): the page opens at it, and it glows.
    public sealed partial class SkillPanel
    {
        /// <summary>How long the lists follow the card, while a fold opens over it and a fresh page is laid out; when it glows, and for how long.</summary>
        const float SeekSeconds = 0.5f, GlowAt = 0.3f, GlowSeconds = 3f;

        /// <summary>Brings this node of the skill into view and lights it up: its card with its group unfolded, the plot or
        /// pen slot a crop or animal goes in, the map's next tile for a survey, or the Map table for what's made there.
        /// Nothing is started.</summary>
        public void ShowNode(NodeDef node)
        {
            if (Settings.NodeListHidden(skill.Id)) // hidden with the eye to see the scene
            {
                Settings.SetNodeListHidden(skill.Id, false);
                ApplyEye();
            }
            VisualElement card = null;
            foreach (var c in cards) if (c.Node == node) card = c.Root;
            if (card != null && mapFirst) { ShowOnMapTable(card, 10); return; }
            if (card == null && mapFirst)
            {
                var map = scene as MapScene;
                if (map != null) map.ShowNode(node);
                return;
            }
            if (card != null)
            {
                foreach (var g in groups) if (g.Has(node)) g.SetOpen(true, true);
            }
            else if (farmField != null && node.Plot) card = farmField.Reveal(node);
            else if (penField != null && node.Animal) card = penField.Reveal(node);
            if (card != null) PointOut(card);
        }

        void OpenMapTable() { Lend(mapTableBtn, "Map table", mapTableBody, Art.Item("treasure_map"), null, "map-table-popup"); }

        /// <summary>Opens the Map table at a card. If the wiki was opened from that very popup, it is still closing and has the
        /// cards: wait until it has given them back.</summary>
        void ShowOnMapTable(VisualElement card, int tries)
        {
            if (mapTableBody.parent != mapTableHome)
            {
                if (tries > 0) UiRoot.After(0.05f, () => ShowOnMapTable(card, tries - 1));
                return;
            }
            OpenMapTable();
            PointOut(card);
        }

        /// <summary>Turns every list the card is in to it, then the card glows and bounces, like one just unlocked.</summary>
        static void PointOut(VisualElement card)
        {
            float until = Time.unscaledTime + SeekSeconds;
            card.schedule.Execute(() =>
            {
                for (var e = card.parent; e != null; e = e.parent)
                {
                    var list = e as Carousel;
                    if (list != null) list.CentreChild(card);
                }
            }).Every(0).Until(() => Time.unscaledTime >= until);
            UiRoot.After(GlowAt, () =>
            {
                card.AddToClassList("found");
                Ui.Pulse(card, "unlock-bounce", 0.18f);
            });
            UiRoot.After(GlowAt + GlowSeconds, () => card.RemoveFromClassList("found"));
        }
    }
}
