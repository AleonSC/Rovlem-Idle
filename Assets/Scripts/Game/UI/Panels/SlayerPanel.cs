using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The Slayer page (Game.Slayer.cs): a wooden board of wanted posters. The big one is the task you're on (how far, how
    /// long, what it pays, Hunt); beside it hang the posters to pick the next from. Right, what points buy and the tally;
    /// below, what each Slayer level opens. The place the task sends you to shows behind it all
    /// (<see cref="CombatBackdrop"/>). mockups/slayer.
    /// </summary>
    public sealed class SlayerPanel : Panel
    {
        /// <summary>Narrower than this (panel px) the shop goes under the board instead of beside it.</summary>
        const float NarrowBelow = 1080f, TightBelow = 1290f;

        readonly Game game;
        readonly Toasts toasts;
        readonly Action watch;
        readonly CombatBackdrop scene;
        readonly VisualElement headRight, headCol, totals, closed, cols, current, next;
        readonly Label closedText, level, xp, xpOf, points, pointsOf;
        readonly Bar xpBar;
        readonly Carousel scroll;

        /// <summary>A poster's parts that follow your stats and progress; the paper itself is only rebuilt when the board changes.</summary>
        sealed class Poster
        {
            public SlayerTask Task;
            public Label Time, Xp;
            /// <summary>The current one only.</summary>
            public Label Done;
            public Bar Bar;
            public VisualElement Hunt, Hunting;
            public Label Tag;
        }

        /// <summary>A row of the shop: Why is null when it can be bought now, Owned hides the price for good.</summary>
        sealed class Offer
        {
            public Button Buy;
            public Label Tag;
            public Func<string> Why;
            public Func<bool> Owned;
        }

        readonly List<Poster> posters = new List<Poster>();
        readonly List<Offer> offers = new List<Offer>();
        readonly List<KeyValuePair<SlayerUnlock, VisualElement>> steps = new List<KeyValuePair<SlayerUnlock, VisualElement>>();
        readonly List<KeyValuePair<Label, Func<double>>> tally = new List<KeyValuePair<Label, Func<double>>>();
        Label tornNote;
        readonly Action estimate;
        bool portrait;
        int gear = 1;
        long boardStamp = -1, timeStamp = -1, xpStamp = -1, pointStamp = -1, tallyStamp = -1, levelStamp = -1;

        /// <param name="watch">Opens the Combat page (Watch, while hunting).</param>
        public SlayerPanel(Game game, Toasts toasts, Action watch) : base("panel", "slayer-panel")
        {
            this.game = game;
            this.toasts = toasts;
            this.watch = watch;
            estimate = Estimate;

            var behind = Ui.Div("slayer-scene");
            behind.pickingMode = PickingMode.Ignore;
            Root.Add(behind);
            scene = new CombatBackdrop(behind);

            VisualElement left;
            Root.Add(Banner.Head(Art.Sprite(Art.Skill(SkillIds.Slayer), 0, "Slayer"), "Slayer", out left, out headRight, out headCol));
            level = Banner.Tag("");
            left.Add(level);
            totals = Ui.Div("row", "slayer-totals");
            var xpBox = Banner.DimCard("row", "slayer-total", "slayer-total-xp");
            xpBox.Add(Art.Sprite(Art.Load("Ui", "icon_xp"), 0, "XP", "slayer-total-icon"));
            xp = Ui.Text("", "slayer-total-num");
            xpBox.Add(xp);
            xpOf = Ui.Text("", "slayer-total-of");
            xpBox.Add(xpOf);
            xpBar = new Bar("slayer-total-bar").Ease();
            xpBar.SetColor(Theme.Skill(SkillIds.Slayer));
            xpBox.Add(xpBar);
            totals.Add(xpBox);
            var pointBox = Banner.DimCard("row", "slayer-total");
            pointBox.Add(Art.Sprite(Art.Skill(SkillIds.Slayer), 0, Slayer.PointsName, "slayer-total-icon"));
            points = Ui.Text("", "slayer-total-num");
            pointBox.Add(points);
            pointsOf = Ui.Text(Slayer.PointsName, "slayer-total-of");
            pointBox.Add(pointsOf);
            HoverCard.Hint(pointBox, Slayer.PointsName + ": " + GameRules.SlayerPointsMonster + " for a finished poster, " + GameRules.SlayerPointsDungeon + " for a dungeon's");
            totals.Add(pointBox);
            headRight.Add(totals);

            closed = Ui.Div("slayer-closed");
            closedText = Ui.Text("", "hint");
            closed.Add(closedText);
            Root.Add(closed);

            scroll = new Carousel("panel-scroll", "slayer-scroll");
            cols = Ui.Div("slayer-cols");
            var board = Ui.Div("slayer-board");
            foreach (var edge in new[] { "slayer-rim", "slayer-rim-shade" }) // its wooden frame, and that frame's shadow on the planks
            {
                var e = Ui.Div(edge);
                e.pickingMode = PickingMode.Ignore;
                board.Add(e);
            }
            current = Ui.Div("slayer-current");
            board.Add(current);
            next = Ui.Div("slayer-next");
            board.Add(next);
            cols.Add(board);
            var side = Ui.Div("slayer-side");
            side.Add(BuildShop());
            side.Add(BuildTally());
            cols.Add(side);
            scroll.Add(cols);
            scroll.Add(BuildLevels());
            Root.Add(scroll);

            game.SlayerChanged += OnSlayer;
            game.EquipmentChanged += OnGear;
            game.TalentsChanged += OnGear;
        }

        public override void Unbind()
        {
            game.SlayerChanged -= OnSlayer;
            game.EquipmentChanged -= OnGear;
            game.TalentsChanged -= OnGear;
        }

        void OnSlayer() { timeStamp = pointStamp = tallyStamp = -1; }
        void OnGear() { gear++; }

        public override void OnShow() { boardStamp = timeStamp = pointStamp = tallyStamp = -1; }

        public override void SetPortrait(bool p)
        {
            portrait = p;
            boardStamp = -1;
            scene.SetPortrait(p);
            (p ? headCol : headRight).Add(totals); // no room beside the plank
        }

        // ---------------- The board ----------------

        void BuildBoard()
        {
            var st = game.State.Slayer;
            posters.Clear();
            current.Clear();
            next.Clear();
            BuildCurrent(st.Current);

            next.Add(Ui.Text("NEXT ON THE BOARD", "slayer-next-title"));
            next.Add(Ui.Text(st.Board.Count > 0 ? "Finish this one and the poster marked NEXT is yours" : "Nothing else to hunt yet: open more areas", "slayer-next-note"));
            var row = Ui.Div("slayer-posters");
            var comes = game.SlayerNext();
            for (int i = 0; i < st.Board.Count; i++) row.Add(BuildPoster(st.Board[i], i, st.Board[i] == comes));
            Ui.MarkEnds(row);
            next.Add(row);
        }

        /// <summary>The poster you're on: a big sheet under a pin.</summary>
        void BuildCurrent(SlayerTask t)
        {
            var p = new Poster { Task = t };
            var sheet = Banner.Parchment(0, "slayer-poster", "big");
            sheet.Add(Ui.Text(t.IsDungeon ? "DUNGEON" : "WANTED", "slayer-kicker"));
            sheet.Add(Picture(t));
            var body = Ui.Div("slayer-poster-body");
            body.Add(Ui.Text(Title(t).ToUpperInvariant(), "slayer-name"));
            body.Add(Ui.Text(Place(t), "slayer-place"));
            AddWhy(body, t);
            body.Add(Banner.Rule("slayer-rule"));
            var line = Ui.Div("row", "slayer-line");
            p.Done = Ui.Text("", "slayer-done");
            line.Add(p.Done);
            line.Add(Ui.Text("/ " + Format.Whole(t.Amount) + (t.IsDungeon ? " cleared" : " slain"), "slayer-of"));
            p.Time = Ui.Text("", "slayer-time");
            line.Add(p.Time);
            body.Add(line);
            p.Bar = new Bar("slayer-bar").Ease();
            body.Add(p.Bar);
            var pay = Ui.Div("row", "slayer-pay");
            pay.Add(Pay(Art.Load("Ui", "icon_xp"), "XP", out p.Xp));
            Label pts;
            pay.Add(Pay(Art.Skill(SkillIds.Slayer), Slayer.PointsName, out pts));
            Ui.SetText(pts, "+" + Slayer.Points(t) + " " + Slayer.PointsShort);
            body.Add(pay);
            // Hunt, the main action; while you're at it, Watch and Retreat in its place.
            p.Hunt = Banner.Ribbon(Ui.Btn("HUNT", Hunt, "btn-primary"), "slayer-hunt");
            body.Add(p.Hunt);
            p.Hunting = Ui.Div("row", "slayer-hunting");
            p.Hunting.Add(Ui.Btn("Watch", watch, "btn-secondary", "slayer-btn"));
            p.Hunting.Add(Ui.Btn("Retreat", () => { if (!Ui.TooSoon(clicked)) game.StopAction(); }, "btn-secondary", "slayer-btn", "last"));
            body.Add(p.Hunting);
            sheet.Add(body);
            p.Tag = Banner.Tag("HUNTING", "slayer-flag");
            sheet.Add(p.Tag);
            current.Add(sheet);
            posters.Add(p);
        }

        /// <summary>A poster to pick from: a smaller sheet, a little crooked. Upright phones: a row (picture, words, buttons).</summary>
        VisualElement BuildPoster(SlayerTask t, int i, bool comes)
        {
            var st = game.State.Slayer;
            string id = t.TargetId;
            var p = new Poster { Task = t };
            var sheet = Banner.Parchment(i + 1, "slayer-poster", "small", "tilt-" + i % 3);
            var kicker = Ui.Text(t.IsDungeon ? "DUNGEON" : "WANTED", "slayer-kicker");
            var body = Ui.Div("slayer-poster-body");
            if (!portrait) sheet.Add(kicker);
            sheet.Add(Picture(t));
            if (portrait) body.Add(kicker);
            body.Add(Ui.Text(Title(t), "slayer-name"));
            body.Add(Ui.Text(Place(t) + (t.Done > 0 ? "  ·  " + Format.Whole(t.Done) + " done" : ""), "slayer-place"));
            AddWhy(body, t);
            p.Time = Ui.Text("", "slayer-time");
            body.Add(p.Time);
            var pay = Ui.Div("row", "slayer-pay");
            pay.Add(Pay(Art.Load("Ui", "icon_xp"), "XP", out p.Xp));
            Label pts;
            pay.Add(Pay(Art.Skill(SkillIds.Slayer), Slayer.PointsName, out pts));
            Ui.SetText(pts, Slayer.Points(t).ToString());
            body.Add(pay);
            sheet.Add(body);
            var btns = Ui.Div("slayer-btns");
            bool picked = st.Picked == id;
            var pick = Ui.Btn(picked ? "Picked" : "Pick", () => Say(game.PickPoster(id)), "btn-secondary", "btn-small", "slayer-btn");
            pick.EnableInClassList("selected", picked);
            HoverCard.Hint(pick, picked ? "Comes next. Click to leave it to chance" : "Do this one next");
            btns.Add(pick);
            var swap = Ui.Btn("Swap", () => Say(game.SwapPoster(id)), "btn-ghost", "btn-small", "slayer-btn", "last");
            HoverCard.Hint(swap, "Work on this one now. The one you're on goes up here and keeps its count");
            btns.Add(swap);
            sheet.Add(btns);
            if (comes) sheet.Add(Banner.Tag("NEXT", "slayer-flag"));
            posters.Add(p);
            return sheet;
        }

        /// <summary>Why it's wanted, on the posters that say (<see cref="SlayerReasons"/>).</summary>
        static void AddWhy(VisualElement body, SlayerTask t)
        {
            string why = SlayerReasons.Text(t);
            if (why != null) body.Add(Ui.Text(why, "slayer-why"));
        }

        /// <summary>"80 Trolls" / "Clear it 6 times".</summary>
        string Title(SlayerTask t)
        {
            return t.IsDungeon ? "Clear it " + (t.Amount == 1 ? "once" : t.Amount + " times")
                : Format.Whole(t.Amount) + " " + (t.Amount == 1 ? Slayer.TargetName(game.Content, t.TargetId) : Slayer.Plural(Slayer.TargetName(game.Content, t.TargetId)));
        }

        string Place(SlayerTask t)
        {
            var a = t.IsDungeon ? null : game.Content.AreaOf(t.MonsterId);
            return t.IsDungeon ? game.Content.Dungeon(t.DungeonId).Name : a != null ? a.Name : "";
        }

        /// <summary>Who or what is wanted: the monster on sunk paper, or a view into the dungeon.</summary>
        VisualElement Picture(SlayerTask t)
        {
            var pic = Ui.Div("slayer-pic");
            var d = t.IsDungeon ? game.Content.Dungeon(t.DungeonId) : null;
            pic.EnableInClassList("place", d != null);
            var art = Art.Sprite(d != null ? Art.PlaceView(d.Id) : Art.Monster(t.MonsterId), 0, Slayer.TargetName(game.Content, t.TargetId), "slayer-pic-art");
            if (d == null) HoverCard.Attach(art, WikiKind.Monster, t.MonsterId);
            pic.Add(art);
            return pic;
        }

        static VisualElement Pay(Texture2D icon, string hint, out Label text)
        {
            var e = Ui.Div("row", "slayer-pay-part");
            e.Add(Art.Sprite(icon, 0, hint, "slayer-pay-icon"));
            text = Ui.Text("", "slayer-pay-text");
            e.Add(text);
            return e;
        }

        float clicked = -1;

        void Hunt()
        {
            clicked = Time.unscaledTime; // the second click of a double-click mustn't retreat
            string why;
            if (!game.StartSlayer(out why)) toasts.Show(why, "toast-danger");
        }

        void Say(string why) { if (why != null) toasts.Show(why, "toast-danger"); }

        /// <summary>Times, difficulty and XP on every poster, with your combat gear on (<see cref="Game.PreviewGearSet(string, Action)"/>).</summary>
        void Estimate()
        {
            var c = game.Content;
            var st = game.State;
            foreach (var p in posters)
            {
                var t = p.Task;
                double s = Slayer.SecondsLeft(c, st, t);
                bool never = double.IsInfinity(s) || double.IsNaN(s);
                var threat = Slayer.ThreatOf(c, st, t);
                bool bad = never || threat >= Threat.Hard;
                Ui.SetText(p.Time, never ? "You can't win this yet" : (s < 60 ? "under a minute" : "about " + Format.Minutes((int)Math.Round(s / 60))) + (p.Done != null ? " left" : "") + "  ·  " + threat);
                p.Time.EnableInClassList("bad", bad);
                double each = Slayer.Xp(c, st, t) / t.Amount;
                Ui.SetText(p.Xp, "+" + Format.Whole(each) + (t.IsDungeon ? " a run" : p.Done != null ? " xp a kill" : " each"));
            }
        }

        // ---------------- The shop ----------------

        VisualElement BuildShop()
        {
            var card = Banner.DimCard("slayer-card", "slayer-shop");
            card.Add(Banner.Section("Spend " + Slayer.PointsShort, null));
            var c = game.Content;
            AddOffer(card, Art.Load("Ui", "slayer_fresh"), "Fresh posters", "Three new ones to pick from", GameRules.SlayerRerollPoints,
                game.CanFreshPosters, null, () => Say(game.FreshPosters()));
            tornNote = AddOffer(card, Art.Load("Ui", "slayer_torn"), "Tear one down", "", GameRules.SlayerTearPoints,
                () => game.State.Slayer.Torn.Count > 0 ? null : AnyToTear(), null, OpenTear);
            var charm = c.Item(Slayer.Charm);
            HoverCard.Attach(AddOffer(card, Art.Item(Slayer.Charm), charm.Name,
                "For a pocket: +" + Format.Percent(charm.Equip.SlayerDamage) + " damage to what your poster wants", GameRules.SlayerCharmPoints,
                game.CanBuySlayerCharm, () => game.OwnsSlayerCharm, () =>
                {
                    var why = game.BuySlayerCharm();
                    if (why != null) Say(why);
                    else toasts.Show(charm.Name + " is in your bank: put it in a pocket", "toast-info", null, Art.Item(Slayer.Charm), 6f);
                }).parent, WikiKind.Item, Slayer.Charm);
            string outfit = CharacterLooks.FindOutfit(Slayer.HunterOutfit).Name;
            AddOffer(card, Art.Load("Ui", "slayer_outfit"), outfit + " outfit", "An everyday outfit, only a look", GameRules.SlayerOutfitPoints,
                game.CanBuySlayerOutfit, () => game.OwnsSlayerOutfit, () =>
                {
                    var why = game.BuySlayerOutfit();
                    if (why != null) Say(why);
                    else toasts.Show(outfit + " is yours: wear it from Appearance", "toast-info", null, Art.Load("Ui", "slayer_outfit"), 6f);
                });
            return card;
        }

        /// <summary>One thing to buy: picture, name and what it does, then its price on the button. Returns the note's label.</summary>
        Label AddOffer(VisualElement card, Texture2D art, string name, string note, int price, Func<string> why, Func<bool> owned, Action buy)
        {
            var row = Ui.Div("row", "slayer-offer");
            row.EnableInClassList("first", offers.Count == 0);
            row.Add(Banner.Well(Art.Sprite(art, 0, name), "slayer-offer-well"));
            var col = Ui.Div("slayer-offer-col");
            col.Add(Ui.Text(name, "slayer-offer-name"));
            var text = Ui.Text(note, "slayer-offer-note");
            col.Add(text);
            row.Add(col);
            var o = new Offer { Why = why, Owned = owned };
            o.Buy = Ui.Btn("", buy, "btn-small", "slayer-offer-buy");
            o.Buy.Add(Art.Sprite(Art.Skill(SkillIds.Slayer), 0, Slayer.PointsName, "slayer-offer-icon"));
            var num = Ui.Text(price.ToString(), "slayer-offer-price");
            num.pickingMode = PickingMode.Ignore;
            o.Buy.Add(num);
            row.Add(o.Buy);
            o.Tag = Banner.Tag("OWNED", "small");
            row.Add(o.Tag);
            card.Add(row);
            offers.Add(o);
            return text;
        }

        /// <summary>Null when a poster can be torn down, else why not (the same for all of them).</summary>
        string AnyToTear()
        {
            var board = game.State.Slayer.Board;
            return board.Count > 0 ? game.CanTearDown(board[0].TargetId) : "Nothing else is posted yet";
        }

        /// <summary>Tear one down: the posters to pick from with a button each, then the ones torn, to put back up.</summary>
        void OpenTear()
        {
            var st = game.State.Slayer;
            var body = Ui.Div("slayer-tear");
            body.Add(Ui.Text("A target you tear down is never posted again, until you put it back up (free). At most " + GameRules.SlayerTornMax + " at a time.", "dim", "slayer-tear-hint"));
            VisualElement layer = null;
            body.Add(Banner.Section("On the board", GameRules.SlayerTearPoints + " " + Slayer.PointsShort + " each"));
            foreach (var t in st.Board)
            {
                string id = t.TargetId;
                string no = game.CanTearDown(id);
                var btn = Ui.Btn("Tear down", () =>
                {
                    var why = game.TearDown(id);
                    if (why != null) { Say(why); return; }
                    toasts.Show(Slayer.TargetName(game.Content, id) + " won't be posted again", "toast-info", null, Art.Load("Ui", "slayer_torn"));
                    Popup.Dismiss(layer);
                }, "btn-danger", "btn-small");
                btn.SetEnabled(no == null);
                body.Add(TearRow(id, no ?? Place(t), btn));
            }
            if (st.Torn.Count > 0)
            {
                body.Add(Banner.Section("Torn down", st.Torn.Count + " / " + GameRules.SlayerTornMax, "slayer-tear-torn"));
                foreach (var torn in st.Torn)
                {
                    string id = torn;
                    body.Add(TearRow(id, "Never posted", Ui.Btn("Put back up", () => { game.PutBackUp(id); Popup.Dismiss(layer); }, "btn-small")));
                }
            }
            layer = Popup.Open(Root, Art.Load("Ui", "slayer_torn"), "Tear one down", null, body, "slayer-tear-popup");
        }

        VisualElement TearRow(string targetId, string note, Button btn)
        {
            var c = game.Content;
            var row = Ui.Div("row", "slayer-offer");
            string name = Slayer.TargetName(c, targetId);
            row.Add(Banner.Well(Art.Sprite(c.Dungeon(targetId) != null ? Art.DungeonIcon : Art.Monster(targetId), 0, name), "slayer-offer-well"));
            var col = Ui.Div("slayer-offer-col");
            col.Add(Ui.Text(name, "slayer-offer-name"));
            col.Add(Ui.Text(note, "slayer-offer-note"));
            row.Add(col);
            row.Add(btn);
            return row;
        }

        // ---------------- The tally and the levels ----------------

        VisualElement BuildTally()
        {
            var card = Banner.DimCard("slayer-card", "slayer-tally");
            card.Add(Banner.Section("So far", null));
            var s = game.State.Stats;
            Tally(card, "Tasks done", () => s.Get(Stat.SlayerTasks));
            Tally(card, "Slain on task", () => s.Get(Stat.SlayerKills));
            Tally(card, "Dungeon runs", () => s.Get(Stat.DungeonRunsTotal));
            Tally(card, "Bounty points earned", () => s.Get(Stat.SlayerPoints));
            return card;
        }

        void Tally(VisualElement card, string name, Func<double> get)
        {
            var row = Ui.Div("row", "slayer-tally-row");
            row.Add(Ui.Text(name, "slayer-tally-name"));
            var v = Ui.Text("", "slayer-tally-num");
            row.Add(v);
            card.Add(row);
            tally.Add(new KeyValuePair<Label, Func<double>>(v, get));
        }

        VisualElement BuildLevels()
        {
            var c = game.Content;
            var card = Banner.DimCard("slayer-card", "slayer-levels");
            card.Add(Banner.Section("Slayer levels", "a dungeon's boss needs Slayer, everything else only combat"));
            var row = Ui.Div("slayer-steps");
            foreach (var u in Slayer.Unlocks(c))
            {
                var step = Ui.Div("slayer-step");
                var art = u.Outfit != null ? PlayerLook.Preview(u.Outfit) : u.BossId != null ? Art.Monster(u.BossId) : Art.Skill(u.Dungeons ? "dungeon" : SkillIds.Slayer);
                step.Add(Banner.Well(Art.Sprite(art, 0, u.Name), "slayer-step-well"));
                var col = Ui.Div("slayer-step-col");
                col.Add(Ui.Text(u.Name, "slayer-step-name"));
                col.Add(Ui.Text(u.Note, "slayer-step-note"));
                var lv = Ui.Div("row", "slayer-step-lv");
                lv.Add(Banner.Gem("slayer-step-gem"));
                lv.Add(Ui.Text("LV " + u.Level, "slayer-step-lv-text"));
                col.Add(lv);
                step.Add(col);
                row.Add(step);
                steps.Add(new KeyValuePair<SlayerUnlock, VisualElement>(u, step));
            }
            card.Add(row);
            return card;
        }

        // ---------------- Per frame ----------------

        public override void Refresh()
        {
            var st = game.State;
            var sl = st.Slayer;
            var t = sl.Current;
            Ui.Show(closed, t == null);
            Ui.Show(scroll, t != null);
            string place = null;
            if (t != null)
            {
                var area = t.IsDungeon ? null : game.Content.AreaOf(t.MonsterId);
                place = t.IsDungeon ? t.DungeonId : area != null ? area.Id : null;
            }
            scene.Refresh(place, Time.unscaledDeltaTime);

            var ss = st.Skill(SkillIds.Slayer);
            int lvl = ss.Level;
            xpBar.Set(XpTable.ProgressToNext(ss.Xp));
            if (new Stamp().Add(Math.Floor(ss.Xp)).Changed(ref xpStamp))
            {
                bool max = lvl >= XpTable.MaxLevel;
                Ui.SetText(level, "LV " + lvl);
                Ui.SetText(xp, Format.Whole(ss.Xp));
                Ui.SetText(xpOf, max ? "xp" : "/ " + Format.Whole(XpTable.XpForLevel(lvl + 1)) + " xp");
            }
            if (new Stamp().Add((long)lvl).Changed(ref levelStamp))
            {
                bool now = true; // the first one not reached yet
                foreach (var kv in steps)
                {
                    bool got = lvl >= kv.Key.Level;
                    kv.Value.EnableInClassList("got", got);
                    kv.Value.EnableInClassList("now", !got && now);
                    if (!got) now = false;
                }
            }
            if (t == null)
            {
                Ui.SetText(closedText, "The board is empty. To hunt your first monster: " + game.SlayerOpens());
                return;
            }
            RefreshBoard(sl);
            RefreshShop(st);
            RefreshWidth();
        }

        void RefreshBoard(SlayerState sl)
        {
            var paper = new Stamp().Add(sl.Current).Add(sl.Picked).Add(portrait);
            foreach (var b in sl.Board) paper = paper.Add(b).Add((long)b.Done);
            if (paper.Changed(ref boardStamp)) { BuildBoard(); timeStamp = -1; }
            if (new Stamp().Add((long)sl.Current.Done).Add((long)game.StatVersion).Add((long)gear).Add(game.CombatSet).Changed(ref timeStamp))
                game.PreviewGearSet(game.CombatSet, estimate);
            var p = posters[0];
            Ui.SetText(p.Done, Format.Whole(sl.Current.Done));
            // On a dungeon task, part way through a run counts for the bar.
            var fight = game.CurrentAction as CombatAction;
            bool on = game.OnSlayerTask;
            double part = on && sl.Current.IsDungeon && fight.Fight > 0 ? (double)fight.Fight / Dungeons.FightsInRun(game.State, fight.Dungeon) : 0;
            p.Bar.Set((sl.Current.Done + part) / sl.Current.Amount);
            Ui.Show(p.Hunt, !on);
            Ui.Show(p.Hunting, on);
            Ui.Show(p.Tag, on);
        }

        void RefreshShop(GameState st)
        {
            var sl = st.Slayer;
            if (new Stamp().Add(sl.Points).Add((long)sl.Torn.Count).Add(sl.Current).Add((long)sl.Board.Count).Add(game.OwnsSlayerCharm).Add(game.OwnsSlayerOutfit).Changed(ref pointStamp))
            {
                Ui.SetText(points, Format.Whole(sl.Points));
                Ui.SetText(tornNote, "That one is never posted again (" + sl.Torn.Count + " / " + GameRules.SlayerTornMax + ")");
                foreach (var o in offers)
                {
                    bool owned = o.Owned != null && o.Owned();
                    string why = owned ? null : o.Why();
                    Ui.Show(o.Buy, !owned);
                    Ui.Show(o.Tag, owned);
                    o.Buy.SetEnabled(why == null);
                    o.Buy.EnableInClassList("btn-primary", why == null);
                    o.Buy.EnableInClassList("btn-secondary", why != null);
                    HoverCard.Hint(o.Buy, why);
                }
            }
            if (!new Stamp().Add(st.Stats.Get(Stat.SlayerKills)).Add(st.Stats.Get(Stat.DungeonRunsTotal)).Add(st.Stats.Get(Stat.SlayerPoints)).Changed(ref tallyStamp)) return;
            foreach (var kv in tally) Ui.SetText(kv.Key, Format.Whole(kv.Value()));
        }

        /// <summary>No room for the shop beside the board: it goes under it (USS ".slayer-narrow"). Only a little short: all slimmer (".slayer-tight").</summary>
        void RefreshWidth()
        {
            float w = Root.resolvedStyle.width;
            if (float.IsNaN(w) || w <= 0) return;
            bool narrow = !portrait && w < NarrowBelow;
            Root.EnableInClassList("slayer-narrow", narrow);
            Ui.SetText(pointsOf, narrow ? Slayer.PointsShort : Slayer.PointsName);
            Root.EnableInClassList("slayer-tight", !portrait && w >= NarrowBelow && w < TightBelow);
        }
    }
}
