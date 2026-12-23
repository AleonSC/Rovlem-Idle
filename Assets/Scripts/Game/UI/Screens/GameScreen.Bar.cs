using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    // The skill bar's side in landscape (Settings.SkillBar): the same sidebar on the left or right, or along the bottom
    // with a tab per section and the picked section's entries as cards beside the profile and the Gains tray. The
    // looks are classes on the screen (game-screen.uss, "Skill bar on another side"):
    //   nav-at-right, nav-at-bottom   the side
    //   nav-shut                      collapsed (icons only), on any side
    //   nav-cards                     at the bottom and not collapsed: tabs and cards
    //   nav-two                       the cards take two lines (SkillBarFit)
    public sealed partial class GameScreen : Panel
    {
        /// <summary>One section of the skill bar: its folding group and, at the bottom, its tab.</summary>
        sealed class BarSection
        {
            public string Title;
            /// <summary>The group (its head folds it at the sides) and the entries' box inside it.</summary>
            public VisualElement Group, Body;
            public Button Tab;
            public readonly List<NavItem> Items = new List<NavItem>();
            /// <summary>Entries the tutorial has opened (<see cref="RefreshReach"/>).</summary>
            public int Shown;
        }

        readonly List<BarSection> sections = new List<BarSection>();
        /// <summary>The section whose cards show at the bottom: the open page's, until another tab is clicked.</summary>
        BarSection picked;
        /// <summary>The sidebar's parts: profile and queue; tabs and list; the Gains tray's place.</summary>
        VisualElement navLead, navMain, navDock, navTabs;
        Button collapseButton;
        VisualElement collapseIcon, expandIcon;
        /// <summary>The side the bar is laid out for (a Settings.Bar… value; -1: not yet). Portrait hides the bar and keeps it as on the left.</summary>
        int barSide = -1;
        long fitStamp;
        /// <summary>An entry to scroll to once its section has been laid out.</summary>
        NavItem reveal;
        int revealFrame;

        bool BarAtBottom { get { return barSide == Settings.BarBottom; } }
        bool BarShut { get { return sidebar.ClassListContains("collapsed"); } }
        /// <summary>At the bottom with its tabs and cards, not collapsed to icons.</summary>
        bool BarCards { get { return BarAtBottom && !BarShut; } }

        /// <summary>A section of the bar with its tab; <see cref="AddNav"/> fills it.</summary>
        BarSection AddSection(string title, string key)
        {
            var body = NavGroup(carousel.Content, title, key);
            var s = new BarSection { Title = title, Body = body, Group = GroupOf(body) };
            s.Tab = Ui.Btn("", () => PickSection(s, null), "tab", "nav-tab");
            s.Tab.Add(Ui.Text(title.ToUpperInvariant(), "nav-tab-label"));
            s.Tab.Add(NewDot());
            navTabs.Add(s.Tab);
            sections.Add(s);
            return s;
        }

        /// <summary>Follows the setting and the orientation. Every frame (it does nothing while they hold still).</summary>
        void RefreshBar()
        {
            int side = portrait ? Settings.BarLeft : Settings.SkillBar;
            if (side != barSide) PlaceBar(side);
            gainTray.BarRows = !BarCards ? 0 : Root.ClassListContains("nav-two") ? 3 : 2;
            RefreshFoot();
            if (game == null || !BarCards) return;
            foreach (var s in sections)
            {
                bool news = false, active = false;
                foreach (var n in s.Items)
                {
                    news |= n.Root.ClassListContains("fresh") || n.Root.ClassListContains("rank-ready") || n.Root.ClassListContains("has-new");
                    active |= n.Root.ClassListContains("active");
                }
                s.Tab.EnableInClassList("fresh", news);
                s.Tab.EnableInClassList("active", active);
            }
            FitCards();
            if (reveal != null && Time.frameCount > revealFrame + 1)
            {
                carousel.ScrollIntoView(reveal.Root);
                reveal = null;
            }
        }

        float foot;
        const float ToastGap = 18f; // as .toasts in USS

        /// <summary>Toasts and the achievement plaque stand on a bottom bar (and the First Day strip over it), whatever its height.</summary>
        void RefreshFoot()
        {
            float now = BarAtBottom ? content.parent.layout.height - content.layout.yMax : 0f;
            if (float.IsNaN(now) || now == foot) return;
            foot = now;
            if (foot > 0f)
            {
                toasts.Root.style.bottom = foot + ToastGap;
                achievementFx.Root.style.bottom = foot;
            }
            else
            {
                toasts.Root.style.bottom = StyleKeyword.Null;
                achievementFx.Root.style.bottom = StyleKeyword.Null;
            }
        }

        /// <summary>Moves the bar: last in the body for the right and the bottom (so its profile menu opens over the page),
        /// first for the left. The rest is USS, but for what changes parents.</summary>
        void PlaceBar(int side)
        {
            barSide = side;
            FinishSwap(); // the page was being laid out for the other side
            Root.EnableInClassList("nav-at-right", side == Settings.BarRight);
            Root.EnableInClassList("nav-at-bottom", side == Settings.BarBottom);
            if (side == Settings.BarLeft) sidebar.SendToBack(); else sidebar.BringToFront();
            // The hide and show buttons: by the profile and atop the rail at the sides, at the far end of a bottom bar.
            if (side == Settings.BarBottom)
            {
                sidebar.Add(collapseButton);
                sidebar.Add(sidebarExpand);
            }
            else
            {
                sidebarHead.Add(collapseButton);
                navLead.Insert(0, sidebarExpand);
            }
            Art.Set(collapseIcon, Art.Load("Ui", side == Settings.BarBottom ? "chevron_down" : side == Settings.BarRight ? "chevron_right" : "chevron_left"));
            Art.Set(expandIcon, Art.Load("Ui", side == Settings.BarBottom ? "chevron_up" : side == Settings.BarRight ? "chevron_left" : "chevron_right"));
            carousel.SetHorizontal(side == Settings.BarBottom);
            foreach (var s in sections) foreach (var n in s.Items) n.PlaceLevel(side == Settings.BarBottom);
            if (tracker != null) PlaceTracker();
            RefreshBarLook();
        }

        /// <summary>After the side, the picked section or collapsed changed.</summary>
        void RefreshBarLook()
        {
            bool cards = BarCards;
            Root.EnableInClassList("nav-shut", BarShut);
            Root.EnableInClassList("nav-cards", cards);
            foreach (var s in sections)
            {
                s.Tab.EnableInClassList("selected", s == picked);
                s.Group.EnableInClassList("nav-off", cards && s != picked);
            }
            fitStamp = 0;
            if (cards) { FitCards(); return; }
            Root.RemoveFromClassList("nav-two");
            foreach (var s in sections)
            {
                s.Body.style.width = StyleKeyword.Null;
                foreach (var n in s.Items) n.Root.style.width = StyleKeyword.Null;
            }
        }

        /// <summary>Sizes the picked section's cards to the room there is, on one line or two.</summary>
        void FitCards()
        {
            float view = carousel.layout.width;
            if (picked == null || float.IsNaN(view) || view <= 0) return;
            int fullest = 0;
            foreach (var s in sections) fullest = Mathf.Max(fullest, s.Shown);
            if (!new Stamp().Add((double)view).Add(fullest).Add(picked.Shown).Add(picked).Changed(ref fitStamp)) return;
            var fit = SkillBarFit.For(view, fullest, picked.Shown);
            Root.EnableInClassList("nav-two", fit.Lines == 2);
            picked.Body.style.width = fit.Total;
            foreach (var n in picked.Items) n.Root.style.width = fit.Width;
        }

        /// <summary>Shows a section's cards, scrolled to <paramref name="to"/> if it is given.</summary>
        void PickSection(BarSection s, NavItem to)
        {
            if (s != picked)
            {
                picked = s;
                if (BarAtBottom) carousel.ScrollToStart();
                RefreshBarLook();
            }
            reveal = BarCards ? to : null;
            revealFrame = Time.frameCount;
        }

        /// <summary>The section an entry is in, or null (Settings, Appearance and the queue have none).</summary>
        BarSection SectionOf(string navKey)
        {
            foreach (var s in sections)
                foreach (var n in s.Items)
                    if (n.Key == navKey) return s;
            return null;
        }

        /// <summary>After the reach check: tabs without entries hide, and one of them never stays picked.</summary>
        void RefreshTabs()
        {
            BarSection first = null;
            foreach (var s in sections)
            {
                Ui.Show(s.Tab, s.Shown > 0);
                if (first == null && s.Shown > 0) first = s;
            }
            if (first != null && (picked == null || picked.Shown == 0)) PickSection(first, null);
        }

        /// <summary>Where a page's entry is on screen: the entry, or its section's tab while another section shows at the bottom.</summary>
        VisualElement NavSpot(string navKey)
        {
            NavItem item;
            if (!navByKey.TryGetValue(navKey, out item) || item.Root.panel == null) return null;
            var s = SectionOf(navKey);
            return BarCards && s != null && s != picked ? s.Tab : item.Root;
        }
    }
}
