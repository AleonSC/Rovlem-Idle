using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The scene at the top of a pen skill's panel (Husbandry, <see cref="SkillDef.HasPens"/>), shown in place of
    /// <see cref="WorkScene"/> except while you do a barn chore (mockups/pen-strip): the pen whose tab is open below
    /// (<see cref="PenField.Shown"/>), its slots as paddocks side by side at the pen's own place on Farming's strip
    /// (<see cref="FarmStripSky"/>, art/pen_strip.py). Each animal potters about, eats at its trough (as full as it is
    /// fed), gets muddy, droops when a need is low with what it wants in a bubble, and sleeps at night; the one you tend
    /// comes to you. The plate under each says what it needs: FEED, PLAY or GROOM (a click does it), how far the care is,
    /// MAXED, its happiness, + ANIMAL, or the level or coins that open the slot. The produce pops up off each animal at a
    /// harvest, and a baby turns up in the breeding pen's nest. Display only: the rules are in Game.Pens.cs.
    /// </summary>
    public sealed class PenScene : Panel
    {
        // Art px are shown at 2x. A 48px frame's top is at 15, so feet stand at 59 (art/pen_strip.py); an animal's body is
        // centred 18 px into its frame.
        const int Scale = 2, Frame48 = 48 * Scale, FrameTop = 15 * Scale, Body = 18, Lead = 12, NarrowUnder = 700;
        const float PlateW = 116, PlateIconFrom = 66, Low = 35, WalkSpeed = 40f, PopSeconds = 1.8f, BabySeconds = 12f, LifeSeconds = 8f;
        // An animal's strip (pen_strip.py MOVES): where each move starts, its frames and their speed.
        enum Act { Stand, Walk, Eat, Sleep, Sad }
        static readonly int[] ActFrom = { 0, 4, 10, 18, 20 }, ActCount = { 4, 6, 8, 2, 4 };
        static readonly float[] ActFps = { 2.4f, 12f, 4f, 1f, 2.4f };
        static readonly string[] Places = { "farmstrip_pen_small", "farmstrip_pen_medium", "farmstrip_pen_large", "farmstrip_pen_breeding" };
        /// <summary>A pen's place behind it (GameRules.PenTier).</summary>
        internal static string PlaceOf(int penTier) { return Places[penTier]; }
        static readonly string[] Wants = { "FEED", "PLAY", "GROOM" }, Tending = { "FEEDING", "PLAYING", "GROOMING" };
        static readonly float[] Lamps = { 1f, 0.35f, 0f, 0.8f }; // per DayLight look, as the land's own (farm_strip.py LOOKS)

        /// <summary>One slot of the pen.</summary>
        sealed class Paddock
        {
            public int Slot; // in the pens (Game.PenAnimal)
            public bool Open;
            public VisualElement Root, Straw, Bubble, BubbleIcon, Divider, Lantern;
            public AnimSprite Trough, Animal, Dirt, Fx, Locked;
            public VisualElement Plate, PlateIcon, Segs;
            public readonly VisualElement[] Seg = new VisualElement[3];
            public Label PlateText;
            public string PlateTone;
            public long PlateStamp;
            public NodeDef Kind; // whose clips these are
            public Clip Strip, Mud, Feed;
            public float X, Clock; // art px off the paddock's middle; seconds into its day
            public bool Placed, Flip;
            public int Wish = -1; // the care its bubble shows
        }

        readonly Game game;
        readonly SkillDef skill;
        readonly VisualElement stage, popups;
        readonly FarmStripSky sky;
        readonly Label caption, captionGold;
        readonly List<Paddock> paddocks = new List<Paddock>();
        readonly AnimSprite player, baby;
        readonly VisualElement nest, nestFront, nestHeart;
        readonly PopLayer pops;
        readonly Clip[] careClips = new Clip[3];
        readonly Clip hearts, flies, zzz;
        string material = "?";
        int tier = -1;
        bool narrow;
        float slotW, sinceImpact = 99f, popLeft, babyLeft, clock;
        string babyName;
        long rowStamp, captionStamp;
        int popCount;

        /// <summary>The pens below: whose tab is open, and the Choose popup (set by SkillPanel once built).</summary>
        public PenField Field;

        /// <summary>The Queue page's strip (QueueStrip): it shows the pen of the animal you tend, and a click only speeds you up.</summary>
        internal bool Follow;
        /// <summary>You're not on stage (walking between two scenes).</summary>
        internal bool Away;
        /// <summary>The hour's light on the sprites.</summary>
        internal Color Light { get { return sky.Tint; } }

        /// <summary>Where you stand beside the animal you tend (the first paddock before that), as <see cref="WorkScene.FindYou"/>.</summary>
        internal bool FindYou(out Vector2 foot, out float size)
        {
            size = Frame48;
            foot = Vector2.zero;
            if (paddocks.Count == 0 || slotW <= 0) return false;
            var p = At(game.TendingSlot) ?? paddocks[0];
            foot = new Vector2(CentreOf(p) - slotW / 2f + YouAt, FrameTop + Frame48);
            return true;
        }

        /// <summary>Your frame's left in the paddock.</summary>
        float YouAt { get { return Mathf.Round(slotW / 2f) + (narrow ? 4 - Body - 17 : -Body - 22) * Scale; } }

        /// <summary>True when the skill has pens and their art.</summary>
        public readonly bool Available;

        public PenScene(Game game, SkillDef skill) : base("work-scene", "farm-scene", "pen-scene")
        {
            this.game = game;
            this.skill = skill;
            Available = skill.HasPens && Art.Load("FarmStrip", "sky_day") != null && FarmStripSky.HasLand(Places[0]) && Art.Load("PenStrip", "straw") != null;
            if (!Available) return;

            var back = Ui.Div("scene-daynight");
            back.pickingMode = PickingMode.Ignore;
            Root.Add(back);
            sky = FarmStripSky.For(back);

            stage = Ui.Div("scene-stage");
            stage.RegisterCallback<GeometryChangedEvent>(e => Place());
            Root.Add(stage);
            player = new AnimSprite(Frame48, "pen-sprite-at");
            hearts = Clip.Load("PenStrip", "hearts");
            flies = Clip.Load("PenStrip", "flies");
            zzz = Clip.Load("PenStrip", "zzz");
            nest = Prop("nest", 34, 13);
            nestHeart = Prop("heart", 9, 9);
            nestFront = Prop("nest_front", 30, 9);
            baby = new AnimSprite(Frame48 / 2, "pen-sprite-at"); // half an animal's size
            popups = Ui.Div("scene-popups");
            popups.pickingMode = PickingMode.Ignore;
            pops = new PopLayer(popups, game);

            var status = Ui.Div("scene-caption", "farm-caption", "pen-caption");
            status.pickingMode = PickingMode.Ignore;
            status.Add(Banner.Gem());
            caption = Ui.Text("", "farm-caption-text");
            status.Add(caption);
            captionGold = Ui.Text("", "farm-caption-text", "pen-caption-gold");
            status.Add(captionGold);
            Root.Add(status);

            // A click anywhere while you tend speeds it up, as in WorkScene.
            Root.RegisterCallback<ClickEvent>(e => { if (game.TendingSlot >= 0) game.ActiveClick(); });
            game.ActionCompleted += OnCompleted;
            game.ActiveClicked += OnActiveClicked;
        }

        public override void Unbind()
        {
            if (!Available) return;
            game.ActionCompleted -= OnCompleted;
            game.ActiveClicked -= OnActiveClicked;
        }

        // ---------------- The paddocks ----------------

        /// <summary>A still from Art/PenStrip at 2x, moved by SceneKit.</summary>
        static VisualElement Prop(string art, int w, int h)
        {
            var e = Ui.Div("pen-sprite-at");
            e.pickingMode = PickingMode.Ignore;
            SetArt(e, art);
            SceneKit.Size(e, w * Scale, h * Scale);
            return e;
        }

        static void SetArt(VisualElement e, string art)
        {
            var tex = Art.Load("PenStrip", art);
            e.style.backgroundImage = tex != null ? new StyleBackground(tex) : new StyleBackground(StyleKeyword.None);
        }

        static AnimSprite Sprite(VisualElement parent, params string[] classes)
        {
            var s = new AnimSprite(Frame48, classes);
            s.AddToClassList("pen-sprite-at");
            parent.Add(s);
            return s;
        }

        /// <summary>Rebuilds the row when another pen's tab is opened or a slot unlocks.</summary>
        void SyncRow()
        {
            int want = Follow ? (game.TendingSlot >= 0 ? GameRules.PenTier(game.TendingSlot) : Math.Max(0, tier)) : Field != null && Field.Shown >= 0 ? Field.Shown : 0;
            if (!new Stamp().Add(want).Add(game.PenSlotsOpen(want)).Changed(ref rowStamp)) return;
            if (tier != want) { babyLeft = 0; popLeft = 0; }
            tier = want;
            sky.ShowLand(Places[tier]);
            stage.Clear();
            paddocks.Clear();
            int first = tier * GameRules.PenSlotsPerTier, count = tier == GameRules.BreedTier ? GameRules.BreedSlots : GameRules.PenSlotsPerTier;
            for (int i = first; i < first + count && i < game.PenSlotCount; i++)
            {
                var p = Build(i, i - first);
                paddocks.Add(p);
                stage.Add(p.Root);
            }
            if (tier == GameRules.BreedTier)
            {
                stage.Add(nest);
                stage.Add(nestHeart);
                stage.Add(baby);
                stage.Add(nestFront);
            }
            stage.Add(popups);
            Place();
        }

        Paddock Build(int slot, int n)
        {
            var p = new Paddock { Slot = slot, Open = game.PenSlotUnlocked(slot), Clock = LifeSeconds * 0.3f * (n + 1) };
            p.Root = Ui.Div("pen-paddock");
            if (n > 0 && tier != GameRules.BreedTier) // the rails and lantern before it
            {
                p.Lantern = Prop("lantern", 52, 52);
                p.Divider = Prop("divider", 6, 34);
                p.Root.Add(p.Divider);
                p.Root.Add(p.Lantern);
            }
            if (!p.Open)
            {
                p.Locked = Sprite(p.Root);
                p.Locked.Show(Clip.Load("FarmStrip", "plot_locked"), 0);
                int level = GameRules.PenSlotLevels[slot];
                long cost = GameRules.PenSlotCosts[slot];
                HoverCard.Hint(p.Root, "Slot " + (n + 1) + " opens at " + skill.Name + " level " + level
                    + (cost > 0 ? " for " + Format.Whole(cost) + " coins" : "") + ": unlock it on its card below");
                BuildPlate(p);
                return p; // a click falls through
            }
            p.Straw = Prop("straw", 56, 9);
            p.Root.Add(p.Straw);
            p.Trough = new AnimSprite(1, "pen-sprite-at");
            SceneKit.Size(p.Trough, 26 * Scale, 14 * Scale);
            p.Root.Add(p.Trough);
            p.Animal = Sprite(p.Root, "pen-beast");
            p.Dirt = Sprite(p.Root, "pen-beast");
            p.Fx = Sprite(p.Root);
            p.Bubble = Ui.Div("pen-sprite-at", "pen-bubble");
            SetArt(p.Bubble, "bubble");
            p.BubbleIcon = Ui.Div("sprite", "pen-bubble-icon");
            p.Bubble.Add(p.BubbleIcon);
            Ui.NoPicking(p.Bubble);
            p.Root.Add(p.Bubble);
            BuildPlate(p);
            HoverCard.Attach(p.Root, () =>
            {
                var a = game.PenAnimal(slot);
                return a != null ? new HoverRef(WikiKind.Node, a.Id) : new HoverRef(WikiKind.Skill, skill.Id);
            });
            Ui.OnClick(p.Root, e => Clicked(p, e));
            return p;
        }

        /// <summary>An empty paddock opens its Choose popup; an animal gets the care it needs most.</summary>
        void Clicked(Paddock p, ClickEvent e)
        {
            if (Follow || game.TendingSlot == p.Slot) return; // the scene's own click speeds it up
            e.StopPropagation();
            if (game.PenAnimal(p.Slot) == null) { if (Field != null) Field.OpenPicker(p.Slot); return; }
            int care = LowestNeed(p.Slot);
            if (game.AnimalNeed(p.Slot, (Need)care) >= Low && game.CanTend(p.Slot, (CareKind)care) != null) // no crop for it: what else would help
                for (int k = 0; k < 3; k++) if (game.CanTend(p.Slot, (CareKind)k) == null) { care = k; break; }
            string why;
            if (game.StartTending(p.Slot, (CareKind)care, out why)) return;
            Ui.Pulse(p.Root, "chop", 0.09f);
            if (Field != null) Field.Show(why);
        }

        /// <summary>The need (0-2) that's lowest and not maxed (0 when all are).</summary>
        int LowestNeed(int slot)
        {
            int low = -1;
            for (int k = 0; k < 3; k++)
                if (!game.NeedMaxed(slot, (Need)k) && (low < 0 || game.AnimalNeed(slot, (Need)k) < game.AnimalNeed(slot, (Need)low))) low = k;
            return Math.Max(0, low);
        }

        void Place()
        {
            float w = stage.resolvedStyle.width;
            if (float.IsNaN(w) || w <= 0 || paddocks.Count == 0) return;
            narrow = w < NarrowUnder;
            stage.EnableInClassList("farm-narrow", narrow);
            Root.EnableInClassList("pen-narrow", narrow);
            float lead = narrow ? 0 : Lead;
            slotW = (w - lead) / paddocks.Count;
            float mid = Mathf.Round(slotW / 2f), plateW = Mathf.Min(PlateW, slotW - 4);
            for (int i = 0; i < paddocks.Count; i++)
            {
                var p = paddocks[i];
                p.Root.style.left = Mathf.Round(lead + slotW * i);
                p.Root.style.width = slotW;
                p.Plate.style.width = plateW;
                p.Plate.style.left = Mathf.Round(mid - plateW / 2f);
                p.Plate.EnableInClassList("farm-plate-bare", plateW < PlateIconFrom);
                p.PlateStamp = 0;
                if (p.Divider != null)
                {
                    SceneKit.Move(p.Divider, -2 * Scale, 34 * Scale);
                    SceneKit.Move(p.Lantern, -25 * Scale, 19 * Scale);
                }
                if (p.Locked != null) { SceneKit.Move(p.Locked, mid - Body * Scale, FrameTop); continue; }
                SetArt(p.Straw, narrow ? "straw_small" : "straw");
                SceneKit.Size(p.Straw, (narrow ? 40 : 56) * Scale, 9 * Scale);
                SceneKit.Move(p.Straw, mid - (narrow ? 20 : 44) * Scale, 52 * Scale);
                Ui.Show(p.Trough, !narrow); // no room on a phone
                SceneKit.Move(p.Trough, mid + TroughAt * Scale, 46 * Scale);
            }
            if (tier != GameRules.BreedTier) return;
            float c = Mathf.Round(lead + slotW);
            SceneKit.Move(nest, c - 17 * Scale, 50 * Scale);
            SceneKit.Move(nestFront, c - 15 * Scale, 52 * Scale);
            SceneKit.Move(baby, c - Body, 57 * Scale - 44); // its feet are 44 px down its frame
        }

        /// <summary>Art px from the paddock's middle to its trough: 34, less where the paddock is tight.</summary>
        int TroughAt { get { return (int)Mathf.Min(34, slotW / 2f / Scale - 28); } }

        // ---------------- Events ----------------

        void OnCompleted(ActionCompletedInfo info)
        {
            if (game.IsSimulating || info.SkillId != skill.Id || Root.panel == null || tier < 0) return;
            if (info.Pen < 0) // a barn chore, or one go at the animal you tend
            {
                var at = At(game.TendingSlot);
                if (at == null) return;
                sinceImpact = 0;
                if (Settings.XpPopups && info.Xp > 0)
                    pops.Text("+" + Format.Whole(info.Xp) + " xp", "scene-popup-xp-text", null, "scene-popup-xp", CentreOf(at) - 18 + popCount++ % 3 * 10, 1.0f);
                return;
            }
            if (GameRules.PenTier(info.Pen) != tier) return;
            popLeft = PopSeconds;
            if (info.Bred)
            {
                var item = game.Content.Item(info.NodeId);
                babyName = item != null ? item.Name : info.NodeId;
                babyLeft = BabySeconds;
                baby.Show(Clip.Load("PenStrip", info.NodeId), 0);
                pops.Loot(info.Gained[0], Mathf.Round((narrow ? 0 : Lead) + slotW) - 30, 1.2f);
                return;
            }
            var p = At(info.Pen);
            if (p == null) return;
            for (int i = 0; i < info.Gained.Count; i++) // off each animal in turn
            {
                var got = info.Gained[i];
                bool doubled = info.Doubled;
                float x = CentreOf(p) + p.X * Scale - 30, wait = (p.Slot % GameRules.PenSlotsPerTier) * 0.15f + i * 0.35f;
                UiRoot.After(wait + 0.01f, () => { if (popups.panel != null) pops.Loot(got, x, 1.2f, doubled); });
            }
        }

        /// <summary>A click while you tend shows as a quick extra go.</summary>
        void OnActiveClicked()
        {
            if (game.IsSimulating || Root.panel == null || game.TendingSlot < 0) return;
            if (sinceImpact > WorkScene.ImpactSeconds + WorkScene.RecoverSeconds) sinceImpact = 0;
        }

        Paddock At(int slot)
        {
            foreach (var p in paddocks) if (p.Slot == slot && p.Open) return p;
            return null;
        }

        float CentreOf(Paddock p) { return (narrow ? 0 : Lead) + slotW * (paddocks.IndexOf(p) + 0.5f); }

        // ---------------- Plates ----------------

        static void BuildPlate(Paddock p)
        {
            p.Plate = Ui.Div("farm-plate", "pen-plate");
            p.PlateIcon = Ui.Div("sprite", "farm-plate-icon");
            p.Plate.Add(p.PlateIcon);
            p.PlateText = Ui.Text("", "farm-plate-text");
            p.Plate.Add(p.PlateText);
            p.Segs = Ui.Div("pen-plate-needs"); // fed, fun, clean
            for (int k = 0; k < 3; k++)
            {
                var well = Ui.Div("pen-plate-need");
                p.Seg[k] = Ui.Div("pen-plate-need-fill", "pen-plate-need-" + k);
                well.Add(p.Seg[k]);
                p.Segs.Add(well);
            }
            p.Plate.Add(p.Segs);
            Ui.NoPicking(p.Plate); // the paddock takes the click
            p.Root.Add(p.Plate);
        }

        static void SetPlate(Paddock p, string tone, Texture2D icon, string text, bool needs)
        {
            if (p.PlateTone != tone)
            {
                if (p.PlateTone != null) p.Plate.RemoveFromClassList(p.PlateTone);
                p.Plate.AddToClassList(tone);
                p.PlateTone = tone;
            }
            p.Plate.EnableInClassList("pen-plate-barred", needs);
            p.Plate.EnableInClassList("pen-plate-empty", p.Open && p.Kind == null);
            Ui.Show(p.Segs, needs);
            Ui.Show(p.PlateIcon, icon != null);
            if (icon != null) Art.Set(p.PlateIcon, icon);
            Ui.SetText(p.PlateText, text);
        }

        /// <summary>What a care needs: the animal's crop, the feather wand or the brush.</summary>
        static Texture2D CareIcon(NodeDef animal, int care)
        {
            return care == 0 ? Art.Item(animal.Feed) : Art.Load("PenStrip", care == 1 ? "play" : "groom");
        }

        void SyncPlate(Paddock p, NodeDef animal)
        {
            int i = p.Slot;
            if (!p.Open)
            {
                int level = GameRules.PenSlotLevels[i];
                bool reached = game.State.Level(skill.Id) >= level;
                if (!new Stamp().Add(reached).Changed(ref p.PlateStamp)) return;
                if (reached) SetPlate(p, "farm-plate-locked", Art.Item(ItemIds.Coins), Format.Compact(GameRules.PenSlotCosts[i]), false);
                else SetPlate(p, "farm-plate-locked", Art.Load("Ui", "lock"), "Lv " + level, false);
                return;
            }
            if (animal == null)
            {
                if (new Stamp().Add(-1L).Changed(ref p.PlateStamp)) SetPlate(p, "farm-plate-plant", Art.Load("Ui", "icon_plus"), "ANIMAL", false);
                return;
            }
            int fed = Percent(i, 0), fun = Percent(i, 1), clean = Percent(i, 2), low = LowestNeed(i);
            bool tending = game.TendingSlot == i;
            int care = (int)game.TendingCare, maxed = game.MaxedNeeds(i), happy = (int)Math.Round(game.AnimalHappiness(i));
            if (!new Stamp().Add(animal).Add(fed).Add(fun).Add(clean).Add(low).Add(tending).Add(care).Add(maxed).Add(happy).Changed(ref p.PlateStamp)) return;
            for (int k = 0; k < 3; k++)
            {
                int v = k == 0 ? fed : k == 1 ? fun : clean;
                p.Seg[k].style.width = Length.Percent(v);
                p.Seg[k].EnableInClassList("low", v < Low);
            }
            if (tending) SetPlate(p, "pen-plate-tending", CareIcon(animal, care), (narrow ? "" : Tending[care] + " ") + Percent(i, care) + "%", true);
            else if (maxed == 3) SetPlate(p, "farm-plate-ripe", null, "MAXED", false);
            else if (Percent(i, low) < Low) SetPlate(p, "farm-plate-plant", CareIcon(animal, low), Wants[low], true);
            else SetPlate(p, "pen-plate-content", Art.Load("PenStrip", happy >= 60 ? "heart" : "heart_low"), happy + "%", true);
        }

        int Percent(int slot, int need) { return (int)Math.Floor(game.AnimalNeed(slot, (Need)need) + 1e-6); }

        // ---------------- Per frame ----------------

        public override void Refresh()
        {
            if (!Available) return;
            float dt = Time.unscaledDeltaTime, step = Mathf.Min(dt, 0.25f);
            SyncRow();
            sky.Tick(dt);
            sinceImpact += dt;
            clock = (clock + step) % 60f;
            popLeft -= dt;
            babyLeft -= dt;
            int a, b;
            float t;
            DayLight.LookNow(out a, out b, out t);
            bool night = (t < 0.5f ? a : b) == DayLight.Night;
            float lamps = Mathf.Lerp(Lamps[a], Lamps[b], t);
            Paddock tended = null;
            foreach (var p in paddocks)
            {
                if (p.Divider != null)
                {
                    SceneKit.Tint(p.Divider, sky.Tint);
                    SceneKit.Opacity(p.Lantern, lamps);
                }
                var animal = game.PenAnimal(p.Slot);
                if (p.Locked != null) { SyncPlate(p, null); SceneKit.Tint(p.Locked, sky.Tint); continue; }
                SyncKind(p, animal);
                SyncPlate(p, animal);
                SceneKit.Tint(p.Straw, sky.Tint);
                SceneKit.Tint(p.Trough, sky.Tint);
                double fed = game.AnimalNeed(p.Slot, Need.Fed);
                p.Trough.Show(p.Feed, animal == null || fed < 5 ? 0 : 1 + (int)Math.Round(fed / 100 * 3));
                if (animal == null) continue;
                if (game.TendingSlot == p.Slot) tended = p;
                Live(p, animal, night, step);
            }
            Tend(Away ? null : tended);
            if (tier == GameRules.BreedTier) TickNest();
            SyncCaption();
        }

        /// <summary>The slot's clips when its animal changes (or leaves).</summary>
        void SyncKind(Paddock p, NodeDef animal)
        {
            if (p.Feed != null && p.Kind == animal) return;
            p.Kind = animal;
            p.Placed = false;
            p.Wish = -1;
            p.Strip = animal != null ? Clip.Load("PenStrip", animal.Id) : null;
            p.Mud = animal != null ? Clip.Load("PenStrip", animal.Id + "_dirt") : null;
            p.Feed = (animal != null ? Clip.LoadGrid("PenStrip", "trough_" + animal.Feed, 5, 5) : null) ?? Clip.LoadGrid("PenStrip", "trough_wheat", 5, 5);
            Ui.Show(p.Animal, animal != null);
            Ui.Show(p.Dirt, animal != null);
            Ui.Show(p.Fx, false);
            Ui.Show(p.Bubble, false);
        }

        /// <summary>One animal: where it is, what it does and what shows over it.</summary>
        void Live(Paddock p, NodeDef animal, bool night, float dt)
        {
            int slot = p.Slot, low = LowestNeed(slot);
            bool tended = game.TendingSlot == slot, sad = Percent(slot, low) < Low && !game.NeedMaxed(slot, (Need)low);
            double clean = game.AnimalNeed(slot, Need.Clean);
            p.Clock += dt;
            if (p.Clock >= 6000f) p.Clock -= 6000f; // a whole number of its days
            float x;
            var act = Act.Stand;
            bool flip = false;
            if (tended)
            {
                x = narrow ? 4 : 0;
                act = TendedAct((int)game.TendingCare, Progress, sinceImpact);
            }
            else if (night) { x = narrow ? 0 : -8; act = Act.Sleep; }
            else if (sad) { x = narrow ? 0 : -6; act = Act.Sad; }
            else Potter(p.Clock % LifeSeconds, out x, out act, out flip);

            // Called over, off to bed or back to its day: it walks there.
            float gap = x - p.X;
            if (!p.Placed || Mathf.Abs(gap) <= WalkSpeed * dt) p.X = x;
            else
            {
                p.X += (gap > 0 ? 1 : -1) * WalkSpeed * dt;
                act = Act.Walk;
                flip = gap > 0;
            }
            p.Placed = true;
            int f = FrameOf(act, p.Clock);
            float left = Mathf.Round(slotW / 2f) + (Mathf.Round(p.X) - Body) * Scale;
            p.Animal.Show(p.Strip, f);
            p.Dirt.Show(p.Mud, f);
            SceneKit.Move(p.Animal, left, FrameTop);
            SceneKit.Move(p.Dirt, left, FrameTop);
            if (flip != p.Flip)
            {
                p.Flip = flip;
                p.Animal.EnableInClassList("pen-flip", flip);
                p.Dirt.EnableInClassList("pen-flip", flip);
            }
            SceneKit.Tint(p.Animal, sky.Tint);
            SceneKit.Tint(p.Dirt, sky.Tint);
            SceneKit.Opacity(p.Dirt, (float)(60 - clean) / 60f * 1.4f);

            // Asleep, filthy or delighted.
            var fx = act == Act.Sleep ? zzz : clean < 30 ? flies : !tended && Percent(slot, low) >= 85 && !night ? hearts : null;
            Ui.Show(p.Fx, fx != null);
            if (fx != null)
            {
                if (p.Fx.Current != fx) p.Fx.Play(fx, 12f, true);
                p.Fx.Tick(dt);
                SceneKit.Move(p.Fx, left, FrameTop);
            }
            bool wish = sad && !tended && popLeft <= 0;
            Ui.Show(p.Bubble, wish);
            if (!wish) return;
            if (p.Wish != low) Art.Set(p.BubbleIcon, CareIcon(animal, p.Wish = low));
            SceneKit.Move(p.Bubble, left + (Body - 9) * Scale - 13, 31 + Mathf.Round(1.5f * Mathf.Sin(clock * Mathf.PI)));
        }

        static int FrameOf(Act act, float clock) { return ActFrom[(int)act] + (int)(clock * ActFps[(int)act]) % ActCount[(int)act]; }

        /// <summary>What an animal does while it's fed, played with or groomed.</summary>
        static Act TendedAct(int care, double progress, float sinceImpact)
        {
            if (care == 0 && (progress < 0.35 || sinceImpact < 0.4f)) return Act.Eat;
            if (care == 1 && (progress > 0.8 || sinceImpact < 0.2f)) return Act.Walk; // it jumps at the feathers
            return Act.Stand;
        }

        /// <summary>The frame of a tended animal's strip. The title screen shows it the same way.</summary>
        internal static int TendedFrame(int care, double progress, float sinceImpact, float clock)
        {
            return FrameOf(TendedAct(care, progress, sinceImpact), clock);
        }

        /// <summary>A happy animal's day, over and over: eats what it finds, looks round, ambles to its trough, eats, back.</summary>
        void Potter(float t, out float x, out Act act, out bool flip)
        {
            float far = narrow ? 4 : TroughAt - 18, near = -(narrow ? 4 : Mathf.Min(30, slotW / 2f / Scale - 20));
            flip = t >= 1.7f && t < 6f; // on the way there and at the trough
            if (t < 1f) { x = near; act = Act.Eat; }
            else if (t < 1.7f) { x = near; act = Act.Stand; }
            else if (t < 3.7f) { x = Mathf.Lerp(near, far, (t - 1.7f) / 2f); act = Act.Walk; }
            else if (t < 5.5f) { x = far; act = Act.Eat; }
            else if (t < 6f) { x = far; act = Act.Stand; }
            else { x = Mathf.Lerp(far, near, (t - 6f) / 2f); act = Act.Walk; }
        }

        double Progress { get { return game.CurrentAction != null ? game.CurrentAction.Progress01 : 0; } }

        /// <summary>You, beside the animal you tend, working as WorkScene's worker does.</summary>
        void Tend(Paddock p)
        {
            if (p == null)
            {
                if (player.parent != null) player.RemoveFromHierarchy();
                return;
            }
            string mat = game.Boosts(skill.Id).ToolMaterial;
            if (mat != material)
            {
                material = mat;
                for (int k = 0; k < 3; k++) careClips[k] = SceneKit.WorkerClip("player", WorkScene.CareVerbs[k], material);
            }
            if (player.parent != p.Root) p.Root.Insert(p.Root.IndexOf(p.Animal), player); // behind the animal
            var clip = careClips[(int)game.TendingCare];
            player.Show(clip, WorkScene.Pose(clip, sinceImpact, Progress));
            SceneKit.Move(player, YouAt, FrameTop);
            SceneKit.Tint(player, sky.Tint);
        }

        /// <summary>The nest between the pair: a heart in it while a baby is on its way, then the baby for a while.</summary>
        void TickNest()
        {
            SceneKit.Tint(nest, sky.Tint);
            SceneKit.Tint(nestFront, sky.Tint);
            SceneKit.Tint(baby, sky.Tint);
            bool born = babyLeft > 0, pair = !born && game.BreedSecondsLeft() >= 0;
            Ui.Show(baby, born);
            Ui.Show(nestHeart, pair);
            Ui.Show(nestFront, !born);
            if (pair) SceneKit.Move(nestHeart, Mathf.Round((narrow ? 0 : Lead) + slotW) - 9, (36 + Mathf.Round(Mathf.Sin(clock * Mathf.PI / 2f))) * Scale);
        }

        void SyncCaption()
        {
            long secs = (long)Math.Ceiling(game.PenSecondsLeft);
            bool breed = tier == GameRules.BreedTier, any = game.PenAnimals(tier) > 0, popping = popLeft > 0, born = babyLeft > 0;
            double rare = breed ? game.RareBirthChance() : 0;
            long untilBaby = breed ? (long)Math.Ceiling(game.BreedSecondsLeft()) : -1;
            int grown = breed ? (int)(game.BreedProgress01() * 100) : 0;
            int share = (int)Math.Round(game.PenHappiness(tier));
            if (!new Stamp().Add(secs).Add(tier).Add(any).Add(popping).Add(born).Add(untilBaby).Add(grown).Add(rare).Add(share).Changed(ref captionStamp)) return;
            string left = Format.Duration(secs);
            if (breed)
            {
                Ui.SetText(caption, (born ? Format.Article(babyName) + " was born"
                    : untilBaby >= 0 ? "Baby in " + Format.Duration(untilBaby) + " · rare " + Math.Round(rare * 100) + "%" : "Needs a pair").ToUpperInvariant());
                Ui.SetText(captionGold, untilBaby >= 0 && !born ? grown + "%" : "");
                return;
            }
            Ui.SetText(caption, (!any ? "No animals yet" : popping ? "Harvested" : "Harvest in " + left).ToUpperInvariant());
            Ui.SetText(captionGold, any ? "×" + game.PenProduce(tier).ToString("0.00") : "");
        }
    }
}
