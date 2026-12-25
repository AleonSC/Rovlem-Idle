using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// A skill's career (Ranks.cs), shown in a popup from the skill header's Ranks icon (lit gold while the next rank can be
    /// bought). Banner look: the ranks as a track of portraits (level tag on top, name on a plank, what the rank does under it),
    /// joined by a gold line that lights up to the ranks you hold; then a "NEXT · PRACTITIONER" checklist (the level with
    /// an XP bar, and what the Shop sells it as with its price), each row with have / need and a check or a lock; then a hint
    /// and a ribbon that opens the Shop with it picked: ranks are only sold there (mockups/rank-items-shop). Portrait stacks the
    /// track as a ladder (portrait.uss). Hidden for skills without ranks (combat).
    /// </summary>
    public sealed class RankBar
    {
        public readonly VisualElement Root;
        public readonly bool Available;
        /// <summary>The fold's contents: SkillPanel lends it to a popup, which hands it back on close.</summary>
        public readonly VisualElement Body;
        /// <summary>"Rank 1 of 3 · Apprentice": the popup's subtitle (SkillPanel puts it in the popup head).</summary>
        public readonly Label Subtitle;
        readonly Game game;
        readonly SkillDef skill;

        /// <summary>Opens the Shop with the next rank picked (SkillPanel closes the popup first).</summary>
        readonly System.Action<VisualElement> openShop;

        /// <summary>One rank on the track.</summary>
        sealed class Step
        {
            public VisualElement Tile, Portrait, ArmIn, ArmOut, Link;
            public Label Tag;
        }
        readonly List<Step> steps = new List<Step>();

        /// <summary>One requirement of the next rank: icon, what, a note, have / need and a check or lock.</summary>
        sealed class Req
        {
            public VisualElement Row, Icon;
            public Label Title, Note, Count;
            public Bar Bar;
        }
        readonly Req levelReq, buyReq;

        readonly Label sectionTitle, sectionNote, hint;
        readonly VisualElement reqs;
        /// <summary>To the Shop, on a small ribbon: gold while the rank can be bought, else dark (".off").</summary>
        readonly Button shop;
        readonly VisualElement shopRibbon;
        long stamp;

        public RankBar(Game game, SkillDef skill, System.Action<VisualElement> openShop)
        {
            this.openShop = openShop;
            this.game = game;
            this.skill = skill;
            Root = Ui.Div("rank-bar");
            Available = skill.HasRanks;
            if (!Available) return;

            // Root is a hidden holder in the skill header; the Ranks icon lends Body to its popup (SkillPanel.Lend).
            var body = Body = Ui.Div("rank-body");
            Root.Add(body);
            Subtitle = Ui.Text("", "rank-subtitle");

            var track = Ui.Div("rank-track");
            for (int i = 0; i < skill.Ranks.Count; i++) track.Add(BuildStep(skill.Ranks[i], i));
            body.Add(track);

            var section = Banner.Section("Next", out sectionNote, "rank-section");
            foreach (var c in section.Children()) { sectionTitle = c as Label; break; } // its GOLD CAPS title
            body.Add(section);

            reqs = Ui.Div("rank-reqs");
            levelReq = BuildReq(Art.Skill(skill.Id), true);
            buyReq = BuildReq(null, false);
            body.Add(reqs);

            var foot = Ui.Div("row", "rank-foot");
            hint = Ui.Text("", "rank-hint");
            foot.Add(hint);
            shop = Ui.Btn("SEE IT IN THE SHOP", () => this.openShop(shop));
            shopRibbon = Banner.Ribbon(shop, "small", "rank-ribbon");
            foot.Add(shopRibbon);
            body.Add(foot);
        }

        /// <summary>A rank's tile: its portrait between two arms of the track line (a link before it, shown in
        /// portrait where the track runs down), then its name on a plank and what it does.</summary>
        VisualElement BuildStep(RankDef r, int i)
        {
            var s = new Step();
            var wrap = Ui.Div("rank-step-wrap");
            s.Link = Ui.Div("rank-link");
            if (i == 0) s.Link.AddToClassList("none");
            wrap.Add(s.Link);

            var tile = s.Tile = Ui.Div("rank-tile");
            var col = Ui.Div("rank-port-col");
            s.ArmIn = Ui.Div("rank-arm", "in");
            if (i == 0) s.ArmIn.AddToClassList("none");
            col.Add(s.ArmIn);
            s.Portrait = Banner.Portrait(Art.Sprite(Picture(skill, r), 0, r.Name), r.Index == 0 ? "START" : "LV " + r.Level, out s.Tag, "rank-portrait");
            s.Tag.AddToClassList("small");
            s.Portrait.Add(Banner.Diamond("rank-diamond"));
            var lockBox = Ui.Div("rank-lock");
            lockBox.Add(Art.Sprite(Art.Load("Ui", "lock"), 0, "Locked", "rank-lock-img"));
            s.Portrait.Add(lockBox);
            col.Add(s.Portrait);
            s.ArmOut = Ui.Div("rank-arm", "out");
            if (i == skill.Ranks.Count - 1) s.ArmOut.AddToClassList("none");
            col.Add(s.ArmOut);
            tile.Add(col);

            var info = Ui.Div("rank-info");
            info.Add(Banner.Plank(r.Name, true, "rank-plank"));
            info.Add(Ui.Text(r.About ?? "", "rank-about"));
            tile.Add(info);
            HoverCard.Hint(tile, r.Name + ": " + r.About + (r.Index > 0 ? "\nNeeds " + skill.Name + " " + r.Level + ": " + Ranks.HowTo(r) + "." : ""));
            wrap.Add(tile);
            steps.Add(s);
            return wrap;
        }

        Req BuildReq(Texture2D icon, bool bar)
        {
            var q = new Req();
            q.Row = Ui.Div("row", "rank-req");
            q.Icon = Art.Slot(0);
            if (icon != null) Art.Set(q.Icon, icon);
            q.Row.Add(Banner.Well(q.Icon, "rank-req-well"));
            var col = Ui.Div("rank-req-col");
            q.Title = Ui.Text("", "rank-req-title");
            q.Note = Ui.Text("", "rank-req-note");
            col.Add(q.Title);
            col.Add(q.Note);
            if (bar)
            {
                q.Bar = new Bar("rank-req-bar").Ease();
                col.Add(q.Bar);
            }
            q.Row.Add(col);
            q.Count = Ui.Text("", "rank-req-count");
            q.Row.Add(q.Count);
            var mark = Ui.Div("rank-req-mark");
            mark.Add(Art.Sprite(Art.Load("Ui", "icon_success"), 0, "Done", "rank-mark-ok"));
            mark.Add(Art.Sprite(Art.Load("Ui", "lock"), 0, "Not yet", "rank-mark-no"));
            q.Row.Add(mark);
            reqs.Add(q.Row);
            return q;
        }

        public void Refresh()
        {
            if (!Available) return;
            var st = game.State;
            int rank = game.Rank(skill.Id);
            var nextRank = Ranks.Next(game.Content, st, skill.Id);
            double xp = st.Skill(skill.Id).Xp;
            var sig = new Stamp().Add(rank).Add((long)xp);
            long price = nextRank != null ? Ranks.Price(st, nextRank) : 0;
            sig = sig.Add(System.Math.Min(st.Coins, price));
            if (!sig.Changed(ref stamp)) return;

            bool ready = nextRank != null && Ranks.Buyable(game.Content, st, skill.Id);
            for (int i = 0; i < steps.Count; i++)
            {
                var s = steps[i];
                s.Tile.EnableInClassList("reached", i <= rank);
                s.Tile.EnableInClassList("current", i == rank);
                s.Tile.EnableInClassList("next", i == rank + 1);
                s.Tile.EnableInClassList("locked", i > rank);
                s.Portrait.EnableInClassList("picked", i == rank); // the ◆ above its tag
                s.Tag.EnableInClassList("off", i > rank + 1);
                s.Tag.EnableInClassList("dim", i == rank + 1);
                // The line lights up to the ranks you hold; the leg to the next one glows while it can be bought.
                Leg(s.ArmIn, i, rank, ready);
                Leg(s.Link, i, rank, ready);
                Leg(s.ArmOut, i + 1, rank, ready);
            }

            var current = skill.Ranks[rank];
            Root.EnableInClassList("ready", ready);
            Body.EnableInClassList("rank-ready", ready);
            Subtitle.EnableInClassList("ready", ready);
            if (nextRank == null)
            {
                Ui.SetText(Subtitle, "Rank " + (rank + 1) + " of " + skill.Ranks.Count + "  ·  " + current.Name + ", the top rank");
                Ui.SetText(sectionTitle, "TOP RANK");
                Ui.SetText(sectionNote, "");
                Ui.Show(reqs, false);
                Ui.Show(shopRibbon, false);
                Ui.SetText(hint, "You are " + Format.Article(current.Name) + ": there is no rank above it.");
                hint.EnableInClassList("ready", false);
                return;
            }

            Ui.SetText(Subtitle, "Rank " + (rank + 1) + " of " + skill.Ranks.Count + "  ·  " + current.Name
                + (ready ? "  ·  " + nextRank.Name + " ready to buy" : ""));
            Ui.SetText(sectionTitle, "NEXT  ·  " + nextRank.Name.ToUpperInvariant());
            Ui.Show(reqs, true);
            // Level: an XP bar from the rank before it.
            int level = st.Level(skill.Id);
            bool levelOk = level >= nextRank.Level;
            double from = XpTable.XpForLevel(current.Level), to = XpTable.XpForLevel(nextRank.Level);
            Ui.SetText(levelReq.Title, skill.Name + " level " + nextRank.Level);
            Ui.SetText(levelReq.Note, levelOk ? "Reached" : Format.Compact((long)System.Math.Ceiling(to - xp)) + " XP to go");
            levelReq.Bar.Set(levelOk ? 1 : to > from ? (xp - from) / (to - from) : 0);
            Ui.Show(levelReq.Bar, !levelOk);
            SetCount(levelReq, level + " / " + nextRank.Level, levelOk);

            // What the Shop sells it as: a Mine Cart, or the rank itself, and the coins for it.
            bool rich = st.Coins >= price;
            Art.Set(buyReq.Icon, Picture(skill, nextRank));
            Ui.SetText(buyReq.Title, nextRank.Thing ?? nextRank.Name + " rank");
            Ui.SetText(buyReq.Note, price > 0 ? "Sold in the Shop" : "You already made one: it's free in the Shop");
            SetCount(buyReq, price > 0 ? Format.Compact(st.Coins) + " / " + Format.Compact(price) : "Free", rich);

            int left = (levelOk ? 0 : 1) + (rich ? 0 : 1);
            Ui.SetText(sectionNote, left == 0 ? "all met" : left + " to go");
            Ui.SetText(hint, ready ? "Ready! Buy it to become " + Format.Article(nextRank.Name) + "."
                : !levelOk ? "Reach level " + nextRank.Level + (rich ? "" : " and save " + Format.Compact(price) + " coins") + "." : "Save " + Format.Compact(price) + " coins.");
            hint.EnableInClassList("ready", ready);

            Ui.Show(shopRibbon, true);
            shop.EnableInClassList("btn-primary", ready);
            shop.EnableInClassList("btn-secondary", !ready);
            shopRibbon.EnableInClassList("off", !ready);
        }

        /// <summary>A piece of the track line leading into rank <paramref name="to"/>: lit once it's held, "ready"
        /// while it's the next one and can be bought.</summary>
        static void Leg(VisualElement e, int to, int rank, bool ready)
        {
            e.EnableInClassList("lit", to <= rank);
            e.EnableInClassList("ready", to == rank + 1 && ready);
        }

        static void SetCount(Req q, string text, bool ok)
        {
            Ui.SetText(q.Count, text);
            q.Row.EnableInClassList("met", ok);
        }

        /// <summary>A rank's picture: the first rank is the skill itself; later ones show what the Shop sells them as (a
        /// logging camp), else a stack of coins.</summary>
        public static Texture2D Picture(SkillDef skill, RankDef r)
        {
            return r.ThingId != null ? Art.Item(r.ThingId) : r.Index > 0 ? Art.Item(ItemIds.Coins) : Art.Skill(skill.Id);
        }

        /// <summary>Whether the next rank can be bought now (lit gold).</summary>
        public bool Ready { get { return Available && Root.ClassListContains("ready"); } }
    }
}
