// Minimal fake UnityEngine so Assets/Scripts/Game compiles without Unity (signatures only).
// Add members here when the game code starts using new Unity APIs.
#pragma warning disable 0067, 0649
using System;
namespace UnityEngine
{
    // Real Unity also has this (an enum); it clashes with UIElements.PointerType when both namespaces are imported.
    public enum PointerType { Mouse, Touch, Pen }
    public class Object
    {
        public string name;
        public static void Destroy(Object o) { }
        public static void DontDestroyOnLoad(Object o) { }
        public static T FindAnyObjectByType<T>() where T : Object { return null; }
    }
    public class GameObject : Object
    {
        public GameObject(string name) { }
        public T AddComponent<T>() where T : Component { return null; }
        public void SetActive(bool v) { }
        public Transform transform;
    }
    public class Component : Object { public GameObject gameObject; public Transform transform; }
    public class Transform : Component { public void SetParent(Transform t) { } }
    public class ScriptableObject : Object { public static T CreateInstance<T>() where T : ScriptableObject { return null; } }
    public class AndroidJavaObject : IDisposable
    {
        public void Dispose() { }
        public T GetStatic<T>(string field) { return default(T); }
        public void CallStatic(string method, params object[] args) { }
    }
    public class AndroidJavaClass : AndroidJavaObject { public AndroidJavaClass(string name) { } }
    public class TextAsset : Object { public string text; }
    public static class Resources { public static T Load<T>(string path) where T : Object { return null; } public static void UnloadAsset(Object o) { } }
    public struct Color
    {
        public float r, g, b, a;
        public Color(float r, float g, float b, float a) { this.r = r; this.g = g; this.b = b; this.a = a; }
        public Color(float r, float g, float b) { this.r = r; this.g = g; this.b = b; this.a = 1; }
        public static Color Lerp(Color x, Color y, float t) { return x; }
        public static Color black, white, clear;
        public static bool operator ==(Color x, Color y) { return true; }
        public static bool operator !=(Color x, Color y) { return false; }
        public override bool Equals(object o) { return false; }
        public override int GetHashCode() { return 0; }
    }
    public static class ColorUtility { public static bool TryParseHtmlString(string s, out Color c) { c = new Color(); return false; } public static string ToHtmlStringRGB(Color c) { return ""; } }
    public struct Vector2Int { public Vector2Int(int x, int y) { } public static bool operator ==(Vector2Int a, Vector2Int b) { return true; } public static bool operator !=(Vector2Int a, Vector2Int b) { return false; } public override bool Equals(object o) { return false; } public override int GetHashCode() { return 0; } }
    public enum FilterMode { Point, Bilinear, Trilinear }
    public enum TextureWrapMode { Repeat, Clamp, Mirror, MirrorOnce }
    public class Texture : Object { public FilterMode filterMode; public TextureWrapMode wrapMode; public int width, height; }
    public enum SpriteMeshType { FullRect, Tight }
    public class Sprite : Object
    {
        public static Sprite Create(Texture2D t, Rect r, Vector2 pivot, float ppu, uint extrude, SpriteMeshType mesh) { return null; }
        public Rect rect { get { return new Rect(); } }
        public Texture2D texture { get { return null; } }
    }
    public enum TextureFormat { RGBA32, ARGB32 }
    public struct Color32 { public byte r, g, b, a; public Color32(byte r, byte g, byte b, byte a) { this.r = r; this.g = g; this.b = b; this.a = a; } public static Color32 Lerp(Color32 x, Color32 y, float t) { return x; } }
    public class Texture2D : Texture
    {
        public Texture2D(int w, int h, TextureFormat f, bool mip) { }
        public bool isReadable { get { return true; } }
        public Color32[] GetPixels32() { return null; }
        public void SetPixels32(Color32[] px) { }
        public void Apply(bool mips) { }
    }
    public enum RenderTextureFormat { ARGB32, Default }
    public class RenderTexture : Texture { public RenderTexture(int w, int h, int depth, RenderTextureFormat f) { } public bool Create() { return true; } public void Release() { } public bool IsCreated() { return true; } }
    public class Behaviour : Component { public bool enabled; }
    public enum CameraClearFlags { Skybox, SolidColor, Depth, Nothing }
    public class Camera : Behaviour { public CameraClearFlags clearFlags; public Color backgroundColor; }
    public class MonoBehaviour : Behaviour { public Coroutine StartCoroutine(System.Collections.IEnumerator r) { return null; } }
    public class YieldInstruction { }
    public sealed class Coroutine : YieldInstruction { }
    public sealed class WaitForEndOfFrame : YieldInstruction { }
    public class AsyncOperation : YieldInstruction { public bool isDone; public event Action<AsyncOperation> completed { add { } remove { } } }
    public static class ScreenCapture { public static Texture2D CaptureScreenshotAsTexture() { return null; } }
    public static class ImageConversion { public static byte[] EncodeToPNG(this Texture2D tex) { return null; } }
    public static class QualitySettings { public static int vSyncCount; }
    public static class Application { public static string persistentDataPath, temporaryCachePath; public static bool isFocused; public static bool isMobilePlatform; public static bool isEditor; public static bool isBatchMode; public static int targetFrameRate; public static string version; public static RuntimePlatform platform; public static void OpenURL(string url) { }
        public delegate void LogCallback(string condition, string stackTrace, LogType type);
        public static event LogCallback logMessageReceivedThreaded; static void Unused() { logMessageReceivedThreaded(null, null, LogType.Log); lowMemory(); }
        public delegate void LowMemoryCallback(); public static event LowMemoryCallback lowMemory; }
    public enum LogType { Error, Assert, Warning, Log, Exception }
    public enum RuntimePlatform { WindowsPlayer, OSXPlayer, LinuxPlayer, Android, IPhonePlayer, WebGLPlayer }
    public class AudioClip : Object { public float length; }
    public enum AudioClipLoadType { DecompressOnLoad, CompressedInMemory, Streaming }
    public class AudioListener : Behaviour { }
    public class AudioSource : Behaviour
    {
        public AudioClip clip; public bool loop; public float volume, pitch; public bool isPlaying;
        public void Play() { } public void Stop() { } public void PlayOneShot(AudioClip c, float v) { }
    }
    public static class Random { public static float Range(float a, float b) { return a; } public static int Range(int a, int b) { return a; } }
    public static class GUIUtility { public static string systemCopyBuffer { get; set; } }
    public static class PlayerPrefs
    {
        public static int GetInt(string k, int d) { return d; }
        public static float GetFloat(string k, float d) { return d; }
        public static string GetString(string k, string d) { return d; }
        public static void SetInt(string k, int v) { }
        public static void SetFloat(string k, float v) { }
        public static void SetString(string k, string v) { }
        public static void DeleteKey(string k) { }
        public static bool HasKey(string k) { return false; }
        public static void Save() { }
    }
    public static class Mathf
    {
        public static float Clamp01(float v) { return Math.Max(0f, Math.Min(1f, v)); }
        public static float Pow(float a, float b) { return (float)Math.Pow(a, b); }
        public static int FloorToInt(float v) { return (int)Math.Floor(v); }
        public static int CeilToInt(float v) { return (int)Math.Ceiling(v); }
        public static int Max(int a, int b) { return Math.Max(a, b); }
        public static int Min(int a, int b) { return Math.Min(a, b); }
        public static int RoundToInt(float v) { return (int)Math.Round(v); }
        public static float MoveTowards(float a, float b, float d) { return a; }
        public static float Abs(float v) { return Math.Abs(v); }
        public static float Atan2(float y, float x) { return (float)Math.Atan2(y, x); }
        public static float Max(float a, float b) { return Math.Max(a, b); }
        public static float Lerp(float a, float b, float t) { return a + (b - a) * t; }
        public static float Exp(float v) { return (float)Math.Exp(v); }
        public static float Round(float v) { return (float)Math.Round(v); }
        public static float Min(float a, float b) { return Math.Min(a, b); }
        public static float Clamp(float v, float a, float b) { return Math.Max(a, Math.Min(b, v)); }
        public static int Clamp(int v, int a, int b) { return Math.Max(a, Math.Min(b, v)); }
        public static float Sin(float v) { return (float)Math.Sin(v); }
        public static float Cos(float v) { return (float)Math.Cos(v); }
        public static float Sqrt(float v) { return (float)Math.Sqrt(v); }
        public static float Floor(float v) { return (float)Math.Floor(v); }
        public static float Ceil(float v) { return (float)Math.Ceiling(v); }
        public const float PI = (float)Math.PI, Deg2Rad = (float)(Math.PI / 180), Rad2Deg = (float)(180 / Math.PI);
    }
    public static class Input { public static int touchCount; }
    public static class Time { public static float unscaledDeltaTime, deltaTime, unscaledTime; public static int frameCount; }
    public static class Screen { public static int width, height; public static Rect safeArea; public static float dpi; public static ScreenOrientation orientation; public static bool autorotateToPortrait, autorotateToPortraitUpsideDown, autorotateToLandscapeLeft, autorotateToLandscapeRight; }
    public enum ScreenOrientation { Portrait, PortraitUpsideDown, LandscapeLeft, LandscapeRight, AutoRotation }
    public enum DeviceType { Unknown, Handheld, Console, Desktop }
    public static class SystemInfo { public static DeviceType deviceType; public static string operatingSystem, deviceModel; }
    public static class Debug
    {
        public static void Log(object m) { }
        public static void LogWarning(object m) { }
        public static void LogError(object m) { }
        public static void LogException(Exception e) { }
    }
    public enum RuntimeInitializeLoadType { AfterSceneLoad, BeforeSceneLoad, SubsystemRegistration }
    [AttributeUsage(AttributeTargets.Method)] public class RuntimeInitializeOnLoadMethodAttribute : Attribute
    { public RuntimeInitializeOnLoadMethodAttribute(RuntimeInitializeLoadType t) { } }
    [AttributeUsage(AttributeTargets.Class, AllowMultiple = true)] public class RequireComponent : Attribute { public RequireComponent(Type t) { } }
    [AttributeUsage(AttributeTargets.Field)] public class HeaderAttribute : Attribute { public HeaderAttribute(string h) { } }
    [AttributeUsage(AttributeTargets.Field)] public class SerializeField : Attribute { }
    [AttributeUsage(AttributeTargets.Class)] public class CreateAssetMenuAttribute : Attribute { public string fileName, menuName; public int order; }
    [AttributeUsage(AttributeTargets.Field)] public class TooltipAttribute : Attribute { public TooltipAttribute(string t) { } }
    public struct Vector2 { public float x, y; public Vector2(float x, float y) { this.x = x; this.y = y; } public static Vector2 zero; public static Vector2 one; public static Vector2 operator *(Vector2 v, float f) { return v; } public static Vector2 operator -(Vector2 a, Vector2 b) { return new Vector2(a.x - b.x, a.y - b.y); } public static Vector2 operator +(Vector2 a, Vector2 b) { return new Vector2(a.x + b.x, a.y + b.y); } public static Vector2 operator /(Vector2 v, float f) { return new Vector2(v.x / f, v.y / f); } public float magnitude { get { return (float)Math.Sqrt(x * x + y * y); } } public static float Distance(Vector2 a, Vector2 b) { return (a - b).magnitude; } public static Vector2 Lerp(Vector2 a, Vector2 b, float t) { return a; } public static Vector2 LerpUnclamped(Vector2 a, Vector2 b, float t) { return a; } }
    public enum CursorMode { Auto, ForceSoftware }
    public static class Cursor { public static void SetCursor(Texture2D t, Vector2 hotspot, CursorMode mode) { } }
    public struct Rect { public float x, y, width, height; public Rect(float x, float y, float w, float h) { this.x = x; this.y = y; width = w; height = h; } public float xMin { get { return x; } } public float yMin { get { return y; } } public float xMax { get { return x + width; } } public float yMax { get { return y + height; } } public Vector2 position { get { return new Vector2(x, y); } } public Vector2 center { get { return new Vector2(x + width / 2, y + height / 2); } } public static Rect MinMaxRect(float x0, float y0, float x1, float y1) { return new Rect(x0, y0, x1 - x0, y1 - y0); } public static bool operator ==(Rect a, Rect b) { return a.x == b.x && a.y == b.y && a.width == b.width && a.height == b.height; } public static bool operator !=(Rect a, Rect b) { return !(a == b); } public override bool Equals(object o) { return o is Rect && this == (Rect)o; } public override int GetHashCode() { return 0; } }
    public struct Vector3 { public float x, y, z; public Vector3(float x, float y, float z) { this.x = x; this.y = y; this.z = z; } public static Vector3 Lerp(Vector3 a, Vector3 b, float t) { return a; } public static bool operator ==(Vector3 a, Vector3 b) { return a.x == b.x && a.y == b.y && a.z == b.z; } public static bool operator !=(Vector3 a, Vector3 b) { return !(a == b); } public override bool Equals(object o) { return false; } public override int GetHashCode() { return 0; } public static Vector3 operator *(Vector3 a, float d) { return new Vector3(a.x * d, a.y * d, a.z * d); } public static implicit operator Vector2(Vector3 v) { return new Vector2(v.x, v.y); } }
}
namespace UnityEngine.Networking
{
    public interface IMultipartFormSection { }
    public class MultipartFormDataSection : IMultipartFormSection { public MultipartFormDataSection(string name, string data) { } }
    public class MultipartFormFileSection : IMultipartFormSection { public MultipartFormFileSection(string name, byte[] data, string fileName, string contentType) { } }
    public class UnityWebRequestAsyncOperation : AsyncOperation { }
    public class UnityWebRequest : IDisposable
    {
        public enum Result { InProgress, Success, ConnectionError, ProtocolError, DataProcessingError }
        public static UnityWebRequest Post(string uri, System.Collections.Generic.List<IMultipartFormSection> form) { return new UnityWebRequest(); }
        public int timeout;
        public Result result;
        public long responseCode;
        public string error;
        public UnityWebRequestAsyncOperation SendWebRequest() { return new UnityWebRequestAsyncOperation(); }
        public void Dispose() { }
    }
}
namespace UnityEngine.Events
{
    public class UnityEvent { public void Invoke() { } public void AddListener(Action a) { } }
}

namespace UnityEngine.UIElements
{
    public struct Cursor { }
    public enum DisplayStyle { Flex, None }
    public enum Visibility { Visible, Hidden }
    public enum PickingMode { Position, Ignore }
    public enum ScrollViewMode { Vertical, Horizontal, VerticalAndHorizontal }
    public enum PanelScaleMode { ConstantPixelSize, ConstantPhysicalSize, ScaleWithScreenSize }
    public enum PanelScreenMatchMode { MatchWidthOrHeight, Shrink, Expand }
    public struct Length { public static Length Percent(float v) { return new Length(); } public static implicit operator Length(float f) { return new Length(); } }
    public struct Translate { public Translate(Length x, Length y) { } }
    public struct Scale { public Scale(Vector2 s) { } }
    public struct Angle { public static Angle Degrees(float v) { return new Angle(); } }
    public struct Rotate { public Rotate(Angle a) { } }
    public struct StyleRotate { public static implicit operator StyleRotate(Rotate r) { return new StyleRotate(); } public static implicit operator StyleRotate(StyleKeyword k) { return new StyleRotate(); } }
    public struct StyleTranslate { public static implicit operator StyleTranslate(Translate t) { return new StyleTranslate(); } public static implicit operator StyleTranslate(StyleKeyword k) { return new StyleTranslate(); } }
    public struct StyleScale { public static implicit operator StyleScale(Scale s) { return new StyleScale(); } public static implicit operator StyleScale(StyleKeyword k) { return new StyleScale(); } }
    public struct StyleLength { public static implicit operator StyleLength(Length l) { return new StyleLength(); } public static implicit operator StyleLength(float f) { return new StyleLength(); } public static implicit operator StyleLength(StyleKeyword k) { return new StyleLength(); } public StyleLength(StyleKeyword k) { } public StyleLength(float f) { } }
    public struct StyleColor { public static implicit operator StyleColor(Color c) { return new StyleColor(); } public static implicit operator StyleColor(StyleKeyword k) { return new StyleColor(); } }
    public struct StyleFloat { public static implicit operator StyleFloat(float f) { return new StyleFloat(); } public StyleFloat(StyleKeyword k) { } }
    public struct StyleEnum<T> { public static implicit operator StyleEnum<T>(T v) { return new StyleEnum<T>(); } public static implicit operator StyleEnum<T>(StyleKeyword k) { return new StyleEnum<T>(); } }
    public class IResolvedStyle
    {
        public Color backgroundColor, color, borderLeftColor, borderRightColor;
        public float borderTopLeftRadius, borderLeftWidth, borderTopWidth, width, height, marginTop;
        public DisplayStyle display;
        public Position position;
    }
    public class IStyle
    {
        public StyleLength flexBasis, width, height, left, top, right, bottom, marginLeft, marginTop, marginBottom, paddingBottom, letterSpacing, minHeight;
        public StyleColor backgroundColor, color, borderTopColor, borderBottomColor, borderLeftColor, borderRightColor, unityBackgroundImageTintColor;
        public StyleFloat opacity, flexGrow, flexShrink;
        public StyleTranslate translate;
        public StyleScale scale;
        public StyleRotate rotate;
        public StyleEnum<DisplayStyle> display;
        public StyleEnum<Visibility> visibility;
        public StyleEnum<Position> position;
        public StyleBackground backgroundImage;
        public StyleBackgroundSize backgroundSize;
        public StyleBackgroundPosition backgroundPositionX;
    }
    public enum Position { Relative, Absolute }
    public enum StyleKeyword { Undefined, Null, Auto, None, Initial }
    public struct StyleBackground { public StyleBackground(Texture2D t) { } public StyleBackground(Sprite s) { } public StyleBackground(StyleKeyword k) { } public StyleBackground(Background b) { } public static implicit operator StyleBackground(StyleKeyword k) { return new StyleBackground(k); } }
    public enum BackgroundPositionKeyword { Center, Top, Bottom, Left, Right }
    public struct BackgroundPosition { public BackgroundPosition(BackgroundPositionKeyword k, Length offset) { } }
    public struct StyleBackgroundPosition { public static implicit operator StyleBackgroundPosition(BackgroundPosition p) { return new StyleBackgroundPosition(); } public static implicit operator StyleBackgroundPosition(StyleKeyword k) { return new StyleBackgroundPosition(); } }
    public struct BackgroundSize { public BackgroundSize(Length x, Length y) { } }
    public struct StyleBackgroundSize { public static implicit operator StyleBackgroundSize(BackgroundSize s) { return new StyleBackgroundSize(); } public static implicit operator StyleBackgroundSize(StyleKeyword k) { return new StyleBackgroundSize(); } }
    public struct Background { public static Background FromRenderTexture(RenderTexture t) { return new Background(); } }
    public class StyleSheet : ScriptableObject { }
    public class ThemeStyleSheet : StyleSheet { }
    public class VisualElementStyleSheetSet { public void Add(StyleSheet s) { } }
    public class EventBase { public void StopPropagation() { } public void StopImmediatePropagation() { } public IEventHandler target; }
    public interface IEventHandler { }
    public class EventBase<T> : EventBase where T : EventBase<T>, new() { }
    public class ClickEvent : EventBase<ClickEvent> { public Vector3 position, localPosition; }
    public class ChangeEvent<T> : EventBase<ChangeEvent<T>> { public T previousValue, newValue; }
    public interface INotifyValueChanged<T> { T value { get; set; } }
    public static class INotifyValueChangedExtensions
    {
        public static bool RegisterValueChangedCallback<T>(this INotifyValueChanged<T> control, EventCallback<ChangeEvent<T>> callback) { return true; }
    }
    public class WheelEvent : EventBase<WheelEvent> { public Vector3 delta; public Vector2 localMousePosition; }
    public class PointerDownEvent : EventBase<PointerDownEvent> { public int pointerId; public Vector3 position, localPosition; public string pointerType; public int button; }
    public class PointerMoveEvent : EventBase<PointerMoveEvent> { public int pointerId; public Vector3 position, localPosition; public int pressedButtons; }
    public class PointerCaptureOutEvent : EventBase<PointerCaptureOutEvent> { }
    public class PointerCancelEvent : EventBase<PointerCancelEvent> { public int pointerId; }
    public enum LineJoin { Miter, Bevel, Round }
    public class Painter2D
    {
        public float lineWidth; public Color strokeColor, fillColor; public LineJoin lineJoin;
        public void BeginPath() { } public void MoveTo(Vector2 p) { } public void LineTo(Vector2 p) { } public void Stroke() { } public void Fill() { } public void ClosePath() { }
        public void Arc(Vector2 center, float radius, Angle startAngle, Angle endAngle) { }
    }
    public class MeshGenerationContext { public Painter2D painter2D; public MeshWriteData Allocate(int vertexCount, int indexCount, Texture texture = null) { return null; } }
    public struct Vertex { public static readonly float nearZ; public Vector3 position; public Color32 tint; public Vector2 uv; }
    public class MeshWriteData { public Rect uvRegion { get { return new Rect(); } } public void SetNextVertex(Vertex v) { } public void SetNextIndex(ushort i) { } }
    public class PointerEnterEvent : EventBase<PointerEnterEvent> { public int pointerId; public Vector3 position; public string pointerType; }
    public class PointerLeaveEvent : EventBase<PointerLeaveEvent> { public int pointerId; public Vector3 position; }
    public class PointerOverEvent : EventBase<PointerOverEvent> { public int pointerId; public Vector3 position; public string pointerType; }
    public static class PointerType { public static readonly string mouse = "mouse", touch = "touch", pen = "pen"; }
    public class PointerUpEvent : EventBase<PointerUpEvent> { public int pointerId; public Vector3 position; public string pointerType; }
    public static class PointerCaptureHelper
    {
        public static void CapturePointer(this VisualElement e, int id) { }
        public static void ReleasePointer(this VisualElement e, int id) { }
        public static bool HasPointerCapture(this VisualElement e, int id) { return false; }
    }
    public delegate void EventCallback<in TEventType>(TEventType evt);
    public class IPanel { public VisualElement visualTree; public VisualElement Pick(Vector2 point) { return null; } }
    public enum TrickleDown { NoTrickleDown, TrickleDown }
    public enum KeyCode { None, F1, Return, KeypadEnter }
    public class AttachToPanelEvent : EventBase<AttachToPanelEvent> { }
    public class DetachFromPanelEvent : EventBase<DetachFromPanelEvent> { }
    public class KeyDownEvent : EventBase<KeyDownEvent> { public KeyCode keyCode; }
    public class GeometryChangedEvent : EventBase<GeometryChangedEvent> { public Rect oldRect { get; } public Rect newRect { get; } }
    public class CustomStyleResolvedEvent : EventBase<CustomStyleResolvedEvent> { public ICustomStyle customStyle; }
    public struct CustomStyleProperty<T> { public CustomStyleProperty(string name) { } }
    public interface ICustomStyle { bool TryGetValue(CustomStyleProperty<Color> p, out Color c); }
    [System.Flags] public enum UsageHints { None = 0, DynamicTransform = 1, GroupTransform = 2 }
    public class FocusOutEvent : EventBase<FocusOutEvent> { }
    public interface IVisualElementScheduledItem { IVisualElementScheduledItem Every(long intervalMs); IVisualElementScheduledItem Until(System.Func<bool> stop); IVisualElementScheduledItem StartingIn(long delayMs); }
    public interface IVisualElementScheduler { IVisualElementScheduledItem Execute(System.Action a); }
    public class VisualElement
    {
        public IVisualElementScheduler schedule;
        public UsageHints usageHints;
        public ICustomStyle customStyle;
        public string name; // no "tooltip": Unity only shows it in the editor, so the UI uses HoverCard.Hint
        public void Focus() { }
        public bool enabledSelf;
        public object userData;
        public IStyle style = new IStyle();
        public IResolvedStyle resolvedStyle = new IResolvedStyle();
        public VisualElementStyleSheetSet styleSheets = new VisualElementStyleSheetSet();
        public PickingMode pickingMode;
        public bool focusable;
        public IPanel panel;
        public VisualElement parent;
        public int childCount;
        public Rect layout;
        public void Add(VisualElement child) { }
        public bool Contains(VisualElement child) { return false; }
        public event System.Action<MeshGenerationContext> generateVisualContent;
        public void MarkDirtyRepaint() { if (generateVisualContent != null) { } }
        public Rect contentRect;
        public virtual VisualElement contentContainer { get { return this; } }
        public Hierarchy hierarchy;
        public struct Hierarchy { public void Add(VisualElement child) { } public void Insert(int index, VisualElement child) { } }
        public void BringToFront() { }
        public void PlaceBehind(VisualElement sibling) { }
        public void PlaceInFront(VisualElement sibling) { }
        public void SendToBack() { }
        public int IndexOf(VisualElement child) { return 0; }
        public void Insert(int index, VisualElement child) { }
        public void Clear() { }
        public System.Collections.Generic.IEnumerable<VisualElement> Children() { return new VisualElement[0]; }
        public void RemoveFromHierarchy() { }
        public VisualElement this[int index] { get { return null; } }
        public void AddToClassList(string c) { }
        public void RemoveFromClassList(string c) { }
        public void ToggleInClassList(string c) { }
        public void EnableInClassList(string c, bool on) { }
        public bool ClassListContains(string c) { return false; }
        public void SetEnabled(bool v) { }
        public bool enabledInHierarchy;
        public void RegisterCallback<T>(EventCallback<T> cb) where T : EventBase<T>, new() { }
        public void UnregisterCallback<T>(EventCallback<T> cb) where T : EventBase<T>, new() { }
        public void RegisterCallback<T>(EventCallback<T> cb, TrickleDown t) where T : EventBase<T>, new() { }
        public Rect worldBound;
        public Vector2 WorldToLocal(Vector2 p) { return p; }
    }
    public class TextElement : VisualElement { public string text; public bool enableRichText; }
    public struct UQueryState<T> where T : VisualElement { public void ForEach(Action<T> f) { } }
    public class UQueryBuilder<T> where T : VisualElement { public void ForEach(Action<T> f) { } public UQueryState<T> Build() { return new UQueryState<T>(); } }
    public static class UQueryExtensions
    {
        public static UQueryBuilder<VisualElement> Query(this VisualElement e, string name = null, string className = null) { return new UQueryBuilder<VisualElement>(); }
    }
    public class Label : TextElement { public Label() { } public Label(string text) { } }
    public class Button : TextElement { public Button() { } public Button(System.Action clickEvent) { } }
    public interface ITextEdition { string placeholder { get; set; } bool hidePlaceholderOnFocus { get; set; } }
    public class TextField : VisualElement, INotifyValueChanged<string> { public string value { get; set; } public int maxLength; public bool multiline; public ITextEdition textEdition; }
    // No ScrollView on purpose: scrolling lists use Carousel (no scrollbars), so using one fails this check.
    public class PanelSettings : ScriptableObject
    {
        public ThemeStyleSheet themeStyleSheet;
        public PanelScaleMode scaleMode;
        public PanelScreenMatchMode screenMatchMode;
        public Vector2Int referenceResolution;
        public float match;
        public float sortingOrder;
        public RenderTexture targetTexture;
        public bool clearColor;
        public Color colorClearValue;
        public void SetScreenToPanelSpaceFunction(System.Func<Vector2, Vector2> f) { }
    }
    public class UIDocument : MonoBehaviour { public PanelSettings panelSettings; public VisualElement rootVisualElement; }
}

namespace UnityEditor
{
    public class AssetImporter : UnityEngine.Object { }
    public enum TextureImporterType { Default, NormalMap, GUI, Sprite, Cursor }
    public enum TextureImporterCompression { Uncompressed, Compressed, CompressedHQ, CompressedLQ }
    public enum TextureImporterNPOTScale { None, ToNearest, ToLarger, ToSmaller }
    public enum TextureImporterMipFilter { BoxFilter, KaiserFilter }
    public enum TextureImporterFormat { Automatic = -1, ASTC_4x4 = 48 }
    public sealed class TextureImporterPlatformSettings { public string name; public bool overridden; public int maxTextureSize; public TextureImporterFormat format; }
    public class TextureImporter : AssetImporter
    {
        public TextureImporterType textureType;
        public UnityEngine.FilterMode filterMode;
        public TextureImporterCompression textureCompression;
        public bool mipmapEnabled, alphaIsTransparency, isReadable;
        public UnityEngine.TextureWrapMode wrapMode;
        public TextureImporterNPOTScale npotScale;
        public int maxTextureSize;
        public TextureImporterMipFilter mipmapFilter;
        public void SetPlatformTextureSettings(TextureImporterPlatformSettings platformSettings) { }
    }
    public struct AudioImporterSampleSettings { public UnityEngine.AudioClipLoadType loadType; }
    public class AudioImporter : AssetImporter { public AudioImporterSampleSettings defaultSampleSettings; }
    public class AssetPostprocessor
    {
        public string assetPath;
        public AssetImporter assetImporter;
        public virtual uint GetVersion() { return 0; }
    }
}

namespace UnityEngine.Scripting
{
    [AttributeUsage(AttributeTargets.All)] public sealed class PreserveAttribute : Attribute { }
}

namespace UnityEngine.SceneManagement
{
    public struct Scene { }
}

namespace UnityEditor
{
    public sealed class MenuItem : System.Attribute { public MenuItem(string path) { } }
    public static class EditorUtility { public static string OpenFilePanel(string title, string directory, string extension) { return null; } }
    public static class EditorApplication { public static void Exit(int code) { } public static System.Action delayCall; }
    [System.Flags] public enum ImportAssetOptions { Default = 0, ForceUpdate = 1 }
    public static class AssetDatabase
    {
        public static bool DeleteAsset(string path) { return false; }
        public static void ImportAsset(string path, ImportAssetOptions options = ImportAssetOptions.Default) { }
        public static T LoadAssetAtPath<T>(string path) where T : UnityEngine.Object { return null; }
        public static string GetAssetPath(UnityEngine.Object asset) { return null; }
    }
    public class SerializedObject { public SerializedObject(UnityEngine.Object o) { } public SerializedProperty FindProperty(string path) { return null; } }
    public class SerializedProperty
    {
        public int arraySize { get; set; }
        public UnityEngine.Object objectReferenceValue { get; set; }
        public SerializedProperty GetArrayElementAtIndex(int index) { return null; }
        public SerializedProperty FindPropertyRelative(string path) { return null; }
    }
    [System.AttributeUsage(System.AttributeTargets.Method)] public sealed class InitializeOnLoadMethodAttribute : System.Attribute { }
    [System.AttributeUsage(System.AttributeTargets.Class)] public sealed class InitializeOnLoadAttribute : System.Attribute { }
    public enum BuildTarget { WebGL, Android, iOS }
    [System.Flags] public enum BuildOptions { None = 0 }
    public struct BuildPlayerOptions
    {
        public string[] scenes; public string locationPathName; public BuildTarget target; public BuildOptions options;
    }
    public static class BuildPipeline
    {
        public static Build.Reporting.BuildReport BuildPlayer(BuildPlayerOptions o) { return null; }
    }
    public enum WebGLCompressionFormat { Brotli, Gzip, Disabled }
    public static class PlayerSettings
    {
        public static string companyName, productName, bundleVersion;
        public static class WebGL
        {
            public static string template;
            public static WebGLCompressionFormat compressionFormat;
            public static bool nameFilesAsHashes;
        }
    }
}

namespace UnityEditor.Build.Reporting
{
    public enum BuildResult { Unknown, Succeeded, Failed, Cancelled }
    public struct BuildSummary { public BuildResult result; public int totalErrors; }
    public class BuildReport { public BuildSummary summary; }
}

namespace UnityEditor.Build
{
    public interface IOrderedCallback { int callbackOrder { get; } }
    public interface IPreprocessBuildWithReport : IOrderedCallback { void OnPreprocessBuild(Reporting.BuildReport report); }
}

namespace UnityEditor.SceneManagement
{
    public enum NewSceneSetup { EmptyScene, DefaultGameObjects }
    public enum NewSceneMode { Single, Additive }
    public static class EditorSceneManager
    {
        public static UnityEngine.SceneManagement.Scene NewScene(NewSceneSetup s, NewSceneMode m) { return default(UnityEngine.SceneManagement.Scene); }
        public static bool SaveScene(UnityEngine.SceneManagement.Scene s, string path) { return true; }
    }
}
