using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The Home (Home.cs), opened from the sidebar's Activity section: your house cut open on its hill, one picture you
    /// drag and zoom like the map (HomePanel.Stage.cs), under a header strip with the rooms as tabs and the Furnish
    /// button. Furnish, or a click on any piece, opens the side window (HomePanel.Drawer.cs): the picked piece with what
    /// it can do (place, move, turn, take down, build, hang ribbons), over the list of all furniture, wallpapers and
    /// floors. A piece is placed by picking it and clicking a spot, or by dragging it there (HomePanel.Hold.cs). Your
    /// character walks about the room shown (HomePanel.Hero.cs). Before the Abandoned Shack is repaired the side window is
    /// its card (HomePanel.Shack.cs). mockups/home-window.
    /// </summary>
    public sealed partial class HomePanel : Panel
    {
        readonly Game game;
        readonly Toasts toasts;
        /// <summary>Opens a sidebar panel by key (the shack card's Open Cartography / Open Construction).</summary>
        readonly Action<string> select;
        readonly VisualElement tabs, who;
        readonly Label pieceCount;
        readonly Button furnishBtn;
        string roomId = Home.Hall;
        /// <summary>The side window is open (never in the ruins: the shack's card takes its place).</summary>
        bool open;
        bool portrait;
        long houseStamp = -1, drawerStamp = -1;
        /// <summary>Rebuild the rooms and the header, or only the side window, on the next Refresh.</summary>
        bool dirty = true, drawerDirty = true;

        public HomePanel(Game game, Toasts toasts, Action<string> select) : base("panel", "home-panel")
        {
            this.game = game;
            this.toasts = toasts;
            this.select = select;

            var head = Banner.Card("home-head");
            head.Add(Banner.Frame(Art.Sprite(Art.Skill("home"), 0, "Home"), "home-head-frame"));
            who = Ui.Div("home-head-who");
            who.Add(Ui.Text("HOME", "home-head-title"));
            pieceCount = Ui.Text("", "home-head-sub");
            who.Add(pieceCount);
            head.Add(who);
            tabs = Ui.Div("row", "home-tabs");
            head.Add(tabs);
            head.Add(Ui.Div("home-fill"));
            furnishBtn = Ui.Btn("FURNISH", ToggleDrawer, "btn-primary", "home-furnish");
            head.Add(furnishBtn);
            Root.Add(head);
            Root.Add(BuildStage());
            BindDrag();
        }

        /// <summary>The Shack isn't the Hall yet: nothing to furnish.</summary>
        bool Ruins { get { return !Shack.Repaired(game.State); } }

        public override void OnShow()
        {
            dirty = drawerDirty = true;
            heroMode = HeroMode.Away; // the character walks in again
        }

        public override void OnHide()
        {
            CancelDrag();
            pointers.Clear();
            LetGo();
            if (open) ToggleDrawer();
        }

        public override void SetPortrait(bool p)
        {
            portrait = p;
            viewSet = false; // fit the room again
            dirty = drawerDirty = true;
        }

        /// <summary>Escape (Android's back): lets go of a held piece, else shuts the side window.</summary>
        public override bool Back()
        {
            if (heldId != null) { LetGo(); return true; }
            if (!open) return false;
            ToggleDrawer();
            return true;
        }

        public override void Refresh()
        {
            var st = game.State;
            if (new Stamp().Add(game.HomeVersion).Add(st.PoisExplored.Count).Add(st.MapCharted.Count)
                .Add(st.Skill(Cartography.SkillId).Level).Changed(ref houseStamp)) dirty = true; // the last three: the shack card's steps
            if (dirty)
            {
                dirty = false;
                drawerDirty = true;
                var rooms = Home.OpenRooms(game.Content, st);
                if (Ruins || !rooms.Contains(roomId) && show != Show.Room)
                {
                    if (roomId != Home.Hall) { roomId = Home.Hall; heroMode = HeroMode.Away; FitRoom(); }
                }
                BuildHead(rooms);
                BuildHouse(rooms);
                BuildShack();
            }
            if (open && (DrawerStamp().Changed(ref drawerStamp) || drawerDirty)) { drawerDirty = false; BuildDrawer(); }
            if (open) TickDrawer();
            RefreshCaption();
            TickHero(Mathf.Min(Time.unscaledDeltaTime, 0.1f));
            TickGlow();
        }

        void ToggleDrawer()
        {
            if (!open && Ruins) return;
            open = !open;
            LetGo();
            picked = null;
            show = Show.None;
            if (open && !IsOpen(roomId)) show = Show.Room;
            FitStage(true);
            dirty = true;
        }

        void OpenDrawer() { if (!open) ToggleDrawer(); }

        bool IsOpen(string id) { return Home.IsOpen(game.Content, game.State, id); }

        /// <summary>Goes to a room: the camera fits it; a locked one shows its door in the side window.</summary>
        void Go(string id)
        {
            if (Ruins) return;
            LetGo();
            if (roomId != id) heroMode = HeroMode.Away;
            roomId = id;
            if (!IsOpen(id)) { OpenDrawer(); show = Show.Room; picked = null; }
            else if (show == Show.Room || show == Show.Piece) { show = Show.None; picked = null; }
            FitRoom();
            dirty = true;
        }

        // ---------------------------------------------------------------- header

        void BuildHead(HashSet<string> rooms)
        {
            int hung = Home.HungRibbons(game.State).Count;
            if (!Ruins) Ui.SetText(pieceCount, Plural(game.State.Home.PieceCount, "piece") + "  ·  " + Plural(hung, "ribbon"));
            HoverCard.Hint(who, Ruins ? "" : RibbonHint());
            Ui.SetText(furnishBtn, open ? "DONE" : "FURNISH");
            Ui.Show(furnishBtn, !Ruins);
            Ui.Show(tabs, !Ruins);
            Root.EnableInClassList("home-ruins", Ruins);
            tabs.Clear();
            foreach (var r in Home.Rooms)
            {
                var id = r.Id;
                bool isOpen = rooms.Contains(id);
                var t = Ui.Btn("", () => Go(id), "tab", "home-tab");
                if (!isOpen) t.Add(Art.Sprite(Art.Load("Ui", "lock"), 0, "Locked", "home-tab-lock"));
                t.Add(Ui.Text(r.Name, "home-tab-name"));
                t.EnableInClassList("selected", id == roomId);
                t.EnableInClassList("locked", !isOpen);
                if (!isOpen) HoverCard.Hint(t, "Place a " + game.Content.ItemName(r.Door) + " to open the " + r.Name + ".");
                tabs.Add(t);
            }
        }

        /// <summary>What the house gives: each hung ribbon's bonus.</summary>
        string RibbonHint()
        {
            var hung = Home.HungRibbons(game.State);
            if (hung.Count == 0) return "Hang a monster's ribbon on a Ribbon Board for more damage against it. Ribbons drop rarely in fights.";
            var lines = new List<string>();
            foreach (var id in hung)
            {
                var m = RibbonMonster(id);
                if (m != null) lines.Add("+" + Format.Percent(Home.RibbonBonus(game.Content, game.State, m)) + " damage against the " + m.Name);
            }
            return string.Join("\n", lines.ToArray());
        }

        MonsterDef RibbonMonster(string ribbonId)
        {
            var it = game.Content.Item(ribbonId);
            return it != null && it.RibbonOf != null ? game.Content.Monster(it.RibbonOf) : null;
        }

        static string Plural(long n, string word) { return Format.Whole(n) + " " + word + (n == 1 ? "" : "s"); }
    }
}
