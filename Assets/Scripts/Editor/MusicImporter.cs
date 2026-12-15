using UnityEditor;
using UnityEngine;

namespace Lemrov.EditorTools
{
    /// <summary>
    /// Streams the music tracks in Assets/Resources/Audio/Music from disk instead of decompressing whole songs into
    /// memory. Bump GetVersion() after changing these settings to reimport the music.
    /// </summary>
    public sealed class MusicImporter : AssetPostprocessor
    {
        const string Folder = "Assets/Resources/Audio/Music/";

        public override uint GetVersion() { return 1; }

        void OnPreprocessAudio()
        {
            if (!assetPath.StartsWith(Folder)) return;
            var ai = (AudioImporter)assetImporter;
            var s = ai.defaultSampleSettings;
            s.loadType = AudioClipLoadType.Streaming;
            ai.defaultSampleSettings = s;
        }
    }
}
