using System;
using UnityEngine;
#if LEMROV_NOTIFY && (UNITY_ANDROID || UNITY_IOS)
using Unity.Notifications;
#endif

namespace Lemrov.Unity
{
    /// <summary>
    /// Phone notifications through Unity's Mobile Notifications package (com.unity.mobile.notifications; its
    /// <c>LEMROV_NOTIFY</c> define is set by the Game asmdef's version define). When the app goes to the background or
    /// closes, <see cref="Schedule"/> asks <see cref="NotifyPlanner"/> when the profile's queue ends, a fight is lost,
    /// a crop ripens, an animal needs care and the offline limit is hit, and books those the player wants. Coming back cancels them all.
    /// Elsewhere (desktop, the editor) every call does nothing.
    /// </summary>
    public static class Notifier
    {
        /// <summary>This build can send notifications (a phone or tablet build with the package).</summary>
        public static bool Supported
        {
            get
            {
#if LEMROV_NOTIFY && (UNITY_ANDROID || UNITY_IOS)
                return Application.isMobilePlatform;
#else
                return false;
#endif
            }
        }

        /// <summary>The first-launch question is asked here: phones, and the editor so it can be seen and tested.</summary>
        public static bool Asks { get { return Application.isMobilePlatform || Application.isEditor; } }

#if LEMROV_NOTIFY && (UNITY_ANDROID || UNITY_IOS)
        static bool ready;

        static void Init()
        {
            if (ready) return;
            ready = true;
            var args = NotificationCenterArgs.Default;
            args.AndroidChannelId = "progress";
            args.AndroidChannelName = "Progress";
            args.AndroidChannelDescription = "Your queue, fights, crops, animals and the offline limit while you're away";
            NotificationCenter.Initialize(args);
        }
#endif

        /// <summary>Ask the phone for permission (Android 13+ and iOS show their own prompt once). Called when the
        /// player says yes, or turns a kind on in Settings.</summary>
        public static void RequestPermission()
        {
#if LEMROV_NOTIFY && (UNITY_ANDROID || UNITY_IOS)
            if (!Supported) return;
            try { Init(); NotificationCenter.RequestPermission(); }
            catch (Exception e) { Debug.LogException(e); }
#endif
        }

        /// <summary>The player is back: nothing booked should go off while they're playing.</summary>
        public static void CancelAll()
        {
#if LEMROV_NOTIFY && (UNITY_ANDROID || UNITY_IOS)
            if (!Supported) return;
            try
            {
                Init();
                NotificationCenter.CancelAllScheduledNotifications();
                NotificationCenter.CancelAllDeliveredNotifications();
            }
            catch (Exception e) { Debug.LogException(e); }
#endif
        }

        /// <summary>Replace what's booked with <paramref name="game"/>'s notices. Call right after saving it.</summary>
        public static void Schedule(Game game)
        {
#if LEMROV_NOTIFY && (UNITY_ANDROID || UNITY_IOS)
            if (!Supported || game == null) return;
            try
            {
                Init();
                NotificationCenter.CancelAllScheduledNotifications();
                var now = DateTime.UtcNow;
                foreach (var n in NotifyPlanner.Plan(game.Content, game.State, now))
                {
                    var note = new Notification { Title = n.Title, Text = n.Body };
                    NotificationCenter.ScheduleNotification(note, new NotificationDateTimeSchedule(now.AddSeconds(n.Seconds).ToLocalTime()));
                }
            }
            catch (Exception e) { Debug.LogException(e); }
#endif
        }
    }
}
