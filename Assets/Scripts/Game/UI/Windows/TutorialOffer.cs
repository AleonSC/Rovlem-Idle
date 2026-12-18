using System;
using System.Collections.Generic;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// A new profile's first screen (Tutorial.OfferDue): Foreman Hale offers "First Day" with its rewards over every
    /// step. The layer covers the whole screen from the first frame and can't be closed (no ✕, no click-away, no
    /// back): the player accepts (a "Quest accepted" stamp, then step 1's dialog) or declines, which asks again with
    /// what they'd miss. The card animates in (staged ".in" classes, tutorial.uss).
    /// </summary>
    public static class TutorialOffer
    {
        /// <summary>Open the offer over <paramref name="from"/>'s app root. <paramref name="accepted"/> opens step 1's
        /// dialog. Returns the layer.</summary>
        public static VisualElement Open(VisualElement from, Game game, Toasts toasts, Action accepted)
        {
            var c = game.Content;
            var def = c.Tutorial;
            if (def == null) return null;
            var npc = c.Npc(def.NpcId);
            var host = Host(from);

            // Not a "popup-layer": Popup.CloseTop (back / Escape) must not close it.
            var layer = Ui.Div("modal-layer", "tutorial-offer-layer");
            var card = Card(def.Name, "tutorial-offer");
            var sub = Ui.Div("tutorial-offer-sub");
            Label kick;
            sub.Add(Banner.Kicker("A QUEST IS OFFERED", out kick, "tutorial-offer-kicker"));
            sub.Add(Ui.Text(npc != null ? npc.Name + " · " + npc.Title : "", "dim", "small", "tutorial-offer-npc"));
            card.Add(sub);

            var typing = new List<Typewriter>();
            var line = TutorialWindow.Line(game, new DialogueLine(def.NpcId,
                "New face, eh? I'm short of hands. Help me out today and I'll show you how the camp works, and pay you for it."), typing);
            line.AddToClassList("tutorial-offer-line");
            card.Add(line);
            card.Add(Ui.Text(def.Steps.Count + " short steps: chop, mine, smith, fish and cook, make a sword, fight, sell, keep a hen.", "dim", "tutorial-offer-steps"));
            // REWARDS, centred; a click folds the tiles away and back.
            var rewardsHead = Ui.Div("row", "tutorial-offer-rewards-head");
            Label rewardsText;
            rewardsHead.Add(Banner.Kicker("REWARDS", out rewardsText, "tutorial-offer-rewards-kicker"));
            rewardsHead.Add(Art.Sprite(Art.Load("Ui", "chevron_down"), Art.Px1, "Show or hide", "tutorial-offer-chevron"));
            card.Add(rewardsHead);
            var tiles = Ui.Div("row", "tutorial-offer-rewards");
            foreach (var r in Rewards(c)) tiles.Add(Tile(c, r));
            card.Add(tiles);
            var rewardsNote = Ui.Text("Coins from Hale, and what you make along the way", "dim", "small", "tutorial-offer-rewards-note");
            card.Add(rewardsNote);
            Ui.OnClick(rewardsHead, e =>
            {
                bool fold = !rewardsHead.ClassListContains("folded");
                rewardsHead.EnableInClassList("folded", fold);
                Ui.Show(tiles, !fold);
                Ui.Show(rewardsNote, !fold);
            });
            HoverCard.Hint(rewardsHead, "Show or hide the rewards");
            card.Add(Banner.Rule("tutorial-offer-rule"));

            var foot = Ui.Div("row", "tutorial-offer-foot");
            Action onAccept = null, onDecline = null;
            var decline = Ui.Btn("Decline tutorial", () => onDecline(), "btn-ghost", "tutorial-offer-decline");
            foot.Add(decline);
            foot.Add(Ui.Div("spacer"));
            var accept = Ui.Btn("ACCEPT QUEST", () => onAccept(), "btn-primary", "tutorial-offer-accept");
            var shine = Ui.Div("tutorial-offer-shine");
            accept.Add(shine);
            foot.Add(Banner.Ribbon(accept, "tutorial-ribbon", "tutorial-offer-ribbon"));
            card.Add(foot);
            layer.Add(card);
            host.Add(layer);

            bool done = false;
            onAccept = () =>
            {
                if (done) return;
                done = true;
                game.AcceptTutorial();
                AudioManager.Sfx("quest", 0.7f);
                var stamp = Ui.Div("tutorial-offer-stamp");
                stamp.Add(Banner.Tag("QUEST ACCEPTED", "tutorial-offer-stamp-tag"));
                card.Add(stamp);
                foot.AddToClassList("used");
                UiRoot.After(0.02f, () => stamp.AddToClassList("in"));
                UiRoot.After(0.75f, () => { Close(layer); if (accepted != null) accepted(); });
            };
            onDecline = () =>
            {
                if (done) return;
                OpenDecline(host, game, layer, () =>
                {
                    done = true;
                    game.SkipTutorial();
                    toasts.Show("Tutorial declined: everything is open in the sidebar", "toast-info");
                    Close(layer);
                });
            };

            Enter(layer, card, typing[0], tiles, foot, shine);
            return layer;
        }

        /// <summary>"Decline tutorial?": what is lost (struck through), and that it can't be taken later. "Take the
        /// quest" goes back to the offer; "Decline anyway" runs <paramref name="decline"/>.</summary>
        static void OpenDecline(VisualElement host, Game game, VisualElement offer, Action decline)
        {
            var c = game.Content;
            var def = c.Tutorial;
            var layer = Ui.Div("modal-layer", "tutorial-offer-layer", "tutorial-decline-layer");
            var card = Card("Decline tutorial?", "tutorial-decline");
            var typing = new List<Typewriter>();
            card.Add(TutorialWindow.Line(game, new DialogueLine(def.NpcId, "Suit yourself. But the pay goes to whoever does the work."), typing));
            card.Add(Banner.Section("YOU WILL MISS OUT ON", null, "tutorial-offer-section"));
            var lost = Ui.Div("tutorial-decline-lost");
            foreach (var r in new[] { new ItemStack(ItemIds.Coins, Tutorial.TotalCoins(c)) })
            {
                var row = Ui.Div("row", "tutorial-decline-item");
                row.Add(Banner.Well(Art.Sprite(Art.Item(r.ItemId), Art.Px1, c.ItemName(r.ItemId), "tutorial-decline-icon"), "tutorial-decline-well"));
                row.Add(Ui.Text("<s><b>" + Format.Whole(r.Count) + "</b> " + (r.ItemId == ItemIds.Coins ? "coins" : c.ItemName(r.ItemId)) + "</s>", "tutorial-decline-text"));
                lost.Add(row);
            }
            var guide = Ui.Div("row", "tutorial-decline-item", "guide");
            guide.Add(Banner.Diamond("tutorial-decline-gem"));
            guide.Add(Ui.Text("Hale's guide: what to click next, step by step", "tutorial-decline-note"));
            lost.Add(guide);
            card.Add(lost);
            card.Add(Ui.Text("Every skill opens at once. <b>You can't take " + def.Name + " later.</b>", "dim", "tutorial-decline-warn"));
            var foot = Ui.Div("row", "tutorial-offer-foot");
            foot.Add(Ui.Btn("Decline anyway", () => { Close(layer); decline(); }, "btn-danger", "tutorial-decline-yes"));
            foot.Add(Ui.Div("spacer"));
            foot.Add(Banner.Ribbon(Ui.Btn("TAKE THE QUEST", () =>
            {
                Close(layer);
                offer.RemoveFromClassList("behind");
            }, "btn-primary"), "tutorial-ribbon"));
            card.Add(foot);
            layer.Add(card);
            offer.AddToClassList("behind");
            host.Add(layer);
            AudioManager.Sfx("open", 0.5f);
            UiRoot.After(0.02f, () => { layer.AddToClassList("in"); card.AddToClassList("in"); });
            UiRoot.After(0.2f, () => typing[0].Play());
        }

        /// <summary>The coins over every step, then what the work leaves the player with (TutorialDef.Keeps).</summary>
        static List<ItemStack> Rewards(GameContent c)
        {
            var list = new List<ItemStack>();
            long coins = Tutorial.TotalCoins(c);
            if (coins > 0) list.Add(new ItemStack(ItemIds.Coins, coins));
            list.AddRange(c.Tutorial.Keeps);
            return list;
        }

        static VisualElement Tile(GameContent c, ItemStack r)
        {
            var tile = Ui.Div("tutorial-offer-tile");
            string name = r.ItemId == ItemIds.Coins ? "coins" : c.ItemName(r.ItemId);
            tile.Add(Banner.Well(Art.Sprite(Art.Item(r.ItemId), Art.Px1, name, "tutorial-offer-tile-icon"), "tutorial-offer-tile-well"));
            tile.Add(Ui.Text(Format.Whole(r.Count), "tutorial-offer-tile-num"));
            tile.Add(Ui.Text(name, "dim", "small", "tutorial-offer-tile-name"));
            return tile;
        }

        /// <summary>A banner card with the "◆ TITLE ◆" plank head and no close box.</summary>
        static VisualElement Card(string title, string cls)
        {
            var card = Banner.Card("card", "modal", "popup", cls);
            VisualElement left, right, col;
            var head = Banner.Head(null, title, out left, out right, out col, "window-plank-head", "popup-head");
            left.Add(Ui.Div("popup-head-spacer"));
            right.Add(Ui.Div("popup-head-spacer"));
            card.Add(head);
            return card;
        }

        /// <summary>The entrance: the veil fades in, the card rises and settles, the plank unrolls, Hale fades in and talks (Typewriter), the
        /// rewards pop one by one, then the buttons and a shine across Accept.</summary>
        static void Enter(VisualElement layer, VisualElement card, Typewriter line, VisualElement tiles, VisualElement foot, VisualElement shine)
        {
            AudioManager.Sfx("open", 0.6f);
            Action<float, VisualElement> at = (t, e) => { if (e != null) UiRoot.After(t, () => e.AddToClassList("in")); };
            at(0.02f, layer);
            at(0.12f, card);
            card.Query(className: "banner-head-plank").ForEach(e => at(0.45f, e));
            UiRoot.After(0.55f, () => line.Play()); // Hale fades in and talks
            float t0 = 0.85f;
            foreach (var tile in tiles.Children()) { at(t0, tile); t0 += 0.1f; }
            at(t0 + 0.1f, foot);
            at(t0 + 0.4f, shine);
            UiRoot.After(t0, () => AudioManager.Sfx("coin", 0.4f));
        }

        static void Close(VisualElement layer)
        {
            layer.AddToClassList("out");
            layer.pickingMode = PickingMode.Ignore;
            UiRoot.After(0.2f, () => layer.RemoveFromHierarchy());
        }

        static VisualElement Host(VisualElement from)
        {
            var host = from;
            while (host.parent != null && !host.ClassListContains("app")) host = host.parent;
            return host;
        }
    }
}
