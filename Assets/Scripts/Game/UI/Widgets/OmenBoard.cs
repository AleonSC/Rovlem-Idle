using System;
using System.Collections.Generic;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Divination's Omens group on top of the wisps (Omens.cs): the omens that wait to come true, each with Hold / Let it
    /// come, then a card per omen with what it does, what a reading takes and how far it is. Folded, its bar shows the waiting
    /// omens' signs. The bar is a node group's (skills.uss), the rest divination.uss.
    /// </summary>
    public sealed class OmenBoard
    {
        public readonly VisualElement Root;
        /// <summary>The folding header (the panel puts a blurred backdrop behind it, and behind each of <see cref="CardRoots"/>).</summary>
        public readonly VisualElement Head;
        readonly Game game;
        readonly VisualElement body, countFill;
        readonly Label countNums;
        readonly List<Card> cards = new List<Card>();
        readonly VisualElement[] headSigns = new VisualElement[Omens.MaxWaiting];
        readonly Wait[] waits = new Wait[Omens.MaxWaiting];
        const string FoldKey = "fold." + Omens.SkillId + "/" + Omens.Group;
        const float CardGap = 10, TwoColumns = 620, ThreeColumns = 1000; // the cards' side margins, and the widths that fit 2 and 3
        long waitStamp;

        sealed class Wait
        {
            public VisualElement Root, Icon, Ring, Words;
            public Label Name, State, None;
            public Button Hold;
            public NodeDef Omen;
        }

        sealed class Card
        {
            public NodeDef Node;
            public VisualElement Root, Sprite, Status;
            public Button Queue;
            public Label Time, Xp, BarText, BarLeft;
            public Bar Bar;
            public readonly List<Label> Needs = new List<Label>();
            public long Stamp;
        }

        /// <param name="click">A card was clicked: read that omen (or give the reading a hand).</param>
        /// <param name="queue">"+ Queue" was clicked.</param>
        public OmenBoard(Game game, Action<NodeDef> click, Action<NodeDef> queue)
        {
            this.game = game;
            var omens = Omens.All(game.Content);
            Root = Ui.Div("node-group", "omen-group");
            Head = Banner.DimCard("row", "node-group-head");
            Head.Add(Art.Sprite(Art.Load("Ui", "chevron_right"), 0, ">", "node-group-caret"));
            Head.Add(Banner.Frame(Art.Sprite(Art.Node(omens[omens.Count - 1]), 0, Omens.Group, "icon-small"), "node-group-frame"));
            Head.Add(Ui.Text(Omens.Group.ToUpperInvariant(), "node-group-title"));
            var count = Ui.Div("row", "node-group-count");
            var bar = Ui.Div("node-group-count-bar");
            bar.Add(countFill = Ui.Div("node-group-count-fill"));
            count.Add(bar);
            count.Add(countNums = Ui.Text("", "node-group-count-nums"));
            count.Add(Ui.Text("WAITING", "node-group-count-word"));
            Head.Add(count);
            var signs = Ui.Div("row", "omen-head-signs");
            for (int i = 0; i < headSigns.Length; i++) signs.Add(headSigns[i] = Art.Slot(0, "omen-head-sign"));
            Head.Add(signs);
            Head.Add(Ui.Div("node-group-rule"));
            Root.Add(Head);

            body = Ui.Div("node-group-grid", "omen-grid");
            var row = Ui.Div("omen-waits");
            for (int i = 0; i < waits.Length; i++) row.Add((waits[i] = NewWait()).Root);
            Ui.MarkEnds(row);
            body.Add(row);
            var list = Ui.Div("omen-cards");
            foreach (var n in omens)
            {
                var card = NewCard(n, click, queue);
                cards.Add(card);
                list.Add(card.Root);
            }
            list.RegisterCallback<GeometryChangedEvent>(e => Fit(list));
            body.Add(list);
            Root.Add(body);
            FoldMotion.Bind(Root, Head, body, FoldKey, true);
        }

        public IEnumerable<VisualElement> CardRoots { get { foreach (var c in cards) yield return c.Root; } }

        /// <summary>Two or three cards share the row; portrait leaves them to USS (one full-width column).</summary>
        static void Fit(VisualElement list)
        {
            float w = list.contentRect.width;
            if (float.IsNaN(w) || w <= 0) return;
            bool portrait = false;
            for (var p = list.parent; p != null; p = p.parent) if (p.ClassListContains("portrait")) { portrait = true; break; }
            int cols = w >= ThreeColumns ? 3 : w >= TwoColumns ? 2 : 1;
            foreach (var c in list.Children())
            {
                if (portrait) c.style.width = StyleKeyword.Null;
                else c.style.width = (float)Math.Floor(w / cols - CardGap);
            }
        }

        Wait NewWait()
        {
            var w = new Wait { Root = Ui.Div("row", "omen-wait") };
            w.Root.Add(w.Icon = Art.Slot(0, "omen-wait-icon"));
            HoverCard.Attach(w.Icon, () => w.Omen != null ? new HoverRef(WikiKind.Node, w.Omen.Id) : new HoverRef());
            w.Root.Add(w.Ring = Ui.Div("omen-wait-ring"));
            w.Words = Ui.Div("omen-wait-words");
            w.Words.Add(w.Name = Ui.Text("", "omen-wait-name"));
            w.Words.Add(w.State = Ui.Text("", "omen-wait-state"));
            w.Root.Add(w.Words);
            w.Root.Add(w.None = Ui.Text("Room for one more omen", "omen-wait-none"));
            w.Hold = Ui.Btn("Hold", () => { if (w.Omen != null) game.HoldOmen(w.Omen.Id, !game.OmenHeld(w.Omen)); }, "btn-ghost", "btn-small", "omen-hold");
            HoverCard.Hint(w.Hold, "Held back, an omen waits until you let it come");
            w.Root.Add(w.Hold);
            return w;
        }

        Card NewCard(NodeDef n, Action<NodeDef> click, Action<NodeDef> queue)
        {
            var c = new Card { Node = n, Root = Banner.Card("card", "node-card", "omen-card") };
            Ui.OnClick(c.Root, e => click(n));
            var art = Ui.Div("omen-art");
            art.style.borderRightColor = Theme.Skill(n.SkillId);
            art.Add(SkillPanel.PlacePicture(n, "omen-sky"));
            art.Add(c.Sprite = HoverCard.Attach(Art.Sprite(Art.Node(n), 0, n.Name, "omen-sprite"), WikiKind.Node, n.Id));
            var corner = Ui.Div("node-corner");
            corner.Add(Ui.LevelBadge(n.LevelRequired));
            art.Add(corner);
            c.Root.Add(art);

            var words = Ui.Div("omen-body");
            var title = Ui.Div("row", "omen-title-row");
            title.Add(HoverCard.Attach(Ui.Text(n.Name, "omen-title"), WikiKind.Node, n.Id));
            c.Status = Ui.Div("row", "node-status", "omen-status", "hidden");
            c.Status.Add(Banner.Gem("node-status-gem"));
            c.Status.Add(Ui.Text("READING", "node-status-text"));
            title.Add(c.Status);
            c.Queue = Ui.Btn("+ Queue", null, "btn-ghost", "btn-small", "omen-queue");
            Ui.OnClick(c.Queue, e => { e.StopPropagation(); queue(n); });
            title.Add(c.Queue);
            words.Add(title);
            words.Add(Ui.Text(n.Omen.Does, "omen-does"));

            var cost = Ui.Div("row", "omen-cost");
            foreach (var use in n.Inputs)
            {
                var need = Ui.Div("row", "omen-need");
                need.Add(ItemIcon.Plain(game.Content.Item(use.ItemId), use.ItemId, "omen-need-icon"));
                var many = Ui.Text("x " + use.Count, "omen-need-n");
                c.Needs.Add(many);
                need.Add(many);
                HoverCard.Attach(need, WikiKind.Item, use.ItemId);
                cost.Add(need);
            }
            cost.Add(Ui.Div("omen-gap"));
            cost.Add(Stat("icon_time", "icon-time", "action-timer-time", out c.Time));
            cost.Add(Stat("icon_xp", "icon-xp", "action-timer-xp", out c.Xp));
            words.Add(cost);

            c.Bar = new Bar("omen-bar").Ease();
            var over = Ui.Div("row", "omen-bar-row");
            over.Add(c.BarText = Ui.Text("", "omen-bar-text"));
            over.Add(c.BarLeft = Ui.Text("", "omen-bar-left"));
            c.Bar.Add(over);
            words.Add(c.Bar);
            c.Root.Add(words);
            return c;
        }

        static VisualElement Stat(string icon, string cls, string textClass, out Label text)
        {
            var s = Ui.Div("action-timer-stat", "omen-stat");
            s.Add(Art.Sprite(Art.Load("Ui", icon), 0, "", "action-timer-icon", cls));
            s.Add(text = Ui.Text("", textClass));
            return s;
        }

        /// <summary>A reading was done: the omen's sign gives a little.</summary>
        public void Hit(string nodeId) { foreach (var c in cards) if (c.Node.Id == nodeId) Ui.Pulse(c.Sprite, "chop", 0.09f); }

        /// <summary>Opens the group for a jump to an omen's card and flashes it; the card, or null if it isn't one.</summary>
        public VisualElement Focus(string nodeId)
        {
            foreach (var c in cards)
            {
                if (c.Node.Id != nodeId) continue;
                FoldMotion.Set(Root, body, true);
                var r = c.Root;
                r.AddToClassList("just-unlocked");
                Ui.Pulse(r, "unlock-bounce", 0.18f);
                UiRoot.After(2.5f, () => r.RemoveFromClassList("just-unlocked"));
                return r;
            }
            return null;
        }

        public void Refresh(bool statsChanged, SkillAction doing)
        {
            Root.EnableInClassList("tutorial-hidden", Tutorial.Active(game.State));
            Root.EnableInClassList("active", doing != null && doing.Node.Omen != null);
            RefreshWaits();
            foreach (var c in cards) RefreshCard(c, statsChanged, doing);
        }

        void RefreshWaits()
        {
            var st = game.State;
            var stamp = new Stamp().Add(st.OmenLeft.Count);
            foreach (var c in cards) stamp = stamp.Add(game.OmenUsesLeft(c.Node)).Add(game.OmenHeld(c.Node));
            if (!stamp.Changed(ref waitStamp)) return;
            var ready = game.OmensWaiting();
            Ui.SetText(countNums, ready.Count + " / " + Omens.MaxWaiting);
            countFill.style.width = Length.Percent(100f * ready.Count / Omens.MaxWaiting);
            for (int i = 0; i < waits.Length; i++)
            {
                var w = waits[i];
                var n = w.Omen = i < ready.Count ? ready[i] : null;
                bool held = n != null && game.OmenHeld(n);
                w.Root.EnableInClassList("held", held);
                w.Root.EnableInClassList("empty", n == null);
                Ui.Show(w.Icon, n != null);
                Ui.Show(w.Words, n != null);
                Ui.Show(w.Hold, n != null);
                Ui.Show(w.Ring, n == null);
                Ui.Show(w.None, n == null);
                Ui.Show(headSigns[i], n != null);
                if (n == null) continue;
                Art.Set(w.Icon, Art.Node(n));
                Art.Set(headSigns[i], Art.Node(n));
                int left = game.OmenUsesLeft(n);
                Ui.SetText(w.Name, Omens.ShortName(n));
                Ui.SetText(w.State, held ? "HELD BACK" : left < n.Omen.Uses ? left + " " + n.Omen.UsesWord.ToUpperInvariant() + " LEFT" : n.Omen.Waits.ToUpperInvariant());
                Ui.SetText(w.Hold, held ? "Let it come" : "Hold");
            }
        }

        void RefreshCard(Card c, bool statsChanged, SkillAction doing)
        {
            var n = c.Node;
            bool active = doing != null && doing.Node == n, able = game.HasInputs(n);
            int read = game.OmenReadings(n), ready = game.OmenUsesLeft(n);
            if (!(new Stamp().Add(active).Add(able).Add(read).Add(ready).Add(game.State.OmenLeft.Count).Changed(ref c.Stamp) | statsChanged)) return;
            string rankLock = game.NodeLockReason(n);
            bool locked = rankLock != null, done = ready > 0;
            c.Root.EnableInClassList("locked", locked);
            c.Root.EnableInClassList("active", active);
            c.Root.EnableInClassList("charged", done);
            Ui.Show(c.Status, active);
            Ui.Show(c.Queue, !locked && !active && !done);
            for (int i = 0; i < c.Needs.Count; i++) c.Needs[i].EnableInClassList("short", !locked && !done && !game.State.Bank.Has(n.Inputs[i].ItemId, n.Inputs[i].Count));
            double each = game.CrewSeconds(n);
            Ui.SetText(c.Time, Format.Seconds(each));
            Ui.SetText(c.Xp, "+" + Format.Whole(game.XpPerAction(n)) + " xp");
            c.Bar.Set(done ? 1 : (double)read / n.Omen.Readings);
            c.Bar.EnableInClassList("done", done);
            Ui.SetText(c.BarText, locked ? rankLock.Replace("Requires Divination level", "Requires level").ToUpperInvariant() : done ? "CHARGED" : read + " / " + n.Omen.Readings + " READINGS");
            Ui.SetText(c.BarLeft, locked || done ? "" : Format.Duration(Math.Ceiling((n.Omen.Readings - read) * each)) + (read > 0 ? " left" : ""));
        }
    }
}
