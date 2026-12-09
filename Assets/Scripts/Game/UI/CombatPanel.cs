using System;
using System.Collections.Generic;
using UnityEngine.UIElements;
using Rovlem.Util;

namespace Rovlem.Unity.UI
{
    /// <summary>
    /// Idle combat: combat levels, the style your weapon sets and the three skill trees, the arena (player vs monster with HP and swing bars, floating
    /// damage numbers, click the monster to attack sooner), food choice, the route map of areas from town outward
    /// (Areas.cs), and the selected area's monsters.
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
        readonly Label foodText;
        readonly List<KeyValuePair<MonsterDef, Button>> fightButtons = new List<KeyValuePair<MonsterDef, Button>>();
        readonly List<KeyValuePair<MonsterDef, ActionTimer>> monsterTimers = new List<KeyValuePair<MonsterDef, ActionTimer>>();
        readonly List<KeyValuePair<MonsterDef, Label>> oddsTexts = new List<KeyValuePair<MonsterDef, Label>>();
        readonly Dictionary<EquipSlot, VisualElement> slotBoxes = new Dictionary<EquipSlot, VisualElement>();
        readonly Label gearTotals, styleText;
        readonly Button equipBestBtn;
        readonly List<KeyValuePair<string, VisualElement>> styleChips = new List<KeyValuePair<string, VisualElement>>();
        readonly List<KeyValuePair<string, Label>> styleLabels = new List<KeyValuePair<string, Label>>();
        readonly List<KeyValuePair<string, Label>> stylePoints = new List<KeyValuePair<string, Label>>();
        long styleStamp, areaStamp;
        // Magic style: a chip per spell (glyph icon, name, casts left) plus "None"; shown only while a staff is worn.
        readonly VisualElement spellRow;
        readonly List<KeyValuePair<SpellDef, VisualElement>> spellChips = new List<KeyValuePair<SpellDef, VisualElement>>();
        readonly List<KeyValuePair<SpellDef, Label>> spellCasts = new List<KeyValuePair<SpellDef, Label>>();
        long spellStamp;
        // Route map: one stop per area, town outward. The monster list shows the selected area only.
        readonly List<AreaStop> stops = new List<AreaStop>();
        readonly List<KeyValuePair<MonsterDef, VisualElement>> monsterCards = new List<KeyValuePair<MonsterDef, VisualElement>>();
        readonly Label areaTitle, areaFlavour, areaLock;
        AreaDef selectedArea;
        string followedMonster;

        sealed class AreaStop
        {
            public AreaDef Area;
            public VisualElement Root;
            public Label Sub;
        }
        long levelsStamp, foodStamp, hpStamp, monsterStamp, gearStamp;
        int gearVersion = 1;

        public CombatPanel(Game game, Toasts toasts) : base("panel", "combat-panel")
        {
            this.game = game;
            this.toasts = toasts;
            game.CombatHit += OnHit;
            game.EquipmentChanged += OnGearChanged;
            game.TalentsChanged += OnGearChanged;
            game.State.Bank.Changed += OnBankChanged;
            game.SpellOut += OnSpellOut;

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
            var foodRow = Ui.Div("row", "settings-row");
            foodRow.Add(Ui.Text("Food", "settings-label"));
            foodText = Ui.Text("", "food-text");
            foodRow.Add(foodText);
            foodRow.Add(Ui.Btn("Change", game.CycleFood, "btn-ghost", "btn-small"));
            settings.Add(foodRow);
            scroll.Add(settings);

            // ---- Combat style and skill trees: one chip per style (opens its tree), gold dot when points are unspent ----
            var styles = Ui.Div("card", "style-card");
            styles.Add(Ui.Text("Skill trees: click a style to open its tree", "node-title"));
            styleText = Ui.Text("", "dim", "small");
            styles.Add(styleText);
            var chips = Ui.Div("chip-row", "style-chips");
            foreach (var id in CombatStyle.Skills)
            {
                var sk = game.Content.Skill(id);
                if (sk == null) continue;
                string skillId = id;
                var chip = Ui.Div("chip", "style-chip");
                chip.Add(Art.Sprite(Art.Skill(id), Art.Px1, sk.Name, "chip-icon"));
                var label = Ui.Text("", "chip-label");
                chip.Add(label);
                var pts = Ui.Text("", "style-points");
                chip.Add(pts);
                chip.RegisterCallback<ClickEvent>(e => SkillTree.Open(chip, game, skillId));
                HoverCard.Hint(chip, "Open the " + sk.Name + " skill tree");
                chips.Add(chip);
                styleChips.Add(new KeyValuePair<string, VisualElement>(id, chip));
                styleLabels.Add(new KeyValuePair<string, Label>(id, label));
                stylePoints.Add(new KeyValuePair<string, Label>(id, pts));
            }
            styles.Add(chips);
            spellRow = Ui.Div("spell-row");
            spellRow.Add(Ui.Text("Spell: each attack uses its glyphs for more damage and accuracy", "dim", "small"));
            var spellPick = Ui.Div("chip-row", "spell-pick");
            var none = Ui.Div("chip", "spell-chip");
            none.Add(Ui.Text("None", "spell-chip-name"));
            none.RegisterCallback<ClickEvent>(e => game.SetSpell(null));
            HoverCard.Hint(none, "Plain staff: no glyphs used");
            spellChips.Add(new KeyValuePair<SpellDef, VisualElement>(null, none));
            spellPick.Add(none);
            foreach (var sp in game.Content.SpellList)
            {
                var spell = sp;
                var own = sp.Glyphs[sp.Glyphs.Count - 1].ItemId; // the spell's own element
                var chip = Ui.Div("chip", "spell-chip");
                HoverCard.Hint(chip, sp.Name + " (Magic " + sp.Level + ")\n" + Spells.Describe(game.Content, sp));
                chip.Add(ItemIcon.Make(game.Content.Item(own), own, "icon-small"));
                var spellCol = Ui.Div("spell-chip-col");
                spellCol.Add(Ui.Text(sp.Name, "spell-chip-name"));
                var casts = Ui.Text("", "spell-chip-casts");
                spellCol.Add(casts);
                chip.Add(spellCol);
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
            styles.Add(spellRow);
            scroll.Add(styles);

            // ---- Equipment: one box per slot (click to take off), totals, and "Equip best" ----
            var gear = Ui.Div("card", "gear-card");
            var gearHead = Ui.Div("row", "gear-head");
            var gearCol = Ui.Div("header-col");
            gearCol.Add(Ui.Text("Equipment", "node-title"));
            gearTotals = Ui.Text("", "dim", "small");
            gearCol.Add(gearTotals);
            gearHead.Add(gearCol);
            equipBestBtn = Ui.Btn("Equip best", EquipBest, "btn-secondary", "btn-small");
            HoverCard.Hint(equipBestBtn, "Wear the best gear in your bank that your levels allow.");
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
            gear.Add(Ui.Text("Your weapon sets your style: swords are Melee, bows Ranged, staves Magic. Smith swords and armour from bars, craft bows and staves from logs, or get rare pieces from monsters. Wear gear from the bank or with Equip best.", "dim", "small", "gear-hint"));
            scroll.Add(gear);

            // ---- Route map: areas from town outward ----
            scroll.Add(Ui.Text("Route from town", "section-title"));
            var route = Ui.Div("route");
            for (int i = 0; i < game.Content.AreaList.Count; i++)
            {
                var a = game.Content.AreaList[i];
                if (i > 0) route.Add(Ui.Div("route-link"));
                var stop = new AreaStop { Area = a, Root = Ui.Div("route-stop") };
                var icon = Ui.Div("route-icon");
                icon.Add(Art.Sprite(a.MonsterIds.Count > 0 ? Art.Monster(a.MonsterIds[0]) : null, Art.Px1, a.Name, "route-sprite"));
                icon.Add(Ui.Div("route-lock"));
                stop.Root.Add(icon);
                stop.Root.Add(Ui.Text(a.Name, "route-name"));
                stop.Sub = Ui.Text("", "route-sub");
                stop.Root.Add(stop.Sub);
                var area = a;
                stop.Root.RegisterCallback<ClickEvent>(e => { selectedArea = area; areaStamp = 0; });
                HoverCard.Hint(stop.Root, a.Flavour);
                route.Add(stop.Root);
                stops.Add(stop);
            }
            scroll.Add(route);

            // ---- Monsters of the selected area ----
            var areaHead = Ui.Div("area-head");
            areaTitle = Ui.Text("", "node-title");
            areaHead.Add(areaTitle);
            areaFlavour = Ui.Text("", "dim", "small");
            areaHead.Add(areaFlavour);
            areaLock = Ui.Text("", "small", "area-lock");
            areaHead.Add(areaLock);
            scroll.Add(areaHead);
            var list = Ui.Div("card-grid");
            foreach (var m in game.Content.MonsterList)
            {
                var monster = m;
                var card = Ui.Div("card", "monster-card");
                monsterCards.Add(new KeyValuePair<MonsterDef, VisualElement>(m, card));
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
                timer.SetStats(CombatFormulas.AttackSeconds(game.Content, game.State), CombatFormulas.XpPerKill(m));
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
            game.TalentsChanged -= OnGearChanged;
            game.State.Bank.Changed -= OnBankChanged;
            game.SpellOut -= OnSpellOut;
        }

        void OnSpellOut(SpellDef sp)
        {
            if (game.IsSimulating) return;
            toasts.Show("Out of glyphs for " + sp.Name + ": fighting with your plain staff", "toast-danger");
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

        /// <summary>Slot boxes, totals and each monster's odds; rebuilt only when gear, the bank's gear, talents, levels or
        /// attack speed change (max HP too: it decides which monsters are marked dangerous).</summary>
        void RefreshGear(long levels)
        {
            if (!new Stamp().Add((long)gearVersion).Add(levels).Add(PlayerHealth.Max(game.State)).Add(Spells.Casting(game.Content, game.State))
                .Add((long)(CombatFormulas.AttackSeconds(game.Content, game.State) * 1000)).Changed(ref gearStamp)) return;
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
                HoverCard.Hint(box, worn != null ? Gear.Describe(worn.Equip) + "\nClick to take off" : up ? "You have a " + best.Name + " for this slot" : "Empty");
            }
            equipBestBtn.EnableInClassList("btn-primary", better);
            equipBestBtn.EnableInClassList("btn-secondary", !better);
            var t = Gear.Totals(c, st);
            double swing = CombatFormulas.AttackSeconds(c, st);
            Ui.SetText(gearTotals, "Max hit " + CombatFormulas.PlayerMaxHit(c, st) + "  ·  every " + Format.Seconds(swing) + "  ·  accuracy +" + t.Accuracy + "  ·  defence +" + t.Defence);
            foreach (var kv in monsterTimers) kv.Value.SetStats(swing, CombatFormulas.XpPerKill(kv.Key));
            foreach (var kv in oddsTexts)
            {
                double hit = CombatFormulas.PlayerHitChance(c, st, kv.Key), taken = CombatFormulas.MonsterHitChance(c, st, kv.Key);
                Ui.SetText(kv.Value, "You hit " + Format.Percent(hit) + "  ·  it hits " + Format.Percent(taken) + "  ·  ~" + Format.Seconds(Math.Round(CombatFormulas.SecondsPerKill(c, st, kv.Key))) + " per kill");
                kv.Value.EnableInClassList("danger-text", CombatFormulas.IsDangerous(c, st, kv.Key));
            }
        }

        /// <summary>Spell chips: shown in the Magic style; picked one gold, locked ones dim; casts left from the bank.</summary>
        void RefreshSpells()
        {
            var c = game.Content;
            var st = game.State;
            bool magic = CombatStyle.Of(c, st) == SkillIds.Magic && c.SpellList.Count > 0;
            Ui.Show(spellRow, magic);
            if (!magic) return;
            int mag = st.Level(SkillIds.Magic);
            var picked = Spells.Picked(c, st);
            var stamp = new Stamp().Add(picked).Add((long)mag);
            foreach (var kv in spellCasts) foreach (var g in kv.Key.Glyphs) stamp = stamp.Add(st.Bank.Count(g.ItemId));
            if (!stamp.Changed(ref spellStamp)) return;
            foreach (var kv in spellChips)
            {
                kv.Value.EnableInClassList("picked", kv.Key == picked);
                kv.Value.EnableInClassList("locked", kv.Key != null && mag < kv.Key.Level);
            }
            foreach (var kv in spellCasts)
            {
                long casts = Spells.CastsLeft(st, kv.Key);
                Ui.SetText(kv.Value, mag < kv.Key.Level ? "Magic " + kv.Key.Level : Format.Compact(casts) + " casts");
                kv.Value.EnableInClassList("short", mag >= kv.Key.Level && casts == 0);
            }
        }

        void StartFight(MonsterDef m)
        {
            var ca = game.CurrentAction as CombatAction;
            if (ca != null && ca.Monster == m) { game.StopAction(); return; }
            // A locked monster's button explains why instead of starting.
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
            var splat = Ui.Text(h.Hit ? h.Damage + (h.Crit ? "!" : "") : "miss", "splat", h.Hit ? (h.ByPlayer ? "splat-dealt" : "splat-taken") : "splat-miss");
            splat.EnableInClassList("splat-crit", h.Crit);
            splat.style.left = Length.Percent(25 + (float)rand.NextDouble() * 40);
            Ui.FloatUp(layer, splat, "splat-rise", 0.9f);
            if (h.Hit && !h.ByPlayer) { Ui.Pulse(playerCard, "hurt", 0.15f); Ui.Pulse(playerSprite, "struck", 0.08f); }
            if (h.Hit && h.ByPlayer) Ui.Pulse(monsterSprite, "struck", 0.08f);
        }

        public override void Refresh()
        {
            var st = game.State;
            var c = game.Content;
            int hpl = st.Level(SkillIds.Hitpoints);
            long styleLevels = 0;
            foreach (var id in CombatStyle.Skills) styleLevels = styleLevels * 100 + st.Level(id);
            if (new Stamp().Add(styleLevels).Add(hpl).Changed(ref levelsStamp))
            {
                var parts = new List<string>();
                foreach (var id in CombatStyle.Skills) parts.Add(c.Skill(id).Name + " " + st.Level(id));
                parts.Add("Hitpoints " + hpl);
                Ui.SetText(levels, string.Join("  ·  ", parts.ToArray()));
            }
            RefreshGear(styleLevels);
            RefreshSpells();
            string style = CombatStyle.Of(c, st);
            if (new Stamp().Add(style).Add(styleLevels).Add((long)gearVersion).Changed(ref styleStamp))
            {
                Ui.SetText(styleText, "Fighting with " + c.Skill(style).Name + " (your weapon decides). One skill point every "
                    + GameRules.LevelsPerSkillPoint + " levels of a style, for its tree.");
                foreach (var kv in styleChips) kv.Value.EnableInClassList("selected", kv.Key == style);
                foreach (var kv in styleLabels) Ui.SetText(kv.Value, c.Skill(kv.Key).Name + " " + st.Level(kv.Key));
                foreach (var kv in stylePoints)
                {
                    int free = Talents.PointsFree(c, st, kv.Key);
                    Ui.SetText(kv.Value, free > 0 ? free.ToString() : "");
                    Ui.Show(kv.Value, free > 0);
                }
            }

            var ca = game.CurrentAction as CombatAction;
            double maxHp = PlayerHealth.Max(st);
            double hp = PlayerHealth.Current(st);
            playerHp.Set(hp / maxHp);
            playerHp.EnableInClassList("low", PlayerHealth.IsLow(st));
            if (new Stamp().Add(PlayerHealth.Shown(st)).Add(maxHp).Changed(ref hpStamp))
                Ui.SetText(playerHpText, Ui.HpText(st) + " HP");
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
                Ui.SetText(monsterHpText, "Pick a foe on the route below");
                Ui.SetText(killsText, "");
                monsterStamp = 0;
            }

            if (new Stamp().Add(st.FoodItemId).Add(st.Bank.Count(st.FoodItemId)).Changed(ref foodStamp))
                Ui.SetText(foodText, Ui.FoodText(game) ?? "None");
            foreach (var kv in monsterTimers)
            {
                bool fighting = ca != null && ca.Monster == kv.Key && ca.MonsterAlive;
                kv.Value.Set(fighting ? 1 - ca.MonsterHp / kv.Key.Hitpoints : 0);
            }
            RefreshRoute(ca);
            foreach (var kv in fightButtons)
            {
                bool fighting = ca != null && ca.Monster == kv.Key;
                var area = c.AreaOf(kv.Key.Id); // not Areas.Locked: that builds a message string every frame
                bool locked = !fighting && area != null && !Areas.IsOpen(st, area);
                Ui.SetText(kv.Value, fighting ? "Retreat" : locked ? "Locked" : "Fight");
                kv.Value.EnableInClassList("btn-danger", fighting);
                kv.Value.EnableInClassList("btn-primary", !fighting && !locked);
                kv.Value.EnableInClassList("btn-locked", locked);
            }
        }

        /// <summary>Route stops (open, locked with progress, where you fight) and which monster cards show. The selection
        /// follows the fight when it changes; otherwise it starts on the furthest open area.</summary>
        void RefreshRoute(CombatAction ca)
        {
            var c = game.Content;
            var st = game.State;
            string fighting = ca != null ? ca.Monster.Id : null;
            if (fighting != followedMonster)
            {
                followedMonster = fighting;
                var here = c.AreaOf(fighting);
                if (here != null) selectedArea = here;
            }
            if (selectedArea == null)
                foreach (var a in c.AreaList) if (Areas.IsOpen(st, a)) selectedArea = a;
            var fightArea = c.AreaOf(fighting);
            long progress = 0;
            foreach (var s in stops) progress = progress * 31 + Areas.Progress(st, s.Area) + (Areas.IsOpen(st, s.Area) ? 1000 : 0);
            if (!new Stamp().Add(selectedArea).Add(fightArea).Add(progress).Changed(ref areaStamp)) return;

            foreach (var s in stops)
            {
                var a = s.Area;
                bool open = Areas.IsOpen(st, a);
                s.Root.EnableInClassList("locked", !open);
                s.Root.EnableInClassList("selected", a == selectedArea);
                s.Root.EnableInClassList("here", a == fightArea);
                Ui.SetText(s.Sub, open ? (a.Leagues == 0 ? "In town" : a.Leagues + " league" + (a.Leagues == 1 ? "" : "s"))
                    : Areas.Progress(st, a) + " / " + a.UnlockKills);
            }
            if (selectedArea == null) return;
            Ui.SetText(areaTitle, selectedArea.Name + (selectedArea.Leagues == 0 ? "  ·  in town" : "  ·  " + selectedArea.Leagues + " league" + (selectedArea.Leagues == 1 ? "" : "s") + " from town"));
            Ui.SetText(areaFlavour, selectedArea.Flavour);
            var gate = c.Monster(selectedArea.UnlockMonsterId);
            bool lockedArea = !Areas.IsOpen(st, selectedArea);
            Ui.SetText(areaLock, lockedArea && gate != null
                ? "Locked: defeat " + selectedArea.UnlockKills + " " + gate.Name + " to travel here (" + Areas.Progress(st, selectedArea) + "/" + selectedArea.UnlockKills + ")" : "");
            Ui.Show(areaLock, lockedArea);
            foreach (var kv in monsterCards)
            {
                Ui.Show(kv.Value, c.AreaOf(kv.Key.Id) == selectedArea);
                kv.Value.EnableInClassList("locked", lockedArea);
            }
        }
    }
}
