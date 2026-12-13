using UnityEditor;
using UnityEngine;

namespace Lemrov.EditorTools
{
    /// <summary>
    /// Imports everything under Assets/Resources/Art as crisp pixel art: point filter, no compression,
    /// no mipmaps; the player's sprites and their outfit copies are readable (PlayerLook dresses them). Art/Cursors are imported as cursors (hardware cursor textures). Bump GetVersion() after
    /// changing these settings to reimport the art.
    /// </summary>
    public sealed class PixelArtImporter : AssetPostprocessor
    {
        const string Folder = "Assets/Resources/Art/";

        public override uint GetVersion() { return 4; }

        void OnPreprocessTexture()
        {
            if (!assetPath.StartsWith(Folder)) return;
            var ti = (TextureImporter)assetImporter;
            ti.textureType = assetPath.StartsWith(Folder + "Cursors/") ? TextureImporterType.Cursor : TextureImporterType.Default;
            ti.filterMode = FilterMode.Point;
            ti.textureCompression = TextureImporterCompression.Uncompressed;
            ti.mipmapEnabled = false;
            ti.alphaIsTransparency = true;
            ti.wrapMode = TextureWrapMode.Clamp;
            ti.npotScale = TextureImporterNPOTScale.None;
            // The character customizer recolours the player's sprites from their pixels (PlayerLook).
            string file = System.IO.Path.GetFileNameWithoutExtension(assetPath);
            ti.isReadable = (assetPath.StartsWith(Folder + "Anim/") && file.StartsWith("player_")) || assetPath == Folder + "Characters/player.png"
                || assetPath.StartsWith(Folder + "Outfits/"); // the player redrawn per outfit
        }
    }
}
