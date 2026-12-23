using System.Collections.Generic;
using System.IO;
using System.Text.RegularExpressions;
using UnityEditor;
using UnityEngine;
using UnityEngine.UIElements;

namespace Lemrov.EditorTools
{
    /// <summary>
    /// Relinks Lemrov.uss when Unity left out one of the style files it imports. If Unity reads Lemrov.uss while a new file in
    /// Styles/ isn't on disk yet (in the middle of a git pull), it drops that import and never looks again, so every screen
    /// that file styles shows as plain text. Runs when the editor loads and whenever a style file is imported.
    /// </summary>
    public sealed class StyleLinkCheck : AssetPostprocessor
    {
        const string Main = "Assets/Resources/UI/Lemrov.uss", Folder = "Assets/Resources/UI/";

        /// <summary>Set while the reimport below is being checked: one try, then an error instead of a loop.</summary>
        static bool relinked;

        [InitializeOnLoadMethod]
        static void OnLoad() { EditorApplication.delayCall += Check; }

        static void OnPostprocessAllAssets(string[] imported, string[] deleted, string[] moved, string[] movedFrom)
        {
            foreach (var path in imported)
                if (path.StartsWith(Folder) && path.EndsWith(".uss"))
                {
                    EditorApplication.delayCall -= Check;
                    EditorApplication.delayCall += Check;
                    return;
                }
        }

        static void Check()
        {
            var missing = Missing();
            if (missing.Count == 0) { relinked = false; return; }
            var names = string.Join(", ", missing.ToArray());
            if (relinked)
            {
                relinked = false;
                Debug.LogError("[UI] Lemrov.uss still leaves out " + names + ": look for an import error on that file above");
                return;
            }
            relinked = true;
            Debug.Log("[UI] Lemrov.uss was missing " + names + ": importing it again");
            foreach (var path in missing) AssetDatabase.ImportAsset(path, ImportAssetOptions.ForceUpdate);
            AssetDatabase.ImportAsset(Main, ImportAssetOptions.ForceUpdate);
            EditorApplication.delayCall -= Check;
            EditorApplication.delayCall += Check;
        }

        /// <summary>The style files Lemrov.uss names, and that exist, but that its imported asset doesn't hold.</summary>
        static List<string> Missing()
        {
            var missing = new List<string>();
            var sheet = AssetDatabase.LoadAssetAtPath<StyleSheet>(Main);
            if (sheet == null) return missing;
            var imports = new SerializedObject(sheet).FindProperty("imports");
            if (imports == null) return missing; // another Unity version keeps them elsewhere: nothing to check
            var linked = new HashSet<string>();
            for (int i = 0; i < imports.arraySize; i++)
            {
                var link = imports.GetArrayElementAtIndex(i).FindPropertyRelative("styleSheet");
                if (link == null) return missing;
                if (link.objectReferenceValue != null) linked.Add(AssetDatabase.GetAssetPath(link.objectReferenceValue));
            }
            foreach (Match m in Regex.Matches(File.ReadAllText(Main), "@import url\\(\"([^\"]+)\"\\)"))
            {
                var path = Folder + m.Groups[1].Value;
                if (!linked.Contains(path) && File.Exists(path)) missing.Add(path);
            }
            return missing;
        }
    }
}
