using System;
using System.Collections.Generic;
using UnityEngine.UIElements;
using Rovlem.Util;

namespace Rovlem.Unity.UI
{
    /// <summary>
    /// Idle combat: combat levels, the arena (player vs monster with HP and swing bars, floating
    /// damage numbers, click the monster to attack sooner), style and food choice, and the monster list.
    /// </summary>
    public sealed class CombatPanel : Panel
    {
        readonly Game game;
        readonly Toasts toasts;
        readonly Random rand = new Random();

        readonly Label levels;
        readonly VisualElement arena;
        readonly Bar playerHp, playerSwing, monsterHp, monsterSwing;
        readonly Label playerHpText, monsterName, monsterHpText, monsterArtText, killsText;
        readonly VisualElement playerSprite, monsterSprite;
        readonly VisualElement monsterCard, playerCard, monsterSplats, playerSplats;
        readonly List<Button> styleButtons = new List<Button>();
        readonly Label foodText;
        readonly List<KeyValuePair<MonsterDef, Button>> fightButtons = new List<KeyValuePair<MonsterDef, Button>>();
        readonly List<KeyValuePair<MonsterDef, ActionTimer>> monsterTimers = new List<KeyValuePair<MonsterDef, ActionTimer>>();
        long levelsStamp, foodStamp, hpStamp, monsterStamp;

        public CombatPanel(Game game, Toasts toasts) : base("panel", "combat-panel")
        {
            this.game = game;
            this.toasts = toasts;
            game.CombatHit += OnHit;

            VisualElement col;
            Root.Add(Ui.Header(Art.Badge(Art.Skill("combat"), "Combat", "tone-danger"), "Combat", out col));
            levels = Ui.Text("", "dim", "small");
            col.Add(levels);

            var scroll = new Carousel("panel-scroll");
            Root.Add(scroll);

            // ---- Arena ----
            arena = Ui.Div("arena");
            playerCard = Ui.Div("card", "fighter");
            playerCard.Add(Ui.Text("You", "fighter-name"));
            var pArt = Ui.Div("fighter-art", "player-art");
            playerSprite = Art.Sprite(Art.Character("player"), Art.Px3, "You", "fighter-sprite");
            pArt.Add(playerSprite);
            playerSplats = Ui.Div("splats");
            pArt.Add(playerSplats);
            playerCard.Add(pArt);
            playerHp = new Bar("bar-hp", "tone-good");
            playerCard.Add(playerHp);
            playerHpText = Ui.Text("", "small", "center");
            playerCard.Add(playerHpText);
            playerSwing = new Bar("bar-thin", "tone-gold");
            playerCard.Add(playerSwing);
            arena.Add(playerCard);

            var vs = Ui.Div("vs-col");
            vs.Add(Ui.Text("VS", "vs"));
            killsText = Ui.Text("", "dim", "small", "center");
            vs.Add(killsText);
            arena.Add(vs);

            monsterCard = Ui.Div("card", "fighter", "monster");
            monsterCard.RegisterCallback<ClickEvent>(e => ClickMonster());
            monsterName = Ui.Text("", "fighter-name");
            monsterCard.Add(monsterName);
            var mArt = Ui.Div("fighter-art", "monster-art");
            monsterSprite = Art.Sprite(null, Art.Px3, "?", "fighter-sprite");
            HoverCard.Attach(monsterSprite, () =>
            {
                var fight = game.CurrentAction as CombatAction;
                return fight != null ? new HoverRef(WikiKind.Monster, fight.Monster.Id) : new HoverRef();
            });
            monsterSprite.Clear();
            monsterSprite.RemoveFromClassList("sprite-missing");
            mArt.Add(monsterSprite);
            monsterArtText = Ui.Text("", "fighter-art-text");
            mArt.Add(monsterArtText);
            monsterSplats = Ui.Div("splats");
            mArt.Add(monsterSplats);
            monsterCard.Add(mArt);
            monsterHp = new Bar("bar-hp", "tone-danger");
            monsterCard.Add(monsterHp);
            monsterHpText = Ui.Text("", "small", "center");
            monsterCard.Add(monsterHpText);
            monsterSwing = new Bar("bar-thin", "tone-danger");
            monsterCard.Add(monsterSwing);
            arena.Add(monsterCard);
            scroll.Add(arena);

            // ---- Settings ----
            var settings = Ui.Div("card", "combat-settings");
            var styleRow = Ui.Div("row", "settings-row");
            styleRow.Add(Ui.Text("Train", "settings-label"));
            foreach (CombatStyle style in Enum.GetValues(typeof(CombatStyle)))
            {
                var s = style;
                var b = Ui.Btn(s.ToString(), () => game.SetCombatStyle(s), "btn-toggle", "btn-small");
                b.userData = s;
                styleButtons.Add(b);
                styleRow.Add(b);
            }
            settings.Add(styleRow);
            var foodRow = Ui.Div("row", "settings-row");
            foodRow.Add(Ui.Text("Food", "settings-label"));
            foodText = Ui.Text("", "food-text");
            foodRow.Add(foodText);
            foodRow.Add(Ui.Btn("Change", game.CycleFood, "btn-ghost", "btn-small"));
            settings.Add(foodRow);
            scroll.Add(settings);

            // ---- Monsters ----
            scroll.Add(Ui.Text("Monsters", "section-title"));
            var list = Ui.Div("card-grid");
            foreach (var m in game.Content.MonsterList)
            {
                var monster = m;
                var card = Ui.Div("card", "monster-card");
                var top = Ui.Div("row");
                top.Add(HoverCard.Attach(Art.Badge(Art.Monster(m.Id), m.Name, "tone-danger"), WikiKind.Monster, m.Id));
                var info = Ui.Div("header-col");
                info.Add(HoverCard.Attach(Ui.Text(m.Name, "node-title"), WikiKind.Monster, m.Id));
                // Default action-card stat line: your attack speed and xp per kill; fills as the kill progresses.
                var timer = new ActionTimer("tone-danger");
                timer.SetStats(GameRules.PlayerAttackSeconds, CombatFormulas.XpPerKill(m));
                info.Add(timer);
                monsterTimers.Add(new KeyValuePair<MonsterDef, ActionTimer>(m, timer));
                info.Add(Ui.Text(m.Hitpoints + " HP  ·  max hit " + m.MaxHit + "  ·  attacks every " + Format.Seconds(m.AttackSeconds), "dim", "small", "monster-stats"));
                top.Add(info);
                card.Add(top);
                var dropIds = new List<string>();
                foreach (var d in m.Drops) dropIds.Add(d.ItemId);
                card.Add(WikiLinks.ItemList(game.Content, "Drops", dropIds,
                    i => m.Drops[i].Chance < 1 ? "(" + Math.Round(m.Drops[i].Chance * 100) + "%)" : null, "node-gives"));
                var fight = Ui.Btn("Fight", () => StartFight(monster), "btn-primary", "btn-small");
                card.Add(fight);
                card.Add(Ui.Btn("+ Queue", () => toasts.Enqueue(game, QueueEntry.DefaultFor(monster)), "btn-ghost", "btn-small", "queue-add"));
                fightButtons.Add(new KeyValuePair<MonsterDef, Button>(m, fight));
                list.Add(card);
            }
            scroll.Add(list);
        }

        public override void Unbind() { game.CombatHit -= OnHit; }

        void StartFight(MonsterDef m)
        {
            var ca = game.CurrentAction as CombatAction;
            if (ca != null && ca.Monster == m) { game.StopAction(); return; }
            string reason;
            if (!game.StartCombat(m.Id, out reason)) toasts.Show(reason, "toast-danger");
        }

        void ClickMonster()
        {
            if (!(game.CurrentAction is CombatAction)) return;
            game.ActiveClick();
            Ui.Pulse(monsterCard, "pulse");
        }

        void OnHit(CombatHitInfo h)
        {
            if (game.IsSimulating || Root.panel == null) return;
            var layer = h.ByPlayer ? monsterSplats : playerSplats;
            var splat = Ui.Text(h.Hit ? h.Damage.ToString() : "miss", "splat", h.Hit ? (h.ByPlayer ? "splat-dealt" : "splat-taken") : "splat-miss");
            splat.style.left = Length.Percent(25 + (float)rand.NextDouble() * 40);
            Ui.FloatUp(layer, splat, "splat-rise", 0.9f);
            if (h.Hit && !h.ByPlayer) { Ui.Pulse(playerCard, "hurt", 0.15f); Ui.Pulse(playerSprite, "struck", 0.08f); }
            if (h.Hit && h.ByPlayer) Ui.Pulse(monsterSprite, "struck", 0.08f);
        }

        public override void Refresh()
        {
            var st = game.State;
            int att = st.Level(SkillIds.Attack), str = st.Level(SkillIds.Strength), def = st.Level(SkillIds.Defence), hpl = st.Level(SkillIds.Hitpoints);
            if (new Stamp().Add(att).Add(str).Add(def).Add(hpl).Changed(ref levelsStamp))
                Ui.SetText(levels, "Attack " + att + "  ·  Strength " + str + "  ·  Defence " + def + "  ·  Hitpoints " + hpl);

            var ca = game.CurrentAction as CombatAction;
            double maxHp = PlayerHealth.Max(st);
            double hp = PlayerHealth.Current(st);
            playerHp.Set(hp / maxHp);
            playerHp.EnableInClassList("low", PlayerHealth.IsLow(st));
            if (new Stamp().Add((long)Math.Ceiling(hp)).Add(maxHp).Changed(ref hpStamp))
                Ui.SetText(playerHpText, (int)Math.Ceiling(hp) + " / " + (int)maxHp + " HP");
            playerSwing.Set(ca != null ? ca.PlayerSwing01 : 0);

            arena.EnableInClassList("idle", ca == null);
            if (ca != null)
            {
                var m = ca.Monster;
                Ui.SetText(monsterName, m.Name);
                var tex = Art.Monster(m.Id);
                Art.Set(monsterSprite, ca.MonsterAlive ? tex : null);
                Ui.SetText(monsterArtText, !ca.MonsterAlive ? "…" : tex == null ? Theme.Initials(m.Name) : "");
                monsterCard.EnableInClassList("respawning", !ca.MonsterAlive);
                monsterHp.Set(ca.MonsterAlive ? ca.MonsterHp / m.Hitpoints : 0);
                if (new Stamp().Add(ca.MonsterAlive).Add((long)ca.MonsterHp).Add(m).Add(ca.Kills).Changed(ref monsterStamp))
                {
                    Ui.SetText(monsterHpText, ca.MonsterAlive ? (int)ca.MonsterHp + " / " + m.Hitpoints + " HP" : "Respawning");
                    Ui.SetText(killsText, ca.Kills > 0 ? ca.Kills + " kills" : "click the enemy to strike faster");
                }
                monsterSwing.Set(ca.MonsterSwing01);
            }
            else
            {
                Ui.SetText(monsterName, "No enemy");
                Art.Set(monsterSprite, null);
                Ui.SetText(monsterArtText, "?");
                monsterHp.Set(0);
                monsterSwing.Set(0);
                Ui.SetText(monsterHpText, "Pick a monster below");
                Ui.SetText(killsText, "");
                monsterStamp = 0;
            }

            foreach (var b in styleButtons) b.EnableInClassList("on", (CombatStyle)b.userData == st.CombatStyle);
            if (new Stamp().Add(st.FoodItemId).Add(st.Bank.Count(st.FoodItemId)).Changed(ref foodStamp))
                Ui.SetText(foodText, Ui.FoodText(game) ?? "None");
            foreach (var kv in monsterTimers)
            {
                bool fighting = ca != null && ca.Monster == kv.Key && ca.MonsterAlive;
                kv.Value.Set(fighting ? 1 - ca.MonsterHp / kv.Key.Hitpoints : 0);
            }
            foreach (var kv in fightButtons)
            {
                bool fighting = ca != null && ca.Monster == kv.Key;
                Ui.SetText(kv.Value, fighting ? "Retreat" : "Fight");
                kv.Value.EnableInClassList("btn-danger", fighting);
                kv.Value.EnableInClassList("btn-primary", !fighting);
            }
        }
    }
}
