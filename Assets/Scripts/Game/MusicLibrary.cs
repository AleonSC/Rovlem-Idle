using System;
using System.Collections.Generic;
using UnityEngine;

namespace Rovlem.Unity
{
    /// <summary>
    /// Optional: drag your own tracks into music slots. Create with Assets → Create → Rovlem → Music Library and
    /// save it as <c>Assets/Resources/Audio/MusicLibrary.asset</c>. An empty slot falls back to the file named after
    /// the slot in <c>Resources/Audio/Music</c> (menu, gameplay, combat, skill_&lt;id&gt;), then to the gameplay
    /// track. Slot choice: <see cref="MusicTracks"/>.
    /// </summary>
    [CreateAssetMenu(fileName = "MusicLibrary", menuName = "Rovlem/Music Library")]
    public sealed class MusicLibrary : ScriptableObject
    {
        [Serializable]
        public sealed class SkillTrack
        {
            [Tooltip("Skill id, e.g. woodcutting, mining, fishing, smithing, cooking, crafting, thieving")]
            public string skillId;
            public AudioClip clip;
        }

        [Tooltip("Profile picker / no profile open. Empty = gameplay track.")]
        public AudioClip menu;
        [Tooltip("Default in-game track: idle, and any skill without its own track.")]
        public AudioClip gameplay;
        [Tooltip("While fighting. Empty = gameplay track.")]
        public AudioClip combat;
        [Tooltip("Per-skill tracks. Skills not listed use the gameplay track.")]
        public List<SkillTrack> skills = new List<SkillTrack>();

        /// <summary>The clip assigned to a <see cref="MusicTracks"/> slot key, or null.</summary>
        public AudioClip For(string key)
        {
            if (key == MusicTracks.Menu) return menu;
            if (key == MusicTracks.Gameplay) return gameplay;
            if (key == MusicTracks.Combat) return combat;
            if (skills != null)
                foreach (var s in skills)
                    if (s != null && s.clip != null && MusicTracks.Skill(s.skillId) == key) return s.clip;
            return null;
        }
    }
}
