using System;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// A boat of your own in Sailing's strip (<see cref="WorkScene"/>, <see cref="MenuScene"/>; Tools/ArtGen art/sail_poses.py): the
    /// Skipper's skiff or the Captain's ship. She rocks on the swell, her sails fill as the trip goes on, and when one lands a gust
    /// lifts her bow, a wave breaks on it and the cargo flies aboard (five to a load, then a fresh one). Lying still, her sails hang
    /// slack and only the water laps at her. The sailors are drawn over her, cut off at the rail, and move with the deck
    /// (<see cref="HeaveAt"/>). Display only, on UI time.
    /// </summary>
    public sealed class Boat
    {
        /// <summary>One size of boat, in units (art px): her canvas and waterline, where the cargo lies, and the bow at the waterline
        /// (sail_poses.py CW, SHIP_H, SKIFF_WL, SHIP_WL, SKIFF_HOLD, SHIP_HOLD, LENGTH).</summary>
        public sealed class Kind
        {
            public readonly string Id;
            public readonly int W, H, Waterline, HoldX, HoldY, HoldW, HoldH, Bow;
            public Kind(string id, int w, int h, int waterline, int holdX, int holdY, int holdW, int holdH, int bow)
            { Id = id; W = w; H = h; Waterline = waterline; HoldX = holdX; HoldY = holdY; HoldW = holdW; HoldH = holdH; Bow = bow; }
        }
        public static readonly Kind Skiff = new Kind("skiff", 112, 48, 42, 48, 6, 60, 27, 103);
        public static readonly Kind Ship = new Kind("ship", 332, 72, 66, 124, 20, 62, 33, 300);
        /// <summary>The ship on a phone and the title screen: one mast and the jib.</summary>
        public static readonly Kind SmallShip = new Kind("shipsmall", 204, 72, 66, 124, 20, 62, 33, 172);

        // The sheets' frames, and a sheet's frames to a row (sail_poses.py FILLS, STAGES, FOAM_N, SHEET); the wave on the bow.
        const int Fills = 8, Load = 5, FoamFrames = 14, SheetCols = 4, FoamLeft = 28, FoamUp = 5, FoamH = 12;
        const int SprayN = 10, SprayW = 48, SprayH = 28, SprayX = 20, SprayY = 24, LampsW = 78, CargoPx = 16;
        const float FoamFps = 14f, SprayFps = 12f, GustSeconds = 0.9f, FlySeconds = 0.5f, FlyHigh = 20f;

        /// <summary>The boat; put its bottom left corner where the canvas's goes.</summary>
        public readonly VisualElement Root = Ui.Div("boat");
        readonly VisualElement box = Ui.Div("boat-box"), rock = Ui.Div("boat-rock"); // cut off at the waterline; what rocks
        readonly AnimSprite hull = new AnimSprite(0, "boat-part"), hold = new AnimSprite(0, "boat-part"), lamps = new AnimSprite(0, "boat-part"),
            foam = new AnimSprite(0, "boat-part"), spray = new AnimSprite(0, "boat-part"), cargo = new AnimSprite(0, "boat-part");
        Clip sails, load, wake, rest;
        Kind kind;
        string nodeId;
        float scale;
        int kept, bobShown = int.MinValue, pitchShown = int.MinValue;
        float clock, since = 99f, fly = 99f, bob, pitch;

        /// <param name="clock">Where on the swell she starts, so boats side by side aren't in step.</param>
        public Boat(float clock = 0f)
        {
            this.clock = clock;
            Root.pickingMode = box.pickingMode = rock.pickingMode = PickingMode.Ignore;
            Motion.Dynamic(rock);
            Root.Add(box);
            box.Add(rock);
            rock.Add(hull);
            rock.Add(hold);
            rock.Add(lamps);
            Root.Add(foam);
            Root.Add(spray);
            Root.Add(cargo);
            Ui.Show(spray, false);
            Ui.Show(cargo, false);
        }

        /// <summary>What a node is sailed in on screen: your skiff, your ship, or null (no boat of yours, or no art for it).</summary>
        public static Kind Of(NodeDef node)
        {
            if (node == null || node.SceneVerb != "steer" && node.SceneVerb != "ship") return null;
            var k = node.SceneVerb == "steer" ? Skiff : Ship;
            return Art.Load("Anim", node.Id + "_" + k.Id) != null ? k : null;
        }

        /// <summary>The node's boat at this size and scale; a new node starts with an empty hold.</summary>
        public void Show(string node, Kind k, float s)
        {
            if (node == nodeId && k == kind && s == scale) return;
            if (node != nodeId) { kept = 0; since = fly = 99f; Ui.Show(spray, false); Ui.Show(cargo, false); }
            nodeId = node;
            kind = k;
            scale = s;
            sails = Clip.LoadGrid("Anim", node + "_" + k.Id, Fills, SheetCols);
            load = Clip.LoadGrid("Anim", node + "_hold", Load + 1, Load + 1);
            wake = Clip.LoadGrid("Anim", k.Id + "_wake", FoamFrames, SheetCols);
            rest = Clip.LoadGrid("Anim", k.Id + "_rest", FoamFrames, SheetCols);
            Put(Root, 0, 0, k.W, k.H, false);
            Put(box, 0, 0, k.W, k.Waterline + 1);
            Put(rock, 0, 0, k.W, 2 * k.Waterline); // turns about its middle: the waterline
            Put(hull, 0, 0, k.W, k.H);
            Put(hold, k.HoldX, k.HoldY, k.HoldW, k.HoldH);
            Put(lamps, 0, 0, LampsW, k.H);
            Put(foam, -FoamLeft, k.Waterline - FoamUp, k.W + FoamLeft, FoamH);
            Put(spray, k.Bow - SprayX, k.Waterline - SprayY, SprayW, SprayH);
            Put(cargo, 0, 0, CargoPx, CargoPx);
            Ui.Show(lamps, k != Skiff);
            if (k != Skiff) lamps.Show(Clip.LoadGrid("Anim", "ship_lamps", 1, 1), 0);
            cargo.Show(Clip.Load(node + "_cargo"), 0);
            hull.Show(sails, 0);
            foam.Drop();
            FillHold();
            bobShown = pitchShown = int.MinValue;
        }

        void Put(VisualElement e, int x, int y, int w, int h, bool place = true)
        {
            e.style.width = w * scale;
            e.style.height = h * scale;
            if (!place) return;
            e.style.left = x * scale;
            e.style.top = y * scale;
        }

        void FillHold() { hold.Show(load, kept == 0 ? 0 : (kept - 1) % Load + 1); }

        /// <summary>A trip lands: the gust, and what it paid flies aboard.</summary>
        public void Land(bool pays)
        {
            Gust();
            if (!pays) return;
            if (fly < FlySeconds) FillHold(); // the last one hadn't landed yet
            kept++;
            fly = 0f;
            Ui.Show(cargo, true);
        }

        /// <summary>A gust fills the sails and a wave breaks on the bow.</summary>
        public void Gust()
        {
            since = 0f;
            Ui.Show(spray, true);
            spray.Play(Clip.LoadGrid("Anim", "boat_spray", SprayN, SprayN), SprayFps, false, () => Ui.Show(spray, false));
        }

        /// <param name="progress">How far along the trip is (0-1): the sails fill with it.</param>
        /// <param name="moving">Under way, not lying still.</param>
        public void Tick(float dt, double progress, bool moving)
        {
            if (kind == null) return;
            dt = Math.Min(dt, 0.25f);
            clock = (clock + dt) % 628.3185f; // whole swells (2.1 and 1 a second)
            since += dt;
            float gust = moving ? Mathf.Max(0f, 1f - since / GustSeconds) : 0f, swell = clock * 2.1f;
            pitch = ((moving ? 1.2f : 0.3f) + Mathf.Sin(swell) * (moving ? 1f : 0.6f) + 2.2f * gust) * scale;
            bob = 0.7f * scale * Mathf.Sin(swell + 1f);
            Rock();

            float fill = moving ? Mathf.Max(gust, Mathf.Clamp01((float)progress)) : 0f;
            int level = Math.Min(Fills - 1, (int)(fill * (Fills - 0.01f)));
            if (moving && fill < 0.8f && (int)(clock * 6f) % 2 == 1) level ^= 1; // not full yet: they flap
            hull.Show(sails, level);

            var water = moving ? wake : rest;
            if (foam.Current != water) foam.Play(water, moving ? FoamFps : FoamFps / 2f, true);
            foam.Tick(dt);
            spray.Tick(dt);
            if (fly < FlySeconds) Fly(dt);
        }

        /// <summary>Restyled only when it shows: a px of bob, a tenth of a degree.</summary>
        void Rock()
        {
            int y = Mathf.RoundToInt(bob), turn = Mathf.RoundToInt(Mathf.Atan2(pitch, kind.W * scale / 2f) * Mathf.Rad2Deg * 10f);
            if (y != bobShown) { bobShown = y; Motion.Move(rock, 0f, y); }
            if (turn != pitchShown) { pitchShown = turn; rock.style.rotate = new Rotate(Angle.Degrees(-turn / 10f)); }
        }

        /// <summary>In over the bow, down onto the load.</summary>
        void Fly(float dt)
        {
            fly += dt;
            if (fly >= FlySeconds) { Ui.Show(cargo, false); FillHold(); return; }
            float u = fly / FlySeconds;
            float x = Mathf.Lerp(kind.Bow - 6, kind.HoldX + 4 + (kept - 1) % Load % 4 * 9, u);
            float y = Mathf.Lerp(kind.Waterline - 14, kind.HoldY + 12, u) - FlyHigh * Mathf.Sin(Mathf.PI * u);
            Motion.Move(cargo, Mathf.Round(x) * scale, Mathf.Round(y) * scale);
        }

        /// <summary>How many px lower than at rest the deck is, this many units along her canvas.</summary>
        public int HeaveAt(float x)
        {
            return kind == null ? 0 : Mathf.RoundToInt(bob - pitch * (x - kind.W / 2f) / (kind.W / 2f));
        }

        /// <summary>The hour's light; her own lamps keep theirs.</summary>
        public void Tint(Color c)
        {
            foreach (var e in new[] { hull, hold, foam, spray, cargo }) e.style.unityBackgroundImageTintColor = c;
        }
    }
}
