using System;
using System.Collections.Generic;
using System.IO;
using Lemrov;

/// <summary>
/// Paints outfit mixes with the game's own LookPainter and compares them with the pictures ArtGen drew (mixcheck.py).
/// Args: the parts folder, then a list of lines "Look|Anim clip head body legs hands picture.png".
/// </summary>
static class MixCheck
{
    static int Main(string[] args)
    {
        var parts = LookParts.Parse(File.ReadAllText(Path.Combine(args[0], "parts.txt")));
        var outfits = new Dictionary<string, LookPieces>();
        var clips = new Dictionary<string, LookSheet>();
        int bad = 0, seen = 0, worst = 0;
        foreach (var line in File.ReadAllLines(args[1]))
        {
            var w = line.Split(' ');
            var mix = new LookPieces[4];
            for (int i = 0; i < 4; i++)
                if (!outfits.TryGetValue(w[2 + i], out mix[i]))
                    mix[i] = outfits[w[2 + i]] = new LookPieces(Png.Read(Path.Combine(args[0], "Outfits/" + w[2 + i] + ".png")), parts.Cuts[w[2 + i]][0], parts.Cuts[w[2 + i]][1]);
            LookSheet art;
            string file = w[0] + "/" + w[1] + ".png";
            if (!clips.TryGetValue(file, out art)) art = clips[file] = Png.Read(Path.Combine(args[0], file));
            var clip = parts.Find(w[1]);
            var got = LookPainter.Paint(clip, art, new LookMix(mix[0], mix[1], mix[2], mix[3]), w[0] == "Look");
            var want = Png.Read(w[6]);
            seen++;
            int off = got.W != want.W || got.H != want.H ? int.MaxValue : 0, at = -1;
            for (int i = 0; off < int.MaxValue && i < got.Px.Length; i++)
                if (Far(got.Px[i], want.Px[i])) { off++; if (at < 0) at = i; }
            if (off == 0) continue;
            bad++;
            worst = Math.Max(worst, off);
            if (bad <= 40)
                Console.WriteLine("{0}: {1} px differ{2}", string.Join(" ", w, 0, 6), off, at < 0 ? "" : string.Format(", first at {0},{1}: {2:x8}, should be {3:x8}", at % got.W, at / got.W, got.Px[at], want.Px[at]));
        }
        Console.WriteLine("MIXES {0}: {1} of {2} pictures differ{3}", bad == 0 ? "OK" : "FAIL", bad, seen, bad == 0 ? "" : " (worst " + worst + " px)");
        return bad == 0 ? 0 : 1;
    }

    /// <summary>More than a rounding step apart. The colour of an invisible pixel doesn't matter.</summary>
    static bool Far(int a, int b)
    {
        if ((a >> 24) == 0 && (b >> 24) == 0) return false;
        for (int s = 0; s < 32; s += 8) if (Math.Abs(((a >> s) & 255) - ((b >> s) & 255)) > 1) return true;
        return false;
    }
}
