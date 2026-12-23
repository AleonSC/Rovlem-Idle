using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The player's character at home: walks in from the left when a room is shown, wanders about its floor (in front of the
    /// furniture and behind it) and stops to look around, turning to watch the pointer. While a piece is held they stop
    /// wandering and hurry out of its way. Clips: Anim/player_walk (facing right, mirrored to walk left) and
    /// player_look_none (standing), dressed like every player sprite (PlayerLook). Display only, on UI time.
    /// </summary>
    public sealed partial class HomePanel
    {
        /// <summary>In art px: walking and dodging speed a second; the figure's half width; where the figure's centre
        /// sits in its 48 px frame (facing right); how far from the room's sides they keep.</summary>
        const float HeroWalk = 22f, HeroDodge = 70f, HeroHalf = 8f, HeroAnchor = 15f, HeroEdge = 12f, HeroFrame = 48f;
        /// <summary>The floor their feet keep to, art px down the room.</summary>
        const float HeroBack = WallH + 24f, HeroFront = RoomH - 5f;

        enum HeroMode { Away, Walk, Idle }

        AnimSprite hero;
        Clip heroWalk, heroStand;
        HeroMode heroMode = HeroMode.Away;
        float heroX, heroY = HeroBack, heroToX, heroToY, heroWait, heroSpeed;
        int heroFace = 1;
        bool heroDodging;
        /// <summary>Where they (and a held floor piece) stand among the room's pieces, front to back; -1: put them there.</summary>
        int heroAt = -1;
        readonly System.Random heroDice = new System.Random();

        void BuildHero()
        {
            hero = new AnimSprite(48, "home-hero");
        }

        /// <summary>Starts the walk in: off the left edge, heading to a spot in the room.</summary>
        void HeroEnter()
        {
            heroX = -HeroHalf;
            heroY = HeroRandom(HeroBack + 10, HeroFront - 20);
            heroAt = -1;
            WalkTo(HeroRandom(40f, 150f), HeroRandom(HeroBack, HeroFront), HeroWalk);
        }

        void WalkTo(float x, float y, float speed)
        {
            heroToX = Mathf.Clamp(x, HeroEdge, RoomW - HeroEdge);
            heroToY = Mathf.Clamp(y, HeroBack, HeroFront);
            heroSpeed = speed;
            heroMode = HeroMode.Walk;
            heroDodging = speed > HeroWalk;
            if (heroWalk != null) hero.Play(heroWalk, heroDodging ? 14f : 7f, true);
        }

        void Stand(float seconds)
        {
            heroMode = HeroMode.Idle;
            heroWait = seconds;
            heroDodging = false;
            if (heroStand != null) hero.Play(heroStand, 2f, true);
        }

        float HeroRandom(float a, float b) { return a + (float)heroDice.NextDouble() * (b - a); }

        /// <summary>Every frame from Refresh: moves the character and stands them among the room's pieces.</summary>
        void TickHero(float dt)
        {
            if (heroWalk == null) heroWalk = Clip.Load("player_walk");
            if (heroStand == null) heroStand = Clip.Load("player_look_none");
            bool there = heroWalk != null && heroStand != null && !Ruins && IsOpen(roomId);
            Ui.Show(hero, there);
            if (there)
            {
                if (heroMode == HeroMode.Away) HeroEnter();
                if (heldId != null) Dodge();
                if (heroMode == HeroMode.Walk) Step(dt);
                else Idle(dt);
                hero.Tick(dt);
                float anchor = heroFace > 0 ? HeroAnchor : HeroFrame - HeroAnchor; // mirrored about the frame's middle
                Put(hero, heroX - anchor, heroY - HeroFrame, HeroFrame, HeroFrame);
                hero.style.scale = new Scale(new Vector2(heroFace, 1f));
            }
            StandAmong(there);
        }

        void Step(float dt)
        {
            float dx = heroToX - heroX, dy = heroToY - heroY, far = Mathf.Sqrt(dx * dx + dy * dy), step = heroSpeed * dt;
            if (Mathf.Abs(dx) > 1f) heroFace = dx > 0 ? 1 : -1;
            if (far <= step) { heroX = heroToX; heroY = heroToY; Stand(heroDodging ? 1.5f : HeroRandom(2f, 6f)); return; }
            heroX += dx / far * step;
            heroY += dy / far * step;
        }

        void Idle(float dt)
        {
            float x = float.IsNaN(pointerX) ? float.NaN : ArtX(pointerX) - ViewOf(roomId).X;
            bool watched = x >= 0 && x <= RoomW;
            if (watched && Mathf.Abs(x - heroX) > 3f) heroFace = x > heroX ? 1 : -1;
            heroWait -= dt * (watched ? 0.6f : 1f);
            if (heroWait > 0) return;
            if (heldId != null) { heroWait = 1f; return; }
            if (heroDice.NextDouble() < 0.25) { heroFace = -heroFace; Stand(HeroRandom(1.5f, 3f)); return; } // a look round
            float toX = heroX, toY = heroY;
            for (int i = 0; i < 6 && Mathf.Abs(toX - heroX) + Mathf.Abs(toY - heroY) < 40f; i++) { toX = HeroRandom(HeroEdge, RoomW - HeroEdge); toY = HeroRandom(HeroBack, HeroFront); }
            WalkTo(toX, toY, HeroWalk);
        }

        /// <summary>Hurries to the nearer side of the held piece that has room, when they're in its way.</summary>
        void Dodge()
        {
            var f = Home.Def(game.Content, heldId);
            if (f == null || f.Kind == FurnitureKind.Wall || f.Kind == FurnitureKind.Rug) return;
            float left = heldCol * Cell - 6f, right = (heldCol + f.Width) * Cell + 6f, feet = (heldRow + 1) * Cell;
            float x = heroDodging ? heroToX : heroX, y = heroDodging ? heroToY : heroY;
            if (x + HeroHalf <= left || x - HeroHalf >= right || Mathf.Abs(y - feet) > 26f) return;
            float toLeft = left - HeroHalf - 2f, toRight = right + HeroHalf + 2f;
            bool leftOk = toLeft >= HeroEdge, rightOk = toRight <= RoomW - HeroEdge;
            WalkTo(!leftOk ? toRight : !rightOk ? toLeft : heroX - toLeft <= toRight - heroX ? toLeft : toRight, heroY, HeroDodge);
        }

        /// <summary>Puts the character, and a held floor piece, in front of the pieces behind them and behind those in front.</summary>
        void StandAmong(bool there)
        {
            var v = ViewOf(roomId);
            var f = heldPiece != null ? Home.Def(game.Content, heldId) : null;
            bool held = f != null && f.Kind == FurnitureKind.Floor;
            float feet = (heldRow + 1) * Cell - 0.5f;
            int h = 0, p = 0;
            foreach (var kv in v.Standing) { if (there && kv.Key <= heroY) h++; if (held && kv.Key <= feet) p++; }
            bool front = held && feet > heroY; // the held piece is in front of the character
            int at = h * 1000 + p * 2 + (front ? 1 : 0);
            if (at == heroAt) return;
            heroAt = at;
            hero.RemoveFromHierarchy();
            if (held) heldPiece.RemoveFromHierarchy();
            if (there) v.Up.Insert(h, hero);
            if (held) v.Up.Insert(p + (there && (h < p || h == p && front) ? 1 : 0), heldPiece);
        }
    }
}
