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
        int kills;

        public CombatPanel(Game game, Toasts toasts) : base("panel", "combat-panel")
        {
            this.game = game;
            this.toasts = toasts;
            game.CombatHit += OnHit;
            game.MonsterKilled += OnKilled;

            var header = Ui.Div("panel-header");
            header.Add(Art.Badge(Art.Skill("combat"), "Combat", Theme.Danger));
            var col = Ui.Div("header-col");
            col.Add(Ui.Text("Combat", "h1"));
            levels = Ui.Text("", "dim", "small");
            col.Add(levels);
            header.Add(col);
            Root.Add(header);

            var scroll = new ScrollView();
            scroll.AddToClassList("panel-scroll");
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
            playerHp = new Bar("bar-hp");
            playerHp.SetColor(Theme.Good);
            playerCard.Add(playerHp);
            playerHpText = Ui.Text("", "small", "center");
            playerCard.Add(playerHpText);
            playerSwing = new Bar("bar-thin");
            playerSwing.SetColor(Theme.Gold);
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
            monsterHp = new Bar("bar-hp");
            monsterHp.SetColor(Theme.Danger);
            monsterCard.Add(monsterHp);
            monsterHpText = Ui.Text("", "small", "center");
            monsterCard.Add(monsterHpText);
            monsterSwing = new Bar("bar-thin");
            monsterSwing.SetColor(Theme.Danger);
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
                var b = Ui.Btn(s.ToString(), () => game.State.CombatStyle = s, "btn-toggle", "btn-small");
                b.userData = s;
                styleButtons.Add(b);
                styleRow.Add(b);
            }
            settings.Add(styleRow);
            var foodRow = Ui.Div("row", "settings-row");
            foodRow.Add(Ui.Text("Food", "settings-label"));
            foodText = Ui.Text("", "food-text");
            foodRow.Add(foodText);
            foodRow.Add(Ui.Btn("Change", CycleFood, "btn-ghost", "btn-small"));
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
                top.Add(HoverCard.Attach(Art.Badge(Art.Monster(m.Id), m.Name, Theme.Danger), WikiKind.Monster, m.Id));
                var info = Ui.Div("header-col");
                info.Add(HoverCard.Attach(Ui.Text(m.Name, "node-title"), WikiKind.Monster, m.Id));
                info.Add(Ui.Text(m.Hitpoints + " HP  ·  max hit " + m.MaxHit + "  ·  " + Format.Seconds(m.AttackSeconds) + " attack", "dim", "small"));
                top.Add(info);
                card.Add(top);
                var dropIds = new List<string>();
                foreach (var d in m.Drops) dropIds.Add(d.ItemId);
                card.Add(WikiLinks.ItemList(game.Content, "Drops", dropIds,
                    i => m.Drops[i].Chance < 1 ? "(" + Math.Round(m.Drops[i].Chance * 100) + "%)" : null, "node-gives"));
                var fight = Ui.Btn("Fight", () => StartFight(monster), "btn-primary", "btn-small");
                card.Add(fight);
                card.Add(Ui.Btn("+ Queue", () =>
                {
                    var entry = QueueEntry.Combat(monster.Id, QueueLimit.Actions, 50);
                    game.Enqueue(entry);
                    toasts.Show("Queued " + entry.What(game.Content) + " (" + entry.LimitText() + ")", "toast-info", Theme.Gold, null, 2f);
                }, "btn-ghost", "btn-small", "queue-add"));
                fightButtons.Add(new KeyValuePair<MonsterDef, Button>(m, fight));
                list.Add(card);
            }
            scroll.Add(list);
        }

        void StartFight(MonsterDef m)
        {
            var ca = game.CurrentAction as CombatAction;
            if (ca != null && ca.Monster == m) { game.StopAction(); return; }
            string reason;
            if (!game.StartCombat(m.Id, out reason)) toasts.Show(reason, "toast-danger");
            kills = 0;
        }

        void ClickMonster()
        {
            if (!(game.CurrentAction is CombatAction)) return;
            game.ActiveClick();
            Ui.Pulse(monsterCard, "pulse");
        }

        void CycleFood()
        {
            var foods = new List<string> { null };
            foreach (var it in game.Content.ItemList)
                if (it.Heal > 0 && game.State.Bank.Has(it.Id)) foods.Add(it.Id);
            int i = foods.IndexOf(game.State.FoodItemId);
            game.State.FoodItemId = foods[(i + 1) % foods.Count];
        }

        void OnHit(CombatHitInfo h)
        {
            if (game.IsSimulating || Root.panel == null) return;
            var layer = h.ByPlayer ? monsterSplats : playerSplats;
            var splat = Ui.Text(h.Hit ? h.Damage.ToString() : "miss", "splat", h.Hit ? (h.ByPlayer ? "splat-dealt" : "splat-taken") : "splat-miss");
            splat.style.left = Length.Percent(25 + (float)rand.NextDouble() * 40);
            layer.Add(splat);
            UiRoot.After(0.02f, () => splat.AddToClassList("splat-rise"));
            UiRoot.After(0.9f, () => splat.RemoveFromHierarchy());
            if (h.Hit && !h.ByPlayer) { Ui.Pulse(playerCard, "hurt", 0.15f); Ui.Pulse(playerSprite, "struck", 0.08f); }
            if (h.Hit && h.ByPlayer) Ui.Pulse(monsterSprite, "struck", 0.08f);
        }

        void OnKilled(string monsterId)
        {
            if (game.IsSimulating) return;
            kills++;
        }

        public override void Refresh()
        {
            var st = game.State;
            Ui.SetText(levels, "Attack " + st.Level(SkillIds.Attack) + "  ·  Strength " + st.Level(SkillIds.Strength)
                + "  ·  Defence " + st.Level(SkillIds.Defence) + "  ·  Hitpoints " + st.Level(SkillIds.Hitpoints));

            var ca = game.CurrentAction as CombatAction;
            double maxHp = CombatFormulas.PlayerMaxHp(st.Level(SkillIds.Hitpoints));
            double hp = st.PlayerHp < 0 ? maxHp : st.PlayerHp;
            playerHp.Set(hp / maxHp);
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
                Ui.SetText(monsterHpText, ca.MonsterAlive ? (int)ca.MonsterHp + " / " + m.Hitpoints + " HP" : "Respawning");
                monsterSwing.Set(ca.MonsterSwing01);
                Ui.SetText(killsText, kills > 0 ? kills + " kills" : "click the enemy to strike faster");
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
            }

            foreach (var b in styleButtons) b.EnableInClassList("on", (CombatStyle)b.userData == st.CombatStyle);
            var food = game.Content.Item(st.FoodItemId);
            Ui.SetText(foodText, food == null ? "None" : food.Name + " ×" + Format.Compact(st.Bank.Count(food.Id)) + "  (heals " + food.Heal + ")");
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
