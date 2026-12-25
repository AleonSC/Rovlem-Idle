using System;
using System.Collections.Generic;
using System.Diagnostics;
using Lemrov.Save;

namespace Lemrov
{
    /// <summary>Phone notifications the game can send while the player is away.</summary>
    public enum NotifyKind { QueueDone, Death, OfflineCap, CropsRipe, AnimalsCare }

    /// <summary>
    /// The player's notification choices, per profile (saved as <c>"notify"</c>). Nothing is sent until the
    /// first-launch question is answered (<see cref="Asked"/>): yes turns every kind on, no turns them all off, and
    /// Settings → Alerts changes each one.
    /// </summary>
    public sealed class NotifyPrefs
    {
        public static readonly NotifyKind[] All = { NotifyKind.QueueDone, NotifyKind.Death, NotifyKind.OfflineCap, NotifyKind.CropsRipe, NotifyKind.AnimalsCare };

        /// <summary>The first-launch question was answered (either way).</summary>
        public bool Asked;
        readonly HashSet<NotifyKind> on = new HashSet<NotifyKind>();

        public bool On(NotifyKind k) { return on.Contains(k); }
        public void Set(NotifyKind k, bool value) { if (value) on.Add(k); else on.Remove(k); }
        public bool Any { get { return on.Count > 0; } }

        /// <summary>The first-launch answer: every kind on (yes) or off (no).</summary>
        public void Answer(bool yes)
        {
            Asked = true;
            foreach (var k in All) Set(k, yes);
        }

        /// <summary>Save id of a kind (stable: renaming the enum must not change it).</summary>
        public static string Id(NotifyKind k)
        {
            switch (k)
            {
                case NotifyKind.QueueDone: return "queue";
                case NotifyKind.Death: return "death";
                case NotifyKind.OfflineCap: return "offlineCap";
                case NotifyKind.AnimalsCare: return "animals";
                default: return "crops";
            }
        }

        /// <summary>Settings label.</summary>
        public static string Label(NotifyKind k)
        {
            switch (k)
            {
                case NotifyKind.QueueDone: return "Queue finished";
                case NotifyKind.Death: return "Defeated in combat";
                case NotifyKind.OfflineCap: return "Offline limit reached";
                case NotifyKind.AnimalsCare: return "Animals need care";
                default: return "Crops ripe";
            }
        }

        /// <summary>Settings hint under the label.</summary>
        public static string Hint(NotifyKind k)
        {
            switch (k)
            {
                case NotifyKind.QueueDone: return "Your action queue has run out of steps.";
                case NotifyKind.Death: return "A monster knocked you out and the fight stopped.";
                case NotifyKind.OfflineCap: return "You've been away " + GameRules.OfflineCapHours + " hours: progress stops until you come back.";
                case NotifyKind.AnimalsCare: return "One of your animals fell under " + GameRules.UnhappyBelow + "% happiness, so its pen gives less.";
                default: return "A crop in one of your own plots is ready to harvest.";
            }
        }
    }

    /// <summary>One notification to schedule: <see cref="Seconds"/> after the profile was saved.</summary>
    public sealed class PlannedNotice
    {
        public NotifyKind Kind;
        public double Seconds;
        public string Title;
        public string Body;
    }

    /// <summary>
    /// Works out when each notification the player wants would fire, by running a copy of the profile forward through
    /// the same <see cref="Game.Tick"/> as offline progress (so a queue, a fight and the farm behave as they will when
    /// the player comes back). The copy rolls its own dice, so a death time is a likely time, not a promise.
    /// </summary>
    public static class NotifyPlanner
    {
        /// <summary>Same chunks as offline catch-up, so the times match what the "Welcome back" report will say.</summary>
        const double ChunkSeconds = OfflineProgress.ChunkSeconds;

        /// <summary>
        /// The notices for <paramref name="state"/> (synced and just saved at <paramref name="nowUtc"/>), soonest first.
        /// Stops early once nothing more can happen, or after <paramref name="budgetMs"/> of real time (a phone going
        /// to the background has little time to spare); the offline limit needs no run and is always there.
        /// </summary>
        public static List<PlannedNotice> Plan(GameContent content, GameState state, DateTime nowUtc, double budgetMs = 1500)
        {
            var list = new List<PlannedNotice>();
            var prefs = state.Notify;
            if (!prefs.Asked || !prefs.Any) return list;
            string who = string.IsNullOrEmpty(state.ProfileName) ? "Your adventurer" : state.ProfileName;
            double cap = GameRules.OfflineCapHours * 3600;
            // Time owed after a clock change is paid from the start of the next absence before anything runs.
            double debt = Math.Max(0, Math.Min(cap, state.ClockDebtSeconds));

            if (prefs.On(NotifyKind.OfflineCap))
                list.Add(new PlannedNotice
                {
                    Kind = NotifyKind.OfflineCap, Seconds = debt + cap, Title = "Offline limit reached",
                    Body = who + " has worked " + GameRules.OfflineCapHours + " hours without you. Come back to keep the progress going.",
                });

            bool wantQueue = prefs.On(NotifyKind.QueueDone), wantDeath = prefs.On(NotifyKind.Death), wantCrops = prefs.On(NotifyKind.CropsRipe), wantCare = prefs.On(NotifyKind.AnimalsCare);
            if (wantQueue || wantDeath || wantCrops || wantCare) Simulate(content, state, nowUtc, debt, cap, who, wantQueue, wantDeath, wantCrops, wantCare, budgetMs, list);
            list.Sort((a, b) => a.Seconds.CompareTo(b.Seconds));
            return list;
        }

        static void Simulate(GameContent content, GameState state, DateTime nowUtc, double debt, double cap, string who,
            bool wantQueue, bool wantDeath, bool wantCrops, bool wantCare, double budgetMs, List<PlannedNotice> list)
        {
            var clock = Stopwatch.StartNew();
            var copy = SaveSerializer.FromJson(SaveSerializer.ToJson(state, null, false));
            var game = new Game(content, copy);
            double at = 0;
            game.Now = () => nowUtc.AddSeconds(debt + at);
            game.IsSimulating = true;

            // Plots already ripe when the player leaves are no news; only those that ripen while away are.
            var wasRipe = new bool[game.PlotCount];
            for (int i = 0; i < wasRipe.Length; i++) wasRipe[i] = game.PlotRipe(i);
            // The same for animals: only a pen that turns unhappy while away.
            if (game.PenAnimalCount == 0 || game.UnhappyText() != null) wantCare = false;
            string killer = null;
            bool died = false;
            game.ReaperCame += v => died = true;

            while (at < cap && clock.Elapsed.TotalMilliseconds < budgetMs)
            {
                bool queueOn = game.State.QueueActive != null;
                var fight = game.CurrentAction as CombatAction;
                bool crops = wantCrops && GrowingPlot(game, wasRipe);
                if (!(wantQueue && queueOn) && !(wantDeath && (fight != null || queueOn)) && !crops && !wantCare) break;
                if (fight != null) killer = fight.Monster.Name;

                double step = Math.Min(ChunkSeconds, cap - at);
                at += step;
                game.Tick(step);

                if (wantDeath && died)
                {
                    wantDeath = false;
                    list.Add(new PlannedNotice
                    {
                        Kind = NotifyKind.Death, Seconds = debt + at, Title = "Defeated",
                        Body = who + " was defeated" + (killer != null ? " by " + killer : "") + ". The fight has stopped.",
                    });
                }
                if (wantQueue && queueOn && game.State.QueueActive == null)
                {
                    wantQueue = false;
                    list.Add(new PlannedNotice
                    {
                        Kind = NotifyKind.QueueDone, Seconds = debt + at, Title = "Queue finished",
                        Body = who + "'s action queue is done. Come back and plan the next steps.",
                    });
                }
                string unhappy = wantCare ? game.UnhappyText() : null;
                if (unhappy != null)
                {
                    wantCare = false;
                    list.Add(new PlannedNotice
                    {
                        Kind = NotifyKind.AnimalsCare, Seconds = debt + at, Title = "Animals need care",
                        Body = unhappy + ". Unhappy animals give less.",
                    });
                }
                if (wantCrops)
                {
                    string crop = null;
                    int more = 0;
                    for (int i = 0; i < wasRipe.Length; i++)
                    {
                        if (wasRipe[i] || game.FarmhandAt(i) >= 0 || !game.PlotRipe(i)) continue;
                        if (crop == null) crop = game.PlotCrop(i).Name; else more++;
                    }
                    if (crop != null)
                    {
                        wantCrops = false;
                        list.Add(new PlannedNotice
                        {
                            Kind = NotifyKind.CropsRipe, Seconds = debt + at, Title = "Crops ripe",
                            Body = who + "'s " + crop + (more > 0 ? " and " + more + " more" : "") + (more > 0 ? " are" : " is") + " ready to harvest.",
                        });
                    }
                }
            }
        }

        /// <summary>One of the player's own plots (not a farmhand's) is planted and still growing.</summary>
        static bool GrowingPlot(Game game, bool[] wasRipe)
        {
            for (int i = 0; i < wasRipe.Length; i++)
                if (!wasRipe[i] && game.PlotPlanted(i) && !game.PlotRipe(i) && game.FarmhandAt(i) < 0) return true;
            return false;
        }
    }
}
