using System;
using System.Collections.Generic;
using UnityEngine.UIElements;
using Rovlem.Util;

namespace Rovlem.Unity.UI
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
        readonly List<TierSection> sections = new List<TierSection>();
        readonly Button harvestAll, plantAll;

        public FarmField(Game game, SkillDef skill, Toasts toasts)
        {
            this.game = game;
            this.skill = skill;
            this.toasts = toasts;
            Root = Ui.Div("farm-field");
            var bar = Ui.Div("row", "farm-field-bar");
            bar.Add(Ui.Text("Your field", "node-group-title"));
            harvestAll = Ui.Btn("Harvest all", () => game.HarvestAll(), "btn-small");
            plantAll = Ui.Btn("Plant all", () => game.PlantAll(), "btn-small");
            HoverCard.Hint(plantAll, "Replant each empty plot with the crop it last grew (one seed each)");
            bar.Add(harvestAll);
            bar.Add(plantAll);
            Root.Add(bar);
            for (int tier = 0; tier < GameRules.FarmTiers; tier++)
            {
                var sec = new TierSection(this, tier);
                sections.Add(sec);
                Root.Add(sec.Root);
            }
        }

        /// <summary>One tier of plots: a header (its name, the rank it needs or how many are open) over its cards.</summary>
        sealed class TierSection
        {
            public readonly VisualElement Root;
            readonly FarmField field;
            readonly int tier;
            readonly Label info;

            public TierSection(FarmField field, int tier)
            {
                this.field = field;
                this.tier = tier;
                Root = Ui.Div("farm-tier");
                var head = Ui.Div("row", "farm-tier-head");
                head.Add(Ui.Text(TierNames[tier], "node-group-title"));
                info = Ui.Text("", "node-group-info");
                head.Add(info);
                Root.Add(head);
                var grid = Ui.Div("card-grid", "farm-plots");
                for (int i = tier * GameRules.FarmPlotsPerTier; i < (tier + 1) * GameRules.FarmPlotsPerTier && i < field.game.PlotCount; i++)
                {
                    var c = new PlotCard(field, i);
                    field.cards.Add(c);
                    grid.Add(c.Root);
                }
                Root.Add(grid);
            }

            public void Refresh()
            {
                var game = field.game;
                int first = tier * GameRules.FarmPlotsPerTier, open = 0;
                for (int i = first; i < first + GameRules.FarmPlotsPerTier; i++) if (game.PlotUnlocked(i)) open++;
                var rankLock = game.PlotRankLock(first);
                Root.EnableInClassList("locked", rankLock != null);
                Ui.SetText(info, rankLock != null ? "needs " + field.skill.Ranks[tier].Name + " rank · from level " + GameRules.FarmPlotLevels[first]
                    : open + " / " + GameRules.FarmPlotsPerTier + " open");
            }
        }

        /// <summary>Section titles, by tier (GameRules.FarmPlotTier).</summary>
        static readonly string[] TierNames = { "Vegetable beds", "Herb planters", "Fruit trees" };

        public void Refresh()
        {
            bool ripe = false, replant = false;
            for (int i = 0; i < game.PlotCount; i++)
            {
                if (game.PlotRipe(i)) ripe = true;
                var last = game.PlotCrop(i);
                if (game.PlotEmpty(i) && last != null && game.CanPlant(i, last.Id) == null) replant = true;
            }
            harvestAll.SetEnabled(ripe);
            plantAll.SetEnabled(replant);
            foreach (var t in sections) t.Refresh();
            foreach (var c in cards) c.Refresh();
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
                Root.RegisterCallback<ClickEvent>(e => Click());

                var head = Ui.Div("row", "plot-head");
                head.Add(Ui.Text("Plot " + (index + 1), "plot-title"));
                cropName = Ui.Text("", "plot-crop");
                head.Add(cropName);
                Root.Add(head);

                var art = Ui.Div("plot-art");
                sprite = new AnimSprite(Art.Px3, "plot-sprite");
                art.Add(sprite);
                status = Ui.Text("", "node-status");
                art.Add(status);
                Root.Add(art);

                bar = new Bar("bar-mastery", "plot-bar");
                bar.SetColor(Theme.Skill(field.skill.Id));
                Root.Add(bar);
                harvest = Ui.Btn("Harvest", null, "plot-action");
                harvest.RegisterCallback<ClickEvent>(e => { e.StopPropagation(); string why; field.game.Harvest(index, out why); field.Show(why); });
                Root.Add(harvest);
                // A tree stays after a harvest: dig it up to plant a better one.
                uproot = Ui.Btn("Uproot", null, "btn-small", "plot-uproot");
                uproot.RegisterCallback<ClickEvent>(e => { e.StopPropagation(); string why; field.game.Uproot(index, out why); field.Show(why); });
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
                    chip.Root.RegisterCallback<ClickEvent>(e =>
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
                unlock.RegisterCallback<ClickEvent>(e => { e.StopPropagation(); string why; field.game.UnlockPlot(index, out why); field.Show(why); });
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
