using System;
using System.Collections.Generic;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// One skill: header with level and XP, then a card per node. Click a card to start it; click the
    /// active card to work faster (active play). Locked nodes show their level requirement.
    /// </summary>
    public sealed partial class SkillPanel : Panel
    {
        readonly Game game;
        readonly SkillDef skill;
        readonly Toasts toasts;
        Label levelText;
        /// <summary>Minimized header: "LV 10" beside the skill name (the rest of the header is hidden).</summary>
        Label miniLevelText;
        Label xpText, xpToText, xpNextText;
        Label etaText;
        long etaStamp;
        Bar xpBar;
        /// <summary>Minimized header: the xp bar after the level.</summary>
        Bar miniXpBar;
        readonly List<NodeCard> cards = new List<NodeCard>();
        readonly List<NodeGroup> groups = new List<NodeGroup>();
        readonly List<NodeCard> questCards = new List<NodeCard>();
        VisualElement questSection;
        /// <summary>The header's minimize button, top right: a square fold box with a gold chevron like the groups'
        /// (up folds the header to name and level, down opens it). Toggles "minimized" on the header; saved per key.</summary>
        internal static Button HeaderFoldButton(VisualElement header, string key)
        {
            Button btn = null;
            Action apply = null;
            btn = Ui.Btn("", () =>
            {
                bool open = header.ClassListContains("minimized");
                Settings.SetOpen(key, open);
                apply();
                UiSound.Fold(open);
            }, "btn-ghost", "square-fold-btn", "header-fold-btn");
            var icon = Art.Sprite(Art.Load("Ui", "chevron_up"), 0, "Minimize", "header-fold-icon");
            btn.Add(icon);
            apply = () =>
            {
                bool min = !Settings.IsOpen(key, true);
                header.EnableInClassList("minimized", min);
                Art.Set(icon, Art.Load("Ui", min ? "chevron_down" : "chevron_up"));
                HoverCard.Hint(btn, min ? "Show the skill details" : "Hide the skill details");
            };
            apply();
            return btn;
        }

        /// <summary>The animated strip: <see cref="FarmScene"/> for a plot skill, <see cref="PenScene"/> for a pen skill,
        /// <see cref="MapScene"/> for Cartography,
        /// else <see cref="WorkScene"/>.</summary>
        Panel scene;
        bool sceneShown;
        /// <summary>Farming and Husbandry: while you do a chore (a plain node) its WorkScene shows in place of the FarmScene or
        /// PenScene, which shows your own plots or animals the rest of the time. Null for other skills.</summary>
        WorkScene pickScene;
        PenScene penScene;
        ForemanBar foreman;
        /// <summary>The worker button in the scene's bottom-left corner that opens the Overtime window (null without a scene).</summary>
        OvertimeWindow overtime;
        RankBar ranks;
        /// <summary>The About window (the About icon): what the skill is, its links and your bonuses.</summary>
        SkillAbout aboutWindow;
        /// <summary>The skill's overall proficiency (Core Proficiency.SkillPercent) under the xp bar, its line and the button
        /// for its unlocks window; null for skills without nodes (combat styles).</summary>
        Bar profBar;
        Label profText;
        /// <summary>The banner card framing the work scene (and Farming's chore scene); null for Cartography's map,
        /// which sizes itself from its parent and wears the gold edge itself.</summary>
        VisualElement sceneCard;
        // Thieving: the Stature bar and tea, since getting caught costs Stature.
        readonly bool hasTheft;
        FoodBox teaBox; // only when there's no scene to hold the tea icon
        TeaBar tea; // the tea icon top right of the scene (opens the Tea window)
        SurgeStrip surge; // Divination only: the four energies and "Follow the surge", under the scene
        OmenBoard omens; // Divination only: the Omens group over the wisps
        BaitSlot bait; // Hunter only: the hunted beast's name and bait switch on the scene
        List<WellSlot> wells; // Arcana's stores serving this skill: icons top left of the scene (Wells.cs)
        FarmField farmField; // Farming only: the plots
        PenField penField; // Husbandry only: the pens
        ShrineBar shrine; // Devotion only: patron and gods
        CenserBar censer; // Devotion only: the censer icon on the scene (opens its window)
        AltarBar altar; // Devotion only: the Rite and the animals to dedicate
        Carousel nodeScroll;
        /// <summary>Cartography with its map art: the map is the whole panel (no node list; MapScene), its non-survey
        /// nodes (the Map table, and a quest node while its quest is on) open in a popup from the header's MAP TABLE button.</summary>
        readonly bool mapFirst;
        VisualElement mapTableBody, headerMain;
        Button mapTableBtn;
        /// <summary>The node list with the "unfold all" / "fold all" buttons in a strip on its right.</summary>
        VisualElement nodeArea;
        /// <summary>The header row: name and XP, then the About and Proficiency icon buttons (their folds stay hidden).</summary>
        VisualElement header;
        /// <summary>Icon buttons at the end of the bars: About, the career ranks (skills with ranks) and the proficiency unlocks.</summary>
        Button aboutBtn, rankBtn;
        VisualElement rankIcon;
        int rankIconRank = -1;
        long xpStamp, statsStamp;
        /// <summary>The header's skill badge (a framed portrait edged in the skill's colour, the level tag on top).</summary>
        VisualElement badge;
        /// <summary>The look shown: 0 plain (setting off), else a <see cref="LevelTier"/>; -1 before the first Refresh.</summary>
        int shownTier = -1;
        /// <summary>The scene behind the node list (null when the skill has none) and whether it shows (<see cref="PageBackdrops"/>).</summary>
        VisualElement backdrop;
        /// <summary>Portrait's simple tall scene (Art/BackdropsPortrait), in place of the wide one (USS swaps them).</summary>
        VisualElement tallBackdrop;
        UnityEngine.Texture2D tallBlurTex;
        int backdropShown = -1;
        /// <summary>The panel is laid out for a phone (SetPortrait).</summary>
        bool portraitNow;
        /// <summary>The wide scene and its animations show: the backdrop is on and, on a phone, there's no tall scene
        /// in its place (".portrait .has-tall-backdrop" hides the wide one). Hidden layers aren't animated.</summary>
        bool WideShown { get { return backdropShown == 1 && !(portraitNow && tallBackdrop != null); } }
        /// <summary>The tall phone scene shows (portrait with tall art, backdrop on).</summary>
        bool TallShown { get { return backdropShown == 1 && portraitNow && tallBackdrop != null; } }
        /// <summary>The scene's ambient animations (twinkling ore, a passing cart), or null when it has none.</summary>
        BackdropFx backdropFx, tallFx;
        /// <summary>Sailing: the vessel you're working, moored or at sea, as layers over the backdrop (null otherwise).</summary>
        SailingBackdrop sailing;
        string sailedVessel, sailBlurShown;
        /// <summary>Farming: a living farm through the day, as layers over the backdrop (null otherwise).</summary>
        FarmBackdrop farm;
        /// <summary>Crafting: the workshop cat wandering its routine over the backdrop (null otherwise).</summary>
        CraftingCat craftCat;
        /// <summary>The hour's tint last given the cards' blurs (Sailing, Farming) and to how many (change-only).</summary>
        UnityEngine.Color blurTint = UnityEngine.Color.white;
        int blurTintCount = -1;
        /// <summary>Scenes that change cross-fade (null for other skills): two layers, the backdrop and a twin over it, each
        /// with its own blur behind every card; a change fills the hidden one and fades to it (FadeTo, StepFade).
        /// Fishing: the water under the spot you fish, its catch swimming in it (each layer has its own fish); Woodcutting:
        /// the place of the tree you chop; Foraging: the place of the plant you pick; Hunter: the beast's land (<see cref="NodeScenes"/>);
        /// any skill with one: the place of a quest step (<see cref="QuestScenes"/>); the skill's own scene comes back when you stop.
        /// Devotion: the temple dressed for your patron.</summary>
        VisualElement[] sceneLayers;
        UnderwaterFish[] swimmers;
        int sceneOn;
        float sceneFade = 1f; // 0..1 through the cross-fade; 1 = settled
        const float SceneFadeSeconds = 0.9f, BackdropOpacity = 0.2f; // as .node-backdrop / .node-blur in skills.uss
        /// <summary>A tree's, plant's or quest step's own place, and (living light only) the place of a Thieving job and Fishing's waters, show brighter
        /// (the owner's picks, as Sailing's 45%). A tree's or plant's takes only half the hour's tint, as it has a light of its own (a moon,
        /// a sunset); a water takes all of it (<see cref="PlaceTintShare"/>); a job's is always at night and takes none. Their cards' blurs
        /// stay at BackdropOpacity, so they read as well.</summary>
        const float PlaceOpacity = 0.45f, PlaceTint = 0.5f;
        /// <summary>Per scene layer: it shows such a place (or Foraging's living tent or Fishing's living open water, <see cref="BasePlace"/>).</summary>
        readonly bool[] scenePlace = new bool[2];
        bool BrightPlaces { get { return ArtScenes(skill.Id) != null || skill.Id == "thieving" || (skill.Id == "fishing" && livingShown == 1) || (sceneNode != null && sceneNode.QuestId != null); } }
        /// <summary>How much of the hour's tint a bright place takes: all of it under water, where the only light is the sky's.</summary>
        float PlaceTintShare { get { return skill.Id == "fishing" ? 1f : PlaceTint; } }
        UnityEngine.Texture2D backdropTex, blurTex;
        NodeDef sceneNode;
        /// <summary>The page cross-fades to the places of its nodes, or some of them (set by BuildNodeArea).</summary>
        bool fadesToNodes;
        /// <summary>The box of the still scene's own animations (Mining's cart and twinkles) on a page that fades to its nodes'
        /// places: they go with the still, so it hides in living light and while its layer holds a node's place. Null otherwise.</summary>
        VisualElement stillFx;
        /// <summary>The first scene layer holds a node's place, not the skill's own scene.</summary>
        bool nodeOnFirst;
        bool StillFxOn { get { return stillFx == null || (livingShown != 1 && !nodeOnFirst); } }
        /// <summary>Devotion: the patron whose temple shows (Devotion.BackdropId); swapped when you choose another.</summary>
        string backdropPatron;
        /// <summary>Devotion: the patron's statue lit up (Art/BackdropGlow), one over each scene layer, breathing in and
        /// out (PulseStatue); hidden for the bare temple. Null for other skills.</summary>
        VisualElement[] statueGlows;
        float statueGlowShown = -1;
        /// <summary>Inscription: its windows at the time of day (Art/BackdropLight, only the changing pixels): two
        /// layers over the backdrop, the look the hour is in and the next fading in (<see cref="LightWindows"/>). Null otherwise.</summary>
        WindowLight windowLight;
        VisualElement[] windowLayers;
        const float StatueGlowPeriod = 3.2f;
        /// <summary>The blurred scene behind each card and group header (".node-blur"), kept lined up with the backdrop
        /// every frame so the cards look like frosted glass over it (UI Toolkit can't blur what's behind an element).
        /// Twin: Fishing's second water layer's blur (null for other skills).</summary>
        sealed class Blur { public VisualElement El, Twin, Tall, Host; public float L = float.NaN, T, W, H; }
        readonly List<Blur> blurs = new List<Blur>();
        VisualElement questHead;
        static readonly string[] TierClasses = { null, "tier-iron", "tier-bronze", "tier-gold" };
        readonly System.Action<ActionCompletedInfo> onCompleted;

        public SkillPanel(Game game, SkillDef skill, Toasts toasts) : base("panel", "skill-panel")
        {
            this.game = game;
            this.skill = skill;
            this.toasts = toasts;
            bool style = Talents.HasTree(skill.Id); // a combat style, or Hitpoints (Survival tree)
            foreach (var n in skill.Nodes) if (n.Theft != null) hasTheft = true;
            mapFirst = skill.Nodes.Count > 0 && skill.Nodes[0].Survey != null && MapScene.HasArt;
            if (mapFirst) Root.AddToClassList("map-first");
            // Construction is still being built: say so at the top (owner's ask, DECISIONS 2026-12-17).
            if (skill.Id == Home.SkillId)
            {
                var wip = Banner.DimCard("wip-note");
                wip.Add(Banner.Tag("WORK IN PROGRESS", "wip-tag"));
                wip.Add(Ui.Text("Construction and the Home are new and still changing. Pieces, rooms and numbers may move.", "dim", "small"));
                Root.Add(wip);
                // Not learned until the Abandoned Shack is explored (Shack.cs): say where it is.
                shackLock = Banner.DimCard("skill-shack-lock");
                var top = Ui.Div("row", "skill-shack-top");
                top.Add(Banner.Tag("NOT LEARNED", "skill-shack-tag"));
                top.Add(Ui.Text("Find a place of your own to build in first.", "skill-shack-head"));
                shackLock.Add(top);
                shackLock.Add(Ui.Text("An empty shack waits in the fields north-west of camp. Reach Cartography " + ContentDb.ShackLevel
                    + ", chart the land there and explore the Abandoned Shack: it becomes your home, and you learn Construction.", "dim", "small", "skill-shack-text"));
                shackLock.Add(Banner.Ribbon(Ui.Btn("Open Cartography", () => { if (Open != null) Open(Cartography.SkillId); }, "btn-primary"), "skill-shack-ribbon"));
                Root.Add(shackLock);
            }
            BuildHeader(style);
            BuildScene();
            BuildNodeList(style);
            BuildNodeArea();

            onCompleted = info =>
            {
                if (game.IsSimulating || info.SkillId != skill.Id || Root.panel == null) return;
                // A worker's Stature is hidden: their loss isn't shown, and only your own knockout gets a toast.
                int lost = info.Member == 0 ? info.Damage : 0;
                foreach (var c in cards) if (c.Node.Id == info.NodeId) { if (info.Failed) c.Caught(lost); else c.Hit(); }
                if (omens != null) omens.Hit(info.NodeId);
                if (info.KnockedOut && info.Member == 0) toasts.Show("Knocked out! Back on your feet in " + (int)GameRules.KnockoutStunSeconds + "s. Brew tea to keep your Stature up.", "toast-danger");
            };
            game.ActionCompleted += onCompleted;
        }

        /// <summary>The header: badge, xp and proficiency bars and lines, the About window, and the About, Ranks and Proficiency icon buttons.</summary>
        void BuildHeader(bool style)
        {
            var color = Theme.Skill(skill.Id);

            // Header: the badge (level on top, name below), then the xp line, the xp and proficiency bars with the About,
            // Ranks and Proficiency icon buttons at their end, and the proficiency line.
            header = Ui.Div("panel-header", "skill-header");
            var main = headerMain = Ui.Div("row", "skill-header-main", "min-body");
            header.Add(main);
            // Minimized (the button at the top right, saved per skill): only the name, level and xp bar stay.
            var mini = Ui.Div("row", "skill-header-mini");
            mini.Add(Banner.Tag(skill.Name.ToUpperInvariant(), "skill-header-mini-name"));
            miniLevelText = Ui.Text("", "skill-header-mini-level");
            mini.Add(miniLevelText);
            miniXpBar = new Bar("bar-xp", "skill-header-mini-bar").Ease();
            miniXpBar.SetColor(color);
            mini.Add(miniXpBar);
            header.Add(mini);
            // The badge: the skill's art in a square frame edged in the skill's colour, its level on a gold tag on top and
            // its name on one across the bottom (the tier shows in the ranks window, not here).
            badge = Banner.Portrait(Art.Sprite(Art.Skill(skill.Id), 0, skill.Name), "", out levelText, "skill-badge");
            badge.style.borderTopColor = color;
            badge.style.borderRightColor = color;
            badge.style.borderBottomColor = color;
            badge.style.borderLeftColor = color;
            badge.Insert(0, Glow("tier-glow-ring"));
            badge.Insert(2, Corners("tier-corners-badge")); // over the art, under the LV and name tags
            var nameRow = Ui.Div("framed-portrait-tag-row", "skill-badge-name-row");
            nameRow.pickingMode = PickingMode.Ignore;
            nameRow.Add(Banner.Tag(skill.Name.ToUpperInvariant(), "skill-badge-name"));
            badge.Add(nameRow);
            main.Add(HoverCard.Attach(badge, WikiKind.Skill, skill.Id));
            var col = Ui.Div("header-col");
            // The xp line: "412 / 1,358 XP · 946 to LV 13" (numbers in gold), then the dim "Next level in" estimate.
            var xpRow = Ui.Div("row", "skill-xp-row");
            xpRow.Add(Art.Sprite(Art.Load("Ui", "icon_xp"), 0, "XP", "skill-xp-icon"));
            xpText = Ui.Text("", "skill-xp-nums");
            xpRow.Add(xpText);
            xpRow.Add(Ui.Text("XP", "skill-xp-word"));
            xpRow.Add(Ui.Text("·", "skill-xp-sep"));
            xpToText = Ui.Text("", "skill-xp-to");
            var left = Ui.Div("row", "skill-xp-left"); // "946 to LV 13" wraps in one piece on a phone
            left.Add(xpToText);
            xpNextText = Ui.Text("", "skill-xp-next");
            left.Add(xpNextText);
            xpRow.Add(left);
            etaText = Ui.Text("", "skill-xp-eta", "hidden");
            HoverCard.Hint(etaText, "At your XP rate over the last " + (int)(XpRate.Window / 60) + " minutes");
            xpRow.Add(etaText);
            col.Add(xpRow);
            // Two bars stacked (xp in the skill's colour, proficiency in blue), the icon buttons after them.
            var barsRow = Ui.Div("row", "skill-bars-row");
            var bars = Ui.Div("skill-bars");
            xpBar = new Bar("bar-xp").Ease();
            xpBar.SetColor(color);
            bars.Add(xpBar);
            bool hasProf = skill.Nodes.Count > 0;
            // A combat style with abilities: its proficiency (from landing hits) in the same blue bar.
            styleProf = style && game.Content.AbilitiesFor(skill.Id).Count > 0;
            if (hasProf || styleProf)
            {
                profBar = new Bar("bar-skill-prof").Ease();
                bars.Add(profBar);
            }
            barsRow.Add(bars);
            col.Add(barsRow);
            if (hasProf)
            {
                // "Mining proficiency 32%".
                var profRow = Ui.Div("row", "skill-prof-row");
                profRow.Add(Art.Sprite(Art.Load("Ui", "icon_proficiency"), 0, "Proficiency", "skill-prof-icon"));
                profText = Ui.Text("", "skill-prof-text");
                profRow.Add(profText);
                HoverCard.Hint(profRow, "Proficiency earned on your " + skill.Name + " nodes, each counting up to its share (100% = about " + GameRules.SkillProficiencyHours + " hours of work, spread over every node). Reaching a step unlocks a bonus for the whole skill.");
                col.Add(profRow);
            }
            if (styleProf)
            {
                // "Melee proficiency 34 · from landing melee hits · next ability at 45: Riposte".
                var profRow = Ui.Div("row", "skill-prof-row");
                profRow.Add(Art.Sprite(Art.Load("Ui", "icon_proficiency"), 0, "Proficiency", "skill-prof-icon"));
                profText = Ui.Text("", "skill-prof-text");
                profRow.Add(profText);
                profNote = Ui.Text("", "skill-prof-note");
                profRow.Add(profNote);
                HoverCard.Hint(profRow, "Every " + skill.Name + " hit you land raises it. It unlocks abilities for your rotation and more rotation slots.");
                col.Add(profRow);
            }
            main.Add(col);
            // Master: a faint wide light behind the badge, a short glow around the bar.
            Halo(badge, "tier-halo-badge", 40, false);
            Halo(xpBar, "tier-halo-bar", 16, true);
            Root.Add(header);

            // Skills with a career (Sailing): the ranks and the Claim button for the next one.
            ranks = new RankBar(game, skill, toasts, MakeRankItem);
            if (ranks.Available) { ranks.Root.AddToClassList("min-body"); header.Add(ranks.Root); }
            header.Add(HeaderFoldButton(header, "min.skill.header/" + skill.Id));
            aboutWindow = new SkillAbout(game, skill);

            // At the end of the bars: About, Ranks and Proficiency as square icon boxes.
            var icons = Ui.Div("skill-header-icons");
            if (mapFirst)
            {
                // Cartography: MAP TABLE (treasure map art) opens the Map table's cards in a popup.
                Button tBtn = null;
                tBtn = mapTableBtn = Ui.Btn("", () => Lend(tBtn, "Map table", mapTableBody, Art.Item("treasure_map"), null, "map-table-popup"), "header-map-table-btn");
                tBtn.Add(Art.Sprite(Art.Item("treasure_map"), 0, "Map table", "header-map-table-icon"));
                tBtn.Add(Ui.Text("MAP TABLE", "header-map-table-text"));
                HoverCard.Hint(tBtn, "Map table: draw treasure maps, scouting reports and sea charts");
                icons.Add(tBtn);
            }
            Button aBtn = null;
            aBtn = aboutBtn = Ui.Btn("", () => aboutWindow.Open(aBtn), "btn-ghost", "header-icon-btn");
            aboutBtn.Add(Art.Sprite(Art.Load("Ui", "icon_about"), 0, "About", "header-icon"));
            HoverCard.Hint(aboutBtn, "About " + skill.Name);
            icons.Add(aboutBtn);
            if (ranks.Available)
            {
                rankBtn = Ui.Btn("", () => OpenRanks(rankBtn), "btn-ghost", "header-icon-btn", "header-rank-btn");
                // A claim is ready: the box glows gold and wears a "!" (USS, ".ready").
                var glow = Ui.Div("header-ready-glow");
                glow.pickingMode = PickingMode.Ignore;
                rankBtn.Add(glow);
                rankIcon = Art.Sprite(ranks.Icon(skill.Ranks[0]), 0, "Ranks", "header-icon", "header-rank-icon");
                rankBtn.Add(rankIcon);
                rankBtn.Add(Ui.Text("!", "header-ready-mark"));
                HoverCard.Hint(rankBtn, skill.Name + " ranks: your rank and what the next one takes");
                icons.Add(rankBtn);
            }
            if (styleProf)
            {
                Button sBtn = null;
                sBtn = Ui.Btn("", () => StyleProficiencyWindow.Open(sBtn, game, skill), "btn-ghost", "header-icon-btn", "header-skill-prof-btn");
                sBtn.Add(Art.Sprite(Art.Load("Ui", "icon_proficiency"), 0, "Proficiency", "header-icon", "header-prof-icon"));
                HoverCard.Hint(sBtn, skill.Name + " proficiency: what each level unlocks");
                icons.Add(sBtn);
            }
            if (hasProf)
            {
                Button pBtn = null;
                pBtn = Ui.Btn("", () => SkillProficiencyWindow.Open(pBtn, game, skill), "btn-ghost", "header-icon-btn", "header-skill-prof-btn");
                pBtn.Add(Art.Sprite(Art.Load("Ui", "icon_proficiency"), 0, "Proficiency", "header-icon", "header-prof-icon"));
                HoverCard.Hint(pBtn, skill.Name + " proficiency: its unlocks and your nodes");
                icons.Add(pBtn);
            }
            barsRow.Add(icons);
        }

        /// <summary>The animated strip (farm, world map or work scene), the foreman and, for theft skills, the tea box.</summary>
        void BuildScene()
        {
            if (skill.HasPlots)
            {
                var farm = new FarmScene(game, skill);
                sceneShown = farm.Available;
                sceneCard = Banner.Card("scene-card");
                if (sceneShown) sceneCard.Add(farm.Root);
                scene = farm;
                var pick = new WorkScene(game, skill);
                if (pick.Available) { pickScene = pick; sceneCard.Add(pick.Root); }
                if (sceneShown || pickScene != null) Root.Add(sceneCard);
            }
            else if (skill.HasPens)
            {
                penScene = new PenScene(game, skill);
                sceneShown = penScene.Available;
                sceneCard = Banner.Card("scene-card");
                if (sceneShown) sceneCard.Add(penScene.Root);
                scene = penScene;
                var pick = new WorkScene(game, skill);
                if (pick.Available) { pickScene = pick; sceneCard.Add(pick.Root); }
                if (sceneShown || pickScene != null) Root.Add(sceneCard);
            }
            else if (skill.Nodes.Count > 0 && skill.Nodes[0].Survey != null && MapScene.HasArt)
            {
                // Cartography: the world map in place of the work scene and the node list; its progress chips go in the header.
                var map = new MapScene(game, skill, toasts);
                sceneShown = true;
                Root.Add(map.Root);
                headerMain.Add(map.Progress);
                scene = map;
            }
            else
            {
                var work = new WorkScene(game, skill);
                sceneShown = work.Available;
                if (sceneShown)
                {
                    sceneCard = Banner.Card("scene-card");
                    sceneCard.Add(work.Root);
                    Root.Add(sceneCard);
                }
                scene = work;
            }
            if (sceneShown)
            {
                var box = sceneCard ?? scene.Root;
                AddCorners(box);
                Halo(box, "tier-halo-scene", 16, true);
                // Overtime: a small worker button in the scene's corner (shown once a worker is hired, or a temp worker can be booked).
                var ot = new OvertimeWindow(game, skill, toasts);
                if (ot.Available) { overtime = ot; box.Add(ot.Root); }
                wells = WellSlot.For(game, skill);
                if (wells.Count > 0)
                {
                    var wellRow = Ui.Div("well-slots"); // top left of the scene, side by side (skills.uss)
                    wellRow.pickingMode = PickingMode.Ignore; // clicks between the icons reach the scene
                    foreach (var w in wells) wellRow.Add(w.Root);
                    box.Add(wellRow);
                }
            }
            // Master: the glows breathe (opacity eases between two levels; skills.uss).
            Root.schedule.Execute(() => { if (shownTier == LevelTier.Master) Root.ToggleInClassList("tier-glow-dim"); }).Every(1600);
            // Gathering skills: where the foreman works while you're elsewhere (shown once hired in the Shop).
            foreman = new ForemanBar(game, skill, toasts);
            if (foreman.Available) Root.Add(foreman.Root);

            if (hasTheft)
            {
                // Tea: an icon top right of the scene, like the censer and the compost bin (a card above the list if there's no scene).
                if (sceneCard != null) { tea = new TeaBar(game); sceneCard.Add(tea.Root); }
                else { teaBox = new FoodBox(game, true); Root.Add(teaBox.Root); }
            }
            if (skill.Id == Bait.SkillId && sceneCard != null) bait = new BaitSlot(game, sceneCard);
            if (skill.Id == Omens.SkillId) Root.Add((surge = new SurgeStrip(game, ShowWisps)).Root);
        }

        /// <summary>The scrolling node list: the farm field or shrine, quest nodes, node cards under their group headers, and a combat style's skill tree.</summary>
        void BuildNodeList(bool style)
        {
            var scroll = nodeScroll = new Carousel("panel-scroll");
            // Farming: the field of plots above the crops (choose a seed per plot, harvest, unlock more).
            if (skill.HasPlots)
            {
                farmField = new FarmField(game, skill, toasts);
                scroll.Add(farmField.Root);
                // The compost bin: an icon top right of the farm scene, like the censer (in the field if there's no scene).
                if (sceneCard != null && sceneCard.parent != null) sceneCard.Add(farmField.Compost.Root);
            }
            // Husbandry: the pens above the barn chores (place animals, care for them; harvested every 10 minutes).
            if (skill.HasPens)
            {
                penField = new PenField(game, skill, toasts);
                scroll.Add(penField.Root);
                if (penScene != null) penScene.Field = penField; // the scene shows the pen whose tab is open
            }
            // Devotion: your patron and the gods above the pyres (the Altar goes under them, below).
            if (skill.Id == Devotion.SkillId)
            {
                shrine = new ShrineBar(game, toasts);
                scroll.Add(shrine.Root);
                // The censer: an icon top right of the work scene that opens its window (in the list if there's no scene).
                censer = new CenserBar(game, toasts);
                if (sceneCard != null) sceneCard.Add(censer.Root);
                else scroll.Add(censer.Root);
            }
            // Divination: the omens over the wisps.
            if (skill.Id == Omens.SkillId)
            {
                omens = new OmenBoard(game, n => ClickNode(n, null), n => toasts.Enqueue(game, QueueEntry.DefaultFor(n)));
                scroll.Add(omens.Root);
            }
            // Quest nodes: a gold "Quest" section at the top, each card shown only while its quest is on that step.
            if (skill.QuestNodes.Count > 0)
            {
                questSection = Ui.Div("node-group", "open", "quest-nodes");
                var qhead = questHead = Banner.DimCard("row", "node-group-head");
                qhead.Add(Art.Sprite(Art.Skill(SkillIds.Questing), 0, "Quest", "icon-small"));
                qhead.Add(Ui.Text("Quest", "node-group-title"));
                qhead.Add(Ui.Text("open Quests for the story", "node-group-info"));
                questSection.Add(qhead);
                var qgrid = FillGrid(Ui.Div("card-grid", "node-group-grid"));
                questSection.Add(qgrid);
                foreach (var n in skill.QuestNodes)
                {
                    var card = new NodeCard(this, n);
                    cards.Add(card);
                    questCards.Add(card);
                    qgrid.Add(card.Root);
                }
                scroll.Add(questSection);
            }
            // Cartography: the popup's body (kept in a hidden holder while shut, so Lend can put it back).
            VisualElement tableGrid = null;
            if (mapFirst)
            {
                var holder = Ui.Div("hidden");
                mapTableBody = Ui.Div("map-table-body");
                holder.Add(mapTableBody);
                Root.Add(holder);
                if (questSection != null) { questSection.RemoveFromHierarchy(); mapTableBody.Add(questSection); }
                tableGrid = FillGrid(Ui.Div("card-grid", "map-table-grid"));
                mapTableBody.Add(tableGrid);
            }
            // Every node has a Group (smithing: the metal) and goes under a header per group that folds (a node without one
            // would share a plain grid).
            VisualElement grid = null;
            // Headers in the order their first node appears; inside a header, the list's order (stable sort).
            var shown = new List<NodeDef>(skill.Nodes);
            var groupRank = new Dictionary<string, int>();
            foreach (var n in shown) if (n.Group != null && !groupRank.ContainsKey(n.Group)) groupRank[n.Group] = groupRank.Count;
            var listIndex = new Dictionary<NodeDef, int>();
            for (int i = 0; i < shown.Count; i++) listIndex[shown[i]] = i;
            shown.Sort((a, b) =>
            {
                int ga = a.Group == null ? -1 : groupRank[a.Group], gb = b.Group == null ? -1 : groupRank[b.Group];
                return ga != gb ? ga.CompareTo(gb) : listIndex[a].CompareTo(listIndex[b]);
            });
            foreach (var n in shown)
            {
                // Farming's vegetables are planted from the field's beds (FarmField), not listed as cards.
                if (n.Plot && n.PlotTier == 0) continue;
                // Husbandry's animals live in the pens (PenField), not as cards.
                if (n.Animal || n.Omen != null) continue; // Divination's omens have their own cards (OmenBoard)
                // Cartography: surveys are worked from the map; everything else goes in the Map table popup.
                if (mapFirst && (n.Survey != null || n.Edge != EdgeSite.None)) continue; // (the ice wall too: its rim on the map)
                var card = new NodeCard(this, n);
                cards.Add(card);
                if (mapFirst) { tableGrid.Add(card.Root); continue; }
                if (n.Group == null)
                {
                    if (grid == null) { grid = FillGrid(Ui.Div("card-grid")); scroll.Add(grid); }
                    grid.Add(card.Root);
                    continue;
                }
                NodeGroup g = null;
                foreach (var x in groups) if (x.Name == n.Group) g = x;
                if (g == null) { g = new NodeGroup(this, n); groups.Add(g); scroll.Add(g.Root); }
                g.Add(card);
            }
            // Devotion: the Altar under the pyres (it opens later, at Devotion level 20).
            if (skill.Id == Devotion.SkillId)
            {
                altar = new AltarBar(game, toasts);
                scroll.Add(altar.Root);
            }
            if (style)
            {
                // Combat styles have no nodes: their page is one card with Abilities / Skill tree tabs. Hitpoints: only
                // its Survival tree (Vitals open from the tree's head), in the same place.
                stylePage = new StylePage(game, skill, () => nodeScroll.CancelPress());
                scroll.Add(stylePage.Root);
                game.EquipmentChanged += TreeChanged;
                game.TalentsChanged += TreeChanged; // points spent or reset elsewhere (the Combat style popup)
            }
        }

        /// <summary>UI tour: the node group being worked (else the first group), or null for a plain list.</summary>
        NodeGroup TourGroup()
        {
            var sa = game.CurrentAction as SkillAction;
            foreach (var g in groups) if (sa != null && g.Has(sa.Node)) return g;
            return groups.Count > 0 ? groups[0] : null;
        }

        /// <summary>UI tour, when its nodes stop begins: unfold that group (not saved: the player's folds stay as they were).</summary>
        public void TourOpenNodes()
        {
            var g = TourGroup();
            if (g != null) g.SetOpen(true, false);
        }

        /// <summary>UI tour, each frame of a nodes stop: keep the group at the top of the list; its cards.</summary>
        public List<VisualElement> TourCards()
        {
            var g = TourGroup();
            var list = new List<VisualElement>();
            foreach (var c in cards) if (g == null || g.Has(c.Node)) list.Add(c.Root);
            if (nodeScroll != null && list.Count > 0) nodeScroll.ScrollToChild(g != null ? g.Root : list[0]);
            return list;
        }

        /// <summary>The node area: the list with the skill's themed backdrop (and blurs) behind it, and the fold strip.</summary>
        void BuildNodeArea()
        {
            var scroll = nodeScroll;
            nodeArea = Ui.Div("row", "node-area");
            // A themed skill (Art/Backdrops/<skill id>, Tools/ArtGen backdrops.py) shows a scene fixed behind the whole
            // node area (as wide as the work scene above), and its cards go see-through (".themed" in skills.uss).
            // Settings.SkillBackdrops off, or a Background cosmetic worn (PageBackdrops): a plain panel (RefreshBackdrop).
            backdropPatron = game.State.Patron;
            backdropTex = Art.Load("Backdrops", BackdropId()) ?? Art.Load("Backdrops", skill.Id);
            // Fishing: empty water while you aren't fishing (Art/Underwater/empty); the spot's own water fades in when you start.
            var idleWater = skill.Id == "fishing" ? Art.Load("Underwater", UnderwaterFish.IdleWater) : null;
            if (idleWater != null) backdropTex = idleWater;
            if (backdropTex != null)
            {
                backdrop = Ui.Div("node-backdrop");
                backdrop.pickingMode = PickingMode.Ignore;
                backdrop.style.backgroundImage = new StyleBackground(backdropTex);
                fadesToNodes = NodeScenes(skill.Id) || LivingNodeScenes(skill.Id) || QuestScenes(skill);
                if (fadesToNodes)
                {
                    stillFx = Ui.Div("node-backdrop-glow"); // fills the backdrop
                    stillFx.pickingMode = PickingMode.Ignore;
                    backdrop.Add(stillFx);
                }
                backdropFx = BackdropFx.For(stillFx ?? backdrop, skill.Id);
                if (skill.Id == "sailing")
                {
                    sailing = new SailingBackdrop(backdrop);
                    nodeArea.AddToClassList("bright-backdrop"); // the owner wants the sea brighter too
                }
                if (skill.Id == "farming")
                {
                    farm = new FarmBackdrop(backdrop);
                    nodeArea.AddToClassList("farm-backdrop"); // the owner wants the farm a little brighter than other scenes
                }
                windowLight = WindowLight.Load("BackdropLight", skill.Id);
                if (windowLight != null)
                {
                    windowLayers = new VisualElement[2];
                    for (int i = 0; i < 2; i++)
                    {
                        windowLayers[i] = Ui.Div("node-backdrop-glow");
                        windowLayers[i].pickingMode = PickingMode.Ignore;
                        backdrop.Insert(i, windowLayers[i]); // under BackdropFx's flying books
                    }
                }
                nodeArea.Add(backdrop);
                if (skill.Id == "crafting") // on its own layer, over the window light and the living loop (added between)
                {
                    craftCat = new CraftingCat();
                    nodeArea.Add(craftCat.Layer);
                }
                if (fadesToNodes || skill.Id == Devotion.SkillId)
                {
                    var twin = Ui.Div("node-backdrop");
                    twin.pickingMode = PickingMode.Ignore;
                    twin.style.opacity = 0f;
                    nodeArea.Add(twin);
                    sceneLayers = new[] { backdrop, twin };
                }
                if (skill.Id == Devotion.SkillId)
                {
                    statueGlows = new VisualElement[2];
                    for (int i = 0; i < 2; i++)
                    {
                        statueGlows[i] = Ui.Div("node-backdrop-glow");
                        statueGlows[i].pickingMode = PickingMode.Ignore;
                        sceneLayers[i].Add(statueGlows[i]);
                    }
                    SetStatueGlow(sceneOn, BackdropId());
                }
                if (NodeScenes(skill.Id))
                {
                    // Day and night: light from above (the water's surface, the canopy) over each layer, under its fish (LightWater).
                    waterLights = new VisualElement[2];
                    for (int i = 0; i < 2; i++)
                    {
                        waterLights[i] = Ui.Div("water-light");
                        waterLights[i].pickingMode = PickingMode.Ignore;
                        waterLights[i].style.backgroundImage = new StyleBackground(DayNight.TopFade());
                        sceneLayers[i].Insert(0, waterLights[i]);
                    }
                    if (skill.Id == "fishing") swimmers = new[] { new UnderwaterFish(sceneLayers[0]), new UnderwaterFish(sceneLayers[1]) };
                }
                // Portrait: the wide scene would crop to a narrow zoomed sliver, so a simple tall one shows instead
                // (".portrait" in skills.uss hides the wide layers and shows these). No tall art: the wide one stays.
                var tallTex = Art.Load("BackdropsPortrait", skill.Id);
                tallBlurTex = tallTex != null ? Art.Load("BackdropPortraitBlur", skill.Id) : null;
                if (tallTex != null && tallBlurTex != null)
                {
                    tallBlurTex.filterMode = UnityEngine.FilterMode.Bilinear; // a soft blur, not pixel art
                    tallBackdrop = Ui.Div("node-backdrop-tall");
                    tallBackdrop.pickingMode = PickingMode.Ignore;
                    tallBackdrop.style.backgroundImage = new StyleBackground(tallTex);
                    tallFx = BackdropFx.For(tallBackdrop, skill.Id + "_portrait"); // the combat styles' tall loops
                    nodeArea.Add(tallBackdrop);
                    nodeArea.AddToClassList("has-tall-backdrop");
                }
                blurTex = Art.Load("BackdropBlur", BackdropId()) ?? Art.Load("BackdropBlur", skill.Id);
                var idleBlur = idleWater != null ? Art.Load("UnderwaterBlur", UnderwaterFish.IdleWater) : null;
                if (idleBlur != null) blurTex = idleBlur;
                if (blurTex != null)
                {
                    blurTex.filterMode = UnityEngine.FilterMode.Bilinear; // a soft blur, not pixel art
                    foreach (var c in cards) AddBlur(c.Root, blurTex);
                    foreach (var g in groups) AddBlur(g.Head, blurTex);
                    if (questHead != null) AddBlur(questHead, blurTex);
                    if (omens != null) { AddBlur(omens.Head, blurTex); foreach (var o in omens.CardRoots) AddBlur(o, blurTex); }
                    if (farmField != null) AddBlur(farmField.Head, blurTex);
                    if (penField != null) AddBlur(penField.Head, blurTex);
                }
                livingCanBuild = true; // Settings.LivingBackdrops: the whole-scene loop, built once first on (SkillPanel.Living.cs)
                livingTallArt = tallTex;
            }
            BuildBubbles(); // Fishing: tap the water for bubbles (SkillPanel.Bubbles.cs)
            nodeArea.Add(scroll);
            // Groups have their own fold buttons in their headers; a plain list keeps the strip on the right.
            if (groups.Count == 0 && cards.Count > 0) nodeArea.Add(FoldAllStrip());
            if (backdrop != null && !mapFirst) header.Add(eyeBtn = EyeButton()); // the map has no list to hide
            Root.Add(nodeArea);
        }

        /// <summary>Landscape: the grid's cards share its width inside its side padding (as many columns as fit at the
        /// cards' USS width), so full rows reach both edges and short rows sit centred. Portrait leaves them to USS (one
        /// full-width column).</summary>
        static VisualElement FillGrid(VisualElement grid)
        {
            grid.RegisterCallback<GeometryChangedEvent>(e => FitCards(grid));
            return grid;
        }

        const float CardWidth = 212, CardGap = 10; // .node-card: width and its left + right margins

        static void FitCards(VisualElement grid)
        {
            float w = grid.contentRect.width; // inside the grid's side padding
            if (float.IsNaN(w) || w <= 0) return;
            bool portrait = false;
            for (var p = grid.parent; p != null; p = p.parent) if (p.ClassListContains("portrait")) { portrait = true; break; }
            int cols = Math.Max(1, (int)((w + 0.5f) / (CardWidth + CardGap)));
            float cw = (float)Math.Floor(w / cols - CardGap);
            foreach (var c in grid.Children())
            {
                if (portrait) c.style.width = StyleKeyword.Null;
                else c.style.width = cw;
            }
        }

        /// <summary>Two buttons right of the node list: unfold every group and card, or fold them all (saved like a
        /// click on each).</summary>
        VisualElement FoldAllStrip()
        {
            var strip = Ui.Div("fold-all-strip");
            var first = FoldAllButton(false, "chevron_down", "Unfold all");
            first.AddToClassList("fold-all-btn-first"); // USS has no :first-child
            strip.Add(first);
            strip.Add(FoldAllButton(true, "chevron_up", "Fold all"));
            return strip;
        }

        Button FoldAllButton(bool folded, string chevron, string hint)
        {
            var btn = Ui.Btn("", () =>
            {
                foreach (var g in groups) g.SetOpen(!folded, false);
                foreach (var c in cards) c.SetFolded(folded, false);
                Settings.SaveFolds(); // once, not per card
                UiSound.Fold(!folded);
            }, "btn-ghost", "fold-all-btn", "square-fold-btn");
            // Two chevrons stacked: "all" rather than one card's fold.
            btn.Add(Art.Sprite(Art.Load("Ui", chevron), 0, hint, "fold-all-icon"));
            btn.Add(Art.Sprite(Art.Load("Ui", chevron), 0, hint, "fold-all-icon"));
            HoverCard.Hint(btn, hint);
            return btn;
        }

        /// <summary>A group's own "unfold all" / "fold all" pair, at the right of its header: unfolding opens the
        /// group too. Clicks stop here so they don't also fold the group.</summary>
        static VisualElement GroupFoldButtons(Action<bool> fold)
        {
            var pair = Ui.Div("row", "group-fold-btns");
            foreach (var folded in new[] { false, true })
            {
                bool f = folded;
                string chevron = f ? "chevron_up" : "chevron_down", hint = f ? "Fold every card here" : "Unfold every card here";
                var btn = Ui.Btn("", () => { fold(f); UiSound.Fold(!f); }, "btn-ghost", "group-fold-btn", "square-fold-btn");
                btn.RegisterCallback<ClickEvent>(e => e.StopPropagation());
                btn.Add(Art.Sprite(Art.Load("Ui", chevron), 0, hint, "group-fold-icon"));
                btn.Add(Art.Sprite(Art.Load("Ui", chevron), 0, hint, "group-fold-icon"));
                HoverCard.Hint(btn, hint);
                pair.Add(btn);
            }
            return pair;
        }

        /// <summary>Shows a fold's contents (live: the rank bar keeps refreshing it) in a popup, and puts them
        /// back in their fold when the popup closes.</summary>
        static void Lend(VisualElement from, string title, VisualElement body, UnityEngine.Texture2D icon = null, Label subtitle = null, string extraClass = null)
        {
            var home = body.parent;
            int index = home.IndexOf(body);
            var layer = extraClass == null ? Popup.Open(from, icon, title, subtitle, body, "fold-popup")
                : Popup.Open(from, icon, title, subtitle, body, "fold-popup", extraClass);
            layer.RegisterCallback<DetachFromPanelEvent>(e =>
            {
                // Next frame: not while the popup is still being taken off the panel.
                home.schedule.Execute(() => { if (body.parent != home) home.Insert(Math.Min(index, home.childCount), body); });
            });
        }

        /// <summary>Portrait: the foreman and tea box scroll with the nodes (above them), so on a phone the list keeps
        /// its room under the header and the scene. Landscape puts them back above the list.</summary>
        public override void SetPortrait(bool portrait)
        {
            portraitNow = portrait;
            scene.SetPortrait(portrait);
            if (pickScene != null) pickScene.SetPortrait(portrait);
            if (farmField != null) farmField.SetPortrait(portrait);
            if (penField != null) penField.SetPortrait(portrait);
            if (shrine != null) shrine.SetPortrait(portrait);
            var movable = new List<VisualElement>();
            if (foreman.Available) movable.Add(foreman.Root);
            if (teaBox != null) movable.Add(teaBox.Root);
            for (int i = 0; i < movable.Count; i++)
            {
                var el = movable[i];
                el.RemoveFromHierarchy(); // so the index below is taken without it
                if (portrait) { nodeScroll.Insert(i, el); continue; }
                // Landscape: foreman and tea sit above the list.
                Root.Insert(Root.IndexOf(nodeArea), el);
            }
        }

        /// <summary>Shows a proficiency milestone as a banner over the work scene; false when it can't (<see cref="WorkScene.ShowMilestone"/>).</summary>
        public bool ShowMilestone(string nodeId, int level)
        {
            var work = pickScene ?? scene as WorkScene;
            return work != null && work.ShowMilestone(nodeId, level);
        }

        public override void Unbind()
        {
            game.ActionCompleted -= onCompleted;
            if (stylePage != null) { game.EquipmentChanged -= TreeChanged; game.TalentsChanged -= TreeChanged; }
            if (stylePage != null) stylePage.Unbind();
            scene.Unbind();
            if (pickScene != null) pickScene.Unbind();
        }

        int treeLevel = -1;
        /// <summary>A combat style's Abilities card and proficiency line (null / false for other skills).</summary>
        StylePage stylePage;
        bool styleProf;
        Label profNote;
        long styleProfStamp;

        /// <summary>The style's proficiency bar and "Melee proficiency 34 · next ability at 45: Riposte".</summary>
        void RefreshStyleProficiency()
        {
            var st = game.State;
            double xp = Abilities.ProficiencyXp(st, skill.Id);
            int level = Abilities.Level(st, skill.Id);
            profBar.Set(XpTable.ProgressToNext(xp));
            if (!new Stamp().Add((long)level).Changed(ref styleProfStamp)) return;
            Ui.SetText(profText, skill.Name + " proficiency " + level);
            AbilityDef next = null;
            foreach (var a in game.Content.AbilitiesFor(skill.Id)) if (a.Proficiency > level && (next == null || a.Proficiency < next.Proficiency)) next = a;
            Ui.SetText(profNote, "from landing " + skill.Name.ToLowerInvariant() + " hits" + (next != null ? "  ·  next ability at " + next.Proficiency + ": " + next.Name : ""));
        }

        void RedrawTree() { treeDirty = false; if (stylePage != null) stylePage.RedrawTree(); }

        /// <summary>Gear or talents changed: the tree is redrawn on the next Refresh (only the shown panel refreshes), never
        /// from the event itself, so offline catch-up (a totem running out mid-fight) and hidden panels don't rebuild it.</summary>
        void TreeChanged() { treeDirty = true; }
        bool treeDirty;

        void AddBlur(VisualElement host, UnityEngine.Texture2D tex)
        {
            var el = Ui.Div("node-blur");
            el.pickingMode = PickingMode.Ignore;
            el.style.backgroundImage = new StyleBackground(tex);
            host.Insert(0, el);
            VisualElement twin = null;
            if (sceneLayers != null)
            {
                twin = Ui.Div("node-blur");
                twin.pickingMode = PickingMode.Ignore;
                twin.style.opacity = 0f;
                host.Insert(1, twin);
            }
            VisualElement tall = null;
            if (tallBlurTex != null)
            {
                tall = Ui.Div("node-blur-tall");
                tall.pickingMode = PickingMode.Ignore;
                tall.style.backgroundImage = new StyleBackground(tallBlurTex);
                host.Insert(twin != null ? 2 : 1, tall);
            }
            if (host.ClassListContains("node-group-head"))
            {
                // A dark veil over the header's blurred scene, so its title reads (.node-head-veil in skills.uss).
                var veil = Ui.Div("node-head-veil");
                veil.pickingMode = PickingMode.Ignore;
                host.Insert(1 + (twin != null ? 1 : 0) + (tall != null ? 1 : 0), veil);
            }
            blurs.Add(new Blur { El = el, Twin = twin, Tall = tall, Host = host });
            SizeLava(el); // Smithing: the scene as AlignLavaShaft last placed it (nothing until then)
            if (twin != null) SizeLava(twin);
        }

        /// <summary>Puts each blur exactly over the backdrop's rectangle, in its host's own coordinates (so scrolling and a
        /// hovered card's scale are followed); the host clips it to itself. Styles are only written when they change.</summary>
        void PlaceBlurs()
        {
            if (backdropShown != 1 || blurs.Count == 0) return;
            var bb = backdrop.worldBound;
            if (float.IsNaN(bb.width) || bb.width <= 0) return;
            var min = new UnityEngine.Vector2(bb.xMin, bb.yMin);
            var max = new UnityEngine.Vector2(bb.xMax, bb.yMax);
            foreach (var b in blurs)
            {
                if (b.Host.resolvedStyle.display == DisplayStyle.None) continue;
                UnityEngine.Vector2 a = b.Host.WorldToLocal(min), z = b.Host.WorldToLocal(max);
                float l = a.x - b.Host.resolvedStyle.borderLeftWidth, t = a.y - b.Host.resolvedStyle.borderTopWidth;
                float w = z.x - a.x, h = z.y - a.y;
                if (float.IsNaN(l) || float.IsNaN(t)) continue;
                if (Math.Abs(l - b.L) < 0.25f && Math.Abs(t - b.T) < 0.25f && Math.Abs(w - b.W) < 0.25f && Math.Abs(h - b.H) < 0.25f) continue;
                b.L = l; b.T = t; b.W = w; b.H = h;
                b.El.style.left = l; b.El.style.top = t; b.El.style.width = w; b.El.style.height = h;
                if (b.Twin != null) { b.Twin.style.left = l; b.Twin.style.top = t; b.Twin.style.width = w; b.Twin.style.height = h; }
                if (b.Tall != null) { b.Tall.style.left = l; b.Tall.style.top = t; b.Tall.style.width = w; b.Tall.style.height = h; } // same rectangle
            }
        }

        /// <summary>Skills whose nodes have their own scene behind the node list: Fishing (Art/Underwater, its fish
        /// swimming in it), Woodcutting (Art/TreeBackdrops, Tools/ArtGen living_trees.py), Foraging (Art/ForageBackdrops,
        /// living_forage.py), Hunter (Art/HuntBackdrops, one per land, hunt_backdrops.py) and Divination (Art/DivineBackdrops,
        /// one per energy and the hill where omens are read, divine_backdrops.py).</summary>
        static bool NodeScenes(string skillId) { return skillId == "fishing" || ArtScenes(skillId) != null; }

        /// <summary>Skills whose nodes have scenes only in living light (SkillPanel.LivingSpots): Thieving's jobs. With the
        /// setting off, they keep the skill's own backdrop.</summary>
        static bool LivingNodeScenes(string skillId) { return skillId == "thieving"; }

        /// <summary>A skill with a quest step that has a place of its own (Art/QuestBackdrops, Tools/ArtGen living_quests.py).</summary>
        static bool QuestScenes(SkillDef s)
        {
            foreach (var n in s.QuestNodes) if (NodeScene(n) != null) return true;
            return false;
        }

        /// <summary>The art folder of a node's drawn scene: a quest step's, or its skill's (<see cref="ArtScenes"/>).</summary>
        static string SceneFolder(NodeDef n) { return n.QuestId != null ? "QuestBackdrops" : ArtScenes(n.SkillId); }

        /// <summary>The art folder of a skill's drawn node scenes (the blurs are in "&lt;folder&gt;Blur" with "Backdrops"
        /// shortened to "Backdrop"), or null for Fishing's water and skills without node scenes.</summary>
        static string ArtScenes(string skillId)
        {
            if (skillId == "woodcutting") return "TreeBackdrops";
            if (skillId == "foraging") return "ForageBackdrops";
            if (skillId == Bait.SkillId) return "HuntBackdrops";
            if (skillId == Omens.SkillId) return "DivineBackdrops";
            return null;
        }

        /// <summary>The scene's file: the node's own, but Hunter's beasts share their land's (NodeDef.Group) and Divination's wisps
        /// their energy's place.</summary>
        static string SceneFile(NodeDef n)
        {
            if (n.QuestId != null) return n.Id;
            if (n.SkillId == Omens.SkillId) return WorkScene.WispLand(n);
            return n.SkillId == Bait.SkillId ? n.Group.ToLowerInvariant() : n.Id;
        }

        /// <summary>The node's place as a picture to stand it in front of (a wisp's card, an omen's).</summary>
        internal static VisualElement PlacePicture(NodeDef n, string cls)
        {
            var e = Ui.Div(cls);
            e.pickingMode = PickingMode.Ignore;
            var tex = NodeScene(n);
            if (tex != null) e.style.backgroundImage = new StyleBackground(tex);
            return e;
        }

        /// <summary>A node's own scene, or null when it has none (then the skill's own backdrop shows).</summary>
        static UnityEngine.Texture2D NodeScene(NodeDef n)
        {
            string dir = SceneFolder(n);
            if (dir == null && n.SkillId != "fishing") return null; // living light only (LivingNodeScenes)
            return dir != null ? Art.Load(dir, SceneFile(n)) : UnderwaterFish.Scene(n);
        }

        /// <summary>Its blurred copy for the frosted cards (bilinear: a soft blur, not pixel art).</summary>
        static UnityEngine.Texture2D NodeBlur(NodeDef n)
        {
            string dir = SceneFolder(n);
            if (dir == null && n.SkillId != "fishing") return null;
            if (dir == null) return UnderwaterFish.Blur(n);
            var t = Art.Load(dir.Replace("Backdrops", "BackdropBlur"), SceneFile(n));
            if (t != null) t.filterMode = UnityEngine.FilterMode.Bilinear;
            return t;
        }

        /// <summary>When the scene changes (you start fishing a spot or chopping a tree, move to another, or stop), fills
        /// the hidden layer with the new scene, blur and fish and cross-fades to it; swims the fish on both layers.</summary>
        void RefreshNodeScene()
        {
            var doing = game.CurrentAction as SkillAction;
            var n = doing != null && doing.Skill == skill ? doing.Node : null;
            if (n != null && NodeScene(n) == null && !HasSpotLoop(n)) n = null;
            if (n != sceneNode)
            {
                sceneNode = n;
                var nodeBlur = n != null ? NodeBlur(n) : null;
                var nodeTex = n != null ? NodeScene(n) : null;
                FadeTo(n == null ? backdropTex : nodeTex != null ? nodeTex : ClearTex, nodeBlur != null ? nodeBlur : blurTex); // not ??: Unity's null check
                ShowSpotLoop(sceneOn, n); // living light: the spot's water as a loop in place of the still
                if (swimmers != null) swimmers[sceneOn].SetNode(n);
            }
            float dt = UnityEngine.Time.unscaledDeltaTime;
            bool settled = StepFade(dt);
            if (swimmers != null)
            {
                if (settled) swimmers[1 - sceneOn].SetNode(null); // the old water's fish leave with it
                if (WideShown) // the fish swim in the wide water only
                {
                    swimmers[sceneOn].Tick(dt);
                    if (sceneFade < 1f) swimmers[1 - sceneOn].Tick(dt);
                }
            }
            if (bubbles != null) bubbles.Tick(dt);
            if (waterLights != null) LightWater(); // Thieving's and Mining's keep their own light
        }

        VisualElement[] waterLights;
        UnityEngine.Color waterTint = UnityEngine.Color.white, waterGlow = UnityEngine.Color.clear;
        int waterLitBlurs = -1, waterLitPlaces = -1;

        /// <summary>Day and night on a node scene (DayLight.Underwater: under the water, under the trees): both layers,
        /// their blurs and fish take the time of day's tint, with its light from above on top (a tree's or plant's own place: half of both). Restyled only when it changes (1/64 steps).</summary>
        void LightWater()
        {
            UnityEngine.Color tint, glow;
            DayLight.Underwater(out tint, out glow);
            tint = Step(tint);
            glow = Step(glow);
            TintLiving(tint);
            int places = (scenePlace[0] ? 1 : 0) + (scenePlace[1] ? 2 : 0);
            if (tint == waterTint && glow == waterGlow && blurs.Count == waterLitBlurs && places == waterLitPlaces) return;
            waterLitPlaces = places;
            waterTint = tint;
            waterGlow = glow;
            waterLitBlurs = blurs.Count;
            if (bubbles != null) bubbles.SetLight(tint);
            for (int i = 0; i < sceneLayers.Length; i++)
            {
                var g = scenePlace[i] ? new UnityEngine.Color(glow.r, glow.g, glow.b, glow.a * PlaceTintShare) : glow;
                sceneLayers[i].style.unityBackgroundImageTintColor = LayerTint(i, tint);
                waterLights[i].style.unityBackgroundImageTintColor = g;
                Ui.Show(waterLights[i], glow.a > 0);
                if (swimmers != null) swimmers[i].SetLight(tint);
            }
            foreach (var b in blurs)
            {
                b.El.style.unityBackgroundImageTintColor = LayerTint(0, tint);
                if (b.Twin != null) b.Twin.style.unityBackgroundImageTintColor = LayerTint(1, tint);
            }
        }

        /// <summary>The hour's tint as scene layer i takes it.</summary>
        UnityEngine.Color LayerTint(int i, UnityEngine.Color tint)
        {
            return scenePlace[i] ? UnityEngine.Color.Lerp(UnityEngine.Color.white, tint, PlaceTintShare) : tint;
        }

        static UnityEngine.Color Step(UnityEngine.Color c)
        {
            return new UnityEngine.Color(UnityEngine.Mathf.Round(c.r * 64f) / 64f, UnityEngine.Mathf.Round(c.g * 64f) / 64f, UnityEngine.Mathf.Round(c.b * 64f) / 64f, UnityEngine.Mathf.Round(c.a * 64f) / 64f);
        }

        /// <summary>Fills the hidden layer (and its blurs) with a new scene and starts fading to it.</summary>
        void FadeTo(UnityEngine.Texture2D scene, UnityEngine.Texture2D blur)
        {
            int next = 1 - sceneOn;
            sceneLayers[next].style.backgroundImage = new StyleBackground(scene);
            scenePlace[next] = sceneNode != null ? BrightPlaces : BasePlace;
            if (next == 0) nodeOnFirst = sceneNode != null;
            foreach (var b in blurs) Layer(b, next).style.backgroundImage = new StyleBackground(blur);
            sceneOn = next;
            // Settled: from the start. Changed again mid-fade: carry on from the layers' current opacities (smoothstep
            // is symmetric, so 1 - t gives the outgoing layer the opacity it had as the incoming one).
            sceneFade = 1f - sceneFade;
        }

        /// <summary>Moves the cross-fade on; true on the frame it finishes.</summary>
        bool StepFade(float dt)
        {
            if (sceneFade >= 1f) return false;
            sceneFade = opening > 0 ? 1f : Math.Min(1f, sceneFade + Math.Min(dt, 0.1f) / SceneFadeSeconds);
            float k = sceneFade * sceneFade * (3f - 2f * sceneFade); // smoothstep
            SetSceneOpacity(sceneOn, k);
            SetSceneOpacity(1 - sceneOn, 1f - k);
            return sceneFade >= 1f;
        }

        VisualElement Layer(Blur b, int i) { return i == 0 ? b.El : b.Twin; }

        /// <summary>k: how far layer i has faded in (0..1).</summary>
        void SetSceneOpacity(int i, float k)
        {
            sceneLayers[i].style.opacity = (scenePlace[i] ? PlaceOpacity : BackdropOpacity) * k;
            foreach (var b in blurs) Layer(b, i).style.opacity = BackdropOpacity * k;
        }

        /// <summary>The eye, top right of the header beside its minimize button (there while minimized too): hides the
        /// node list (headers, cards, fold buttons) so the scene shows clear, or brings it back; lit gold while hidden. Per skill, until the game is reloaded (Settings.NodeListHidden).</summary>
        Button eyeBtn;
        VisualElement eyeIcon;

        Button EyeButton()
        {
            var btn = Ui.IconBtn("icon_eye", () => { Settings.SetNodeListHidden(skill.Id, !Settings.NodeListHidden(skill.Id)); ApplyEye(); },
                "Hide the list", "square-fold-btn", "header-eye-btn");
            eyeIcon = btn[0]; // IconBtn's only child: the icon
            return btn;
        }

        void ApplyEye()
        {
            if (eyeBtn == null) return;
            bool hidden = backdropShown == 1 && Settings.NodeListHidden(skill.Id);
            nodeArea.EnableInClassList("nodes-hidden", hidden);
            eyeBtn.EnableInClassList("selected", hidden);
            Art.Set(eyeIcon, Art.Load("Ui", hidden ? "icon_eye_closed" : "icon_eye"));
            HoverCard.Hint(eyeBtn, hidden ? "Show the list" : "Hide the list to see the scene");
        }

        /// <summary>The art behind the node list: Devotion's temple dressed for your patron, else the skill's own.</summary>
        string BackdropId()
        {
            return skill.Id == Devotion.SkillId ? Devotion.BackdropId(Devotion.Patron(game.Content, game.State)) : skill.Id;
        }

        /// <summary>Devotion: choosing another patron re-dresses the temple: the scene and every card's blur cross-fade to
        /// the new god's (change-only; the fade runs in Refresh).</summary>
        void RefreshPatronBackdrop()
        {
            if (sceneLayers == null || skill.Id != Devotion.SkillId || game.State.Patron == backdropPatron) return;
            backdropPatron = game.State.Patron;
            var tex = Art.Load("Backdrops", BackdropId());
            var blur = Art.Load("BackdropBlur", BackdropId());
            if (tex == null || blur == null) return;
            blur.filterMode = UnityEngine.FilterMode.Bilinear; // a soft blur, not pixel art
            if (HasLiving) TearDownLiving(); // living light: the new god's loop is built next frame, over this still
            backdropTex = tex;
            blurTex = blur;
            FadeTo(tex, blur);
            SetStatueGlow(sceneOn, BackdropId());
        }

        /// <summary>Puts the patron's lit statue (or none: the bare temple) on a scene layer.</summary>
        void SetStatueGlow(int layer, string id)
        {
            var tex = Art.Load("BackdropGlow", id);
            statueGlows[layer].style.backgroundImage = tex != null ? new StyleBackground(tex) : new StyleBackground(StyleKeyword.None);
            Ui.Show(statueGlows[layer], tex != null);
        }

        /// <summary>Breathes the statue's glow in and out (0..1 opacity, in 1/16 steps so it isn't restyled every frame).</summary>
        void PulseStatue()
        {
            float k = 0.5f - 0.5f * UnityEngine.Mathf.Cos(UnityEngine.Time.unscaledTime / StatueGlowPeriod * 2f * UnityEngine.Mathf.PI);
            k = UnityEngine.Mathf.Round(k * 16f) / 16f;
            if (HasLiving && livingShown == 1) k = 0f; // living light: the loop's statue breathes its own light
            if (k == statueGlowShown) return;
            statueGlowShown = k;
            foreach (var g in statueGlows) g.style.opacity = k;
        }

        /// <summary>The windows at the hour now (change-only; the blurs behind the cards keep the day look).</summary>
        void LightWindows()
        {
            if (!windowLight.Tick()) return;
            windowLayers[0].style.backgroundImage = new StyleBackground(windowLight.Under);
            bool fade = windowLight.OverOpacity > 0f;
            windowLayers[1].style.backgroundImage = fade ? new StyleBackground(windowLight.Over) : new StyleBackground(StyleKeyword.None);
            windowLayers[1].style.opacity = windowLight.OverOpacity;
            Ui.Show(windowLayers[1], fade);
        }

        /// <summary>Sailing's scene: the voyage being worked (or, idle, the last vessel sailed, else the best one open),
        /// and the cards' blurs follow its scene and the hour's light (change-only).</summary>
        void RefreshSailing()
        {
            var doing = game.CurrentAction as SkillAction;
            var n = doing != null && doing.Skill == skill ? doing.Node : null;
            string chore = null;
            if (n != null && n.Group == ContentDb.DockChores) { chore = n.Id; n = null; } // on the quay: the merchant stays moored
            if (n != null) sailedVessel = SailingBackdrop.VesselOf(n);
            sailing.Tick(UnityEngine.Time.unscaledDeltaTime, n, sailedVessel ?? BestVessel(), chore);
            if (sailing.BlurId != sailBlurShown)
            {
                sailBlurShown = sailing.BlurId;
                var tex = Art.Load("BackdropBlur", sailBlurShown);
                if (tex != null)
                {
                    tex.filterMode = UnityEngine.FilterMode.Bilinear; // a soft blur, not pixel art
                    blurTex = tex; // cards added later take it too
                    foreach (var b in blurs) b.El.style.backgroundImage = new StyleBackground(tex);
                }
            }
            TintBlurs(sailing.Tint);
        }

        /// <summary>The cards' blurs take the hour's light (change-only; cards added later too). The upright ones only over
        /// Farming's living farm: the still upright scenes are always day.</summary>
        void TintBlurs(UnityEngine.Color c)
        {
            var tint = Step(c);
            if (tint == blurTint && blurs.Count == blurTintCount) return;
            blurTint = tint;
            blurTintCount = blurs.Count;
            foreach (var b in blurs)
            {
                b.El.style.unityBackgroundImageTintColor = tint;
                if (farm != null && b.Tall != null) b.Tall.style.unityBackgroundImageTintColor = livingShown == 1 ? tint : UnityEngine.Color.white;
            }
        }

        /// <summary>The vessel of the highest Sailing voyage you can work (the ferry while you're still on dock chores).</summary>
        string BestVessel()
        {
            NodeDef best = null;
            foreach (var n in skill.Nodes)
                if (!game.NodeLocked(n) && n.Group != ContentDb.DockChores && (best == null || n.LevelRequired > best.LevelRequired)) best = n;
            return best != null ? SailingBackdrop.VesselOf(best) : "ferry";
        }

        /// <summary>Shows or hides the backdrop and the see-through cards as the setting or the worn background changes (change-only).</summary>
        void RefreshBackdrop()
        {
            int on = backdrop != null && PageBackdrops.On ? 1 : 0;
            if (on == backdropShown) return;
            backdropShown = on;
            if (backdrop != null) Ui.Show(backdrop, on == 1);
            if (sceneLayers != null) Ui.Show(sceneLayers[1], on == 1);
            if (craftCat != null) Ui.Show(craftCat.Layer, on == 1);
            nodeArea.EnableInClassList("themed", on == 1);
            if (eyeBtn != null)
            {
                Ui.Show(eyeBtn, on == 1);
                header.EnableInClassList("has-eye", on == 1); // the xp line and bar leave it room
                ApplyEye();
            }
        }

        /// <summary>Smithing: the backdrop's bucket-lift shaft (Tools/ArtGen art/backdrop_lava.py LIFT_X, its centre in art px)
        /// sits under the furnace of the work scene's main lane, wherever hired workers' lanes put it. The art is wide, so
        /// it slides within the backdrop (and the cards' blurs, the same rectangle); if it would still run out at a side,
        /// it is drawn a little larger. Null size: not placed yet.</summary>
        const float LavaShaftX = 432.5f;
        float lavaX = float.NaN, lavaS;
        bool livingLavaPlaced;

        /// <summary>The still lava works (its size sets the slide), also while living light clears the scene layer.</summary>
        UnityEngine.Texture2D LavaTex { get { return stillTex != null ? stillTex : backdropTex; } }

        void AlignLavaShaft()
        {
            var work = scene as WorkScene;
            var tex = LavaTex;
            if (skill.Id != "smithing" || backdropShown != 1 || work == null || tex == null) return;
            float target = work.TargetWorldX();
            var b = backdrop.worldBound;
            if (float.IsNaN(target) || float.IsNaN(b.width) || b.width <= 0) return;
            float tw = tex.width, th = tex.height, at = target - b.xMin;
            float s = Math.Max(Math.Max(b.width / tw, b.height / th), // cover, as .node-backdrop
                Math.Max(at / LavaShaftX, (b.width - at) / (tw - LavaShaftX))); // no bare side
            float x = at - LavaShaftX * s;
            bool same = Math.Abs(x - lavaX) < 0.5f && Math.Abs(s - lavaS) < 0.001f;
            if (livingFx != null && (!same || !livingLavaPlaced)) { livingFx.Place(s, x); livingLavaPlaced = true; } // the living loop slides with it
            if (same) return;
            lavaX = x;
            lavaS = s;
            SizeLava(backdrop);
            if (backdropFx != null) backdropFx.Place(s, x); // the pouring falls and the turning lift
            foreach (var bl in blurs) { SizeLava(bl.El); if (bl.Twin != null) SizeLava(bl.Twin); }
        }

        void SizeLava(VisualElement e)
        {
            if (float.IsNaN(lavaX)) return;
            var tex = LavaTex;
            e.style.backgroundSize = new BackgroundSize(tex.width * lavaS, tex.height * lavaS);
            e.style.backgroundPositionX = new BackgroundPosition(BackgroundPositionKeyword.Left, lavaX);
        }

        /// <summary>Opens a sidebar panel by key (the Construction lock card's Open Cartography).</summary>
        public Action<string> Open;
        /// <summary>Construction: the "not learned" card, shown until the Abandoned Shack is explored.</summary>
        VisualElement shackLock;

        public override void Refresh()
        {
            if (shackLock != null) Ui.Show(shackLock, !Shack.Learned(game.State));
            RefreshBackdrop();
            RefreshPatronBackdrop();
            AlignLavaShaft();
            PlaceBlurs();
            if (windowLight != null && WideShown && !LivingHidesStill) LightWindows();
            if (backdropFx != null && WideShown && !LivingHidesStill && StillFxOn)
            {
                try { backdropFx.Tick(UnityEngine.Time.unscaledDeltaTime); } catch (Exception e) { UiRoot.Report(e); }
            }
            if (tallFx != null && TallShown)
            {
                try { tallFx.Tick(UnityEngine.Time.unscaledDeltaTime); } catch (Exception e) { UiRoot.Report(e); }
            }
            if (sailing != null && WideShown)
            {
                try { RefreshSailing(); } catch (Exception e) { UiRoot.Report(e); }
            }
            if (farm != null && WideShown && !LivingHidesStill)
            {
                try { farm.Tick(UnityEngine.Time.unscaledDeltaTime); TintBlurs(farm.Tint); } catch (Exception e) { UiRoot.Report(e); }
            }
            if (craftCat != null && WideShown)
            {
                try { craftCat.Tick(UnityEngine.Time.unscaledDeltaTime); } catch (Exception e) { UiRoot.Report(e); }
            }
            RefreshLiving(); // before the node scene's fade: it may swap the base scene
            if (stillFx != null) Ui.Show(stillFx, StillFxOn);
            if (sceneLayers != null && backdropShown == 1)
            {
                try
                {
                    if (fadesToNodes) RefreshNodeScene();
                    else StepFade(UnityEngine.Time.unscaledDeltaTime);
                    if (statueGlows != null) PulseStatue();
                }
                catch (Exception e) { UiRoot.Report(e); }
            }
            var st = game.State;
            var ss = st.Skill(skill.Id);
            int lvl = ss.Level;
            if (styleProf) RefreshStyleProficiency();
            if (stylePage != null) stylePage.Refresh();
            if (stylePage != null && lvl != treeLevel)
            {
                if (treeLevel >= 0) treeDirty = true; // a level-up may bring a skill point
                treeLevel = lvl;
            }
            if (treeDirty && !game.IsSimulating) RedrawTree();
            xpBar.Set(XpTable.ProgressToNext(ss.Xp));
            miniXpBar.Set(XpTable.ProgressToNext(ss.Xp));
            RefreshTier(lvl);
            if (new Stamp().Add(Math.Floor(ss.Xp)).Add(lvl).Changed(ref xpStamp))
            {
                Ui.SetText(levelText, "LV " + lvl);
                Ui.SetText(miniLevelText, "LV " + lvl);
                bool max = lvl >= XpTable.MaxLevel;
                Ui.SetText(xpText, max ? Format.Whole(ss.Xp) : Format.Whole(ss.Xp) + " / " + Format.Whole(XpTable.XpForLevel(lvl + 1)));
                Ui.SetText(xpToText, max ? "max level" : Format.Whole(XpTable.XpForLevel(lvl + 1) - ss.Xp) + " to");
                Ui.SetText(xpNextText, max ? "" : "LV " + (lvl + 1));
            }
            // Levels, upgrades, ranks, overtime and anything else behind StatVersion change the speed and locks shown on
            // the cards: only then are their texts redone (not on every XP gain).
            bool statsChanged = new Stamp().Add((long)game.StatVersion).Add(lvl).Add(st.Upgrades.Count).Add(UpgradeLevels())
                .Add(game.Rank(skill.Id)).Add(st.OvertimeLeft(skill.Id) > 0).Add(st.TempWorkerLeft(skill.Id) > 0).Changed(ref statsStamp);
            if (statsChanged)
            {
                if (profBar != null && !styleProf) RefreshProficiency();
            }
            RefreshEta(ss);
            if (teaBox != null) teaBox.Refresh();
            if (tea != null) tea.Refresh();
            if (bait != null) bait.Refresh();
            if (surge != null) surge.Refresh();
            if (wells != null) foreach (var w in wells) w.Refresh();
            // Farming and Husbandry: your field or pens show in the scene, unless you're doing a chore for someone else.
            var doing = game.CurrentAction as SkillAction;
            // Where the skill's foreman gathers while you're elsewhere (read once for every card).
            var foremanAt = game.ForemanWorking(skill.Id) ? game.ForemanNode(skill.Id) : null;
            bool ownField = pickScene == null || doing == null || doing.Node.SkillId != skill.Id || doing.Node.Plot || doing.PenSlot >= 0;
            if (farmField != null) farmField.Refresh();
            if (penField != null) penField.Refresh();
            if (shrine != null) shrine.Refresh();
            if (censer != null) censer.Refresh();
            if (altar != null) altar.Refresh();
            if (pickScene != null)
            {
                Ui.Show(pickScene.Root, !ownField);
                if (sceneShown) Ui.Show(scene.Root, ownField);
                Ui.Show(sceneCard, sceneShown || !ownField);
                sceneCard.EnableInClassList("pens-shown", penScene != null && ownField); // no overtime at your own pens
                if (!ownField) { try { pickScene.Refresh(); } catch (Exception e) { UiRoot.Report(e); } }
            }
            bool anyQuest = false;
            foreach (var c in questCards)
            {
                bool on = Quests.NodeActive(game.Content, st, c.Node);
                Ui.Show(c.Root, on);
                anyQuest |= on;
            }
            if (questSection != null) Ui.Show(questSection, anyQuest);
            // Cartography: a quest step waits in the Map table popup: its button glows.
            if (mapTableBtn != null) mapTableBtn.EnableInClassList("quest", anyQuest);
            // Guarded one by one: a card that throws must not freeze the other cards and the scene's animations.
            foreach (var c in cards) { try { c.Refresh(ss, statsChanged, doing, foremanAt); } catch (Exception e) { UiRoot.Report(e); } }
            if (omens != null) { try { omens.Refresh(statsChanged, doing); } catch (Exception e) { UiRoot.Report(e); } }
            foreach (var g in groups) { try { g.Refresh(statsChanged, doing); } catch (Exception e) { UiRoot.Report(e); } }
            if (ownField) { try { scene.Refresh(); } catch (Exception e) { UiRoot.Report(e); } }
            try { foreman.Refresh(); } catch (Exception e) { UiRoot.Report(e); }
            if (overtime != null) { try { overtime.Refresh(); } catch (Exception e) { UiRoot.Report(e); } }
            try { ranks.Refresh(); } catch (Exception e) { UiRoot.Report(e); }
            if (opening > 0) opening--;
            if (rankBtn != null)
            {
                rankBtn.EnableInClassList("ready", ranks.Ready);
                int rank = game.Rank(skill.Id);
                if (rank != rankIconRank) { rankIconRank = rank; Art.Set(rankIcon, ranks.Icon(skill.Ranks[rank])); }
            }
        }

        /// <summary>A glow for the Master tier (hidden otherwise): "tier-glow-ring" around a box, "tier-halo" behind one.</summary>
        internal static VisualElement Glow(string kind)
        {
            var g = Ui.Div("tier-glow", kind);
            g.pickingMode = PickingMode.Ignore;
            return g;
        }

        /// <summary>A Master glow BEHIND <paramref name="target"/> (a sibling just before it, kept on its box
        /// <paramref name="pad"/> px out), so it shines from behind: the scene and bar cover its middle, and behind text
        /// it's a soft light. A box can't glow outside itself here (the scene clips its children).</summary>
        internal static void Halo(VisualElement target, string kind, int pad, bool tight)
        {
            var halo = Glow("tier-halo");
            halo.AddToClassList(tight ? "tier-halo-tight" : "tier-halo-wide");
            halo.AddToClassList(kind);
            Follow(target, halo, true, pad, tight ? 48 : 96); // the art is sliced at 24 (glow_tight) or 48 (glow_soft) a side
        }

        /// <summary>Puts <see cref="Corners"/> over <paramref name="target"/>'s outer edge, beside it in its parent: the
        /// scene clips its own children, and the brackets sit on its border.</summary>
        static void AddCorners(VisualElement target) { Follow(target, Corners(), false, 0, 0); }

        /// <summary>An overlay with the level-tier look's corner pieces (rivets in bronze, brackets in gold; hidden when
        /// plain).</summary>
        internal static VisualElement Corners(params string[] classes)
        {
            var overlay = Ui.Div(classes);
            overlay.AddToClassList("tier-corners");
            overlay.pickingMode = PickingMode.Ignore;
            foreach (var c in new[] { "tl", "tr", "bl", "br" })
            {
                var k = Ui.Div("tier-corner", "tier-corner-" + c);
                k.pickingMode = PickingMode.Ignore;
                overlay.Add(k);
            }
            return overlay;
        }

        /// <summary>Puts <paramref name="el"/> (absolute) beside <paramref name="target"/> in its parent, behind or in
        /// front of it, and keeps it on the target's box grown by <paramref name="pad"/> (at least
        /// <paramref name="minSize"/> each way); hidden while the target is.</summary>
        static void Follow(VisualElement target, VisualElement el, bool behind, int pad, float minSize)
        {
            var parent = target.parent;
            parent.Insert(parent.IndexOf(target) + (behind ? 0 : 1), el);
            target.RegisterCallback<GeometryChangedEvent>(e =>
            {
                var r = target.layout;
                float px = Math.Max(pad, (minSize - r.width) / 2), py = Math.Max(pad, (minSize - r.height) / 2);
                el.style.left = r.x - px; el.style.top = r.y - py;
                el.style.width = r.width + 2 * px; el.style.height = r.height + 2 * py;
                // Inline, not "hidden": the tier rules (".tier-gold .tier-glow") would win over that class.
                if (target.resolvedStyle.display == DisplayStyle.None || r.height <= 0) el.style.display = DisplayStyle.None;
                else el.style.display = StyleKeyword.Null;
            });
        }

        /// <summary>Dresses the page for the level's tier (classes on the panel; the look is in skills.uss), or plain.</summary>
        void RefreshTier(int lvl)
        {
            int tier = Settings.LevelTiers ? LevelTier.For(lvl) : 0;
            if (tier == shownTier) return;
            shownTier = tier;
            ShowTier(Root, tier);
        }

        /// <summary>Puts a level tier's class on a page (0 = plain): this one, or the Questing page.</summary>
        internal static void ShowTier(VisualElement root, int tier)
        {
            for (int i = 1; i < TierClasses.Length; i++) root.EnableInClassList(TierClasses[i], i == tier);
        }

        /// <summary>The proficiency bar and line, and the About window's bonuses (when stats change).</summary>
        void RefreshProficiency()
        {
            int pct = game.SkillProficiency(skill.Id);
            profBar.Set(pct / 100.0);
            Ui.SetText(profText, skill.Name + " proficiency " + pct + "%");
            aboutWindow.Refresh();
        }

        /// <summary>"Next level in 1h 12m · 12.3K xp/h", from the recent XP rate; hidden without one.</summary>
        void RefreshEta(SkillState ss)
        {
            double secs = game.XpRates.SecondsToLevel(ss);
            double rate = game.XpRates.PerHour(skill.Id);
            // Redraw only when the shown minute/second or the rate's 3 figures change.
            long shown = secs < 0 ? -1 : secs >= 3600 ? (long)(secs / 60) : (long)secs;
            if (!new Stamp().Add(shown).Add((rate >= 1000 ? Math.Round(rate / 100) * 100 : Math.Round(rate))).Changed(ref etaStamp)) return;
            Ui.Show(etaText, secs >= 0);
            if (secs >= 0) Ui.SetText(etaText, "Next level in " + Format.Duration(secs) + " · " + Format.Compact(rate) + " xp/h");
        }

        long UpgradeLevels()
        {
            long sum = 0;
            foreach (var u in game.Content.UpgradesForSkill(skill.Id)) sum = sum * 31 + game.State.UpgradeLevel(u.Id);
            return sum;
        }

        /// <summary>A crop card's click or Plant: its seed in the first empty plot of the field.</summary>
        bool PlantInFirstEmpty(NodeDef crop, out string reason)
        {
            int plot = game.FirstEmptyPlot(crop);
            if (plot < 0) { reason = "No empty plot for it: " + crop.Name + " grows in " + Game.TierPlotName(crop.PlotTier); return false; }
            return game.Plant(plot, crop.Id, out reason);
        }

        /// <summary>The ranks popup (the header's Ranks icon, a rank-locked card).</summary>
        void OpenRanks(VisualElement from)
        {
            if (!ranks.Available) return;
            Lend(from, skill.Name + " ranks", ranks.Body, Art.Skill(skill.Id), ranks.Subtitle, "rank-popup");
        }

        /// <summary>The recipe a SkillPanel should show and flash when it next opens (the ranks popup's "Make it").</summary>
        static string focusNodeId;

        /// <summary>"Make it" on the next rank's item: close the popup and go to the recipe in the skill that makes it.</summary>
        void MakeRankItem(NodeDef maker, VisualElement from)
        {
            for (var e = from; e != null; e = e.parent)
                if (e.ClassListContains("popup-layer")) { Popup.Dismiss(e); break; }
            focusNodeId = maker.Id;
            if (maker.SkillId == skill.Id) FocusPending();
            else if (Open != null) Open(maker.SkillId);
        }

        /// <summary>Refreshes left of the page opening (GameScreen.SwapPage: both unseen): its scenes go straight to what
        /// you're doing now instead of cross-fading from what they last showed.</summary>
        int opening;

        public override void OnShow()
        {
            base.OnShow();
            opening = 2;
            if (focusNodeId != null) UiRoot.After(0.05f, FocusPending); // after layout, so the scroll lands
        }

        /// <summary>Unfolds the waiting recipe's group and card, scrolls to it and flashes it once.</summary>
        void FocusPending()
        {
            if (focusNodeId == null) return;
            var omen = omens != null ? omens.Focus(focusNodeId) : null;
            if (omen != null)
            {
                focusNodeId = null;
                if (nodeScroll != null) nodeScroll.ScrollToChild(omen);
                return;
            }
            NodeCard card = null;
            foreach (var c in cards) if (c.Node.Id == focusNodeId) card = c;
            if (card == null) return; // another skill's: it waits for that panel
            focusNodeId = null;
            foreach (var g in groups) if (g.Has(card.Node)) g.SetOpen(true, false);
            card.Unfold();
            if (nodeScroll != null) nodeScroll.ScrollToChild(card.Root);
            card.Flash();
        }

        void OnCardClicked(NodeCard card)
        {
            var n = card.Node;
            string reason;
            // Waiting for a rank: show what claiming it takes instead of a red toast.
            if (card.RankLocked && rankBtn != null) { OpenRanks(card.Root); return; }
            if (n.Plot) // a crop: a click plants it in the first empty plot (Game.Farm.cs)
            {
                if (!PlantInFirstEmpty(n, out reason)) toasts.Show(reason, "toast-danger");
                return;
            }
            ClickNode(n, card);
        }

        /// <summary>Starts a node, or gives a hand if it's the one you're at (an omen's card isn't a NodeCard: null).</summary>
        void ClickNode(NodeDef n, NodeCard card)
        {
            string reason;
            var sa = game.CurrentAction as SkillAction;
            if (sa != null && sa.Node == n)
            {
                game.ActiveClick();
                if (card != null) { Ui.Pulse(card.Root, "pulse"); card.Hit(); }
                else omens.Hit(n.Id);
                return;
            }
            if (!game.StartSkill(skill.Id, n.Id, out reason)) toasts.Show(reason, "toast-danger");
        }

        /// <summary>Divination: opens an energy's wisps and scrolls to them (a click on its tile in the surge strip).</summary>
        void ShowWisps(string energy)
        {
            foreach (var g in groups)
            {
                if (g.Energy != energy) continue;
                g.SetOpen(true, false);
                UiRoot.After(0.05f, () => { if (nodeScroll != null) nodeScroll.ScrollToChild(g.Root); }); // after layout
            }
        }

        /// <summary>A folding header ("[bar] Bronze · 6 recipes ▸") over the cards of one NodeDef.Group.</summary>
        sealed class NodeGroup
        {
            int unlockedCount = -1; // nodes open in the group (-1 before the first count)
            public readonly string Name;
            public readonly VisualElement Root;
            readonly VisualElement grid;
            readonly Label countNums, countWord;
            readonly VisualElement countFill;
            readonly List<NodeCard> cards = new List<NodeCard>();
            readonly Game game;
            readonly string foldKey;
            /// <summary>Divination: the energy its wisps give (null for other skills), and the green tag shown while it surges.</summary>
            public readonly string Energy;
            readonly Label surgeTag;
            /// <summary>The folding header (the panel puts a blurred backdrop behind it).</summary>
            public readonly VisualElement Head;
            public NodeGroup(SkillPanel panel, NodeDef first)
            {
                Name = first.Group;
                game = panel.game;
                Root = Ui.Div("node-group");
                // The header is a dim banner strip: chevron, framed icon, TITLE, the count box, a fading rule, the fold pair.
                var head = Head = Banner.DimCard("row", "node-group-head");
                head.Add(Art.Sprite(Art.Load("Ui", "chevron_right"), 0, ">", "node-group-caret"));
                // The icon is what the group's first node makes: for a metal, its bar. A group named after a rank
                // (Sailing) shows its workplace: the skiff, the ship. (Other groups that merely start at a rank's level,
                // like Smithing's Titanium, keep their bar.)
                var rank = Ranks.Needed(panel.game.Content, first);
                if (first.Outputs.Count > 0)
                {
                    bool rankGroup = rank != null && rank.WorkplaceId != null && rank.Name == Name;
                    string id = rankGroup ? rank.WorkplaceId : first.Outputs[0].ItemId;
                    head.Add(Banner.Frame(ItemIcon.Plain(panel.game.Content.Item(id), id, "icon-small"), "node-group-frame"));
                }
                // CORE ORES: the title in big gold caps.
                head.Add(Ui.Text(Name.ToUpperInvariant(), "node-group-title"));
                // "▬▬ 1 / 8 UNLOCKED" in a dark square box: a thin gold bar, the count and the word in spaced capitals
                // (locked: "FROM LEVEL 40").
                var count = Ui.Div("row", "node-group-count");
                var bar = Ui.Div("node-group-count-bar");
                countFill = Ui.Div("node-group-count-fill");
                bar.Add(countFill);
                count.Add(bar);
                countNums = Ui.Text("", "node-group-count-nums");
                count.Add(countNums);
                countWord = Ui.Text("", "node-group-count-word");
                count.Add(countWord);
                head.Add(count);
                Energy = Surge.EnergyOf(first);
                if (Energy != null) head.Add(surgeTag = Banner.Tag("", "surge-tag", "hidden"));
                // A gold rule fading out toward the fold buttons.
                head.Add(Ui.Div("node-group-rule"));
                head.Add(GroupFoldButtons(folded =>
                {
                    if (!folded) SetOpen(true, false);
                    foreach (var c in cards) c.SetFolded(folded, false);
                    Settings.SaveFolds(); // once, not per card
                }));
                Root.Add(head);
                grid = FillGrid(Ui.Div("card-grid", "node-group-grid"));
                Root.Add(grid);
                foldKey = "fold." + first.SkillId + "/" + Name;
                FoldMotion.Bind(Root, head, grid, foldKey);
            }

            public void Add(NodeCard card) { cards.Add(card); grid.Add(card.Root); }

            public bool Has(NodeDef n) { foreach (var c in cards) if (c.Node == n) return true; return false; }

            /// <param name="save">False: the caller saves once after folding many (<see cref="Settings.SaveFolds"/>).</param>
            public void SetOpen(bool open, bool save)
            {
                FoldMotion.Set(Root, grid, open);
                if (save) Settings.SetOpen(foldKey, open);
                else Settings.SetOpenUnsaved(foldKey, open);
            }

            public void Refresh(bool statsChanged, SkillAction sa)
            {
                // Lit while the current action is one of its cards, so a folded group still shows where the work is.
                bool active = false;
                foreach (var c in cards) if (sa != null && sa.Node == c.Node) active = true;
                Root.EnableInClassList("active", active);
                bool anyShown = false; // the tutorial hides a few nodes (Tutorial.HidesNode), and hidden ones wait to be found: a group of only those hides too
                foreach (var c in cards) if (!Tutorial.HidesNode(game.Content, game.State, c.Node.Id) && Cartography.Known(game.State, c.Node)) anyShown = true;
                Root.EnableInClassList("tutorial-hidden", (unlockedCount == 0 && Tutorial.Active(game.State)) || !anyShown); // nothing open yet
                // The tutorial's node is in here and the group is folded: the guide points at the header to open it.
                bool guided = false;
                if (!Root.ClassListContains("open")) foreach (var c in cards) if (Tutorial.Guides(game.Content, game.State, c.Node.Id, null)) guided = true;
                TutorialGuide.Mark(Head, guided, guided ? "OPEN " + Name.ToUpperInvariant() : null);
                if (surgeTag != null && statsChanged)
                {
                    bool on = game.State.SurgeEnergy == Energy;
                    Ui.Show(surgeTag, on);
                    if (on) Ui.SetText(surgeTag, "SURGING +" + Format.Percent(game.SurgePower));
                }
                if (!statsChanged && unlockedCount >= 0) return;
                int unlocked = 0, known = 0, lowest = int.MaxValue;
                foreach (var c in cards)
                {
                    if (!Cartography.Known(game.State, c.Node)) continue; // not found yet: the count doesn't give it away
                    known++;
                    if (!game.NodeLocked(c.Node)) unlocked++;
                    lowest = Math.Min(lowest, c.Node.LevelRequired);
                }
                unlockedCount = unlocked;
                Root.EnableInClassList("locked", unlocked == 0);
                Root.EnableInClassList("tutorial-hidden", (unlocked == 0 && Tutorial.Active(game.State)) || !anyShown);
                // A rank's group (Sailing: "Skipper") waits for the rank as well as the level.
                var rank = cards.Count > 0 ? Ranks.Needed(game.Content, cards[0].Node) : null;
                bool rankLocked = rank != null && game.Rank(cards[0].Node.SkillId) < rank.Index;
                Ui.Show(countNums, unlocked > 0);
                Ui.SetText(countNums, unlocked + " / " + known);
                Ui.SetText(countWord, unlocked == 0 ? ((rankLocked ? "needs " + rank.Name + " rank · " : "") + "from level " + lowest).ToUpperInvariant()
                    : "UNLOCKED");
                countFill.style.width = Length.Percent(known == 0 ? 0 : 100f * unlocked / known);
            }
        }

        sealed class NodeCard
        {
            public readonly NodeDef Node;
            public readonly VisualElement Root;
            readonly SkillPanel panel;
            readonly List<Label> haveLabels = new List<Label>();
            Label offeringText; // pyres: the offering burned and its favor (Devotion)
            long offeringStamp;
            readonly List<string> haveItems = new List<string>(); // item per haveLabels entry
            readonly List<long> haveNeed = new List<long>();
            // Material picker (NodeDef.Materials): one chip per option, the picked one highlighted.
            readonly List<VisualElement> materialChips = new List<VisualElement>();
            readonly Label proficiencyText;
            readonly Bar proficiencyBar;
            readonly ActionTimer timer;
            readonly Label status;
            readonly VisualElement statusBox;
            Bar stealthBar; // thieving only: stealth filling toward the mark's perception
            VisualElement stealthEye;
            Label stealthKicker, stealthValue, stealthOdds;
            readonly RankItemMark rankMark; // a recipe that makes a rank item (a workplace), else null
            readonly Label doubleMeat; // Cooking's Butchery only
            readonly Label settleText; // a node that gets faster as you stay (Settling.cs)
            long settleStamp, settleSpeedStamp;
            readonly Bar wellBar; // Arcana's wells only: how full the store is
            readonly BaitLine bait; // Hunter's beasts only: the check box for what it likes
            readonly Label wellText;
            readonly VisualElement drawRow; // Divination's wisps only: the energy a draw gives, in place of a loot list
            readonly Label drawSurge;
            long wellStamp;
            readonly List<Label> lootInfos = new List<Label>(); // foraging: loot chances change with proficiency
            VisualElement lootBox; // Sift Weeds: rebuilt when the seeds you can plant change
            readonly Label lockText;
            readonly VisualElement sprite;
            readonly Button plantBtn; // crops only: shown while a plot is empty and you could plant this
            readonly Label plotHint; // crops only: where the seed drops ("No Potato Seed · drops from Chicken, Farmer"), while you have none
            readonly QuestDef quest;
            long proficiencyStamp, haveStamp, statusStamp;
            readonly string foldKey;
            string lockReason; // null = unlocked (Game.NodeLockReason: level, and rank for skills with ranks)
            bool lockKnown;
            /// <summary>Locked only by the skill's rank (the level is reached): a click opens the ranks popup.</summary>
            public bool RankLocked { get; private set; }

            public NodeCard(SkillPanel panel, NodeDef node)
            {
                this.panel = panel;
                Node = node;
                var color = Theme.Skill(node.SkillId);
                // A banner card: gold edge while active, dim otherwise (USS).
                Root = Banner.Card("card", "node-card");
                Ui.OnClick(Root, e => panel.OnCardClicked(this));

                var art = Ui.Div("node-art");
                art.style.borderBottomColor = color;
                // A little scene behind the sprite: sky and hills in the skill's colour over an earth strip (USS).
                var scene = Ui.Div("node-scene");
                scene.style.unityBackgroundImageTintColor = color;
                scene.pickingMode = PickingMode.Ignore;
                art.Add(scene);
                bool wisp = Surge.EnergyOf(node) != null; // stands before its own place instead
                if (wisp) { Root.AddToClassList("wisp-card"); art.Add(PlacePicture(node, "node-place")); }
                var soil = Ui.Div("node-soil");
                soil.pickingMode = PickingMode.Ignore;
                art.Add(soil);
                quest = node.QuestId != null ? panel.game.Content.Quest(node.QuestId) : null;
                sprite = Art.Sprite(Art.Node(node), Art.Px3, node.Name, "node-sprite");
                if (quest == null) HoverCard.Attach(sprite, WikiKind.Node, node.Id); // quest nodes have no wiki page
                art.Add(sprite);
                // Top-left corner: the level badge with "+ Queue" (or "+ Plant") stacked under it, all the same size.
                var corner = Ui.Div("node-corner");
                corner.Add(Ui.LevelBadge(node.LevelRequired));
                art.Add(corner);
                // Bottom-right of the art: "◆ WORKING" (hidden while there's nothing to say).
                statusBox = Ui.Div("row", "node-status", "hidden");
                statusBox.pickingMode = PickingMode.Ignore;
                statusBox.Add(Banner.Gem("node-status-gem"));
                status = Ui.Text("", "node-status-text");
                statusBox.Add(status);
                art.Add(statusBox);
                rankMark = RankItemMark.For(panel.game, node, Root, art);
                RankClaimStrip.For(panel.game, node, art); // shown while the card is "rank-locked" (USS)
                Root.Add(art);

                var body = Ui.Div("node-body");
                var titleRow = Ui.Div("row", "node-title-row");
                var title = Ui.Text(node.Name, "node-title");
                titleRow.Add(quest == null ? HoverCard.Attach(title, WikiKind.Node, node.Id) : title);
                var qBtn = Ui.Btn("+ Queue", null, "btn-ghost", "btn-small", "queue-add");
                Ui.OnClick(qBtn, e =>
                {
                    e.StopPropagation();
                    panel.toasts.Enqueue(panel.game, QueueEntry.DefaultFor(node));
                });
                if (quest == null && !node.Plot) corner.Add(qBtn); // a quest step finishes on its own, a plot grows on its own: no queue
                if (node.Plot)
                {
                    // Crop: "+ Plant" puts its seed in the first empty plot (shown while one is empty and you could).
                    plantBtn = Ui.Btn("+ Plant", null, "btn-small", "queue-add", "crop-plant");
                    Ui.OnClick(plantBtn, e =>
                    {
                        e.StopPropagation();
                        string why;
                        if (!panel.PlantInFirstEmpty(node, out why)) panel.toasts.Show(why, "toast-danger");
                    });
                    HoverCard.Hint(plantBtn, "Plant a " + panel.game.Content.ItemName(node.Seed) + " in your first empty plot");
                    Ui.Show(plantBtn, false);
                    corner.Add(plantBtn);
                    plotHint = Ui.Text("No " + panel.game.Content.ItemName(node.Seed) + " · drops from " + FarmField.SeedSources(panel.game.Content, node), "plot-hint");
                    Ui.Show(plotHint, false);
                }
                // Compact "3.0s / +7 xp", filling gold with the action's progress (USS).
                timer = new ActionTimer("action-timer-inline");
                titleRow.Add(timer);
                body.Add(titleRow);
                if (rankMark != null) body.Add(rankMark.Plank);
                if (plotHint != null) body.Add(plotHint);
                // A brew: what the potion does on your belt ("+4% accuracy for 300 attacks").
                var brewed = node.Outputs.Count > 0 ? panel.game.Content.Item(node.Outputs[0].ItemId) : null;
                if (brewed != null && brewed.Potion != null)
                    body.Add(Ui.Text(Potions.Describe(brewed.Potion), "node-potion", brewed.Potion.Kind == PotionKind.Combat ? "potion-combat" : "potion-skilling"));
                if (brewed != null && brewed.Incense != null) body.Add(Ui.Text(Incense.Describe(brewed.Incense), "node-potion", "node-incense")); // Devotion: what the stick does
                if (node.Well != null)
                {
                    // Arcana's well: what its store does, and how full it is ("3,420 / 6,000 water"), filling as you cast.
                    body.Add(Ui.Text(Wells.Describe(node.Well), "node-potion", "potion-skilling"));
                    wellBar = new Bar("well-bar").Ease();
                    wellText = Ui.Text("", "well-bar-text");
                    wellBar.Add(wellText);
                    HoverCard.Hint(wellBar, node.Well.StoreName + ": +" + Format.Whole(node.Well.PerCast) + " " + node.Well.Store + " a cast; " + Wells.DrainText(node.Well));
                    body.Add(wellBar);
                }
                if (node.Theft != null) BuildTheft(body, node);
                if (node.Bait != null)
                {
                    Root.AddToClassList("beast-card");
                    bait = new BaitLine(panel.game, node);
                    body.Add(bait.Root);
                }
                if (node.Butchers != null)
                {
                    // Butchery: "25% chance of double meat", rising with Cooking level (Butchery.cs).
                    doubleMeat = Ui.Text("", "node-double-meat");
                    body.Add(doubleMeat);
                }

                if (node.Settles)
                {
                    settleText = Ui.Text("", "node-double-meat");
                    HoverCard.Hint(settleText, "The bees calm down: " + Settling.Describe() + ". Leave and it starts over.");
                    body.Add(settleText);
                }

                if (node.Inputs.Count > 0 || node.Seed != null) body.Add(BuildNeeds(node));
                // Foraging lists the junk too, Cooking's dishes the Burnt Food; their chances follow level and proficiency
                // (set in Refresh).
                if (wisp)
                {
                    var d = node.Outputs[0];
                    drawRow = Ui.Div("row", "draw-row");
                    drawRow.Add(ItemIcon.Plain(panel.game.Content.Item(d.ItemId), d.ItemId, "draw-icon"));
                    drawRow.Add(Ui.Text(panel.game.Content.ItemName(d.ItemId), "draw-name"));
                    drawRow.Add(Ui.Text("x " + d.Min + (d.Max > d.Min ? "–" + d.Max : ""), "draw-count"));
                    drawRow.Add(drawSurge = Ui.Text("", "draw-surge"));
                    HoverCard.Attach(drawRow, WikiKind.Item, d.ItemId);
                    body.Add(drawRow);
                }
                else if (node.Outputs.Count > 0)
                {
                    lootBox = LootTable.Make(panel.game.Content, "node:" + node.Id, NodeLoot(node, 1), node.Forage != null || node.Burns || node.SiftsSeeds ? lootInfos : null, node.RareFind);
                    body.Add(lootBox);
                }

                // Proficiency bar with "Proficiency 51 [tree]" centred on it.
                proficiencyBar = new Bar("bar-proficiency", "proficiency-bar").Ease();
                var mrow = Ui.Div("row", "proficiency-row");
                proficiencyText = Ui.Text("", "proficiency-text");
                mrow.Add(proficiencyText);
                var treeBtn = Art.Sprite(Art.Load("Ui", "icon_proficiency"), 0, "M", "proficiency-tree-btn");
                HoverCard.Hint(treeBtn, "Proficiency bonuses");
                // The whole bar opens the proficiency tree, not just the icon.
                Ui.OnClick(proficiencyBar, e =>
                {
                    e.StopPropagation();
                    ProficiencyTree.Open(treeBtn, panel.game, node);
                });
                mrow.Add(treeBtn);
                proficiencyBar.Add(mrow);
                if (quest == null) body.Add(proficiencyBar); // quest nodes have no proficiency
                Root.Add(body);

                lockText = Ui.Text("", "lock-text");
                Root.Add(lockText);

                // Fold button: a folded card is one short row (small art, name, time / xp); the choice is saved per node.
                // Last child, so in the folded row it sits at the right end; open, USS pins it to the art's corner.
                var fold = Ui.Div("node-fold");
                fold.Add(Art.Sprite(Art.Load("Ui", "chevron_up"), 0, "^", "node-fold-icon"));
                HoverCard.Hint(fold, "Fold or unfold this card");
                Ui.OnClick(fold, e =>
                {
                    e.StopPropagation(); // folding shouldn't start/stop the card's action
                    bool shut = !Root.ClassListContains("folded");
                    SetFolded(shut);
                    UiSound.Fold(!shut);
                });
                Root.Add(fold);
                foldKey = "fold.node/" + node.Id;
                ApplyFolded(!Settings.IsOpen(foldKey, true));
            }

            /// <summary>Thieving: the stealth bar ("[eye] STEALTH 88 / 161 ... 72%", gold "UNSEEN +9% double" once
            /// stealth reaches perception) and under it "[shield] -2-10 Stature if caught".</summary>
            void BuildTheft(VisualElement body, NodeDef node)
            {
                if (node.Theft.Unguarded)
                {
                    var free = Ui.Div("row", "theft-stats");
                    free.Add(Art.Sprite(Art.Load("Ui", "icon_eye_closed"), 0, "-", "theft-icon"));
                    free.Add(Ui.Text("Nobody guards it: you're never caught", "theft-hit-note"));
                    body.Add(free);
                    return;
                }
                stealthBar = new Bar("bar-stealth", "stealth-bar").Ease();
                var row = Ui.Div("row", "stealth-row");
                stealthEye = Art.Sprite(Art.Load("Ui", "icon_eye"), 0, "o", "stealth-eye");
                row.Add(stealthEye);
                stealthKicker = Ui.Text("STEALTH", "stealth-kicker");
                row.Add(stealthKicker);
                stealthValue = Ui.Text("", "stealth-value");
                row.Add(stealthValue);
                stealthOdds = Ui.Text("", "stealth-odds");
                row.Add(stealthOdds);
                stealthBar.Add(row);
                body.Add(stealthBar);

                var hit = Ui.Div("row", "theft-stats");
                hit.Add(Art.Sprite(Art.Load("Ui", "icon_hit"), 0, "Stature", "theft-icon"));
                hit.Add(Ui.Text("\u2212" + node.Theft.MinHit + "\u2013" + node.Theft.MaxHit + " Stature", "theft-hit"));
                hit.Add(Ui.Text(node.Theft.StunSeconds >= 30 ? "and " + (int)node.Theft.StunSeconds + "s out cold if caught" : "if caught", "theft-hit-note"));
                HoverCard.Hint(hit, "Stature lost when caught (less once mastered). At 0 you're knocked out for " + (int)GameRules.KnockoutStunSeconds + "s");
                body.Add(hit);
            }

            /// <summary>The stealth bar's fill, texts and hover for your stealth now.</summary>
            void RefreshStealth(SkillState ss, int proficiency)
            {
                var game = panel.game;
                int stealth = game.StealthOn(Node), perception = Node.Theft.Perception, gear = Stealth.FromItems(game.Content, game.State);
                double chance = game.TheftChance(Node);
                bool unseen = stealth >= perception;
                stealthBar.Set(unseen ? 1 : (double)stealth / perception);
                stealthBar.EnableInClassList("unseen", unseen);
                stealthBar.EnableInClassList("odds-low", !unseen && chance < 0.70);
                stealthBar.EnableInClassList("odds-mid", !unseen && chance >= 0.70 && chance < 0.85);
                stealthBar.EnableInClassList("odds-high", !unseen && chance >= 0.85);
                Art.Set(stealthEye, Art.Load("Ui", unseen ? "icon_eye_closed" : "icon_eye"));
                Ui.Show(stealthKicker, !unseen);
                Ui.SetText(stealthValue, unseen ? "UNSEEN" : stealth + " / " + perception);
                Ui.SetText(stealthOdds, unseen ? "+" + Math.Round(Stealth.DoubleBonus(Node, stealth) * 100) + "% double" : Math.Round(chance * 100) + "%");
                HoverCard.Hint(stealthBar, "Stealth " + stealth + " vs perception " + perception + "\n"
                    + "Thieving level " + ss.Level + " + proficiency " + proficiency + " + stealth gear " + gear + "\n"
                    + (unseen
                        ? "100% success: you're never caught. Stealth past " + perception + " adds a chance of double loot (up to " + Format.Percent(GameRules.StealthDoubleMax) + ")."
                        : Math.Round(chance * 100) + "% success. " + (perception - stealth) + " more stealth and you're never caught."));
            }

            /// <summary>The recipe's Needs box (inputs, material picker, a pyre's offering).</summary>
            VisualElement BuildNeeds(NodeDef node)
            {
                // Needs box: a "Needs ▾" header (click to fold; closed by default, the choice is saved) over one line per input,
                // "[icon] 1 × Raw Shrimp (79)"; names link to the wiki and the bank count goes green or red live.
                var needs = Ui.Div("node-needs");
                var head = Ui.Div("row", "loot-head", "node-needs-head");
                head.Add(Ui.Text("Needs", "loot-title"));
                head.Add(Art.Sprite(Art.Load("Ui", "chevron_right"), 0, ">", "loot-caret")); // art: the font has no ▸
                needs.Add(head);
                var needList = Ui.Div("node-needs-list");
                needs.Add(needList);
                FoldMotion.Bind(needs, head, needList, "fold.needs/" + node.Id);
                head.RegisterCallback<ClickEvent>(e => e.StopPropagation()); // a header click shouldn't start/stop the card's action
                needList.RegisterCallback<ClickEvent>(e => e.StopPropagation());
                var content = panel.game.Content;
                if (node.Materials.Count > 0)
                {
                    // A chip per material, "[icon] ×4 (12)" = makes 4 per action, 12 in the bank.
                    // Clicking a chip picks it (Game.SetMaterial); the count goes red when there isn't enough.
                    var pick = Ui.Div("row", "material-pick");
                    foreach (var opt in node.Materials)
                    {
                        var o = opt;
                        var chip = Ui.Div("row", "material-chip");
                        HoverCard.Hint(chip, content.ItemName(o.ItemId) + ": makes " + o.Yield + " per action");
                        chip.Add(ItemIcon.Make(content.Item(o.ItemId), o.ItemId, "icon-small"));
                        chip.Add(Ui.Text("×" + o.Yield, "material-chip-yield"));
                        var have = Ui.Text("", "node-need-have");
                        haveLabels.Add(have); haveItems.Add(o.ItemId); haveNeed.Add(node.Inputs[0].Count);
                        chip.Add(have);
                        Ui.OnClick(chip, e =>
                        {
                            e.StopPropagation();
                            panel.game.SetMaterial(node.SkillId, node.Id, o.ItemId);
                        });
                        materialChips.Add(chip);
                        pick.Add(chip);
                    }
                    needList.Add(pick);
                }
                var needs1 = new List<ItemStack>();
                for (int k = node.Materials.Count > 0 ? 1 : 0; k < node.Inputs.Count; k++) needs1.Add(node.Inputs[k]);
                if (node.Seed != null) needs1.Add(new ItemStack(node.Seed, 1)); // a plot's seed: one per crop (Game.Farm.cs)
                foreach (var input in needs1)
                {
                    var line = Ui.Div("row", "node-need");
                    line.Add(ItemIcon.Make(content.Item(input.ItemId), input.ItemId, "icon-small"));
                    line.Add(Ui.Text(input.Count + " ×", "node-need-count"));
                    line.Add(WikiLinks.Item(content, input.ItemId, "node-need-name"));
                    var have = Ui.Text("", "node-need-have");
                    haveLabels.Add(have); haveItems.Add(input.ItemId); haveNeed.Add(input.Count);
                    line.Add(have);
                    needList.Add(line);
                }
                if (node.Pyre != null)
                {
                    offeringText = Ui.Text("", "node-need", "pyre-offering");
                    needList.Add(offeringText);
                }
                return needs;
            }

            /// <param name="save">False: the caller saves once after folding many (<see cref="Settings.SaveFolds"/>).</param>
            public void SetFolded(bool folded, bool save = true)
            {
                if (Root.ClassListContains("folded") != folded) FoldMotion.Morph(Root, () => ApplyFolded(folded));
                if (save) Settings.SetOpen(foldKey, !folded);
                else Settings.SetOpenUnsaved(foldKey, !folded);
            }

            void ApplyFolded(bool folded)
            {
                Root.EnableInClassList("folded", folded);
                // The sprite's size is inline (Art.Sprite), so USS can't shrink it.
                int px = folded ? Art.Px1 : Art.Px3;
                sprite.style.width = px;
                sprite.style.height = px;
            }

            /// <summary>Chop/strike wobble, on every completed action and click.</summary>
            public void Hit() { Ui.Pulse(sprite, "chop", 0.09f); }

            /// <summary>Shown open for a jump to it (not saved: the player's fold stays as it was next time).</summary>
            public void Unfold() { if (Root.ClassListContains("folded")) ApplyFolded(false); }

            /// <summary>The "just opened" glow and bounce, for a jump to this card.</summary>
            public void Flash()
            {
                Root.AddToClassList("just-unlocked");
                Ui.Pulse(Root, "unlock-bounce", 0.18f);
                var r = Root;
                UiRoot.After(2.5f, () => r.RemoveFromClassList("just-unlocked"));
            }

            /// <summary>Thieving fail: red flash and a "-N" (Stature lost) that floats up from the card.</summary>
            public void Caught(int damage)
            {
                Ui.Pulse(Root, "caught", 0.35f);
                Ui.FloatUp(Root, Ui.Text(damage > 0 ? "Caught! −" + damage : "Caught!", "caught-pop"), "caught-pop-rise", 1.1f);
            }

            /// <param name="statsChanged">Level, upgrades or other stats changed: rebuild the lock and speed/odds line.</param>
            /// <param name="sa">The current skill action, if any.</param>
            /// <param name="foremanAt">Where the skill's foreman is gathering now, or null.</param>
            public void Refresh(SkillState ss, bool statsChanged, SkillAction sa, NodeDef foremanAt)
            {
                var game = panel.game;
                // Level or rank only change with statsChanged: work the lock out then, not every frame.
                if (statsChanged || !lockKnown)
                {
                    bool wasLocked = lockKnown && lockReason != null;
                    lockKnown = true;
                    lockReason = game.NodeLockReason(Node);
                    // Just opened (a level-up, or a rank): the card glows and bounces once, so the new thing is seen.
                    if (wasLocked && lockReason == null && !game.IsSimulating)
                    {
                        Root.AddToClassList("just-unlocked");
                        Ui.Pulse(Root, "unlock-bounce", 0.18f);
                        var r = Root;
                        UiRoot.After(2.5f, () => r.RemoveFromClassList("just-unlocked"));
                    }
                    var needRank = Ranks.Needed(game.Content, Node);
                    RankLocked = lockReason != null && needRank != null && lockReason == Ranks.Lock(game.Content, needRank);
                    // A rank lock shows the claim strip (RankClaimStrip) in place of the lock text.
                    Root.EnableInClassList("rank-locked", RankLocked);
                    if (lockReason != null) Ui.SetText(lockText, lockReason.Replace("Requires " + game.Content.Skill(Node.SkillId).Name + " level", "Requires level"));
                }
                bool locked = lockReason != null;
                if (rankMark != null) rankMark.Refresh();
                // During the tutorial a locked node isn't shown at all (it appears when it opens), nor are the rocks
                // First Day doesn't use (Mining shows only copper). Nor is a hidden node until its map tile is charted.
                Root.EnableInClassList("tutorial-hidden", (locked && Tutorial.Active(game.State)) || Tutorial.HidesNode(game.Content, game.State, Node.Id)
                    || !Cartography.Known(game.State, Node));
                if (Node.Plot)
                {
                    RefreshPlot(ss, statsChanged, locked);
                    return;
                }
                bool active = sa != null && sa.Node == Node;
                bool canAfford = game.HasInputs(Node);
                if (offeringText != null) RefreshOffering();

                Root.EnableInClassList("locked", locked);
                Root.EnableInClassList("active", active);
                Root.EnableInClassList("short", !locked && !canAfford);
                bool wanted = Tutorial.Wants(game.Content, game.State, Node.Id, null);
                Root.EnableInClassList("tutorial-target", wanted);
                // GameScreen's guide glows it; in a folded group it glows the group's header first (NodeGroup.Refresh).
                var group = Root.parent != null ? Root.parent.parent : null;
                bool shut = group != null && group.ClassListContains("node-group") && !group.ClassListContains("open");
                Root.EnableInClassList("tutorial-guide", !shut && Tutorial.Guides(game.Content, game.State, Node.Id, null));
                Ui.Show(lockText, locked);
                timer.Set(active ? sa.Progress01 : 0);
                bool stunned = active && sa.StunLeft > 0;
                Root.EnableInClassList("stunned", stunned);
                // Text only when the shown tenth of a second changes, not every frame.
                // The skill's foreman gathers here while you're elsewhere.
                bool foreman = !active && foremanAt == Node;
                Root.EnableInClassList("foreman", foreman);
                long tenths = stunned ? (long)Math.Ceiling(sa.StunLeft * 10) : active ? -1 : foreman ? -3 : -2;
                // Quest nodes count up to their step's goal: "QUEST 120/450".
                long questDone = quest != null ? Quests.StepDone(game.State, quest) : -1;
                if (new Stamp().Add(tenths).Add(questDone).Changed(ref statusStamp))
                {
                    var step = quest != null ? Quests.Current(game.State, quest) : null;
                    string q = step != null && step.Node == Node ? "QUEST " + questDone + "/" + step.Goal : null;
                    SetStatus(stunned ? (sa.KnockedOut ? "KNOCKED OUT " : "STUNNED ") + (tenths / 10.0).ToString("0.0") + "s"
                        : q != null ? (active ? "WORKING · " : "") + q
                        : active ? (bait != null ? "HUNTING" : drawRow != null ? "DRAWING" : "WORKING") : foreman ? game.Content.Skill(Node.SkillId).ForemanTitle.ToUpperInvariant() : "");
                }

                RefreshProficiency(ss, statsChanged);
                RefreshHave();
                if (wellBar != null) RefreshWell();
                if (drawRow != null && statsChanged)
                {
                    double more = locked ? 0 : game.SurgeBonus(Node);
                    drawRow.EnableInClassList("on", more > 0);
                    Ui.SetText(drawSurge, more > 0 ? "+" + Format.Percent(more) : "");
                }
                if (bait != null) bait.Refresh();
                if (settleText != null) RefreshSettle(ss, statsChanged, active ? sa : null);
            }

            /// <summary>"10% faster  ·  more in 42s" while you stay, what staying gives otherwise; the timer follows it.</summary>
            void RefreshSettle(SkillState ss, bool statsChanged, SkillAction sa)
            {
                double next = sa != null ? Settling.SecondsToNext(sa.Stayed) : 0;
                int bonus = sa != null ? (int)Math.Round(sa.SettleBonus * 100) : -1;
                int left = double.IsInfinity(next) ? -1 : (int)Math.Ceiling(next);
                if (new Stamp().Add(bonus).Add(ss.ProficiencyLevel(Node.Id)).Changed(ref settleSpeedStamp) | statsChanged)
                    timer.SetStats(sa != null ? sa.Duration : panel.game.ActionSeconds(Node), panel.game.XpPerAction(Node));
                if (!new Stamp().Add(bonus).Add(left).Changed(ref settleStamp)) return;
                Ui.SetText(settleText, sa == null ? Settling.Describe() : bonus + "% faster" + (left < 0 ? "  ·  the bees don't mind you" : "  ·  more in " + left + "s"));
            }

            /// <summary>Arcana: the well's store bar and amount, when it changes.</summary>
            void RefreshWell()
            {
                var w = Node.Well;
                double held = panel.game.WellHeld(w);
                if (!new Stamp().Add((long)held).Changed(ref wellStamp)) return;
                wellBar.Set(held / w.Cap);
                wellBar.EnableInClassList("full", held >= w.Cap);
                Ui.SetText(wellText, Format.Whole((long)held) + " / " + Format.Whole((long)w.Cap) + " " + w.Store);
            }

            /// <summary>"◆ WORKING" on the art; hidden when <paramref name="text"/> is empty.</summary>
            void SetStatus(string text)
            {
                Ui.SetText(status, text);
                Ui.Show(statusBox, text.Length > 0);
            }

            /// <summary>Bank counts on the Needs lines (and the picked material chip), when they change.</summary>
            void RefreshHave()
            {
                var game = panel.game;
                if (haveLabels.Count > 0)
                {
                    var picked = game.Material(Node);
                    var have = new Stamp().Add(picked != null ? Node.Materials.IndexOf(picked) : -1);
                    for (int i = 0; i < haveLabels.Count; i++) have = have.Add(game.State.Bank.Count(haveItems[i]));
                    if (have.Changed(ref haveStamp))
                    {
                        for (int i = 0; i < haveLabels.Count; i++)
                            Ui.SetHave(haveLabels[i], game.State.Bank.Count(haveItems[i]), haveNeed[i]);
                        for (int i = 0; i < materialChips.Count; i++)
                            materialChips[i].EnableInClassList("picked", Node.Materials[i] == picked);
                    }
                }
            }

            /// <summary>One action's loot at this proficiency: a plant's junk or a dish's burn chance listed with it.</summary>
            List<Drop> NodeLoot(NodeDef node, int proficiency)
            {
                if (node.SiftsSeeds) return Sifting.Loot(panel.game); // the seeds you can plant now
                if (!node.Burns) return ForageDef.Loot(node, proficiency);
                var g = panel.game;
                return Burning.Loot(node, node.Outputs, Burning.Chance(node, g.State.Skill(node.SkillId).Level, proficiency) * Burning.Kept(g.Content, g.State, node));
            }

            /// <summary>Speed/odds line and proficiency bar (redone when proficiency or the skill's stats change).</summary>
            void RefreshProficiency(SkillState ss, bool statsChanged)
            {
                var game = panel.game;
                int m = ss.ProficiencyLevel(Node.Id);
                bool baited = game.Baited(Node);
                if (new Stamp().Add(m).Add(Node.Theft != null ? game.StealthOn(Node) : 0).Add(baited).Changed(ref proficiencyStamp) | statsChanged)
                {
                    if (settleText == null) timer.SetStats(game.CrewSeconds(Node), game.XpPerAction(Node)); // else RefreshSettle does
                    timer.SetQuick(baited);
                    if (stealthBar != null) RefreshStealth(ss, m);
                    if (doubleMeat != null)
                    {
                        Ui.SetText(doubleMeat, Format.Percent(Butchery.DoubleChance(game.State, Node)) + " chance of double meat");
                        HoverCard.Hint(doubleMeat, Format.Percent(Butchery.StartChance) + " at the recipe's level, +" + Format.Percent(Butchery.PerLevel)
                            + " per Cooking level past it, up to " + Format.Percent(Butchery.MaxChance) + " (level " + Butchery.MaxLevel(Node) + ")."
                            + (Node.Materials.Count > 1 ? " A rare " + game.Content.ItemName(Node.Butchers) + " gives double everything." : ""));
                    }
                    if (Node.Forage != null || Node.Burns || Node.SiftsSeeds)
                    {
                        var loot = NodeLoot(Node, m);
                        if (loot.Count != lootInfos.Count && lootBox != null)
                        {
                            // Sift Weeds: a crop opened (or closed), so the rows change: build the table again in place.
                            lootInfos.Clear();
                            var fresh = LootTable.Make(game.Content, "node:" + Node.Id, loot, lootInfos, Node.RareFind);
                            lootBox.parent.Insert(lootBox.parent.IndexOf(lootBox), fresh);
                            lootBox.RemoveFromHierarchy();
                            lootBox = fresh;
                        }
                        for (int i = 0; i < loot.Count && i < lootInfos.Count; i++) Ui.SetText(lootInfos[i], LootTable.Info(loot[i]));
                    }
                    Ui.SetText(proficiencyText, "Proficiency " + m + (m >= XpTable.MaxLevel ? " (max)" : ""));
                }
                proficiencyBar.Set(ProficiencyCurve.ProgressToNext(ss.GetProficiencyXp(Node.Id)));
            }

            /// <summary>A crop (Game.Farm.cs): how many plots grow it; "+ Plant" while a plot is empty and you could plant
            /// it; without a seed, a red Needs box and where the seed drops. The field itself is <see cref="FarmField"/>.</summary>
            void RefreshOffering()
            {
                var game = panel.game;
                var god = Devotion.Patron(game.Content, game.State);
                var o = god == null ? null : game.Offering(god);
                long held = o == null ? 0 : game.State.Bank.Count(o.ItemId);
                if (!new Stamp().Add(god).Add(o).Add(held).Add((long)game.StatVersion).Changed(ref offeringStamp)) return;
                Ui.SetText(offeringText, god == null ? "Offering: choose a patron god first"
                    : "Offering: 1 × " + game.Content.ItemName(o.ItemId) + " (" + Format.Compact(held) + ")  ·  +" + game.FavorPerBurn(Node).ToString("0.#", System.Globalization.CultureInfo.InvariantCulture) + " favor to " + god.Name);
                offeringText.EnableInClassList("short", held == 0);
            }

            void RefreshPlot(SkillState ss, bool statsChanged, bool locked)
            {
                var game = panel.game;
                bool seeds = game.State.Bank.Has(Node.Seed);
                int growing = locked ? 0 : game.CropsGrowing(Node);
                Root.EnableInClassList("locked", locked);
                Root.EnableInClassList("short", !locked && !seeds);
                Root.EnableInClassList("active", growing > 0);
                Ui.Show(lockText, locked);
                Ui.Show(plantBtn, !locked && seeds && game.FirstEmptyPlot(Node) >= 0);
                Ui.Show(plotHint, !locked && !seeds);
                timer.Set(0);
                if (new Stamp().Add(growing).Changed(ref statusStamp))
                    SetStatus(growing == 0 ? "" : growing == 1 ? "GROWING" : "GROWING ×" + growing);
                RefreshProficiency(ss, statsChanged);
                RefreshHave();
            }
        }
    }
}
