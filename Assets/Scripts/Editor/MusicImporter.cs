using System.IO;
using UnityEditor;
using UnityEngine;

namespace Lemrov.EditorTools
{
    /// <summary>
    /// Streams the music tracks in Assets/Resources/Audio/Music from disk instead of decompressing whole songs into
    /// memory, and deletes a leftover generated <c>.wav</c> (Tools/SoundGen) when an own track has the same name:
    /// music loads by name, so with both Unity would play either one. Bump GetVersion() after changing these
    /// settings to reimport the music.
    /// </summary>
    public sealed class MusicImporter : AssetPostprocessor
    {
        const string Folder = "Assets/Resources/Audio/Music/";

        public override uint GetVersion() { return 2; }

        void OnPreprocessAudio()
        {
            if (!assetPath.StartsWith(Folder)) return;
            var ai = (AudioImporter)assetImporter;
            var s = ai.defaultSampleSettings;
            s.loadType = AudioClipLoadType.Streaming;
            ai.defaultSampleSettings = s;
        }

        static void OnPostprocessAllAssets(string[] imported, string[] deleted, string[] moved, string[] movedFrom)
        {
            foreach (var path in imported)
            {
                if (!path.StartsWith(Folder) || path.EndsWith(".wav") || path.EndsWith(".meta")) continue;
                var wav = Path.ChangeExtension(path, ".wav");
                if (!File.Exists(wav)) continue;
                EditorApplication.delayCall += () =>
                {
                    if (AssetDatabase.DeleteAsset(wav))
                        Debug.Log("[Audio] removed generated " + wav + ": own track " + path + " replaces it");
                };
            }
        }
    }
}
