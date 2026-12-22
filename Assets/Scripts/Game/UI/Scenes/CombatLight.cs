using System;
using System.Globalization;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The fight's backdrop in "living light" (Settings.LivingBackdrops; Tools/ArtGen art/living_combat.py): the area as
    /// one 576x72 loop at 2x, centred and repeated sideways (it wraps), over the still strip. Its spec,
    /// Art/BackdropFx "combat_bar_&lt;area&gt;", also lists the light falling on you and on the monster in each frame
    /// ("light" lines), which <see cref="CombatScene"/> tints the fighters with. An area's art loads the first time it
    /// shows with the setting on. Display only: it reads no game state and runs on UI time.
    /// </summary>
    public sealed class CombatLight
    {
        const int Copies = 3, TileW = 1152, TileH = 144; // combat.uss .combat-light is Copies * TileW wide

        /// <summary>The strip: goes over the still backdrop, under the fighters.</summary>
        public readonly VisualElement El = Ui.Div("combat-light");
        readonly AnimSprite[] tiles = new AnimSprite[Copies];
        Clip clip;
        Color[] you, monster;
        float fps, time;
        int shown = -1;

        /// <summary>The light on each fighter now (white while no loop shows).</summary>
        public Color You { get { return Of(you); } }
        public Color Monster { get { return Of(monster); } }

        public CombatLight()
        {
            El.pickingMode = PickingMode.Ignore;
            for (int i = 0; i < Copies; i++)
            {
                tiles[i] = new AnimSprite(TileH, "combat-light-tile");
                tiles[i].style.width = TileW;
                El.Add(tiles[i]);
            }
            Ui.Show(El, false);
        }

        /// <summary>Plays an area's loop (null: none). False when the area has none: the still shows instead.</summary>
        public bool Show(string area)
        {
            clip = null;
            you = monster = null;
            shown = -1;
            var spec = area != null ? Resources.Load<TextAsset>("Art/BackdropFx/combat_bar_" + area) : null;
            if (spec != null) Read(spec.text);
            Ui.Show(El, clip != null);
            Tick(0f);
            return clip != null;
        }

        void Read(string spec)
        {
            int lit = 0;
            foreach (var raw in spec.Split('\n'))
            {
                var p = raw.Trim().Split(' ');
                if (p[0] == "loop" && p.Length >= 7)
                {
                    clip = Clip.LoadGrid("BackdropFx", p[1], int.Parse(p[5]), int.Parse(p[6]));
                    fps = float.Parse(p[4], CultureInfo.InvariantCulture);
                    if (clip == null) return;
                    you = new Color[clip.Count];
                    monster = new Color[clip.Count];
                    for (int i = 0; i < clip.Count; i++) you[i] = monster[i] = Color.white;
                }
                else if (p[0] == "light" && p.Length >= 3 && you != null && lit < you.Length)
                {
                    if (!ColorUtility.TryParseHtmlString(p[1], out you[lit])) you[lit] = Color.white;
                    if (!ColorUtility.TryParseHtmlString(p[2], out monster[lit])) monster[lit] = Color.white;
                    lit++;
                }
            }
        }

        Color Of(Color[] light) { return light != null && shown >= 0 && shown < light.Length ? light[shown] : Color.white; }

        public void Tick(float dt)
        {
            if (clip == null) return;
            time = (time + Math.Min(dt, 0.25f)) % (clip.Count / fps); // back from another panel: carry on, don't jump
            int frame = Math.Min(clip.Count - 1, (int)(time * fps));
            if (frame == shown) return;
            shown = frame;
            foreach (var t in tiles) t.Show(clip, frame);
        }
    }
}
