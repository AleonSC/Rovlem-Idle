using UnityEditor;
using UnityEngine;

namespace Lemrov.EditorTools
{
    /// <summary>
    /// Imports everything under Assets/Resources/Art as crisp pixel art: point filter, no compression,
    /// no mipmaps but for the title, the backgrounds' previews and the Cartography map (on phones the dimmed whole-scene loops are compressed, see <see cref="DimmedLoop"/>); the player's sprites, their outfits' parts and worn gear are readable (PlayerLook dresses them), and so are the scene backdrops (DayNight), the item, upgrade and Reaper's Hall icons (Art.Standing, BankPanel.Motion) and the house's furniture (HomePanel). Art/Cursors are imported as cursors (hardware cursor textures), readable too: Unity refuses to show an unreadable one. Bump GetVersion() after
    /// changing these settings to reimport the art.
    /// </summary>
    public sealed class PixelArtImporter : AssetPostprocessor
    {
        const string Folder = "Assets/Resources/Art/";

        public override uint GetVersion() { return 16; }

        /// <summary>The living light and combat style loops, which show at 20-45% strength: ASTC 4x4 takes a quarter of the
        /// memory (12 MB a sheet to 3) and its small colour shifts don't show there. Not the loops shown at full strength:
        /// the fight bars, the Daily tasks' hall, the Bank's vault, the Shop's store and the Reaper's; nor at 60%: the Trading Post
        /// (its merchant, "living_trading_booth_", shows at full strength). A new bright "living_" loop must be left out here too. The Background cosmetics' loops ("cosmetic_")
        /// are dark and always on screen (26 MB a sheet), so they are in.</summary>
        static bool DimmedLoop(string path)
        {
            const string Fx = Folder + "BackdropFx/";
            return path.StartsWith(Fx + "cosmetic_") || (path.StartsWith(Fx + "living_") || path.StartsWith(Fx + "style_"))
                && !path.StartsWith(Fx + "living_combat_bar_") && !path.StartsWith(Fx + "living_daily_")
                && !path.StartsWith(Fx + "living_bank_") && !path.StartsWith(Fx + "living_shop_")
                && !path.StartsWith(Fx + "living_reaperhall_") && !path.StartsWith(Fx + "living_trading_");
        }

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
            ti.maxTextureSize = 4096; // Unity's default of 2048 would shrink the longest strips (a thief's mark: 2240 px) and blur them
            ti.npotScale = TextureImporterNPOTScale.None;
            if (DimmedLoop(assetPath))
                foreach (var phone in new[] { "Android", "iPhone" }) // "iPhone" is Unity's name for iOS here
                    ti.SetPlatformTextureSettings(new TextureImporterPlatformSettings
                    {
                        name = phone, overridden = true, maxTextureSize = 4096, format = TextureImporterFormat.ASTC_4x4,
                    });
            // The "LEMROV." title is saved pre-upscaled 8x (Tools/ArtGen title_art): smooth filtering + mipmaps keep its
            // pixels even at the UI's fractional screen scales, where point filtering makes them jagged.
            // The Background cosmetics' previews are shown well under their size: smooth too.
            if (assetPath.StartsWith(Folder + "Ui/title_") || assetPath.StartsWith(Folder + "Backgrounds/Thumbs/"))
            {
                ti.filterMode = FilterMode.Trilinear;
                ti.mipmapEnabled = true;
                ti.mipmapFilter = TextureImporterMipFilter.BoxFilter;
            }
            // The Cartography map is drawn at a third of its size zoomed right out and a tenth on the minimap: mipmaps keep it
            // from shimmering there. Still point filtered, so it's crisp zoomed in.
            if (assetPath == Folder + "Ui/world_map.png") ti.mipmapEnabled = true;
            // The character customizer recolours the player's sprites from their pixels (PlayerLook); day and night
            // recolour the scene backdrops (DayNight).
            string file = System.IO.Path.GetFileNameWithoutExtension(assetPath);
            ti.isReadable = (assetPath.StartsWith(Folder + "Anim/") && (file.StartsWith("player_") || file.StartsWith("bg_") || file.StartsWith("gear_") || file.StartsWith("glove_"))) || assetPath == Folder + "Characters/player.png"
                || assetPath.StartsWith(Folder + "Parts/") // the outfits' parts, which PlayerLook puts together
                || assetPath.StartsWith(Folder + "WorkGear/") // what you wear for a skill, laid over its clips (WorkGear.cs)
                || assetPath.StartsWith(Folder + "Cursors/") // Cursor.SetCursor only takes readable textures
                || assetPath.StartsWith(Folder + "Home/piece_") // a click on a piece hits only what's drawn of it (HomePanel.Drawn)
                || assetPath.StartsWith(Folder + "Upgrades/") || assetPath.StartsWith(Folder + "Hall/") // stood on shelves by what is drawn (Art.Standing)
                || assetPath.StartsWith(Folder + "Items/"); // the same, and a dragged bank item's trail is in its colours (BankPanel.Motion)
        }
    }
}
