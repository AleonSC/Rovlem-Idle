using System;
using System.Collections.Generic;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Farming's field at the top of its skill panel (Game.Farm.cs): Harvest all / Plant all, then a section per tier
    /// of plots (vegetable beds, herb planters, fruit trees: one per rank) with one card per plot. An empty plot lists
    /// the seeds of its tier's crops to choose from (count in the bank; a level badge on the ones your Farming level
    /// doesn't allow yet); a click plants it. A growing plot shows its crop, a bar and the time left, and Harvest once
    /// ripe; a tree can be uprooted. A locked plot shows the rank, level and coins it needs and Unlock.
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
        readonly Label summary;
        long summaryStamp;
        int shown = -1; // the tab picked (GameRules.FarmPlotTier); -1 until the first refresh picks your best open tier

        public FarmField(Game game, SkillDef skill, Toasts toasts)
        {
            this.game = game;
            this.skill = skill;
            this.toasts = toasts;
            // Folds like a node group (saved): the head stays, the tabs and plots hide.
            Root = Ui.Div("node-group", "farm-field");
            var head = Ui.Div("row", "node-group-head", "farm-field-bar");
            head.Add(Ui.Text("▸", "loot-caret", "node-group-caret"));
            head.Add(Ui.Text("Your field", "node-group-title"));
            summary = Ui.Text("", "node-group-info", "farm-field-summary");
            head.Add(summary);
            harvestAll = Ui.Btn("Harvest all", () => game.HarvestAll(), "btn-small");
            plantAll = Ui.Btn("Plant all", () => game.PlantAll(), "btn-small");
            HoverCard.Hint(plantAll, "Replant each empty plot with the crop it last grew (one seed each)");
            foreach (var b in new[] { harvestAll, plantAll })
            {
                b.RegisterCallback<ClickEvent>(e => e.StopPropagation()); // not the fold
                head.Add(b);
            }
            Root.Add(head);
            Ui.Fold(Root, head, "fold." + skill.Id + "/field", true);

            var body = Ui.Div("node-group-grid", "farm-field-body");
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
            foreach (var t in tabs) t.Root.EnableInClassList("selected", t.Tier == tier);
        }

        /// <summary>A tab over the plots: the tier's name and how it's doing (ripe, open, or the rank it needs).</summary>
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
                Root = Ui.Btn("", () => field.Select(tier), "tab", "farm-tab");
                Root.Add(Ui.Text(TierNames[tier], "farm-tab-title"));
                info = Ui.Text("", "farm-tab-info");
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
                bool rankLock = game.PlotRankBlocked(first);
                if (!new Stamp().Add(rankLock).Add(ripe).Add(open).Changed(ref stamp)) return;
                Root.EnableInClassList("locked", rankLock);
                Root.EnableInClassList("ripe", ripe > 0);
                Ui.SetText(info, rankLock ? field.skill.Ranks[Tier].Name + " rank"
                    : ripe > 0 ? ripe + " ripe" : open + " / " + GameRules.FarmPlotsPerTier + " open");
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
            harvestAll.SetEnabled(ripe);
            harvestAll.EnableInClassList("btn-primary", ripe);
            plantAll.SetEnabled(replant);
            // Folded, the head still says what's waiting.
            int plotsOpen = game.PlotsOpen;
            if (new Stamp().Add(ripeCount).Add(plotsOpen).Changed(ref summaryStamp))
                Ui.SetText(summary, ripeCount > 0 ? ripeCount + " ripe" : plotsOpen + " plots");
            if (shown < 0)
            {
                int best = 0;
                for (int i = 0; i < game.PlotCount; i++) if (game.PlotUnlocked(i)) best = GameRules.FarmPlotTier(i);
                Select(best);
            }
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
            readonly Label cropName, status, lockInfo;
            readonly AnimSprite sprite;
            readonly Bar bar;
            readonly Button harvest, unlock, uproot;
            readonly VisualElement picker, locked;
            readonly List<SeedChip> chips = new List<SeedChip>();
            long stamp;

            sealed class SeedChip
            {
                public NodeDef Crop;
                public VisualElement Root;
                public Label Have, Level;
            }

            public PlotCard(FarmField field, int index)
            {
                this.field = field;
                this.index = index;
                var game = field.game;
                Root = Ui.Div("card", "plot-card");
                Ui.OnClick(Root, e => Click());

                // The head folds the card down to one line (name, crop, Harvest when ripe); saved per plot.
                var head = Ui.Div("row", "plot-head");
                head.Add(Ui.Text("▸", "loot-caret", "plot-caret"));
                head.Add(Ui.Text("Plot " + (index + 1), "plot-title"));
                cropName = Ui.Text("", "plot-crop");
                head.Add(cropName);
                Root.Add(head);
                string foldKey = "fold." + field.skill.Id + "/plot" + index;
                Root.EnableInClassList("folded", !Settings.IsOpen(foldKey, true));
                Ui.OnClick(head, e =>
                {
                    e.StopPropagation(); // folding isn't a plant/harvest click
                    bool fold = !Root.ClassListContains("folded");
                    Root.EnableInClassList("folded", fold);
                    Settings.SetOpen(foldKey, !fold);
                });

                var art = Ui.Div("plot-art");
                sprite = new AnimSprite(Art.Px3, "plot-sprite");
                art.Add(sprite);
                status = Ui.Text("", "node-status");
                art.Add(status);
                Root.Add(art);

                bar = new Bar("bar-proficiency", "plot-bar");
                bar.SetColor(Theme.Skill(field.skill.Id));
                Root.Add(bar);
                harvest = Ui.Btn("Harvest", null, "btn-primary", "btn-small", "plot-action");
                Ui.OnClick(harvest, e => { e.StopPropagation(); string why; field.game.Harvest(index, out why); field.Show(why); });
                Root.Add(harvest);
                // A tree stays after a harvest: dig it up to plant a better one.
                uproot = Ui.Btn("Uproot", null, "btn-small", "plot-uproot");
                Ui.OnClick(uproot, e => { e.StopPropagation(); string why; field.game.Uproot(index, out why); field.Show(why); });
                HoverCard.Hint(uproot, "Dig up this tree (its sapling is lost) to plant another");
                Root.Add(uproot);

                // Empty: a chip per crop: [seed icon] (count), a level badge while your level is too low.
                picker = Ui.Div("plot-picker");
                picker.Add(Ui.Text("Choose a seed to plant", "plot-picker-title"));
                var chipRow = Ui.Div("row", "plot-seeds");
                foreach (var n in field.skill.Nodes)
                {
                    if (!n.Plot || n.PlotTier != GameRules.FarmPlotTier(index)) continue; // this tier's crops only
                    var crop = n;
                    var chip = new SeedChip { Crop = crop, Root = Ui.Div("plot-seed") };
                    chip.Root.Add(ItemIcon.Make(game.Content.Item(crop.Seed), crop.Seed, "icon-small"));
                    chip.Have = Ui.Text("", "plot-seed-have");
                    chip.Root.Add(chip.Have);
                    chip.Level = Ui.Text("Lv " + crop.LevelRequired, "plot-seed-level");
                    chip.Root.Add(chip.Level);
                    HoverCard.Attach(chip.Root, WikiKind.Node, crop.Id);
                    Ui.OnClick(chip.Root, e =>
                    {
                        e.StopPropagation();
                        string why;
                        field.game.Plant(index, crop.Id, out why);
                        field.Show(why);
                    });
                    chips.Add(chip);
                    chipRow.Add(chip.Root);
                }
                picker.Add(chipRow);
                Root.Add(picker);

                // Locked: what it takes, and Unlock.
                locked = Ui.Div("plot-locked");
                lockInfo = Ui.Text("", "plot-lock-info");
                locked.Add(lockInfo);
                unlock = Ui.Btn("Unlock", null, "btn-small", "plot-unlock");
                Ui.OnClick(unlock, e => { e.StopPropagation(); string why; field.game.UnlockPlot(index, out why); field.Show(why); });
                locked.Add(unlock);
                Root.Add(locked);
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
                return Clip.Load((crop ?? (chips.Count > 0 ? chips[0].Crop : field.skill.Nodes[0])).Id + "_" + clip);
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
                    .Add(secs).Add(level).Add(game.PlotsOpen).Add(game.Rank(field.skill.Id)).Add(game.State.Bank.Count(ItemIds.Coins) >= GameRules.FarmPlotCosts[index] ? 1 : 0);
                if (open && !planted) foreach (var c in chips) s = s.Add(game.State.Bank.Count(c.Crop.Seed));
                if (!s.Changed(ref stamp)) return;

                bool empty = open && !planted;
                Root.EnableInClassList("locked", !open);
                Root.EnableInClassList("empty", empty);
                Root.EnableInClassList("ripe", ripe && !hand);
                Root.EnableInClassList("foreman", hand);
                Ui.Show(bar, planted);
                Ui.Show(harvest, ripe && !hand);
                Ui.Show(uproot, planted && !hand && crop.Perennial);
                Ui.Show(picker, empty);
                Ui.Show(locked, !open);
                Ui.SetText(cropName, planted ? crop.Name : !open ? "Locked" : hand ? "Farmhand's" : "Empty");
                if (!open) sprite.Show(CropClip(null, "untilled"), 0);
                else if (!planted) sprite.Show(CropClip(crop, "untilled"), 0);
                else
                {
                    double g = game.PlotProgress01(index);
                    sprite.Show(CropClip(crop, "grow"), ripe ? 3 : g < 0.08 ? 0 : g < 0.5 ? 1 : 2);
                }
                Ui.SetText(status, !open ? "" : ripe ? (hand ? "FARMHAND" : "RIPE") : planted ? Format.Duration(secs) + (hand ? " · FARMHAND" : "") : "");

                if (empty)
                    foreach (var c in chips)
                    {
                        long have = game.State.Bank.Count(c.Crop.Seed);
                        bool lvl = game.CropOpen(c.Crop);
                        Ui.SetText(c.Have, Format.Compact(have));
                        Ui.Show(c.Level, !lvl);
                        c.Root.EnableInClassList("locked", !lvl);
                        c.Root.EnableInClassList("short", lvl && have == 0);
                        c.Root.EnableInClassList("last", c.Crop == crop);
                    }
                if (!open)
                {
                    int need = GameRules.FarmPlotLevels[index];
                    long cost = GameRules.FarmPlotCosts[index];
                    bool next = index % GameRules.FarmPlotsPerTier == 0 || game.PlotUnlocked(index - 1);
                    var rankLock = game.PlotRankLock(index);
                    Ui.SetText(lockInfo, (rankLock != null ? rankLock + "\n" : next ? "" : "Unlock the plot before first\n") + "Needs " + field.skill.Name + " level " + need
                        + "\n" + (cost > 0 ? "Costs " + Format.Whole(cost) + " coins" : "Free"));
                    unlock.SetEnabled(game.CanUnlockPlot(index) == null);
                    lockInfo.EnableInClassList("short", game.CanUnlockPlot(index) != null);
                }
            }
        }
    }
}
