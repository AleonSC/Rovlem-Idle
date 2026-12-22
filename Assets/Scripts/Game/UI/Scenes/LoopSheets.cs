using System.Collections.Generic;
using UnityEngine;

namespace Lemrov.Unity.UI
{
    /// <summary>Something that plays whole-scene loops (BackdropFx, CombatLight): calls <see cref="LoopSheets.Playing"/>
    /// each frame it plays, takes its sheets then, and gives them back when told to.</summary>
    public interface ILoopPlayer
    {
        /// <summary>Not played for a while: take the sheets' frames off its elements and <see cref="LoopSheets.Give"/>
        /// them back. The next frame it plays, it takes them again.</summary>
        void DropSheets();
    }

    /// <summary>
    /// Keeps the animated backdrops' sheets (Art/BackdropFx, 5 to 14 MB each, about 2.5 GB in all; most are a quarter of that on phones, PixelArtImporter) in memory only while
    /// they play. A phone closes an app that holds too much, and the magnifier needs a screen-sized texture on top.
    /// A player that hasn't played for <see cref="IdleSeconds"/>, or is past the <see cref="MaxIdle"/> last ones played,
    /// gives its sheets back; a sheet nobody holds is unloaded a few frames later (the GPU may still be drawing it).
    /// Only hidden scenes stop playing, so nothing on screen goes blank. Run by <see cref="UiRoot"/> after the screens.
    /// </summary>
    public static class LoopSheets
    {
        const float IdleSeconds = 15f;
        const int MaxIdle = 3, FreeFrames = 4;
        /// <summary>A page being left stays on screen, not playing, until the next one is ready (GameScreen.SwapPage, a
        /// few frames), so a player keeps its sheets at least this long.</summary>
        const int HoldFrames = 10;
        /// <summary>Smaller sheets stay cached: they cost little, and the UI may have packed them into a shared texture.</summary>
        const int MinPixels = 256 * 1024;

        sealed class Sheet { public string Name; public int N, Cols, Holders, FreeAt; }
        sealed class Player { public ILoopPlayer Who; public int Frame; public float Time; }

        static readonly Dictionary<string, Sheet> sheets = new Dictionary<string, Sheet>();
        /// <summary>Those holding sheets.</summary>
        static readonly Dictionary<ILoopPlayer, Player> players = new Dictionary<ILoopPlayer, Player>();
        static readonly List<Player> idle = new List<Player>();
        static readonly List<string> freed = new List<string>();

        /// <summary>Static state survives play mode when domain reload is off: start each run clean.</summary>
        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
        static void Reset() { sheets.Clear(); players.Clear(); }

        /// <summary>Every frame a player plays. True when it holds no sheets yet and must take them now.</summary>
        public static bool Playing(ILoopPlayer who)
        {
            Player p;
            bool first = !players.TryGetValue(who, out p);
            if (first) players[who] = p = new Player { Who = who };
            p.Frame = Time.frameCount;
            p.Time = Time.unscaledTime;
            return first;
        }

        /// <summary>A loop's frames, loaded if they aren't; null without the art. Pair each with a <see cref="Give"/>.</summary>
        public static Clip Take(string name, int n, int cols)
        {
            Sheet s;
            if (!sheets.TryGetValue(name, out s)) sheets[name] = s = new Sheet { Name = name, N = n, Cols = cols };
            s.Holders++;
            return Clip.LoadGrid("BackdropFx", name, n, cols);
        }

        public static void Give(string name)
        {
            Sheet s;
            if (!sheets.TryGetValue(name, out s)) return;
            if (--s.Holders <= 0) s.FreeAt = Time.frameCount + FreeFrames;
        }

        /// <summary>After every screen has refreshed: whoever is on screen has played this frame.</summary>
        public static void Tick() { Sweep(MaxIdle, IdleSeconds); }

        /// <summary>Lets go of everything not on screen (the phone is low on memory, or the magnifier is about to need
        /// some). Safe at any time in a frame.</summary>
        public static void ReleaseIdle() { Sweep(0, 0f); }

        static void Sweep(int keep, float seconds)
        {
            idle.Clear();
            foreach (var kv in players)
                if (Time.frameCount - kv.Value.Frame > HoldFrames) idle.Add(kv.Value);
            if (idle.Count > 1) idle.Sort(ByOldest);
            for (int i = 0; i < idle.Count; i++)
            {
                if (idle.Count - i <= keep && Time.unscaledTime - idle[i].Time < seconds) break; // the rest are newer
                players.Remove(idle[i].Who);
                idle[i].Who.DropSheets();
            }
            idle.Clear();

            foreach (var kv in sheets)
                if (kv.Value.Holders <= 0 && Time.frameCount >= kv.Value.FreeAt) freed.Add(kv.Key);
            foreach (var name in freed)
            {
                var s = sheets[name];
                sheets.Remove(name);
                Clip.Unload("BackdropFx", name, s.N, s.Cols, MinPixels);
            }
            freed.Clear();
        }

        static readonly System.Comparison<Player> ByOldest = (a, b) => a.Frame.CompareTo(b.Frame);
    }
}
