using System;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// The Queue page's animation strip (mockups/queue-scene): you at the running step's own place, in the same scenes as the
    /// skill pages and Combat (<see cref="WorkScene"/>, <see cref="PenScene"/>, <see cref="CombatScene"/>, each held to that one
    /// step). When the next step starts you walk off the right edge while its place slides in beside the old one, walk on from
    /// the left and start work there. The walk is only for show: the step is already running. Places you're aboard a boat in
    /// slide without the walk. Just cut to the new place: reduced motion, offline catch-up, a step that changed while the page
    /// was closed. Display only, on UI time.
    /// </summary>
    public sealed class QueueStrip
    {
        const float WalkSpeed = 234f, SlideSeconds = 1.1f, WalkFps = 9f; // px a second (78 art px at 3x)
        const int FramePx = 144;
        /// <summary>Your middle in your frame (48 units wide), and how near the edges you turn into the next scene, px.</summary>
        const float Middle = 15f / 48f, EdgeOut = 36f, EdgeIn = 24f;

        enum Mode { Work, Leave, Slide, Enter }

        /// <summary>One step's scene.</summary>
        sealed class Place
        {
            public string Key;
            public QueueEntry Entry;
            public VisualElement Box;
            public Panel Scene;
            public WorkScene Work;
            public CombatScene Fight;
            public PenScene Pens;
            public AnimSprite You; // a place without a scene of its own: you, standing
            public float X = float.NaN;
        }

        public readonly VisualElement Root = Ui.Div("queue-strip");
        readonly Game game;
        readonly AnimSprite walker;
        readonly VisualElement seam;
        Place here, next;
        Mode mode;
        bool portrait;
        int lastFrame = -10;
        QueueEntry keyed; // the step keyedAs is the key of (asked every frame)
        string keyedAs;
        float slide;
        // The walker: their middle's x, their feet's y and their frame's size, px.
        float walkX, walkY, walkSize = FramePx, fromX, fromY, fromSize;
        Color walkTint = Color.white;

        public QueueStrip(Game game)
        {
            this.game = game;
            walker = Motion.Dynamic(new AnimSprite(FramePx, "queue-walker"));
            seam = Motion.Dynamic(Ui.Div("queue-strip-seam"));
            seam.pickingMode = PickingMode.Ignore;
            Root.Add(walker);
            Root.Add(seam);
            Ui.Show(walker, false);
            Ui.Show(seam, false);
        }

        /// <summary>The step whose place is shown (or sliding in): the page's backdrop follows it. Null: none.</summary>
        public QueueEntry Shown { get { return mode == Mode.Slide && next != null ? next.Entry : here != null ? here.Entry : null; } }

        public void SetPortrait(bool on)
        {
            portrait = on;
            if (here != null && here.Scene != null) here.Scene.SetPortrait(on);
            if (next != null && next.Scene != null) next.Scene.SetPortrait(on);
        }

        public void Unbind()
        {
            Drop(here);
            Drop(next);
            here = next = null;
        }

        /// <summary>Per frame, with the running step (null: none).</summary>
        public void Refresh(QueueEntry step)
        {
            bool back = Time.frameCount - lastFrame > 2; // the page was closed
            lastFrame = Time.frameCount;
            Ui.Show(Root, step != null);
            if (step == null)
            {
                Unbind();
                Settle();
                return;
            }
            float dt = Mathf.Min(Time.unscaledDeltaTime, 0.1f), w = Root.resolvedStyle.width;
            if (step != keyed) { keyed = step; keyedAs = KeyOf(step); }
            string key = keyedAs;
            var to = next ?? here;
            if (here == null || back || game.IsSimulating || Settings.ReduceMotion || float.IsNaN(w) || w <= 0) Cut(step, key);
            else if (key == to.Key) to.Entry = step;
            else if (mode == Mode.Work) SetOff(step, key);
            else if (mode == Mode.Leave) Turn(step, key); // skipped on before you were out
            if (mode != Mode.Work) Walk(dt, w); // before the scenes, so you're in one of them (or walking) on every frame
            Run(here);
            if (next != null) Run(next);
            Put(here, mode == Mode.Slide ? -Mathf.Round(Motion.EaseInOut(slide) * w) : 0f);
            if (next != null) Put(next, here.X + w);
            if (mode == Mode.Slide) Motion.Move(seam, here.X + w - 2f, 0f);
        }

        // ---------------- The walk ----------------

        /// <summary>Straight to the step's place, no walk.</summary>
        void Cut(QueueEntry step, string key)
        {
            if (here == null || here.Key != key)
            {
                Drop(here);
                here = next != null && next.Key == key ? next : Make(step, key);
                if (next != here) Drop(next);
                next = null;
            }
            else if (next != null) { Drop(next); next = null; }
            here.Entry = step;
            Settle();
        }

        void Settle()
        {
            mode = Mode.Work;
            if (here != null) SetAway(here, false);
            Ui.Show(walker, false);
            Ui.Show(seam, false);
        }

        void SetOff(QueueEntry step, string key)
        {
            next = Make(step, key);
            SetAway(next, true);
            if (!OnFoot(here)) { StartSlide(); return; } // aboard: the place slides away with you on deck
            float size;
            var foot = Find(here, out size);
            walkX = foot.x + size * Middle;
            walkY = foot.y;
            walkSize = size;
            SetAway(here, true);
            ShowWalker(true);
            mode = Mode.Leave;
        }

        /// <summary>The step changed while you walk to the edge: another place waits there, or it's back to this one.</summary>
        void Turn(QueueEntry step, string key)
        {
            Drop(next);
            next = null;
            if (key == here.Key) { here.Entry = step; Settle(); return; }
            next = Make(step, key);
            SetAway(next, true);
        }

        void StartSlide()
        {
            mode = Mode.Slide;
            slide = 0f;
            fromX = walkX;
            fromY = walkY;
            fromSize = walkSize;
            Ui.Show(seam, true);
        }

        void ShowWalker(bool on)
        {
            Ui.Show(walker, on);
            if (on) walker.Play(Clip.Load("player_walk"), WalkFps, true);
        }

        void Walk(float dt, float w)
        {
            float size;
            Vector2 foot;
            if (mode == Mode.Leave)
            {
                walkX += WalkSpeed * dt;
                if (walkX >= w - EdgeOut) { walkX = Mathf.Max(walkX - WalkSpeed * dt, w - EdgeOut); StartSlide(); }
            }
            else if (mode == Mode.Slide)
            {
                slide = Mathf.Min(1f, slide + dt / SlideSeconds);
                float e = Motion.EaseInOut(slide);
                foot = Find(next, out size);
                walkX = Mathf.Lerp(fromX, EdgeIn, e);
                walkY = Mathf.Lerp(fromY, foot.y, e);
                walkSize = Mathf.Lerp(fromSize, size, e); // a fight is drawn smaller than work
                Tint(Color.Lerp(Light(here), Light(next), e));
                if (slide >= 1f)
                {
                    Drop(here);
                    here = next;
                    next = null;
                    Ui.Show(seam, false);
                    if (!OnFoot(here)) { Settle(); return; } // you're at the helm
                    mode = Mode.Enter;
                    walkX = EdgeIn;
                    walkY = foot.y;
                    walkSize = size;
                    ShowWalker(true);
                }
            }
            else
            {
                foot = Find(here, out size);
                walkY = foot.y;
                walkSize = size;
                walkX += WalkSpeed * dt;
                if (walkX >= foot.x + size * Middle) { Settle(); return; }
            }
            if (mode != Mode.Slide) Tint(Light(here));
            walker.Tick(dt);
            walker.style.scale = new Scale(new Vector2(walkSize / FramePx, walkSize / FramePx)); // from its bottom left (queue.uss)
            Motion.Move(walker, Mathf.Round(walkX - walkSize * Middle), Mathf.Round(walkY - Height));
        }

        void Tint(Color c)
        {
            if (c == walkTint) return;
            walkTint = c;
            walker.style.unityBackgroundImageTintColor = c;
        }

        float Height { get { float h = Root.resolvedStyle.height; return float.IsNaN(h) || h <= 0 ? FramePx : h; } }

        // ---------------- The places ----------------

        /// <summary>Steps with the same key share a place: no walk between them (oak for an hour, then oak to level 40).</summary>
        static string KeyOf(QueueEntry e) { return e.DungeonId != null ? "dungeon:" + e.DungeonId : e.IsCombat ? "fight:" + e.MonsterId : e.SkillId + ":" + e.NodeId; }

        Place Make(QueueEntry e, string key)
        {
            var p = new Place { Key = key, Entry = e, Box = Motion.Dynamic(Ui.Div("queue-place")) };
            var c = game.Content;
            if (e.IsCombat)
            {
                var d = c.Dungeon(e.DungeonId);
                var area = c.AreaOf(e.MonsterId);
                p.Fight = new CombatScene(game) { Pinned = true, IdlePlace = d != null ? d.Id : area != null ? area.Id : null, IdleMonster = d != null ? d.Fights[0] : e.MonsterId };
                p.Scene = p.Fight;
            }
            else
            {
                var skill = c.Skill(e.SkillId);
                var node = skill != null ? skill.Node(e.NodeId) : null;
                if (e.IsPenRound)
                {
                    var pens = new PenScene(game, skill) { Follow = true };
                    if (pens.Available) p.Scene = p.Pens = pens; else pens.Unbind();
                }
                else if (node != null)
                {
                    var work = new WorkScene(game, skill) { Only = node };
                    if (work.Available && work.HasArt(node)) p.Scene = p.Work = work; else work.Unbind();
                }
            }
            if (p.Scene != null) { p.Scene.SetPortrait(portrait); p.Box.Add(p.Scene.Root); }
            else Plain(p, e);
            Root.Insert(0, p.Box); // under the walker
            return p;
        }

        /// <summary>A step without a scene (Cartography's surveys, on their map): you, before the skill's own backdrop.</summary>
        void Plain(Place p, QueueEntry e)
        {
            var tex = Art.Load("Backdrops", e.SkillId);
            p.Box.AddToClassList("queue-place-plain");
            if (tex != null) p.Box.style.backgroundImage = new StyleBackground(tex);
            p.You = new AnimSprite(FramePx, "queue-place-you");
            p.You.Play(Clip.Load("player_look_none"), 2f, true);
            p.Box.Add(p.You);
            p.Box.RegisterCallback<ClickEvent>(ev => game.ActiveClick());
        }

        static void Drop(Place p)
        {
            if (p == null) return;
            if (p.Scene != null) p.Scene.Unbind();
            p.Box.RemoveFromHierarchy();
        }

        void Run(Place p)
        {
            try
            {
                if (p.Fight != null && p.Entry.DungeonId != null)
                {
                    var ca = game.CurrentAction as CombatAction; // a run already under way as you come in: the foe it's at
                    if (ca != null && ca.Dungeon != null && ca.Dungeon.Id == p.Entry.DungeonId) p.Fight.IdleMonster = ca.Monster.Id;
                }
                if (p.Scene != null) p.Scene.Refresh();
                else p.You.Tick(Time.unscaledDeltaTime);
            }
            catch (Exception e) { UiRoot.Report(e); }
        }

        static void Put(Place p, float x)
        {
            if (x == p.X) return;
            p.X = x;
            Motion.Move(p.Box, x, 0f);
        }

        static void SetAway(Place p, bool away)
        {
            if (p.Work != null) p.Work.Away = away;
            else if (p.Fight != null) p.Fight.Away = away;
            else if (p.Pens != null) p.Pens.Away = away;
            else Ui.Show(p.You, !away);
        }

        static bool OnFoot(Place p) { return p.Work == null || p.Work.OnFoot; }

        static Color Light(Place p)
        {
            return p.Work != null ? p.Work.Light : p.Fight != null ? p.Fight.Light : p.Pens != null ? p.Pens.Light : Color.white;
        }

        /// <summary>Where you stand in a place: your frame's left and bottom, and its size.</summary>
        Vector2 Find(Place p, out float size)
        {
            Vector2 foot;
            if (p.Work != null ? p.Work.FindYou(out foot, out size) : p.Fight != null ? p.Fight.FindYou(out foot, out size)
                : p.Pens != null ? p.Pens.FindYou(out foot, out size) : Standing(p, out foot, out size)) return foot;
            size = FramePx; // not laid out yet
            return new Vector2(Root.resolvedStyle.width * 0.3f, Height);
        }

        bool Standing(Place p, out Vector2 foot, out float size)
        {
            size = FramePx;
            foot = new Vector2(Root.resolvedStyle.width * 0.4f, Height); // queue.uss .queue-place-you
            return true;
        }
    }
}
