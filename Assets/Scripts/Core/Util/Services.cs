using System;

namespace Rovlem.Util
{
    /// <summary>Wall-clock source. Swap for a fake in tests to simulate time away.</summary>
    public interface IClock
    {
        DateTime UtcNow { get; }
    }

    public sealed class SystemClock : IClock
    {
        public DateTime UtcNow { get { return DateTime.UtcNow; } }
    }

    public sealed class FakeClock : IClock
    {
        public DateTime UtcNow { get; set; }
        public FakeClock(DateTime start) { UtcNow = start; }
        public void Advance(TimeSpan by) { UtcNow = UtcNow + by; }
    }

    /// <summary>Random source used by all game rolls (seedable for tests).</summary>
    public interface IRng
    {
        /// <summary>[0, 1)</summary>
        double NextDouble();
        /// <summary>Inclusive on both ends.</summary>
        int Range(int minInclusive, int maxInclusive);
    }

    public sealed class SystemRng : IRng
    {
        readonly Random random;
        public SystemRng() { random = new Random(); }
        public SystemRng(int seed) { random = new Random(seed); }
        public double NextDouble() { return random.NextDouble(); }
        public int Range(int minInclusive, int maxInclusive)
        {
            if (maxInclusive <= minInclusive) return minInclusive;
            return random.Next(minInclusive, maxInclusive + 1);
        }
    }
}
