using System;
using System.IO;
using System.IO.Compression;
using System.Text;
using Lemrov;

/// <summary>Reads the game's own PNGs (8 bit RGBA or RGB, not interlaced: all ArtGen saves) into a LookSheet.</summary>
static class Png
{
    public static LookSheet Read(string path)
    {
        var f = File.ReadAllBytes(path);
        int w = 0, h = 0, bpp = 4;
        var packed = new MemoryStream();
        for (int at = 8; at < f.Length;)
        {
            int len = Int(f, at);
            string type = Encoding.ASCII.GetString(f, at + 4, 4);
            if (type == "IHDR")
            {
                w = Int(f, at + 8); h = Int(f, at + 12);
                if (f[at + 16] != 8 || (f[at + 17] != 6 && f[at + 17] != 2) || f[at + 20] != 0) throw new InvalidDataException(path + ": not a plain RGB(A) PNG");
                bpp = f[at + 17] == 6 ? 4 : 3;
            }
            else if (type == "IDAT") packed.Write(f, at + 8, len);
            at += len + 12;
        }
        packed.Position = 2; // past the zlib header
        int row = w * bpp;
        var raw = new byte[(row + 1) * h];
        using (var z = new DeflateStream(packed, CompressionMode.Decompress))
            for (int n = 0, got; n < raw.Length; n += got)
                if ((got = z.Read(raw, n, raw.Length - n)) <= 0) throw new InvalidDataException(path + ": cut short");
        var px = new int[w * h];
        var line = new byte[row];
        var above = new byte[row];
        for (int y = 0; y < h; y++)
        {
            int filter = raw[y * (row + 1)];
            for (int i = 0; i < row; i++)
            {
                int left = i >= bpp ? line[i - bpp] : 0, up = above[i], corner = i >= bpp ? above[i - bpp] : 0;
                int add = filter == 0 ? 0 : filter == 1 ? left : filter == 2 ? up : filter == 3 ? (left + up) / 2 : Paeth(left, up, corner);
                line[i] = (byte)(raw[y * (row + 1) + 1 + i] + add);
            }
            for (int x = 0; x < w; x++)
                px[y * w + x] = ((bpp == 4 ? line[x * 4 + 3] : 255) << 24) | (line[x * bpp] << 16) | (line[x * bpp + 1] << 8) | line[x * bpp + 2];
            var t = above; above = line; line = t;
        }
        return new LookSheet(w, h, px);
    }

    static int Paeth(int a, int b, int c)
    {
        int p = a + b - c, pa = Math.Abs(p - a), pb = Math.Abs(p - b), pc = Math.Abs(p - c);
        return pa <= pb && pa <= pc ? a : pb <= pc ? b : c;
    }

    static int Int(byte[] b, int i) { return (b[i] << 24) | (b[i + 1] << 16) | (b[i + 2] << 8) | b[i + 3]; }
}
