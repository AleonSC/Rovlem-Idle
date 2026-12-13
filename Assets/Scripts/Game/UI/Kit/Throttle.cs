using UnityEngine;

namespace Lemrov.Unity.UI
{
    /// <summary>
    /// Time-based "at most every N seconds" gate for per-frame refreshes (real time, so it doesn't depend on the frame
    /// rate): <code>if (!check.Due(0.5f)) return;</code> Keep it in a non-readonly field (it's a struct).
    /// </summary>
    public struct Throttle
    {
        float next;

        /// <summary>True the first time and then once every <paramref name="interval"/> seconds.</summary>
        public bool Due(float interval)
        {
            float now = Time.unscaledTime;
            if (now < next) return false;
            next = now + interval;
            return true;
        }

        /// <summary>The next <see cref="Due"/> is true whatever the time.</summary>
        public void Reset() { next = float.MinValue; }
    }
}
