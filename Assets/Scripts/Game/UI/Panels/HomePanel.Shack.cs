using System;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    // The Abandoned Shack (Shack.cs): before it's found the Home panel says where it is; while it's in ruins it stands
    // alone on the hill, its room showing the repairs done, and the side window's place takes a card with the four repairs
    // (Construction's first recipes).
    public sealed partial class HomePanel
    {
        VisualElement shackCard;
        Carousel shackSteps;
        Label shackKicker, shackNote;
        Button shackGo;

        VisualElement BuildShackCard()
        {
            shackCard = Banner.Card("map-drawer", "home-drawer", "home-shack-card");
            shackCard.Add(Banner.Kicker("◆ THE ABANDONED SHACK ◆", out shackKicker, "home-shack-kicker"));
            shackNote = Ui.Text("", "home-shack-note");
            shackCard.Add(shackNote);
            shackSteps = new Carousel("home-shack-steps"); // upright, the steps may not all fit
            shackCard.Add(shackSteps);
            shackGo = Ui.Btn("", GoShack, "btn-primary", "home-shack-go");
            shackCard.Add(Banner.Ribbon(shackGo, "home-shack-ribbon"));
            return shackCard;
        }

        /// <summary>Not found: open Cartography; in ruins: open Construction.</summary>
        void GoShack()
        {
            if (select == null) return;
            select(Shack.Learned(game.State) ? Home.SkillId : Cartography.SkillId);
        }

        /// <summary>The shack's card in the side window's place while it isn't the Hall yet; the side window once it is.</summary>
        void BuildShack()
        {
            var s = game.State;
            bool learned = Shack.Learned(s), ruins = Ruins;
            if (ruins) open = false;
            if (stage.ClassListContains("drawer-open") != (open || ruins)) FitStage(true);
            Ui.Show(shackCard, ruins);
            Ui.Show(drawer, open);
            if (!ruins) return;
            shackSteps.Content.Clear();
            if (!learned)
            {
                var poi = game.Content.Poi(Shack.PoiId);
                int lvl = poi != null ? poi.Level : ContentDb.ShackLevel;
                Ui.SetText(pieceCount, "No home yet");
                Ui.SetText(shackKicker, "◆ SOMEWHERE OUT THERE ◆");
                Ui.SetText(shackNote, "An empty shack waits in the fields north-west of camp. Find it on the Cartography map and claim it: "
                    + "it becomes your home, and you learn Construction.");
                int have = s.Skill(Cartography.SkillId).Level;
                Step(1, "Reach Cartography level " + lvl, "you are level " + have, have >= lvl, have < lvl);
                bool found = poi != null && Cartography.PoiFound(s, poi);
                Step(2, "Chart the fields north-west of camp", poi != null ? "the shack is on tile " + (WorldMap.Col(poi.Tile) - WorldMap.HomeCol) + "," + (WorldMap.Row(poi.Tile) - WorldMap.HomeRow) : "", found, have >= lvl && !found);
                Step(3, "Explore the Abandoned Shack", "claim it and learn Construction", false, found);
                Ui.SetText(shackGo, "Open Cartography");
                return;
            }
            Ui.SetText(pieceCount, "Abandoned Shack · " + s.ShackRepairs + " of " + Shack.RepairCount + " repairs");
            Ui.SetText(shackKicker, "◆ REPAIR THE SHACK ◆");
            Ui.SetText(shackNote, "Construction's first recipes fix it up, once each and in order. After the last, it becomes your Hall and you can furnish it.");
            var con = game.Content.Skill(Home.SkillId);
            for (int i = 0; i < Shack.RepairIds.Length; i++)
            {
                var n = con != null ? con.Node(Shack.RepairIds[i]) : null;
                if (n == null) continue;
                var parts = new System.Collections.Generic.List<string>();
                foreach (var inp in n.Inputs) parts.Add(inp.Count + " " + game.Content.ItemName(inp.ItemId));
                Step(i + 1, n.Name + " (Construction " + n.LevelRequired + ")", string.Join(", ", parts.ToArray()), s.ShackRepairs > i, s.ShackRepairs == i);
            }
            Ui.SetText(shackGo, "Open Construction");
        }

        void Step(int n, string title, string sub, bool done, bool now)
        {
            var row = Ui.Div("row", "home-shack-step");
            row.EnableInClassList("done", done);
            row.EnableInClassList("now", now);
            row.Add(Ui.Text(n.ToString(), "home-shack-num"));
            var col = Ui.Div("home-shack-col");
            col.Add(Ui.Text(title, "home-shack-title"));
            if (!string.IsNullOrEmpty(sub)) col.Add(Ui.Text(sub, "dim", "small"));
            row.Add(col);
            if (done) row.Add(Banner.Tag("DONE", "home-shack-done"));
            shackSteps.Add(row);
        }

        /// <summary>The Hall's art: the shack for the repairs done while it's in ruins.</summary>
        string HallArt()
        {
            int repairs = Shack.Stage(game.State);
            return repairs >= 0 ? "room_shack_" + repairs : "room_" + Home.Hall;
        }
    }
}
