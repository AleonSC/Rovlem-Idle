using System.IO;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;

namespace Lemrov.EditorTools
{
    /// <summary>
    /// Copies the repo's <c>CHANGELOG.md</c> to <c>Assets/Resources/Changelog.txt</c> (git-ignored) when the editor
    /// loads and before every build, so the title screen's Changelog popup (<c>ChangelogPopup</c>) can load it as a
    /// TextAsset. CHANGELOG.md stays the one place to write changes.
    /// </summary>
    [InitializeOnLoad]
    public sealed class ChangelogSync : IPreprocessBuildWithReport
    {
        const string Source = "CHANGELOG.md";
        const string Target = "Assets/Resources/Changelog.txt";

        static ChangelogSync() { EditorApplication.delayCall += () => Sync(); }

        public int callbackOrder { get { return 0; } }

        public void OnPreprocessBuild(BuildReport report) { Sync(); }

        /// <summary>Copies the changelog when it changed (or the copy is missing) and reimports it.</summary>
        static void Sync()
        {
            if (!File.Exists(Source)) return;
            var text = File.ReadAllText(Source);
            if (File.Exists(Target) && File.ReadAllText(Target) == text) return;
            File.WriteAllText(Target, text);
            AssetDatabase.ImportAsset(Target);
        }
    }
}
