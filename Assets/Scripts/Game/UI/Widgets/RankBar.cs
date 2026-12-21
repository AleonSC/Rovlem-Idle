using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// A skill's career (Ranks.cs), shown in a popup from the skill header's Ranks icon (lit gold while a claim is ready).
    /// Banner look: the ranks as a track of portraits (level tag on top, name on a plank, what the rank does under it),
    /// joined by a gold line that lights up to the ranks you hold; then a "NEXT · PRACTITIONER" checklist (the level with
    /// an XP bar, the workplace from another skill, the guild fee), each row with have / need and a check or a lock;
    /// then a hint and the Claim ribbon. The item row has "Make in Smithing" (the maker's icon; "Train Smithing" and a bar toward the recipe's
    /// level while that skill is too low), which goes to the recipe (mockups/rank-clarity B). Portrait stacks the track as a ladder (portrait.uss). Hidden for skills
    /// without ranks (combat).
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
        readonly Toasts toasts;

        /// <summary>The recipe that makes the next rank's item: <see cref="Ranks.Maker"/> scans every node of every skill,
        /// so it's looked up once per item, not every frame.</summary>
        NodeDef MakerOf(string itemId)
        {
            if (itemId != makerItem) { makerItem = itemId; makerNode = Ranks.Maker(game.Content, itemId); }
            return makerNode;
        }
        string makerItem;
        NodeDef makerNode;
        /// <summary>"Make in Smithing": go to the recipe of the next rank's item (SkillPanel closes the popup and jumps).</summary>
        readonly System.Action<NodeDef, VisualElement> makeIt;
        readonly Button makeBtn;
        readonly VisualElement makeIcon;
        readonly Label makeLabel;
        NodeDef maker;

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
        readonly Req levelReq, itemReq, feeReq;

        readonly Label sectionTitle, sectionNote, hint;
        readonly VisualElement reqs;
        readonly Button claim;
        /// <summary>Claim on a small gold ribbon: its tails show only while the claim is ready (".ready").</summary>
        readonly VisualElement claimRibbon;
        long stamp;

        public RankBar(Game game, SkillDef skill, Toasts toasts, System.Action<NodeDef, VisualElement> makeIt)
        {
            this.makeIt = makeIt;
            this.game = game;
            this.skill = skill;
            this.toasts = toasts;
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
            itemReq = BuildReq(null, true);
            // Ui.IconTextBtn's layout, with the maker skill's icon (set in Refresh) in place of a Ui icon.
            makeBtn = Ui.Btn("", () => { if (maker != null && this.makeIt != null) this.makeIt(maker, makeBtn); }, "btn-small", "btn-icon-text", "rank-make-btn");
            makeIcon = Art.Sprite(Art.Skill(skill.Id), 0, "Make", "btn-icon-img");
            makeBtn.Add(makeIcon);
            makeLabel = Ui.Text("", "btn-icon-label");
            makeBtn.Add(makeLabel);
            itemReq.Row.Insert(itemReq.Row.IndexOf(itemReq.Count), makeBtn);
            feeReq = BuildReq(Art.Item(ItemIds.Coins), false);
            Ui.SetText(feeReq.Title, "Guild fee");
            Ui.SetText(feeReq.Note, "Paid when you claim");
            body.Add(reqs);

            var foot = Ui.Div("row", "rank-foot");
            hint = Ui.Text("", "rank-hint");
            foot.Add(hint);
            claim = Ui.Btn("CLAIM", Claim, "rank-claim");
            claimRibbon = Banner.Ribbon(claim, "small", "rank-ribbon");
            foot.Add(claimRibbon);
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
            s.Portrait = Banner.Portrait(Art.Sprite(Icon(r), 0, r.Name), r.Index == 0 ? "START" : "LV " + r.Level, out s.Tag, "rank-portrait");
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
            HoverCard.Hint(tile, r.Name + ": " + r.About + (r.Index > 0 ? "\nNeeds " + skill.Name + " " + r.Level + " and " + Cost(r) + "." : ""));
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
            if (nextRank != null && nextRank.WorkplaceId != null)
            {
                sig = sig.Add(st.Bank.Count(nextRank.WorkplaceId));
                var m = MakerOf(nextRank.WorkplaceId);
                if (m != null) sig = sig.Add((long)st.Skill(m.SkillId).Xp);
            }
            if (nextRank != null && nextRank.Fee > 0) sig = sig.Add(System.Math.Min(st.Coins, nextRank.Fee));
            if (!sig.Changed(ref stamp)) return;

            string why = nextRank == null ? "top" : game.CanClaimRank(skill.Id);
            bool ready = why == null;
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
                // The line lights up to the ranks you hold; the leg to the next one glows while it can be claimed.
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
                Ui.Show(claimRibbon, false);
                Ui.SetText(hint, "You are " + Format.Article(current.Name) + ": there is no rank above it.");
                hint.EnableInClassList("ready", false);
                return;
            }

            Ui.SetText(Subtitle, "Rank " + (rank + 1) + " of " + skill.Ranks.Count + "  ·  " + current.Name
                + (ready ? "  ·  " + nextRank.Name + " ready to claim" : ""));
            Ui.SetText(sectionTitle, "NEXT  ·  " + nextRank.Name.ToUpperInvariant());
            Ui.Show(reqs, true);
            var todo = new List<string>();
            int met = 0, total = 0;

            // Level: an XP bar from the rank before it.
            int level = st.Level(skill.Id);
            bool levelOk = level >= nextRank.Level;
            double from = XpTable.XpForLevel(current.Level), to = XpTable.XpForLevel(nextRank.Level);
            Ui.SetText(levelReq.Title, skill.Name + " level " + nextRank.Level);
            Ui.SetText(levelReq.Note, levelOk ? "Reached" : Format.Compact((long)System.Math.Ceiling(to - xp)) + " XP to go");
            levelReq.Bar.Set(levelOk ? 1 : to > from ? (xp - from) / (to - from) : 0);
            Ui.Show(levelReq.Bar, !levelOk);
            SetCount(levelReq, level + " / " + nextRank.Level, levelOk);
            total++; if (levelOk) met++; else todo.Add("reach level " + nextRank.Level);

            // Workplace: an item made by another skill, used up.
            Ui.Show(itemReq.Row, nextRank.WorkplaceId != null);
            if (nextRank.WorkplaceId != null)
            {
                long have = st.Bank.Count(nextRank.WorkplaceId);
                string name = game.Content.ItemName(nextRank.WorkplaceId);
                Art.Set(itemReq.Icon, Art.Item(nextRank.WorkplaceId));
                Ui.SetText(itemReq.Title, name);
                maker = MakerOf(nextRank.WorkplaceId);
                var makerSkill = maker != null ? game.Content.Skill(maker.SkillId) : null;
                string made = "another skill makes it";
                bool tooLow = false;
                if (makerSkill != null)
                {
                    int at = st.Level(makerSkill.Id);
                    tooLow = at < maker.LevelRequired;
                    made = "Made with " + makerSkill.Name + " " + maker.LevelRequired + (tooLow ? " <color=#{c}><b>(you: " + at + ")</b></color>" : "");
                    // "Make in Smithing", or "Train Smithing" with a bar toward the recipe's level while it's out of reach.
                    Art.Set(makeIcon, Art.Skill(makerSkill.Id));
                    Ui.SetText(makeLabel, (tooLow ? "Train " : "Make in ") + makerSkill.Name);
                    HoverCard.Hint(makeBtn, (tooLow ? "Go to " : "Make it: go to ") + "the " + name + " recipe in " + makerSkill.Name
                        + (tooLow ? " (opens at level " + maker.LevelRequired + ")" : ""));
                    if (tooLow && have == 0)
                    {
                        double need = XpTable.XpForLevel(maker.LevelRequired);
                        itemReq.Bar.Set(need > 0 ? st.Skill(makerSkill.Id).Xp / need : 0);
                    }
                }
                Ui.Show(itemReq.Bar, tooLow && have == 0);
                RichColour.Set(itemReq.Note, (have > 0 ? "In your bank" : made) + "  ·  used up when you claim", RichColour.Bad);
                Ui.Show(makeBtn, have == 0 && makerSkill != null);
                SetCount(itemReq, Format.Compact(have) + " / 1", have > 0);
                total++; if (have > 0) met++; else todo.Add("bring " + Format.Article(name));
            }

            // Guild fee: coins.
            Ui.Show(feeReq.Row, nextRank.Fee > 0);
            if (nextRank.Fee > 0)
            {
                bool rich = st.Coins >= nextRank.Fee;
                SetCount(feeReq, Format.Compact(st.Coins) + " / " + Format.Compact(nextRank.Fee), rich);
                total++; if (rich) met++; else todo.Add("save " + Format.Compact(nextRank.Fee) + " coins");
            }

            Ui.SetText(sectionNote, met == total ? "all met" : (total - met) + " to go");
            string doText = todo.Count > 0 ? string.Join(", ", todo.ToArray()) : null;
            Ui.SetText(hint, ready ? "Ready! Claim to become " + Format.Article(nextRank.Name) + "."
                : doText != null ? char.ToUpperInvariant(doText[0]) + doText.Substring(1) + "." : why);
            hint.EnableInClassList("ready", ready);

            Ui.Show(claimRibbon, true);
            Ui.SetText(claim, "CLAIM " + nextRank.Name.ToUpperInvariant());
            claim.SetEnabled(ready);
            claim.EnableInClassList("ready", ready);
            claim.EnableInClassList("btn-primary", ready);
            claim.EnableInClassList("btn-secondary", !ready);
            claimRibbon.EnableInClassList("ready", ready);
            claimRibbon.EnableInClassList("off", !ready);
            HoverCard.Hint(claim, ready ? "Become " + Format.Article(nextRank.Name) + ": costs " + Cost(nextRank) : why);
        }

        /// <summary>A piece of the track line leading into rank <paramref name="to"/>: lit once it's held, "ready"
        /// while it's the next one and can be claimed.</summary>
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

        /// <summary>A rank's picture: the first rank is the skill itself; later ones show their workplace (a logging
        /// camp) or the fee's coins.</summary>
        public Texture2D Icon(RankDef r)
        {
            return r.WorkplaceId != null ? Art.Item(r.WorkplaceId) : r.Fee > 0 ? Art.Item(ItemIds.Coins) : Art.Skill(skill.Id);
        }

        /// <summary>Whether the next rank can be claimed now (lit gold).</summary>
        public bool Ready { get { return Available && Root.ClassListContains("ready"); } }

        /// <summary>"a Logging Camp (used up)", "an Altar (used up)", "a 25K coin guild fee".</summary>
        string Cost(RankDef r)
        {
            var parts = new List<string>();
            if (r.WorkplaceId != null) parts.Add(Format.Article(game.Content.ItemName(r.WorkplaceId)) + " (used up)");
            if (r.Fee > 0) parts.Add("a " + Format.Compact(r.Fee) + " coin guild fee");
            return string.Join(" and ", parts.ToArray());
        }

        void Claim()
        {
            string why;
            if (!game.ClaimRank(skill.Id, out why)) { toasts.Show(why, "toast-danger"); return; }
            stamp = 0;
            Ui.Pulse(Body, "pulse", 0.3f);
        }
    }
}
