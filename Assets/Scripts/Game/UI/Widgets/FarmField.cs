using System;
using System.Collections.Generic;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Farming's field at the top of its skill panel (Game.Farm.cs): Harvest all / Plant all, then a section per tier
    /// of plots (vegetable beds, herb planters, fruit trees) with one card per plot. An empty plot has one
    /// Choose a seed box: a popup of its tier's seeds in your bank (locked with their level while yours is too low); a
    /// click plants it. A growing plot shows its crop, a bar and the time left, and Harvest once
    /// ripe; a tree can be uprooted. A locked plot shows the level and coins it needs and Unlock.
    /// </summary>
    public sealed class FarmField
    {
        public readonly VisualElement Root;
        readonly Game game;
        readonly SkillDef skill;
        readonly Toasts toasts;
        readonly List<PlotCard> cards = new List<PlotCard>();
        readonly List<TierTab> tabs = new List<TierTab>();
        readonly VisualElement[] rows = new VisualElement[GameRules.FarmTiers]; // per tier: holds its carousel and stack
        readonly Carousel[] strips = new Carousel[GameRules.FarmTiers]; // landscape: plots in a sideways row
        readonly VisualElement[] stacks = new VisualElement[GameRules.FarmTiers]; // portrait: plots full width, one per row
        bool portrait;
        readonly Button harvestAll, plantAll;
        readonly VisualElement harvestRibbon, body;
        readonly string foldKey;
        readonly Label countNums, ripeTag;
        readonly VisualElement countFill;
        readonly CompostBar compost;
        /// <summary>The compost bin's icon; SkillPanel moves it to the top right of the farm scene.</summary>
        public CompostBar Compost { get { return compost; } }
        long summaryStamp;
        int shown = -1; // the tab picked (GameRules.FarmPlotTier); -1 until the first refresh picks your best open tier

        /// <summary>The banner strip at the top; SkillPanel puts the scene's blur behind it, as behind the node groups' heads.</summary>
        public VisualElement Head { get; private set; }

        public FarmField(Game game, SkillDef skill, Toasts toasts)
        {
            this.game = game;
            this.skill = skill;
            this.toasts = toasts;
            // Folds like a node group (saved): the head stays, the tabs and plots hide. The head is the node groups' dim
            // banner strip: chevron, framed crop, YOUR FIELD, "▬ 3 / 15 PLOTS OPEN", a "1 RIPE" tag, a fading rule,
            // then Plant all and the Harvest all ribbon (the field's main action).
            Root = Ui.Div("node-group", "farm-field");
            var head = Head = Banner.DimCard("row", "node-group-head", "farm-field-bar");
            head.Add(Art.Sprite(Art.Load("Ui", "chevron_right"), 0, ">", "node-group-caret"));
            var firstCrop = FirstCrop(skill);
            if (firstCrop != null && firstCrop.Outputs.Count > 0)
            {
                string id = firstCrop.Outputs[0].ItemId;
                head.Add(Banner.Frame(ItemIcon.Plain(game.Content.Item(id), id, "icon-small"), "node-group-frame"));
            }
            head.Add(Ui.Text("YOUR FIELD", "node-group-title"));
            var count = Ui.Div("row", "node-group-count");
            var bar = Ui.Div("node-group-count-bar");
            countFill = Ui.Div("node-group-count-fill");
            bar.Add(countFill);
            count.Add(bar);
            countNums = Ui.Text("", "node-group-count-nums");
            count.Add(countNums);
            count.Add(Ui.Text("PLOTS OPEN", "node-group-count-word"));
            head.Add(count);
            ripeTag = Banner.Tag("", "small", "farm-ripe-tag");
            head.Add(ripeTag);
            head.Add(Ui.Div("node-group-rule"));
            plantAll = Ui.Btn("PLANT ALL", () => game.PlantAll(), "btn-small", "farm-plant-all");
            HoverCard.Hint(plantAll, "Replant each empty plot with the crop it last grew (one seed each)");
            harvestAll = Ui.Btn("HARVEST ALL", () => game.HarvestAll(), "btn-primary");
            harvestRibbon = Banner.Ribbon(harvestAll, "small", "farm-harvest-ribbon");
            foreach (var b in new VisualElement[] { plantAll, harvestRibbon })
            {
                b.RegisterCallback<ClickEvent>(e => e.StopPropagation()); // not the fold
                head.Add(b);
            }
            Root.Add(head);

            body = Ui.Div("node-group-grid", "farm-field-body");
            // The compost bin icon (CompostBar): SkillPanel moves it onto the scene; it stays here if there's no scene.
            compost = new CompostBar(game, toasts);
            body.Add(compost.Root);
            var tabRow = Ui.Div("row", "farm-tabs");
            for (int tier = 0; tier < GameRules.FarmTiers; tier++)
            {
                var t = new TierTab(this, tier);
                tabs.Add(t);
                tabRow.Add(t.Root);
            }
            body.Add(tabRow);
            // The picked tier's plots: a sideways row in landscape, stacked full width in portrait (SetPortrait).
            for (int tier = 0; tier < GameRules.FarmTiers; tier++)
            {
                var holder = Ui.Div("farm-tier");
                var strip = new Carousel("farm-plots");
                strip.SetHorizontal(true);
                var stack = Ui.Div("farm-plots-stack");
                for (int i = tier * GameRules.FarmPlotsPerTier; i < (tier + 1) * GameRules.FarmPlotsPerTier && i < game.PlotCount; i++)
                {
                    var c = new PlotCard(this, i);
                    cards.Add(c);
                    strip.Add(c.Root);
                }
                holder.Add(strip);
                holder.Add(stack);
                Ui.Show(stack, false);
                strips[tier] = strip;
                stacks[tier] = stack;
                rows[tier] = holder;
                body.Add(holder);
            }
            Root.Add(body);
            FoldMotion.Bind(Root, head, body, foldKey = "fold." + skill.Id + "/field", true);
        }

        /// <summary>Portrait stacks each tier's plots down the column; landscape puts them back in a sideways row.</summary>
        public void SetPortrait(bool p)
        {
            if (p == portrait) return;
            portrait = p;
            foreach (var c in cards)
            {
                int tier = GameRules.FarmPlotTier(c.Index);
                if (p) stacks[tier].Add(c.Root); else strips[tier].Add(c.Root);
            }
            for (int t = 0; t < rows.Length; t++)
            {
                Ui.Show(stacks[t], p);
                Ui.Show(strips[t], !p);
            }
        }

        void Select(int tier)
        {
            shown = tier;
            for (int t = 0; t < rows.Length; t++) Ui.Show(rows[t], t == tier);
            foreach (var t in tabs)
            {
                t.Root.EnableInClassList("selected", t.Tier == tier);
                t.Root.EnableInClassList("picked", t.Tier == tier); // the ◆ on its top edge
            }
        }

        /// <summary>Opens the field at a crop's plots and gives back the card to show for it: where it grows, else the first
        /// empty plot, else the first of its tier (GameScreen.GoToNode).</summary>
        public VisualElement Reveal(NodeDef crop)
        {
            FoldMotion.Set(Root, body, true);
            Settings.SetOpen(foldKey, true);
            Select(crop.PlotTier);
            VisualElement first = null, empty = null;
            foreach (var c in cards)
            {
                if (GameRules.FarmPlotTier(c.Index) != crop.PlotTier) continue;
                if (game.PlotPlanted(c.Index) && game.PlotCrop(c.Index) == crop) return c.Root;
                if (first == null) first = c.Root;
                if (empty == null && game.PlotEmpty(c.Index)) empty = c.Root;
            }
            return empty ?? first ?? Head;
        }

        /// <summary>The skill's first crop (its field icon); null without plots.</summary>
        static NodeDef FirstCrop(SkillDef skill)
        {
            foreach (var n in skill.Nodes) if (n.Plot) return n;
            return null;
        }

        /// <summary>A tab over the plots: the tier's name and how it's doing (ripe, open, or the level it needs).</summary>
        sealed class TierTab
        {
            public readonly Button Root;
            public readonly int Tier;
            readonly FarmField field;
            readonly Label info;
            long stamp;

            public TierTab(FarmField field, int tier)
            {
                this.field = field;
                Tier = tier;
                // A square tab: the tier's name and a small tag ("1 RIPE", "3 / 5 OPEN", "LEVEL 40"); the picked one
                // wears a gold edge and the ◆ on its top edge (Banner.Diamond shows on "picked").
                Root = Ui.Btn("", () => field.Select(tier), "tab", "farm-tab");
                Root.Add(Banner.Diamond());
                Root.Add(Ui.Text(TierNames[tier], "farm-tab-title"));
                info = Banner.Tag("", "small", "farm-tab-info");
                Root.Add(info);
            }

            public void Refresh()
            {
                var game = field.game;
                int first = Tier * GameRules.FarmPlotsPerTier, open = 0, ripe = 0;
                for (int i = first; i < first + GameRules.FarmPlotsPerTier; i++)
                {
                    if (game.PlotUnlocked(i)) open++;
                    if (game.PlotRipe(i) && game.FarmhandAt(i) < 0) ripe++;
                }
                int need = GameRules.FarmPlotLevels[first];
                bool locked = open == 0 && game.State.Level(field.skill.Id) < need;
                if (!new Stamp().Add(locked).Add(ripe).Add(open).Changed(ref stamp)) return;
                Root.EnableInClassList("locked", locked);
                Root.EnableInClassList("ripe", ripe > 0);
                info.EnableInClassList("off", ripe == 0);
                Ui.SetText(info, (locked ? "level " + need
                    : ripe > 0 ? ripe + " ripe" : open + " / " + GameRules.FarmPlotsPerTier + " open").ToUpperInvariant());
            }
        }

        /// <summary>Tab titles, by tier (GameRules.FarmPlotTier).</summary>
        static readonly string[] TierNames = { "Vegetable beds", "Herb planters", "Fruit trees" };

        public void Refresh()
        {
            bool ripe = false, replant = false;
            int ripeCount = 0;
            for (int i = 0; i < game.PlotCount; i++)
            {
                if (game.PlotRipe(i) && game.FarmhandAt(i) < 0) { ripe = true; ripeCount++; }
                var last = game.PlotCrop(i);
                if (!replant && game.PlotEmpty(i) && last != null && game.CanPlantNow(i, last.Id)) replant = true;
            }
            // Harvest all: a gold ribbon while something is ripe, else a dark disabled one.
            harvestAll.SetEnabled(ripe);
            harvestAll.EnableInClassList("btn-primary", ripe);
            harvestAll.EnableInClassList("btn-secondary", !ripe);
            harvestRibbon.EnableInClassList("off", !ripe);
            plantAll.SetEnabled(replant);
            // Folded, the head still says what's waiting.
            int plotsOpen = game.PlotsOpen;
            if (new Stamp().Add(ripeCount).Add(plotsOpen).Changed(ref summaryStamp))
            {
                Ui.SetText(countNums, plotsOpen + " / " + game.PlotCount);
                countFill.style.width = Length.Percent(game.PlotCount == 0 ? 0 : 100f * plotsOpen / game.PlotCount);
                Ui.SetText(ripeTag, ripeCount + " RIPE");
                Ui.Show(ripeTag, ripeCount > 0);
            }
            if (shown < 0)
            {
                int best = 0;
                for (int i = 0; i < game.PlotCount; i++) if (game.PlotUnlocked(i)) best = GameRules.FarmPlotTier(i);
                Select(best);
            }
            compost.Refresh();
            foreach (var t in tabs) t.Refresh();
            foreach (var c in cards) if (GameRules.FarmPlotTier(c.Index) == shown) c.Refresh();
        }

        /// <summary>"Chicken, Farmer, Bird Nest": the first few things that drop a crop's seed.</summary>
        public static string SeedSources(GameContent content, NodeDef crop)
        {
            var names = new List<string>();
            foreach (var src in Completion.Sources(content, crop.Seed))
                if (names.Count < 3) names.Add(src.Substring(src.IndexOf(": ", StringComparison.Ordinal) + 2));
            return string.Join(", ", names.ToArray());
        }

        void Show(string reason) { if (reason != null) toasts.Show(reason, "toast-danger"); }

        /// <summary>One plot of the field.</summary>
        sealed class PlotCard
        {
            public readonly VisualElement Root;
            readonly FarmField field;
            readonly int index;
            public int Index { get { return index; } }
            readonly Label cropName, status, lockInfo, barText, yieldText;
            readonly VisualElement compostTag;
            readonly AnimSprite sprite;
            readonly Bar bar;
            readonly Button harvest, unlock, uproot;
            readonly VisualElement harvestRibbon, statusBox, locked;
            readonly ChooseBox choose;
            readonly List<NodeDef> kinds = new List<NodeDef>(); // this tier's crops
            VisualElement popup; // the open Choose popup
            long stamp;

            public PlotCard(FarmField field, int index)
            {
                this.field = field;
                this.index = index;
                // A dim banner card (gold edge once ripe, USS); a click harvests or plants (Click).
                Root = Banner.DimCard("plot-card", "farm-plot");
                Ui.OnClick(Root, e => Click());

                // The head ("◆ PLOT 1   Potato Patch") folds the card down to one line (name, crop, Harvest when ripe);
                // saved per plot.
                var head = Ui.Div("row", "plot-head");
                head.Add(Banner.Gem("plot-gem"));
                head.Add(Ui.Text("PLOT " + (index + 1), "plot-title"));
                cropName = Ui.Text("", "plot-crop");
                head.Add(cropName);
                HoverCard.Hint(head, "Fold or unfold this plot");
                Root.Add(head);
                string foldKey = "fold." + field.skill.Id + "/plot" + index;
                Root.EnableInClassList("folded", !Settings.IsOpen(foldKey, true));
                Ui.OnClick(head, e =>
                {
                    e.StopPropagation(); // folding isn't a plant/harvest click
                    bool fold = !Root.ClassListContains("folded");
                    Root.EnableInClassList("folded", fold);
                    Settings.SetOpen(foldKey, !fold);
                    UiSound.Fold(!fold);
                });

                // The art: a node card's little scene (sky and hills in the skill's colour over the soil strip), the plot's
                // level tag top-left and "◆ RIPE" bottom-right.
                var color = Theme.Skill(field.skill.Id);
                var art = Ui.Div("plot-art");
                art.style.borderBottomColor = color;
                var scene = Ui.Div("node-scene");
                scene.style.unityBackgroundImageTintColor = color;
                scene.pickingMode = PickingMode.Ignore;
                art.Add(scene);
                var soil = Ui.Div("node-soil");
                soil.pickingMode = PickingMode.Ignore;
                art.Add(soil);
                sprite = new AnimSprite(Art.Px3, "plot-sprite");
                art.Add(sprite);
                art.Add(Ui.LevelBadge(GameRules.FarmPlotLevels[index]));
                statusBox = Ui.Div("row", "node-status", "plot-status");
                statusBox.pickingMode = PickingMode.Ignore;
                statusBox.Add(Banner.Gem("node-status-gem"));
                status = Ui.Text("", "node-status-text");
                statusBox.Add(status);
                art.Add(statusBox);
                // Composted (Composting.cs): a green "COMPOSTED" tag bottom-left of the art.
                compostTag = Ui.Div("row", "plot-compost-tag");
                compostTag.Add(Art.Sprite(Art.Item(Composting.ItemId), 0, "Compost", "plot-compost-icon"));
                compostTag.Add(Ui.Text("COMPOSTED", "plot-compost-text"));
                HoverCard.Hint(compostTag, "Planted with compost: " + Format.Percent(GameRules.CompostBonus) + " more crops at this harvest");
                art.Add(compostTag);
                Root.Add(art);
                // Under the art: the rest of the card. Cards in the sideways row share one height (USS), so this scrolls
                // when a card has more than fits and leaves empty space when it has less.
                var body = new Carousel("plot-body") { FitContent = true, Step = 60f };
                Root.Add(body);
                // The card's buttons (Harvest, Uproot, Unlock) sit on its floor, under the scrolling part.
                var foot = Ui.Div("plot-foot");
                Root.Add(foot);

                // Growth: a square bar filling in the skill's colour, "[time] 4m 12s left" / "Ready to harvest" on it.
                bar = new Bar("plot-bar");
                bar.SetColor(color);
                var barRow = Ui.Div("row", "plot-bar-row");
                barRow.pickingMode = PickingMode.Ignore;
                barRow.Add(Art.Sprite(Art.Load("Ui", "icon_time"), 0, "Time", "action-timer-icon", "icon-time"));
                barText = Ui.Text("", "plot-bar-text");
                barRow.Add(barText);
                bar.Add(barRow);
                body.Add(bar);
                yieldText = Ui.Text("", "plot-yield");
                body.Add(yieldText);
                // Ripe: Harvest is the card's main action, a small gold ribbon.
                harvest = Ui.Btn("HARVEST", null, "btn-primary", "plot-action");
                Ui.OnClick(harvest, e => { e.StopPropagation(); string why; field.game.Harvest(index, out why); field.Show(why); });
                harvestRibbon = Banner.Ribbon(harvest, "small", "plot-harvest-ribbon");
                foot.Add(harvestRibbon);
                // A tree stays after a harvest: dig it up to plant a better one.
                uproot = Ui.Btn("UPROOT", null, "btn-small", "plot-uproot");
                Ui.OnClick(uproot, e => { e.StopPropagation(); string why; field.game.Uproot(index, out why); field.Show(why); });
                HoverCard.Hint(uproot, "Dig up this tree (its sapling is lost) to plant another");
                foot.Add(uproot);

                // Empty: one Choose a seed box (with whether planting takes compost); the seeds are in its popup.
                foreach (var n in field.skill.Nodes)
                    if (n.Plot && n.PlotTier == GameRules.FarmPlotTier(index)) kinds.Add(n); // this tier's crops only
                choose = new ChooseBox("Choose a seed", OpenPicker, "plot-choose");
                body.Add(choose.Root);

                // Locked: what it takes, and Unlock (gold once you can, else a plain disabled button).
                locked = Ui.Div("plot-locked");
                lockInfo = Ui.Text("", "plot-lock-info");
                locked.Add(lockInfo);
                body.Add(locked);
                unlock = Ui.Btn("UNLOCK", null, "btn-small", "plot-unlock");
                Ui.OnClick(unlock, e => { e.StopPropagation(); string why; field.game.UnlockPlot(index, out why); field.Show(why); });
                foot.Add(unlock);
            }

            /// <summary>The Choose popup: each seed of this tier's crops in your bank, locked with its level while your
            /// Farming is too low; the last crop grown here is picked. The foot says whether planting takes compost.</summary>
            void OpenPicker()
            {
                var game = field.game;
                var last = game.PlotCrop(index);
                var options = new List<ChoosePicker.Option>();
                foreach (var c in kinds)
                {
                    long have = game.State.Bank.Count(c.Seed);
                    if (have <= 0) continue;
                    var crop = c;
                    var seed = game.Content.Item(crop.Seed);
                    bool lvl = game.CropOpen(crop);
                    options.Add(new ChoosePicker.Option
                    {
                        Icon = ItemIcon.Plain(seed, crop.Seed, "icon-large"),
                        Name = crop.Outputs.Count > 0 ? game.Content.ItemName(crop.Outputs[0].ItemId) : crop.Name,
                        Have = have, Level = crop.LevelRequired, Locked = !lvl, Selected = crop == last,
                        Hover = t => HoverCard.Attach(t, WikiKind.Node, crop.Id),
                        Pick = () => { string why; bool ok = field.game.Plant(index, crop.Id, out why); field.Show(why); return ok; },
                    });
                }
                var bottom = Ui.Div("row");
                bottom.Add(Ui.Text(CompostLine(game), "choose-popup-note"));
                ClosePicker();
                popup = ChoosePicker.Open(Root, Art.Skill(field.skill.Id), "Choose a seed", "Plant a seed from your bank in Plot " + (index + 1) + ".",
                    options, "No seeds for this plot in your bank. Monsters, pickpockets, bird nests and chores drop them.", bottom);
            }

            void ClosePicker()
            {
                if (popup != null) Popup.Dismiss(popup);
                popup = null;
            }

            /// <summary>Whether a planting now takes compost (the bin strip's Auto-compost).</summary>
            static string CompostLine(Game game)
            {
                long heap = game.State.Bank.Count(Composting.ItemId);
                return !game.State.AutoCompost ? "No compost: Auto-compost is off"
                    : heap > 0 ? "Uses 1 compost (" + Format.Compact(heap) + " left): +" + Format.Percent(GameRules.CompostBonus) + " crops"
                    : "No compost left: fill the bin for +" + Format.Percent(GameRules.CompostBonus) + " crops";
            }

            /// <summary>Card click: harvest a ripe plot, or plant the suggested crop in an empty one.</summary>
            void Click()
            {
                var game = field.game;
                string why = null;
                if (game.PlotRipe(index)) game.Harvest(index, out why);
                else if (game.PlotEmpty(index))
                {
                    var crop = game.SuggestedCrop(index);
                    if (crop != null) game.Plant(index, crop.Id, out why);
                    else why = "No seed you can plant here yet: monsters, pickpockets, bird nests and chores drop them";
                }
                field.Show(why);
            }

            /// <summary>The crop's clip ("potato_patch_grow"); an empty plot shows its tier's first crop's untilled look.</summary>
            Clip CropClip(NodeDef crop, string clip)
            {
                return Clip.Load((crop ?? (kinds.Count > 0 ? kinds[0] : field.skill.Nodes[0])).Id + "_" + clip);
            }

            public void Refresh()
            {
                var game = field.game;
                bool open = game.PlotUnlocked(index), planted = game.PlotPlanted(index), ripe = game.PlotRipe(index);
                bool hand = game.FarmhandAt(index) >= 0;
                var crop = game.PlotCrop(index);
                int level = game.State.Level(field.skill.Id);
                bar.Set(game.PlotProgress01(index));
                long secs = planted && !ripe ? (long)Math.Ceiling(game.PlotSecondsLeft(index)) : -1;
                var s = new Stamp().Add(open ? 1 : 0).Add(planted ? 1 : 0).Add(ripe ? 1 : 0).Add(hand ? 1 : 0).Add(crop != null ? crop.Id : "")
                    .Add(secs).Add(level).Add(game.PlotsOpen).Add(game.State.Bank.Count(ItemIds.Coins) >= GameRules.FarmPlotCosts[index] ? 1 : 0);
                s = s.Add(game.PlotComposted(index)).Add(game.State.AutoCompost).Add(game.State.Bank.Count(Composting.ItemId));
                if (open && !planted) foreach (var c in kinds) s = s.Add(game.State.Bank.Count(c.Seed));
                if (!s.Changed(ref stamp)) return;

                bool empty = open && !planted;
                Root.EnableInClassList("locked", !open);
                Root.EnableInClassList("empty", empty);
                Root.EnableInClassList("ripe", ripe && !hand);
                Root.EnableInClassList("foreman", hand);
                Ui.Show(bar, planted);
                Ui.Show(yieldText, planted && !ripe);
                Ui.Show(harvestRibbon, ripe && !hand);
                Ui.Show(uproot, planted && !hand && crop.Perennial);
                Ui.Show(choose.Root, empty);
                Ui.Show(locked, !open);
                Ui.Show(unlock, !open);
                if (!empty) ClosePicker();
                Ui.SetText(cropName, planted ? crop.Name : !open ? "Locked" : hand ? "Farmhand's" : "Empty");
                if (!open) sprite.Show(CropClip(null, "untilled"), 0);
                else if (!planted) sprite.Show(CropClip(crop, "untilled"), 0);
                else
                {
                    double g = game.PlotProgress01(index);
                    sprite.Show(CropClip(crop, "grow"), ripe ? 3 : g < 0.08 ? 0 : g < 0.5 ? 1 : 2);
                }
                // "◆ RIPE" (or whose it is) on the art; the time left is on the bar.
                string st = !open || !planted ? "" : hand ? "FARMHAND" : ripe ? "RIPE" : "";
                Ui.SetText(status, st);
                Ui.Show(statusBox, st.Length > 0);
                Ui.SetText(barText, ripe ? "Ready to harvest" : planted ? Format.Duration(secs) + " left" : "");
                bool composted = game.PlotComposted(index);
                Ui.Show(compostTag, composted);
                if (planted && crop.Outputs.Count > 0)
                {
                    var d = crop.Outputs[0];
                    int lo = composted ? Composting.Boosted(d.Min) : d.Min, hi = composted ? Composting.Boosted(d.Max) : d.Max;
                    Ui.SetText(yieldText, "Gives " + (lo == hi ? lo.ToString() : lo + "–" + hi) + " " + game.Content.ItemName(d.ItemId)
                        + (composted ? " (+" + Format.Percent(GameRules.CompostBonus) + " compost)" : ""));
                }
                if (empty)
                {
                    long ready = 0, held = 0;
                    foreach (var c in kinds)
                    {
                        long have = game.State.Bank.Count(c.Seed);
                        held += have;
                        if (have > 0 && game.CropOpen(c)) ready++;
                    }
                    choose.SetNote(ready > 0 ? ready + (ready == 1 ? " kind" : " kinds") + " ready in your bank"
                        : held > 0 ? "None you can plant yet" : "No seeds in your bank", ready == 0);
                    choose.SetExtra(CompostLine(game), game.State.AutoCompost && game.State.Bank.Count(Composting.ItemId) > 0);
                }
                if (!open)
                {
                    int need = GameRules.FarmPlotLevels[index];
                    long cost = GameRules.FarmPlotCosts[index];
                    bool next = index % GameRules.FarmPlotsPerTier == 0 || game.PlotUnlocked(index - 1);
                    Ui.SetText(lockInfo, (next ? "" : "Unlock the plot before first\n") + "Needs " + field.skill.Name + " level " + need
                        + "\n" + (cost > 0 ? "Costs " + Format.Whole(cost) + " coins" : "Free"));
                    bool can = game.CanUnlockPlot(index) == null;
                    unlock.SetEnabled(can);
                    unlock.EnableInClassList("btn-primary", can);
                    unlock.EnableInClassList("btn-secondary", !can);
                    lockInfo.EnableInClassList("short", !can);
                }
            }
        }
    }
}
