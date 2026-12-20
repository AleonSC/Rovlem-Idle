using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The player's character at home: walks in from the left when the room opens, wanders about and stops to look
    /// around, and turns to watch the pointer while it's over the room (lingering longer then). In Edit mode it stops
    /// wandering and hurries out of the way of the piece being placed or moved (or of the pointer, when nothing is
    /// held), then turns to watch. Clips: Anim/player_walk (facing right, mirrored to walk left) and player_look_none
    /// (standing), dressed like every player sprite (PlayerLook). Display only, on UI time; it never takes a tap
    /// (picking ignored), so the room under it still gets them.
    /// </summary>
    public sealed partial class HomePanel
    {
        /// <summary>In art px: walking and dodging speed a second; the figure's half width; where the figure's centre
        /// sits in its 48 px frame (facing right); how far from the room's ends it keeps.</summary>
        const float HeroWalk = 22f, HeroDodge = 70f, HeroHalf = 8f, HeroAnchor = 15f, HeroEdge = 10f, HeroFrame = 48f;
        /// <summary>Around the pointer in Edit mode with nothing held, art px each side.</summary>
        const float HeroPointerGap = 14f;

        enum HeroMode { Away, Walk, Idle }

        AnimSprite hero;
        Clip heroWalk, heroStand;
        HeroMode heroMode = HeroMode.Away;
        float heroX, heroTarget, heroWait, heroSpeed;
        int heroFace = 1;
        bool heroDodging;
        /// <summary>The pointer over the room, room-local screen px; NaN when it's elsewhere.</summary>
        float pointerX = float.NaN;
        readonly System.Random heroDice = new System.Random();

        void BuildHero()
        {
            hero = new AnimSprite(48, "home-hero");
            hero.style.position = Position.Absolute;
            room.Add(hero); // over the pieces, under the grid and the green / red outline
            room.RegisterCallback<PointerMoveEvent>(e => pointerX = e.localPosition.x);
            room.RegisterCallback<PointerLeaveEvent>(e => pointerX = float.NaN);
        }

        /// <summary>Starts the walk in: off the left edge, heading to a spot in the room.</summary>
        void HeroEnter()
        {
            heroX = -HeroHalf * 2;
            heroDodging = false;
            WalkTo(HeroRandom(30f, 130f), HeroWalk);
        }

        void WalkTo(float x, float speed)
        {
            heroTarget = Mathf.Clamp(x, HeroEdge, RoomW - HeroEdge);
            heroSpeed = speed;
            heroMode = HeroMode.Walk;
            if (heroWalk != null) hero.Play(heroWalk, speed > HeroWalk ? 14f : 7f, true);
        }

        void Stand(float seconds)
        {
            heroMode = HeroMode.Idle;
            heroWait = seconds;
            heroDodging = false;
            if (heroStand != null) hero.Play(heroStand, 2f, true);
        }

        float HeroRandom(float a, float b) { return a + (float)heroDice.NextDouble() * (b - a); }

        /// <summary>Every frame from Refresh: moves the character and lays it out over the room.</summary>
        void TickHero(float dt)
        {
            if (heroWalk == null) heroWalk = Clip.Load("player_walk");
            if (heroStand == null) heroStand = Clip.Load("player_look_none");
            bool show = heroWalk != null && heroStand != null && Shack.Repaired(game.State);
            Ui.Show(hero, show);
            float w = InnerWidth();
            if (!show || w <= 0) return;
            if (heroMode == HeroMode.Away) HeroEnter();
            float px = w / RoomW;
            float pointer = PointerArtX(w);

            float zl, zr;
            if (Danger(pointer, out zl, out zr) && heroX + HeroHalf > zl && heroX - HeroHalf < zr) Dodge(zl, zr);

            if (heroMode == HeroMode.Walk)
            {
                float step = heroSpeed * dt, d = heroTarget - heroX;
                if (Mathf.Abs(d) > 0.5f) heroFace = d > 0 ? 1 : -1;
                if (Mathf.Abs(d) <= step) { heroX = heroTarget; Stand(heroDodging ? 1.5f : HeroRandom(2f, 6f)); }
                else heroX += (d > 0 ? step : -step);
            }
            else
            {
                if (!float.IsNaN(pointer) && Mathf.Abs(pointer - heroX) > 3f) heroFace = pointer > heroX ? 1 : -1; // watch
                // Lingers while watching; in Edit mode it only moves out of the way.
                heroWait -= dt * (float.IsNaN(pointer) ? 1f : 0.3f);
                if (heroWait <= 0 && !editing && !dragging) Wander();
                else if (heroWait <= 0) heroWait = 1f;
            }
            hero.Tick(dt);

            hero.style.width = Mathf.Round(HeroFrame * px);
            hero.style.height = Mathf.Round(HeroFrame * px);
            float anchor = heroFace > 0 ? HeroAnchor : HeroFrame - HeroAnchor; // mirrored about the frame's middle
            hero.style.left = Mathf.Round((heroX - anchor) * px);
            hero.style.top = Mathf.Round(-1f * px); // feet just in front of the floor line
            hero.style.scale = new Scale(new Vector2(heroFace, 1f));
        }

        void Wander()
        {
            float to = heroX;
            for (int i = 0; i < 6 && Mathf.Abs(to - heroX) < 30f; i++) to = HeroRandom(HeroEdge, RoomW - HeroEdge);
            if (heroDice.NextDouble() < 0.25) { heroFace = -heroFace; Stand(HeroRandom(1.5f, 3f)); return; } // a look round
            WalkTo(to, HeroWalk);
        }

        /// <summary>The pointer in art px (NaN off the room): the drag's own while a piece is dragged from the tray.</summary>
        float PointerArtX(float w)
        {
            float x = pointerX;
            if (dragging) x = Inside(room, lastX, lastY) ? lastX - room.worldBound.x : float.NaN;
            return float.IsNaN(x) ? float.NaN : x / w * RoomW;
        }

        /// <summary>Edit mode: the span (art px) the character keeps out of: the held piece's cells where it would go,
        /// or round the pointer when nothing is held.</summary>
        bool Danger(float pointer, out float left, out float right)
        {
            left = right = 0;
            if (!editing || float.IsNaN(pointer)) return false;
            int col;
            string itemId;
            var f = Held(pointer / RoomW * InnerWidth(), out col, out itemId);
            if (f != null)
            {
                left = col * 16f - 4f;
                right = (col + f.Width) * 16f + 4f;
            }
            else
            {
                left = pointer - HeroPointerGap;
                right = pointer + HeroPointerGap;
            }
            return true;
        }

        /// <summary>Hurries to the nearer side of the span that has room (the other side if not).</summary>
        void Dodge(float zl, float zr)
        {
            float toLeft = zl - HeroHalf - 2f, toRight = zr + HeroHalf + 2f;
            bool leftOk = toLeft >= HeroEdge, rightOk = toRight <= RoomW - HeroEdge;
            float to = !leftOk ? toRight : !rightOk ? toLeft : (heroX - toLeft <= toRight - heroX ? toLeft : toRight);
            if (heroMode == HeroMode.Walk && heroDodging && Mathf.Abs(heroTarget - to) < 1f) return; // already on its way
            WalkTo(to, HeroDodge);
            heroDodging = true;
        }
    }
}
