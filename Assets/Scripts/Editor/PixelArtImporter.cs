using UnityEditor;
using UnityEngine;

namespace Rovlem.EditorTools
{
    /// <summary>
    /// Imports everything under Assets/Resources/Art as crisp pixel art: point filter, no compression,
    /// no mipmaps. Bump GetVersion() after changing these settings to reimport the art.
    /// </summary>
    public sealed class PixelArtImporter : AssetPostprocessor
    {
        const string Folder = "Assets/Resources/Art/";

        public override uint GetVersion() { return 1; }

        void OnPreprocessTexture()
        {
            if (!assetPath.StartsWith(Folder)) return;
            var ti = (TextureImporter)assetImporter;
            ti.textureType = TextureImporterType.Default;
            ti.filterMode = FilterMode.Point;
            ti.textureCompression = TextureImporterCompression.Uncompressed;
            ti.mipmapEnabled = false;
            ti.alphaIsTransparency = true;
            ti.wrapMode = TextureWrapMode.Clamp;
            ti.npotScale = TextureImporterNPOTScale.None;
        }
    }
}
