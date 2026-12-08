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
        // Magic style: a chip per spell (glyph icon, name, max hit, glyphs left for that many casts), shown only in Magic.
        readonly VisualElement spellRow;
        readonly List<KeyValuePair<SpellDef, VisualElement>> spellChips = new List<KeyValuePair<SpellDef, VisualElement>>();
        readonly List<KeyValuePair<SpellDef, Label>> spellCasts = new List<KeyValuePair<SpellDef, Label>>();
        long spellStamp;
        readonly List<KeyValuePair<MonsterDef, Button>> fightButtons = new List<KeyValuePair<MonsterDef, Button>>();
        readonly List<KeyValuePair<MonsterDef, ActionTimer>> monsterTimers = new List<KeyValuePair<MonsterDef, ActionTimer>>();
        readonly List<KeyValuePair<MonsterDef, Label>> oddsTexts = new List<KeyValuePair<MonsterDef, Label>>();
        readonly Dictionary<EquipSlot, VisualElement> slotBoxes = new Dictionary<EquipSlot, VisualElement>();
        readonly Label gearTotals;
        readonly Button equipBestBtn;
        long levelsStamp, foodStamp, hpStamp, monsterStamp, gearStamp;
        int gearVersion = 1;

        public CombatPanel(Game game, Toasts toasts) : base("panel", "combat-panel")
        {
            this.game = game;
            this.toasts = toasts;
            game.CombatHit += OnHit;
            game.EquipmentChanged += OnGearChanged;
            game.State.Bank.Changed += OnBankChanged;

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
            spellRow = Ui.Div("row", "settings-row", "spell-row");
            spellRow.Add(Ui.Text("Spell", "settings-label"));
            var spellPick = Ui.Div("row", "spell-pick");
            foreach (var sp in game.Content.SpellList)
            {
                var spell = sp;
                var own = sp.Glyphs[sp.Glyphs.Count - 1].ItemId; // the spell's own element
                var chip = Ui.Div("row", "spell-chip");
                chip.tooltip = sp.Name + " (Magic " + sp.Level + "): " + Spells.Describe(game.Content, sp);
                chip.Add(ItemIcon.Make(game.Content.Item(own), own, "icon-small"));
                var col2 = Ui.Div("spell-chip-col");
                col2.Add(Ui.Text(sp.Name, "spell-chip-name"));
                var casts = Ui.Text("", "spell-chip-casts");
                col2.Add(casts);
                chip.Add(col2);
                chip.RegisterCallback<ClickEvent>(e =>
                {
                    var why = game.SetSpell(spell.Id);
                    if (why != null) toasts.Show(why, "toast-danger");
                });
                spellChips.Add(new KeyValuePair<SpellDef, VisualElement>(sp, chip));
                spellCasts.Add(new KeyValuePair<SpellDef, Label>(sp, casts));
                spellPick.Add(chip);
            }
            spellRow.Add(spellPick);
            settings.Add(spellRow);
            var foodRow = Ui.Div("row", "settings-row");
            foodRow.Add(Ui.Text("Food", "settings-label"));
            foodText = Ui.Text("", "food-text");
            foodRow.Add(foodText);
            foodRow.Add(Ui.Btn("Change", game.CycleFood, "btn-ghost", "btn-small"));
            settings.Add(foodRow);
            scroll.Add(settings);

            // ---- Equipment: one box per slot (click to take off), totals, and "Equip best" ----
            var gear = Ui.Div("card", "gear-card");
            var gearHead = Ui.Div("row", "gear-head");
            var gearCol = Ui.Div("header-col");
            gearCol.Add(Ui.Text("Equipment", "node-title"));
            gearTotals = Ui.Text("", "dim", "small");
            gearCol.Add(gearTotals);
            gearHead.Add(gearCol);
            equipBestBtn = Ui.Btn("Equip best", EquipBest, "btn-secondary", "btn-small");
            equipBestBtn.tooltip = "Wear the best gear in your bank that your levels allow.";
            gearHead.Add(equipBestBtn);
            gear.Add(gearHead);
            var slots = Ui.Div("gear-slots");
            foreach (var slot in Gear.Slots)
            {
                var sl = slot;
                var box = Ui.Div("gear-slot");
                box.RegisterCallback<ClickEvent>(e => { if (game.Unequip(sl)) toasts.Show("Took off your " + Gear.SlotName(sl).ToLowerInvariant() + " gear", "toast-info"); });
                slotBoxes[slot] = box;
                slots.Add(box);
            }
            gear.Add(slots);
            gear.Add(Ui.Text("Smith gear from bars, craft staffs for Magic, or get rare pieces from monsters. Wear it from the bank or with Equip best.", "dim", "small", "gear-hint"));
            scroll.Add(gear);

            // ---- Monsters ----
            scroll.Add(Ui.Text("Monsters", "section-title"));
            var list = Ui.Div("card-grid");
            foreach (var m in game.Content.MonsterList)
            {
                var monster = m;
                var card = Ui.Div("card", "monster-card");
                // Same layout as skill node cards: art with "+ Queue" top-right, then the title with the time / xp box under it.
                var art = Ui.Div("node-art", "monster-card-art");
                art.Add(HoverCard.Attach(Art.Sprite(Art.Monster(m.Id), Art.Px3, m.Name, "node-sprite"), WikiKind.Monster, m.Id));
                art.Add(Ui.Btn("+ Queue", () => toasts.Enqueue(game, QueueEntry.DefaultFor(monster)), "btn-ghost", "btn-small", "queue-add"));
                card.Add(art);
                var info = Ui.Div("node-body");
                var titleRow = Ui.Div("row", "node-title-row");
                titleRow.Add(HoverCard.Attach(Ui.Text(m.Name, "node-title"), WikiKind.Monster, m.Id));
                // Default action-card stat line: your attack speed and xp per kill; fills as the kill progresses.
                var timer = new ActionTimer("tone-danger", "action-timer-inline");
                timer.SetStats(GameRules.PlayerAttackSeconds, CombatFormulas.XpPerKill(m));
                titleRow.Add(timer);
                info.Add(titleRow);
                monsterTimers.Add(new KeyValuePair<MonsterDef, ActionTimer>(m, timer));
                info.Add(Ui.Text(m.Hitpoints + " HP  ·  max hit " + m.MaxHit + "  ·  attacks every " + Format.Seconds(m.AttackSeconds), "dim", "small", "monster-stats"));
                info.Add(Ui.Text("Attack " + m.AttackLevel + "  ·  Defence " + m.DefenceLevel, "dim", "small"));
                var odds = Ui.Text("", "small", "monster-odds");
                info.Add(odds);
                oddsTexts.Add(new KeyValuePair<MonsterDef, Label>(m, odds));
                if (m.Drops.Count > 0) info.Add(LootTable.Make(game.Content, "monster:" + m.Id, m.Drops));
                var fight = Ui.Btn("Fight", () => StartFight(monster), "btn-primary", "btn-small");
                info.Add(fight);
                card.Add(info);
                fightButtons.Add(new KeyValuePair<MonsterDef, Button>(m, fight));
                list.Add(card);
            }
            scroll.Add(list);
        }

        public override void Unbind()
        {
            game.CombatHit -= OnHit;
            game.EquipmentChanged -= OnGearChanged;
            game.State.Bank.Changed -= OnBankChanged;
        }

        void OnGearChanged() { gearVersion++; }

        void OnBankChanged(string itemId, long delta)
        {
            var it = game.Content.Item(itemId);
            if (it != null && it.Equip != null) gearVersion++;
        }

        void EquipBest()
        {
            int n = game.EquipBest();
            toasts.Show(n > 0 ? "Equipped " + n + " better piece" + (n == 1 ? "" : "s") : "You're already wearing your best gear", "toast-info", null, Art.Skill("combat"));
        }

        /// <summary>Slot boxes, totals and each monster's odds; rebuilt only when gear, the bank's gear or levels change
        /// (max HP too: it decides which monsters are marked dangerous).</summary>
        void RefreshGear(int att, int str, int def, int mag)
        {
            var spell = CombatFormulas.Casting(game.Content, game.State);
            if (!new Stamp().Add((long)gearVersion).Add((long)att).Add((long)str).Add((long)def).Add((long)mag).Add(spell)
                .Add(PlayerHealth.Max(game.State)).Changed(ref gearStamp)) return;
            var c = game.Content;
            var st = game.State;
            bool better = false;
            foreach (var kv in slotBoxes)
            {
                var box = kv.Value;
                box.Clear();
                var worn = c.Item(Gear.Worn(st, kv.Key));
                var best = game.BestFor(kv.Key);
                bool up = best != null && (worn == null || best.Id != worn.Id);
                better |= up;
                box.EnableInClassList("empty", worn == null);
                box.EnableInClassList("upgrade", up);
                if (worn != null) box.Add(ItemIcon.Make(worn, worn.Id, "icon-large"));
                else box.Add(Ui.Div("gear-slot-empty"));
                box.Add(Ui.Text(worn != null ? worn.Name : Gear.SlotName(kv.Key), "small", "gear-slot-name"));
                box.tooltip = worn != null ? Gear.Describe(worn.Equip) + "\nClick to take off" : up ? "You have a " + best.Name + " for this slot" : "Empty";
            }
            equipBestBtn.EnableInClassList("btn-primary", better);
            equipBestBtn.EnableInClassList("btn-secondary", !better);
            var t = Gear.Totals(c, st);
            Ui.SetText(gearTotals, "Max hit " + CombatFormulas.PlayerMaxHit(c, st) + "  ·  accuracy +" + (spell != null ? (spell.Accuracy + t.MagicAccuracy) + " (" + spell.Name + (t.MagicAccuracy > 0 ? " + staff" : "") + ")" : t.Accuracy.ToString()) + "  ·  defence +" + t.Defence);
            foreach (var kv in oddsTexts)
            {
                double hit = CombatFormulas.PlayerHitChance(c, st, kv.Key), taken = CombatFormulas.MonsterHitChance(c, st, kv.Key);
                Ui.SetText(kv.Value, "You hit " + Format.Percent(hit) + "  ·  it hits " + Format.Percent(taken) + "  ·  ~" + Format.Seconds(Math.Round(CombatFormulas.SecondsPerKill(c, st, kv.Key))) + " per kill");
                kv.Value.EnableInClassList("danger-text", taken > 0.5 && kv.Key.MaxHit * 2 >= PlayerHealth.Max(st));
            }
        }

        /// <summary>Spell chips: shown in the Magic style; picked one gold, locked ones dim; "N casts" left from the bank.</summary>
        void RefreshSpells(int mag)
        {
            var st = game.State;
            bool magic = st.CombatStyle == CombatStyle.Magic;
            Ui.Show(spellRow, magic);
            if (!magic) return;
            var picked = Spells.Active(game.Content, st);
            var stamp = new Stamp().Add(picked).Add((long)mag);
            foreach (var kv in spellChips) foreach (var g in kv.Key.Glyphs) stamp = stamp.Add(st.Bank.Count(g.ItemId));
            if (!stamp.Changed(ref spellStamp)) return;
            foreach (var kv in spellChips)
            {
                kv.Value.EnableInClassList("picked", kv.Key == picked);
                kv.Value.EnableInClassList("locked", mag < kv.Key.Level);
            }
            foreach (var kv in spellCasts)
            {
                long casts = long.MaxValue;
                foreach (var g in kv.Key.Glyphs) casts = Math.Min(casts, st.Bank.Count(g.ItemId) / g.Count);
                Ui.SetText(kv.Value, mag < kv.Key.Level ? "Magic " + kv.Key.Level : "max " + kv.Key.MaxHit + "  ·  " + Format.Compact(casts) + " casts");
                kv.Value.EnableInClassList("short", mag >= kv.Key.Level && casts == 0);
            }
        }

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
            int mag = st.Level(SkillIds.Magic);
            if (new Stamp().Add(att).Add(str).Add(def).Add(hpl).Add(mag).Changed(ref levelsStamp))
                Ui.SetText(levels, "Attack " + att + "  ·  Strength " + str + "  ·  Defence " + def + "  ·  Hitpoints " + hpl + "  ·  Magic " + mag);
            RefreshGear(att, str, def, mag);
            RefreshSpells(mag);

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
