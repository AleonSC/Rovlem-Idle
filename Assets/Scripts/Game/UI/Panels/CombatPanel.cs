using System;
using System.Collections.Generic;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Idle combat: a skill-page header for the style you fight with (CombatPanel.Header.cs), the fight scene (<see cref="CombatScene"/>: you and the monster trading blows in the
    /// area's backdrop; your nameplate with HP and the eat line at its top left), the loadout bar (Rotation, Style, Food,
    /// Gear buttons that open their popups; CombatPanel.Bar.cs), the route of areas from town outward in one sideways row
    /// (Areas.cs), and the selected area's monsters. The route and the monsters fold under centred headers.
    /// </summary>
    public sealed partial class CombatPanel : Panel
    {
        readonly Game game;
        readonly Toasts toasts;

        string setStyle; // the combat set's style (read inside its preview), for the header
        readonly CombatScene scene;
        readonly FoodBox foodBox;
        readonly ReaperCard reaper;
        readonly List<FightView> fightViews = new List<FightView>();
        readonly List<KeyValuePair<MonsterDef, ActionTimer>> monsterTimers = new List<KeyValuePair<MonsterDef, ActionTimer>>();
        readonly List<MonsterOdds> oddsViews = new List<MonsterOdds>();

        /// <summary>A monster card's fight controls: the card (gold and glowing while you fight it, dim otherwise), the Fight
        /// button (grey "Locked" while its area is shut) and the plain Retreat button shown while fighting.</summary>
        sealed class FightView
        {
            public MonsterDef Monster;
            public VisualElement Card;
            public Button Fight, Retreat;
        }

        /// <summary>A monster card's live parts: the LV tag, and your odds over its odds.</summary>
        sealed class MonsterOdds
        {
            public MonsterDef Monster;
            public Label Level, YouHit, YouSub, ItHit, ItSub;
            /// <summary>The armour tier tag on the portrait's bottom edge (null if the monster needs none) and its text.</summary>
            public VisualElement Armour;
            public Label ArmourText;
            public Bar YouBar, ItBar;
        }

        /// <summary>By <see cref="Matchup"/>: the monster's level against your combat level.</summary>
        static readonly string[] MatchupClasses = { "matchup-within", "matchup-stretch", "matchup-beyond" };

        /// <summary>One row of a monster card's odds box: icon, "You hit" / "It hits", a bar of the hit chance, the chance
        /// in bold, and a dim line at the end ("every 2.4s" / "max 3 dmg").</summary>
        static VisualElement VersusSide(string who, string side, UnityEngine.Texture2D icon, string tone, out Label hit, out Bar bar, out Label sub)
        {
            var row = Ui.Div("versus-side", "versus-" + side);
            row.Add(Art.Sprite(icon, 0, who, "versus-icon"));
            row.Add(Ui.Text(who, "versus-who"));
            bar = new Bar("versus-bar", tone);
            row.Add(bar);
            hit = Ui.Text("", "versus-hit");
            row.Add(hit);
            sub = Ui.Text("", "versus-sub");
            row.Add(sub);
            return row;
        }

        /// <summary>A monster stat chip: icon, the number in bold, a dim label ("HP").</summary>
        static VisualElement StatChip(UnityEngine.Texture2D icon, string value, string label, string kind, string hint)
        {
            var chip = Ui.Div("row", "monster-stat", kind);
            chip.Add(Art.Sprite(icon, 0, label, "monster-stat-icon"));
            chip.Add(Ui.Text(value, "monster-stat-value"));
            chip.Add(Ui.Text(label, "monster-stat-label"));
            HoverCard.Hint(chip, hint);
            return chip;
        }
        GearDoll gearDoll;
        Label gearMaxHit, gearSpeed, gearAccuracy, gearDefence, treePoints;
        Button treeBtn;
        // Abilities box: the stance chips of Melee and Archery (one row per style), shown for the style you fight with.
        readonly List<KeyValuePair<string, VisualElement>> stanceRows = new List<KeyValuePair<string, VisualElement>>();
        readonly List<KeyValuePair<StanceDef, VisualElement>> stanceChips = new List<KeyValuePair<StanceDef, VisualElement>>();
        long stanceStamp;
        readonly List<KeyValuePair<string, VisualElement>> styleChips = new List<KeyValuePair<string, VisualElement>>();
        readonly List<KeyValuePair<string, Label>> styleLabels = new List<KeyValuePair<string, Label>>();
        long styleStamp, areaStamp;
        // Sorcery style: a chip per spell (glyph icon, name, casts left); shown only while a staff is worn.
        VisualElement spellRow;
        readonly List<KeyValuePair<SpellDef, VisualElement>> spellChips = new List<KeyValuePair<SpellDef, VisualElement>>();
        readonly List<KeyValuePair<SpellDef, Label>> spellCasts = new List<KeyValuePair<SpellDef, Label>>();
        long spellStamp;
        // Archery style: a chip per arrow (icon, name, how many); the one being fired is gold. Shown only while a bow is worn.
        VisualElement arrowRow;
        // Scouting reports (Cartography): an on/off switch and how many the bank holds; shown while you have any.
        VisualElement reportRow;
        Button reportOn, reportOff;
        Label reportCount;
        long reportStamp = -1;
        readonly List<KeyValuePair<ItemDef, VisualElement>> arrowChips = new List<KeyValuePair<ItemDef, VisualElement>>();
        readonly List<KeyValuePair<ItemDef, Label>> arrowCounts = new List<KeyValuePair<ItemDef, Label>>();
        long arrowStamp;
        // Route map: one stop per area, town outward. The monster list shows the selected area only.
        readonly List<AreaStop> stops = new List<AreaStop>();
        readonly List<VisualElement> routeLinks = new List<VisualElement>(); // routeLinks[i] sits before stops[i + 1]
        readonly List<KeyValuePair<MonsterDef, VisualElement>> monsterCards = new List<KeyValuePair<MonsterDef, VisualElement>>();
        Label areaTitle, areaFlavour, areaLock;
        Carousel routeScroll;
        AreaDef selectedArea;
        string followedMonster;

        sealed class AreaStop
        {
            public AreaDef Area;
            public VisualElement Root;
            public Label Sub;
        }
        long gearStamp, combatSetStamp;
        readonly Action<long> refreshCombatSet;
        readonly Action<int> fillLoadout;
        int gearVersion = 1;

        /// <param name="openGear">Opens the Gear window at a slot (a pocket in the Gear popup: pockets are shared).</param>
        /// <param name="openSkill">Opens a skill's page (Edit abilities opens the style's).</param>
        public CombatPanel(Game game, Toasts toasts, Action<EquipSlot> openGear, Action<string> openSkill) : base("panel", "combat-panel")
        {
            this.game = game;
            this.toasts = toasts;
            this.openSkill = openSkill;
            game.AbilitiesChanged += OnGearChanged;
            refreshCombatSet = RefreshCombatSet;
            fillLoadout = FillLoadout;
            game.EquipmentChanged += OnGearChanged;
            game.TalentsChanged += OnGearChanged;
            game.State.Bank.Changed += OnBankChanged;

            // ---- Header: like a skill page's, for the style you fight with ----
            Root.Add(BuildHeader());

            var scroll = new Carousel("panel-scroll");

            // ---- Fight scene in a banner frame (above the scrolling list, like a skill's work scene) ----
            scene = new CombatScene(game);
            var sceneFrame = Banner.Card("scene-card", "combat-scene-frame");
            sceneFrame.Add(scene.Root);
            foodBox = new FoodBox(game, false, true); // only its picker popup is used (the bar's Food button)
            // Both nameplates in one strip: over the scene's top corners, or under the scene in portrait (USS).
            var plates = Ui.Div("combat-plates");
            plates.pickingMode = PickingMode.Ignore;
            plates.Add(BuildYouPlate()); // your HP, top left
            plates.Add(scene.MonsterPlate); // the enemy's, top right
            sceneFrame.Add(plates);
            Root.Add(sceneFrame);
            Root.Add(scroll);

            // The Reaper's claim (he waits, his Keep, the Mark) first: it's what stops you fighting.
            reaper = new ReaperCard(game, toasts);
            scroll.Add(reaper.Root);
            // The loadout bar: Rotation, Style, Food and Gear, each opening its popup.
            gearBody = BuildGear(openGear); // shown in the Gear popup
            scroll.Add(BuildLoadoutBar());

            BuildRoute(scroll);
            BuildMonsterList(scroll);
        }

        /// <summary>The style tiles (click to fight with it: puts on that style's loadout).</summary>
        void BuildStyles(VisualElement bar)
        {
            var chips = Ui.Div("style-tiles");
            foreach (var id in CombatStyle.Skills)
            {
                var sk = game.Content.Skill(id);
                if (sk == null) continue;
                string skillId = id;
                var chip = Ui.Div("style-tile");
                chip.Add(Art.Sprite(Art.Skill(id), 28, sk.Name, "style-tile-icon"));
                var tileCol = Ui.Div("style-tile-col");
                tileCol.Add(Ui.Text(sk.Name, "style-tile-name"));
                var label = Ui.Text("", "style-tile-level"); // "Lv 30 · 2 pts" (free skill points)
                tileCol.Add(label);
                chip.Add(tileCol);
                Ui.OnClick(chip, e =>
                {
                    var why = game.UseStyle(skillId);
                    if (why != null) toasts.Show(why, "toast-danger");
                });
                HoverCard.Hint(chip, "Fight with " + sk.Name + ": puts on your " + sk.Name + " loadout");
                chips.Add(chip);
                styleChips.Add(new KeyValuePair<string, VisualElement>(id, chip));
                styleLabels.Add(new KeyValuePair<string, Label>(id, label));
            }
            Ui.MarkEnds(chips);
            bar.Add(chips);
        }

        /// <summary>The style's Skill tree button, with its free points.</summary>
        Button BuildTreeButton()
        {
            treeBtn = Ui.Btn("", () => { string style = null; game.PreviewGearSet(game.CombatSet, () => style = CombatStyle.Of(game.Content, game.State)); SkillTree.Open(treeBtn, game, style); }, "btn-small", "tree-btn");
            // The name as a child label: a Button with children is sized by them, so its own text would overflow.
            var treeLabel = Ui.Text("Skill tree", "tree-btn-label");
            treeLabel.pickingMode = PickingMode.Ignore;
            treeBtn.Add(treeLabel);
            treePoints = Ui.Text("", "tree-badge"); // free skill points of the style you fight with
            treePoints.pickingMode = PickingMode.Ignore;
            treeBtn.Add(treePoints);
            HoverCard.Hint(treeBtn, "Open the skill tree of the style you fight with. One skill point every "
                + GameRules.LevelsPerSkillPoint + " levels of a style.");
            return treeBtn;
        }

        /// <summary>The Style popup's body: "STYLE" and the three style tiles, "STANCE" and the style's stances (Sorcery:
        /// "SPELL" and the spells), then the skill tree.</summary>
        VisualElement BuildStyleBar()
        {
            var bar = Ui.Div("combat-style-bar");
            bar.Add(Ui.Text("STYLE", "combat-bar-label", "first"));
            BuildStyles(bar);
            stanceTitle = Ui.Text("STANCE", "combat-bar-label"); // "SPELL" for Sorcery
            bar.Add(stanceTitle);
            foreach (var styleId in new[] { SkillIds.Melee, SkillIds.Ranged })
            {
                var row = Ui.Div("row", "stance-pick");
                foreach (var def in Stances.For(styleId))
                {
                    var stance = def;
                    var chip = Ui.Div("row", "stance-chip");
                    chip.Add(Art.Sprite(Art.Load("Talents", StanceIcon(def)), Art.Px1, def.Name, "stance-icon"));
                    var col = Ui.Div("stance-col");
                    col.Add(Ui.Text(def.Name, "stance-name"));
                    var tags = Ui.Div("stance-tags");
                    foreach (var t in StanceTags(def)) tags.Add(Ui.Text(t.Key, "stance-tag", t.Value ? "up" : "down"));
                    col.Add(tags);
                    chip.Add(col);
                    HoverCard.Hint(chip, def.Name + "\n" + def.Description + (def.Counter ? "\nCounter-attacks only" : "") + "\nClick again to go back to plain attacks");
                    Ui.OnClick(chip, e =>
                    {
                        bool on = Stances.Picked(game.State, stance.Style) == stance;
                        var why = game.SetStance(stance.Style, on ? null : stance.Id);
                        if (why != null) toasts.Show(why, "toast-danger");
                    });
                    row.Add(chip);
                    stanceChips.Add(new KeyValuePair<StanceDef, VisualElement>(def, chip));
                }
                Ui.MarkEnds(row);
                bar.Add(row);
                stanceRows.Add(new KeyValuePair<string, VisualElement>(styleId, row));
            }
            spellRow = Ui.Div("row", "stance-pick", "spell-pick");
            foreach (var sp in game.Content.SpellList)
            {
                var spell = sp;
                var own = sp.Glyphs[sp.Glyphs.Count - 1].ItemId; // the spell's own element
                var chip = Ui.Div("row", "stance-chip", "spell-chip");
                HoverCard.Hint(chip, sp.Name + " (Sorcery " + sp.Level + ")\n" + Spells.Describe(game.Content, sp) + "\nEvery attack casts it and uses its glyphs. No glyphs, no Sorcery");
                chip.Add(ItemIcon.Make(game.Content.Item(own), own, "icon-small"));
                var spellCol = Ui.Div("stance-col");
                spellCol.Add(Ui.Text(sp.Name, "stance-name"));
                var casts = Ui.Text("", "spell-chip-casts");
                spellCol.Add(casts);
                chip.Add(spellCol);
                Ui.OnClick(chip, e =>
                {
                    var why = game.SetSpell(spell.Id);
                    if (why != null) toasts.Show(why, "toast-danger");
                });
                spellChips.Add(new KeyValuePair<SpellDef, VisualElement>(sp, chip));
                spellCasts.Add(new KeyValuePair<SpellDef, Label>(sp, casts));
                spellRow.Add(chip);
            }
            Ui.MarkEnds(spellRow);
            bar.Add(spellRow);
            bar.Add(BuildTreeButton());
            return bar;
        }

        /// <summary>The Gear popup's ammo and scouting rows (only the current style's show).</summary>
        void BuildAmmoRows(VisualElement body)
        {
            arrowRow = Ui.Div("spell-row");            arrowRow = Ui.Div("spell-row");
            arrowRow.Add(Ui.Text("Arrows: your bow fires the best you have, one per shot. No arrows, no Archery", "dim", "small"));
            var arrowPick = Ui.Div("chip-row", "spell-pick");
            foreach (var ar in game.Content.ArrowList)
            {
                var chip = Ui.Div("chip", "spell-chip");
                HoverCard.Hint(chip, ar.Name + " (Archery " + ar.Arrow.Level + ")\n" + Arrows.Describe(ar.Arrow) + " · 1 per shot\nMade in Fletching");
                chip.Add(ItemIcon.Make(ar, ar.Id, "icon-small"));
                var arrowCol = Ui.Div("spell-chip-col");
                arrowCol.Add(Ui.Text(ar.Name, "spell-chip-name"));
                var count = Ui.Text("", "spell-chip-casts");
                arrowCol.Add(count);
                chip.Add(arrowCol);
                arrowChips.Add(new KeyValuePair<ItemDef, VisualElement>(ar, chip));
                arrowCounts.Add(new KeyValuePair<ItemDef, Label>(ar, count));
                arrowPick.Add(chip);
            }
            arrowRow.Add(arrowPick);
            body.Add(arrowRow);
            reportRow = Ui.Div("spell-row");
            reportRow.Add(Ui.Text("Scouting reports (Cartography): each kill uses one to roll its loot again", "dim", "small"));
            var reportLine = Ui.Div("row");
            var reportSeg = Banner.Seg();
            reportOn = Ui.Btn("Use", () => game.SetScoutingReports(true), "seg-btn");
            reportOff = Ui.Btn("Keep", () => game.SetScoutingReports(false), "seg-btn");
            reportSeg.Add(reportOn);
            reportSeg.Add(reportOff);
            reportLine.Add(reportSeg);
            reportCount = Ui.Text("", "spell-chip-casts");
            reportLine.Add(reportCount);
            reportRow.Add(reportLine);
            body.Add(reportRow);
        }

        /// <summary>The Gear popup's body: the style's loadout tabs, four stat boxes, the gear window's body layout (click a
        /// slot to pick from the bank), then arrows (Archery) and scouting reports.</summary>
        VisualElement BuildGear(Action<EquipSlot> openGear)
        {
            var gear = Ui.Div("gear-card", "combat-gear-body");
            BuildLoadoutTabs(gear);
            var totals = Ui.Div("row", "gear-totals");
            gearMaxHit = GearWindow.Stat(totals, "MAX HIT", "Your biggest hit with this gear.");
            gearSpeed = GearWindow.Stat(totals, "SPEED", "Time between your attacks.");
            gearAccuracy = GearWindow.Stat(totals, "ACCURACY", "Accuracy bonus from your gear.");
            gearDefence = GearWindow.Stat(totals, "DEFENCE", "Defence bonus from your gear.");
            Ui.MarkEnds(totals);
            gear.Add(totals);
            gearDoll = new GearDoll(sl => OpenSlotPicker(sl, openGear));
            gear.Add(gearDoll.Root);
            BuildAmmoRows(gear);
            return gear;
        }

        /// <summary>Route: areas from town outward in one sideways row (scroll it, or its chevrons). Each stop is a square
        /// well (its first monster, or a lock while shut); the picked one has a gold glow edge. Folds under its header.</summary>
        void BuildRoute(Carousel scroll)
        {
            routeScroll = new Carousel("route-scroll");
            routeScroll.SetHorizontal(true);
            Label _, __;
            scroll.Add(FoldHeader("ROUTE FROM TOWN", "fold.combat.route", routeScroll, out _, out __, false, "route-title"));
            var route = Ui.Div("route");
            for (int i = 0; i < game.Content.AreaList.Count; i++)
            {
                var a = game.Content.AreaList[i];
                if (i > 0) { var link = Ui.Div("route-link"); routeLinks.Add(link); route.Add(link); }
                var stop = new AreaStop { Area = a, Root = Ui.Div("route-stop") };
                var icon = Ui.Div("banner-well", "route-well");
                var glow = Ui.Div("route-glow");
                glow.pickingMode = PickingMode.Ignore;
                icon.Add(glow);
                icon.Add(Art.Sprite(a.MonsterIds.Count > 0 ? Art.Monster(a.MonsterIds[0]) : null, 40, a.Name, "route-sprite"));
                icon.Add(Art.Sprite(Art.Load("Ui", "lock"), 0, "Locked", "route-lock"));
                stop.Root.Add(icon);
                stop.Root.Add(Ui.Text(a.Name, "route-name"));
                stop.Sub = Ui.Text("", "route-sub");
                stop.Root.Add(stop.Sub);
                var area = a;
                Ui.OnClick(stop.Root, e => { selectedArea = area; areaStamp = 0; });
                HoverCard.Hint(stop.Root, a.Flavour);
                route.Add(stop.Root);
                stops.Add(stop);
            }
            routeScroll.Add(route);
            scroll.Add(routeScroll);
        }

        /// <summary>Monsters of the selected area: a centred fold header (the area's name in gold), a box with its flavour,
        /// the lock reason, then a card per monster.</summary>
        void BuildMonsterList(Carousel scroll)
        {
            var body = Ui.Div("area-body");
            Label _;
            scroll.Add(FoldHeader("", "fold.combat.area", body, out areaTitle, out _, false, "area-head"));
            var desc = Banner.DimCard("area-desc");
            areaFlavour = Ui.Text("", "area-desc-text");
            desc.Add(areaFlavour);
            body.Add(desc);
            areaLock = Ui.Text("", "small", "area-lock");
            body.Add(areaLock);
            var list = Ui.Div("card-grid", "monster-grid");
            foreach (var m in game.Content.MonsterList) list.Add(MonsterCard(m));
            body.Add(list);
            scroll.Add(body);
        }

        /// <summary>One monster's card: versus layout, kill timer, loot and Fight / Retreat.</summary>
        VisualElement MonsterCard(MonsterDef m)
        {
            var monster = m;
            // Banner card: gold with a glow while you fight it, dim otherwise (Refresh). The glow ring sits behind it.
            var card = Banner.Card("monster-card", "dim");
            var glow = Ui.Div("monster-glow");
            glow.pickingMode = PickingMode.Ignore;
            card.Insert(0, glow);
            monsterCards.Add(new KeyValuePair<MonsterDef, VisualElement>(m, card));
            // A header (sprite well with the LV tag across its top edge, name, stat chips, "+ Queue", fold), your odds
            // over its odds, the kill timer (time / xp per kill, fills as the kill progresses), then Loot and Fight.
            var odds = new MonsterOdds { Monster = m };
            var head = Ui.Div("monster-head");
            var well = Ui.Div("banner-well", "monster-well");
            var headSprite = Art.Sprite(Art.Monster(m.Id), 48, m.Name, "monster-head-sprite");
            well.Add(HoverCard.Attach(headSprite, WikiKind.Monster, m.Id));
            odds.Level = Banner.Tag("LV " + m.CombatLevel, "monster-level");
            HoverCard.Hint(odds.Level, "Combat level " + m.CombatLevel + ". At or below yours you can take it on; up to "
                + CombatFormulas.StretchLevels + " above needs good gear and food.");
            well.Add(odds.Level);
            // Armour tier tag across the portrait's bottom edge, coloured by how your armour stands (Refresh).
            if (m.ArmourTier > ArmourTiers.None)
            {
                odds.Armour = Banner.IconTag(Art.Load("Ui", "slot_head"), "Armour tier", out odds.ArmourText, "monster-armour");
                Ui.SetText(odds.ArmourText, "TIER " + m.ArmourTier);
                well.Add(odds.Armour);
                well.AddToClassList("has-armour");
            }
            head.Add(well);
            var headCol = Ui.Div("monster-head-col");
            var nameRow = Ui.Div("monster-name-row");
            nameRow.Add(HoverCard.Attach(Ui.Text(m.Name, "monster-name"), WikiKind.Monster, m.Id));
            headCol.Add(nameRow);
            var stats = Ui.Div("row", "monster-stats");
            stats.Add(StatChip(Art.Skill(SkillIds.Hitpoints), Format.Whole(m.Hitpoints), "HP", "hp", "Its hitpoints"));
            stats.Add(StatChip(Art.Skill(SkillIds.Melee), m.AttackLevel.ToString(), "ATK", "atk", "Its attack level: how often it hits you"));
            stats.Add(StatChip(Art.Load("Talents", "evasion"), m.DefenceLevel.ToString(), "DEF", "def", "Its defence level: how often you miss it"));
            headCol.Add(stats);
            head.Add(headCol);
            head.Add(Ui.Btn("+ Queue", () => toasts.Enqueue(game, QueueEntry.DefaultFor(monster)), "btn-ghost", "btn-small", "queue-add"));
            // Fold button, as on skill node cards: folded, the card is its header, kill timer and Fight; saved per monster.
            var fold = Ui.Div("node-fold");
            fold.Add(Art.Sprite(Art.Load("Ui", "chevron_up"), 0, "^", "node-fold-icon"));
            HoverCard.Hint(fold, "Fold or unfold this card");
            string foldKey = "fold.monster/" + m.Id;
            Action<bool> applyFold = folded =>
            {
                card.EnableInClassList("folded", folded);
                // The sprite's size is inline (Art.Sprite), so USS can't shrink it.
                int px = folded ? Art.Px1 : 48;
                headSprite.style.width = px;
                headSprite.style.height = px;
            };
            Ui.OnClick(fold, e =>
            {
                e.StopPropagation();
                bool folded = !card.ClassListContains("folded");
                applyFold(folded);
                Settings.SetOpen(foldKey, !folded);
            });
            head.Add(fold);
            applyFold(!Settings.IsOpen(foldKey, true));
            card.Add(head);

            var versus = Ui.Div("monster-versus");
            versus.Add(VersusSide("You hit", "you", Art.Skill(SkillIds.Melee), "tone-good", out odds.YouHit, out odds.YouBar, out odds.YouSub));
            versus.Add(VersusSide("It hits", "it", Art.Skill(SkillIds.Hitpoints), "tone-danger", out odds.ItHit, out odds.ItBar, out odds.ItSub));
            card.Add(versus);

            var timer = new ActionTimer("tone-gold", "monster-kill-timer");
            card.Add(timer);
            monsterTimers.Add(new KeyValuePair<MonsterDef, ActionTimer>(m, timer));
            oddsViews.Add(odds);

            // Foot: the Loot box left, Fight (the main action) or Retreat (plain, while fighting) right.
            var info = Ui.Div("monster-foot");
            if (m.Drops.Count > 0) info.Add(LootTable.Make(game.Content, "monster:" + m.Id, m.Drops));
            var view = new FightView { Monster = m, Card = card };
            view.Fight = Ui.Btn("FIGHT", () => StartFight(monster), "btn-primary", "btn-small", "monster-fight");
            info.Add(view.Fight);
            view.Retreat = Ui.Btn("Retreat", () => StartFight(monster), "btn-small", "monster-retreat");
            info.Add(view.Retreat);
            card.Add(info);
            fightViews.Add(view);
            return card;
        }

        public override void Unbind()
        {
            scene.Unbind();
            reaper.Unbind();
            game.EquipmentChanged -= OnGearChanged;
            game.TalentsChanged -= OnGearChanged;
            game.AbilitiesChanged -= OnGearChanged;
            game.State.Bank.Changed -= OnBankChanged;
        }

        void OnGearChanged() { gearVersion++; }

        void OnBankChanged(string itemId, long delta)
        {
            var it = game.Content.Item(itemId);
            if (it != null && it.Equip != null) gearVersion++;
        }

        /// <summary>Slot boxes, totals and each monster's odds; rebuilt only when gear, the bank's gear, talents, levels or
        /// attack speed change (max HP too: it decides which monsters are marked dangerous).</summary>
        /// <summary>Pocketed totem stacks (their counts show on the slots).</summary>
        Stamp AddPockets(Stamp s)
        {
            foreach (var sl in Totems.PocketSlots) { var t = Totems.Stack(game.State, sl); if (t != null) s = s.Add(t.Count).Add((long)t.Charges); }
            return s;
        }

        void RefreshGear(long levels)
        {
            var c = game.Content;
            var st = game.State;
            var lo = CombatLoadout.Of(c, st); // gear read once for every formula below
            if (!AddPockets(new Stamp()).Add((long)gearVersion).Add(levels).Add(PlayerHealth.Max(game.Content, st)).Add(lo.Spell).Add(lo.Arrow)
                .Add((long)(CombatFormulas.AttackSeconds(c, st, lo) * 1000)).Add(lo.Stance)
                .Add(game.WornGearSet).Add(game.GearSet(game.CombatSet).Active).Add((long)ViewPreset).Changed(ref gearStamp)) return;
            gearBarMaxHit = CombatFormulas.PlayerMaxHit(c, st, lo);
            gearBarSpeed = Format.Seconds(CombatFormulas.AttackSeconds(c, st, lo));
            gearBarDefence = lo.Gear.Defence;
            // The popup shows the loadout tab picked (the monsters below, the one you fight in).
            game.PreviewLoadout(game.CombatSet, ViewPreset, fillLoadout, 0);
            foreach (var kv in monsterTimers)
            {
                // Time / xp per kill; a kill you can't make shows no time (the threat tag says Deadly).
                double kill = CombatFormulas.SecondsPerKill(c, st, kv.Key, lo);
                kv.Value.SetStats(double.IsInfinity(kill) ? 0 : Math.Round(kill, 1), CombatFormulas.XpPerKill(kv.Key));
            }
            foreach (var o in oddsViews)
            {
                var m = o.Monster;
                double hit = CombatFormulas.PlayerHitChance(c, st, m, lo), taken = CombatFormulas.MonsterHitChance(c, st, m, lo);
                Ui.SetText(o.YouHit, Format.Percent(hit));
                o.YouBar.Set(hit);
                Ui.SetText(o.YouSub, "every " + Format.Seconds(CombatFormulas.AttackSecondsVs(c, st, m, lo)));
                Ui.SetText(o.ItHit, Format.Percent(taken));
                o.ItBar.Set(taken);
                int itMin = CombatFormulas.MonsterMinHit(m, lo), itMax = CombatFormulas.MonsterMaxHit(m, lo);
                Ui.SetText(o.ItSub, itMin + "-" + itMax + " dmg");
                HoverCard.Hint(o.ItSub, "It hits for " + itMin + " to " + itMax + " every " + Format.Seconds(CombatFormulas.MonsterAttackSeconds(m, lo))
                    + ". You can eat once every " + Format.Seconds(GameRules.EatSeconds) + ".");
                if (o.Armour != null)
                {
                    int behind = ArmourTiers.Behind(m, lo.ArmourTier);
                    o.Armour.EnableInClassList("armour-ok", behind == 0);
                    o.Armour.EnableInClassList("armour-behind", behind == 1);
                    o.Armour.EnableInClassList("armour-far", behind >= 2);
                    HoverCard.Hint(o.Armour, ArmourTiers.Hint(m, lo.ArmourTier));
                }
                o.ItHit.EnableInClassList("danger-text", CombatFormulas.IsDangerous(c, st, m, lo));
                var match = CombatFormulas.MatchupOf(st, m);
                for (int i = 0; i < MatchupClasses.Length; i++) o.Level.EnableInClassList(MatchupClasses[i], i == (int)match);
            }
        }

        /// <summary>The Gear popup's doll and stat boxes for the loadout tab shown (inside its preview).</summary>
        void FillLoadout(int _)
        {
            var c = game.Content;
            var st = game.State;
            var lo = CombatLoadout.Of(c, st);
            gearDoll.Fill(game, null, "Click to change");
            Ui.SetText(gearMaxHit, CombatFormulas.PlayerMaxHit(c, st, lo).ToString());
            Ui.SetText(gearSpeed, Format.Seconds(CombatFormulas.AttackSeconds(c, st, lo)));
            Ui.SetText(gearAccuracy, "+" + lo.Gear.Accuracy);
            Ui.SetText(gearDefence, "+" + lo.Gear.Defence);
        }

        /// <summary>Spell chips: shown in the Sorcery style; picked one gold, locked ones dim; casts left from the bank.</summary>
        void RefreshSpells()
        {
            var c = game.Content;
            var st = game.State;
            bool magic = CombatStyle.Of(c, st) == SkillIds.Magic && c.SpellList.Count > 0 && !Ammo.Free(c, st);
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
                kv.Value.EnableInClassList("locked", mag < kv.Key.Level);
            }
            foreach (var kv in spellCasts)
            {
                long casts = Spells.CastsLeft(st, kv.Key);
                Ui.SetText(kv.Value, mag < kv.Key.Level ? "Sorcery " + kv.Key.Level : Format.Compact(casts) + " casts");
                kv.Value.EnableInClassList("short", mag >= kv.Key.Level && casts == 0);
            }
        }

        /// <summary>Arrow chips: shown in the Archery style; the one being fired gold, locked ones dim; how many the bank holds.</summary>
        void RefreshArrows()
        {
            var c = game.Content;
            var st = game.State;
            bool ranged = CombatStyle.Of(c, st) == SkillIds.Ranged && c.ArrowList.Count > 0 && !Ammo.Free(c, st);
            Ui.Show(arrowRow, ranged);
            if (!ranged) return;
            int lvl = st.Level(SkillIds.Ranged);
            var firing = Arrows.Firing(c, st);
            var stamp = new Stamp().Add(firing).Add((long)lvl);
            foreach (var kv in arrowCounts) stamp = stamp.Add(st.Bank.Count(kv.Key.Id));
            if (!stamp.Changed(ref arrowStamp)) return;
            foreach (var kv in arrowChips)
            {
                kv.Value.EnableInClassList("picked", kv.Key == firing);
                kv.Value.EnableInClassList("locked", lvl < kv.Key.Arrow.Level);
            }
            foreach (var kv in arrowCounts)
            {
                long have = st.Bank.Count(kv.Key.Id);
                Ui.SetText(kv.Value, lvl < kv.Key.Arrow.Level ? "Archery " + kv.Key.Arrow.Level : Format.Compact(have) + " left");
                kv.Value.EnableInClassList("short", lvl >= kv.Key.Arrow.Level && have == 0);
            }
        }

        /// <summary>The scouting report switch: shown while the bank holds any; the picked side selected.</summary>
        void RefreshReports()
        {
            var st = game.State;
            long have = st.Bank.Count(ItemIds.ScoutingReport);
            long stamp = have * 2 + (st.ScoutingReportsOff ? 1 : 0);
            if (stamp == reportStamp) return;
            reportStamp = stamp;
            Ui.Show(reportRow, have > 0);
            reportOn.EnableInClassList("selected", !st.ScoutingReportsOff);
            reportOff.EnableInClassList("selected", st.ScoutingReportsOff);
            Ui.SetText(reportCount, Format.Compact(have) + " left");
        }

        /// <summary>Stance chips: only the fighting style's row shows; the picked stance gold.</summary>
        /// <summary>A talent icon that matches what the stance trades for.</summary>
        static string StanceIcon(StanceDef d)
        {
            if (d.MonsterSlow > 1) return "accuracy";
            if (d.Evasion > 0) return "evasion";
            if (d.Damage > 1) return "maxhit";
            return "speed";
        }

        /// <summary>Short stat tags for a stance card, gains first: ("+20% spd", true), ("-20% dmg", false).</summary>
        static List<KeyValuePair<string, bool>> StanceTags(StanceDef d)
        {
            var up = new List<KeyValuePair<string, bool>>();
            var down = new List<KeyValuePair<string, bool>>();
            Action<double, string> add = (pct, what) =>
            {
                int p = (int)Math.Round(pct * 100);
                if (p > 0) up.Add(new KeyValuePair<string, bool>("+" + p + "% " + what, true));
                else if (p < 0) down.Add(new KeyValuePair<string, bool>(p + "% " + what, false));
            };
            add(1 - d.Speed, "spd");
            add(d.Damage - 1, "dmg");
            add(d.Evasion, "def");
            add(d.MonsterSlow - 1, "foe slow");
            up.AddRange(down);
            return up;
        }

        void RefreshStances(string style)
        {
            var st = game.State;
            string melee, ranged;
            st.Stances.TryGetValue(SkillIds.Melee, out melee);
            st.Stances.TryGetValue(SkillIds.Ranged, out ranged);
            if (!new Stamp().Add(style).Add(melee).Add(ranged).Changed(ref stanceStamp)) return;
            foreach (var kv in stanceRows) Ui.Show(kv.Value, kv.Key == style);
            foreach (var kv in stanceChips) kv.Value.EnableInClassList("picked", Stances.Picked(st, kv.Key.Style) == kv.Key);
        }

        float fightClicked = -1;

        void StartFight(MonsterDef m)
        {
            var ca = game.CurrentAction as CombatAction;
            // The second click of a double-click on Fight mustn't retreat from the fight the first one started.
            if (ca != null && ca.Monster == m) { if (!Ui.TooSoon(fightClicked)) game.StopAction(); return; }
            fightClicked = UnityEngine.Time.unscaledTime;
            // A locked monster's button explains why instead of starting.
            string reason;
            if (!game.StartCombat(m.Id, out reason)) toasts.Show(reason, "toast-danger");
        }

        /// <summary>What the combat set's parts (gear, odds, style, spells, arrows, stances) read, cheap to check every
        /// frame: stats, levels, gear and talents, the set worn and picked, pockets, and the ammo the bank holds.</summary>
        Stamp CombatSetInputs(long styleLevels, int hpl)
        {
            var st = game.State;
            var s = AddPockets(new Stamp()).Add((long)game.StatVersion).Add((long)gearVersion).Add(styleLevels).Add((long)hpl)
                .Add(game.WornGearSet).Add(game.CombatSet).Add(game.GearSet(game.CombatSet).Active).Add((long)ViewPreset);
            foreach (var kv in spellCasts) foreach (var g in kv.Key.Glyphs) s = s.Add(st.Bank.Count(g.ItemId));
            foreach (var kv in arrowCounts) s = s.Add(st.Bank.Count(kv.Key.Id));
            return s;
        }

        void RefreshCombatSet(long styleLevels)
        {
            var st = game.State;
            var c = game.Content;
            RefreshGear(styleLevels);
            RefreshSpells();
            RefreshArrows();
            RefreshReports();
            string style = CombatStyle.Of(c, st);
            setStyle = style;
            if (new Stamp().Add(style).Add(styleLevels).Add((long)gearVersion).Add(game.WornGearSet).Add((long)game.GearSet(game.CombatSet).Active).Changed(ref styleStamp))
            {
                foreach (var kv in styleChips) kv.Value.EnableInClassList("selected", kv.Key == style);
                foreach (var kv in styleLabels)
                {
                    int free = Talents.PointsFree(c, st, kv.Key);
                    Ui.SetText(kv.Value, "Lv " + st.Level(kv.Key) + (free > 0 ? "  ·  " + free + (free == 1 ? " pt" : " pts") : ""));
                }
                int mine = Talents.PointsFree(c, st, style);
                Ui.SetText(treePoints, mine > 0 ? mine.ToString() : "");
                Ui.Show(treePoints, mine > 0);
                Ui.SetText(stanceTitle, style == SkillIds.Magic ? "SPELL" : "STANCE");
            }
            RefreshStances(style);
        }

        public override void Refresh()
        {
            var st = game.State;
            var c = game.Content;
            reaper.Refresh();
            // The tutorial's monster glows (no tag: during its step it's the only card shown, RefreshRoute).
            foreach (var kv in monsterCards)
            {
                kv.Value.EnableInClassList("tutorial-target", Tutorial.Wants(c, st, null, kv.Key.Id));
                kv.Value.EnableInClassList("tutorial-guide", Tutorial.Guides(c, st, null, kv.Key.Id));
            }
            int hpl = st.Level(SkillIds.Hitpoints);
            long styleLevels = 0;
            foreach (var id in CombatStyle.Skills) styleLevels = styleLevels * 100 + st.Level(id);
            // Everything below shows the combat set, even while another skill's gear is worn. Putting it on for a look is
            // not free, so only when something it shows may have changed.
            if (CombatSetInputs(styleLevels, hpl).Changed(ref combatSetStamp))
                game.PreviewGearSet(game.CombatSet, refreshCombatSet, styleLevels);

            var ca = game.CurrentAction as CombatAction;
            RefreshHeader(setStyle ?? CombatStyle.Of(c, st));
            foodBox.Refresh();
            RefreshLoadouts();
            RefreshRotation(ca);
            RefreshVitals(ca);
            RefreshLoadoutBar();
            foreach (var kv in monsterTimers)
            {
                bool fighting = ca != null && ca.Monster == kv.Key && ca.MonsterAlive;
                kv.Value.Set(fighting ? 1 - ca.MonsterHp / kv.Key.Hitpoints : 0);
            }
            RefreshRoute(ca);
            scene.IdleArea = selectedArea;
            scene.Refresh();
            foreach (var v in fightViews)
            {
                bool fighting = ca != null && ca.Monster == v.Monster;
                var area = c.AreaOf(v.Monster.Id); // not Areas.Locked: that builds a message string every frame
                bool locked = !fighting && area != null && !Areas.IsOpen(st, area);
                Ui.Show(v.Fight, !fighting);
                Ui.Show(v.Retreat, fighting);
                v.Card.EnableInClassList("fighting", fighting);
                v.Card.EnableInClassList("dim", !fighting);
                // Locked: a grey ribbon that looks disabled but still explains why when clicked (StartFight's toast).
                Ui.SetText(v.Fight, locked ? "LOCKED" : "FIGHT");
                v.Fight.EnableInClassList("btn-primary", !locked);
                v.Fight.EnableInClassList("btn-secondary", locked);
                v.Fight.EnableInClassList("btn-locked", locked);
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
            Ui.SetText(areaTitle, selectedArea.Name);
            Ui.SetText(areaFlavour, selectedArea.Flavour);
            bool lockedArea = !Areas.IsOpen(st, selectedArea);
            Ui.SetText(areaLock, lockedArea && selectedArea.UnlockArea != null
                ? "Locked: " + Areas.Requirement(selectedArea) + " to travel here (" + Areas.Progress(st, selectedArea) + "/" + selectedArea.UnlockKills + ")" : "");
            Ui.Show(areaLock, lockedArea);
            foreach (var kv in monsterCards)
            {
                Ui.Show(kv.Value, c.AreaOf(kv.Key.Id) == selectedArea && Tutorial.ShowsMonster(c, st, kv.Key.Id));
                kv.Value.EnableInClassList("locked", lockedArea);
            }
        }
    }
}
