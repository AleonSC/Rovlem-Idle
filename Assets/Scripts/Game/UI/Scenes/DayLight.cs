using System;
using System.Collections.Generic;
using UnityEngine;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The time of day and how it looks (mockups/day-night, mockups/day-night-fishing): four looks (night, dawn, day,
    /// dusk) blended between key hours, and each scene's drawn colours (<see cref="Spec"/>). The clock is
    /// <see cref="Settings.DayNight"/>: the device's time, or a game day of 24 minutes (one hour a minute). Used by
    /// <see cref="DayNight"/> (the work scene) and SkillPanel (Fishing's underwater backdrop). Display only.
    /// </summary>
    public static class DayLight
    {
        public const int Night = 0, Dawn = 1, Day = 2, Dusk = 3;
        /// <summary>Hour of day and the look it has; blended between neighbours.</summary>
        static readonly float[] KeyHours = { 0f, 4.5f, 6f, 8f, 17f, 18.75f, 20.5f, 24f };
        static readonly int[] KeyLooks = { Night, Night, Dawn, Day, Day, Dusk, Night, Night };
        static readonly DateTime Epoch = new DateTime(2025, 1, 1, 0, 0, 0, DateTimeKind.Utc);

        // Per look (night, dawn, day, dusk).
        /// <summary>The sky's four bands, top to horizon.</summary>
        public static readonly string[][] Sky =
        {
            new[] { "#0c1020", "#10152a", "#151b33", "#1b223c" },
            new[] { "#3b3f78", "#7a5c92", "#d0848a", "#f2b27a" },
            new[] { "#4f86c6", "#6a9fd6", "#8fbbe2", "#bcd8ec" },
            new[] { "#2a2858", "#6b3a6e", "#c25a5a", "#f09050" },
        };
        /// <summary>Multiplied into the worker, the target and the pet.</summary>
        public static readonly Color[] Tint = { new Color(0.5f, 0.55f, 0.72f), new Color(0.95f, 0.82f, 0.8f), new Color(1f, 1f, 1f), new Color(1f, 0.76f, 0.64f) };
        public static readonly float[] Stars = { 1f, 0.15f, 0f, 0.1f }, Flies = { 1f, 0f, 0f, 0.3f };
        /// <summary>Graded scenes (no colour list of their own): land and water are multiplied by these, and the water
        /// takes <see cref="Reflect"/> of the low sky band.</summary>
        public static readonly Vector3[] Land = { new Vector3(0.55f, 0.6f, 0.85f), new Vector3(0.95f, 0.85f, 0.9f), new Vector3(1.55f, 1.6f, 1.5f), new Vector3(1f, 0.8f, 0.75f) };
        public static readonly Vector3[] Water = { new Vector3(0.5f, 0.6f, 0.9f), new Vector3(0.95f, 0.9f, 0.95f), new Vector3(1.4f, 1.5f, 1.55f), new Vector3(0.8f, 0.7f, 0.95f) };
        public static readonly float[] Reflect = { 0.05f, 0.3f, 0.12f, 0.3f };
        /// <summary>Fishing's underwater backdrop: its tint, and the light from the surface (colour and strength at the top).</summary>
        public static readonly Color[] Under = { new Color(0.33f, 0.42f, 0.68f), new Color(0.85f, 0.76f, 0.8f), new Color(1f, 1f, 1f), new Color(0.78f, 0.6f, 0.6f) };
        public static readonly Color[] Glow =
        {
            new Color(120 / 255f, 150 / 255f, 220 / 255f, 0.10f), new Color(1f, 170 / 255f, 130 / 255f, 0.16f),
            new Color(1f, 246 / 255f, 200 / 255f, 0.16f), new Color(1f, 140 / 255f, 90 / 255f, 0.18f),
        };

        /// <summary>
        /// A scene's backdrop as drawn (Tools/ArtGen anim.py): its 4 sky band colours, then either its land colours with
        /// a colour per look (<see cref="LandLooks"/>) or its water colours (graded with <see cref="Water"/>); any other
        /// colour (wildflowers, the pier) is graded with <see cref="Land"/>. <see cref="Hide"/>: colours drawn into the sky (a moon) that
        /// become sky again; <see cref="PathToWater"/>: its see-through pixels (the moon's path) become water again.
        /// </summary>
        public sealed class Spec
        {
            public string[] Sky, LandColours, WaterColours, Hide;
            public string[][] LandLooks;
            public bool PathToWater;
            /// <summary>Per look, in place of <see cref="Land"/> and <see cref="Water"/> (with DayLift): for a scene drawn in
            /// daylight colours (Sailing's bars), which by day stay as drawn.</summary>
            public Vector3[] LandGrade, WaterGrade;
            /// <summary>Graded land is multiplied by this much more at dawn, by day and at dusk (not at night): for a
            /// backdrop drawn dark (a moonlit tree) so it still reads as day.</summary>
            public float DayLift = 1f;
            /// <summary>Art rows: where the sun and moon set, how high they climb; stars above StarRows.</summary>
            public int Horizon, Rise, StarRows;
            public int FlyCount; public float FlyTop, FlyBottom, FlyBob;
            /// <summary>The sun's or moon's path on the water, art rows (0: none).</summary>
            public int GlintTop, GlintBottom;
        }

        /// <summary>Each tree's own work scene (Anim/bg_&lt;tree&gt;, Tools/ArtGen tree_scenes.py): its drawn sky bands, the
        /// moon drawn into it, and its daytime lift. Keep in step with tree_scenes.THEMES (anim.py build checks).</summary>
        static readonly Dictionary<string, Spec> Trees = new Dictionary<string, Spec>
        {
            { "tree_normal", Forest(new[] { "#4a6a8a", "#5a7a94", "#7a96a8", "#9ab0b4" }, "#fff4c8", 1f) },
            { "tree_birch", Forest(new[] { "#6a8eb0", "#7a9eba", "#9ab8c8", "#bcd0d0" }, "#fff8d8", 1f) },
            { "tree_oak", Forest(new[] { "#3a5a7a", "#4a6a84", "#6a8494", "#8aa09c" }, "#ffeec0", 1f) },
            { "tree_royal_oak", Forest(new[] { "#5a4a6a", "#8a6070", "#c08060", "#e0a860" }, "#ffe080", 1f) },
            { "tree_willow", Forest(new[] { "#4a5a6a", "#56686e", "#687a76", "#7a8a7a" }, null, 1f) },
            { "tree_hickory", Forest(new[] { "#4a6890", "#6e86a0", "#a8a898", "#dcc88c" }, null, 1f) },
            { "tree_silverbark", Forest(new[] { "#141c2c", "#1a2436", "#202c40", "#28364a" }, "#e8f0ff", 1.7f) },
            { "tree_maple", Forest(new[] { "#4a3a5a", "#7a5060", "#b0705a", "#d89a5a" }, null, 1f) },
            { "tree_mahogany", Forest(new[] { "#3e7488", "#569094", "#84ae9c", "#bccca4" }, null, 1f) },
            { "tree_yew", Forest(new[] { "#1c2430", "#202a34", "#24303a", "#28363e" }, null, 1.6f) },
            { "tree_old_growth_yew", Forest(new[] { "#141c22", "#18222a", "#1c2830", "#202e34" }, null, 1.6f) },
            { "tree_ebony", Forest(new[] { "#4a2c50", "#7c3450", "#bc5444", "#ec9450" }, null, 1f) },
            { "tree_ironwood", Forest(new[] { "#3a4250", "#464e5a", "#565e68", "#6a7078" }, null, 1.3f) },
            { "tree_elderwood", Forest(new[] { "#1a1428", "#221a34", "#2a2040", "#34284c" }, "#e8d8ff", 1.8f) },
            { "tree_driftwood_cove", Forest(new[] { "#4a80ac", "#669aba", "#8ab4c4", "#b0cac8" }, null, 1f) },
        };

        /// <summary>Each Foraging plant's own work scene (Anim/bg_&lt;node&gt;, Tools/ArtGen forage_bars.py): its drawn sky
        /// bands and daytime lift, as <see cref="Trees"/>. Keep in step with forage_bars.BARS (anim.py build checks).</summary>
        static readonly Dictionary<string, Spec> Plants = new Dictionary<string, Spec>
        {
            { "flax_patch", Forest(new[] { "#4a6a8c", "#5a7a98", "#7a96ac", "#98b0bc" }, null, 1f) },
            { "berry_bush", Forest(new[] { "#4a5a80", "#6a6a8a", "#9a8090", "#c0a090" }, null, 1f) },
            { "cotton_bush", Forest(new[] { "#4a6488", "#5a7494", "#7a90a6", "#a0aeb4" }, null, 1f) },
            { "nesting_hedge", Forest(new[] { "#4e6690", "#6a7a9a", "#9a90a0", "#c8b0a4" }, null, 1f) },
            { "henhouse", Forest(new[] { "#486a90", "#58789a", "#7690a8", "#96aab6" }, null, 1f) },
            { "mushroom_ring", Forest(new[] { "#1e2a26", "#222e2a", "#26342e", "#2a3a32" }, null, 1.5f) },
            { "flax_field", Forest(new[] { "#466890", "#56789c", "#7494ae", "#94aebe" }, null, 1f) },
            { "sunfruit_bush", Forest(new[] { "#5a4a6a", "#8a5a6a", "#c07a62", "#e8a868" }, null, 1f) },
            { "cliffside_nests", Forest(new[] { "#44648a", "#547496", "#7290aa", "#90aaba" }, null, 1f) },
            { "marsh_herb_beds", Forest(new[] { "#3e4c5a", "#4c5a64", "#66706e", "#828a7a" }, null, 1.1f) },
            { "glowcap_hollow", Forest(new[] { "#101820", "#121c24", "#142028", "#16242c" }, null, 1.6f) },
            { "silverbark_thicket", Forest(new[] { "#3a4454", "#46505e", "#56606c", "#6a7480" }, null, 1.2f) },
            { "starbloom_glade", Forest(new[] { "#0c0e24", "#10122c", "#141834", "#1a1e3e" }, null, 1.7f) },
            { "wild_hive", Forest(new[] { "#4c6a92", "#64809c", "#8c9aa0", "#c4b494" }, null, 1f) },
            { "thistle_patch", Forest(new[] { "#4c6c98", "#6482a4", "#94a0ac", "#c8b8a4" }, null, 1f) },
            { "lotus_pond", Forest(new[] { "#5a6a98", "#8084a8", "#b096a4", "#d8b09c" }, null, 1f) },
            { "moth_cocoons", Forest(new[] { "#30204a", "#3a2654", "#442c5c", "#4e3264" }, null, 1.4f) },
            { "nightbloom_dell", Forest(new[] { "#0a1830", "#0e2038", "#122a42", "#18344c" }, null, 1.7f) },
            { "rift_cocoons", Forest(new[] { "#120e30", "#18123c", "#201848", "#2a1e58" }, null, 1.7f) },
        };

        static Spec Forest(string[] sky, string moon, float dayLift)
        {
            return new Spec
            {
                Sky = sky, Hide = moon != null ? new[] { moon } : null, DayLift = dayLift, // the land is graded (DayLight.Land)
                Horizon = 30, Rise = 26, StarRows = 17, FlyCount = 9, FlyTop = 27, FlyBottom = 38, FlyBob = 3,
            };
        }

        /// <summary>Sailing's bars (Anim/bg_sailing and each voyage's bg_&lt;node&gt;, Tools/ArtGen anim.py): their drawn sky
        /// bands and water. Drawn in daylight colours: graded by <see cref="DaylitGrade"/>. Keep in step with anim.py
        /// (its build checks).</summary>
        static readonly Dictionary<string, Spec> Seas = new Dictionary<string, Spec>
        {
            { "sailing", Sea(new[] { "#2a3a5a", "#4a4a6a", "#8a5a62", "#d08a5a" }, new[] { "#2a5a80", "#4a80a8", "#3f7298", "#376890", "#30608a" }, 24, 38) },
            { "crew_ferry", Sea(new[] { "#5a8ac8", "#6a9ad0", "#8ab4dc", "#a8c8e4" }, new[] { "#2f6f9a", "#d8ecf4", "#4a8ab4" }, 0, 0) },
            { "crew_fishing_boat", Sea(new[] { "#5a6470", "#6a7480", "#7e8892", "#949ca4" }, new[] { "#3a5a6a", "#b8c4cc", "#5a7a8a" }, 0, 0) },
            { "crew_merchant_ship", Sea(new[] { "#2a3a5a", "#4a4a6a", "#8a5a62", "#d08a5a" }, new[] { "#2a5a80", "#a8c8d8", "#4a80a8" }, 0, 0) },
            { "sail_coastal_run", Sea(new[] { "#3a5a8a", "#5a7aa8", "#8aa8c8", "#c8d8e0" }, new[] { "#2f6a92", "#4a88b0", "#245a80" }, 24, 44) },
            { "sail_chart_waters", Sea(new[] { "#3a5a8a", "#5a7aa8", "#8aa8c8", "#c8d8e0" }, new[] { "#2f6a92", "#4a88b0", "#245a80" }, 24, 44) },
            { "sail_island_hop", Sea(new[] { "#2a7ab0", "#4a9ac8", "#7ab8d8", "#bfe0e8" }, new[] { "#2a9aa8", "#5ac0c8", "#1f8090" }, 24, 44) },
            { "sail_river_trade", Sea(new[] { "#4a6a9a", "#6a8ab8", "#9ab8d0", "#d0dcd8" }, new[] { "#3a6a62", "#5a8a7a", "#2f5a52" }, 24, 44) },
            { "sail_trade_route", Sea(new[] { "#3a6aa8", "#5a8ac0", "#8ab0d0", "#d8e4e8" }, new[] { "#2a6390", "#4a88b0", "#1f5078" }, 24, 44) },
            { "sail_far_isles", Sea(new[] { "#4a5a8a", "#7a7aa8", "#b89ab8", "#e8c8c0" }, new[] { "#2f8a98", "#5ab0b8", "#22707e" }, 24, 44) },
            { "sail_edge_of_map", Sea(new[] { "#1a1e2a", "#252a38", "#30364a", "#3c4258" }, new[] { "#1f3a52", "#3a5a78", "#152a3e" }, 24, 44) },
            { "sail_firmament", Sea(new[] { "#070b1c", "#0c1630", "#16244a", "#243a6a" }, new[] { "#16324c", "#2c5c7c", "#0f2438" }, 24, 44) },
        };

        /// <summary>A scene drawn in daylight colours: by day as drawn, cooler and darker at night, warm at dawn and dusk (as <see cref="Tint"/>).</summary>
        static readonly Vector3[] DaylitGrade = { new Vector3(0.5f, 0.55f, 0.72f), new Vector3(0.95f, 0.82f, 0.8f), new Vector3(1f, 1f, 1f), new Vector3(1f, 0.76f, 0.64f) };

        static Spec Sea(string[] sky, string[] water, int glintTop, int glintBottom)
        {
            return new Spec
            {
                Sky = sky, WaterColours = water, LandGrade = DaylitGrade, WaterGrade = DaylitGrade,
                Horizon = 22, Rise = 18, StarRows = 15, GlintTop = glintTop, GlintBottom = glintBottom,
            };
        }

        /// <summary>A scene's spec by skill id, or by node id for a node with its own work scene (a tree, a voyage, a plant); null: none.</summary>
        public static Spec SpecFor(string skillId)
        {
            Spec tree;
            if (skillId != null && Trees.TryGetValue(skillId, out tree)) return tree;
            if (skillId != null && Seas.TryGetValue(skillId, out tree)) return tree;
            if (skillId != null && Plants.TryGetValue(skillId, out tree)) return tree;
            if (skillId == "woodcutting")
                return new Spec
                {
                    Sky = new[] { "#232b38", "#28323f", "#2e3946", "#35404b" },
                    LandColours = new[] { "#1f2e29", "#2a3a34", "#57803d", "#3b5a2c", "#e8d47a", "#33261b" }, // pines, hills, grass top, grass, flowers, dirt
                    LandLooks = new[]
                    {
                        new[] { "#121c1c", "#18241f", "#2e4a33", "#213726", "#6a6a5a", "#1c1612" },
                        new[] { "#2c3348", "#3d4450", "#6f8a55", "#4e6640", "#e8c890", "#4a3428" },
                        new[] { "#3f6e58", "#50805e", "#6ea84a", "#4c7c36", "#f2dc78", "#6a4a2e" },
                        new[] { "#2a2232", "#382a34", "#5e6a40", "#44482e", "#d8a868", "#3e2a20" },
                    },
                    Horizon = 30, Rise = 26, StarRows = 17, FlyCount = 9, FlyTop = 27, FlyBottom = 38, FlyBob = 3,
                };
            if (skillId == "foraging")
                return new Spec
                {
                    Sky = new[] { "#3a3a52", "#4a4458", "#6a5260", "#8a6a62" },
                    LandColours = new[] { "#2f3f34", "#4a6a3a", "#557a3e", "#6f9a4a", "#8ab25a", "#3a2e22" }, // far trees, meadow, grass, grass light, grass bright, dirt
                    LandLooks = new[]
                    {
                        new[] { "#141e1c", "#22382a", "#284030", "#304e36", "#3a5a3e", "#1c1612" },
                        new[] { "#2e3546", "#5a6e48", "#62784c", "#74895a", "#8a9a68", "#4a3428" },
                        new[] { "#43705a", "#5e9442", "#68a446", "#80c052", "#9cd666", "#6a4a2e" },
                        new[] { "#2b2333", "#4e5438", "#56603c", "#687244", "#7e8650", "#3e2a20" },
                    },
                    Horizon = 26, Rise = 22, StarRows = 16, FlyCount = 9, FlyTop = 30, FlyBottom = 40, FlyBob = 3,
                };
            if (skillId == "fishing")
                return new Spec
                {
                    Sky = new[] { "#2b3550", "#3a4260", "#59506a", "#8a6670" },
                    WaterColours = new[] { "#6a8aa4", "#3a5c78", "#5a80a0", "#2f5470", "#43688a", "#294a66", "#3b6080", "#23405a", "#4a7090" },
                    Hide = new[] { "#f2e6c4", "#d8caa4" }, PathToWater = true,
                    Horizon = 24, Rise = 22, StarRows = 16, FlyCount = 7, FlyTop = 34, FlyBottom = 40, FlyBob = 2,
                    GlintTop = 27, GlintBottom = 41,
                };
            return null;
        }

        /// <summary>The hour shown now (0..24) for a <see cref="Settings.DayNight"/> mode.</summary>
        public static double HourNow(int mode)
        {
            if (mode == Settings.DayNightGameCycle) return (DateTime.UtcNow - Epoch).TotalMinutes % 24.0;
            return DateTime.Now.TimeOfDay.TotalHours;
        }

        /// <summary>When the sun rises and sets (the moon the other way round), for every scene's sky.</summary>
        public const float SunUp = 5.5f, SunDown = 19.5f;

        /// <summary>The hour shown now and the two looks it falls between (<see cref="Blend"/>); day and night off:
        /// noon, all Day. Every scene that follows the time of day asks this.</summary>
        public static float LookNow(out int a, out int b, out float t)
        {
            a = b = Day;
            t = 0f;
            int mode = Settings.DayNight;
            if (mode == Settings.DayNightOff) return 12f;
            float hour = (float)HourNow(mode);
            Blend(hour, out a, out b, out t);
            return hour;
        }

        /// <summary>Where a sun or moon is on its arc at <paramref name="hour"/>: up at <paramref name="up"/>, down at
        /// <paramref name="down"/> (may pass 24), rising on the right of a <paramref name="sceneW"/>-wide scene and
        /// setting on the left, peaking <paramref name="horizon"/> − 14 above <paramref name="horizon"/> + 4, never
        /// nearer the sides than <paramref name="margin"/>. Whole scene px. False while it is down.</summary>
        public static bool OrbAt(float hour, float up, float down, float sceneW, float horizon, out float x, out float y, float margin = 40f)
        {
            float h = hour < up ? hour + 24f : hour;
            float t = (h - up) / (down - up);
            x = y = 0f;
            if (t < 0f || t > 1f) return false;
            x = Mathf.Round(Mathf.Lerp(sceneW - margin, margin, t));
            y = Mathf.Round(horizon + 4 - Mathf.Sin(Mathf.PI * t) * (horizon - 14));
            return true;
        }

        /// <summary>The two looks <paramref name="hour"/> falls between, and how far it is from a to b (0..1).</summary>
        public static void Blend(float hour, out int a, out int b, out float t)
        {
            int k = 0;
            while (k < KeyHours.Length - 2 && KeyHours[k + 1] <= hour) k++;
            t = Mathf.Clamp01((hour - KeyHours[k]) / (KeyHours[k + 1] - KeyHours[k]));
            a = KeyLooks[k];
            b = KeyLooks[k + 1];
        }

        /// <summary>Fishing's underwater lighting now: false when day and night are off (shown as drawn).</summary>
        public static bool Underwater(out Color tint, out Color glow)
        {
            tint = Color.white;
            glow = Color.clear;
            if (Settings.DayNight == Settings.DayNightOff) return false;
            int a, b; float t;
            LookNow(out a, out b, out t);
            tint = Color.Lerp(Under[a], Under[b], t);
            glow = Color.Lerp(Glow[a], Glow[b], t);
            return true;
        }

        public static Color32 Hex(string h)
        {
            return new Color32(Convert.ToByte(h.Substring(1, 2), 16), Convert.ToByte(h.Substring(3, 2), 16), Convert.ToByte(h.Substring(5, 2), 16), 255);
        }
    }
}
