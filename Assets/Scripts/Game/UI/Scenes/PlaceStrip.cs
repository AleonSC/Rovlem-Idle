using UnityEngine.UIElements;
using Lemrov.Save;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// A small window on the place a profile's adventurer works at, for their slot on the title screen: the same living strip as
    /// the work scene's (<see cref="FarmStripSky"/>, <see cref="MineStrip"/>) in the hour's light, 2 px to a pixel, cropped to the
    /// slot by the USS (profile.uss "place-strip"). Resting, fighting or somewhere without a strip: a piece of the keep's hall
    /// (<see cref="KeepHall"/>).
    /// Display only; <see cref="ProfileScreen"/> keeps one per profile, so rebuilding the slots doesn't load it again.
    /// </summary>
    public sealed class PlaceStrip
    {
        public readonly VisualElement Root = Ui.Div("place-strip");
        readonly VisualElement land = Ui.Div("place-view"), rock = Ui.Div("place-view"); // the strip's whole 72 rows
        readonly VisualElement wall = Ui.Div("living-look");
        readonly int number;
        FarmStripSky sky;
        MineStrip mine;
        KeepHall hall;
        bool living, mining, resting;

        /// <param name="number">Which slot's it is, so neighbours show different pieces of the hall.</param>
        public PlaceStrip(int number)
        {
            this.number = number;
            Root.pickingMode = land.pickingMode = rock.pickingMode = wall.pickingMode = PickingMode.Ignore;
            Root.Add(land);
            Root.Add(rock);
            Root.Add(wall);
        }

        /// <param name="card">For the selected adventurer's card, not a row.</param>
        public void Show(GameContent content, ProfileSummary p, bool card)
        {
            string place = MenuScene.PlaceOf(content, p, out mining);
            living = place != null && !mining;
            if (living && sky == null) sky = FarmStripSky.For(land);
            if (mining && mine == null) mine = MineStrip.For(rock);
            living &= sky != null;
            mining &= mine != null;
            if (living) sky.ShowLand(place);
            if (mining) mine.Show(place);
            Ui.Show(land, living);
            Ui.Show(rock, mining);
            resting = !living && !mining;
            if (resting && hall == null) hall = KeepHall.For(wall, number);
            resting &= hall != null;
            if (resting) hall.Card = card;
            Ui.Show(wall, resting);
        }

        public void Tick(float dt)
        {
            if (Settings.ReduceMotion) dt = 0f;
            if (living) sky.Tick(dt);
            if (mining) mine.Tick(dt);
            if (resting) hall.Tick();
        }
    }
}
