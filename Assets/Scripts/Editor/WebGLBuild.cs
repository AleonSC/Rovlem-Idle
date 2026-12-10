using System;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

namespace Rovlem.EditorTools
{
    /// <summary>
    /// Command-line WebGL build for CI (.github/workflows/webgl.yml): Rovlem.EditorTools.WebGLBuild.Build.
    /// The game needs no scene setup (GameBootstrap spawns everything), so this saves a scene with just a
    /// camera and builds it. Output: Builds/WebGL. Uses Unity's PWA template so phones can add it to the home screen.
    /// </summary>
    public static class WebGLBuild
    {
        const string ScenePath = "Assets/Scenes/Main.unity";
        const string OutDir = "Builds/WebGL";

        [MenuItem("Rovlem/Build WebGL")]
        public static void Build()
        {
            Directory.CreateDirectory("Assets/Scenes");
            var scene = EditorSceneManager.NewScene(NewSceneSetup.EmptyScene, NewSceneMode.Single);
            var cam = new GameObject("Main Camera").AddComponent<Camera>();
            cam.clearFlags = CameraClearFlags.SolidColor;
            cam.backgroundColor = Color.black;
            EditorSceneManager.SaveScene(scene, ScenePath);

            PlayerSettings.companyName = "Rovlem";
            PlayerSettings.productName = "Lemrov";
            var run = Environment.GetEnvironmentVariable("GITHUB_RUN_NUMBER");
            PlayerSettings.bundleVersion = "1.0." + (string.IsNullOrEmpty(run) ? "0" : run); // new cache name per build
            PlayerSettings.WebGL.template = "APPLICATION:PWA";
            // GitHub Pages can't send Content-Encoding headers for .br/.gz, so ship the files uncompressed.
            PlayerSettings.WebGL.compressionFormat = WebGLCompressionFormat.Disabled;
            PlayerSettings.WebGL.nameFilesAsHashes = true; // phones don't keep running an old cached build

            var options = new BuildPlayerOptions
            {
                scenes = new[] { ScenePath },
                locationPathName = OutDir,
                target = BuildTarget.WebGL,
                options = BuildOptions.None,
            };
            var report = BuildPipeline.BuildPlayer(options);
            Debug.Log("[Build] WebGL: " + report.summary.result + ", " + report.summary.totalErrors + " errors");
            if (Application.isBatchMode) EditorApplication.Exit(report.summary.result == UnityEditor.Build.Reporting.BuildResult.Succeeded ? 0 : 1);
        }
    }
}
