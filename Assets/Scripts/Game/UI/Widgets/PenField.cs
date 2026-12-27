using System;
using System.Collections.Generic;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Husbandry's pens at the top of its skill panel (Game.Pens.cs): the head with + Queue and the Tend all ribbon (a round
    /// of every pen: Game.StartRound), a tab per pen (small, medium, large and breeding),
    /// the pen's bar (happiness, produce multiplier, a bar to the next harvest), then a card per slot. An animal's card
    /// shows its needs (Fed, Fun, Clean), its happiness, what it gives at the next harvest, a Care menu (Feed costs one
    /// of its crop) and Back to stock. An empty slot has one Choose an animal box: a popup of the pen's animals in your bank
    /// (locked with their level while yours is too low). A locked slot shows the level and coins it needs and Unlock.
    /// Every card in the row is one height: the part under the art scrolls, the buttons sit on the card's floor.
    /// </summary>
    public sealed class PenField
    {
        /// <summary>Opens the Shop (set by GameScreen): animals are bought there.</summary>
        public static Action<string> OpenShop; // opens the shop's Supplies tab at this skill's section

        public readonly VisualElement Root;
        readonly Game game;
        readonly SkillDef skill;
        readonly Toasts toasts;
        readonly List<SlotCard> cards = new List<SlotCard>();
        readonly List<PenTab> tabs = new List<PenTab>();
        readonly VisualElement[] rows = new VisualElement[Areas];
        readonly Carousel[] strips = new Carousel[Areas];
        readonly VisualElement[] stacks = new VisualElement[Areas];
        bool portrait;
        readonly Label countNums, timerTag, careTag, happyText, produceText, clockText;
        readonly Button tendAll, queueAll;
        readonly VisualElement tendRibbon, body;
        readonly string foldKey;
        Throttle tendCheck;
        readonly VisualElement countFill;
        readonly Bar clockBar;
        long summaryStamp, penStamp, tendStamp;
        int shown = -1, tendedLast = -1;

        /// <summary>The banner strip at the top; SkillPanel puts the scene's blur behind it, as behind the node groups' heads.</summary>
        public VisualElement Head { get; private set; }

        public PenField(Game game, SkillDef skill, Toasts toasts)
        {
            this.game = game;
            this.skill = skill;
            this.toasts = toasts;
            // The head, like Farming's field: chevron, framed first animal, YOUR PENS, "▬ 2 / 12 SLOTS OPEN", the
            // next-harvest tag, "3 NEED CARE" in red, a fading rule, then + Queue and the Tend all ribbon. It folds the pens (saved).
            Root = Ui.Div("node-group", "farm-field", "pen-field");
            var head = Head = Banner.DimCard("row", "node-group-head", "farm-field-bar");
            head.Add(Art.Sprite(Art.Load("Ui", "chevron_right"), 0, ">", "node-group-caret"));
            foreach (var n in skill.Nodes)
                if (n.Animal) { head.Add(Banner.Frame(Art.Sprite(Art.Node(n), 0, n.Name, "icon-small"), "node-group-frame")); break; }
            head.Add(Ui.Text("YOUR PENS", "node-group-title"));
            var count = Ui.Div("row", "node-group-count");
            var bar = Ui.Div("node-group-count-bar");
            countFill = Ui.Div("node-group-count-fill");
            bar.Add(countFill);
            count.Add(bar);
            countNums = Ui.Text("", "node-group-count-nums");
            count.Add(countNums);
            count.Add(Ui.Text("SLOTS OPEN", "node-group-count-word"));
            head.Add(count);
            timerTag = Banner.Tag("", "small", "pen-timer-tag");
            HoverCard.Hint(timerTag, "Every pen is harvested every " + Format.Duration(GameRules.PenHarvestSeconds) + ", straight to your bank");
            head.Add(timerTag);
            careTag = Banner.Tag("", "small", "pen-care-tag");
            HoverCard.Hint(careTag, "Animals under " + GameRules.UnhappyBelow + "% happy, in all your pens");
            head.Add(careTag);
            head.Add(Ui.Div("node-group-rule"));
            var acts = Ui.Div("row", "pen-acts");
            acts.RegisterCallback<ClickEvent>(e => e.StopPropagation()); // not the fold
            queueAll = Ui.Btn("+ QUEUE", () => toasts.Enqueue(game, QueueEntry.PenRound(skill.Id)), "btn-small", "farm-plant-all", "pen-queue");
            HoverCard.Hint(queueAll, "Add tending every animal to your queue");
            acts.Add(queueAll);
            tendAll = Ui.Btn("TEND ALL", () =>
            {
                string why;
                if (!game.StartRound(out why)) Show(why);
                tendCheck.Reset();
            }, "btn-primary");
            tendRibbon = Banner.Ribbon(tendAll, "small", "pen-tend-ribbon"); // its hint is on the ribbon: a disabled button gets no pointer events
            acts.Add(tendRibbon);
            head.Add(acts);
            Root.Add(head);

            body = Ui.Div("node-group-grid", "farm-field-body");
            var tabRow = Ui.Div("row", "farm-tabs");
            for (int tier = 0; tier < Areas; tier++)
            {
                var t = new PenTab(this, tier);
                tabs.Add(t);
                tabRow.Add(t.Root);
            }
            body.Add(tabRow);

            // The picked pen's bar: "HAPPINESS 72%", "PRODUCE ×0.72", and a bar filling to the next harvest.
            var penBar = Banner.DimCard("row", "pen-bar");
            happyText = Ui.Text("", "pen-bar-stat");
            HoverCard.Hint(happyText, "The average happiness of the animals in this pen (empty slots don't count)");
            penBar.Add(happyText);
            penBar.Add(Banner.Gem("pen-bar-gem"));
            produceText = Ui.Text("", "pen-bar-stat");
            HoverCard.Hint(produceText, "Pens: each animal gives this share of its produce at a harvest. Breeding pen: when the pair has its next baby if it stays this happy (happier and maxed parents, sooner), and the chance it's a rare");
            penBar.Add(produceText);
            clockBar = new Bar("plot-bar", "pen-clock");
            clockBar.SetColor(Theme.Skill(skill.Id));
            var clockRow = Ui.Div("row", "plot-bar-row");
            clockRow.pickingMode = PickingMode.Ignore;
            clockRow.Add(Art.Sprite(Art.Load("Ui", "icon_time"), 0, "Time", "action-timer-icon", "icon-time"));
            clockText = Ui.Text("", "plot-bar-text");
            clockRow.Add(clockText);
            clockBar.Add(clockRow);
            penBar.Add(clockBar);
            body.Add(penBar);

            for (int tier = 0; tier < Areas; tier++)
            {
                var holder = Ui.Div("farm-tier");
                var strip = new Carousel("farm-plots", "pen-slots");
                strip.SetHorizontal(true);
                var stack = Ui.Div("farm-plots-stack");
                for (int i = tier * GameRules.PenSlotsPerTier; i < (tier + 1) * GameRules.PenSlotsPerTier && i < game.PenSlotCount; i++)
                {
                    var c = new SlotCard(this, i);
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
            FoldMotion.Bind(Root, head, body, foldKey = "fold." + skill.Id + "/pens", true);
        }

        public void SetPortrait(bool p)
        {
            if (p == portrait) return;
            portrait = p;
            foreach (var c in cards)
            {
                int tier = GameRules.PenTier(c.Index);
                if (p) stacks[tier].Add(c.Root); else strips[tier].Add(c.Root);
            }
            for (int t = 0; t < rows.Length; t++)
            {
                Ui.Show(stacks[t], p);
                Ui.Show(strips[t], !p);
            }
        }

        /// <summary>The pen whose tab is open (0-3), or -1 before the first Refresh: PenScene shows it.</summary>
        public int Shown { get { return shown; } }

        /// <summary>Opens the Choose an animal popup of a slot (an empty paddock clicked in the scene).</summary>
        public void OpenPicker(int slot)
        {
            foreach (var c in cards) if (c.Index == slot) c.OpenPicker();
        }

        void Select(int tier)
        {
            shown = tier;
            penStamp = 0;
            for (int t = 0; t < rows.Length; t++) Ui.Show(rows[t], t == tier);
            foreach (var t in tabs)
            {
                t.Root.EnableInClassList("selected", t.Tier == tier);
                t.Root.EnableInClassList("picked", t.Tier == tier);
            }
        }

        /// <summary>Opens the pen an animal lives in and gives back the card to show for it: its own, else the first empty
        /// slot, else the pen's first (GameScreen.GoToNode).</summary>
        public VisualElement Reveal(NodeDef animal)
        {
            FoldMotion.Set(Root, body, true);
            Settings.SetOpen(foldKey, true);
            Select(animal.PenTier);
            VisualElement first = null, empty = null;
            foreach (var c in cards)
            {
                if (GameRules.PenTier(c.Index) != animal.PenTier) continue;
                var there = game.PenAnimal(c.Index);
                if (there == animal) return c.Root;
                if (first == null) first = c.Root;
                if (empty == null && there == null && game.PenSlotUnlocked(c.Index)) empty = c.Root;
            }
            return empty ?? first ?? Head;
        }

        static readonly string[] TierNames = { "Small pen", "Medium pen", "Large pen", "Breeding pen" };
        /// <summary>The tabs: the three pens and the breeding pen (GameRules.BreedTier).</summary>
        const int Areas = GameRules.PenTiers + 1;
        static int SlotsIn(int tier) { return tier == GameRules.BreedTier ? GameRules.BreedSlots : GameRules.PenSlotsPerTier; }

        /// <summary>A tab over the slots: the pen's name and a tag (its produce, the time to the next baby, slots open, or the level it needs).</summary>
        sealed class PenTab
        {
            public readonly Button Root;
            public readonly int Tier;
            readonly PenField field;
            readonly Label info;
            long stamp;

            public PenTab(PenField field, int tier)
            {
                this.field = field;
                Tier = tier;
                Root = Ui.Btn("", () => field.Select(tier), "tab", "farm-tab");
                Root.Add(Banner.Diamond());
                Root.Add(Ui.Text(TierNames[tier], "farm-tab-title"));
                info = Banner.Tag("", "small", "farm-tab-info");
                Root.Add(info);
            }

            public void Refresh()
            {
                var game = field.game;
                int first = Tier * GameRules.PenSlotsPerTier;
                int animals = game.PenAnimals(Tier), open = game.PenSlotsOpen(Tier), need = GameRules.PenSlotLevels[first];
                bool locked = open == 0 && game.State.Level(field.skill.Id) < need;
                bool breed = Tier == GameRules.BreedTier;
                int produce = breed ? 0 : (int)Math.Round(game.PenHappiness(Tier));
                long baby = breed ? (long)Math.Ceiling(game.BreedSecondsLeft()) : -1;
                if (!new Stamp().Add(locked).Add(animals).Add(open).Add(produce).Add(baby).Changed(ref stamp)) return;
                Root.EnableInClassList("locked", locked);
                info.EnableInClassList("off", animals == 0);
                Ui.SetText(info, (locked ? "level " + need
                    : baby >= 0 ? "baby " + Format.Duration(baby) : !breed && animals > 0 ? produce + "% produce"
                    : open + " / " + SlotsIn(Tier) + " open").ToUpperInvariant());
            }
        }

        public void Refresh()
        {
            int open = 0;
            for (int i = 0; i < game.PenSlotCount; i++) if (game.PenSlotUnlocked(i)) open++;
            long secs = (long)Math.Ceiling(game.PenSecondsLeft);
            if (new Stamp().Add(open).Add(secs).Changed(ref summaryStamp))
            {
                Ui.SetText(countNums, open + " / " + game.PenSlotCount);
                countFill.style.width = Length.Percent(game.PenSlotCount == 0 ? 0 : 100f * open / game.PenSlotCount);
                Ui.SetText(timerTag, "HARVEST IN " + Format.Duration(secs).ToUpperInvariant());
            }
            if (shown < 0)
            {
                int best = 0;
                for (int i = 0; i < game.PenSlotCount; i++) if (game.PenSlotUnlocked(i) && !GameRules.IsBreedSlot(i)) best = GameRules.PenTier(i);
                Select(best);
            }
            // Tending an animal opens its pen, so you see yourself at it.
            int tended = game.TendingSlot;
            if (tended != tendedLast)
            {
                tendedLast = tended;
                if (tended >= 0 && GameRules.PenTier(tended) != shown) Select(GameRules.PenTier(tended));
            }
            foreach (var t in tabs) t.Refresh();
            if (tendCheck.Due(0.2f)) RefreshTendAll();

            double happy = game.PenHappiness(shown);
            bool any = game.PenAnimals(shown) > 0;
            bool breed = shown == GameRules.BreedTier;
            // The breeding pen's bar fills towards the next baby, the others' towards the next harvest.
            double grown = game.BreedProgress01(), rare = game.RareBirthChance();
            long baby = (long)Math.Ceiling(game.BreedSecondsLeft());
            bool pair = breed && baby >= 0;
            int percent = (int)(grown * 100);
            clockBar.Set(pair ? grown : game.PenClock01);
            if (new Stamp().Add((int)Math.Round(happy)).Add(any).Add(secs).Add(breed).Add(pair).Add(baby).Add(percent).Add(rare).Changed(ref penStamp))
            {
                Ui.SetText(happyText, any ? "HAPPINESS " + Math.Round(happy) + "%" : "NO ANIMALS YET");
                // The breeding pen: the time to the next baby at this happiness, and the chance of it being rare.
                Ui.SetText(produceText, breed ? (pair ? "BABY " + Format.Duration(baby).ToUpperInvariant() + " · RARE " + Math.Round(rare * 100) + "%" : "NEEDS A PAIR")
                    : "PRODUCE ×" + game.PenProduce(shown).ToString("0.00"));
                Ui.SetText(clockText, pair ? "Next baby " + percent + "%" : "Next harvest in " + Format.Duration(secs));
            }
            foreach (var c in cards) if (GameRules.PenTier(c.Index) == shown) c.Refresh();
        }

        /// <summary>The head's red tag and its ribbon: gold TEND ALL while a round has something to do; dark "5 TO GO" on one;
        /// dark ALL HAPPY with every animal maxed; else dark, the hint saying what's missing.</summary>
        void RefreshTendAll()
        {
            int worst, unhappy = game.UnhappyAnimals(out worst), animals = game.PenAnimalCount;
            bool round = game.OnRound;
            int left = round ? game.RoundLeft : 0;
            string why = round ? null : game.CanStartRound();
            if (!new Stamp().Add(unhappy).Add(animals).Add(round).Add(left).Add(why == null ? 0 : why.GetHashCode()).Changed(ref tendStamp)) return;
            Ui.SetText(careTag, unhappy + (unhappy == 1 ? " NEEDS CARE" : " NEED CARE"));
            Ui.Show(careTag, unhappy > 0);
            queueAll.SetEnabled(animals > 0);
            bool ready = !round && why == null;
            Ui.SetText(tendAll, round ? left + " TO GO" : game.EveryAnimalMaxed ? "ALL HAPPY" : "TEND ALL");
            tendAll.SetEnabled(ready);
            tendAll.EnableInClassList("btn-primary", ready);
            tendAll.EnableInClassList("btn-secondary", !ready);
            tendRibbon.EnableInClassList("off", !ready);
            HoverCard.Hint(tendRibbon, ready ? "Feed, play with and groom every animal in every pen, the unhappiest first"
                : round ? "Tending every animal, the unhappiest first. Stop is in the bar at the top" : why);
        }

        /// <summary>Why something couldn't be done, as a toast (null: nothing).</summary>
        public void Show(string reason) { if (reason != null) toasts.Show(reason, "toast-danger"); }

        static readonly string[] NeedNames = { "Fed", "Fun", "Clean" };
        static readonly string[] CareNames = { "Feed", "Play", "Groom" };
        static readonly string[] CareVerbs = { "FEEDING", "PLAYING", "GROOMING" };

        /// <summary>One slot of a pen.</summary>
        sealed class SlotCard
        {
            public readonly VisualElement Root;
            readonly PenField field;
            readonly int index;
            public int Index { get { return index; } }
            readonly Label animalName, happyTag, produceText, lockInfo;
            readonly VisualElement sprite, animalBox, locked, careMenu, actions, foot;
            readonly ChooseBox choose;
            readonly List<NodeDef> kinds = new List<NodeDef>(); // the animals this slot takes
            VisualElement popup; // the open Choose popup
            readonly Bar[] needBars = new Bar[3];
            readonly Label[] needNums = new Label[3];
            readonly Label[] maxTags = new Label[3];
            readonly VisualElement[] needRows = new VisualElement[3];
            readonly Label careLabel;
            readonly Button[] careBtns = new Button[3];
            readonly Label[] careInfo = new Label[3];
            readonly Button careBtn, remove, unlock;
            long stamp;

            public SlotCard(PenField field, int index)
            {
                this.field = field;
                this.index = index;
                Root = Banner.DimCard("plot-card", "pen-card");

                var head = Ui.Div("row", "plot-head");
                head.Add(Banner.Gem("plot-gem"));
                head.Add(Ui.Text((GameRules.IsBreedSlot(index) ? "PARENT " : "SLOT ") + (index % GameRules.PenSlotsPerTier + 1), "plot-title"));
                animalName = Ui.Text("", "plot-crop");
                head.Add(animalName);
                Root.Add(head);

                // The art: the skill's little scene with the animal on the soil, the slot's level tag and its happiness.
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
                sprite = Art.Slot(0, "plot-sprite", "pen-sprite");
                art.Add(sprite);
                art.Add(Ui.LevelBadge(GameRules.PenSlotLevels[index]));
                var status = Ui.Div("row", "node-status", "plot-status");
                status.pickingMode = PickingMode.Ignore;
                status.Add(Banner.Gem("node-status-gem"));
                happyTag = Ui.Text("", "node-status-text");
                status.Add(happyTag);
                art.Add(status);
                // Clicking the animal while tending it speeds the action up, like clicking a node card (Game.ActiveClick).
                Ui.OnClick(art, e =>
                {
                    var g = field.game;
                    if (g.TendingSlot != index) return;
                    g.ActiveClick();
                    Ui.Pulse(Root, "pulse");
                    Ui.Pulse(sprite, "chop", 0.09f);
                });
                Root.Add(art);
                // Under the art: the rest of the card, scrolling when it holds more than fits (cards share one height).
                var body = new Carousel("plot-body") { FitContent = true, Step = 60f };
                Root.Add(body);
                foot = Ui.Div("plot-foot");
                Root.Add(foot);

                // An animal: a bar per need, what it gives next harvest, Tend ▾ (a menu: Feed, Play, Groom: picking one works
                // the animal like a node, raising that need a little each action) and Back to stock.
                animalBox = Ui.Div("pen-animal");
                for (int k = 0; k < 3; k++)
                {
                    var row = Ui.Div("row", "pen-need");
                    row.Add(Ui.Text(NeedNames[k], "pen-need-name"));
                    needBars[k] = new Bar("pen-need-bar", "pen-need-" + NeedNames[k].ToLowerInvariant());
                    row.Add(needBars[k]);
                    needNums[k] = Ui.Text("", "pen-need-num");
                    row.Add(needNums[k]);
                    // Tended to 100: "MAX" in gold; it stays full and adds produce until the next harvest.
                    maxTags[k] = Banner.Tag("MAX", "small", "pen-max-tag");
                    HoverCard.Hint(maxTags[k], "Maxed: stays full and gives +" + Math.Round(GameRules.MaxedBonus * 100) + "% produce until the next harvest");
                    row.Add(maxTags[k]);
                    needRows[k] = row;
                    animalBox.Add(row);
                }
                produceText = Ui.Text("", "plot-yield", "pen-produce");
                animalBox.Add(produceText);
                actions = Ui.Div("row", "pen-actions");
                careBtn = Ui.Btn("", () => ToggleMenu(), "btn-small", "pen-care-btn");
                careLabel = Ui.Text("TEND", "btn-icon-label");
                careBtn.Add(careLabel);
                careBtn.Add(Art.Sprite(Art.Load("Ui", "chevron_down"), 0, "v", "btn-icon-img"));
                actions.Add(careBtn);
                remove = Ui.Btn("BACK TO STOCK", null, "btn-ghost", "btn-small", "pen-remove");
                Ui.OnClick(remove, e => { string why; field.game.RemoveAnimal(index, out why); field.Show(why); });
                HoverCard.Hint(remove, "Take the animal out of the pen and put it back in your bank"
                    + (GameRules.IsBreedSlot(index) ? ". The next baby starts over" : ""));
                actions.Add(remove);
                foot.Add(actions);
                careMenu = Ui.Div("pen-care-menu");
                for (int k = 0; k < 3; k++)
                {
                    var care = (CareKind)k;
                    var b = Ui.Btn("", null, "btn-small", "pen-care-item");
                    b.Add(Ui.Text(CareNames[k], "pen-care-name"));
                    careInfo[k] = Ui.Text("", "pen-care-info");
                    b.Add(careInfo[k]);
                    Ui.OnClick(b, e =>
                    {
                        var g = field.game;
                        // Picking what it's already doing stops; anything else switches the action to it.
                        if (g.TendingSlot == index && g.TendingCare == care) g.StopAction();
                        else { string why; g.StartTending(index, care, out why); field.Show(why); }
                        Ui.Show(careMenu, false);
                        careBtn.EnableInClassList("selected", false);
                    });
                    careBtns[k] = b;
                    careMenu.Add(b);
                }
                Ui.Show(careMenu, false);
                foot.Add(careMenu);
                body.Add(animalBox);

                // Empty: one Choose an animal box; the animals are in its popup (OpenPicker).
                foreach (var n in field.skill.Nodes)
                    if (n.Animal && (GameRules.IsBreedSlot(index) || n.PenTier == GameRules.PenTier(index))) kinds.Add(n); // breeding: any kind
                choose = new ChooseBox("Choose an animal", OpenPicker, "pen-choose");
                body.Add(choose.Root);

                locked = Ui.Div("plot-locked");
                lockInfo = Ui.Text("", "plot-lock-info");
                locked.Add(lockInfo);
                body.Add(locked);
                unlock = Ui.Btn("UNLOCK", null, "btn-small", "plot-unlock");
                Ui.OnClick(unlock, e => { string why; field.game.UnlockPenSlot(index, out why); field.Show(why); });
                foot.Add(unlock);
            }

            /// <summary>Whether <paramref name="a"/> could go here now: your level allows it and you have one.</summary>
            bool Placeable(Game game, NodeDef a) { return game.State.Level(field.skill.Id) >= a.LevelRequired && game.AnimalsInStock(a) > 0; }

            /// <summary>The Choose popup: each animal of this slot's kind you have in your bank (a rare only once you have
            /// one), locked with its level while yours is too low; Buy in shop at the foot.</summary>
            public void OpenPicker()
            {
                var game = field.game;
                int level = game.State.Level(field.skill.Id);
                bool care = Tutorial.GuidesCare(game.Content, game.State);
                var options = new List<ChoosePicker.Option>();
                foreach (var a in kinds)
                {
                    long have = game.AnimalsInStock(a);
                    if (have <= 0) continue;
                    var animal = a;
                    bool lvl = level >= animal.LevelRequired;
                    options.Add(new ChoosePicker.Option
                    {
                        Icon = Art.Sprite(Art.Node(animal), 0, animal.Name, "item-icon"),
                        Name = animal.Name, Have = have, Level = animal.LevelRequired, Locked = !lvl,
                        Hover = t => HoverCard.Attach(t, WikiKind.Node, animal.Id),
                        Guide = care && lvl ? animal.Name : null,
                        Pick = () => { string why; bool ok = field.game.PlaceAnimal(index, animal.Id, out why); field.Show(why); return ok; },
                    });
                }
                var bottom = Ui.Div("row");
                bottom.Add(Ui.Text("Locked: your " + field.skill.Name + " level is too low.", "choose-popup-note"));
                var buy = Ui.Btn("BUY IN SHOP", () => { ClosePicker(); if (OpenShop != null) OpenShop(field.skill.Id); }, "btn-small", "pen-buy");
                HoverCard.Hint(buy, "Animals are sold in the Shop's " + field.skill.Name + " section");
                bottom.Add(buy);
                ClosePicker();
                popup = ChoosePicker.Open(Root, Art.Skill(field.skill.Id), "Choose an animal",
                    "Put an animal from your bank in " + (GameRules.IsBreedSlot(index) ? "Parent " : "Slot ") + (index % GameRules.PenSlotsPerTier + 1) + ".",
                    options, "No animals for this pen in your bank: buy one in the Shop.", bottom);
            }

            void ClosePicker()
            {
                if (popup != null) Popup.Dismiss(popup);
                popup = null;
            }

            /// <summary>The tutorial's "tend her" goal: the guide points at the animal to put in this pen, then Tend, then
            /// Play (nothing while you're already tending here).</summary>
            void RefreshGuide(Game game, bool open, NodeDef animal)
            {
                bool care = Tutorial.GuidesCare(game.Content, game.State) && game.TendingSlot != index;
                NodeDef first = null;
                if (care && open && animal == null) foreach (var a in kinds) if (first == null && Placeable(game, a)) first = a;
                TutorialGuide.Mark(choose.Root, first != null, first != null ? "PUT YOUR " + first.Name.ToUpperInvariant() + " HERE" : null);
                bool menu = careBtn.ClassListContains("selected");
                bool tend = care && animal != null && !menu;
                TutorialGuide.Mark(careBtn, tend, tend ? "TEND YOUR " + animal.Name.ToUpperInvariant() : null);
                TutorialGuide.Mark(careBtns[(int)CareKind.Play], care && animal != null && menu, "PLAY");
            }

            void ToggleMenu()
            {
                bool open = careMenu.resolvedStyle.display == DisplayStyle.None;
                Ui.Show(careMenu, open);
                careBtn.EnableInClassList("selected", open);
            }

            public void Refresh()
            {
                var game = field.game;
                bool open = game.PenSlotUnlocked(index);
                var animal = game.PenAnimal(index);
                int level = game.State.Level(field.skill.Id);
                var s = new Stamp().Add(open).Add(animal != null ? animal.Id : "").Add(level)
                    .Add(game.State.Bank.Count(ItemIds.Coins) >= GameRules.PenSlotCosts[index]);
                RefreshGuide(game, open, animal);
                if (animal != null)
                {
                    for (int k = 0; k < 3; k++) s = s.Add((int)Math.Floor(game.AnimalNeed(index, (Need)k)));
                    s = s.Add((int)Math.Round(game.PenHappiness(GameRules.PenTier(index))));
                    if (GameRules.IsBreedSlot(index)) s = s.Add((long)Math.Ceiling(game.BreedSecondsLeft()));
                    if (animal.Feed != null) s = s.Add(game.State.Bank.Count(animal.Feed));
                    for (int k = 0; k < 3; k++) s = s.Add(game.NeedMaxed(index, (Need)k));
                    s = s.Add(game.TendingSlot == index ? 1 + (int)game.TendingCare : 0);
                }
                else if (open) foreach (var a in kinds) s = s.Add(game.AnimalsInStock(a));
                if (!s.Changed(ref stamp)) return;

                bool empty = open && animal == null;
                Root.EnableInClassList("locked", !open);
                Root.EnableInClassList("empty", empty);
                Root.EnableInClassList("rare", animal != null && animal.RareOf != null);
                Ui.Show(animalBox, animal != null);
                Ui.Show(actions, animal != null);
                if (animal == null) Ui.Show(careMenu, false);
                Ui.Show(choose.Root, empty);
                Ui.Show(locked, !open);
                Ui.Show(unlock, !open);
                if (!empty) ClosePicker();
                Ui.SetText(animalName, animal != null ? animal.Name : !open ? "Locked" : "Empty");
                Art.Set(sprite, animal != null ? Art.Node(animal) : null);

                if (animal != null)
                {
                    double happy = game.AnimalHappiness(index);
                    bool tending = game.TendingSlot == index;
                    Root.EnableInClassList("tending", tending);
                    Ui.SetText(careLabel, !tending ? "TEND" : CareVerbs[(int)game.TendingCare]);
                    Ui.SetText(happyTag, Math.Round(happy) + "% HAPPY");
                    Root.EnableInClassList("unhappy", happy < 34);
                    for (int k = 0; k < 3; k++)
                    {
                        double v = game.AnimalNeed(index, (Need)k);
                        needBars[k].Set(v / 100);
                        bool maxed = game.NeedMaxed(index, (Need)k);
                        Ui.SetText(needNums[k], ((int)Math.Floor(v)).ToString());
                        Ui.Show(needNums[k], !maxed);
                        Ui.Show(maxTags[k], maxed);
                        needRows[k].EnableInClassList("maxed", maxed);
                        needRows[k].EnableInClassList("tending", tending && (int)game.TendingCare == k);
                        needBars[k].EnableInClassList("low", v < 25);
                    }
                    var parts = new List<string>();
                    for (int o = 0; o < animal.Outputs.Count; o++)
                    {
                        var d = animal.Outputs[o];
                        string name = game.Content.ItemName(d.ItemId);
                        long n = game.AnimalYield(index, o);
                        if (d.Harvests <= 1) parts.Add(n + " / " + d.Min + " " + name);
                        else parts.Add(n > 0 ? n + " " + name : name + " " + Math.Floor(game.AnimalGrown(index, o) * 100) + "% grown");
                    }
                    double bonus = game.AnimalBonus(index);
                    double baby = GameRules.IsBreedSlot(index) ? game.BreedSecondsLeft() : -1;
                    if (GameRules.IsBreedSlot(index))
                        Ui.SetText(produceText, baby >= 0 ? "Breeding: a baby in about " + Format.Duration(Math.Ceiling(baby))
                            : "Needs a partner of the same kind in the other slot");
                    else Ui.SetText(produceText, "Next harvest: " + string.Join(", ", parts.ToArray())
                        + (bonus > 0 ? " (+" + Math.Round(bonus * 100) + "% maxed)" : ""));
                    for (int k = 0; k < 3; k++)
                    {
                        var care = (CareKind)k;
                        bool maxed = game.NeedMaxed(index, (Need)k);
                        string info = maxed ? "maxed" : "raises " + NeedNames[k];
                        if (!maxed && care == CareKind.Feed && animal.Feed != null)
                            info += " · 1 " + game.Content.ItemName(animal.Feed) + " each (" + Format.Compact(game.State.Bank.Count(animal.Feed)) + ")";
                        bool doing = tending && game.TendingCare == care;
                        Ui.SetText(careInfo[k], doing ? "tending · click to stop" : info);
                        careBtns[k].EnableInClassList("selected", doing);
                        string why = doing ? null : game.CanTend(index, care);
                        careBtns[k].EnableInClassList("short", why != null); // still clickable: the toast says why
                        HoverCard.Hint(careBtns[k], why);
                    }
                }
                else Root.EnableInClassList("unhappy", false);

                if (empty)
                {
                    long ready = 0, held = 0;
                    foreach (var a in kinds)
                    {
                        long have = game.AnimalsInStock(a);
                        held += have;
                        if (level >= a.LevelRequired) ready += have;
                    }
                    choose.SetNote(ready > 0 ? Format.Compact(ready) + " ready in your bank" : held > 0 ? "None you can use yet" : "None in your bank",
                        ready == 0);
                }
                if (!open)
                {
                    int need = GameRules.PenSlotLevels[index];
                    long cost = GameRules.PenSlotCosts[index];
                    bool next = index % GameRules.PenSlotsPerTier == 0 || game.PenSlotUnlocked(index - 1);
                    Ui.SetText(lockInfo, (next ? "" : "Unlock the slot before first\n") + "Needs " + field.skill.Name + " level " + need
                        + "\n" + (cost > 0 ? "Costs " + Format.Whole(cost) + " coins" : "Free"));
                    bool can = game.CanUnlockPenSlot(index) == null;
                    unlock.SetEnabled(can);
                    unlock.EnableInClassList("btn-primary", can);
                    unlock.EnableInClassList("btn-secondary", !can);
                    lockInfo.EnableInClassList("short", !can);
                }
            }
        }
    }
}
