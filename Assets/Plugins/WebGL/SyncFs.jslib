// Browser side of saving (C#: Game/WebSaveSync.cs). Saves go to Application.persistentDataPath, which the browser
// keeps in IndexedDB.
mergeInto(LibraryManager.library, {
  // Flush right away so a save made just before the tab is closed or the phone kills the page isn't lost.
  RovlemSyncFs: function () {
    FS.syncfs(false, function (err) { if (err) console.warn("[Save] IndexedDB sync failed: " + err); });
  },

  // Once at startup. onHidden(): the page is being hidden or closed (save now). onTab(1|0): this tab owns the
  // saves, or another tab already has the game open.
  RovlemWebInit: function (onHidden, onTab) {
    // Ask the browser not to evict our IndexedDB under storage pressure (or Safari's 7-day rule).
    try {
      if (navigator.storage && navigator.storage.persist)
        navigator.storage.persisted().then(function (p) { if (!p) return navigator.storage.persist(); })
          .then(function (granted) { if (granted === false) console.warn("[Save] Persistent storage not granted"); })
          .catch(function () {});
    } catch (e) {}

    var hidden = function () { {{{ makeDynCall('v', 'onHidden') }}}(); };
    document.addEventListener("visibilitychange", function () { if (document.visibilityState === "hidden") hidden(); });
    window.addEventListener("pagehide", hidden);

    var report = function (owner) { {{{ makeDynCall('vi', 'onTab') }}}(owner ? 1 : 0); };
    if (!navigator.locks || !navigator.locks.request) { report(true); return; }
    try {
      navigator.locks.request("lemrov-saves", { ifAvailable: true }, function (lock) {
        if (!lock) {
          // Another tab owns the saves. This tab's copy of the files is stale: a sync from here would overwrite
          // the other tab's newer saves (and delete profiles it made). Block every write-back from this tab,
          // Unity's own (PlayerPrefs) included.
          var orig = FS.syncfs;
          FS.syncfs = function (populate, cb) {
            if (typeof populate === "function") { cb = populate; populate = false; }
            if (populate) return orig.call(FS, populate, cb);
            if (cb) cb(null);
          };
          report(false);
          return;
        }
        report(true);
        return new Promise(function () {}); // held until this tab closes
      }).catch(function () { report(true); });
    } catch (e) { report(true); }
  },

  RovlemCopyText: function (textPtr) {
    var text = UTF8ToString(textPtr);
    var fallback = function () {
      var ta = document.createElement("textarea");
      ta.value = text;
      ta.setAttribute("readonly", "");
      ta.style.position = "fixed"; ta.style.top = "0"; ta.style.left = "0"; ta.style.opacity = "0";
      document.body.appendChild(ta);
      ta.select();
      try { document.execCommand("copy"); } catch (e) {}
      document.body.removeChild(ta);
    };
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(text).catch(fallback);
    else fallback();
  },

  RovlemDownloadText: function (namePtr, textPtr) {
    var name = UTF8ToString(namePtr), text = UTF8ToString(textPtr);
    var url = URL.createObjectURL(new Blob([text], { type: "text/plain" }));
    var a = document.createElement("a");
    a.href = url; a.download = name; a.style.display = "none";
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    setTimeout(function () { URL.revokeObjectURL(url); }, 60000);
  },

  // cb(text): the chosen file's text. Not called if the player cancels.
  RovlemPickTextFile: function (cb) {
    var send = function (s) {
      var size = lengthBytesUTF8(s) + 1, buf = _malloc(size);
      stringToUTF8(s, buf, size);
      {{{ makeDynCall('vi', 'cb') }}}(buf);
      _free(buf);
    };
    var input = document.createElement("input");
    input.type = "file";
    input.accept = ".txt,.json,text/plain,application/json";
    input.style.display = "none";
    input.onchange = function () {
      var f = input.files && input.files[0];
      if (input.parentNode) input.parentNode.removeChild(input);
      if (!f) return;
      var r = new FileReader();
      r.onload = function () { send(String(r.result)); };
      r.readAsText(f);
    };
    document.body.appendChild(input);
    input.click();
  },

  // cb(text): the clipboard's text, or "" if the browser won't share it.
  RovlemReadClipboard: function (cb) {
    var send = function (s) {
      s = s || "";
      var size = lengthBytesUTF8(s) + 1, buf = _malloc(size);
      stringToUTF8(s, buf, size);
      {{{ makeDynCall('vi', 'cb') }}}(buf);
      _free(buf);
    };
    if (!navigator.clipboard || !navigator.clipboard.readText) { send(""); return; }
    navigator.clipboard.readText().then(send, function () { send(""); });
  }
});
