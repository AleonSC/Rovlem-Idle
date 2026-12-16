using System;
using System.Collections.Generic;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Idle combat: combat levels, the fight scene (<see cref="CombatScene"/>: you and the monster trading blows in the
    /// area's backdrop), two even cards (Equipment: the style's loadouts and food; Attack style: style tabs, stance or
    /// spell, the ability rotation; CombatPanel.Cards.cs), the route map of areas from town outward (Areas.cs), and the
    /// selected area's monsters.
    /// </summary>
    public sealed partial class CombatPanel : Panel
    {
        readonly Game game;
        readonly Toasts toasts;

        readonly Label levels;
        readonly CombatScene scene;
        readonly FoodBox foodBox;
        readonly ReaperCard reaper;
        readonly List<FightView> fightViews = new List<FightView>();
        readonly List<KeyValuePair<MonsterDef, ActionTimer>> monsterTimers = new List<KeyValuePair<MonsterDef, ActionTimer>>();
        readonly List<MonsterOdds> oddsViews = new List<MonsterOdds>();

        /// <summary>A monster card's fight controls: the card (gold and glowing while you fight it, dim otherwise), the Fight
        /// ribbon (grey "Locked" while its area is shut) and the plain Retreat button shown while fighting.</summary>
        sealed class FightView
        {
            public MonsterDef Monster;
            public VisualElement Card, Ribbon;
            public Button Fight, Retreat;
        }

        /// <summary>A monster card's live parts: threat tag, and your odds beside its odds.</summary>
        sealed class MonsterOdds
        {
            public MonsterDef Monster;
            public Label Threat, Level, YouHit, YouSub, ItHit, ItSub;
            /// <summary>"Weak" tag with the style's icon (null if it has no weakness); lit while you fight with that style.</summary>
            public VisualElement Weak;
            public Bar YouBar, ItBar;
        }

        static readonly string[] ThreatClasses = { "threat-trivial", "threat-easy", "threat-fair", "threat-hard", "threat-deadly" };
        /// <summary>By <see cref="Matchup"/>: the monster's level against your combat level.</summary>
        static readonly string[] MatchupClasses = { "matchup-within", "matchup-stretch", "matchup-beyond" };

        /// <summary>One versus row of a monster card: "YOU" / "IT", hit chance, a bar of it, and a dim line at the end.</summary>
        static VisualElement VersusSide(string who, string tone, out Label hit, out Bar bar, out Label sub)
        {
            var side = Ui.Div("versus-side", "versus-" + who.ToLowerInvariant());
            side.Add(Ui.Text(who.ToUpperInvariant(), "versus-who"));
            hit = Ui.Text("", "versus-hit");
            side.Add(hit);
            bar = new Bar("bar-thin", "versus-bar", tone);
            side.Add(bar);
            sub = Ui.Text("", "versus-sub");
            side.Add(sub);
            return side;
        }
        GearDoll gearDoll;
        Label gearMaxHit, gearSpeed, gearAccuracy, gearDefence, treePoints, abilityHint;
        Button treeBtn;
        // Abilities box: the stance chips of Melee and Ranged (one row per style), shown for the style you fight with.
        readonly List<KeyValuePair<string, VisualElement>> stanceRows = new List<KeyValuePair<string, VisualElement>>();
        readonly List<KeyValuePair<StanceDef, VisualElement>> stanceChips = new List<KeyValuePair<StanceDef, VisualElement>>();
        long stanceStamp;
        readonly List<KeyValuePair<string, VisualElement>> styleChips = new List<KeyValuePair<string, VisualElement>>();
        readonly List<KeyValuePair<string, Label>> styleLabels = new List<KeyValuePair<string, Label>>();
        long styleStamp, areaStamp;
        // Magic style: a chip per spell (glyph icon, name, casts left); shown only while a staff is worn.
        VisualElement spellRow;
        readonly List<KeyValuePair<SpellDef, VisualElement>> spellChips = new List<KeyValuePair<SpellDef, VisualElement>>();
        readonly List<KeyValuePair<SpellDef, Label>> spellCasts = new List<KeyValuePair<SpellDef, Label>>();
        long spellStamp;
        // Ranged style: a chip per arrow (icon, name, how many); the one being fired is gold. Shown only while a bow is worn.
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
        AreaDef selectedArea;
        string followedMonster;

        sealed class AreaStop
        {
            public AreaDef Area;
            public VisualElement Root;
            public Label Sub;
        }
        long levelsStamp, gearStamp, combatSetStamp;
        readonly Action<long> refreshCombatSet;
        readonly Action<int> fillLoadout;
        int gearVersion = 1;

        /// <param name="openGear">Opens the Gear window at a slot (a pocket on the Equipment card: pockets are shared).</param>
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

            // ---- Header (Banner.Head): the combat icon, "◆ COMBAT ◆" on a plank, a dim line of levels under it ----
            VisualElement titleRow, col;
            Root.Add(Banner.Head(Art.Sprite(Art.Skill("combat"), 0, "Combat"), "Combat", out titleRow, out col));
            levels = Ui.Text("", "dim", "small", "combat-levels");
            col.Add(levels);

            var scroll = new Carousel("panel-scroll");

            // ---- Fight scene in a banner frame (above the scrolling list, like a skill's work scene) ----
            scene = new CombatScene(game);
            var sceneFrame = Banner.Card("combat-scene-frame");
            sceneFrame.Add(scene.Root);
            Root.Add(sceneFrame);
            Root.Add(scroll);

            // ---- One row of two even cards: Equipment | Attack style (stacked in portrait). Cells stretch to the taller
            // one; minimized, each is a one-line strip of the same height. ----
            var row = Ui.Div("combat-row");
            // The Reaper's claim (he waits, his Keep, the Mark) first: it's what stops you fighting.
            reaper = new ReaperCard(game, toasts);
            scroll.Add(reaper.Root);
            scroll.Add(row);
            foodBox = new FoodBox(game, false, true);
            row.Add(BuildGear(openGear));
            row.Add(BuildAbilities());
            Ui.MarkEnds(row);

            BuildRoute(scroll);
            BuildMonsterList(scroll);
        }

        /// <summary>The style tabs (click to fight with it: puts on that style's loadout), then "Wearing Melee Loadout 1"
        /// and the style's Skill tree button.</summary>
        void BuildStyles(VisualElement styles)
        {
            var chips = Ui.Div("style-tiles", "min-body");
            foreach (var id in CombatStyle.Skills)
            {
                var sk = game.Content.Skill(id);
                if (sk == null) continue;
                string skillId = id;
                var chip = Ui.Div("style-tile");
                chip.Add(Art.Sprite(Art.Skill(id), 28, sk.Name, "style-tile-icon"));
                var tileCol = Ui.Div("style-tile-col");
                tileCol.Add(Ui.Text(sk.Name, "style-tile-name"));
                var label = Ui.Text("", "style-tile-level"); // "Level 30 · 2 pts" (free skill points)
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
            styles.Add(chips);
            var line = Ui.Div("row", "style-line", "min-body");
            wearingStyleText = Ui.Text("", "style-line-text");
            line.Add(wearingStyleText);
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
            line.Add(treeBtn);
            styles.Add(line);
        }

        /// <summary>Abilities: Melee and Ranged stances, Ranged arrows, Magic spells and scouting reports (only the current style's show).</summary>
        VisualElement BuildAbilities()
        {
            var abilities = Banner.Card("abilities-card", "combat-cell", "dim");
            abilities.Add(Ui.Text("ATTACK STYLE", "gear-card-title"));
            abilities.Add(Ui.MinimizeButton(abilities, "min.combat.abilities"));
            abilities.AddToClassList("min-corner");
            abilities.Add(Banner.Rule("min-body"));
            BuildStyleSummary(abilities);
            // Everything under the title, in one box the minimize button hides (the rows inside are shown per style).
            var abilityBody = Ui.Div("min-body");
            abilities.Add(abilityBody);
            BuildStyles(abilityBody);
            var stanceHead = Banner.Section("Stance", null, "stance-section");
            stanceTitle = (Label)stanceHead[0]; // "STANCE", or "SPELL" for Magic
            abilityBody.Add(stanceHead);
            foreach (var styleId in new[] { SkillIds.Melee, SkillIds.Ranged })
            {
                var row = Ui.Div("chip-row", "stance-pick");
                foreach (var def in Stances.For(styleId))
                {
                    var stance = def;
                    var chip = Ui.Div("stance-chip");
                    chip.Add(Art.Sprite(Art.Load("Talents", StanceIcon(def)), Art.Px1, def.Name, "stance-icon"));
                    chip.Add(Ui.Text(def.Name, "stance-name"));
                    var tags = Ui.Div("stance-tags");
                    foreach (var t in StanceTags(def)) tags.Add(Ui.Text(t.Key, "stance-tag", t.Value ? "up" : "down"));
                    chip.Add(tags);
                    if (def.Counter) chip.Add(Ui.Text("Counter-attacks only", "stance-desc"));
                    HoverCard.Hint(chip, def.Name + "\n" + def.Description + "\nClick again to go back to plain attacks");
                    Ui.OnClick(chip, e =>
                    {
                        bool on = Stances.Picked(game.State, stance.Style) == stance;
                        var why = game.SetStance(stance.Style, on ? null : stance.Id);
                        if (why != null) toasts.Show(why, "toast-danger");
                    });
                    row.Add(chip);
                    stanceChips.Add(new KeyValuePair<StanceDef, VisualElement>(def, chip));
                }
                abilityBody.Add(row);
                stanceRows.Add(new KeyValuePair<string, VisualElement>(styleId, row));
            }
            abilityHint = Ui.Text("", "ability-hint");
            abilityBody.Add(abilityHint);
            spellRow = Ui.Div("spell-row");
            spellRow.Add(Ui.Text("Spell: every attack casts it and uses its glyphs. No glyphs, no Magic", "dim", "small"));
            var spellPick = Ui.Div("chip-row", "spell-pick");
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
                Ui.OnClick(chip, e =>
                {
                    var why = game.SetSpell(spell.Id);
                    if (why != null) toasts.Show(why, "toast-danger");
                });
                spellChips.Add(new KeyValuePair<SpellDef, VisualElement>(sp, chip));
                spellCasts.Add(new KeyValuePair<SpellDef, Label>(sp, casts));
                spellPick.Add(chip);
            }
            spellRow.Add(spellPick);
            abilityBody.Add(spellRow);
            arrowRow = Ui.Div("spell-row");
            arrowRow.Add(Ui.Text("Arrows: your bow fires the best you have, one per shot. No arrows, no Ranged", "dim", "small"));
            var arrowPick = Ui.Div("chip-row", "spell-pick");
            foreach (var ar in game.Content.ArrowList)
            {
                var chip = Ui.Div("chip", "spell-chip");
                HoverCard.Hint(chip, ar.Name + " (Ranged " + ar.Arrow.Level + ")\n" + Arrows.Describe(ar.Arrow) + " · 1 per shot\nMade in Fletching");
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
            abilityBody.Add(arrowRow);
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
            abilityBody.Add(reportRow);
            BuildRotation(abilityBody);
            return abilities;
        }

        /// <summary>Equipment: a centred title over a rule, the style's loadout tabs, four stat boxes, the gear window's body
        /// layout (click a slot to pick from the bank) and the food row.</summary>
        VisualElement BuildGear(Action<EquipSlot> openGear)
        {
            var gear = Banner.Card("gear-card", "combat-cell", "dim");
            gear.Add(Ui.Text("EQUIPMENT", "gear-card-title"));
            gear.Add(Ui.MinimizeButton(gear, "min.combat.gear"));
            gear.AddToClassList("min-corner");
            gear.Add(Banner.Rule("min-body"));
            BuildGearSummary(gear);
            BuildLoadoutTabs(gear);
            var totals = Ui.Div("row", "gear-totals", "min-body");
            gearMaxHit = GearWindow.Stat(totals, "MAX HIT", "Your biggest hit with this gear.");
            gearSpeed = GearWindow.Stat(totals, "SPEED", "Time between your attacks.");
            gearAccuracy = GearWindow.Stat(totals, "ACCURACY", "Accuracy bonus from your gear.");
            gearDefence = GearWindow.Stat(totals, "DEFENCE", "Defence bonus from your gear.");
            Ui.MarkEnds(totals);
            gear.Add(totals);
            gearDoll = new GearDoll(sl => OpenSlotPicker(sl, openGear));
            gearDoll.Root.AddToClassList("min-body");
            gear.Add(gearDoll.Root);
            gear.Add(Ui.Div("min-body", "gear-card-spacer"));
            gear.Add(foodBox.Root);
            return gear;
        }

        /// <summary>Route map: areas from town outward. Each stop is a square well (its first monster, or a lock while shut); the picked one has a gold glow edge.</summary>
        void BuildRoute(Carousel scroll)
        {
            scroll.Add(Banner.Section("Route from town", null, "route-title"));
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
            route.RegisterCallback<GeometryChangedEvent>(e => LayoutRoute(route));
            scroll.Add(route);
        }

        /// <summary>Fits the route to its width: as many stops per row as fit, links stretched so each full row ends flush
        /// with the right edge (the last row keeps the same spacing), and no dangling link at the start of a row.</summary>
        void LayoutRoute(VisualElement route)
        {
            if (stops.Count == 0) return;
            float w = route.contentRect.width, stopW = stops[0].Root.resolvedStyle.width;
            if (w <= 0 || stopW <= 0) return;
            float minLink = stopW >= 100 ? 40 : 6; // matches .route-link / .portrait .route-link
            int perRow = Math.Max(1, (int)((w + minLink) / (stopW + minLink)));
            perRow = Math.Min(perRow, stops.Count);
            float linkW = perRow > 1 ? (w - perRow * stopW) / (perRow - 1) - 0.01f : 0;
            for (int i = 0; i < routeLinks.Count; i++)
            {
                bool rowStart = (i + 1) % perRow == 0;
                routeLinks[i].style.display = rowStart ? DisplayStyle.None : DisplayStyle.Flex;
                routeLinks[i].style.width = linkW;
            }
        }

        /// <summary>Monsters of the selected area: one line with the area's name, then dim "· in town — flavour"; the lock reason under it; then a card per monster.</summary>
        void BuildMonsterList(Carousel scroll)
        {
            var areaHead = Ui.Div("area-head");
            var areaLine = Ui.Div("area-line");
            areaTitle = Ui.Text("", "area-title");
            areaLine.Add(areaTitle);
            areaFlavour = Ui.Text("", "dim", "area-flavour");
            areaLine.Add(areaFlavour);
            areaHead.Add(areaLine);
            areaLock = Ui.Text("", "small", "area-lock");
            areaHead.Add(areaLock);
            scroll.Add(areaHead);
            var list = Ui.Div("card-grid");
            foreach (var m in game.Content.MonsterList) list.Add(MonsterCard(m));
            scroll.Add(list);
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
            // Versus layout: a header (sprite well, name with threat and LV tags, dim stats, "+ Queue", fold), your
            // odds over its odds, the kill timer (time / xp per kill, fills as the kill progresses), then Loot and Fight.
            var odds = new MonsterOdds { Monster = m };
            var head = Ui.Div("monster-head");
            var well = Ui.Div("banner-well", "monster-well");
            var headSprite = Art.Sprite(Art.Monster(m.Id), 48, m.Name, "monster-head-sprite");
            well.Add(HoverCard.Attach(headSprite, WikiKind.Monster, m.Id));
            head.Add(well);
            var headCol = Ui.Div("monster-head-col");
            var nameRow = Ui.Div("monster-name-row");
            nameRow.Add(HoverCard.Attach(Ui.Text(m.Name, "monster-name"), WikiKind.Monster, m.Id));
            odds.Threat = Banner.Tag("", "monster-threat");
            nameRow.Add(odds.Threat);
            odds.Level = Banner.Tag("LV " + m.CombatLevel, "monster-level");
            HoverCard.Hint(odds.Level, "Combat level " + m.CombatLevel + ". At or below yours you can take it on; up to "
                + CombatFormulas.StretchLevels + " above needs good gear and food.");
            nameRow.Add(odds.Level);
            var weakSkill = m.Weakness != null ? game.Content.Skill(m.Weakness) : null;
            if (weakSkill != null)
            {
                Label weakText;
                odds.Weak = Banner.IconTag(Art.Skill(weakSkill.Id), weakSkill.Name, out weakText, "dim", "monster-weak");
                Ui.SetText(weakText, "WEAK");
                HoverCard.Hint(odds.Weak, "Weak to " + weakSkill.Name + ": fighting it with " + weakSkill.Name + " gives +"
                    + Format.Percent(GameRules.WeaknessBonus) + " accuracy and max hit. Other styles fight it as usual.");
                nameRow.Add(odds.Weak);
            }
            headCol.Add(nameRow);
            headCol.Add(Ui.Text(m.Hitpoints + " HP  ·  Atk " + m.AttackLevel + "  ·  Def " + m.DefenceLevel, "monster-meta-text"));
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
            versus.Add(VersusSide("You", "tone-good", out odds.YouHit, out odds.YouBar, out odds.YouSub));
            versus.Add(VersusSide("It", "tone-danger", out odds.ItHit, out odds.ItBar, out odds.ItSub));
            card.Add(versus);

            var timer = new ActionTimer("tone-gold", "monster-kill-timer");
            card.Add(timer);
            monsterTimers.Add(new KeyValuePair<MonsterDef, ActionTimer>(m, timer));
            oddsViews.Add(odds);

            // Foot: the Loot box left, Fight (a small ribbon) or Retreat (plain, while fighting) right.
            var info = Ui.Div("monster-foot");
            if (m.Drops.Count > 0) info.Add(LootTable.Make(game.Content, "monster:" + m.Id, m.Drops));
            var view = new FightView { Monster = m, Card = card };
            view.Fight = Ui.Btn("FIGHT", () => StartFight(monster), "btn-primary");
            view.Ribbon = Banner.Ribbon(view.Fight, "monster-ribbon");
            info.Add(view.Ribbon);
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
            if (!AddPockets(new Stamp()).Add((long)gearVersion).Add(levels).Add(PlayerHealth.Max(st)).Add(lo.Spell).Add(lo.Arrow)
                .Add((long)(CombatFormulas.AttackSeconds(c, st, lo) * 1000)).Add(lo.Stance)
                .Add(game.WornGearSet).Add(game.GearSet(game.CombatSet).Active).Add((long)ViewPreset).Changed(ref gearStamp)) return;
            // The card shows the loadout tab picked (the monsters below, the one you fight in).
            game.PreviewLoadout(game.CombatSet, ViewPreset, fillLoadout, 0);
            foreach (var kv in monsterTimers)
            {
                // Time / xp per kill; a kill you can't make shows no time (the threat tag says Deadly).
                double kill = CombatFormulas.SecondsPerKill(c, st, kv.Key, lo);
                kv.Value.SetStats(double.IsInfinity(kill) ? 0 : Math.Round(kill, 1), CombatFormulas.XpPerKill(kv.Key), "per kill");
            }
            foreach (var o in oddsViews)
            {
                var m = o.Monster;
                double hit = CombatFormulas.PlayerHitChance(c, st, m, lo), taken = CombatFormulas.MonsterHitChance(c, st, m, lo);
                Ui.SetText(o.YouHit, "Hit " + Format.Percent(hit));
                o.YouBar.Set(hit);
                Ui.SetText(o.YouSub, "every " + Format.Seconds(CombatFormulas.AttackSecondsVs(c, st, m, lo)));
                Ui.SetText(o.ItHit, "Hit " + Format.Percent(taken));
                o.ItBar.Set(taken);
                Ui.SetText(o.ItSub, "max " + CombatFormulas.MonsterMaxHit(m, lo) + "  ·  every " + Format.Seconds(CombatFormulas.MonsterAttackSeconds(m, lo)));
                o.ItHit.EnableInClassList("danger-text", CombatFormulas.IsDangerous(c, st, m, lo));
                var threat = CombatFormulas.ThreatOf(c, st, m, lo);
                Ui.SetText(o.Threat, threat.ToString());
                for (int i = 0; i < ThreatClasses.Length; i++) o.Threat.EnableInClassList(ThreatClasses[i], i == (int)threat);
                var match = CombatFormulas.MatchupOf(st, m);
                for (int i = 0; i < MatchupClasses.Length; i++) o.Level.EnableInClassList(MatchupClasses[i], i == (int)match);
                if (o.Weak != null) o.Weak.EnableInClassList("weak-active", CombatStyle.IsWeakTo(m, lo.Style));
            }
        }

        /// <summary>The Equipment card's doll and stat boxes for the loadout tab shown (inside its preview).</summary>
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
                kv.Value.EnableInClassList("locked", mag < kv.Key.Level);
            }
            foreach (var kv in spellCasts)
            {
                long casts = Spells.CastsLeft(st, kv.Key);
                Ui.SetText(kv.Value, mag < kv.Key.Level ? "Magic " + kv.Key.Level : Format.Compact(casts) + " casts");
                kv.Value.EnableInClassList("short", mag >= kv.Key.Level && casts == 0);
            }
        }

        /// <summary>Arrow chips: shown in the Ranged style; the one being fired gold, locked ones dim; how many the bank holds.</summary>
        void RefreshArrows()
        {
            var c = game.Content;
            var st = game.State;
            bool ranged = CombatStyle.Of(c, st) == SkillIds.Ranged && c.ArrowList.Count > 0;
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
                Ui.SetText(kv.Value, lvl < kv.Key.Arrow.Level ? "Ranged " + kv.Key.Arrow.Level : Format.Compact(have) + " left");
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
            if (new Stamp().Add(style).Add(styleLevels).Add((long)gearVersion).Add(game.WornGearSet).Add((long)game.GearSet(game.CombatSet).Active).Changed(ref styleStamp))
            {
                foreach (var kv in styleChips) kv.Value.EnableInClassList("selected", kv.Key == style);
                foreach (var kv in styleLabels)
                {
                    int free = Talents.PointsFree(c, st, kv.Key);
                    Ui.SetText(kv.Value, "Level " + st.Level(kv.Key) + (free > 0 ? "  ·  " + free + (free == 1 ? " pt" : " pts") : ""));
                }
                int mine = Talents.PointsFree(c, st, style);
                Ui.SetText(treePoints, mine > 0 ? mine.ToString() : "");
                Ui.Show(treePoints, mine > 0);
                Ui.SetText(stanceTitle, style == SkillIds.Magic ? "SPELL" : "STANCE");
                Ui.SetText(abilityHint, style == SkillIds.Magic ? "Pick the spell every attack casts."
                    : "Click the picked stance again for plain attacks");
                Ui.SetText(wearingStyleText, (game.WornGearSet == game.CombatSet ? "Wearing " : "You fight in ") + GearSets.Name(c, game.CombatSet)
                    + " " + GearSets.PresetName(game.GearSet(game.CombatSet).Active) + "  ·  a tab puts on that style's loadout");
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
            if (new Stamp().Add(styleLevels).Add(hpl).Changed(ref levelsStamp))
            {
                var parts = new List<string> { "Combat " + CombatStyle.Level(st) };
                foreach (var id in CombatStyle.Skills) parts.Add(c.Skill(id).Name + " " + st.Level(id));
                parts.Add("Hitpoints " + hpl);
                Ui.SetText(levels, string.Join("  ·  ", parts.ToArray()));
            }
            // Everything below shows the combat set, even while another skill's gear is worn. Putting it on for a look is
            // not free, so only when something it shows may have changed.
            if (CombatSetInputs(styleLevels, hpl).Changed(ref combatSetStamp))
                game.PreviewGearSet(game.CombatSet, refreshCombatSet, styleLevels);

            var ca = game.CurrentAction as CombatAction;
            foodBox.Refresh();
            RefreshLoadouts();
            RefreshRotation(ca);
            RefreshSummaries();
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
                Ui.Show(v.Ribbon, !fighting);
                Ui.Show(v.Retreat, fighting);
                v.Card.EnableInClassList("fighting", fighting);
                v.Card.EnableInClassList("dim", !fighting);
                // Locked: a grey ribbon that looks disabled but still explains why when clicked (StartFight's toast).
                Ui.SetText(v.Fight, locked ? "LOCKED" : "FIGHT");
                v.Fight.EnableInClassList("btn-primary", !locked);
                v.Fight.EnableInClassList("btn-secondary", locked);
                v.Fight.EnableInClassList("btn-locked", locked);
                v.Ribbon.EnableInClassList("off", locked);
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
            Ui.SetText(areaFlavour, "·  " + (selectedArea.Leagues == 0 ? "in town" : selectedArea.Leagues + " league" + (selectedArea.Leagues == 1 ? "" : "s") + " from town")
                + " – " + selectedArea.Flavour);
            var gate = c.Monster(selectedArea.UnlockMonsterId);
            bool lockedArea = !Areas.IsOpen(st, selectedArea);
            Ui.SetText(areaLock, lockedArea && gate != null
                ? "Locked: defeat " + selectedArea.UnlockKills + " " + gate.Name + " to travel here (" + Areas.Progress(st, selectedArea) + "/" + selectedArea.UnlockKills + ")" : "");
            Ui.Show(areaLock, lockedArea);
            foreach (var kv in monsterCards)
            {
                Ui.Show(kv.Value, c.AreaOf(kv.Key.Id) == selectedArea && Tutorial.ShowsMonster(c, st, kv.Key.Id));
                kv.Value.EnableInClassList("locked", lockedArea);
            }
        }
    }
}
