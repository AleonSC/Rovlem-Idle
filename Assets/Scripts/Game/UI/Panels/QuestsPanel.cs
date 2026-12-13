using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The Questing page: the quest list on the left, the picked quest on the right. A quest shows its requirements
    /// (with ticks) and rewards until started; then the journal so far and the current step, told as dialogue with
    /// what it needs: a button to talk, a node to idle, items to hand in, a boss to fight or a choice to make.
    /// The detail rebuilds when the quest moves on; progress, bank counts and ticks update in place.
    /// </summary>
    public sealed class QuestsPanel : Panel
    {
        readonly Game game;
        readonly Toasts toasts;
        readonly Action<string> openSkill;
        readonly Action openCombat;
        readonly Label levelText;
        readonly Bar xpBar;
        readonly Label summary;
        readonly VisualElement list;
        readonly VisualElement detail;
        readonly Dictionary<QuestDef, VisualElement> rows = new Dictionary<QuestDef, VisualElement>();
        readonly Dictionary<QuestDef, Label> rowStatus = new Dictionary<QuestDef, Label>();
        QuestDef picked;
        long detailStamp, listStamp, headStamp;
        int doneCount;
        // Live parts of the detail, filled in by the builders.
        readonly List<Action> live = new List<Action>();

        public QuestsPanel(Game game, Toasts toasts, Action<string> openSkill, Action openCombat) : base("panel", "quests-panel")
        {
            this.game = game;
            this.toasts = toasts;
            this.openSkill = openSkill;
            this.openCombat = openCombat;
            var color = Theme.Skill(SkillIds.Questing);

            var header = Ui.Div("panel-header");
            header.Add(HoverCard.Attach(Art.Badge(Art.Skill(SkillIds.Questing), "Questing", color), WikiKind.Skill, SkillIds.Questing));
            var col = Ui.Div("header-col");
            var titleRow = Ui.Div("row");
            titleRow.Add(Ui.Text("Quests", "h1"));
            levelText = Ui.Text("", "level-pill");
            titleRow.Add(levelText);
            col.Add(titleRow);
            header.Add(col);
            xpBar = new Bar("bar-xp").Ease();
            xpBar.SetColor(color);
            col.Add(xpBar);
            summary = Ui.Text("", "dim", "small");
            col.Add(summary);
            Root.Add(header);
            Root.Add(Ui.Text("Quests are stories told step by step. Idle steps run offline like any skill; talking, handing in and choosing wait for you.", "hint"));

            var body = Ui.Div("quest-body");
            var listScroll = new Carousel("quest-list-scroll");
            list = Ui.Div("quest-list");
            listScroll.Add(list);
            body.Add(listScroll);
            var detailScroll = new Carousel("quest-detail-scroll");
            detail = Ui.Div("quest-detail");
            detailScroll.Add(detail);
            body.Add(detailScroll);
            Root.Add(body);

            foreach (var q in game.Content.QuestList)
            {
                var quest = q;
                var row = Ui.Div("quest-row");
                row.Add(Art.Sprite(Art.Load("Quests", q.Id), Art.Px1, q.Name, "quest-row-icon"));
                var rc = Ui.Div("header-col");
                rc.Add(Ui.Text(q.Name, "card-title"));
                var status = Ui.Text("", "dim", "small");
                rc.Add(status);
                row.Add(rc);
                Ui.OnClick(row, e => { picked = quest; detailStamp = 0; listStamp = 0; });
                rows[q] = row;
                rowStatus[q] = status;
                list.Add(row);
            }
            if (game.Content.QuestList.Count == 0) list.Add(Ui.Text("No quests yet.", "dim", "empty-text"));
        }

        public override void OnShow() { detailStamp = 0; listStamp = 0; headStamp = 0; }

        /// <summary>Open the panel on this quest (from a toast or the wiki).</summary>
        public void Pick(QuestDef q) { picked = q; detailStamp = 0; listStamp = 0; }

        QuestDef DefaultPick()
        {
            // The quest in progress, else the first you can start, else the first.
            var c = game.Content;
            foreach (var q in c.QuestList) if (Quests.Status(c, game.State, q) == QuestStatus.InProgress) return q;
            foreach (var q in c.QuestList) if (Quests.Status(c, game.State, q) == QuestStatus.Ready) return q;
            return c.QuestList.Count > 0 ? c.QuestList[0] : null;
        }

        static string StatusText(QuestStatus s)
        {
            switch (s)
            {
                case QuestStatus.Done: return "Done";
                case QuestStatus.InProgress: return "In progress";
                case QuestStatus.Ready: return "Ready to start";
                default: return "Locked";
            }
        }

        public override void Refresh()
        {
            var c = game.Content;
            var st = game.State;
            var ss = st.Skill(SkillIds.Questing);
            xpBar.Set(XpTable.ProgressToNext(ss.Xp));
            if (picked == null) picked = DefaultPick();
            // A quest's status (and so the done count) moves only with a level, a quest step (both move StatVersion)
            // or an area opening: the list is looked at again only then.
            bool listChanged = new Stamp().Add(picked).Add((long)game.StatVersion).Add((long)st.Areas.Count).Changed(ref listStamp);
            if (listChanged) doneCount = Quests.DoneCount(c, st);
            if (new Stamp().Add(Math.Floor(ss.Xp)).Add(doneCount).Changed(ref headStamp))
            {
                Ui.SetText(levelText, "Lv " + ss.Level);
                Ui.SetText(summary, doneCount + " / " + c.QuestList.Count + " quests done  ·  " + Format.Whole(ss.Xp) + " Questing xp");
            }
            if (picked == null) return;

            if (listChanged)
                foreach (var q in c.QuestList)
                {
                    var s = Quests.Status(c, st, q);
                    Ui.SetText(rowStatus[q], StatusText(s));
                    rows[q].EnableInClassList("selected", q == picked);
                    rows[q].EnableInClassList("done", s == QuestStatus.Done);
                    rows[q].EnableInClassList("locked", s == QuestStatus.Locked);
                }

            var p = Quests.Progress(st, picked.Id);
            var ds = new Stamp().Add(picked.Id).Add((long)Quests.Status(c, st, picked)).Add(p != null ? p.Step : -1).Add(p != null ? p.Choice : null);
            if (ds.Changed(ref detailStamp)) BuildDetail();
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

            var head = Ui.Div("row", "quest-head");
            head.Add(HoverCard.Attach(Art.Sprite(Art.Load("Quests", q.Id), Art.Px2, q.Name, "quest-icon"), WikiKind.Quest, q.Id));
            var hc = Ui.Div("header-col");
            hc.Add(Ui.Text(q.Name, "h2"));
            var giver = c.Npc(q.Giver);
            var area = c.Area(q.AreaId);
            hc.Add(Ui.Text((giver != null ? giver.Name + (giver.Title != null ? ", " + giver.Title : "") : q.Giver)
                + "  ·  " + (area != null ? area.Name : q.AreaId), "dim", "small"));
            head.Add(hc);
            detail.Add(head);
            detail.Add(Ui.Text(q.Summary, "quest-summary"));

            if (status == QuestStatus.Locked || status == QuestStatus.Ready)
            {
                detail.Add(Ui.Text("REQUIREMENTS", "section-title"));
                foreach (var r in q.Requires) detail.Add(RequirementLine(r));
                detail.Add(Ui.Text("REWARDS", "section-title"));
                detail.Add(RewardList(q));
                var start = Ui.Btn("Start quest", () =>
                {
                    string why = game.StartQuest(q.Id);
                    if (why != null) toasts.Show(why, "toast-danger");
                }, "btn-primary", "quest-start");
                live.Add(() => start.EnableInClassList("locked", Quests.Status(c, st, q) != QuestStatus.Ready));
                detail.Add(start);
                return;
            }

            var journal = Quests.Journal(st, q);
            if (journal.Count > 0)
            {
                detail.Add(Ui.Text("JOURNAL", "section-title"));
                var box = Ui.Div("quest-journal");
                foreach (var line in journal) box.Add(Ui.Text(line, "quest-journal-line"));
                detail.Add(box);
            }
            var keys = Quests.KeyItems(st, q);
            if (keys.Count > 0) detail.Add(Ui.Text("Carrying: " + string.Join(", ", keys.ToArray()), "dim", "small", "quest-keys"));

            if (status == QuestStatus.Done)
            {
                var p = Quests.Progress(st, q.Id);
                detail.Add(Ui.Text("QUEST COMPLETE", "section-title"));
                detail.Add(Ui.Text("Finished " + p.DoneUtc.ToLocalTime().ToString("d MMM yyyy"), "good-text"));
                detail.Add(RewardList(q));
                return;
            }
            detail.Add(StepBox(q, Quests.Current(st, q)));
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
            box.Add(Ui.Text(Format.Whole(q.TotalXp) + " Questing XP", "quest-reward"));
            foreach (var line in q.Reward.Describe(c)) box.Add(Ui.Text(line, "quest-reward"));
            var p = Quests.Progress(game.State, q.Id);
            var picked = p != null ? Quests.Choice(q, p.Choice) : null;
            if (picked != null) foreach (var line in picked.Reward.Describe(c)) box.Add(Ui.Text(line, "quest-reward"));
            else
                foreach (var s in q.Steps)
                    if (s.Kind == QuestStepKind.Choice) box.Add(Ui.Text("+ more, depending on a choice you make", "dim", "small"));
            return box;
        }

        VisualElement StepBox(QuestDef q, QuestStep step)
        {
            var box = Ui.Div("card", "quest-step");
            box.Add(Ui.Text("NOW", "quest-step-kicker"));
            box.Add(Ui.Text(step.Objective, "card-title"));
            foreach (var l in Quests.Lines(game.State, q, step)) box.Add(Line(l));
            switch (step.Kind)
            {
                case QuestStepKind.Talk:
                    box.Add(Ui.Btn(step.Button ?? "Continue", () => Answer(game.QuestTalk(q.Id)), "btn-primary", "quest-action"));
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

        void Answer(string why) { if (why != null) toasts.Show(why, "toast-danger"); }

        /// <summary>"[portrait] Maren Vell: text". The player speaks with their own sprite.</summary>
        VisualElement Line(DialogueLine l)
        {
            bool you = l.Speaker == DialogueLine.Player;
            var npc = game.Content.Npc(l.Speaker);
            var row = Ui.Div("row", "quest-line");
            row.EnableInClassList("you", you);
            var tex = you ? Art.Load("Characters", "player") : Art.Load("Quests", "npc_" + l.Speaker);
            row.Add(Art.Sprite(tex, Art.Px1, you ? "You" : npc != null ? npc.Name : l.Speaker, "quest-portrait"));
            var col = Ui.Div("header-col");
            col.Add(Ui.Text(you ? "You" : npc != null ? npc.Name : l.Speaker, "quest-speaker"));
            col.Add(Ui.Text(l.Text, "quest-text"));
            row.Add(col);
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
            var titleRow = Ui.Div("row");
            titleRow.Add(Ui.Text(node.Name, "card-title"));
            var timer = new ActionTimer("action-timer-inline");
            timer.SetColor(Theme.Skill(node.SkillId));
            timer.SetStats(node.ActionSeconds, node.Xp);
            titleRow.Add(timer);
            col.Add(titleRow);
            col.Add(Ui.Text(skill.Name + (node.Theft != null ? "  ·  you can get caught: bring tea" : ""), "dim", "small"));
            foreach (var i in node.Inputs) col.Add(HaveLine(i, "each action"));
            var bar = new Bar("bar-thin");
            bar.SetColor(Theme.Skill(node.SkillId));
            col.Add(bar);
            var count = Ui.Text("", "small");
            col.Add(count);
            card.Add(col);
            box.Add(card);
            var buttons = Ui.Div("row", "quest-buttons");
            var go = Ui.Btn("Start", () => Answer(game.StartQuestNode(q.Id)), "btn-primary", "quest-action");
            buttons.Add(go);
            buttons.Add(Ui.Btn("Open " + skill.Name, () => openSkill(skill.Id), "btn-ghost", "quest-action"));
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
                Ui.SetText(go, working ? "Working…" : "Start");
                go.EnableInClassList("locked", working || tooLow);
            });
        }

        void BringStep(VisualElement box, QuestDef q, QuestStep step)
        {
            foreach (var i in step.Items) box.Add(HaveLine(i, null));
            box.Add(Ui.Btn("Hand in", () => Answer(game.QuestHandIn(q.Id)), "btn-primary", "quest-action"));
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
            col.Add(Ui.Text(m.Name, "card-title"));
            col.Add(Ui.Text(Format.Whole(m.Hitpoints) + " HP  ·  hits up to " + Format.Whole(CombatFormulas.MonsterMaxHit(c, game.State, m)) + "  ·  fought once", "dim", "small"));
            var odds = Ui.Text("", "small");
            col.Add(odds);
            var warn = Ui.Text("Dangerous: bring good food and gear.", "danger-text", "small");
            col.Add(warn);
            card.Add(col);
            box.Add(card);
            var buttons = Ui.Div("row", "quest-buttons");
            buttons.Add(Ui.Btn("Fight", () =>
            {
                string why = game.StartQuestBoss(q.Id);
                if (why != null) toasts.Show(why, "toast-danger");
                else openCombat();
            }, "btn-primary", "quest-action"));
            box.Add(buttons);
            long oddsStamp = 0;
            live.Add(() =>
            {
                // Levels, gear, stances and talents all move StatVersion.
                if (!new Stamp().Add((long)game.StatVersion).Changed(ref oddsStamp)) return;
                var st = game.State;
                var lo = CombatLoadout.Of(c, st);
                double perKill = CombatFormulas.SecondsPerKill(c, st, m, lo) - GameRules.MonsterRespawnSeconds;
                Ui.SetText(odds, "You hit " + Format.Percent(CombatFormulas.PlayerHitChance(c, st, m, lo)) + "  ·  it hits " + Format.Percent(CombatFormulas.MonsterHitChance(c, st, m, lo))
                    + (double.IsInfinity(perKill) ? "" : "  ·  ~" + Format.Duration(perKill) + " to beat"));
                Ui.Show(warn, CombatFormulas.IsDangerous(c, st, m, lo));
            });
        }
    }
}
