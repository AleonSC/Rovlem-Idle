// Minimal fake UnityEngine so Assets/Scripts/Game compiles without Unity (signatures only).
// Add members here when the game code starts using new Unity APIs.
#pragma warning disable 0067, 0649
using System;
namespace UnityEngine
{
    public class Object
    {
        public string name;
        public static void Destroy(Object o) { }
        public static void DontDestroyOnLoad(Object o) { }
    }
    public class GameObject : Object
    {
        public GameObject(string name) { }
        public T AddComponent<T>() where T : Component { return null; }
    }
    public class Component : Object { public GameObject gameObject; }
    public class Behaviour : Component { public bool enabled; }
    public class MonoBehaviour : Behaviour { }
    public class Collider2D : Behaviour { }
    public class AnimatorControllerParameter { public string name; }
    public class Animator : Behaviour
    {
        public AnimatorControllerParameter[] parameters;
        public void SetBool(string n, bool v) { }
        public void SetFloat(string n, float v) { }
        public void SetTrigger(string n) { }
    }
    public static class Application { public static string persistentDataPath; }
    public static class Time { public static float unscaledDeltaTime; public static float deltaTime; }
    public static class Screen { public static int width, height; }
    public static class Debug
    {
        public static void Log(object m) { }
        public static void LogWarning(object m) { }
        public static void LogError(object m) { }
        public static void LogException(Exception e) { }
    }
    public enum RuntimeInitializeLoadType { AfterSceneLoad, BeforeSceneLoad }
    [AttributeUsage(AttributeTargets.Method)] public class RuntimeInitializeOnLoadMethodAttribute : Attribute
    { public RuntimeInitializeOnLoadMethodAttribute(RuntimeInitializeLoadType t) { } }
    [AttributeUsage(AttributeTargets.Class, AllowMultiple = true)] public class RequireComponent : Attribute { public RequireComponent(Type t) { } }
    [AttributeUsage(AttributeTargets.Field)] public class HeaderAttribute : Attribute { public HeaderAttribute(string h) { } }
    [AttributeUsage(AttributeTargets.Field)] public class SerializeField : Attribute { }
    [AttributeUsage(AttributeTargets.Field)] public class TooltipAttribute : Attribute { public TooltipAttribute(string t) { } }
    public struct Vector2 { public float x, y; public Vector2(float x, float y) { this.x = x; this.y = y; } }
    public struct Rect { public Rect(float x, float y, float w, float h) { } }
    public class GUIStyle { public static implicit operator GUIStyle(string s) { return new GUIStyle(); } }
    public class GUILayoutOption { }
    public static class GUI { public static bool enabled; }
    public static class GUILayout
    {
        public static void BeginArea(Rect r) { }
        public static void EndArea() { }
        public static void Label(string t, params GUILayoutOption[] o) { }
        public static bool Button(string t, params GUILayoutOption[] o) { return false; }
        public static bool Toggle(bool v, string t, GUIStyle s, params GUILayoutOption[] o) { return v; }
        public static string TextField(string t, int max, params GUILayoutOption[] o) { return t; }
        public static void BeginHorizontal(params GUILayoutOption[] o) { }
        public static void BeginHorizontal(GUIStyle s, params GUILayoutOption[] o) { }
        public static void EndHorizontal() { }
        public static void BeginVertical(params GUILayoutOption[] o) { }
        public static void BeginVertical(GUIStyle s, params GUILayoutOption[] o) { }
        public static void EndVertical() { }
        public static Vector2 BeginScrollView(Vector2 p, params GUILayoutOption[] o) { return p; }
        public static void EndScrollView() { }
        public static void Space(float px) { }
        public static void FlexibleSpace() { }
        public static GUILayoutOption Width(float w) { return null; }
        public static GUILayoutOption Height(float h) { return null; }
    }
}
namespace UnityEngine.Events
{
    public class UnityEvent { public void Invoke() { } public void AddListener(Action a) { } }
}
