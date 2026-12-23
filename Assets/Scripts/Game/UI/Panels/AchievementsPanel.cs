using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Achievements as a hall of banners (mockups/achievements-layout, option B): one banner per skill on the keep's wall, unrolled
    /// down to the step being worked on; monsters as trophies on shields; the rest as feats (AchievementBoard says what hangs
    /// where). Picking one shows its steps, rewards and dates in the card at the right, with the closest unfinished ones ("Next up")
    /// under it. Portrait: Next up on top of the wall, and a pick opens its card as a popup.
    /// The wall is in AchievementsPanel.Wall.cs, the cards in AchievementsPanel.Card.cs. Checked twice a second.
    /// </summary>
    public sealed partial class AchievementsPanel : Panel
    {
        static readonly string[] TabIcons = { "statistics", "combat", "pets", "shop" }; // as AchievementBoard.Categories

        readonly Game game;
        readonly VisualElement backdrop, headRight, headCol, totals, tabs, body;
        readonly Label doneText, coinsText;
        readonly Bar doneBar;
        readonly Dictionary<string, Label> tabCounts = new Dictionary<string, Label>();
        readonly Dictionary<string, AchievementPage> pages = new Dictionary<string, AchievementPage>();
        /// <summary>The pick on each tab: a banner's id or an achievement's.</summary>
        readonly Dictionary<string, string> picks = new Dictionary<string, string>();
        /// <summary>Each achievement's value this refresh (AchievementDef.Value, read once).</summary>
        readonly Dictionary<AchievementDef, double> values = new Dictionary<AchievementDef, double>();
        string tab = AchievementBoard.Categories[0];
        bool portrait;
        Throttle check;
        long wallStamp, doneStamp;

        /// <summary>A text, and a bar or null, that follow an achievement's value.</summary>
        sealed class Live
        {
            public AchievementDef Def;
            public Bar Bar;
            public Label Text;
            /// <summary>The text says what's left ("1 level"), not how far along ("24 / 25").</summary>
            public bool Left;
            public long Stamp;
        }

        public AchievementsPanel(Game game) : base("panel", "achievements-panel")
        {
            this.game = game;
            foreach (var c in AchievementBoard.Categories) pages[c] = AchievementBoard.Page(game.Content, c);

            backdrop = Ui.Div("achievement-backdrop");
            backdrop.Add(Ui.Div("achievement-backdrop-shade"));
            Ui.NoPicking(backdrop);
            Root.Add(backdrop);

            Root.Add(Banner.Head(Art.Sprite(Art.Skill("achievements"), 0, "Achievements"), "Achievements", out headRight, out headCol));
            // "13 / 218" over a thin bar, and the coins they paid.
            totals = Ui.Div("achievement-totals");
            var done = Ui.Div("achievement-total");
            doneText = Ui.Text("", "achievement-total-num");
            done.Add(doneText);
            done.Add(Ui.Text("/ " + game.Content.AchievementList.Count, "achievement-total-of"));
            doneBar = new Bar("achievement-total-bar", "tone-gold");
            done.Add(doneBar);
            totals.Add(done);
            var coins = Ui.Div("achievement-total");
            coins.Add(Art.Sprite(Art.Item(ItemIds.Coins), 0, "Coins", "achievement-total-icon"));
            coinsText = Ui.Text("", "achievement-total-num");
            coins.Add(coinsText);
            coins.Add(Ui.Text("earned", "achievement-total-of"));
            totals.Add(coins);
            headRight.Add(totals);

            tabs = Ui.Div("achievement-tabs");
            for (int i = 0; i < AchievementBoard.Categories.Length; i++)
            {
                var name = AchievementBoard.Categories[i];
                var b = Ui.Btn("", () => Open(name), "tab", "shop-tab", "achievement-tab"); // the Shop's tabs, one line high
                Banner.Card(b);
                b.Add(Art.Sprite(Art.Skill(TabIcons[i]), 0, name, "shop-tab-icon"));
                b.Add(Ui.Text(name, "shop-tab-label"));
                tabCounts[name] = Ui.Text("", "achievement-tab-count");
                b.Add(tabCounts[name]);
                b.userData = name;
                tabs.Add(b);
            }
            Ui.MarkEnds(tabs);
            Ui.MarkSelected(tabs, tab);
            Root.Add(tabs);

            body = Ui.Div("achievement-body");
            BuildWallView();
            BuildSide();
            Root.Add(body);
        }

        public override void SetPortrait(bool p)
        {
            if (portrait == p) return;
            portrait = p;
            (p ? headCol : headRight).Add(totals);
            Ui.Show(side, !p);
            if (p) scroll.Insert(0, nextCard);
            else side.Add(nextCard);
            wallStamp = nextStamp = 0;
            check.Reset();
        }

        public override void OnShow() { check.Reset(); }

        /// <summary>Goes to a tab, keeping its pick unless a new one is given.</summary>
        void Open(string name, string pick = null)
        {
            if (pick != null) picks[name] = pick;
            if (tab != name) scroll.ScrollToStart();
            tab = name;
            Ui.MarkSelected(tabs, tab);
            wallStamp = 0;
            check.Reset();
        }

        public override void Refresh()
        {
            if (!check.Due(0.5f)) return;
            Ui.Show(backdrop, PageBackdrops.On);
            var st = game.State;
            int done = 0;
            foreach (var a in game.Content.AchievementList)
            {
                values[a] = a.Value(st);
                if (Has(a)) done++;
            }
            double coins = st.Stats.Get(Stat.CoinsFromAchievements);
            if (new Stamp().Add(done).Add(coins).Changed(ref doneStamp))
            {
                Ui.SetText(doneText, done.ToString());
                doneBar.Set((double)done / Math.Max(1, game.Content.AchievementList.Count));
                Ui.SetText(coinsText, Format.Compact(coins));
                foreach (var c in AchievementBoard.Categories)
                {
                    var all = game.Content.AchievementList.FindAll(a => a.Category == c);
                    Ui.SetText(tabCounts[c], all.FindAll(Has).Count + " / " + all.Count);
                }
            }
            RefreshNext();

            // What hangs on the wall changes with an unlock, a monster's first kill, the tab or the room; the rest updates in place.
            var sig = new Stamp().Add(tab).Add(done).Add(portrait).Add(perRow).Add(rungGap);
            foreach (var a in pages[tab].Trophies) sig = sig.Add(values[a] > 0);
            if (sig.Changed(ref wallStamp))
            {
                BuildWall();
                BuildPick();
                return;
            }
            Update(wallLive);
            Update(pickLive);
            UpdateLevel();
        }

        void Update(List<Live> list)
        {
            foreach (var l in list) Update(l);
        }

        void Update(Live l)
        {
            double v = values[l.Def];
            if (!new Stamp().Add(v).Changed(ref l.Stamp)) return;
            if (l.Bar != null) l.Bar.Set(AchievementBoard.Part(l.Def, v));
            Ui.SetText(l.Text, l.Left ? AchievementBoard.Left(l.Def, v) : AchievementBoard.Amount(l.Def, v));
        }

        bool Has(AchievementDef a) { return game.State.Achievements.ContainsKey(a.Id); }

        /// <summary>What picking it picks: its banner, or itself.</summary>
        static string KeyOf(AchievementDef a) { return a.Ladder != null ? a.Ladder.Id : a.Id; }

        /// <summary>Its picture: the monster, or its icon.</summary>
        VisualElement Picture(AchievementDef a, params string[] classes)
        {
            return Art.Sprite(a.MonsterId != null ? Art.Monster(a.MonsterId) : Art.Skill(a.IconId), 0, a.Name, classes);
        }

        /// <summary>Gives <paramref name="e"/>'s cloths and bars its colour: a skill's (set on them, <see cref="Dye"/>), else the
        /// banner's own (achievements.uss .cloth-kills, ...).</summary>
        static string ClothClass(AchievementLadder l) { return l == null || l.SkillId != null ? "cloth-skill" : "cloth-" + l.Id; }

        static VisualElement Dye(VisualElement cloth, string skillId)
        {
            if (skillId != null) cloth.style.unityBackgroundImageTintColor = Theme.Skill(skillId);
            return cloth;
        }
    }
}
