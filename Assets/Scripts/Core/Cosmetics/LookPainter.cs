using System;
using System.Collections.Generic;
using System.Globalization;

namespace Lemrov
{
    /// <summary>A picture as numbers: 0xAARRGGBB, rows from the top.</summary>
    public sealed class LookSheet
    {
        public readonly int W, H;
        public readonly int[] Px;
        public LookSheet(int w, int h, int[] px) { W = w; H = h; Px = px; }
    }

    /// <summary>What one outfit gives (Art/Parts/Outfits/&lt;id&gt;.png, laid out by ArtGen mix_parts.atlas) and where its portrait is cut.</summary>
    public sealed class LookPieces
    {
        /// <summary>A side view cell: the 48 px frame with a margin round it.</summary>
        public const int Edge = 8, Cell = 48 + 2 * Edge;
        public const int Front = 32, Colours = 10;
        /// <summary>The side cells' and the portrait pieces' order.</summary>
        public const int SideHead = 0, SideBody = 1, SideLegs = 2;
        public const int FrontHead = 0, FrontBody = 1, FrontLegs = 2, FrontSlits = 3, FrontBack = 4;

        public readonly LookSheet Art;
        /// <summary>The portrait body's first row, and the legs' (-1: a robe, which has no legs of its own to give).</summary>
        public readonly int Neck, Hem;
        public LookPieces(LookSheet art, int neck, int hem) { Art = art; Neck = neck; Hem = hem; }

        public bool Robed { get { return Hem < 0; } }
        public int SidePx(int cell, int x, int y) { return Art.Px[y * Art.W + cell * Cell + x]; }
        public int FrontPx(int piece, int x, int y) { return Art.Px[(Cell + y) * Art.W + piece * Front + x]; }
        /// <summary>0-5 the hands (near then far), 6 the kneeling leg, 7 its foot, 8 and 9 the trousers a long hem hides.</summary>
        public int Colour(int i) { return Art.Px[(Cell + Front) * Art.W + i]; }
    }

    /// <summary>The four outfits a mix is made of. Under a robe <see cref="Legs"/> only shows while worn body armour hides the robe.</summary>
    public sealed class LookMix
    {
        public readonly LookPieces Head, Body, Legs, Hands;
        public LookMix(LookPieces head, LookPieces body, LookPieces legs, LookPieces hands) { Head = head; Body = body; Legs = legs; Hands = hands; }
        /// <summary>Whose legs a kneeling worker shows: the robe's cloth, or the trousers.</summary>
        internal LookPieces Knee { get { return Body.Robed ? Body : Legs; } }
    }

    /// <summary>Where the parts sit in each clip and where portraits are cut: Art/Parts/parts.txt (ArtGen mix_parts.line).</summary>
    public sealed class LookParts
    {
        /// <summary>One frame: where the head's, body's and legs' cells go, and how its rows were moved.</summary>
        public sealed class Frame
        {
            /// <summary>An earlier frame turned round (the hurt fighter); -1: a frame of its own.</summary>
            public int TurnOf = -1;
            /// <summary>Everything was drawn as one picture, so what lies over a glowing pixel hides its halo too.</summary>
            public bool Whole;
            /// <summary>From row [0] on the player is moved by [1], [2]; next three numbers from there on.</summary>
            public int[] Bands = new int[0];
            public int[] Head, Body;
            /// <summary>The walk's step of the legs; -1 none.</summary>
            public int Legs = -1;
            /// <summary>A robe ends above this row, over worn leg armour; -1 as drawn.</summary>
            public int Cut = -1;
        }

        public sealed class Clip
        {
            public string Name;
            /// <summary>A frame's width and height.</summary>
            public int Size;
            public Frame[] Frames;
        }

        public readonly Dictionary<string, int[]> Cuts = new Dictionary<string, int[]>();
        readonly Dictionary<string, string> lines = new Dictionary<string, string>();
        readonly Dictionary<string, Clip> clips = new Dictionary<string, Clip>();

        public ICollection<string> Names { get { return lines.Keys; } }

        public static LookParts Parse(string text)
        {
            var p = new LookParts();
            foreach (var raw in text.Split('\n'))
            {
                var line = raw.Trim();
                int gap = line.IndexOf(' ');
                if (gap < 0) continue;
                var rest = line.Substring(gap + 1);
                int name = rest.IndexOf(' ');
                if (name < 0) continue;
                if (line.StartsWith("clip ", StringComparison.Ordinal)) p.lines[rest.Substring(0, name)] = rest;
                else if (line.StartsWith("outfit ", StringComparison.Ordinal)) p.Cuts[rest.Substring(0, name)] = Numbers(rest.Substring(name + 1), ' ');
            }
            return p;
        }

        /// <summary>The clip's frames, or null. A portrait goes by the weapon it holds (<see cref="CharacterLook.WeaponArt"/>).</summary>
        public Clip Find(string name)
        {
            Clip c;
            if (clips.TryGetValue(name, out c)) return c;
            string line;
            if (!lines.TryGetValue(name, out line)) return null;
            var words = line.Split(' ');
            var frames = new List<Frame>();
            for (int i = 2; i < words.Length; i++)
            {
                int star = words[i].IndexOf('*');
                var f = ReadFrame(star < 0 ? words[i] : words[i].Substring(0, star));
                for (int n = star < 0 ? 1 : Number(words[i].Substring(star + 1)); n > 0; n--) frames.Add(f);
            }
            return clips[name] = new Clip { Name = name, Size = Number(words[1]), Frames = frames.ToArray() };
        }

        static Frame ReadFrame(string s)
        {
            if (s[0] == 't') return new Frame { TurnOf = Number(s.Substring(1)) };
            var w = s.Split(',');
            var f = new Frame { Whole = w[0] == "s", Head = Spot(w[3]), Body = Spot(w[2]), Legs = w[4] == "-" ? -1 : Number(w[4]), Cut = w.Length > 5 ? Number(w[5]) : -1 };
            if (w[1] == "-") return f;
            var bands = w[1].Split('/');
            f.Bands = new int[bands.Length * 3];
            for (int i = 0; i < bands.Length; i++) Array.Copy(Numbers(bands[i], ':'), 0, f.Bands, i * 3, 3);
            return f;
        }

        static int[] Spot(string s) { return s == "-" ? null : Numbers(s, ':'); }
        static int Number(string s) { return int.Parse(s, NumberStyles.Integer, CultureInfo.InvariantCulture); }
        static int[] Numbers(string s, char between)
        {
            var w = s.Split(between);
            var n = new int[w.Length];
            for (int i = 0; i < w.Length; i++) n[i] = Number(w[i]);
            return n;
        }
    }

    /// <summary>
    /// Puts an outfit mix together: the parts' pictures into a clip that was drawn without an outfit, following the map drawn
    /// with it (Tools/ArtGen art/mix_parts.py makes both). Pixel for pixel what ArtGen would draw for those four parts
    /// (Tools/ArtGen/mixcheck.py compares them). In the default colours; the customizer's come after (PlayerLook).
    /// </summary>
    public static class LookPainter
    {
        // The map's red byte (mix_parts.BODY...) and green byte codes.
        const int BodyOn = 1, HeadOn = 2, LegsOn = 4, EdgeOn = 8, HaloOn = 16, Shade = 32, Late = 64, OverAll = 128;
        const int KneeCode = 7;
        const int Outline = unchecked((int)0xFF1A120C);
        /// <summary>Glowing colours as drawn (wardrobe.GLOW, BLADE) and how a halo fades per pixel out (wardrobe.RINGS).</summary>
        const int Glow = 0x3FF0FF;
        const int Pad = 2;

        /// <summary>The player standing alone on a canvas: the parts, what is near one, the halo's ring (1, 2; 0 none).</summary>
        sealed class Figure
        {
            public readonly int N, Row;
            public readonly int[] Head, Body, Legs;
            public readonly bool[] Near;
            public readonly byte[] Ring;
            public bool Glows;
            public Figure(int n)
            {
                N = n; Row = n + 2 * Pad;
                Head = new int[Row * Row]; Body = new int[Row * Row]; Legs = new int[Row * Row];
                Near = new bool[Row * Row]; Ring = new byte[Row * Row];
            }

            public int At(int x, int y) { return (y + Pad) * Row + x + Pad; }

            public void Put(int[] layer, int x, int y, int c)
            {
                if ((c >> 24) == 0 || x < 0 || y < 0 || x >= N || y >= N) return;
                layer[At(x, y)] = c;
                if ((c & 0xFFFFFF) == Glow) Glows = true;
            }

            /// <summary>Marks the pixels next to a part (its outline).</summary>
            public void Edges()
            {
                for (int y = 0; y < N; y++)
                    for (int x = 0; x < N; x++)
                    {
                        int i = At(x, y);
                        if (Top(i) == 0) continue;
                        for (int dy = -Row; dy <= Row; dy += Row) for (int dx = -1; dx <= 1; dx++) Near[i + dy + dx] = true;
                    }
            }

            public int Top(int i) { return Head[i] != 0 ? Head[i] : Body[i] != 0 ? Body[i] : Legs[i]; }

            /// <summary>The halo round a glowing pixel.</summary>
            public void Shine(int x, int y)
            {
                for (int dy = -2; dy <= 2; dy++)
                    for (int dx = -2; dx <= 2; dx++)
                    {
                        int i = At(x + dx, y + dy);
                        byte ring = (byte)Math.Max(Math.Abs(dx), Math.Abs(dy));
                        if (ring > 0 && (Ring[i] == 0 || ring < Ring[i])) Ring[i] = ring;
                    }
            }
        }

        static int RingAlpha(int ring) { return ring == 0 ? 0 : ring == 1 ? 110 : 40; }
        static int Halo(int alpha) { return (alpha << 24) | Glow; }

        /// <summary>The clip in this mix. art: its picture with the map below it. Null when they don't fit together.</summary>
        public static LookSheet Paint(LookParts.Clip clip, LookSheet art, LookMix mix, bool portrait)
        {
            int size = clip.Size, h = art.H / 2, cols = art.W / size;
            if (cols == 0 || art.W % size != 0 || h * 2 != art.H || clip.Frames.Length > cols * (h / size)) return null;
            var o = new int[art.W * h];
            var made = new Dictionary<LookParts.Frame, Figure>();
            for (int i = 0; i < clip.Frames.Length; i++)
            {
                var f = clip.Frames[i];
                int at = i / cols * size * art.W + i % cols * size;
                if (f.TurnOf >= 0) { Turn(art, o, at, f.TurnOf / cols * size * art.W + f.TurnOf % cols * size, size); continue; }
                Figure fig;
                if (!made.TryGetValue(f, out fig))
                {
                    fig = portrait ? FrontFigure(mix) : SideFigure(f, mix, size);
                    fig.Edges();
                    made[f] = fig;
                }
                PaintFrame(f, art, fig, mix, o, at, size, portrait);
            }
            return new LookSheet(art.W, h, o);
        }

        /// <summary>A picker picture's size: the widest part (wings) and the tallest just fit.</summary>
        public const int PieceW = 30, PieceH = 20;

        /// <summary>One part alone, as the portrait shows it, in the middle of a PieceW x PieceH picture; the hands side by side.
        /// bare: the empty-handed portrait's art ("none").</summary>
        public static LookSheet Piece(OutfitPart part, LookPieces p, LookSheet bare)
        {
            const int N = LookPieces.Front;
            bool hands = part == OutfitPart.Hands;
            int piece = part == OutfitPart.Head ? LookPieces.FrontHead : part == OutfitPart.Body ? LookPieces.FrontBody : LookPieces.FrontLegs;
            var fig = new Figure(N);
            for (int y = 0; y < N; y++)
                for (int x = 0; x < N; x++)
                {
                    int code = hands ? (bare.Px[(N + y) * bare.W + x] >> 8) & 255 : 0;
                    if (!hands) fig.Put(fig.Body, x, y, p.FrontPx(piece, x, y));
                    else if (code > 0 && code < KneeCode) fig.Put(fig.Body, x, y, p.Colour(code - 1));
                }
            fig.Edges();
            if (fig.Glows) ShineAll(fig);
            var alone = new int[N * N];
            for (int y = 0; y < N; y++)
                for (int x = 0; x < N; x++)
                {
                    int i = fig.At(x, y);
                    alone[y * N + x] = fig.Body[i] != 0 ? fig.Body[i] : fig.Near[i] ? Outline : fig.Ring[i] > 0 ? Halo(RingAlpha(fig.Ring[i])) : 0;
                }
            var o = new int[PieceW * PieceH];
            int[] a = Box(alone, 0, hands ? N / 2 : N), b = hands ? Box(alone, N / 2, N) : null;
            int left = (PieceW - (a[2] - a[0]) - (hands ? b[2] - b[0] + 1 : 0)) / 2;
            Copy(alone, a, o, left);
            if (hands) Copy(alone, b, o, left + a[2] - a[0] + 1);
            return new LookSheet(PieceW, PieceH, o);
        }

        /// <summary>The solid pixels' left, top, right and bottom (past the last) between two columns of a portrait.</summary>
        static int[] Box(int[] px, int from, int to)
        {
            const int N = LookPieces.Front;
            var box = new[] { to, N, from, 0 };
            for (int y = 0; y < N; y++)
                for (int x = from; x < to; x++)
                {
                    if (((px[y * N + x] >> 24) & 255) != 255) continue;
                    box[0] = Math.Min(box[0], x); box[1] = Math.Min(box[1], y);
                    box[2] = Math.Max(box[2], x + 1); box[3] = Math.Max(box[3], y + 1);
                }
            return box;
        }

        static void Copy(int[] from, int[] box, int[] to, int left)
        {
            const int N = LookPieces.Front;
            int top = (PieceH - (box[3] - box[1])) / 2;
            for (int y = -2; y < box[3] - box[1] + 2; y++) // and the halo round it
                for (int x = -2; x < box[2] - box[0] + 2; x++)
                {
                    int fx = box[0] + x, fy = box[1] + y, tx = left + x, ty = top + y;
                    if (fx < 0 || fy < 0 || fx >= N || fy >= N || tx < 0 || ty < 0 || tx >= PieceW || ty >= PieceH) continue;
                    if (to[ty * PieceW + tx] == 0) to[ty * PieceW + tx] = from[fy * N + fx];
                }
        }

        static void ShineAll(Figure fig)
        {
            for (int y = 0; y < fig.N; y++)
                for (int x = 0; x < fig.N; x++)
                    if ((fig.Top(fig.At(x, y)) & 0xFFFFFF) == Glow) fig.Shine(x, y);
        }

        /// <summary>The hurt fighter: each pixel says which one of the frame it was turned from lies there, over what stays put
        /// (the soft shadow on the ground).</summary>
        static void Turn(LookSheet art, int[] o, int at, int from, int size)
        {
            int map = art.W * art.H / 2;
            for (int y = 0; y < size; y++)
                for (int x = 0; x < size; x++)
                {
                    int i = at + y * art.W + x, m = art.Px[map + i], was = from + ((m >> 8) & 255) * art.W + ((m >> 16) & 255);
                    bool ground = (m & 255) == 0 || o[was] == art.Px[was] && ((o[was] >> 24) & 255) < 255;
                    o[i] = ground ? art.Px[i] : Over(o[was], art.Px[i]);
                }
        }

        static Figure SideFigure(LookParts.Frame f, LookMix mix, int size)
        {
            var fig = new Figure(size);
            if (f.Head != null) Stamp(fig, fig.Head, mix.Head, LookPieces.SideHead, f.Head[0], f.Head[1]);
            if (f.Body != null) Stamp(fig, fig.Body, mix.Body, LookPieces.SideBody, f.Body[0], f.Body[1], mix.Body.Robed ? f.Cut : -1);
            if (f.Legs >= 0) Stamp(fig, fig.Legs, f.Body != null && mix.Body.Robed ? mix.Body : mix.Legs, LookPieces.SideLegs + f.Legs, 0, 0);
            return fig;
        }

        static void Stamp(Figure fig, int[] layer, LookPieces p, int cell, int dx, int dy, int cut = -1)
        {
            for (int y = 0; y < (cut < 0 ? LookPieces.Cell : cut + LookPieces.Edge - dy); y++)
                for (int x = 0; x < LookPieces.Cell; x++)
                    fig.Put(layer, x - LookPieces.Edge + dx, y - LookPieces.Edge + dy, p.SidePx(cell, x, y));
        }

        /// <summary>
        /// The portrait: the feet stay on the body's own ground, the legs reach up under its hem, and the head sits on its neck.
        /// A tall hat on a tall body would leave the picture: then they stand a little lower and the head is pulled in.
        /// </summary>
        static Figure FrontFigure(LookMix mix)
        {
            const int N = LookPieces.Front;
            LookPieces b = mix.Body, l = mix.Legs, hd = mix.Head;
            var fig = new Figure(N);
            int down = 0, headDy = b.Neck - hd.Neck;
            int feet = b.Robed ? Last(b, LookPieces.FrontBody) : Math.Max(Last(b, LookPieces.FrontBody), Last(b, LookPieces.FrontLegs));
            int over = Math.Max(0, -(First(hd, LookPieces.FrontHead) + headDy));
            down = Math.Max(0, Math.Min(over, N - 2 - feet));
            if (!b.Robed && !l.Robed)
            {
                int dy = Last(b, LookPieces.FrontLegs) - Last(l, LookPieces.FrontLegs), top = First(l, LookPieces.FrontLegs);
                for (int x = 0; x < N; x++)
                {
                    int cloth = l.FrontPx(LookPieces.FrontLegs, x, top);
                    if (l != b && (cloth >> 24) != 0)
                    {
                        int hidden = l.Colour(x > 15 ? 9 : 8);
                        for (int y = b.Hem - 2; y < top + dy; y++) fig.Put(fig.Legs, x, y + down, (hidden >> 24) != 0 ? hidden : cloth);
                    }
                    for (int y = 0; y < N; y++) fig.Put(fig.Legs, x, y + dy + down, l.FrontPx(LookPieces.FrontLegs, x, y));
                }
            }
            for (int y = 0; y < N; y++)
                for (int x = 0; x < N; x++)
                {
                    int i = fig.At(x, y), back = b.FrontPx(LookPieces.FrontBack, x, y);
                    if (fig.Legs[i] == 0) fig.Put(fig.Legs, x, y, back); // the ring on its back, behind everything
                    if (hd != b) fig.Put(fig.Body, x, y + down, b.FrontPx(LookPieces.FrontSlits, x, y));
                    fig.Put(fig.Head, x, y + headDy + over, hd.FrontPx(LookPieces.FrontHead, x, y));
                }
            for (int y = 0; y < N; y++)
                for (int x = 0; x < N; x++) fig.Put(fig.Body, x, y + down, b.FrontPx(LookPieces.FrontBody, x, y));
            return fig;
        }

        static int First(LookPieces p, int piece)
        {
            for (int y = 0; y < LookPieces.Front; y++)
                for (int x = 0; x < LookPieces.Front; x++) if ((p.FrontPx(piece, x, y) >> 24) != 0) return y;
            return LookPieces.Front;
        }

        static int Last(LookPieces p, int piece)
        {
            for (int y = LookPieces.Front - 1; y >= 0; y--)
                for (int x = 0; x < LookPieces.Front; x++) if ((p.FrontPx(piece, x, y) >> 24) != 0) return y;
            return -1;
        }

        static void PaintFrame(LookParts.Frame f, LookSheet art, Figure fig, LookMix mix, int[] o, int at, int size, bool portrait)
        {
            int map = art.W * art.H / 2;
            bool gloveGlow = (mix.Hands.Colour(2) & 0xFFFFFF) == Glow;
            if (fig.Glows) FindGlow(f, art, fig, at, size, portrait);
            int band = -3, dx = 0, dy = 0;
            for (int y = 0; y < size; y++)
            {
                while (band + 3 < f.Bands.Length && f.Bands[band + 3] <= y) { band += 3; dx = f.Bands[band + 1]; dy = f.Bands[band + 2]; }
                for (int x = 0; x < size; x++)
                {
                    int i = at + y * art.W + x, own = art.Px[i], m = art.Px[map + i], flags = (m >> 16) & 255, code = (m >> 8) & 255, glove = gloveGlow ? m & 255 : 0;
                    if (code > 0) own = code < KneeCode ? mix.Hands.Colour(code - 1) : mix.Knee.Colour(code - 1);
                    int sx = x - dx, sy = y - dy, part = 0, halo = 0;
                    if (flags != 0 && band >= 0 && sx >= -Pad && sy >= -Pad && sx < size + Pad && sy < size + Pad)
                    {
                        int s = fig.At(sx, sy);
                        part = Shown(fig, s, flags, portrait);
                        if (part == 0 && (flags & EdgeOn) != 0 && fig.Near[s] && fig.Top(s) == 0) part = Outline;
                        if (part == 0 && (flags & HaloOn) != 0 && fig.Top(s) == 0) halo = RingAlpha(fig.Ring[s]);
                    }
                    bool layer = (flags & OverAll) != 0; // the hand is a layer of its own, over the player
                    if (!layer) halo = Math.Max(halo, glove);
                    if (part != 0) own = (flags & Shade) != 0 ? Over(own, part) : part;
                    else if (halo > 0 && f.Whole) own = ((own >> 24) & 255) < 255 ? Halo(halo) : own;
                    else if (halo > 0) own = (flags & Shade) != 0 ? Over(own, Halo(halo)) : Over(Halo(halo), own);
                    if (glove > 0 && layer) own = Over(Halo(glove), own);
                    o[i] = own;
                }
            }
        }

        /// <summary>The part's pixel showing at s, 0 none.</summary>
        static int Shown(Figure fig, int s, int flags, bool portrait)
        {
            if (portrait) return (flags & BodyOn) != 0 ? fig.Top(s) : 0;
            if (fig.Head[s] != 0 && (flags & HeadOn) != 0) return fig.Head[s];
            if (fig.Body[s] != 0 && (flags & BodyOn) != 0) return fig.Body[s];
            return fig.Legs[s] != 0 && (flags & LegsOn) != 0 ? fig.Legs[s] : 0;
        }

        /// <summary>The halo round the glowing pixels: in a frame drawn as one picture, only round those that can be seen.</summary>
        static void FindGlow(LookParts.Frame f, LookSheet art, Figure fig, int at, int size, bool portrait)
        {
            Array.Clear(fig.Ring, 0, fig.Ring.Length);
            if (!f.Whole || f.Bands.Length != 3) { ShineAll(fig); return; }
            int map = art.W * art.H / 2, dx = f.Bands[1], dy = f.Bands[2];
            for (int y = 0; y < size; y++)
                for (int x = 0; x < size; x++)
                {
                    int px = x + dx, py = y + dy;
                    if (px < 0 || py < 0 || px >= size || py >= size) continue;
                    int flags = (art.Px[map + at + py * art.W + px] >> 16) & 255;
                    int part = (flags & Late) != 0 ? fig.Top(fig.At(x, y)) : Shown(fig, fig.At(x, y), flags, portrait);
                    if ((part & 0xFFFFFF) == Glow) fig.Shine(x, y);
                }
        }

        /// <summary>One see-through pixel over another, rounded as Pillow does (alpha_composite), so the picture matches ArtGen's.</summary>
        static int Over(int top, int under)
        {
            int ta = (top >> 24) & 255, ua = (under >> 24) & 255;
            if (ta == 255 || ua == 0) return ta == 0 ? under : top;
            if (ta == 0) return under;
            int all = ta * 255 + ua * (255 - ta), a = (int)((long)ta * 255 * 255 * 128 / all), b = 255 * 128 - a, c = 0;
            for (int s = 16; s >= 0; s -= 8)
            {
                int v = ((top >> s) & 255) * a + ((under >> s) & 255) * b + (128 << 7);
                c |= ((((v >> 8) + v) >> 8) >> 7) << s;
            }
            int alpha = all + 128;
            return ((((alpha >> 8) + alpha) >> 8) << 24) | c;
        }
    }
}
