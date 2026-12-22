using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.UIElements;
using Lemrov.Util;

namespace Lemrov.Unity.UI
{
    /// <summary>A screen region that is rebuilt rarely and refreshed every frame.</summary>
    public abstract class Panel
    {
        public readonly VisualElement Root;
        protected Panel(params string[] classes) { Root = Ui.Div(classes); }
        /// <summary>Called every frame while visible: update text, bars and state classes only.</summary>
        public abstract void Refresh();
        public virtual void OnShow() { }
        /// <summary>Another panel is about to replace this one.</summary>
        public virtual void OnHide() { }
        /// <summary>Escape or Android's back button with no window or popup open. True: the panel used it.</summary>
        public virtual bool Back() { return false; }
        /// <summary>The screen turned portrait (true) or landscape. Only for layout USS can't do (moving elements).</summary>
        public virtual void SetPortrait(bool portrait) { }
        /// <summary>The panel is being thrown away (profile closed): unsubscribe from Game events.</summary>
        public virtual void Unbind() { }
    }
}
