using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Rovlem.Util;

namespace Rovlem.Unity.UI
{
    /// <summary>
    /// Cheap change check for per-frame refreshes: feed it the values a text depends on and rebuild the
    /// string only when they changed (Ui.SetText alone still pays for building the string every frame).
    /// <code>if (new Stamp().Add(xp).Add(level).Changed(ref xpStamp)) Ui.SetText(...)</code>
    /// </summary>
    public struct Stamp
    {
        long h;
        public Stamp Add(long v) { unchecked { h = (h == 0 ? 1469598103 : h) * 1099511628211L ^ v; } return this; }
        public Stamp Add(double v) { return Add(BitConverter.DoubleToInt64Bits(v)); }
        public Stamp Add(bool v) { return Add(v ? 1L : 2L); }
        /// <summary>By reference (which item, which action), not by value.</summary>
        public Stamp Add(object o) { return Add(o == null ? 3L : (long)System.Runtime.CompilerServices.RuntimeHelpers.GetHashCode(o)); }
        /// <summary>True when the stamped values differ from last time, or the number format setting changed
        /// since (so text stamped with "12.3K" is rebuilt as "12,345").</summary>
        public bool Changed(ref long last)
        {
            long now = unchecked(h * 31 + Rovlem.Util.Format.Version);
            if (now == last) return false;
            last = now;
            return true;
        }
    }
}
