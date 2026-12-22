using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// How a dragged bank item moves (mockups/bank-move, the Float landing); no rules here, <c>BankPanel.Drag</c> does
    /// the moving. The lifted item leans the way it goes and leaves a ◆ trail in its own colours, while the other tiles
    /// slide aside so its own tile, now an empty framed slot, waits where it would land. Dropped, it drifts down like a
    /// feather and a soft ripple runs through the grid (nothing bursts out). Dropped on a tab it tumbles in and the tab
    /// bounces; dropped nowhere it springs back. Tiles only ever move by translate from their slot's laid-out place.
    /// </summary>
    public sealed partial class BankPanel
    {
        /// <summary>A tile on its way to its slot: place (in the grid) and size, each on a spring.</summary>
        sealed class Mover
        {
            public Vector2 Pos, Vel, Target;
            public float Size = 1f, SizeVel, Wait, Ripple;
            public int Index = -1;
            public bool Rest;
        }

        enum Landing { None, Float, Tab, Home }

        const float Step = 1f / 240f, FloatTime = 0.55f, TabTime = 0.42f, HomeTime = 0.32f, BounceTime = 0.38f, FadeTime = 0.16f;
        const float TrailEvery = 15f, TrailTime = 0.55f;
        const int TrailMost = 40;

        /// <summary>Tiles are off their slots or something flies: <see cref="TickMotion"/> has work.</summary>
        bool moving;
        readonly Dictionary<VisualElement, Mover> movers = new Dictionary<VisualElement, Mover>();
        /// <summary>Where each slot of the grid is laid out, in the grid's own pixels.</summary>
        readonly List<Rect> slotRects = new List<Rect>();
        /// <summary>The slot the lifted item would take, and the one it came from.</summary>
        int hole = -1, holeFrom = -1;
        /// <summary>The lifted item (a copy of its tile over the panel) and its glow and shadow.</summary>
        VisualElement ghost, ghostGlow, ghostShadow, slotMark;
        Vector2 ghostAt, ghostVel;
        float ghostSize, ghostSizeVel, ghostLean, trailRun;
        // The drop: what kind, which item, how far along, and where it started from.
        Landing landing;
        string landItem;
        int landTab;
        float landAge, landSize, landLean;
        Vector2 landFrom, landTo;
        // A landed ghost fading over its tile, and a tab bouncing.
        VisualElement fading, bouncing;
        float fadeAge, bounceAge, markAge;

        sealed class TrailSpark { public VisualElement E; public Vector2 At, Vel; public float Age, Size; }
        readonly List<TrailSpark> trail = new List<TrailSpark>();
        readonly List<Color> trailColours = new List<Color>();

        // ---------------- Lift ----------------

        void LiftItem()
        {
            FinishLanding();
            MeasureSlots();
            var tileBox = dragSource.layout;
            hole = holeFrom = ShownTiles.IndexOf(dragSource);
            foreach (var t in ShownTiles) t.AddToClassList("moving");
            moving = true;

            ghost = Motion.Dynamic(Ui.Div("bank-drag-ghost"));
            ghost.pickingMode = PickingMode.Ignore;
            ghost.style.width = tileBox.width;
            ghost.style.height = tileBox.height;
            ghostShadow = Art.Sprite(Art.Load("Ui", "shadow_soft"), 0, "", "bank-ghost-shadow");
            ghostGlow = Art.Sprite(Art.Load("Ui", "glow_soft"), 0, "", "bank-ghost-glow");
            ghost.Add(ghostShadow);
            ghost.Add(ghostGlow);
            var face = Ui.Div("bank-ghost-face");
            face.Add(ItemIcon.Plain(game.Content.Item(dragItem), dragItem, "icon-large"));
            Tile tile;
            if (tiles.TryGet(dragItem, out tile)) face.Add(Ui.Text(tile.Count.text, "item-count"));
            ghost.Add(face);
            Root.Add(ghost);
            slotMark = Motion.Dynamic(Ui.Div("bank-slot-mark"));
            slotMark.pickingMode = PickingMode.Ignore;
            dragSource.Add(slotMark);

            ghostAt = ToRoot(dragSource.worldBound.center);
            ghostVel = Vector2.zero;
            ghostSize = 1f;
            ghostSizeVel = 9f; // pops up as it leaves the slot
            ghostLean = trailRun = markAge = 0;
            FindTrailColours();
            PlaceGhost();
        }

        /// <summary>The brighter pixels of the item's art, or gold if the art can't be read.</summary>
        void FindTrailColours()
        {
            trailColours.Clear();
            var tex = Art.Item(dragItem);
            if (tex == null || !tex.isReadable) return;
            foreach (var p in tex.GetPixels32()) if (p.a > 200 && p.r + p.g + p.b > 170) trailColours.Add(new Color(p.r / 255f, p.g / 255f, p.b / 255f));
        }

        Vector2 ToRoot(Vector2 world)
        {
            var r = Root.worldBound;
            return new Vector2(world.x - r.x, world.y - r.y);
        }

        Vector2 SlotCentre(int i)
        {
            var g = grid.worldBound;
            return ToRoot(new Vector2(g.x + slotRects[i].center.x, g.y + slotRects[i].center.y));
        }

        void MeasureSlots()
        {
            slotRects.Clear();
            foreach (var t in ShownTiles)
            {
                if (float.IsNaN(t.layout.width) || t.layout.width <= 0) break; // not laid out yet
                slotRects.Add(t.layout);
            }
        }

        /// <summary>The slot at a point on screen (the gaps between tiles count as the nearer tile), or -1.</summary>
        int SlotAt(float x, float y)
        {
            var g = grid.worldBound;
            const float Gap = 5f;
            for (int i = 0; i < slotRects.Count; i++)
            {
                var r = slotRects[i];
                float sx = x - g.x, sy = y - g.y;
                if (sx >= r.x - Gap && sx < r.xMax + Gap && sy >= r.y - Gap && sy < r.yMax + Gap) return i;
            }
            return -1;
        }

        // ---------------- Drop ----------------

        /// <summary>Send the ghost to the item's new slot, into a tab (index, -1 for All), or back home.</summary>
        void Land(Landing kind, int tab)
        {
            landing = kind;
            landItem = dragItem;
            landTab = tab;
            landAge = 0;
            landFrom = ghostAt;
            landTo = ghostAt;
            landSize = ghostSize;
            landLean = ghostLean;
            MarkLanding(true);
        }

        /// <summary>Hide (or show again) the landing item's own tile while its ghost is still in the air.</summary>
        void MarkLanding(bool on)
        {
            Tile tile;
            if (landItem != null && tiles.TryGet(landItem, out tile)) tile.Root.EnableInClassList("landing", on);
        }

        VisualElement LandTabButton()
        {
            return landTab < 0 ? allBtn : landTab < customRow.childCount ? customRow[landTab] : null;
        }

        void TickLanding(float dt)
        {
            if (landing == Landing.None) return;
            landAge += dt;
            float k = Mathf.Min(1f, landAge / (landing == Landing.Float ? FloatTime : landing == Landing.Tab ? TabTime : HomeTime));
            float e = Motion.EaseInOut(k);
            // The target is looked up every frame: the grid can scroll and the tabs are rebuilt while it flies.
            if (landing == Landing.Tab)
            {
                var b = LandTabButton();
                if (b != null && b.worldBound.width > 0) landTo = ToRoot(b.worldBound.center);
                float turn = landTo.x > landFrom.x ? 200f : -200f;
                ghostAt = Vector2.LerpUnclamped(landFrom, landTo, e) - new Vector2(0, Mathf.Sin(k * Mathf.PI) * 40f);
                ghostSize = Mathf.Lerp(landSize, 0.15f, e);
                ghostLean = landLean + turn * k;
                ghost.style.opacity = k > 0.85f ? (1f - k) / 0.15f : 1f;
            }
            else
            {
                int at = LandIndex();
                if (at >= 0 && at < slotRects.Count) landTo = SlotCentre(at);
                if (landing == Landing.Float)
                {
                    float sway = Mathf.Sin(k * Mathf.PI * 3f) * (1f - k);
                    ghostAt = Vector2.LerpUnclamped(landFrom, landTo, e) + new Vector2(sway * 12f, -Mathf.Sin(k * Mathf.PI) * 18f);
                    ghostLean = Mathf.Lerp(landLean, Mathf.Sin(k * Mathf.PI * 3f + 0.6f) * 9f * (1f - k), Mathf.Min(1f, k * 5f));
                }
                else
                {
                    ghostAt = Vector2.LerpUnclamped(landFrom, landTo, Motion.BackOut(k));
                    ghostLean = landLean * (1f - k);
                }
                ghostSize = Mathf.Lerp(landSize, 1f, e);
                ghostGlow.style.opacity = 0.5f * (1f - e);
                ghostShadow.style.opacity = 0.75f * (1f - e);
            }
            PlaceGhost();
            if (k >= 1f) FinishLanding();
        }

        int LandIndex()
        {
            Tile tile;
            return landItem != null && tiles.TryGet(landItem, out tile) ? ShownTiles.IndexOf(tile.Root) : -1;
        }

        void FinishLanding()
        {
            if (landing == Landing.None) return;
            var kind = landing;
            MarkLanding(false);
            landing = Landing.None;
            int at = LandIndex();
            landItem = null;
            EndFade();
            if (kind == Landing.Tab)
            {
                ghost.RemoveFromHierarchy();
                Bounce(LandTabButton());
            }
            else { fading = ghost; fadeAge = 0; } // its gold frame melts into the tile under it
            ghost = null;
            if (at < 0 || at >= slotRects.Count) return;
            var landed = MoverOf(ShownTiles[at], at);
            landed.Pos = landed.Target = slotRects[at].position;
            landed.Vel = Vector2.zero;
            landed.Rest = false;
            if (kind == Landing.Tab) landed.Size = 0.1f; // still on show (the All tab): it pops up in its new slot
            else landed.SizeVel = 1.5f;
            if (kind != Landing.Float) return;
            float reach = slotRects[at].width * 5f;
            for (int i = 0; i < ShownTiles.Count && i < slotRects.Count; i++)
            {
                if (i == at) continue;
                float d = Vector2.Distance(slotRects[i].position, slotRects[at].position);
                if (d >= reach) continue;
                var m = MoverOf(ShownTiles[i], i);
                m.Ripple = d / slotRects[at].width * 0.07f;
                m.Rest = false;
            }
        }

        void Bounce(VisualElement tab)
        {
            EndBounce();
            bouncing = tab;
            bounceAge = 0;
        }

        void EndBounce()
        {
            if (bouncing != null) bouncing.style.scale = StyleKeyword.Null;
            bouncing = null;
        }

        void EndFade()
        {
            if (fading != null) fading.RemoveFromHierarchy();
            fading = null;
        }

        // ---------------- Every frame ----------------

        /// <summary>Moves everything one frame; called last in <see cref="Refresh"/>, after a drop has reordered the tiles.</summary>
        void TickMotion()
        {
            if (!moving) return;
            float dt = Mathf.Min(0.04f, Time.unscaledDeltaTime);
            if (dragging && ghost != null) CarryGhost(dt);
            TickLanding(dt);
            TickTrail(dt);
            if (fading != null)
            {
                fadeAge += dt;
                fading.style.opacity = 1f - fadeAge / FadeTime;
                if (fadeAge >= FadeTime) EndFade();
            }
            if (bouncing != null)
            {
                // Squashes flat, stretches tall, settles.
                bounceAge += dt;
                float k = Mathf.Min(1f, bounceAge / BounceTime), wave = Mathf.Sin(k * Mathf.PI * 2f) * (1f - k);
                bouncing.style.scale = new Scale(new Vector2(1f + 0.16f * wave, 1f - 0.3f * wave));
                if (k >= 1f) EndBounce();
            }
            bool busy = MoveTiles(dt);
            if (!busy && !dragging && landing == Landing.None && fading == null && bouncing == null && trail.Count == 0) EndMotion();
        }

        void CarryGhost(float dt)
        {
            bool overTab = dropTarget != null;
            var want = ToRoot(new Vector2(lastX, lastY));
            if (overSlot && hole < slotRects.Count) want += (SlotCentre(hole) - want) * 0.28f; // the slot pulls a little
            float wantSize = overTab ? 0.62f : 1.16f;
            for (float left = dt; left > 0; left -= Step)
            {
                float h = Mathf.Min(left, Step);
                ghostVel += ((want - ghostAt) * 900f - ghostVel * 46f) * h;
                ghostAt += ghostVel * h;
                ghostSizeVel += ((wantSize - ghostSize) * 500f - ghostSizeVel * 24f) * h;
                ghostSize += ghostSizeVel * h;
            }
            ghostLean = Mathf.Lerp(ghostLean, Mathf.Clamp(ghostVel.x * 0.022f, -20f, 20f), 1f - Mathf.Exp(-dt * 14f));
            PlaceGhost();
            markAge += dt;
            slotMark.style.opacity = 0.55f + 0.35f * Mathf.Sin(markAge * Mathf.PI * 2f);
            slotMark.style.rotate = new Rotate(Angle.Degrees(45f + markAge * 72f));

            trailRun += ghostVel.magnitude * dt;
            float spread = ghost.layout.width * 0.3f;
            if (float.IsNaN(spread)) return;
            for (; trailRun > TrailEvery; trailRun -= TrailEvery)
            {
                if (trail.Count >= TrailMost) continue;
                var s = new TrailSpark { E = Motion.Dynamic(Ui.Div("bank-trail")), Size = UnityEngine.Random.Range(0.5f, 1.2f) };
                s.E.pickingMode = PickingMode.Ignore;
                if (trailColours.Count > 0 && UnityEngine.Random.Range(0f, 1f) < 0.7f)
                    s.E.style.backgroundColor = trailColours[UnityEngine.Random.Range(0, trailColours.Count)];
                s.At = ghostAt + new Vector2(UnityEngine.Random.Range(-spread, spread), UnityEngine.Random.Range(-spread, spread));
                s.Vel = ghostVel * -0.06f + new Vector2(0, 10f);
                Root.Insert(Root.IndexOf(ghost), s.E); // under the ghost
                trail.Add(s);
            }
        }

        void PlaceGhost()
        {
            float w = slotRects.Count > 0 ? slotRects[0].width : 82f, h = slotRects.Count > 0 ? slotRects[0].height : 82f;
            Motion.Move(ghost, ghostAt.x - w / 2f, ghostAt.y - h / 2f);
            ghost.style.scale = new Scale(Vector2.one * ghostSize);
            ghost.style.rotate = new Rotate(Angle.Degrees(ghostLean));
        }

        void TickTrail(float dt)
        {
            for (int i = trail.Count - 1; i >= 0; i--)
            {
                var s = trail[i];
                s.Age += dt;
                float k = s.Age / TrailTime;
                if (k >= 1f) { s.E.RemoveFromHierarchy(); trail.RemoveAt(i); continue; }
                s.At += s.Vel * dt;
                Motion.Move(s.E, s.At.x - 4f, s.At.y - 4f);
                s.E.style.scale = new Scale(Vector2.one * (s.Size * (1f - 0.7f * k)));
                s.E.style.opacity = 1f - k * k;
            }
        }

        Mover MoverOf(VisualElement tile, int index)
        {
            Mover m;
            if (!movers.TryGetValue(tile, out m))
            {
                movers[tile] = m = new Mover { Index = index };
                m.Pos = m.Target = slotRects[index].position;
                tile.AddToClassList("moving");
            }
            return m;
        }

        /// <summary>Spring every tile toward its slot (one along from the lifted item's slot on); false once all rest.</summary>
        bool MoveTiles(float dt)
        {
            bool busy = false;
            var shown = ShownTiles;
            for (int i = 0; i < shown.Count && i < slotRects.Count; i++)
            {
                var m = MoverOf(shown[i], i);
                int at = i;
                if (dragging && holeFrom >= 0)
                {
                    at = i == holeFrom ? hole : i > holeFrom ? i - 1 : i;
                    if (i != holeFrom && at >= hole) at++;
                }
                if (at >= slotRects.Count) at = i;
                var target = slotRects[at].position;
                if (Vector2.Distance(target, m.Target) > 0.01f)
                {
                    // The tiles nearest the opening set off first.
                    if (dragging && i != holeFrom) m.Wait = Mathf.Min(Mathf.Abs(at - hole), 14) * 0.014f;
                    m.Target = target;
                    m.Rest = false;
                }
                if (m.Rest && m.Index == i) continue;
                m.Index = i;
                if (!m.Rest) Spring(m, dt);
                busy |= !m.Rest;
                var home = slotRects[i].position; // where the layout puts it
                Motion.Move(shown[i], m.Pos.x - home.x, m.Pos.y - home.y);
                shown[i].style.scale = new Scale(Vector2.one * m.Size);
                shown[i].style.rotate = new Rotate(Angle.Degrees(Mathf.Clamp(m.Vel.x * 0.006f, -7f, 7f)));
            }
            return busy;
        }

        static void Spring(Mover m, float dt)
        {
            for (float left = dt; left > 0; left -= Step)
            {
                float h = Mathf.Min(left, Step);
                if (m.Ripple > 0) { m.Ripple -= h; if (m.Ripple <= 0) m.SizeVel += 2.2f; }
                if (m.Wait > 0) m.Wait -= h;
                else m.Vel += (m.Target - m.Pos) * (380f * h);
                m.Vel -= m.Vel * (25f * h);
                m.Pos += m.Vel * h;
                m.SizeVel += ((1f - m.Size) * 420f - m.SizeVel * 20f) * h;
                m.Size += m.SizeVel * h;
            }
            if (m.Wait > 0 || m.Ripple > 0 || Vector2.Distance(m.Pos, m.Target) > 0.3f || m.Vel.magnitude > 6f
                || Mathf.Abs(m.Size - 1f) > 0.002f || Mathf.Abs(m.SizeVel) > 0.05f) return;
            m.Pos = m.Target;
            m.Vel = Vector2.zero;
            m.Size = 1f;
            m.SizeVel = 0;
            m.Rest = true;
        }

        /// <summary>Everything back in its laid-out place at once: all at rest, or the bank was left.</summary>
        void EndMotion()
        {
            if (!moving) return;
            if (landing != Landing.None) { MarkLanding(false); landing = Landing.None; landItem = null; }
            moving = false;
            if (ghost != null) ghost.RemoveFromHierarchy();
            ghost = null;
            EndFade();
            EndBounce();
            foreach (var s in trail) s.E.RemoveFromHierarchy();
            trail.Clear();
            foreach (var t in movers.Keys) Unmove(t);
            foreach (var t in ShownTiles) Unmove(t);
            movers.Clear();
        }

        static void Unmove(VisualElement tile)
        {
            tile.RemoveFromClassList("moving");
            tile.style.translate = StyleKeyword.Null;
            tile.style.scale = StyleKeyword.Null;
            tile.style.rotate = StyleKeyword.Null;
        }
    }
}
