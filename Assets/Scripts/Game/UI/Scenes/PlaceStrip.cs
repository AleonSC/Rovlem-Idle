using UnityEngine.UIElements;
using Lemrov.Save;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// A small window on the place a profile's adventurer works at, for their slot on the title screen: the same living strip as
    /// the work scene's (<see cref="FarmStripSky"/>, <see cref="MineStrip"/>) in the hour's light, 2 px to a pixel, cropped to the
    /// slot by the USS (profile.uss "place-strip"). Resting, fighting or somewhere without a strip: the keep's bricks.
    /// Display only; <see cref="ProfileScreen"/> keeps one per profile, so rebuilding the slots doesn't load it again.
    /// </summary>
    public sealed class PlaceStrip
    {
        public readonly VisualElement Root = Ui.Div("place-strip");
        readonly VisualElement land = Ui.Div("place-view"), rock = Ui.Div("place-view"); // the strip's whole 72 rows
        FarmStripSky sky;
        MineStrip mine;
        bool living, mining;

        public PlaceStrip()
        {
            Root.pickingMode = land.pickingMode = rock.pickingMode = PickingMode.Ignore;
            Root.Add(land);
            Root.Add(rock);
        }

        public void Show(GameContent content, ProfileSummary p)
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
            Root.EnableInClassList("wall", !living && !mining);
        }

        public void Tick(float dt)
        {
            if (Settings.ReduceMotion) dt = 0f;
            if (living) sky.Tick(dt);
            if (mining) mine.Tick(dt);
        }
    }
}
