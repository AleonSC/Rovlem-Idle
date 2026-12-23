using System.Collections.Generic;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// How far a dungeon run is, over the fight's top centre (<see cref="CombatScene"/>): "RUN 3", a ◆ per fight (won gold,
    /// the one you're in ringed), then the boss and the chest the run ends at. Below the boss's Slayer level the boss is
    /// a shadow and the chest the small one. Hidden outside dungeons.
    /// </summary>
    public sealed class DungeonTrack : Panel
    {
        readonly Game game;
        readonly Label title;
        readonly VisualElement fights, boss, bossArt, chest;
        readonly List<VisualElement> gems = new List<VisualElement>();
        DungeonDef built;
        long stamp;

        public DungeonTrack(Game game) : base("dungeon-track")
        {
            this.game = game;
            title = Banner.Tag("", "small", "dungeon-track-title");
            Root.Add(title);
            var row = Ui.Div("row", "dungeon-track-row");
            fights = Ui.Div("row", "dungeon-track-fights");
            row.Add(fights);
            row.Add(Ui.Div("dungeon-track-link"));
            boss = Ui.Div("dungeon-track-boss");
            bossArt = Art.Slot(0, "dungeon-track-art");
            boss.Add(bossArt);
            row.Add(boss);
            row.Add(Ui.Div("dungeon-track-link"));
            chest = Art.Slot(0, "dungeon-track-art", "dungeon-track-chest");
            row.Add(chest);
            Root.Add(row);
            Root.pickingMode = PickingMode.Ignore;
            Ui.Show(Root, false);
        }

        public override void Refresh() { Refresh(game.CurrentAction as CombatAction); }

        public void Refresh(CombatAction fight)
        {
            var d = fight != null ? fight.Dungeon : null;
            bool open = d != null && Dungeons.BossOpen(game.State, d);
            if (!new Stamp().Add(d).Add(open).Add(fight != null ? (long)fight.Fight : -2).Add(fight != null ? (long)fight.Runs : 0).Add(fight != null && fight.MonsterAlive)
                .Add(fight != null && fight.OpenedChest != null).Changed(ref stamp)) return;
            Ui.Show(Root, d != null);
            if (d == null) return;
            if (d != built) Build(d);
            // Between runs (the chest just opened) the whole track is gold; a fight won counts at once, before the next foe is in.
            bool cleared = fight.OpenedChest != null;
            int at = cleared ? d.Fights.Count + 1 : fight.Fight;
            bool won = !cleared && !fight.MonsterAlive && fight.Kills > 0;
            Ui.SetText(title, cleared ? "CLEARED" : "RUN " + (fight.Runs + 1));
            for (int i = 0; i < gems.Count; i++)
            {
                gems[i].EnableInClassList("won", i < at || i == at && won);
                gems[i].EnableInClassList("now", i == at && !won);
            }
            boss.EnableInClassList("shut", !open);
            boss.EnableInClassList("now", open && at == d.Fights.Count);
            boss.EnableInClassList("won", open && cleared);
            chest.EnableInClassList("won", cleared);
            Art.Set(chest, Art.Load("Ui", open ? "dungeon_chest" : "dungeon_chest_small"));
        }

        void Build(DungeonDef d)
        {
            built = d;
            fights.Clear();
            gems.Clear();
            foreach (var _ in d.Fights)
            {
                var g = Banner.Gem("dungeon-track-gem");
                gems.Add(g);
                fights.Add(g);
            }
            Art.Set(bossArt, Art.Monster(d.BossId));
        }

        /// <summary>The run's chest opens: it bounces.</summary>
        public void OpenChest() { Ui.Pulse(chest, "streak-pop", 0.15f); }
    }
}
