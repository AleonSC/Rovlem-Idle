using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The Questing page: the quest log as slips of parchment, with the picked quest on a sheet beside it in landscape; in
    /// portrait a click opens the sheet as a popup instead (Popup.OpenCard, see SetPortrait). A quest shows its requirements
    /// (with ticks) and rewards until started; then the journal so far and the current step, told as dialogue with
    /// what it needs: a button to talk, a node to idle, items to hand in, a boss to fight or a choice to make.
    /// The detail rebuilds when the quest moves on; progress, bank counts and ticks update in place.
    /// </summary>
    public sealed partial class QuestsPanel : Panel
    {
        readonly Game game;
        readonly Toasts toasts;
        readonly Action<string> openSkill;
        readonly Action openCombat;
        /// <summary>"1 / 4 done" beside the list's title.</summary>
        readonly Label doneText;
        readonly VisualElement list;
        /// <summary>Where the picked quest is built (rebuilt when the quest moves on): <see cref="sideDetail"/> in landscape,
        /// the popup's body in portrait (null while no popup is open).</summary>
        VisualElement detail;
        readonly VisualElement sideDetail, sideScroll;
        /// <summary>The portrait popup's layer; null when closed.</summary>
        VisualElement layer;
        bool portrait;
        readonly Dictionary<QuestDef, VisualElement> rows = new Dictionary<QuestDef, VisualElement>();
        readonly Dictionary<QuestDef, Label> rowStatus = new Dictionary<QuestDef, Label>();
        /// <summary>The quest shown (beside the list, or in the popup), or null: none until you click one, so the side
        /// starts empty.</summary>
        QuestDef picked;
        long detailStamp, listStamp;
        // Live parts of the detail, filled in by the builders.
        readonly List<Action> live = new List<Action>();

        public QuestsPanel(Game game, Toasts toasts, Action<string> openSkill, Action openCombat) : base("panel", "skill-panel", "quests-panel")
        {
            this.game = game;
            this.toasts = toasts;
            this.openSkill = openSkill;
            this.openCombat = openCombat;
            Root.Add(BuildHeader());

            var body = Ui.Div("quest-body");
            questBody = body;
            var listScroll = new Carousel("quest-list-scroll");
            list = Ui.Div("quest-list");
            // The title folds the list (chevron, saved, open at first).
            var listHead = Banner.Section("Quest log", out doneText, "quest-list-head");
            var caret = Ui.Div("quest-list-caret"); // turns down while open (USS)
            Art.Set(caret, Art.Load("Ui", "chevron_right"));
            listHead.Insert(0, caret);
            HoverCard.Hint(listHead, "Show or hide the quest log");
            list.Add(listHead);
            var listBody = Ui.Div("quest-list-body");
            list.Add(listBody);
            FoldMotion.Bind(list, listHead, listBody, "fold.questlog", true);
            listScroll.Add(list);
            body.Add(listScroll);
            var detailScroll = new Carousel("quest-detail-scroll");
            sideScroll = detailScroll;
            detail = sideDetail = Ui.Div("quest-detail");
            detailScroll.Add(sideDetail);
            body.Add(detailScroll);
            Root.Add(body);

            foreach (var q in game.Content.QuestList)
            {
                var quest = q;
                // A pinned slip: the quest's art in a well, its name and status (DONE as a stamp); the picked one slides out.
                var row = Banner.Parchment(rows.Count, "slip", "quest-row");
                row.Add(Banner.Well(Art.Sprite(Art.Load("Quests", q.Id), Art.Px1, q.Name, "quest-row-icon"), "quest-row-well"));
                var rc = Ui.Div("header-col");
                rc.Add(Ui.Text(q.Name, "quest-row-name"));
                var status = Ui.Text("", "quest-row-status");
                rc.Add(status);
                row.Add(rc);
                Ui.OnClick(row, e => Pick(quest));
                rows[q] = row;
                rowStatus[q] = status;
                listBody.Add(row);
            }
            if (game.Content.QuestList.Count == 0) listBody.Add(Ui.Text("No quests yet.", "dim", "empty-text"));
        }

        public override void OnShow() { detailStamp = 0; listStamp = 0; headStamp = 0; }
        public override void OnHide() { ClosePopup(); }

        /// <summary>Landscape: the quest list beside the picked quest (empty until one is picked). Portrait: the list only, a quest opens in a popup.</summary>
        public override void SetPortrait(bool p)
        {
            if (p == portrait) return;
            ClosePopup();
            portrait = p;
            Ui.Show(sideScroll, !p);
            livingShown = -1; // wide or tall loop
            sideDetail.Clear();
            live.Clear();
            detail = p ? null : sideDetail;
            picked = null;
            detailStamp = 0;
            listStamp = 0;
        }

        /// <summary>Show this quest: beside the list in landscape; in portrait as a popup that is the parchment itself, its
        /// head above the part that scrolls. The panel keeps refreshing it while it's open.</summary>
        public void Pick(QuestDef q)
        {
            if (!portrait) { picked = q; detailStamp = 0; listStamp = 0; return; }
            ClosePopup();
            picked = q;
            listStamp = 0;
            detail = Ui.Div("quest-detail");
            DetailStamp().Changed(ref detailStamp);
            BuildDetail();
            foreach (var a in live) a();
            var sheet = Banner.Parchment(0, "modal", "popup", "quest-popup");
            sheet.Add(Head(q));
            var scroll = new Carousel("modal-scroll") { FitContent = true };
            scroll.Add(detail);
            sheet.Add(scroll);
            sheet.Add(Ui.CloseBtn(ClosePopup, "Close", "quest-close"));
            layer = Popup.OpenCard(Root, sheet);
        }

        /// <summary>Landscape: take the picked quest's sheet down, leaving the side empty again.</summary>
        void Unpick()
        {
            picked = null;
            sideDetail.Clear();
            live.Clear();
            detailStamp = 0;
            listStamp = 0;
        }

        /// <summary>Close the portrait popup, if one is open.</summary>
        void ClosePopup()
        {
            if (layer == null) return;
            Popup.Dismiss(layer);
            layer = null;
            detail = null;
            picked = null;
            live.Clear();
            listStamp = 0;
        }

        /// <summary>The sheet's head: the quest's art in a well, its name in ink and giver ◆ area under it.</summary>
        VisualElement Head(QuestDef q)
        {
            var head = Ui.Div("quest-head");
            head.Add(Banner.Well(Art.Sprite(Art.Load("Quests", q.Id), 0, q.Name), "quest-head-well"));
            var col = Ui.Div("quest-head-col");
            var title = Ui.Text(q.Name.ToUpperInvariant(), "quest-title");
            if (!portrait) HoverCard.Attach(title, WikiKind.Quest, q.Id);
            col.Add(title);
            col.Add(Meta(q));
            head.Add(col);
            return head;
        }

        /// <summary>"giver, title ◆ area".</summary>
        VisualElement Meta(QuestDef q)
        {
            var c = game.Content;
            var giver = c.Npc(q.Giver);
            var area = c.Area(q.AreaId);
            var meta = Ui.Div("quest-meta");
            meta.Add(Ui.Text(giver != null ? giver.Name + (giver.Title != null ? ", " + giver.Title : "") : q.Giver, "dim", "small"));
            meta.Add(Banner.Gem());
            meta.Add(Ui.Text(area != null ? area.Name : q.AreaId, "dim", "small"));
            return meta;
        }

        Stamp DetailStamp()
        {
            var p = Quests.Progress(game.State, picked.Id);
            return new Stamp().Add(picked.Id).Add((long)Quests.Status(game.Content, game.State, picked)).Add(p != null ? p.Step : -1).Add(p != null ? p.Choice : null);
        }

        static string StatusText(QuestStatus s)
        {
            switch (s)
            {
                case QuestStatus.Done: return "DONE";
                case QuestStatus.InProgress: return "IN PROGRESS";
                case QuestStatus.Ready: return "READY";
                default: return "LOCKED";
            }
        }

        public override void Refresh()
        {
            var c = game.Content;
            var st = game.State;
            RefreshHeader();
            RefreshLiving();
            // Closed by its close box or the backdrop.
            if (layer != null && (layer.parent == null || layer.ClassListContains("ui-closing"))) ClosePopup();
            // A quest's status (and so the done count) moves only with a level, a quest step (both move StatVersion)
            // or an area opening: the list is looked at again only then.
            bool listChanged = new Stamp().Add(picked).Add((long)game.StatVersion).Add((long)st.Areas.Count).Changed(ref listStamp);
            if (listChanged) Ui.SetText(doneText, Quests.DoneCount(c, st) + " / " + c.QuestList.Count + " done");
            if (listChanged)
                foreach (var q in c.QuestList)
                {
                    var s = Quests.Status(c, st, q);
                    Ui.SetText(rowStatus[q], StatusText(s));
                    rows[q].EnableInClassList("picked", q == picked);
                    rows[q].EnableInClassList("ready", s == QuestStatus.Ready);
                    rows[q].EnableInClassList("doing", s == QuestStatus.InProgress);
                    rows[q].EnableInClassList("done", s == QuestStatus.Done);
                    rows[q].EnableInClassList("locked", s == QuestStatus.Locked);
                    rows[q].EnableInClassList("worn", s == QuestStatus.Locked && q != picked); // darker paper
                }
            if (picked == null || detail == null) return;
            if (DetailStamp().Changed(ref detailStamp)) BuildDetail();
            foreach (var a in live) a();
        }

        // ---------------- Detail ----------------

        void BuildDetail()
        {
            detail.Clear();
            live.Clear();
            var c = game.Content;
            var st = game.State;
            var q = picked;
            var status = Quests.Status(c, st, q);
            // Landscape: a sheet of parchment with its head. Portrait: the popup is the sheet and has the head already.
            // Then a rule and the story so far.
            var card = detail;
            if (!portrait)
            {
                card = Banner.Parchment(0, "quest-sheet");
                detail.Add(card);
                card.Add(Head(q));
                card.Add(Ui.CloseBtn(Unpick, "Close", "quest-close"));
            }
            card.Add(Banner.Rule("quest-rule"));
            card.Add(Ui.Text(q.Summary, "quest-summary"));

            if (status == QuestStatus.Locked || status == QuestStatus.Ready)
            {
                // Side by side; one under the other in portrait.
                var two = Ui.Div("quest-two");
                var need = Ui.Div("quest-half");
                need.Add(Banner.Section("Requirements", null, "quest-section"));
                foreach (var r in q.Requires) need.Add(RequirementLine(r));
                two.Add(need);
                var pay = Ui.Div("quest-half");
                pay.Add(Banner.Section("Rewards", null, "quest-section"));
                pay.Add(RewardList(q));
                two.Add(pay);
                card.Add(two);
                var start = Ui.Btn("START QUEST", () =>
                {
                    string why = game.StartQuest(q.Id);
                    if (why != null) toasts.Show(why, "toast-danger");
                }, "btn-primary");
                var startRibbon = Banner.Ribbon(start, "small", "quest-ribbon", "quest-start");
                live.Add(() =>
                {
                    bool ready = Quests.Status(c, st, q) == QuestStatus.Ready;
                    start.EnableInClassList("btn-primary", ready);
                    start.EnableInClassList("btn-secondary", !ready);
                    start.SetEnabled(ready);
                    startRibbon.EnableInClassList("off", !ready);
                });
                card.Add(startRibbon);
                return;
            }

            var journal = Quests.Journal(st, q);
            if (journal.Count > 0)
            {
                card.Add(Banner.Section("Journal", null, "quest-section"));
                var box = Ui.Div("quest-journal");
                foreach (var line in journal) box.Add(Ui.Text(line, "quest-journal-line"));
                card.Add(box);
            }
            var keys = Quests.KeyItems(st, q);
            if (keys.Count > 0) card.Add(Ui.Text("Carrying: " + string.Join(", ", keys.ToArray()), "dim", "small", "quest-keys"));

            if (status == QuestStatus.Done)
            {
                var p = Quests.Progress(st, q.Id);
                card.Add(Banner.Section("Quest complete", "finished " + p.DoneUtc.ToLocalTime().ToString("d MMM yyyy"), "quest-section"));
                card.Add(RewardList(q));
                return;
            }
            var prog = Quests.Progress(st, q.Id);
            card.Add(Banner.Section("Now", "step " + (prog.Step + 1) + " of " + q.Steps.Count, "quest-section"));
            card.Add(StepBox(q, Quests.Current(st, q)));
        }

        VisualElement RequirementLine(Requirement r)
        {
            var row = Ui.Div("row", "quest-req");
            var tick = Art.Slot(0, "quest-req-tick"); // a tick or a cross (art: the font has no such glyphs)
            row.Add(tick);
            row.Add(Ui.Text(r.Describe(game.Content), "quest-req-name"));
            var have = Ui.Text("", "dim", "small");
            row.Add(have);
            long stamp = 0;
            live.Add(() =>
            {
                var st = game.State;
                bool met = r.Met(game.Content, st);
                long level = r.Kind == RequirementKind.Skill ? st.Level(r.Id) : r.Kind == RequirementKind.CombatLevel ? CombatStyle.Level(st) : 0;
                if (!new Stamp().Add(met).Add(level).Changed(ref stamp)) return;
                Art.Set(tick, Art.Load("Ui", met ? "icon_success" : "icon_close"));
                row.EnableInClassList("met", met);
                string h = r.Have(st);
                Ui.SetText(have, met || h == null ? "" : "(you: " + h + ")");
            });
            return row;
        }

        VisualElement RewardList(QuestDef q)
        {
            var c = game.Content;
            var box = Ui.Div("quest-rewards");
            box.Add(RewardLine(Art.Load("Ui", "icon_xp"), Format.Whole(q.TotalXp) + " Questing XP"));
            box.Add(RewardLine(Art.Load("Ui", "icon_proficiency"), "+" + q.Proficiency + "% Questing proficiency", "quest-reward-prof"));
            foreach (var line in q.Reward.Lines(c)) box.Add(RewardLine(line));
            var p = Quests.Progress(game.State, q.Id);
            var picked = p != null ? Quests.Choice(q, p.Choice) : null;
            if (picked != null) foreach (var line in picked.Reward.Lines(c)) box.Add(RewardLine(line));
            else
                foreach (var s in q.Steps)
                    if (s.Kind == QuestStepKind.Choice) box.Add(Ui.Text("+ more, depending on a choice you make", "dim", "small"));
            return box;
        }

        static VisualElement RewardLine(QuestRewardLine l)
        {
            return RewardLine(l.Node != null ? Art.Node(l.Node) : l.SkillId != null ? Art.Skill(l.SkillId) : Art.Item(l.ItemId), l.Text);
        }

        /// <summary>A reward: its icon and text.</summary>
        static VisualElement RewardLine(Texture2D icon, string text, params string[] classes)
        {
            var row = Ui.Div(classes);
            row.AddToClassList("quest-reward");
            row.Add(Art.Sprite(icon, 0, text, "quest-reward-icon"));
            row.Add(Ui.Text(text, "quest-reward-text"));
            return row;
        }

        VisualElement StepBox(QuestDef q, QuestStep step)
        {
            var box = Ui.Div("quest-step");
            box.Add(Ui.Text(step.Objective, "quest-objective"));
            // The step's lines write themselves out one after another the first time this step shows (Typewriter).
            var typing = new List<Typewriter>();
            foreach (var l in Quests.Lines(game.State, q, step)) box.Add(Line(l, typing));
            Typewriter.Chain(typing, "quest:" + q.Id + ":" + q.Steps.IndexOf(step));
            switch (step.Kind)
            {
                case QuestStepKind.Talk:
                    box.Add(MainAction(step.Button ?? "Continue", () => Answer(game.QuestTalk(q.Id))));
                    break;
                case QuestStepKind.Node: NodeStep(box, q, step); break;
                case QuestStepKind.Bring: BringStep(box, q, step); break;
                case QuestStepKind.Boss: BossStep(box, q, step); break;
                case QuestStepKind.Choice:
                    foreach (var ch in step.Choices)
                    {
                        var choice = ch;
                        var opt = Ui.Div("quest-choice");
                        opt.Add(Ui.Btn(ch.Label, () => Answer(game.QuestChoose(q.Id, choice.Id)), "btn-secondary", "quest-action"));
                        if (ch.Hint != null) opt.Add(Ui.Text(ch.Hint, "dim", "small"));
                        box.Add(opt);
                    }
                    break;
            }
            return box;
        }

        /// <summary>The step's one main action as a gold ribbon (Banner.Ribbon).</summary>
        static VisualElement MainAction(string text, Action onClick, out Button button)
        {
            button = Ui.Btn(text.ToUpperInvariant(), onClick, "btn-primary", "quest-action");
            return Banner.Ribbon(button, "small", "quest-ribbon");
        }
        static VisualElement MainAction(string text, Action onClick) { Button _; return MainAction(text, onClick, out _); }

        void Answer(string why) { if (why != null) toasts.Show(why, "toast-danger"); }

        /// <summary>"[portrait] Maren Vell: text". The player speaks with their own sprite. Its text writes itself out
        /// (added to <paramref name="typing"/>).</summary>
        VisualElement Line(DialogueLine l, List<Typewriter> typing)
        {
            bool you = l.Speaker == DialogueLine.Player;
            var npc = game.Content.Npc(l.Speaker);
            var row = Ui.Div("row", "quest-line");
            row.EnableInClassList("you", you);
            var tex = you ? Art.Load("Characters", "player") : Art.Load("Quests", "npc_" + l.Speaker);
            row.Add(Banner.Well(Art.Sprite(tex, Art.Px1, you ? "You" : npc != null ? npc.Name : l.Speaker, "quest-portrait"), "quest-portrait-well"));
            var col = Ui.Div("header-col");
            col.Add(Ui.Text((you ? "You" : npc != null ? npc.Name : l.Speaker).ToUpperInvariant(), "quest-speaker"));
            var text = Ui.Text("", "quest-text");
            col.Add(text);
            row.Add(col);
            typing.Add(new Typewriter(row, col, text, Dialogue.Fill(game.Content, game.State, l.Text), you));
            return row;
        }

        void NodeStep(VisualElement box, QuestDef q, QuestStep step)
        {
            var node = step.Node;
            var skill = game.Content.Skill(node.SkillId);
            var card = Ui.Div("row", "quest-task");
            var art = Ui.Div("quest-task-art");
            art.Add(Art.Sprite(Art.Node(node), Art.Px2, node.Name, "quest-task-sprite"));
            art.Add(Ui.LevelBadge(node.LevelRequired));
            card.Add(art);
            var col = Ui.Div("header-col");
            var titleRow = Ui.Div("row", "quest-task-title");
            titleRow.Add(Ui.Text(node.Name, "h2", "quest-task-name"));
            titleRow.Add(Banner.Tag(skill.Name.ToUpperInvariant(), "small", "soft"));
            col.Add(titleRow);
            var timer = new ActionTimer("action-timer-inline", "quest-timer");
            timer.SetColor(Theme.Skill(node.SkillId));
            timer.SetStats(node.ActionSeconds, node.Xp);
            col.Add(timer);
            if (node.Theft != null) col.Add(Ui.Text("You can get caught: bring tea.", "dim", "small"));
            foreach (var i in node.Inputs) col.Add(HaveLine(i, "each action"));
            var bar = new Bar("quest-task-bar");
            bar.SetColor(Theme.Skill(node.SkillId));
            col.Add(bar);
            var count = Ui.Text("", "small");
            col.Add(count);
            card.Add(col);
            box.Add(card);
            var buttons = Ui.Div("row", "quest-buttons");
            Button go;
            var goRibbon = MainAction("START", () => Answer(game.StartQuestNode(q.Id)), out go);
            buttons.Add(goRibbon);
            buttons.Add(Ui.Btn("Open " + skill.Name, () => { ClosePopup(); openSkill(skill.Id); }, "btn-ghost", "btn-small", "quest-action"));
            box.Add(buttons);
            long stamp = 0;
            live.Add(() =>
            {
                long done = Quests.StepDone(game.State, q);
                var sa = game.CurrentAction as SkillAction;
                bool working = sa != null && sa.Node == node;
                timer.Set(working ? sa.Progress01 : 0);
                bool tooLow = game.State.Level(node.SkillId) < node.LevelRequired;
                if (!new Stamp().Add(done).Add(working).Add(tooLow).Changed(ref stamp)) return;
                bar.Set((double)done / step.Goal);
                Ui.SetText(count, Format.Whole(done) + " / " + Format.Whole(step.Goal) + (working ? "  ·  working" : ""));
                Ui.SetText(go, working ? "WORKING…" : "START");
                // Can't start (already working, or too low a level): btn-secondary on brown rolls. It stays clickable, so
                // a too-low level still says why.
                go.EnableInClassList("btn-primary", !working && !tooLow);
                go.EnableInClassList("btn-secondary", working || tooLow);
                goRibbon.EnableInClassList("off", working || tooLow);
            });
        }

        void BringStep(VisualElement box, QuestDef q, QuestStep step)
        {
            foreach (var i in step.Items) box.Add(HaveLine(i, null));
            box.Add(MainAction(step.Button ?? "Hand in", () => Answer(game.QuestHandIn(q.Id))));
        }

        VisualElement HaveLine(ItemStack i, string suffix)
        {
            var c = game.Content;
            var line = Ui.Div("row", "node-need");
            line.Add(ItemIcon.Make(c.Item(i.ItemId), i.ItemId, "icon-small"));
            line.Add(Ui.Text(Format.Whole(i.Count) + " ×", "node-need-count"));
            line.Add(WikiLinks.Item(c, i.ItemId, "node-need-name"));
            var have = Ui.Text("", "node-need-have");
            line.Add(have);
            if (suffix != null) line.Add(Ui.Text(suffix, "dim", "small"));
            long stamp = 0;
            live.Add(() =>
            {
                long n = game.State.Bank.Count(i.ItemId);
                if (new Stamp().Add(n).Changed(ref stamp)) Ui.SetHave(have, n, i.Count);
            });
            return line;
        }

        void BossStep(VisualElement box, QuestDef q, QuestStep step)
        {
            var m = step.Boss;
            var c = game.Content;
            var card = Ui.Div("row", "quest-task");
            var art = Ui.Div("quest-task-art");
            art.Add(Art.Sprite(Art.Monster(m.Id), Art.Px2, m.Name, "quest-task-sprite"));
            card.Add(art);
            var col = Ui.Div("header-col");
            col.Add(Ui.Text(m.Name, "h2"));
            col.Add(Ui.Text(Format.Whole(m.Hitpoints) + " HP  ·  hits up to " + Format.Whole(CombatFormulas.MonsterMaxHit(c, game.State, m)) + "  ·  fought once", "dim", "small"));
            var odds = Ui.Text("", "small");
            col.Add(odds);
            var warn = Ui.Text("Dangerous: bring good food and gear.", "danger-text", "small");
            col.Add(warn);
            card.Add(col);
            box.Add(card);
            var buttons = Ui.Div("row", "quest-buttons");
            buttons.Add(MainAction("Fight", () =>
            {
                string why = game.StartQuestBoss(q.Id);
                if (why != null) toasts.Show(why, "toast-danger");
                else { ClosePopup(); openCombat(); }
            }));
            box.Add(buttons);
            long oddsStamp = 0;
            live.Add(() =>
            {
                // Levels, gear, stances and talents all move StatVersion.
                if (!new Stamp().Add((long)game.StatVersion).Changed(ref oddsStamp)) return;
                var st = game.State;
                var lo = CombatLoadout.Of(c, st);
                double perKill = CombatFormulas.SecondsPerKill(c, st, m, lo) - CombatFormulas.RespawnSeconds(c, st);
                Ui.SetText(odds, "You hit " + Format.Percent(CombatFormulas.PlayerHitChance(c, st, m, lo)) + "  ·  it hits " + Format.Percent(CombatFormulas.MonsterHitChance(c, st, m, lo))
                    + (double.IsInfinity(perKill) ? "" : "  ·  ~" + Format.Duration(perKill) + " to beat"));
                Ui.Show(warn, CombatFormulas.IsDangerous(c, st, m, lo));
            });
        }
    }
}
