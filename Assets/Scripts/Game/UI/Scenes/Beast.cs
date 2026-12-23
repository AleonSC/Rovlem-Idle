using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// A monster as it stands in a fight (<see cref="CombatScene"/>), at 2x like you. Tools/ArtGen art/beasts draws it: the strips
    /// Art/Anim "&lt;id&gt;_idle" (8 frames), "_attack" (the same 7 as yours: ready, raise, raise, high, swing, impact, recover),
    /// "_hit" (3) and "_death" (7, the last empty). Each clip is cut to its own size, and Art/Anim/monsters.txt says where it sits.
    /// This element has no size: its place is the point on the ground between the monster's feet. A monster without art shows nothing.
    /// </summary>
    public sealed class Beast : VisualElement
    {
        /// <summary>Screen px per art px.</summary>
        public const int Scale = 2;

        /// <summary>In monsters.txt's order.</summary>
        public enum Part { Idle, Attack, Hit, Death }
        static readonly string[] PartNames = { "idle", "attack", "hit", "death" };

        /// <summary>A clip's frame, in art px from between the feet (down is +).</summary>
        struct Box { public int Left, Top, Width, Height, Frames; }
        sealed class Shape { public int Half; public readonly Box[] Parts = new Box[4]; }

        static Dictionary<string, Shape> shapes;
        static readonly Shape None = new Shape();

        /// <summary>Static caches survive play mode when domain reload is off: start each run clean.</summary>
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void ResetCache() { shapes = null; }

        /// <summary>The picture itself (its hover card goes on it).</summary>
        public readonly AnimSprite Sprite = new AnimSprite(0, "combat-sprite", "beast-sprite");
        readonly Clip[] clips = new Clip[4];
        /// <summary>Drawn this many times its size (Ill Omen's giant). It grows from its feet, as it has no size of its own.</summary>
        float size = 1;
        public bool Giant { get { return size > 1; } }

        /// <summary>A giant: twice the size, or as much bigger as the scene's height has room for.</summary>
        public void SetGiant(bool giant)
        {
            float plain = -shape.Parts[0].Top * Scale, to = !giant ? 1f : plain * 2f <= SceneHeight ? 2f : plain * 1.5f <= SceneHeight ? 1.5f : 1.25f;
            if (to == size) return;
            size = to;
            style.scale = new UnityEngine.UIElements.Scale(new Vector3(to, to, 1));
        }

        const float SceneHeight = 150; // .scene-stage, and a head may go a little over
        Shape shape = None;
        string id;

        public Beast()
        {
            AddToClassList("beast");
            pickingMode = PickingMode.Ignore;
            Add(Sprite);
        }

        /// <summary>Half its body's width, how far it reaches right of its feet as it stands, and left of them as it strikes, in screen px.</summary>
        public float Half { get { return shape.Half * Scale * size; } }
        public float Right { get { return (shape.Parts[0].Left + shape.Parts[0].Width) * Scale * size; } }
        public float StrikeReach { get { return -shape.Parts[(int)Part.Attack].Left * Scale * size; } }
        /// <summary>How tall it stands, in screen px.</summary>
        public float Height { get { return -shape.Parts[0].Top * Scale * size; } }

        static Shape ShapeOf(string monster)
        {
            if (shapes == null)
            {
                shapes = new Dictionary<string, Shape>();
                var file = Resources.Load<TextAsset>("Art/Anim/monsters");
                if (file != null)
                    foreach (var raw in file.text.Split('\n'))
                    {
                        var p = raw.Trim().Split(' ');
                        if (p[0] == "#" || p.Length != 2 + 4 * 5) continue;
                        var s = new Shape { Half = int.Parse(p[1]) };
                        for (int i = 0; i < 4; i++)
                        {
                            int at = 2 + i * 5;
                            s.Parts[i] = new Box { Left = int.Parse(p[at]), Top = int.Parse(p[at + 1]), Width = int.Parse(p[at + 2]), Height = int.Parse(p[at + 3]), Frames = int.Parse(p[at + 4]) };
                        }
                        shapes[p[0]] = s;
                    }
            }
            Shape found;
            return monster != null && shapes.TryGetValue(monster, out found) ? found : None;
        }

        static Clip ClipOf(string monster, Shape s, int part)
        {
            int n = s.Parts[part].Frames;
            return n > 0 ? Clip.LoadGrid("Anim", monster + "_" + PartNames[part], n, n) : null;
        }

        /// <summary>Become this monster (null: none). True if it changed; play a clip next.</summary>
        public bool Load(string monster)
        {
            if (monster == id) return false;
            id = monster;
            shape = ShapeOf(monster);
            for (int i = 0; i < clips.Length; i++) clips[i] = ClipOf(monster, shape, i);
            Sprite.Drop();
            return true;
        }

        public bool Has(Part part) { return clips[(int)part] != null; }
        public bool Shows(Part part) { return Has(part) && Sprite.Current == clips[(int)part]; }

        /// <summary>Plays a clip; one it doesn't have plays the idle in its place.</summary>
        public void Play(Part part, float fps, bool loop, Action whenDone = null)
        {
            if (!Has(part)) part = Part.Idle;
            Place(part);
            Sprite.Play(clips[(int)part], fps, loop, whenDone);
        }

        /// <summary>Holds one frame of a clip.</summary>
        public void Show(Part part, int frame)
        {
            if (!Has(part)) return;
            Place(part);
            Sprite.Show(clips[(int)part], frame);
        }

        /// <summary>Each clip has its own size and place: moved only when the clip changes.</summary>
        void Place(Part part)
        {
            if (!Has(part) || Shows(part)) return;
            var b = shape.Parts[(int)part];
            Sprite.style.left = b.Left * Scale;
            Sprite.style.top = b.Top * Scale;
            Sprite.style.width = b.Width * Scale;
            Sprite.style.height = b.Height * Scale;
        }

        /// <summary>The scene's light on it.</summary>
        public void Light(Color light) { Sprite.style.unityBackgroundImageTintColor = light; }

        /// <summary>A still of it standing, drawn as many times its size as fits in <paramref name="tall"/> px (at least once); null
        /// without art. Its icon (Art.Monster) is only head and shoulders.</summary>
        public static VisualElement Standing(string monster, int tall, params string[] classes)
        {
            var s = ShapeOf(monster);
            var clip = ClipOf(monster, s, 0);
            if (clip == null) return null;
            int times = Math.Max(1, tall / s.Parts[0].Height);
            var e = new AnimSprite(s.Parts[0].Height * times, classes);
            e.style.width = s.Parts[0].Width * times;
            e.Show(clip, 0);
            return e;
        }
    }
}
